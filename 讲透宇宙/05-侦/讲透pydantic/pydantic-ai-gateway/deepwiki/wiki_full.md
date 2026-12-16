# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/package.json](gateway/package.json)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)
- [package-lock.json](package-lock.json)

</details>



This page provides an introduction to the Pydantic AI Gateway, explaining what it is, its core capabilities, and how its components fit together. For detailed information about specific subsystems, see:
- Configuration and deployment: [Getting Started](#2) and [Configuration Reference](#3)
- Core request processing: [Gateway Core](#4)
- Provider integrations: [Provider System](#5) and [Provider Integrations](#6)
- Database and storage: [Database and Storage](#8)
- Testing: [Testing and Development](#9)

## What is Pydantic AI Gateway?

Pydantic AI Gateway (PAIG) is a Cloudflare Workers-based proxy that sits between AI client applications and multiple AI provider APIs (OpenAI, Anthropic, Google Vertex AI, Groq, AWS Bedrock). It provides centralized API key management, hierarchical spending limits, cost tracking, rate limiting, and comprehensive OpenTelemetry observability for AI API usage.

The gateway is implemented as a TypeScript monorepo with a reusable core library (`@pydantic/ai-gateway`) that can be deployed on Cloudflare Workers infrastructure. It uses Cloudflare's D1 SQL database for persistent storage and KV store for high-performance caching.

**License:** AGPL-3.0

Sources: [CLAUDE.md:1-64](), [gateway/src/index.ts:1-95](), [package-lock.json:1-62]()

## Core Capabilities

### Unified API Proxy
The gateway provides a single endpoint that proxies requests to multiple AI providers. Client applications point to `https://your-gateway.com/<provider-id>` and the gateway forwards requests to the appropriate provider, handling authentication, URL construction, and response parsing.

### Hierarchical Spending Limits
Spending limits can be configured at three organizational levels:
- **Project**: Top-level organizational unit with OpenTelemetry settings
- **User**: Group of API keys belonging to a user
- **API Key**: Individual access credentials

Each level supports four time scopes: daily, weekly, monthly, and total. When any limit is exceeded, the API key is automatically disabled until the interval resets.

### Cost Tracking and Observability
Every request generates comprehensive cost estimates by integrating with the `@pydantic/genai-prices` package. The gateway records token usage, calculates costs, and exports detailed OpenTelemetry spans with GenAI semantic conventions for model name, input/output tokens, and estimated costs.

### Intelligent Routing
The gateway supports routing groups that enable:
- **Load balancing**: Distribute requests across multiple provider instances using weights
- **Automatic failover**: Retry failed requests on alternative providers with priority ordering
- **Provider abstraction**: Switch between providers without changing client code

Sources: [gateway/src/index.ts:32-44](), [gateway/package.json:1-29]()

## System Architecture

The following diagram shows the high-level system architecture and how requests flow through the gateway:

**Gateway Architecture and Request Flow**

```mermaid
graph TB
    Client["Client Application<br/>(OpenAI SDK, Custom HTTP)"]
    
    subgraph "Cloudflare Workers Runtime"
        Entry["gatewayFetch()<br/>gateway/src/index.ts"]
        Auth["apiKeyAuth()<br/>gateway/src/auth.ts"]
        Gateway["gateway()<br/>gateway/src/gateway.ts"]
        Router["getProviderProxies()<br/>gateway/src/providers/index.ts"]
        
        subgraph "Provider Proxies"
            Default["DefaultProviderProxy<br/>gateway/src/providers/default.ts"]
            OpenAI["OpenAIProvider<br/>gateway/src/providers/openai/"]
            Anthropic["AnthropicProvider<br/>gateway/src/providers/anthropic/"]
            Google["GoogleVertexProvider<br/>gateway/src/providers/google/"]
        end
    end
    
    subgraph "Cloudflare Infrastructure"
        KV["KV Namespace<br/>API Key Cache"]
        D1["D1 Database<br/>KeysDbD1, LimitDbD1"]
    end
    
    subgraph "External Services"
        Providers["AI Provider APIs<br/>OpenAI, Anthropic, etc."]
        OTel["OpenTelemetry Collector<br/>Logfire"]
    end
    
    Client -->|"POST /<provider-id>/<path>"| Entry
    Entry --> Auth
    Auth --> KV
    Auth --> D1
    Auth --> Gateway
    Gateway --> Router
    Router --> Default
    Default --> OpenAI
    Default --> Anthropic
    Default --> Google
    OpenAI --> Providers
    Anthropic --> Providers
    Google --> Providers
    Default -->|"traces & metrics"| OTel
```

Sources: [gateway/src/index.ts:46-69](), [gateway/src/auth.ts:8-60](), [gateway/src/gateway.ts:1-200]()

## Key Components

### Entry Point: `gatewayFetch`

The `gatewayFetch` function in [gateway/src/index.ts:46-69]() is the main entry point for all requests. It:
1. Strips the configured proxy prefix from the request path
2. Routes index requests (`/`) to display gateway information
3. Delegates API requests to the `gateway()` function
4. Initiates background tasks for price data refresh using `ctx.waitUntil()`

### Authentication: `apiKeyAuth`

The `apiKeyAuth` function in [gateway/src/auth.ts:8-60]() handles API key validation with a two-tier caching strategy:
1. Checks KV cache for previously validated keys
2. Validates project state to ensure cache is current
3. Falls back to D1 database query if cache miss or state mismatch
4. Updates cache asynchronously for future requests

### Database Abstractions

Two interfaces provide database access:

| Interface | Implementation | Purpose | File |
|-----------|----------------|---------|------|
| `KeysDb` | `KeysDbD1` | API key lookup and status management | [gateway/src/db/keysDb.ts]() |
| `LimitDb` | `LimitDbD1` | Spend tracking and limit enforcement | [gateway/src/db/limitDb.ts]() |

Both implementations use Cloudflare D1 SQL database for persistent storage.

### Provider System

The provider architecture uses a template method pattern:

**Provider Class Hierarchy**

```mermaid
graph TB
    Default["DefaultProviderProxy<br/>Abstract Base Class<br/>gateway/src/providers/default.ts"]
    
    OpenAI["OpenAIProvider<br/>gateway/src/providers/openai/"]
    Anthropic["AnthropicProvider<br/>gateway/src/providers/anthropic/"]
    Google["GoogleVertexProvider<br/>gateway/src/providers/google/"]
    Groq["GroqProvider<br/>gateway/src/providers/groq/"]
    Bedrock["BedrockProvider<br/>gateway/src/providers/bedrock/"]
    
    Default -->|extends| OpenAI
    Default -->|extends| Anthropic
    Default -->|extends| Google
    Default -->|extends| Groq
    Default -->|extends| Bedrock
    
    subgraph "Template Methods"
        PrepReq["prepRequest()<br/>Parse & validate body"]
        Headers["requestHeaders()<br/>Add auth headers"]
        URL["url()<br/>Construct endpoint URL"]
        Extract["extractUsage()<br/>Parse token counts"]
    end
    
    Default -.->|"defines"| PrepReq
    Default -.->|"defines"| Headers
    Default -.->|"defines"| URL
    Default -.->|"defines"| Extract
```

Each provider extends `DefaultProviderProxy` and overrides specific methods to handle provider-specific authentication, URL construction, and response parsing. The base class provides common functionality for request dispatch, streaming, and OpenTelemetry integration.

Sources: [gateway/src/providers/default.ts:1-500](), [gateway/src/providers/openai/index.ts](), [gateway/src/providers/anthropic/index.ts]()

## Request Lifecycle

The following diagram shows the complete lifecycle of an API request:

**Request Processing Pipeline**

```mermaid
sequenceDiagram
    participant Client
    participant gatewayFetch
    participant apiKeyAuth
    participant KV as KV Cache
    participant D1 as D1 Database
    participant gateway
    participant Router as getProviderProxies
    participant Provider as DefaultProviderProxy
    participant API as AI Provider API
    participant OTel as OpenTelemetry

    Client->>gatewayFetch: POST /openai/v1/chat/completions
    gatewayFetch->>apiKeyAuth: Validate API key
    
    apiKeyAuth->>KV: Get cached ApiKeyInfo
    alt Cache Hit
        KV-->>apiKeyAuth: ApiKeyInfo + project state
        apiKeyAuth->>KV: Verify project state
        KV-->>apiKeyAuth: State matches
    else Cache Miss
        apiKeyAuth->>D1: Query keyStatus table
        D1-->>apiKeyAuth: ApiKeyInfo
        apiKeyAuth->>KV: Set cache (async)
    end
    
    apiKeyAuth-->>gatewayFetch: ApiKeyInfo
    
    gatewayFetch->>gateway: Process request
    gateway->>D1: Check spending limits
    
    alt Limit Exceeded
        D1-->>Client: 403 Forbidden
    else Within Limits
        gateway->>Router: Get provider proxies
        Router-->>gateway: ProviderProxy[]
        
        loop For each provider (with fallback)
            gateway->>Provider: dispatch(request)
            Provider->>Provider: prepRequest()
            Provider->>Provider: requestHeaders()
            Provider->>Provider: url()
            Provider->>API: Forward request
            API-->>Provider: Response + usage
            
            alt Success
                Provider->>Provider: extractUsage()
                Provider->>Provider: calcPrice()
                Provider->>D1: Record spend
                Provider->>OTel: Export span
                Provider-->>Client: Response
            else Retryable Error
                Note over gateway,Provider: Continue to next provider
            end
        end
    end
```

Sources: [gateway/src/index.ts:46-69](), [gateway/src/auth.ts:8-60](), [gateway/src/gateway.ts:1-200](), [gateway/src/providers/default.ts:1-500]()

## Technology Stack

### Core Runtime
- **Platform**: Cloudflare Workers (V8 isolate-based serverless)
- **Language**: TypeScript with strict type checking
- **Build Tool**: Cloudflare Wrangler CLI

### Storage Layer
- **Persistent Storage**: Cloudflare D1 (SQLite-based)
  - Tables: `keyStatus`, `spend`
  - Queries via SQL prepared statements
- **Caching**: Cloudflare KV (key-value store)
  - Cache keys: `apiKeyAuth:{version}:{key}`, `projectState:{version}:{project}`
  - TTL: 30 days (configurable per entry)

### Dependencies

| Package | Purpose |
|---------|---------|
| `@opentelemetry/api` | OpenTelemetry tracing API |
| `@opentelemetry/exporter-trace-otlp-http` | OTLP HTTP trace exporter |
| `@pydantic/genai-prices` | AI model pricing and token calculation |
| `@pydantic/logfire-api` | Logfire observability integration |
| `eventsource-parser` | Server-sent events parsing for streaming |
| `ts-pattern` | Pattern matching for type-safe error handling |

### Testing Infrastructure
- **Test Framework**: Vitest with `@cloudflare/vitest-pool-workers`
- **Test Proxy**: Python-based VCR proxy ([proxy-vcr/]()) for recording/replaying AI provider responses
- **Mock Database**: In-memory `TestKeysDB` with predefined test scenarios

Sources: [gateway/package.json:1-29](), [package-lock.json:1-62](), [CLAUDE.md:1-64]()

## Repository Structure

The codebase is organized as an npm monorepo with the following workspaces:

**Monorepo Structure**

```mermaid
graph TB
    Root["pydantic-ai-gateway/"]
    
    Gateway["gateway/<br/>Core Library Workspace"]
    Deploy["deploy/<br/>Deployment Workspace"]
    ProxyVCR["proxy-vcr/<br/>Python Test Proxy"]
    Examples["examples/<br/>Usage Examples"]
    
    Root --> Gateway
    Root --> Deploy
    Root --> ProxyVCR
    Root --> Examples
    
    subgraph "gateway/ - @pydantic/ai-gateway"
        GatewaySrc["src/<br/>Core implementation"]
        GatewayTest["test/<br/>Test suite"]
        GatewayProviders["src/providers/<br/>Provider implementations"]
    end
    
    subgraph "deploy/ - pydantic-gateway-deploy"
        DeployConfig["example.config.ts<br/>Configuration schema"]
        DeployTest["test/<br/>Integration tests"]
        DeployWrangler["wrangler.toml<br/>Cloudflare config"]
    end
    
    Gateway --> GatewaySrc
    Gateway --> GatewayTest
    Gateway --> GatewayProviders
    Deploy --> DeployConfig
    Deploy --> DeployTest
    Deploy --> DeployWrangler
```

- **gateway/**: Reusable core library published as `@pydantic/ai-gateway`
- **deploy/**: Cloudflare Workers deployment wrapper with configuration and D1/KV bindings
- **proxy-vcr/**: HTTP recording proxy for deterministic testing with real AI providers
- **examples/**: Python demonstration scripts showing various provider integrations

Sources: [package-lock.json:7-61](), [CLAUDE.md:11-21](), [gateway/package.json:1-29]()

## Next Steps

To start using the gateway:
1. **Installation**: See [Installation](#2.1) for setting up dependencies and Cloudflare Workers
2. **Configuration**: See [Basic Configuration](#2.2) for creating your first config file
3. **Provider Setup**: See [Provider Configuration](#3.3) for configuring individual AI providers
4. **Deployment**: Deploy using Cloudflare Wrangler (`wrangler deploy`)

For deeper understanding of specific subsystems:
- Request processing: [Request Lifecycle](#4.1)
- Provider development: [Creating Custom Providers](#5.2)
- Testing: [Testing and Development](#9)

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/package.json](gateway/package.json)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)
- [package-lock.json](package-lock.json)

</details>



This document provides a high-level view of the Pydantic AI Gateway's system architecture, explaining the major components and how they interact. For information about the repository organization and workspace structure, see [Repository Structure](#1.2). For detailed configuration options, see [Configuration Reference](#3).

## Purpose and Scope

The Pydantic AI Gateway is a Cloudflare Workers-based proxy that sits between client applications and multiple AI provider APIs (OpenAI, Anthropic, Google Vertex AI, Groq, AWS Bedrock). The architecture is designed to provide:

- **Centralized API key management** with hierarchical spending limits
- **Multi-provider routing** with automatic failover and load balancing
- **Cost tracking and observability** via OpenTelemetry
- **High-performance caching** using Cloudflare KV
- **Persistent storage** using Cloudflare D1 database

## System Components

```mermaid
graph TB
    Client["Client Application"]
    
    subgraph "Cloudflare Workers Runtime"
        Entry["gatewayFetch()"]
        Auth["apiKeyAuth()"]
        Gateway["gateway()"]
        Router["getProviderProxies()"]
        
        subgraph "Provider Proxies"
            Default["DefaultProviderProxy"]
            OpenAI["OpenAIProvider"]
            Anthropic["AnthropicProvider"]
            Google["GoogleVertexProvider"]
            Groq["GroqProvider"]
            Bedrock["BedrockProvider"]
        end
        
        OTel["OtelTrace"]
    end
    
    subgraph "Cloudflare Storage"
        D1[("D1 Database<br/>keyStatus table<br/>spend table")]
        KV[("KV Store<br/>apiKeyAuth:*<br/>projectState:*")]
    end
    
    subgraph "AI Provider APIs"
        ProviderAPIs["OpenAI, Anthropic,<br/>Google, Groq,<br/>AWS Bedrock"]
    end
    
    subgraph "Observability"
        Logfire["Logfire / OTel Collector"]
    end
    
    Client --> Entry
    Entry --> Auth
    Auth --> KV
    Auth --> D1
    Auth --> Gateway
    Gateway --> Router
    Router --> Default
    Default --> OpenAI
    Default --> Anthropic
    Default --> Google
    Default --> Groq
    Default --> Bedrock
    
    OpenAI --> ProviderAPIs
    Anthropic --> ProviderAPIs
    Google --> ProviderAPIs
    Groq --> ProviderAPIs
    Bedrock --> ProviderAPIs
    
    Gateway --> OTel
    OTel --> Logfire
    
    Gateway -.->|record spend| D1
```

**Sources:** [gateway/src/index.ts:46-69](), [gateway/src/gateway.ts:11-43](), [gateway/src/auth.ts:8-60]()

The gateway follows a layered architecture:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| Entry Point | `gatewayFetch()` | Route requests, handle index page |
| Authentication | `apiKeyAuth()` | Validate API keys, check cache |
| Routing | `getProviderProxies()` | Select providers based on routing groups |
| Provider Dispatch | `DefaultProviderProxy` | Abstract provider integration |
| Storage | `KeysDb`, `LimitDb` | Persist API keys and spending data |
| Observability | `OtelTrace` | Generate spans and metrics |

## Request Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant gatewayFetch
    participant apiKeyAuth
    participant KV as "KV Cache"
    participant D1 as "D1 Database"
    participant gateway
    participant getProviderProxies
    participant DefaultProviderProxy
    participant Provider as "AI Provider API"
    participant OtelTrace
    
    Client->>gatewayFetch: POST /openai/chat/completions
    gatewayFetch->>apiKeyAuth: authenticate(request)
    
    apiKeyAuth->>KV: get(apiKeyAuth:v:key)
    alt Cache Hit
        KV-->>apiKeyAuth: ApiKeyInfo
    else Cache Miss
        apiKeyAuth->>D1: SELECT from keyStatus
        D1-->>apiKeyAuth: ApiKeyInfo
        apiKeyAuth->>KV: put(apiKeyAuth:v:key)
    end
    
    apiKeyAuth-->>gateway: ApiKeyInfo
    
    gateway->>D1: Check spending limits
    
    alt Limit Exceeded
        D1-->>Client: 403 Forbidden
    else Within Limits
        gateway->>getProviderProxies: route, ApiKeyInfo
        getProviderProxies-->>gateway: ProviderProxy[]
        
        gateway->>DefaultProviderProxy: new ProxyCls()
        gateway->>OtelTrace: startSpan()
        gateway->>DefaultProviderProxy: dispatch()
        
        DefaultProviderProxy->>Provider: Forward request
        Provider-->>DefaultProviderProxy: Response + usage
        
        DefaultProviderProxy->>DefaultProviderProxy: extractUsage()
        DefaultProviderProxy->>DefaultProviderProxy: calcPrice()
        DefaultProviderProxy-->>gateway: result
        
        gateway->>D1: recordSpend()
        gateway->>OtelTrace: end()
        OtelTrace->>OtelTrace: send()
        
        gateway-->>Client: Response + Cost Estimate
    end
```

**Sources:** [gateway/src/index.ts:46-69](), [gateway/src/gateway.ts:11-43](), [gateway/src/gateway.ts:151-284](), [gateway/src/auth.ts:8-60]()

The request lifecycle consists of these stages:

1. **Entry** ([gateway/src/index.ts:46-69]()): `gatewayFetch()` receives the request and routes it to either the index page or the gateway handler
2. **Authentication** ([gateway/src/auth.ts:8-60]()): `apiKeyAuth()` validates the API key, first checking KV cache, then falling back to D1
3. **Rate Limiting** ([gateway/src/gateway.ts:33-42]()): Rate limiter checks if the API key can proceed
4. **Spending Check** ([gateway/src/gateway.ts:303-351]()): `recordSpend()` verifies spending limits haven't been exceeded
5. **Provider Selection** ([gateway/src/gateway.ts:94-149]()): `getProviderProxies()` determines which provider(s) to use based on routing groups
6. **Provider Dispatch** ([gateway/src/gateway.ts:177-223]()): Creates provider proxy instance and calls `dispatch()`
7. **Cost Recording** ([gateway/src/gateway.ts:303-351]()): Records spend to D1 across all applicable scopes
8. **Observability** ([gateway/src/otel/index.ts]()): Generates OpenTelemetry spans with GenAI semantic conventions

## Data Storage Architecture

The gateway uses two Cloudflare storage systems with distinct roles:

### D1 Database - Source of Truth

```mermaid
erDiagram
    keyStatus {
        int id PK
        string key
        string status
        int project_id FK
        int user_id FK
        json providers
        json routing_groups
        json otel_settings
    }
    
    spend {
        string entity_type
        int entity_id
        string scope
        string scope_interval
        float spend
        float spending_limit
    }
    
    keyStatus ||--o{ spend : "tracks"
```

**Sources:** [gateway/src/db.ts:1-200]()

The D1 database stores:
- **`keyStatus` table**: API key configuration, provider mappings, spending limits
- **`spend` table**: Spending records across multiple scopes (daily/weekly/monthly/total) and entity types (key/user/project)

### KV Store - High-Performance Cache

The KV store implements a two-tier caching strategy with project-based invalidation:

| Cache Key Pattern | Content | TTL | Invalidation |
|-------------------|---------|-----|--------------|
| `apiKeyAuth:v:{key}` | `ApiKeyInfo` JSON | 30 days | Project state change |
| `projectState:v:{projectId}` | Random UUID | 30 days | Manual update |
| `gcp-auth:{hash}` | OAuth2 token | 50 minutes | Expiration |

**Sources:** [gateway/src/auth.ts:6-88](), [gateway/src/providers/google/auth.ts:3-25]()

The caching architecture ensures:
1. Fast authentication (KV lookup is much faster than D1 query)
2. Cache invalidation when project configuration changes
3. Reduced database load for frequently-used API keys

## Provider Abstraction Layer

```mermaid
graph TB
    subgraph "Provider Lifecycle"
        PrepReq["prepRequest()<br/>Parse request body"]
        Headers["requestHeaders()<br/>Add auth headers"]
        URL["url()<br/>Construct endpoint"]
        Dispatch["dispatch()<br/>Execute request"]
        Extract["extractUsage()<br/>Parse token counts"]
        CalcPrice["calcPrice()<br/>Cost estimation"]
    end
    
    subgraph "Base Class"
        Default["DefaultProviderProxy<br/>Abstract base class"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider<br/>extends DefaultProviderProxy"]
        Anthropic["AnthropicProvider<br/>extends DefaultProviderProxy"]
        Google["GoogleVertexProvider<br/>extends DefaultProviderProxy"]
        Groq["GroqProvider<br/>extends DefaultProviderProxy"]
        Bedrock["BedrockProvider<br/>extends DefaultProviderProxy"]
    end
    
    Default --> PrepReq
    PrepReq --> Headers
    Headers --> URL
    URL --> Dispatch
    Dispatch --> Extract
    Extract --> CalcPrice
    
    Default -.->|template pattern| OpenAI
    Default -.->|template pattern| Anthropic
    Default -.->|template pattern| Google
    Default -.->|template pattern| Groq
    Default -.->|template pattern| Bedrock
```

**Sources:** [gateway/src/providers/default.ts:1-500](), [gateway/src/providers/openai.ts:1-100](), [gateway/src/providers/anthropic.ts:1-100]()

The provider system uses the **Template Method** pattern:

1. **`DefaultProviderProxy`** ([gateway/src/providers/default.ts]()) defines the request lifecycle with hooks for:
   - `prepRequest()`: Parse and validate request body
   - `requestHeaders()`: Add authentication headers
   - `url()`: Construct provider-specific endpoint
   - `extractUsage()`: Parse token counts from response
   - `calcPrice()`: Calculate cost using `@pydantic/genai-prices`

2. **Concrete providers** override specific methods:
   - `OpenAIProvider`: Standard OpenAI API format
   - `AnthropicProvider`: X-API-Key authentication, built-in tools
   - `GoogleVertexProvider`: OAuth2 tokens, region-based URLs
   - `GroqProvider`: Groq-specific endpoint format
   - `BedrockProvider`: AWS Signature V4, EventStream protocol

Each provider integrates with `@pydantic/genai-prices` for cost calculation ([gateway/package.json:14]()).

## Configuration and Deployment

```mermaid
graph LR
    subgraph "Configuration TypeScript"
        Config["config.ts<br/>Define projects,<br/>users, keys,<br/>providers"]
    end
    
    subgraph "Build System"
        Wrangler["wrangler.toml<br/>Cloudflare config"]
        Deploy["Deploy Workspace<br/>index.ts"]
    end
    
    subgraph "Runtime"
        GatewayOptions["GatewayOptions<br/>keysDb<br/>limitDb<br/>kv<br/>subFetch"]
        
        KeysDbD1["KeysDbD1<br/>implements KeysDb"]
        LimitDbD1["LimitDbD1<br/>implements LimitDb"]
    end
    
    subgraph "Cloudflare Infrastructure"
        Workers["Cloudflare Workers"]
        D1DB[("D1 Database")]
        KVNS[("KV Namespace")]
    end
    
    Config --> Wrangler
    Wrangler --> Deploy
    Deploy --> GatewayOptions
    GatewayOptions --> KeysDbD1
    GatewayOptions --> LimitDbD1
    
    KeysDbD1 --> D1DB
    LimitDbD1 --> D1DB
    GatewayOptions --> KVNS
    
    Deploy --> Workers
```

**Sources:** [gateway/src/index.ts:32-44](), [gateway/src/db.ts:100-200](), [deploy/]()

The deployment architecture separates concerns:

| Component | Location | Purpose |
|-----------|----------|---------|
| `GatewayOptions` | [gateway/src/index.ts:32-44]() | Configuration interface for the gateway |
| `KeysDb` interface | [gateway/src/db.ts]() | Abstract database operations |
| `KeysDbD1` implementation | [gateway/src/db.ts]() | D1-specific implementation |
| Configuration | `deploy/config.ts` | Project/user/key definitions |
| Entry point | `deploy/index.ts` | Wires up gateway with Cloudflare bindings |

This separation allows the `gateway` workspace to be published as an independent library while the `deploy` workspace provides a complete Cloudflare Workers deployment.

## Observability Architecture

```mermaid
graph TB
    subgraph "Gateway Runtime"
        Request["API Request"]
        OtelTrace["OtelTrace.startSpan()"]
        GenAIAttrs["genAiOtelAttributes()"]
        Send["OtelTrace.send()"]
    end
    
    subgraph "Span Attributes"
        HTTP["http.request.method<br/>http.response.status_code<br/>http.route"]
        GenAI["gen_ai.request.model<br/>gen_ai.usage.input_tokens<br/>gen_ai.usage.output_tokens<br/>gen_ai.response.cost"]
        Logfire["logfire.msg<br/>logfire.span_type<br/>logfire.tags"]
    end
    
    subgraph "Export"
        Exporter["OTLP/HTTP Exporter"]
        Collector["OTel Collector<br/>Logfire"]
    end
    
    Request --> OtelTrace
    OtelTrace --> GenAIAttrs
    GenAIAttrs --> HTTP
    GenAIAttrs --> GenAI
    GenAIAttrs --> Logfire
    
    HTTP --> Send
    GenAI --> Send
    Logfire --> Send
    
    Send --> Exporter
    Exporter --> Collector
```

**Sources:** [gateway/src/otel/index.ts](), [gateway/src/otel/attributes.ts](), [gateway/package.json:11-13]()

The observability system uses OpenTelemetry with custom GenAI semantic conventions:

1. **`OtelTrace`** class ([gateway/src/otel/index.ts]()) manages span lifecycle
2. **`genAiOtelAttributes()`** ([gateway/src/otel/attributes.ts]()) extracts standardized attributes:
   - HTTP metadata (method, status, route)
   - GenAI metrics (model name, token counts, cost estimates)
   - Logfire-specific attributes (messages, span types)
3. **OTLP/HTTP Exporter** ([gateway/package.json:12]()) sends spans to observability backend

This enables comprehensive monitoring of:
- Request patterns and error rates
- Token usage and cost per request
- Provider performance and availability
- Spending limit enforcement

## Middleware System

The gateway supports request/response interception via `proxyMiddlewares` ([gateway/src/index.ts:43]()):

```mermaid
graph LR
    Request["Request"] --> M1["Middleware 1<br/>before()"]
    M1 --> M2["Middleware 2<br/>before()"]
    M2 --> Provider["Provider API"]
    Provider --> M2b["Middleware 2<br/>after()"]
    M2b --> M1b["Middleware 1<br/>after()"]
    M1b --> Response["Response"]
```

**Sources:** [gateway/src/providers/default.ts:20-50]()

Middleware can:
- Modify request before sending to provider
- Inspect or transform response
- Add custom logging or metrics
- Implement custom authentication schemes

Middleware is configured via the `proxyMiddlewares` array in `GatewayOptions`.

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/package.json](gateway/package.json)
- [package-lock.json](package-lock.json)
- [proxy-vcr/pyproject.toml](proxy-vcr/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the physical organization of the pydantic-ai-gateway repository as a monorepo, including workspace structure, dependency management, and build tooling. For runtime architecture and request processing, see [Architecture Overview](#1.1). For deployment configuration, see [Basic Configuration](#2.2).

---

## Monorepo Overview

The repository is organized as a **hybrid monorepo** containing both TypeScript and Python workspaces, enabling cohesive development of the gateway runtime, deployment tooling, testing infrastructure, and examples.

**Workspace Structure Diagram**

```mermaid
graph TB
    Root["pydantic-ai-gateway<br/>(Repository Root)"]
    
    subgraph TypeScript["TypeScript Workspaces (npm)"]
        Gateway["gateway/<br/>@pydantic/ai-gateway"]
        Deploy["deploy/<br/>pydantic-gateway-deploy"]
    end
    
    subgraph Python["Python Workspaces (uv)"]
        ProxyVCR["proxy-vcr/<br/>proxy-vcr"]
        Examples["examples/<br/>examples"]
    end
    
    subgraph RootFiles["Root Configuration Files"]
        PackageLock["package-lock.json"]
        PyProject["pyproject.toml"]
        UVLock["uv.lock"]
    end
    
    Root --> Gateway
    Root --> Deploy
    Root --> ProxyVCR
    Root --> Examples
    Root --> PackageLock
    Root --> PyProject
    Root --> UVLock
    
    PackageLock -.->|"defines workspaces"| Gateway
    PackageLock -.->|"defines workspaces"| Deploy
    PyProject -.->|"defines members"| ProxyVCR
    PyProject -.->|"defines members"| Examples
```

**Sources:** [package-lock.json:11-14](), [pyproject.toml:13-14]()

---

## TypeScript Workspaces

The TypeScript portion of the monorepo uses **npm workspaces** for dependency management and is configured at the repository root via [package-lock.json:11-14]().

### Gateway Workspace

The `gateway/` workspace contains the core gateway runtime that executes as a Cloudflare Worker.

| Directory | Purpose |
|-----------|---------|
| `gateway/src/` | Core gateway logic including request processing, authentication, and routing |
| `gateway/src/providers/` | Provider implementations (`OpenAIProvider`, `AnthropicProvider`, etc.) |
| `gateway/src/otel/` | OpenTelemetry integration for tracing and metrics |
| `gateway/test/` | Test suite using Vitest |

**Key Characteristics:**

- **Package name:** `@pydantic/ai-gateway` [gateway/package.json:2]()
- **Entry point:** `src/index.ts` [gateway/package.json:5]()
- **Primary dependencies:**
  - `@opentelemetry/api` and `@opentelemetry/exporter-trace-otlp-http` for observability [gateway/package.json:11-12]()
  - `@pydantic/genai-prices` for cost calculation [gateway/package.json:14]()
  - `@pydantic/logfire-api` for Logfire integration [gateway/package.json:15]()
  - `eventsource-parser` for streaming support [gateway/package.json:16]()
  - `ts-pattern` for type-safe pattern matching [gateway/package.json:18]()
- **Dev dependencies:** Client SDKs for testing (`openai`, `@anthropic-ai/sdk`, `@google/genai`, `groq-sdk`, `@aws-sdk/client-bedrock-runtime`) [gateway/package.json:20-26]()

**Gateway Directory Structure Diagram**

```mermaid
graph LR
    GatewayRoot["gateway/"]
    
    GatewaySrc["src/"]
    GatewayTest["test/"]
    GatewayPkg["package.json"]
    
    SrcIndex["index.ts"]
    SrcProviders["providers/"]
    SrcOtel["otel/"]
    SrcDb["db/"]
    SrcMiddleware["middleware/"]
    
    ProvidersDefault["DefaultProviderProxy"]
    ProvidersOpenAI["OpenAIProvider"]
    ProvidersAnthropic["AnthropicProvider"]
    ProvidersGoogle["GoogleVertexProvider"]
    ProvidersGroq["GroqProvider"]
    ProvidersBedrock["BedrockProvider"]
    
    GatewayRoot --> GatewaySrc
    GatewayRoot --> GatewayTest
    GatewayRoot --> GatewayPkg
    
    GatewaySrc --> SrcIndex
    GatewaySrc --> SrcProviders
    GatewaySrc --> SrcOtel
    GatewaySrc --> SrcDb
    GatewaySrc --> SrcMiddleware
    
    SrcProviders --> ProvidersDefault
    SrcProviders --> ProvidersOpenAI
    SrcProviders --> ProvidersAnthropic
    SrcProviders --> ProvidersGoogle
    SrcProviders --> ProvidersGroq
    SrcProviders --> ProvidersBedrock
```

**Sources:** [gateway/package.json:1-28](), [package-lock.json:39-61]()

### Deploy Workspace

The `deploy/` workspace provides deployment configuration and integration testing infrastructure.

| Directory | Purpose |
|-----------|---------|
| `deploy/` | Root workspace directory |
| `deploy/example.config.ts` | TypeScript configuration schema and examples |
| `deploy/test/` | Integration tests for deployment scenarios |

**Key Characteristics:**

- **Package name:** `pydantic-gateway-deploy` [package-lock.json:26]()
- **Primary dependencies:**
  - `@pydantic/logfire-api` and `@pydantic/logfire-cf-workers` for observability [package-lock.json:31-32]()
- **Dev dependencies:**
  - `openai` client for testing [package-lock.json:35]()
  - `wrangler` for Cloudflare Workers deployment [package-lock.json:36]()

**Sources:** [package-lock.json:26-37]()

---

## Python Workspaces

The Python portion of the monorepo uses **uv workspaces** for dependency management, configured in [pyproject.toml:13-14]().

### proxy-vcr Workspace

The `proxy-vcr/` workspace contains a Python-based HTTP proxy server that records and replays AI provider API interactions for deterministic testing.

| Directory | Purpose |
|-----------|---------|
| `proxy-vcr/proxy_vcr/` | Starlette-based proxy server implementation |
| `proxy-vcr/proxy_vcr/cassettes/` | YAML cassettes containing recorded API responses |

**Key Characteristics:**

- **Package name:** `proxy-vcr` [proxy-vcr/pyproject.toml:6]()
- **Build backend:** `uv_build` [proxy-vcr/pyproject.toml:3]()
- **Core dependencies:**
  - `starlette` and `uvicorn` for HTTP server [proxy-vcr/pyproject.toml:17-18]()
  - `vcrpy` for request/response recording [proxy-vcr/pyproject.toml:20]()
  - `httpx` for HTTP client functionality [proxy-vcr/pyproject.toml:13]()
  - `google-auth` for Google Vertex AI authentication [proxy-vcr/pyproject.toml:11]()
  - `openai` SDK for testing [proxy-vcr/pyproject.toml:14]()
  - `watchfiles` for development hot-reload [proxy-vcr/pyproject.toml:21]()

**Sources:** [proxy-vcr/pyproject.toml:1-27](), [uv.lock:10-13]()

### Examples Workspace

The `examples/` workspace contains usage examples and demonstration code for the gateway.

**Characteristics:**

- **Package name:** `examples` [uv.lock:11]()
- Member of the uv workspace [pyproject.toml:14]()

**Sources:** [pyproject.toml:14](), [uv.lock:11]()

---

## Dependency Management

### TypeScript Dependencies

TypeScript dependencies are managed via **npm** with a unified lock file at the repository root.

**Root-Level Dev Dependencies:**

| Package | Purpose |
|---------|---------|
| `@biomejs/biome` | TypeScript linting and formatting [package-lock.json:16]() |
| `@cloudflare/vitest-pool-workers` | Vitest integration for Cloudflare Workers testing [package-lock.json:17]() |
| `@cloudflare/workers-types` | TypeScript type definitions for Cloudflare Workers [package-lock.json:18]() |
| `vitest` | Test framework [package-lock.json:20]() |

**Workspace-Specific Dependencies:**

The gateway and deploy workspaces declare their own dependencies, which are hoisted to the root `node_modules/` where possible. Notable shared dependencies include:

- **OpenTelemetry packages:** Multiple workspaces use OpenTelemetry for observability [gateway/package.json:11-13]()
- **Logfire packages:** Both workspaces integrate with Pydantic Logfire [package-lock.json:31-32]()

**Sources:** [package-lock.json:1-25](), [gateway/package.json:10-26](), [package-lock.json:26-37]()

### Python Dependencies

Python dependencies are managed via **uv** with a unified lock file at [uv.lock:1-8]().

**Root-Level Dev Dependencies:**

| Package | Purpose |
|---------|---------|
| `pyright` | Python type checking [pyproject.toml:7]() |
| `ruff` | Python linting and formatting [pyproject.toml:7]() |

**Workspace Resolution:**

The uv lock file uses **resolution markers** to handle platform-specific dependencies:

```toml
resolution-markers = [
    "platform_python_implementation != 'PyPy'",
    "platform_python_implementation == 'PyPy'",
]
```

This enables correct dependency resolution across different Python implementations. [uv.lock:4-7]()

**Workspace Members:**

The lock file tracks dependencies for all Python workspace members:

```toml
members = [
    "examples",
    "proxy-vcr",
    "pydantic-ai-gateway",
]
```

[uv.lock:10-14]()

**Sources:** [pyproject.toml:1-14](), [uv.lock:1-14](), [proxy-vcr/pyproject.toml:10-22]()

---

## Build and Development Tooling

### TypeScript Tooling

**Code Quality:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **@biomejs/biome** | Linting and formatting | Root-level [package-lock.json:922-947]() |
| **tsgo** (TypeScript compiler) | Type checking | Used in `typecheck` scripts [gateway/package.json:7]() |

**Testing:**

| Tool | Purpose |
|------|---------|
| **Vitest** | Unit and integration testing framework [package-lock.json:20]() |
| **@cloudflare/vitest-pool-workers** | Cloudflare Workers test environment [package-lock.json:17]() |

**Deployment:**

| Tool | Purpose |
|------|---------|
| **Wrangler** | Cloudflare Workers CLI for deployment [package-lock.json:36]() |

**NPM Scripts:**

Gateway workspace [gateway/package.json:6-9]():
- `typecheck`: Run TypeScript type checking on source and tests
- `test`: Execute Vitest test suite with verbose reporting

**Sources:** [gateway/package.json:6-9](), [package-lock.json:16-20](), [package-lock.json:922-947]()

### Python Tooling

**Code Quality:**

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Ruff** | Fast Python linter | [pyproject.toml:16-32]() |
| **Pyright** | Static type checker | [pyproject.toml:34-43]() |

**Ruff Configuration:**

```toml
[tool.ruff]
line-length = 120
target-version = "py312"

[tool.ruff.lint]
extend-select = ["Q", "RUF100", "C90", "UP", "I"]
flake8-quotes = { inline-quotes = "single", multiline-quotes = "double" }
isort = { combine-as-imports = true }
mccabe = { max-complexity = 18 }
```

[pyproject.toml:16-24]()

**Pyright Configuration:**

```toml
[tool.pyright]
pythonVersion = "3.12"
typeCheckingMode = "strict"
reportUnnecessaryTypeIgnoreComment = true
reportIgnoreCommentWithoutRule = true
reportUnusedParameter = true
reportIncompatibleUnannotatedOverride = true
reportImplicitAbstractClass = true
include = ["examples", "proxy-vcr"]
venv = ".venv"
```

[pyproject.toml:34-43]()

**Testing:**

| Tool | Purpose |
|------|---------|
| **pytest** | Python test framework (implicit) |
| **VCR.py** | HTTP interaction recording [proxy-vcr/pyproject.toml:20]() |

**Sources:** [pyproject.toml:6-43](), [proxy-vcr/pyproject.toml:10-22]()

---

## File Organization Patterns

**Configuration Files by Location:**

```mermaid
graph TB
    subgraph Root["Root Configuration"]
        PackageLock["package-lock.json<br/>(npm workspaces)"]
        PyProject["pyproject.toml<br/>(uv workspaces, ruff, pyright)"]
        UVLock["uv.lock<br/>(Python dependencies)"]
    end
    
    subgraph GatewayWS["gateway/"]
        GatewayPkg["package.json<br/>(gateway workspace config)"]
    end
    
    subgraph DeployWS["deploy/"]
        DeployConfig["example.config.ts<br/>(deployment config schema)"]
    end
    
    subgraph ProxyWS["proxy-vcr/"]
        ProxyPyProject["pyproject.toml<br/>(proxy-vcr config)"]
    end
    
    Root --> GatewayWS
    Root --> DeployWS
    Root --> ProxyWS
```

**TypeScript Source Code Structure:**

```mermaid
graph TB
    subgraph Gateway["gateway/src/"]
        IndexTS["index.ts<br/>(exports)"]
        GatewayFetch["gatewayFetch<br/>(entry point)"]
        ApiKeyAuth["apiKeyAuth<br/>(authentication)"]
        
        subgraph Providers["providers/"]
            DefaultProxy["DefaultProviderProxy<br/>(base class)"]
            OpenAI["OpenAIProvider"]
            Anthropic["AnthropicProvider"]
            Google["GoogleVertexProvider"]
            Groq["GroqProvider"]
            Bedrock["BedrockProvider"]
        end
        
        subgraph OTel["otel/"]
            OTelExport["OpenTelemetry exports"]
            GenAIAttrs["GenAI semantic conventions"]
        end
        
        subgraph DB["db/"]
            KeysDb["KeysDb interface"]
            KeysDbD1["KeysDbD1 implementation"]
            LimitDb["LimitDb interface"]
            LimitDbD1["LimitDbD1 implementation"]
        end
    end
    
    IndexTS -.->|"exports"| GatewayFetch
    IndexTS -.->|"exports"| ApiKeyAuth
    GatewayFetch --> ApiKeyAuth
    GatewayFetch --> Providers
    Providers --> DefaultProxy
    DefaultProxy -.->|"extended by"| OpenAI
    DefaultProxy -.->|"extended by"| Anthropic
    DefaultProxy -.->|"extended by"| Google
    DefaultProxy -.->|"extended by"| Groq
    DefaultProxy -.->|"extended by"| Bedrock
```

**Sources:** [gateway/package.json:5](), file structure inferred from [package-lock.json:39-61]()

---

## Relationship Between Workspaces

**Workspace Interaction Diagram**

```mermaid
graph TB
    subgraph Testing["Test Infrastructure"]
        ProxyVCR["proxy-vcr<br/>(Python HTTP proxy)"]
        Cassettes["cassettes/<br/>(YAML recordings)"]
    end
    
    subgraph Gateway["Gateway Runtime"]
        GatewayWS["gateway/<br/>(TypeScript Worker)"]
        Providers["Provider implementations"]
    end
    
    subgraph Deployment["Deployment"]
        DeployWS["deploy/<br/>(Config & integration tests)"]
        Wrangler["Cloudflare Wrangler"]
    end
    
    subgraph Examples["Examples"]
        ExamplesWS["examples/<br/>(Usage demonstrations)"]
    end
    
    ProxyVCR -->|"proxies requests during tests"| Providers
    ProxyVCR -->|"records to"| Cassettes
    Cassettes -->|"replays from"| ProxyVCR
    
    GatewayWS -->|"tested via"| ProxyVCR
    DeployWS -->|"deploys"| GatewayWS
    DeployWS -->|"uses"| Wrangler
    ExamplesWS -.->|"demonstrates"| GatewayWS
```

**Key Interactions:**

1. **Testing Flow:** The `gateway/` workspace's tests route provider requests through `proxy-vcr/`, which records responses to cassettes for deterministic replay
2. **Deployment Flow:** The `deploy/` workspace provides configuration and uses Wrangler to deploy the `gateway/` workspace to Cloudflare Workers
3. **Development Flow:** The `examples/` workspace demonstrates usage patterns that can be tested against either the deployed gateway or local development setup

**Sources:** [package-lock.json:11-14](), [pyproject.toml:13-14](), [proxy-vcr/pyproject.toml:1-27]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This page guides you through setting up and deploying your first Pydantic AI Gateway instance. You'll learn how to install dependencies, create a basic configuration file, deploy to Cloudflare Workers, and make your first API call through the gateway.

For detailed configuration options, see [Configuration Reference](#3). For information about the provider abstraction system, see [Provider System](#5). For development and testing workflows, see [Testing and Development](#9).

---

## Overview

The Pydantic AI Gateway is deployed as a Cloudflare Worker that proxies AI API requests to multiple providers while providing cost tracking, spending limits, and observability. The setup process involves:

1. Installing dependencies and generating TypeScript types
2. Creating a configuration file that defines projects, users, API keys, and providers
3. Deploying the worker to Cloudflare with D1 database and KV store
4. Connecting AI client SDKs to your gateway endpoint

---

## Prerequisites

Before starting, ensure you have:

| Requirement | Purpose |
|------------|---------|
| **Cloudflare Account** | Free account at cloudflare.com for Workers, D1, and KV |
| **Node.js 18+** | Runtime for TypeScript development and build tools |
| **npm** | Package manager (included with Node.js) |
| **Wrangler CLI** | Cloudflare's Workers deployment tool |
| **AI Provider API Keys** | At least one provider key (OpenAI, Anthropic, Google, etc.) |

Sources: [CLAUDE.md:1-64]()

---

## Installation Steps

### 1. Clone and Install Dependencies

```bash
git clone https://github.com/pydantic/pydantic-ai-gateway
cd pydantic-ai-gateway
make install
```

The `make install` command installs npm dependencies for both the `gateway` and `deploy` workspaces, sets up Python dependencies for the VCR proxy tool, and configures pre-commit hooks.

### 2. Generate TypeScript Types

```bash
npm run typegen
```

This generates TypeScript type definitions from your Cloudflare bindings (D1, KV) defined in `wrangler.toml`. The types are written to `.wrangler/types/env.d.ts` and enable proper type checking for your configuration.

Sources: [CLAUDE.md:24-27]()

---

## Repository Structure

The gateway is organized as a monorepo with specialized workspaces:

```mermaid
graph TB
    Root["pydantic-ai-gateway<br/>(Repository Root)"]
    
    Gateway["gateway/<br/>@pydantic/ai-gateway<br/>(Core Library)"]
    GatewaySrc["gateway/src/<br/>gatewayFetch, apiKeyAuth,<br/>DefaultProviderProxy"]
    GatewayTest["gateway/test/<br/>Unit Tests"]
    
    Deploy["deploy/<br/>Cloudflare Workers<br/>(Deployment)"]
    DeployConfig["deploy/config.ts<br/>Config&lt;ProviderKeys&gt;"]
    DeployIndex["deploy/src/index.ts<br/>Worker Entry Point"]
    DeployWrangler["deploy/wrangler.toml<br/>D1, KV, Environment"]
    
    Examples["examples/<br/>Python Usage Examples"]
    ProxyVCR["proxy-vcr/<br/>Test Recording Proxy"]
    
    Root --> Gateway
    Root --> Deploy
    Root --> Examples
    Root --> ProxyVCR
    
    Gateway --> GatewaySrc
    Gateway --> GatewayTest
    
    Deploy --> DeployConfig
    Deploy --> DeployIndex
    Deploy --> DeployWrangler
```

**Workspace Roles:**

- **`gateway/`**: Core library that can be imported independently. Contains the `gatewayFetch` entry point, authentication logic, provider implementations, and database abstractions.
- **`deploy/`**: Cloudflare Workers wrapper that instantiates the gateway with your configuration, D1 database, and KV store.
- **`examples/`**: Python scripts demonstrating how to connect various AI SDKs to the gateway.
- **`proxy-vcr/`**: HTTP recording proxy used for deterministic integration tests.

Sources: [CLAUDE.md:11-21](), [deploy/example.config.ts:1-106](), [gateway/src/index.ts:1-95]()

---

## Configuration Architecture

The configuration system defines the organizational hierarchy and provider mappings at build time:

```mermaid
graph LR
    subgraph "Configuration File (deploy/config.ts)"
        Config["Config&lt;ProviderKeys&gt;"]
        Projects["projects: Record&lt;number, Project&gt;"]
        Providers["providers: Record&lt;ProviderKeys, ProviderConfig&gt;"]
        RoutingGroups["routingGroups?: Record&lt;string, RouteSpec[]&gt;"]
        ApiKeys["apiKeys: Record&lt;string, ApiKeyConfig&gt;"]
    end
    
    subgraph "Runtime Components"
        GatewayFetch["gatewayFetch()"]
        ApiKeyAuth["apiKeyAuth()"]
        KeysDbD1["KeysDbD1"]
        LimitDbD1["LimitDbD1"]
        ProviderProxy["DefaultProviderProxy"]
    end
    
    subgraph "Cloudflare Infrastructure"
        D1["D1 Database<br/>(limitsDB)"]
        KV["KV Store<br/>(KV)"]
    end
    
    Config --> Projects
    Config --> Providers
    Config --> RoutingGroups
    Config --> ApiKeys
    
    Projects --> ApiKeys
    ApiKeys --> Providers
    Providers --> RoutingGroups
    
    Config -.->|"build time"| GatewayFetch
    GatewayFetch --> ApiKeyAuth
    ApiKeyAuth --> KeysDbD1
    ApiKeyAuth --> LimitDbD1
    GatewayFetch --> ProviderProxy
    
    KeysDbD1 --> D1
    LimitDbD1 --> D1
    ApiKeyAuth --> KV
```

The configuration uses a three-tier hierarchy:
1. **Projects** - Top-level organizational unit with OpenTelemetry settings and spending limits
2. **Users** - Members of a project with their own spending limits
3. **API Keys** - Authentication credentials tied to a user/project with provider access control

Sources: [deploy/example.config.ts:14-106](), [gateway/src/index.ts:32-44]()

---

## Creating Your First Configuration

### 1. Generate an API Key Hash

The gateway uses `paig_` prefixed API keys. Generate your first key:

```bash
npm run generate-api-key
```

This outputs a hashed key string like `paig_1a2b3c4d5e6f...`. Copy this value - you'll use it in your config file.

### 2. Create Configuration File

Create `deploy/config.ts` with this minimal configuration:

```typescript
import { env } from 'cloudflare:workers'
import type { Config } from '@deploy/types'

type ProviderKeys = 'openai' | 'anthropic'

export const config: Config<ProviderKeys> = {
  projects: {
    1: {
      name: 'my-project',
      otel: {
        writeToken: env.LOGFIRE_TOKEN, // Optional: for observability
      },
      users: {
        2: {
          name: 'default-user',
          spendingLimitMonthly: 100, // $100/month limit
        },
      },
      spendingLimitMonthly: 500, // $500/month project limit
    },
  },
  providers: {
    openai: {
      providerId: 'openai',
      baseUrl: 'https://api.openai.com/v1',
      injectCost: true,
      credentials: env.OPENAI_API_KEY,
    },
    anthropic: {
      providerId: 'anthropic',
      baseUrl: 'https://api.anthropic.com',
      injectCost: true,
      credentials: env.ANTHROPIC_API_KEY,
    },
  },
  apiKeys: {
    'paig_1a2b3c4d5e6f...': { // Replace with your generated key
      id: 3,
      project: 1,
      user: 2,
      providers: ['openai', 'anthropic'],
      spendingLimitMonthly: 50, // $50/month key limit
    },
  },
}
```

**Configuration Elements:**

| Element | Description | Required |
|---------|-------------|----------|
| `projects` | Organizational units with OTel config and limits | Yes |
| `users` | Project members with individual spending limits | No |
| `providers` | AI provider configurations (baseUrl, credentials) | Yes |
| `apiKeys` | Authentication keys with provider access control | Yes |
| `routingGroups` | Load balancing and fallback groups | No |

Sources: [deploy/example.config.ts:14-106](), [deploy/test.config.ts:6-76]()

---

## Environment Variables

Set up your environment secrets in `deploy/.dev.vars` (local) and via Wrangler secrets (production):

```bash
# deploy/.dev.vars
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
LOGFIRE_TOKEN=pylf_...
```

For production deployment:

```bash
npx wrangler secret put OPENAI_API_KEY
npx wrangler secret put ANTHROPIC_API_KEY
npx wrangler secret put LOGFIRE_TOKEN
```

Sources: [deploy/example.config.ts:49-69]()

---

## Local Development

Run the gateway locally with Wrangler's development server:

```bash
cd deploy
npx wrangler dev
```

This starts a local server at `http://localhost:8787` with:
- Hot module reloading on code changes
- Local D1 database (SQLite)
- Local KV store simulation
- Full access to Cloudflare Workers APIs

**Testing the Local Gateway:**

```bash
curl http://localhost:8787/
# Returns ASCII art banner and gateway info

curl http://localhost:8787/openai/chat/completions \
  -H "Authorization: paig_1a2b3c4d5e6f..." \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

Sources: [gateway/src/index.ts:71-94](), [deploy/test/index.spec.ts:69-99]()

---

## Deploying to Production

### 1. Create Cloudflare Resources

Set up D1 database and KV namespace:

```bash
cd deploy

# Create D1 database
npx wrangler d1 create pydantic-ai-gateway-limits

# Create KV namespace
npx wrangler kv namespace create pydantic-ai-gateway-kv

# Apply database schema
npx wrangler d1 execute pydantic-ai-gateway-limits --file=../gateway/limits-schema.sql
```

### 2. Update wrangler.toml

Update `deploy/wrangler.toml` with your resource IDs:

```toml
[[d1_databases]]
binding = "limitsDB"
database_name = "pydantic-ai-gateway-limits"
database_id = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"

[[kv_namespaces]]
binding = "KV"
id = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### 3. Deploy Worker

```bash
npx wrangler deploy
```

Your gateway is now live at `https://your-worker.your-subdomain.workers.dev`.

Sources: [deploy/test/index.spec.ts:1-100](), [gateway/src/index.ts:32-44]()

---

## Making Your First Request

### Request Flow Through Gateway

```mermaid
sequenceDiagram
    participant Client as "AI Client SDK<br/>(OpenAI, Anthropic)"
    participant Worker as "gatewayFetch()<br/>Cloudflare Worker"
    participant Auth as "apiKeyAuth()<br/>Authentication"
    participant KV as "KV Store<br/>Cache"
    participant D1 as "D1 Database<br/>Limits & Keys"
    participant Proxy as "DefaultProviderProxy<br/>Provider Logic"
    participant Provider as "AI Provider API<br/>(OpenAI, etc.)"
    
    Client->>Worker: "POST /openai/chat/completions<br/>Authorization: paig_xxx"
    Worker->>Auth: "Validate API key"
    Auth->>KV: "Check cache"
    
    alt "Cache hit"
        KV-->>Auth: "ApiKeyInfo"
    else "Cache miss"
        Auth->>D1: "Query keyStatus table"
        D1-->>Auth: "ApiKeyInfo"
        Auth->>KV: "Cache for 30 days"
    end
    
    Auth->>D1: "Check spending limits<br/>(key/user/project)"
    
    alt "Within limits"
        D1-->>Worker: "Authorized"
        Worker->>Proxy: "dispatch(request)"
        Proxy->>Provider: "Forward with provider credentials"
        Provider-->>Proxy: "Response + token usage"
        Proxy->>D1: "Record spend"
        Proxy-->>Client: "Response with cost estimate"
    else "Limit exceeded"
        D1-->>Worker: "403 Forbidden"
        Worker-->>Client: "Spending limit exceeded"
    end
```

Sources: [gateway/src/index.ts:46-69](), [gateway/src/auth.ts:8-60]()

---

## Example: OpenAI SDK Integration

### Python with OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(
    api_key="paig_1a2b3c4d5e6f...",  # Your gateway API key
    base_url="https://your-worker.workers.dev/openai"
)

response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "user", "content": "What is 2+2?"}
    ]
)

print(response.choices[0].message.content)
# Cost estimate injected in response.usage if injectCost=true
print(response.usage)
```

### TypeScript with OpenAI SDK

```typescript
import OpenAI from 'openai';

const client = new OpenAI({
  apiKey: 'paig_1a2b3c4d5e6f...',
  baseURL: 'https://your-worker.workers.dev/openai'
});

const completion = await client.chat.completions.create({
  model: 'gpt-4',
  messages: [
    { role: 'user', content: 'What is 2+2?' }
  ]
});

console.log(completion.choices[0].message.content);
console.log(completion.usage); // Includes cost estimate
```

Sources: [deploy/test/index.spec.ts:69-99](), [deploy/example.config.ts:40-49]()

---

## Example: cURL Request

For testing or debugging, use cURL directly:

```bash
curl https://your-worker.workers.dev/openai/chat/completions \
  -H "Authorization: paig_1a2b3c4d5e6f..." \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [
      {"role": "user", "content": "Hello, world!"}
    ]
  }'
```

The response includes:
- Standard OpenAI API response format
- Token usage counts (input, output, cached)
- Cost estimate in USD (if `injectCost: true`)

Sources: [gateway/src/index.ts:71-94]()

---

## URL Path Structure

The gateway routes requests based on the URL path:

| Path Pattern | Provider | Example |
|--------------|----------|---------|
| `/openai/*` | Maps to `providers.openai` | `/openai/chat/completions` |
| `/anthropic/*` | Maps to `providers.anthropic` | `/anthropic/v1/messages` |
| `/google-vertex/*` | Maps to `providers.google-vertex` | `/google-vertex/models` |
| `/groq/*` | Maps to `providers.groq` | `/groq/openai/v1/chat/completions` |
| `/bedrock/*` | Maps to `providers.bedrock` | `/bedrock/model/anthropic.claude-3` |

The first path segment (e.g., `openai`) must match a key in your `config.providers` object. The gateway extracts this, looks up the provider configuration, and forwards the remaining path to the provider's `baseUrl`.

Sources: [deploy/example.config.ts:39-70](), [deploy/test.config.ts:24-61]()

---

## Verifying Your Setup

### 1. Check Gateway Health

```bash
curl https://your-worker.workers.dev/
```

Should return ASCII art banner with git SHA and GitHub link.

### 2. Test Authentication

```bash
# Valid key should proxy to provider
curl https://your-worker.workers.dev/openai/models \
  -H "Authorization: paig_1a2b3c4d5e6f..."

# Invalid key should return 401
curl https://your-worker.workers.dev/openai/models \
  -H "Authorization: invalid-key"
```

### 3. Verify Spending Tracking

Make a few requests, then check the D1 database:

```bash
npx wrangler d1 execute pydantic-ai-gateway-limits --command \
  "SELECT * FROM spend WHERE entityType='key' ORDER BY scopeInterval DESC LIMIT 5"
```

You should see spend records for your API key with different time scopes (daily, weekly, monthly, total).

Sources: [gateway/src/index.ts:71-94](), [deploy/test/index.spec.ts:54-99]()

---

## Next Steps

Now that your gateway is running:

1. **Add more providers** - See [Provider Configuration](#3.3) for OpenAI, Anthropic, Google Vertex, Groq, and Bedrock setup
2. **Configure routing groups** - See [Routing Groups](#3.4) for load balancing and failover
3. **Set up observability** - See [OpenTelemetry Integration](#7.1) for Logfire or other OTel backends
4. **Understand spending limits** - See [Rate Limiting and Spending Limits](#4.3) for multi-level limit enforcement
5. **Run tests** - See [Testing and Development](#9) for running the test suite and VCR proxy

Sources: [deploy/example.config.ts:1-106]()

---

## Troubleshooting

### "Unauthorized - Key not found"

- Verify your API key is correctly copied to `config.apiKeys`
- Ensure the key starts with `paig_`
- Check that `wrangler deploy` completed successfully

### "Unauthorized - Invalid provider"

- Verify the URL path matches a key in `config.providers`
- Check that your API key's `providers` array includes the provider you're trying to access
- Example: If calling `/openai/...`, ensure `'openai'` is in the key's `providers` list

### "403 Forbidden - Spending limit exceeded"

- Check your spending limits at key, user, and project levels
- Query the D1 database to see current spend: `SELECT * FROM spend WHERE entityId=<your-key-id>`
- Spending limits reset automatically based on the scope (daily at midnight, weekly on Monday, monthly on 1st)

### Provider Request Fails

- Verify your provider credentials are set correctly in environment variables
- Check the provider's `baseUrl` in your config matches the actual API endpoint
- Review Cloudflare Workers logs: `npx wrangler tail`

Sources: [gateway/src/auth.ts:8-128](), [deploy/test/index.spec.ts:54-67]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/package.json](gateway/package.json)
- [package-lock.json](package-lock.json)
- [proxy-vcr/pyproject.toml](proxy-vcr/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers the installation and setup of the Pydantic AI Gateway development environment, including both the TypeScript gateway runtime and optional Python testing infrastructure. For configuration after installation, see [Basic Configuration](#2.2). For deployment to Cloudflare Workers, see the deployment documentation.

## Prerequisites

The Pydantic AI Gateway requires specific runtime versions and tools. The following table summarizes the required software:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Node.js | 20.19.0 | TypeScript runtime and package management |
| npm | (bundled with Node.js) | TypeScript dependency management |
| uv | Latest | Python package management (optional, for testing) |
| Python | 3.12 | VCR proxy and examples (optional) |
| Wrangler CLI | Latest | Cloudflare Workers deployment |

Sources: [package-lock.json:22-24](), [pyproject.toml:4]()

### Node.js and npm

The gateway requires **Node.js version 20.19.0 or higher**. This is enforced in the package lock file and ensures compatibility with Cloudflare Workers runtime and modern TypeScript features.

Install Node.js from [nodejs.org](https://nodejs.org/) or use a version manager like `nvm`:

```bash
nvm install 20.19.0
nvm use 20.19.0
```

Sources: [package-lock.json:22-24]()

### Python and uv (Optional)

If you plan to run integration tests with the VCR proxy or work with the Python examples, you'll need **Python 3.12 or higher** and the `uv` package manager:

```bash
# Install uv (see https://docs.astral.sh/uv/getting-started/installation/)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Verify Python version
python --version  # Should be 3.12+
```

Sources: [pyproject.toml:4](), [proxy-vcr/pyproject.toml:1-27]()

## Repository Structure

The Pydantic AI Gateway is organized as a monorepo with multiple workspaces:

```mermaid
graph TB
    Root["Repository Root<br/>(pydantic-ai-gateway)"]
    
    subgraph "TypeScript Workspaces"
        Gateway["gateway/<br/>@pydantic/ai-gateway<br/>Core gateway logic"]
        Deploy["deploy/<br/>pydantic-gateway-deploy<br/>Configuration & deployment"]
    end
    
    subgraph "Python Workspaces"
        ProxyVCR["proxy-vcr/<br/>Testing proxy server"]
        Examples["examples/<br/>Usage examples"]
    end
    
    Root --> Gateway
    Root --> Deploy
    Root --> ProxyVCR
    Root --> Examples
    
    PackageLock["package-lock.json<br/>TypeScript dependencies"]
    UVLock["uv.lock<br/>Python dependencies"]
    
    Root --> PackageLock
    Root --> UVLock
```

**Workspace Dependencies**

```mermaid
graph LR
    Deploy["deploy workspace"] -->|uses| Gateway["gateway workspace"]
    Examples["examples workspace"] -->|uses| ProxyVCR["proxy-vcr workspace"]
    Tests["gateway tests"] -.->|optional| ProxyVCR
```

Sources: [package-lock.json:11-13](), [pyproject.toml:13-14](), [uv.lock:9-14]()

## Installing TypeScript Dependencies

### Step 1: Clone and Initialize

```bash
# Clone the repository
git clone https://github.com/pydantic/pydantic-ai-gateway.git
cd pydantic-ai-gateway

# Install all workspace dependencies
npm install
```

This command installs dependencies for:
- **Root workspace**: Development tools (`@biomejs/biome`, `vitest`, `@cloudflare/vitest-pool-workers`, `@cloudflare/workers-types`)
- **gateway workspace**: Core dependencies and provider SDKs
- **deploy workspace**: Deployment utilities

Sources: [package-lock.json:1-62]()

### Step 2: Gateway Workspace Dependencies

The `gateway` workspace contains the core AI Gateway implementation. Its dependencies are automatically installed by the root `npm install`, but understanding them is useful:

**Production Dependencies** (automatically installed):
- `@opentelemetry/api`, `@opentelemetry/exporter-trace-otlp-http`, `@opentelemetry/resources` - Observability
- `@pydantic/genai-prices` - Cost calculation
- `@pydantic/logfire-api`, `@pydantic/logfire-cf-workers` - Logging
- `eventsource-parser` - Server-sent events parsing
- `mime-types` - Content type handling
- `ts-pattern` - Pattern matching

**Development Dependencies** (for testing):
- `@anthropic-ai/sdk` - Anthropic client
- `@aws-sdk/client-bedrock-runtime` - AWS Bedrock client
- `@google/genai` - Google Gemini client
- `groq-sdk` - Groq client
- `openai` - OpenAI client

Sources: [gateway/package.json:10-27](), [package-lock.json:39-61]()

### Verification

Verify the TypeScript installation:

```bash
# Run type checking
npm run typecheck

# Run tests (without VCR proxy)
npm test
```

The `typecheck` script runs TypeScript compiler in no-emit mode for both the gateway and test directories.

Sources: [gateway/package.json:7-8]()

## Installing Python Dependencies (Optional)

The Python components are only required if you want to:
- Run integration tests with recorded API responses (VCR proxy)
- Work with the Python examples
- Develop new provider integrations with test recording

### Step 1: Initialize Python Environment

```bash
# Create and sync Python dependencies
uv sync
```

This creates a virtual environment and installs:
- **proxy-vcr**: HTTP proxy with VCR recording/playback capabilities
- **examples**: Sample code and utilities

Sources: [uv.lock:1-14]()

### Step 2: Proxy-VCR Dependencies

The `proxy-vcr` workspace provides a Starlette-based HTTP proxy that records and replays AI provider interactions:

| Package | Purpose |
|---------|---------|
| `starlette`, `uvicorn`, `httptools`, `uvloop` | ASGI server infrastructure |
| `vcrpy` | HTTP interaction recording/playback |
| `httpx`, `openai` | HTTP client and API testing |
| `google-auth` | Google Cloud authentication |
| `pydantic-settings` | Configuration management |
| `rich` | Terminal output formatting |
| `watchfiles` | File watching for auto-reload |

Sources: [proxy-vcr/pyproject.toml:10-22]()

### Verification

Verify the Python installation:

```bash
# Activate the virtual environment (if not auto-activated)
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows

# Run the proxy-vcr server (for testing)
cd proxy-vcr
python -m proxy_vcr.main
```

The proxy should start on `http://localhost:8787` by default.

## Development Tools Setup

### Code Quality Tools

The repository uses several code quality tools that are automatically installed:

**TypeScript (via npm)**:
- `@biomejs/biome` - Linting and formatting
- `@cloudflare/vitest-pool-workers` - Workers-specific testing
- `vitest` - Unit testing framework

**Python (via uv)**:
- `pyright` - Type checking
- `ruff` - Linting and formatting

Sources: [package-lock.json:15-21](), [pyproject.toml:7]()

### Editor Configuration

The repository includes configuration for:
- **Biome** (TypeScript): Configured in `biome.json`
- **Ruff** (Python): Configured in `pyproject.toml` lines 16-32
- **Pyright** (Python): Configured in `pyproject.toml` lines 34-43

Most editors can automatically detect these configurations.

## Installation Flow Diagram

```mermaid
graph TB
    Start["Start Installation"]
    
    CheckNode{"Node.js<br/>20.19.0+<br/>installed?"}
    InstallNode["Install Node.js"]
    
    CloneRepo["Clone Repository"]
    NPMInstall["npm install"]
    
    CheckPython{"Need Python<br/>components?"}
    InstallUV["Install uv"]
    UVSync["uv sync"]
    
    Verify["Verify Installation<br/>npm run typecheck<br/>npm test"]
    Done["Installation Complete"]
    
    Start --> CheckNode
    CheckNode -->|No| InstallNode
    CheckNode -->|Yes| CloneRepo
    InstallNode --> CloneRepo
    
    CloneRepo --> NPMInstall
    
    NPMInstall --> CheckPython
    CheckPython -->|No| Verify
    CheckPython -->|Yes| InstallUV
    
    InstallUV --> UVSync
    UVSync --> Verify
    
    Verify --> Done
```

Sources: [package-lock.json:1-62](), [pyproject.toml:1-47](), [gateway/package.json:1-29](), [proxy-vcr/pyproject.toml:1-27]()

## Workspace-Specific Installation Commands

For targeted workspace operations:

```bash
# Install only gateway workspace dependencies
cd gateway
npm install

# Install only deploy workspace dependencies
cd deploy
npm install

# Install only Python proxy-vcr
cd proxy-vcr
uv sync --package proxy-vcr
```

However, using `npm install` from the root is recommended as it ensures consistent dependency resolution across all workspaces.

## Post-Installation Steps

After installation, you should:

1. **Configure the gateway**: See [Basic Configuration](#2.2) for creating a config file
2. **Set up Cloudflare credentials**: Required for D1 database and KV store access
3. **Obtain provider API keys**: For OpenAI, Anthropic, Google, etc.
4. **Initialize the database**: Create D1 database schema (covered in deployment docs)

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| `node` version mismatch | Use `nvm use 20.19.0` or update Node.js |
| `npm install` fails | Clear `node_modules` and `package-lock.json`, run `npm install` again |
| `uv sync` fails | Ensure Python 3.12+ is in PATH |
| TypeScript errors | Run `npm run typecheck` to see detailed errors |
| Missing provider SDKs | Run `npm install` in the `gateway` directory |

### Platform-Specific Notes

**macOS/Linux**:
```bash
# Ensure executable permissions
chmod +x node_modules/.bin/*
```

**Windows**:
- Use PowerShell or Windows Terminal for best compatibility
- Path separators are handled automatically by npm/uv

Sources: [package-lock.json:22-24](), [pyproject.toml:4]()

## Next Steps

After successful installation:
- **Configuration**: Proceed to [Basic Configuration](#2.2) to set up projects, API keys, and providers
- **Development**: Run `npm test` to execute the test suite
- **Deployment**: Configure Wrangler and deploy to Cloudflare Workers

---

# Page: Basic Configuration

# Basic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This page walks through creating a minimal configuration file for the Pydantic AI Gateway. The configuration defines the organizational structure (projects and users), AI provider credentials, and API keys that clients will use to access the gateway.

For comprehensive documentation of all configuration options, see [Configuration Reference](#3). For information about deploying the configured gateway, see the deployment documentation in your workspace.

---

## Configuration File Structure

The gateway configuration is defined in TypeScript using the `Config` type. The configuration file exports a `config` object that defines:

- **Projects**: Top-level organizational units with optional OpenTelemetry settings and spending limits
- **Providers**: AI service configurations (OpenAI, Anthropic, Google Vertex, etc.)
- **API Keys**: Client authentication tokens linked to projects and providers
- **Users**: Optional user entities under projects with individual spending limits
- **Routing Groups**: Optional load balancing and failover configurations

```mermaid
graph TB
    ConfigFile["config: Config&lt;ProviderKeys&gt;"]
    Projects["projects: Record&lt;number, Project&gt;"]
    Providers["providers: Record&lt;ProviderKeys, Provider&gt;"]
    ApiKeys["apiKeys: Record&lt;string, ApiKey&gt;"]
    RoutingGroups["routingGroups: Record&lt;string, Route[]&gt;"]
    
    Project["Project"]
    OtelSettings["otel?: OtelSettings"]
    Users["users?: Record&lt;number, User&gt;"]
    SpendingLimits["spendingLimit*?: number"]
    
    Provider["ProviderProxy"]
    ProviderId["providerId: ProviderID"]
    BaseUrl["baseUrl: string"]
    Credentials["credentials: string"]
    InjectCost["injectCost: boolean"]
    
    ApiKey["ApiKey"]
    KeyProject["project: number"]
    KeyUser["user?: number"]
    KeyProviders["providers: ProviderKeys[]"]
    KeyLimits["spendingLimit*?: number"]
    
    ConfigFile --> Projects
    ConfigFile --> Providers
    ConfigFile --> ApiKeys
    ConfigFile --> RoutingGroups
    
    Projects --> Project
    Project --> OtelSettings
    Project --> Users
    Project --> SpendingLimits
    
    Providers --> Provider
    Provider --> ProviderId
    Provider --> BaseUrl
    Provider --> Credentials
    Provider --> InjectCost
    
    ApiKeys --> ApiKey
    ApiKey --> KeyProject
    ApiKey --> KeyUser
    ApiKey --> KeyProviders
    ApiKey --> KeyLimits
```

**Sources:** [deploy/example.config.ts:1-105](), [gateway/src/types.ts:11-39](), [gateway/src/types.ts:59-81](), [gateway/src/types.ts:83-95]()

---

## Minimal Configuration Example

Here is the absolute minimum configuration needed to get started. This example defines one project, one provider (OpenAI), and one API key.

```typescript
import { env } from 'cloudflare:workers'
import type { Config } from '@deploy/types'

type ProviderKeys = 'openai'

export const config: Config<ProviderKeys> = {
  projects: {
    1: {
      name: 'default',
    },
  },
  providers: {
    openai: {
      providerId: 'openai',
      baseUrl: 'https://api.openai.com/v1',
      injectCost: true,
      credentials: env.OPENAI_API_KEY,
    },
  },
  apiKeys: {
    'paig_xxxxxxxxxxxx': {
      id: 1,
      project: 1,
      providers: ['openai'],
    },
  },
}
```

This configuration creates a single project, configures OpenAI as a provider, and defines one API key that can access OpenAI through the gateway. Clients would use `Authorization: Bearer paig_xxxxxxxxxxxx` to authenticate requests.

**Sources:** [deploy/example.config.ts:14-105](), [deploy/test.config.ts:6-76]()

---

## Projects Configuration

Projects are the top-level organizational unit in the gateway. Each project must have:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable project name |
| `otel` | `OtelSettings` | No | OpenTelemetry configuration for observability |
| `users` | `Record<number, User>` | No | Users within this project |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |

### Example with OpenTelemetry

```typescript
projects: {
  1: {
    name: 'production',
    otel: {
      writeToken: 'pylf_...',  // Generate at logfire.pydantic.dev
      baseUrl: 'https://logfire.pydantic.dev',
      exporterProtocol: 'http/json',
    },
    spendingLimitDaily: 10,
    spendingLimitMonthly: 100,
  },
}
```

The `otel.writeToken` is used to send OpenTelemetry traces and metrics to Logfire or another compatible backend. If `baseUrl` is omitted, it's derived from the Pydantic Logfire write token format. For details on OpenTelemetry integration, see [OpenTelemetry Integration](#7.1).

**Sources:** [deploy/example.config.ts:15-36](), [deploy/test.config.ts:7-21](), [gateway/src/types.ts:83-95]()

---

## Providers Configuration

Providers define connections to AI services. Each provider configuration maps a key (used in URLs and API key definitions) to provider credentials and settings.

```mermaid
graph LR
    ConfigKey["Provider Key<br/>(e.g., 'openai')"]
    ProviderProxy["ProviderProxy"]
    ProviderId["providerId:<br/>ProviderID"]
    BaseUrl["baseUrl:<br/>string"]
    Credentials["credentials:<br/>string"]
    InjectCost["injectCost:<br/>boolean"]
    Profile["profile?:<br/>string"]
    DisableKey["disableKey?:<br/>boolean"]
    
    ConfigKey --> ProviderProxy
    ProviderProxy --> ProviderId
    ProviderProxy --> BaseUrl
    ProviderProxy --> Credentials
    ProviderProxy --> InjectCost
    ProviderProxy --> Profile
    ProviderProxy --> DisableKey
    
    ProviderId --> OpenAI["openai"]
    ProviderId --> Anthropic["anthropic"]
    ProviderId --> GoogleVertex["google-vertex"]
    ProviderId --> Groq["groq"]
    ProviderId --> Bedrock["bedrock"]
```

**Sources:** [gateway/src/types.ts:59-81](), [gateway/src/types.ts:41-57]()

### Required Provider Fields

| Field | Type | Description |
|-------|------|-------------|
| `providerId` | `ProviderID` | Logic handler: `'openai'`, `'anthropic'`, `'google-vertex'`, `'groq'`, `'bedrock'` |
| `baseUrl` | `string` | Target URL for forwarding requests |
| `injectCost` | `boolean` | Whether to inject cost estimates from `@pydantic/genai-prices` into responses |
| `credentials` | `string` | Authentication credential (API key or service account JSON) |

### Optional Provider Fields

| Field | Type | Description |
|-------|------|-------------|
| `profile` | `string` | Identifier for selecting between multiple providers with same `providerId` |
| `disableKey` | `boolean` | Whether to disable the API key on provider errors (defaults to `true`) |
| `isBuiltIn` | `boolean` | Whether provider is platform-managed vs. user-managed |

### Multi-Provider Example

```typescript
type ProviderKeys = 'openai-primary' | 'openai-backup' | 'anthropic' | 'groq'

providers: {
  'openai-primary': {
    providerId: 'openai',
    baseUrl: 'https://api.openai.com/v1',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,
  },
  'openai-backup': {
    providerId: 'openai',
    baseUrl: 'https://api.openai.com/v1',
    injectCost: true,
    credentials: env.OPENAI_BACKUP_KEY,
    profile: 'backup',
  },
  anthropic: {
    providerId: 'anthropic',
    baseUrl: 'https://api.anthropic.com',
    injectCost: true,
    credentials: env.ANTHROPIC_API_KEY,
  },
  groq: {
    providerId: 'groq',
    baseUrl: 'https://api.groq.com',
    injectCost: true,
    credentials: env.GROQ_API_KEY,
  },
}
```

**Sources:** [deploy/example.config.ts:38-70](), [deploy/test.config.ts:23-62]()

---

## API Keys Configuration

API keys are the authentication tokens clients use to access the gateway. Each key is linked to a project, optionally to a user, and grants access to specific providers.

```mermaid
graph TB
    ApiKeyString["API Key String<br/>(e.g., 'paig_xxx')"]
    ApiKeyConfig["ApiKey Config"]
    
    Id["id: number<br/>(unique identifier)"]
    Project["project: number<br/>(links to project)"]
    User["user?: number<br/>(optional user link)"]
    Providers["providers: ProviderKeys[]<br/>or '__all__'"]
    
    Limits["Spending Limits"]
    Daily["spendingLimitDaily?: number"]
    Weekly["spendingLimitWeekly?: number"]
    Monthly["spendingLimitMonthly?: number"]
    Total["spendingLimitTotal?: number"]
    
    RuntimeInfo["ApiKeyInfo"]
    Status["status: KeyStatus"]
    ProvidersRuntime["providers: ProviderProxy[]"]
    RoutingGroups["routingGroups: Record"]
    
    ApiKeyString --> ApiKeyConfig
    ApiKeyConfig --> Id
    ApiKeyConfig --> Project
    ApiKeyConfig --> User
    ApiKeyConfig --> Providers
    ApiKeyConfig --> Limits
    
    Limits --> Daily
    Limits --> Weekly
    Limits --> Monthly
    Limits --> Total
    
    ApiKeyConfig -.->|runtime| RuntimeInfo
    RuntimeInfo --> Status
    RuntimeInfo --> ProvidersRuntime
    RuntimeInfo --> RoutingGroups
```

**Sources:** [gateway/src/types.ts:11-39](), [deploy/example.config.ts:88-104]()

### API Key Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `number` | Yes | Unique numeric identifier for this key |
| `project` | `number` | Yes | Project ID this key belongs to |
| `user` | `number` | No | User ID this key is associated with |
| `providers` | `ProviderKeys[]` or `'__all__'` | Yes | List of provider keys this key can access, or `'__all__'` for all providers |
| `spendingLimitDaily` | `number` | No | Daily spending limit for this key (USD) |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit for this key (USD) |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit for this key (USD) |
| `spendingLimitTotal` | `number` | No | Total lifetime spending limit for this key (USD) |

### Generating API Keys

The gateway expects API keys to start with the `paig_` prefix. Generate a secure random key:

```bash
npm run generate-api-key
```

This outputs a cryptographically secure key that you can add to your configuration.

### API Key Examples

**Basic key with single provider:**
```typescript
apiKeys: {
  'paig_abc123def456': {
    id: 1,
    project: 1,
    providers: ['openai'],
  },
}
```

**Key with multiple providers and spending limits:**
```typescript
apiKeys: {
  'paig_xyz789': {
    id: 2,
    project: 1,
    user: 1,
    providers: ['openai', 'anthropic', 'groq'],
    spendingLimitDaily: 5,
    spendingLimitMonthly: 100,
    spendingLimitTotal: 500,  // Useful for temporary keys
  },
}
```

**Key with access to all providers:**
```typescript
apiKeys: {
  'paig_admin_key': {
    id: 3,
    project: 1,
    providers: '__all__',
    spendingLimitDaily: 100,
  },
}
```

**Sources:** [deploy/example.config.ts:88-104](), [deploy/test.config.ts:64-75]()

---

## Users Configuration (Optional)

Users are optional entities within projects that allow per-user spending limits. User spending limits are enforced in addition to project and API key limits.

```typescript
projects: {
  1: {
    name: 'production',
    users: {
      100: {
        name: 'Alice',
        spendingLimitDaily: 2,
        spendingLimitWeekly: 10,
        spendingLimitMonthly: 30,
      },
      101: {
        name: 'Bob',
        spendingLimitMonthly: 50,
      },
    },
  },
}
```

When an API key specifies a `user` field, that user's spending limits are checked before dispatching requests. For more details on the hierarchical limit system, see [Rate Limiting and Spending Limits](#4.3).

**Sources:** [deploy/example.config.ts:23-31](), [deploy/test.config.ts:12-18]()

---

## Routing Groups Configuration (Optional)

Routing groups enable sophisticated load balancing and failover strategies by defining ordered lists of providers with priorities and weights.

```mermaid
graph LR
    RoutingGroup["Routing Group"]
    Routes["Route[]"]
    Route["Route"]
    
    Key["key: ProviderKeys"]
    Priority["priority?: number"]
    Weight["weight?: number"]
    
    Strategy1["Strategy: Priority<br/>(Higher priority first)"]
    Strategy2["Strategy: Weight<br/>(Random selection)"]
    
    RoutingGroup --> Routes
    Routes --> Route
    Route --> Key
    Route --> Priority
    Route --> Weight
    
    Priority --> Strategy1
    Weight --> Strategy2
```

**Sources:** [gateway/src/types.ts:37](), [deploy/example.config.ts:71-86]()

### Routing Group Examples

**Priority-based fallback:**
```typescript
routingGroups: {
  'openai-with-fallback': [
    { key: 'openai-primary', priority: 10 },  // Try first
    { key: 'openai-backup', priority: 5 },    // Fallback
    { key: 'groq', priority: 1 },             // Last resort
  ],
}
```

**Weighted load balancing:**
```typescript
routingGroups: {
  'balanced-llm': [
    { key: 'openai', weight: 3 },    // 75% of traffic
    { key: 'anthropic', weight: 1 }, // 25% of traffic
  ],
}
```

**Simple round-robin (no priority/weight):**
```typescript
routingGroups: {
  'all-providers': [
    { key: 'openai' },
    { key: 'anthropic' },
    { key: 'groq' },
  ],
}
```

Clients can use routing groups by specifying them in the request URL path. For details on routing behavior, see [Routing Groups](#3.4).

**Sources:** [deploy/example.config.ts:71-86]()

---

## Environment Variables

Provider credentials should be stored in environment variables, not committed to source control. The configuration accesses environment variables via Cloudflare Workers' `env` object:

```typescript
import { env } from 'cloudflare:workers'

providers: {
  openai: {
    providerId: 'openai',
    baseUrl: 'https://api.openai.com/v1',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,  // Environment variable
  },
}
```

### Common Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key (starts with `sk-`) |
| `ANTHROPIC_API_KEY` | Anthropic API key (starts with `sk-ant-`) |
| `GROQ_API_KEY` | Groq API key |
| `GOOGLE_SERVICE_ACCOUNT_KEY` | Google Cloud service account JSON for Vertex AI |
| `AWS_BEARER_TOKEN_BEDROCK` | AWS bearer token for Bedrock access |

Set these variables in your Cloudflare Workers environment through the Wrangler CLI or Cloudflare dashboard.

**Sources:** [deploy/example.config.ts:1-2](), [deploy/example.config.ts:49](), [deploy/test.config.ts:1]()

---

## Type-Safe Provider Keys

The configuration uses a generic type parameter `ProviderKeys` to ensure type safety when linking API keys to providers:

```typescript
// Define the provider keys used in your configuration
type ProviderKeys = 'openai' | 'anthropic' | 'groq'

export const config: Config<ProviderKeys> = {
  providers: {
    openai: { /* ... */ },
    anthropic: { /* ... */ },
    groq: { /* ... */ },
  },
  apiKeys: {
    'paig_xxx': {
      id: 1,
      project: 1,
      // TypeScript ensures these match the provider keys above
      providers: ['openai', 'anthropic'],
    },
  },
}
```

This ensures that API keys can only reference providers that are actually defined in the configuration, catching errors at compile time.

**Sources:** [deploy/example.config.ts:5](), [deploy/example.config.ts:14](), [deploy/test.config.ts:4](), [deploy/test.config.ts:6]()

---

## Complete Configuration Example

Here's a complete minimal configuration demonstrating all core concepts:

```typescript
import { env } from 'cloudflare:workers'
import type { Config } from '@deploy/types'

type ProviderKeys = 'openai' | 'anthropic'

export const config: Config<ProviderKeys> = {
  // Projects define organizational boundaries
  projects: {
    1: {
      name: 'production',
      otel: {
        writeToken: 'pylf_...',
        exporterProtocol: 'http/json',
      },
      spendingLimitDaily: 50,
      spendingLimitMonthly: 1000,
      users: {
        100: {
          name: 'alice',
          spendingLimitDaily: 10,
          spendingLimitMonthly: 200,
        },
      },
    },
  },
  
  // Providers connect to AI services
  providers: {
    openai: {
      providerId: 'openai',
      baseUrl: 'https://api.openai.com/v1',
      injectCost: true,
      credentials: env.OPENAI_API_KEY,
    },
    anthropic: {
      providerId: 'anthropic',
      baseUrl: 'https://api.anthropic.com',
      injectCost: true,
      credentials: env.ANTHROPIC_API_KEY,
    },
  },
  
  // Routing groups enable load balancing
  routingGroups: {
    'primary-with-fallback': [
      { key: 'openai', priority: 10 },
      { key: 'anthropic', priority: 5 },
    ],
  },
  
  // API keys authenticate clients
  apiKeys: {
    'paig_production_key': {
      id: 1,
      project: 1,
      user: 100,
      providers: ['openai', 'anthropic'],
      spendingLimitDaily: 5,
      spendingLimitMonthly: 100,
    },
  },
}
```

**Sources:** [deploy/example.config.ts:1-105](), [deploy/test.config.ts:1-76]()

---

## Next Steps

After creating your configuration file:

1. **Set Environment Variables**: Configure provider credentials in your Cloudflare Workers environment
2. **Deploy the Gateway**: See the deployment documentation in the `deploy` workspace
3. **Test Your Configuration**: Use the test suite to verify your configuration works correctly (see [Testing and Development](#9))
4. **Add More Providers**: Expand your configuration with additional providers and routing groups as needed (see [Configuration Reference](#3))
5. **Configure Observability**: Set up OpenTelemetry for request tracing (see [OpenTelemetry Integration](#7.1))

For detailed documentation of all configuration options, see [Configuration Reference](#3). For information about the organizational hierarchy and spending limits, see [Projects and Users](#3.1) and [Rate Limiting and Spending Limits](#4.3).

**Sources:** [deploy/example.config.ts:1-105](), [deploy/test/index.spec.ts:1-101]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document provides a comprehensive reference for all configuration options in the Pydantic AI Gateway. Configuration is defined as a TypeScript object conforming to the `Config` type and exported from your configuration file (typically `config.ts` in the `deploy` workspace).

For a tutorial on creating your first configuration, see [Basic Configuration](#2.2). For details on the organizational hierarchy of projects and users, see [Projects and Users](#3.1). For provider-specific configuration details, see [Provider Configuration](#3.3).

**Sources:** [deploy/example.config.ts:1-105](), [gateway/src/types.ts:1-96]()

## Configuration Structure

The gateway configuration is organized as a hierarchical structure with four main sections: projects, providers, routing groups, and API keys. All configuration is type-safe using TypeScript generics to ensure API keys reference valid provider keys.

### Configuration Hierarchy

```mermaid
graph TB
    Config["Config&lt;ProviderKeys&gt;"]
    
    Projects["projects: Record&lt;number, Project&gt;"]
    Providers["providers: Record&lt;ProviderKeys, ProviderProxy&gt;"]
    RoutingGroups["routingGroups: Record&lt;string, RoutingGroupItem[]&gt;"]
    ApiKeys["apiKeys: Record&lt;string, ApiKeyConfig&gt;"]
    
    Project["Project"]
    ProjName["name: string"]
    ProjOtel["otel?: OtelSettings"]
    ProjUsers["users?: Record&lt;number, User&gt;"]
    ProjLimits["spendingLimit*?: number"]
    
    User["User"]
    UserName["name: string"]
    UserLimits["spendingLimit*?: number"]
    
    Provider["ProviderProxy"]
    ProviderID["providerId: ProviderID"]
    BaseUrl["baseUrl: string"]
    InjectCost["injectCost: boolean"]
    Credentials["credentials: string"]
    Profile["profile?: string"]
    DisableKey["disableKey?: boolean"]
    IsBuiltIn["isBuiltIn?: boolean"]
    
    RoutingItem["RoutingGroupItem"]
    ItemKey["key: ProviderKeys"]
    ItemPriority["priority?: number"]
    ItemWeight["weight?: number"]
    
    ApiKey["ApiKeyConfig"]
    KeyId["id: number"]
    KeyProject["project: number"]
    KeyUser["user?: number"]
    KeyProviders["providers: ProviderKeys[]"]
    KeyLimits["spendingLimit*?: number"]
    
    Config --> Projects
    Config --> Providers
    Config --> RoutingGroups
    Config --> ApiKeys
    
    Projects --> Project
    Project --> ProjName
    Project --> ProjOtel
    Project --> ProjUsers
    Project --> ProjLimits
    ProjUsers --> User
    User --> UserName
    User --> UserLimits
    
    Providers --> Provider
    Provider --> ProviderID
    Provider --> BaseUrl
    Provider --> InjectCost
    Provider --> Credentials
    Provider --> Profile
    Provider --> DisableKey
    Provider --> IsBuiltIn
    
    RoutingGroups --> RoutingItem
    RoutingItem --> ItemKey
    RoutingItem --> ItemPriority
    RoutingItem --> ItemWeight
    
    ApiKeys --> ApiKey
    ApiKey --> KeyId
    ApiKey --> KeyProject
    ApiKey --> KeyUser
    ApiKey --> KeyProviders
    ApiKey --> KeyLimits
```

**Sources:** [deploy/example.config.ts:14-105](), [gateway/src/types.ts:11-95]()

## Projects Configuration

Projects are the top-level organizational unit in the gateway. Each project is identified by a numeric ID and contains optional users, OpenTelemetry settings, and spending limits.

### Project Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable project name |
| `otel` | `OtelSettings` | No | OpenTelemetry configuration for this project |
| `users` | `Record<number, User>` | No | Users belonging to this project |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |

### Example Project Configuration

```typescript
projects: {
  1: {
    name: 'default',
    otel: {
      writeToken: 'pylf_...',
    },
    users: {
      2: {
        name: 'Samuel',
        spendingLimitDaily: 1,
        spendingLimitWeekly: 5,
        spendingLimitMonthly: 10,
      },
    },
    spendingLimitDaily: 10,
    spendingLimitWeekly: 50,
    spendingLimitMonthly: 100,
  },
}
```

**Sources:** [deploy/example.config.ts:15-36](), [deploy/test.config.ts:7-21]()

## Users Configuration

Users are defined within projects and can have their own spending limits that are enforced independently of project limits. User IDs must be unique within the configuration but can overlap with project IDs.

### User Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable user name |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |

### Example User Configuration

```typescript
users: {
  2: {
    name: 'testberto',
    spendingLimitWeekly: 2,
  },
}
```

**Sources:** [deploy/example.config.ts:23-30](), [deploy/test.config.ts:12-17]()

## Providers Configuration

Providers define the AI service backends that the gateway can proxy requests to. Each provider is identified by a user-defined key (typically a short string) that is referenced in API key configurations and routing groups.

### Provider Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `providerId` | `ProviderID` | Yes | Provider implementation type (see below) |
| `baseUrl` | `string` | Yes | Base URL for API requests to this provider |
| `injectCost` | `boolean` | Yes | Whether to inject cost estimates from `@pydantic/genai-prices` into responses |
| `credentials` | `string` | Yes | Authentication credentials (API key or service account JSON) |
| `profile` | `string` | No | Profile name for selecting between multiple providers with same `providerId` |
| `disableKey` | `boolean` | No | Whether to disable the API key on provider error (defaults to `true`) |
| `isBuiltIn` | `boolean` | No | Whether the provider is platform-managed vs user-managed |

### Supported Provider IDs

The `providerId` field must be one of the following values:

| Provider ID | Description | Authentication |
|-------------|-------------|----------------|
| `openai` | OpenAI API | API key in `Authorization: Bearer` header |
| `anthropic` | Anthropic Claude API | API key in `x-api-key` header |
| `google-vertex` | Google Vertex AI | Service account JSON with OAuth2 |
| `groq` | Groq API | API key in `Authorization: Bearer` header |
| `bedrock` | AWS Bedrock | AWS bearer token |
| `test` | Test provider for development | N/A |

### Provider Configuration Flow

```mermaid
graph LR
    ConfigFile["config.ts"]
    ProviderDef["providers: { a: {...}, b: {...} }"]
    ProviderProxy["ProviderProxy interface"]
    
    ImplOpenAI["OpenAIProvider"]
    ImplAnthropic["AnthropicProvider"]
    ImplVertex["GoogleVertexProvider"]
    ImplGroq["GroqProvider"]
    ImplBedrock["BedrockProvider"]
    
    ConfigFile --> ProviderDef
    ProviderDef --> ProviderProxy
    
    ProviderProxy -->|"providerId: 'openai'"| ImplOpenAI
    ProviderProxy -->|"providerId: 'anthropic'"| ImplAnthropic
    ProviderProxy -->|"providerId: 'google-vertex'"| ImplVertex
    ProviderProxy -->|"providerId: 'groq'"| ImplGroq
    ProviderProxy -->|"providerId: 'bedrock'"| ImplBedrock
    
    ImplOpenAI --> BaseUrl["baseUrl + credentials"]
    ImplAnthropic --> BaseUrl
    ImplVertex --> BaseUrl
    ImplGroq --> BaseUrl
    ImplBedrock --> BaseUrl
```

### Example Provider Configurations

```typescript
providers: {
  a: {
    providerId: 'openai',
    baseUrl: 'https://api.openai.com/v1',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,
  },
  b: {
    providerId: 'groq',
    baseUrl: 'https://api.groq.com',
    injectCost: true,
    credentials: env.GROQ_API_KEY,
  },
  c: {
    providerId: 'google-vertex',
    baseUrl: 'https://us-central1-aiplatform.googleapis.com',
    injectCost: true,
    credentials: env.GOOGLE_SERVICE_ACCOUNT_KEY,
  },
  d: {
    providerId: 'anthropic',
    baseUrl: 'https://api.anthropic.com',
    injectCost: true,
    credentials: env.ANTHROPIC_API_KEY,
  },
  e: {
    providerId: 'bedrock',
    baseUrl: 'https://bedrock-runtime.us-east-1.amazonaws.com',
    injectCost: true,
    credentials: env.AWS_BEARER_TOKEN_BEDROCK,
  },
}
```

**Sources:** [deploy/example.config.ts:39-69](), [deploy/test.config.ts:24-62](), [gateway/src/types.ts:41-81]()

## Routing Groups Configuration

Routing groups enable sophisticated load balancing and failover strategies by grouping multiple providers with priority and weight settings. When a request uses a routing group, the gateway selects providers based on priority (higher values tried first) and weight (for load balancing within the same priority level).

### Routing Group Item Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `key` | `ProviderKeys` | Yes | Reference to a provider key |
| `priority` | `number` | No | Provider priority (higher = tried first; defaults to negative index) |
| `weight` | `number` | No | Load balancing weight (defaults to 1) |

### Routing Selection Logic

```mermaid
graph TD
    Request["API Request with routing group"]
    
    SortPriority["Sort providers by priority<br/>(descending)"]
    GroupPriority["Group providers by priority level"]
    
    HighPriority["Priority: 10"]
    MedPriority["Priority: 5"]
    LowPriority["Priority: 0 (default)"]
    
    WeightedSelect["Weighted random selection<br/>within priority group"]
    TryProvider["Try provider"]
    
    Success["Success<br/>Return response"]
    Retryable["Retryable error<br/>(429, 5xx)"]
    NonRetryable["Non-retryable error<br/>Return error"]
    
    NextPriority["Try next priority group"]
    AllFailed["All providers failed"]
    
    Request --> SortPriority
    SortPriority --> GroupPriority
    GroupPriority --> HighPriority
    GroupPriority --> MedPriority
    GroupPriority --> LowPriority
    
    HighPriority --> WeightedSelect
    WeightedSelect --> TryProvider
    
    TryProvider --> Success
    TryProvider --> Retryable
    TryProvider --> NonRetryable
    
    Retryable --> NextPriority
    NextPriority --> MedPriority
    MedPriority --> WeightedSelect
    
    Retryable --> NextPriority
    NextPriority --> LowPriority
    LowPriority --> WeightedSelect
    
    Retryable --> AllFailed
```

### Example Routing Group Configurations

```typescript
routingGroups: {
  // Priority-based failover: try OpenAI first, fall back to Groq
  'openai-with-fallback': [
    { key: 'a', priority: 10, weight: 1 },
    { key: 'b', priority: 5, weight: 1 },
  ],
  
  // Weighted load balancing: OpenAI gets 3x traffic vs Groq
  'balanced-llm': [
    { key: 'a', weight: 3 },
    { key: 'b', weight: 1 },
  ],
  
  // Simple routing group (backward compatible)
  'all-providers': [
    { key: 'a' },
    { key: 'b' },
    { key: 'c' },
    { key: 'd' },
  ],
}
```

**Sources:** [deploy/example.config.ts:71-86](), [gateway/src/types.ts:34-37]()

## API Keys Configuration

API keys are the authentication tokens that clients use to access the gateway. Each key must reference a project, can optionally reference a user, specifies which providers it can access, and can have its own spending limits.

### API Key Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `number` | Yes | Unique numeric identifier for this key |
| `project` | `number` | Yes | Project ID this key belongs to |
| `user` | `number` | No | User ID this key is associated with |
| `providers` | `ProviderKeys[]` or `'__all__'` | Yes | Provider keys this key can access, or `'__all__'` for all providers |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |
| `spendingLimitTotal` | `number` | No | Total lifetime spending limit in USD (key-level only) |

### API Key to Provider Mapping

```mermaid
graph TB
    ApiKey["API Key: healthy-key"]
    ApiKeyConfig["ApiKeyConfig"]
    
    KeyId["id: 3"]
    KeyProject["project: 1"]
    KeyUser["user: 2"]
    KeyProviders["providers: ['openai', 'groq']"]
    KeyLimits["spendingLimit*: $$"]
    
    Project1["Project 1: default"]
    User2["User 2: Samuel"]
    
    ProviderA["Provider 'openai'<br/>OpenAIProvider"]
    ProviderB["Provider 'groq'<br/>GroqProvider"]
    
    ApiKeyInfo["ApiKeyInfo (runtime)"]
    RuntimeProviders["providers: ProviderProxy[]"]
    RuntimeRouting["routingGroups: Record"]
    
    ApiKey --> ApiKeyConfig
    ApiKeyConfig --> KeyId
    ApiKeyConfig --> KeyProject
    ApiKeyConfig --> KeyUser
    ApiKeyConfig --> KeyProviders
    ApiKeyConfig --> KeyLimits
    
    KeyProject --> Project1
    KeyUser --> User2
    
    KeyProviders --> ProviderA
    KeyProviders --> ProviderB
    
    ApiKeyConfig -->|"Resolved at runtime"| ApiKeyInfo
    ApiKeyInfo --> RuntimeProviders
    ApiKeyInfo --> RuntimeRouting
    
    RuntimeProviders --> ProviderA
    RuntimeProviders --> ProviderB
```

### Spending Limits Hierarchy

API keys inherit and can override spending limits from their associated user and project. All limits are checked independently and the request is denied if any limit is exceeded.

| Scope | Time Periods | Notes |
|-------|--------------|-------|
| Key | Daily, Weekly, Monthly, **Total** | Total limit is unique to keys (useful for temporary keys) |
| User | Daily, Weekly, Monthly | Applied to all keys for that user |
| Project | Daily, Weekly, Monthly | Applied to all keys in that project |

### Example API Key Configurations

```typescript
apiKeys: {
  'healthy-key': {
    id: 3,
    project: 1,
    user: 2,
    providers: ['openai', 'groq', 'anthropic'],
    spendingLimitMonthly: 3,
    spendingLimitTotal: 4,
  },
  'low-limit-key': {
    id: 4,
    project: 1,
    providers: '__all__',
    spendingLimitDaily: 0.01,
  },
  'REPLACE ME! run `npm run generate-api-key` and copy the output here': {
    id: 5,
    project: 1,
    user: 2,
    providers: ['a', 'b'],
    spendingLimitDaily: 1,
    spendingLimitWeekly: 5,
    spendingLimitMonthly: 10,
    spendingLimitTotal: 11,
  },
}
```

**Sources:** [deploy/example.config.ts:88-104](), [deploy/test.config.ts:64-76](), [gateway/src/types.ts:11-39]()

## OpenTelemetry Settings

Projects can configure OpenTelemetry settings to export traces and metrics to an observability backend like Pydantic Logfire.

### OtelSettings Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `writeToken` | `string` | Yes | Write token for the OTel backend (e.g., from logfire.pydantic.dev) |
| `baseUrl` | `string` | No | Base URL for OTel data export (defaults to URL derived from write token) |
| `exporterProtocol` | `'http/protobuf'` or `'http/json'` | No | Protocol for exporting OTel data (defaults to `'http/protobuf'`) |

### Example OTel Configuration

```typescript
otel: {
  writeToken: 'pylf_...',
  baseUrl: 'https://logfire.pydantic.dev',
  exporterProtocol: 'http/json',
}
```

**Sources:** [gateway/src/types.ts:83-95](), [deploy/example.config.ts:18-21](), [deploy/test.config.ts:10]()

## Key Status Types

The `KeyStatus` type enum represents the various states an API key can be in. This status is tracked in the D1 database `keyStatus` table and affects whether requests using that key are allowed.

### KeyStatus Values

| Status | Description | Effect |
|--------|-------------|--------|
| `active` | Key is functioning normally | Requests allowed |
| `expired` | Key has expired | Requests denied |
| `limit-exceeded` | Key has exceeded spending limits | Requests denied |
| `disabled` | Key manually disabled by user | Requests denied |
| `blocked` | Key blocked due to uncalculable cost response | Requests denied |

### Key Status State Machine

```mermaid
stateDiagram-v2
    [*] --> active: Key created
    
    active --> expired: Expiration date reached
    active --> limit_exceeded: Spending limit exceeded
    active --> disabled: Manually disabled
    active --> blocked: Cost calculation error
    
    expired --> active: Expiration extended
    limit_exceeded --> active: Limit increased or time period reset
    disabled --> active: Manually re-enabled
    blocked --> active: Manually cleared
    
    expired --> [*]
    limit_exceeded --> [*]
    disabled --> [*]
    blocked --> [*]
```

**Sources:** [gateway/src/types.ts:3-8]()

## Type-Safe Configuration

The configuration uses TypeScript generics to ensure type safety between provider keys and API key provider references:

```typescript
type ProviderKeys = 'openai' | 'groq' | 'anthropic' | 'bedrock'

export const config: Config<ProviderKeys> = {
  providers: {
    openai: { /* ... */ },
    groq: { /* ... */ },
  },
  apiKeys: {
    'my-key': {
      // TypeScript ensures these are valid provider keys
      providers: ['openai', 'groq'],
    },
  },
}
```

This type safety prevents typos and ensures that API keys only reference providers that are actually defined in the configuration.

**Sources:** [deploy/example.config.ts:5-14](), [deploy/test.config.ts:4-6]()

---

# Page: Projects and Users

# Projects and Users

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document describes the organizational hierarchy in the Pydantic AI Gateway, specifically the **Projects** and **Users** configuration layer. Projects serve as the top-level organizational unit, containing users and defining spending limits that cascade down to all API keys within them. Users provide an intermediate grouping layer between projects and individual API keys.

For information about API key configuration, see [API Keys](#3.2). For provider configuration, see [Provider Configuration](#3.3). For details on how spending limits are enforced at runtime, see [Rate Limiting and Spending Limits](#4.3).

## Overview

The gateway implements a three-tier organizational hierarchy:

```mermaid
graph TB
    Org["Organization (org: string)"]
    
    subgraph Project["Project (numeric ID)"]
        ProjName["name: string"]
        ProjOTel["otel?: OtelSettings"]
        ProjLimits["Spending Limits<br/>(daily/weekly/monthly)"]
        Users["users: Record&lt;number, User&gt;"]
    end
    
    subgraph User["User (numeric ID)"]
        UserName["name: string"]
        UserLimits["Spending Limits<br/>(daily/weekly/monthly)"]
    end
    
    subgraph APIKey["API Key (string)"]
        KeyId["id: number"]
        KeyProject["project: number (required)"]
        KeyUser["user?: number (optional)"]
        KeyLimits["Spending Limits<br/>(daily/weekly/monthly/total)"]
        KeyProviders["providers: ProviderKey[]"]
    end
    
    Org --> Project
    Project --> Users
    Users --> User
    User -.->|optional| APIKey
    Project -->|required| APIKey
    
    style Project fill:#f9f9f9
    style User fill:#f9f9f9
    style APIKey fill:#f9f9f9
```

**Sources:** [gateway/src/types.ts:11-39](), [deploy/example.config.ts:14-36]()

## Projects

Projects are the top-level organizational unit in the gateway. Each project has a unique numeric identifier and contains:

- **Name**: A human-readable identifier
- **Users**: A collection of users belonging to this project
- **OpenTelemetry Settings**: Optional observability configuration
- **Spending Limits**: Optional daily, weekly, and monthly spending caps

### Project Configuration Structure

The `Config` interface defines projects as a record mapping numeric IDs to project configurations:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable project name |
| `users` | `Record<number, UserConfig>` | No | Users belonging to this project |
| `otel` | `OtelSettings` | No | OpenTelemetry configuration for tracing |
| `spendingLimitDaily` | `number` | No | Maximum daily spending in USD |
| `spendingLimitWeekly` | `number` | No | Maximum weekly spending in USD |
| `spendingLimitMonthly` | `number` | No | Maximum monthly spending in USD |

**Sources:** [deploy/example.config.ts:15-36](), [gateway/src/types.ts:26-28]()

### Project Configuration Example

```typescript
// From deploy/example.config.ts
projects: {
  1: {  // Numeric project ID
    name: 'default',
    otel: {
      writeToken: 'pylf_...',
    },
    users: {
      // User definitions (see Users section)
    },
    spendingLimitDaily: 10,
    spendingLimitWeekly: 50,
    spendingLimitMonthly: 100,
  },
}
```

**Sources:** [deploy/example.config.ts:15-36]()

### OpenTelemetry Settings

Projects can define observability settings that apply to all API keys within them. The `OtelSettings` interface includes:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `writeToken` | `string` | Yes | Token for sending telemetry to Logfire or OTel service |
| `baseUrl` | `string` | No | Custom OTel endpoint (derived from writeToken if omitted) |
| `exporterProtocol` | `'http/protobuf' \| 'http/json'` | No | Export format (defaults to protobuf) |

**Sources:** [gateway/src/types.ts:83-95](), [deploy/example.config.ts:18-21]()

## Users

Users provide an intermediate organizational layer between projects and API keys. Each user:

- Belongs to exactly one project
- Has a unique numeric identifier (unique within the project)
- Can have their own spending limits
- Can be associated with multiple API keys

### User Configuration Structure

Users are defined within a project's `users` object:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable user name |
| `spendingLimitDaily` | `number` | No | Maximum daily spending in USD |
| `spendingLimitWeekly` | `number` | No | Maximum weekly spending in USD |
| `spendingLimitMonthly` | `number` | No | Maximum monthly spending in USD |

**Sources:** [deploy/example.config.ts:24-30](), [gateway/src/types.ts:30-32]()

### User Configuration Example

```typescript
// From deploy/example.config.ts
projects: {
  1: {
    name: 'default',
    users: {
      2: {  // Numeric user ID
        name: 'Samuel',
        spendingLimitDaily: 1,
        spendingLimitWeekly: 5,
        spendingLimitMonthly: 10,
      },
    },
  },
}
```

**Sources:** [deploy/example.config.ts:22-31]()

## Hierarchical Spending Limits

Spending limits operate hierarchically across projects, users, and API keys. The gateway enforces limits at all three levels independently, rejecting requests if **any** limit is exceeded.

### Spending Limit Inheritance Model

```mermaid
graph LR
    Request["API Request"]
    
    subgraph Checks["Spending Limit Checks (all must pass)"]
        KeyCheck["API Key Limits<br/>daily/weekly/monthly/total"]
        UserCheck["User Limits<br/>daily/weekly/monthly"]
        ProjectCheck["Project Limits<br/>daily/weekly/monthly"]
    end
    
    subgraph Scopes["Time Scopes"]
        Daily["Daily Limit"]
        Weekly["Weekly Limit"]
        Monthly["Monthly Limit"]
        Total["Total Limit<br/>(keys only)"]
    end
    
    Request --> KeyCheck
    Request --> UserCheck
    Request --> ProjectCheck
    
    KeyCheck --> Daily
    KeyCheck --> Weekly
    KeyCheck --> Monthly
    KeyCheck --> Total
    
    UserCheck --> Daily
    UserCheck --> Weekly
    UserCheck --> Monthly
    
    ProjectCheck --> Daily
    ProjectCheck --> Weekly
    ProjectCheck --> Monthly
    
    style KeyCheck fill:#f9f9f9
    style UserCheck fill:#f9f9f9
    style ProjectCheck fill:#f9f9f9
```

**Sources:** [gateway/src/types.ts:20-32]()

### Limit Enforcement Logic

The gateway checks limits in order:

1. **API Key Limits** - Most granular, includes a unique `spendingLimitTotal` field
2. **User Limits** - Applied if the key is associated with a user
3. **Project Limits** - Applied to all keys in the project

Each limit is checked independently for each time scope (daily, weekly, monthly). If any single limit is exceeded, the request is rejected with a `403 Forbidden` status and the key's status is updated to `'limit-exceeded'`.

**Sources:** [gateway/src/types.ts:3-8](), [gateway/src/types.ts:20-32]()

### ApiKeyInfo Type Mapping

At runtime, the configuration hierarchy is flattened into the `ApiKeyInfo` interface, which represents all relevant spending limits for a given API key:

```mermaid
graph TB
    Config["Config&lt;ProviderKeys&gt;<br/>(deploy/example.config.ts)"]
    
    subgraph RuntimeType["ApiKeyInfo Interface<br/>(gateway/src/types.ts)"]
        KeyFields["id: number<br/>user?: number<br/>project: number<br/>org: string<br/>key: string<br/>status: KeyStatus"]
        
        KeyLimits["keySpendingLimitDaily?: number<br/>keySpendingLimitWeekly?: number<br/>keySpendingLimitMonthly?: number<br/>keySpendingLimitTotal?: number"]
        
        UserLimits["userSpendingLimitDaily?: number<br/>userSpendingLimitWeekly?: number<br/>userSpendingLimitMonthly?: number"]
        
        ProjectLimits["projectSpendingLimitDaily?: number<br/>projectSpendingLimitWeekly?: number<br/>projectSpendingLimitMonthly?: number"]
        
        Others["providers: ProviderProxy[]<br/>routingGroups: Record&lt;...&gt;<br/>otelSettings?: OtelSettings"]
    end
    
    Config -->|"transformed at<br/>deployment"| RuntimeType
    
    RuntimeType --> KeyFields
    RuntimeType --> KeyLimits
    RuntimeType --> UserLimits
    RuntimeType --> ProjectLimits
    RuntimeType --> Others
    
    style RuntimeType fill:#f9f9f9
```

**Sources:** [gateway/src/types.ts:11-39]()

## Practical Configuration Examples

### Minimal Project Configuration

A minimal project requires only a numeric ID and name:

```typescript
projects: {
  1: {
    name: 'minimal-project',
  },
}
```

This project has no spending limits, no users, and no observability configured. API keys in this project are only constrained by their own limits.

**Sources:** [deploy/example.config.ts:15-36]()

### Project with Users and Limits

A typical production configuration includes multiple users with tiered spending limits:

```typescript
projects: {
  1: {
    name: 'production',
    users: {
      100: {
        name: 'developer-alice',
        spendingLimitDaily: 5,
        spendingLimitWeekly: 25,
        spendingLimitMonthly: 75,
      },
      101: {
        name: 'developer-bob',
        spendingLimitDaily: 2,
        spendingLimitWeekly: 10,
        spendingLimitMonthly: 30,
      },
    },
    spendingLimitDaily: 20,
    spendingLimitWeekly: 100,
    spendingLimitMonthly: 300,
    otel: {
      writeToken: 'pylf_production_token',
      exporterProtocol: 'http/protobuf',
    },
  },
}
```

In this configuration:
- The project can spend up to $20/day, $100/week, $300/month
- Alice can spend up to $5/day, $25/week, $75/month
- Bob can spend up to $2/day, $10/week, $30/month
- All requests generate OpenTelemetry traces sent to Logfire

**Sources:** [deploy/example.config.ts:15-36]()

### Test Configuration

The test configuration demonstrates a simpler setup used in integration tests:

```typescript
projects: {
  1: {
    name: 'default',
    otel: { 
      writeToken: 'write-token', 
      baseUrl: 'https://logfire.pydantic.dev', 
      exporterProtocol: 'http/json' 
    },
    users: {
      2: {
        name: 'testberto',
        spendingLimitWeekly: 2,
      },
    },
    spendingLimitDaily: 1,
  },
}
```

**Sources:** [deploy/test.config.ts:6-22]()

## Numeric ID Requirements

All projects, users, and API keys use **numeric identifiers**. These IDs:

- Must be unique within their scope (project IDs are globally unique, user IDs are unique within a project)
- Are used as foreign keys in the D1 database
- Must be positive integers
- Can be arbitrary (no sequential requirement)

The example configurations use constants for clarity:

```typescript
const PROJECT_DEFAULT_ID = 1
const USER_SAMUEL_ID = 2
const MAIN_API_KEY_ID = 3
```

However, you can use any numeric values. The only requirement is uniqueness within the appropriate scope.

**Sources:** [deploy/example.config.ts:7-12]()

## Database Representation

At runtime, the project and user hierarchy is stored and queried through the D1 database. The `ApiKeyInfo` interface (returned by `apiKeyAuth`) aggregates data from multiple entities:

```mermaid
graph TB
    subgraph D1Database["D1 Database Tables"]
        KeyStatus["keyStatus table<br/>(keys and metadata)"]
        Spend["spend table<br/>(usage tracking)"]
    end
    
    subgraph Query["apiKeyAuth Query"]
        LookupKey["Lookup by API key string"]
        JoinUser["JOIN user data (if present)"]
        JoinProject["JOIN project data"]
        AggregateLimits["Aggregate spending limits"]
    end
    
    subgraph Result["ApiKeyInfo&lt;ProviderKey&gt;"]
        KeyInfo["id, user?, project, org"]
        Limits["Key/User/Project limits"]
        Providers["providers: ProviderProxy[]"]
        Routing["routingGroups: Record&lt;...&gt;"]
        OTel["otelSettings?: OtelSettings"]
    end
    
    KeyStatus --> LookupKey
    Spend --> AggregateLimits
    
    LookupKey --> JoinUser
    JoinUser --> JoinProject
    JoinProject --> AggregateLimits
    
    AggregateLimits --> KeyInfo
    AggregateLimits --> Limits
    AggregateLimits --> Providers
    AggregateLimits --> Routing
    AggregateLimits --> OTel
    
    Result --> Cache["KV Cache<br/>(apiKeyAuth:v:key)"]
    
    style D1Database fill:#f9f9f9
    style Result fill:#f9f9f9
```

The authentication system caches the complete `ApiKeyInfo` object in KV storage for performance. For details on the database schema, see [D1 Database Schema](#8.1). For details on caching, see [KV Cache Strategy](#8.3).

**Sources:** [gateway/src/types.ts:11-39]()

## Summary

The Projects and Users configuration layer provides:

1. **Hierarchical Organization** - Projects contain users, users are associated with API keys
2. **Cascading Limits** - Spending limits at project, user, and key levels are all enforced
3. **Observability Grouping** - Projects define OpenTelemetry settings for all contained keys
4. **Flexible Configuration** - All limits and user associations are optional

This hierarchy enables fine-grained cost control and organizational structure while maintaining flexibility for simple single-user deployments.

**Sources:** [gateway/src/types.ts:11-39](), [deploy/example.config.ts:14-105](), [deploy/test.config.ts:6-76]()

---

# Page: API Keys

# API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document describes the API key system in the Pydantic AI Gateway, including their configuration, status types, spending limits, provider access control, and database storage. API keys are the primary mechanism for authenticating and authorizing client requests to the gateway.

For information about the broader organizational hierarchy, see [Projects and Users](#3.1). For details about how keys are authenticated during request processing, see [Authentication System](#4.2). For provider-specific configuration, see [Provider Configuration](#3.3).

---

## Overview

API keys serve as the authentication tokens that clients use to access the gateway. Each API key:

- Belongs to a specific **project** (required)
- Optionally belongs to a **user** within that project
- Has a **status** that determines whether requests are allowed
- Specifies which **providers** it can access
- Can define **spending limits** at multiple time scopes
- Can reference **routing groups** for load balancing and failover

**Sources:** [gateway/src/types.ts:11-39](), [deploy/example.config.ts:88-104]()

---

## ApiKeyInfo Structure

The `ApiKeyInfo` interface defines the complete structure of an API key as returned by the database during request processing:

```mermaid
classDiagram
    class ApiKeyInfo {
        +number id
        +number project
        +number? user
        +string org
        +number? orgLimit
        +string key
        +KeyStatus status
        +number? keySpendingLimitDaily
        +number? keySpendingLimitWeekly
        +number? keySpendingLimitMonthly
        +number? keySpendingLimitTotal
        +number? projectSpendingLimitDaily
        +number? projectSpendingLimitWeekly
        +number? projectSpendingLimitMonthly
        +number? userSpendingLimitDaily
        +number? userSpendingLimitWeekly
        +number? userSpendingLimitMonthly
        +ProviderProxy[] providers
        +Record routingGroups
        +OtelSettings? otelSettings
    }
    
    class ProviderProxy {
        +ProviderID providerId
        +string baseUrl
        +boolean injectCost
        +string credentials
        +string? profile
        +boolean? disableKey
        +boolean? isBuiltIn
    }
    
    class KeyStatus {
        <<enumeration>>
        active
        expired
        limit-exceeded
        disabled
        blocked
    }
    
    ApiKeyInfo --> ProviderProxy
    ApiKeyInfo --> KeyStatus
```

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | `number` | Unique identifier for the key |
| `project` | `number` | Project ID this key belongs to (required) |
| `user` | `number?` | Optional user ID within the project |
| `org` | `string` | Organization identifier |
| `key` | `string` | The actual API key string (e.g., `paig_xxx`) |
| `status` | `KeyStatus` | Current status of the key |
| `providers` | `ProviderProxy[]` | List of providers this key can access |
| `routingGroups` | `Record` | Routing groups with priority and weight |
| `otelSettings` | `OtelSettings?` | OpenTelemetry configuration for this key's project |

**Sources:** [gateway/src/types.ts:11-39]()

---

## Key Status Types

Each API key has a status that controls whether requests are allowed. The `KeyStatus` type defines five possible states:

```mermaid
stateDiagram-v2
    [*] --> active: Key created
    active --> expired: Expiration time reached
    active --> limit_exceeded: Spending limit exceeded
    active --> disabled: Manually disabled
    active --> blocked: Cost calculation failed
    
    expired --> active: Expiration cleared
    limit_exceeded --> active: New time period or limit increased
    disabled --> active: Manually re-enabled
    blocked --> active: Issue resolved
```

### Status Descriptions

| Status | Value | Description |
|--------|-------|-------------|
| **Active** | `'active'` | Normal operating status; requests are allowed |
| **Expired** | `'expired'` | Key has passed its expiration date |
| **Limit Exceeded** | `'limit-exceeded'` | Spending limit was exceeded at key, user, or project level |
| **Disabled** | `'disabled'` | Manually disabled by administrator |
| **Blocked** | `'blocked'` | Temporarily blocked after receiving a valid response that couldn't be costed |

The status is stored in the `keyStatus` table in D1 with an optional expiration time. Status overrides expire automatically when `expiresAt` is reached.

**Sources:** [gateway/src/types.ts:3-8](), [gateway/limits-schema.sql:18-24](), [gateway/src/db.ts:17-23]()

---

## Configuration

API keys are configured in the `config.apiKeys` object in [deploy/src/config.ts](). Each entry maps a key string to its configuration:

```typescript
// Configuration structure
apiKeys: {
  'paig_your_actual_key_here': {
    id: number,
    project: number,
    user?: number,
    providers: ProviderKeys[] | '__all__',
    spendingLimitDaily?: number,
    spendingLimitWeekly?: number,
    spendingLimitMonthly?: number,
    spendingLimitTotal?: number,
  }
}
```

### Configuration Example

```typescript
apiKeys: {
  'paig_abc123def456': {
    id: 3,
    project: 1,                    // Must belong to a project
    user: 2,                       // Optional user assignment
    providers: ['openai', 'groq'], // List of allowed provider keys
    spendingLimitDaily: 1.0,       // $1 per day
    spendingLimitWeekly: 5.0,      // $5 per week
    spendingLimitMonthly: 10.0,    // $10 per month
    spendingLimitTotal: 50.0,      // $50 lifetime limit
  },
  'paig_temporary_key': {
    id: 4,
    project: 1,
    providers: '__all__',          // Access to all configured providers
    spendingLimitTotal: 0.5,       // Useful for temporary keys
  },
}
```

### Field Requirements

- **id**: Must be unique across all keys
- **project**: Must reference a valid project ID
- **user**: Optional; if set, must reference a valid user ID in the project
- **providers**: Either an array of provider keys or the special string `'__all__'`
- **spending limits**: All optional; limits are in USD

**Sources:** [deploy/example.config.ts:88-104](), [deploy/test.config.ts:64-76]()

---

## Spending Limits Hierarchy

The gateway enforces spending limits at three entity levels and four time scopes, creating a hierarchical limit system:

```mermaid
graph TB
    Request["API Request"]
    
    subgraph "Entity Levels"
        KeyLimits["Key Limits<br/>(keySpendingLimit*)"]
        UserLimits["User Limits<br/>(userSpendingLimit*)"]
        ProjectLimits["Project Limits<br/>(projectSpendingLimit*)"]
    end
    
    subgraph "Time Scopes"
        Daily["Daily<br/>(UTC day)"]
        Weekly["Weekly<br/>(Sunday-Saturday)"]
        Monthly["Monthly<br/>(Calendar month)"]
        Total["Total<br/>(Lifetime)"]
    end
    
    Request --> KeyLimits
    Request --> UserLimits
    Request --> ProjectLimits
    
    KeyLimits --> Daily
    KeyLimits --> Weekly
    KeyLimits --> Monthly
    KeyLimits --> Total
    
    UserLimits --> Daily
    UserLimits --> Weekly
    UserLimits --> Monthly
    
    ProjectLimits --> Daily
    ProjectLimits --> Weekly
    ProjectLimits --> Monthly
```

### Limit Levels

1. **Key-Level Limits** - Apply to a single API key
   - `keySpendingLimitDaily`
   - `keySpendingLimitWeekly`
   - `keySpendingLimitMonthly`
   - `keySpendingLimitTotal` (unique to keys)

2. **User-Level Limits** - Aggregate across all keys for a user
   - `userSpendingLimitDaily`
   - `userSpendingLimitWeekly`
   - `userSpendingLimitMonthly`

3. **Project-Level Limits** - Aggregate across all keys in a project
   - `projectSpendingLimitDaily`
   - `projectSpendingLimitWeekly`
   - `projectSpendingLimitMonthly`

### Enforcement

All limits are enforced **before** the request is forwarded to the provider. If any limit is exceeded:

1. The key status is updated to `'limit-exceeded'`
2. The request is rejected with HTTP 403
3. The status remains until the next time period begins or limits are adjusted

The `spend` table tracks usage across all entity types and scopes simultaneously, allowing efficient limit checking.

**Sources:** [gateway/src/types.ts:20-32](), [gateway/src/db.ts:48-91](), [gateway/limits-schema.sql:1-16]()

---

## Provider Access Control

API keys specify which providers they can access through the `providers` field. This enables fine-grained control over which AI services each key can use.

### Provider Specification

```mermaid
graph LR
    APIKey["API Key Config"]
    
    subgraph "Provider Access Options"
        Explicit["Explicit List<br/>['openai', 'groq']"]
        All["All Providers<br/>'__all__'"]
    end
    
    subgraph "Provider Pool"
        OpenAI["OpenAI Provider"]
        Groq["Groq Provider"]
        Anthropic["Anthropic Provider"]
        Google["Google Vertex"]
        Bedrock["AWS Bedrock"]
    end
    
    APIKey --> Explicit
    APIKey --> All
    
    Explicit --> OpenAI
    Explicit --> Groq
    
    All --> OpenAI
    All --> Groq
    All --> Anthropic
    All --> Google
    All --> Bedrock
```

### Configuration Methods

**1. Explicit Provider List**
```typescript
providers: ['openai', 'groq', 'anthropic']
```

The key can only access the specified providers. Provider keys must match keys in `config.providers`.

**2. All Providers**
```typescript
providers: '__all__'
```

Special string that grants access to all providers configured in `config.providers`. Useful for administrative or testing keys.

### Runtime Resolution

During request processing, the gateway:

1. Resolves the provider keys to full `ProviderProxy` objects
2. Includes provider-specific credentials and configuration
3. Stores the resolved list in `ApiKeyInfo.providers`

**Sources:** [gateway/src/types.ts:33-37](), [deploy/example.config.ts:95-96](), [deploy/test.config.ts:70-74]()

---

## Routing Groups

API keys can reference routing groups for sophisticated load balancing and failover strategies. Routing groups are configured at the project level and referenced by name in key configurations.

### Routing Group Structure

```typescript
routingGroups: {
  'group-name': [
    { key: 'provider-key', priority?: number, weight?: number }
  ]
}
```

### Priority and Weight

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `priority` | Higher values tried first | `0, -1, -2, ...` (by position) |
| `weight` | Load balancing within same priority | `1` |

### Example Configuration

```typescript
routingGroups: {
  'openai-with-fallback': [
    { key: 'openai', priority: 10, weight: 1 },  // Try first
    { key: 'groq', priority: 5, weight: 1 },     // Fallback
  ],
  'balanced-llm': [
    { key: 'openai', weight: 3 },  // 75% of traffic
    { key: 'groq', weight: 1 },    // 25% of traffic
  ],
}
```

Clients can use routing groups by including the group name in requests. The gateway selects providers based on priority, then uses weighted random selection within the same priority level.

**Sources:** [gateway/src/types.ts:37](), [deploy/example.config.ts:72-86]()

---

## Database Storage

API keys and their associated data are stored across multiple database tables and caching layers.

```mermaid
graph TB
    subgraph "Configuration File"
        ConfigFile["deploy/src/config.ts<br/>apiKeys object"]
    end
    
    subgraph "Runtime Storage"
        KVCache["KV Store<br/>apiKeyAuth:v:{key}"]
        D1Spend["D1 spend table<br/>(entityType, entityId, scope)"]
        D1Status["D1 keyStatus table<br/>(id, status, expiresAt)"]
    end
    
    subgraph "Database Abstractions"
        KeysDb["KeysDb<br/>getApiKey()<br/>disableKey()"]
        KeysDbD1["KeysDbD1<br/>getDbKeyStatus()"]
        LimitDb["LimitDb<br/>incrementSpend()<br/>updateKeyLimits()"]
        LimitDbD1["LimitDbD1"]
    end
    
    ConfigFile --> KeysDb
    KeysDb --> KVCache
    KeysDb --> D1Status
    KeysDbD1 -.extends.-> KeysDb
    
    LimitDb --> D1Spend
    LimitDbD1 -.extends.-> LimitDb
    
    KeysDbD1 --> D1Status
    LimitDbD1 --> D1Spend
```

### KeysDb API

The `KeysDb` abstract class defines the interface for key management:

```typescript
abstract class KeysDb {
  abstract getApiKey(key: string): Promise<ApiKeyInfo | null>
  abstract disableKey(
    id: number, 
    reason: string, 
    newStatus: KeyStatus, 
    expirationTtl?: number
  ): Promise<void>
}
```

**Methods:**

- `getApiKey(key)` - Retrieves complete key information including providers, limits, and status
- `disableKey(id, reason, newStatus, expirationTtl)` - Updates key status with optional expiration

### KeyStatus Table Schema

```sql
CREATE TABLE IF NOT EXISTS keyStatus (
  id INTEGER NOT NULL PRIMARY KEY,
  status TEXT NOT NULL,
  expiresAt TIMESTAMP  -- null if permanent
);
```

The `keyStatus` table stores temporary status overrides. When a key is disabled or blocked, an entry is inserted with:

- Permanent status change: `expiresAt = NULL`
- Temporary status: `expiresAt = datetime('now', '{ttl} seconds')`

The `KeysDbD1.getDbKeyStatus()` method only returns statuses where `expiresAt > datetime('now')`, automatically cleaning up expired status overrides.

**Sources:** [gateway/src/db.ts:3-46](), [gateway/limits-schema.sql:18-24]()

---

## Limit Management

The `LimitDb` abstraction manages spending limits and tracks usage across the hierarchical limit system.

### LimitDb API

```typescript
abstract class LimitDb {
  abstract incrementSpend(
    spendScopes: SpendScope[], 
    spend: number
  ): Promise<ExceededScope[]>
  
  abstract updateKeyLimits(
    keyId: number, 
    update: KeyLimitUpdate
  ): Promise<void>
}
```

### Spend Tracking Flow

```mermaid
sequenceDiagram
    participant Request
    participant LimitDb
    participant D1
    participant KeysDb
    
    Request->>LimitDb: incrementSpend(scopes, $0.05)
    
    LimitDb->>D1: INSERT/UPDATE spend table<br/>(entityType, entityId, scope)
    D1-->>LimitDb: RETURNING exceeded scopes
    
    alt Limit Exceeded
        LimitDb-->>Request: [{ entityType: 'key', scope: 'daily' }]
        Request->>KeysDb: disableKey(id, 'limit-exceeded')
        KeysDb->>D1: INSERT keyStatus
    else Within Limits
        LimitDb-->>Request: []
    end
```

### Spend Table Structure

| Column | Type | Description |
|--------|------|-------------|
| `entityType` | INTEGER | 1=project, 2=user, 3=key |
| `entityId` | INTEGER | ID of the entity |
| `scope` | INTEGER | 1=daily, 2=weekly, 3=monthly, 4=total |
| `scopeInterval` | INTEGER | Days since 1970-01-01 (65536 for total) |
| `spendingLimit` | REAL | Limit in USD (NULL if not set) |
| `spend` | REAL | Current spend in this scope |

The `incrementSpend` method:

1. Inserts or updates multiple `spend` rows atomically
2. Compares `spend` against `spendingLimit` in the same query
3. Returns any exceeded scopes for immediate action

**Sources:** [gateway/src/db.ts:92-245](), [gateway/limits-schema.sql:1-16]()

---

## Key Generation

API keys should follow the format `paig_` followed by a secure random string. The repository includes a generation utility:

```bash
npm run generate-api-key
```

This generates a cryptographically secure API key suitable for production use. The generated key should be:

1. Copied into `deploy/src/config.ts` in the `apiKeys` object
2. Distributed securely to the intended user
3. Never committed to version control in plaintext

**Note:** The example configuration files include placeholder keys that must be replaced with real generated keys before deployment.

**Sources:** [deploy/example.config.ts:89](), [README.md:46-50]()

---

## Testing

The test infrastructure includes predefined API keys with specific characteristics for testing various scenarios:

### Test Keys

| Key | ID | Description |
|-----|----|----|
| `'healthy-key'` | 3 | Normal operational key with reasonable limits |
| `'low-limit-key'` | 4 | Key with $0.01 daily limit for testing limit enforcement |

### TestKeysDB

The test suite uses a mock `TestKeysDB` that provides these predefined keys without requiring database setup. Each test runs with a fresh D1 database and empty KV store.

```typescript
beforeEach(async () => {
  await env.limitsDB.prepare(RESET_SQL).run()
  const keys = await env.KV.list()
  if (keys.keys.length !== 0) {
    throw new Error('KV store is not empty before test.')
  }
})
```

**Sources:** [deploy/test.config.ts:64-76](), [deploy/test/index.spec.ts:15-31]()

---

# Page: Provider Configuration

# Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document details how to configure individual AI provider connections in the Pydantic AI Gateway. Provider configuration defines the target endpoints, authentication credentials, and behavior for each provider that the gateway can proxy requests to.

For information about the provider abstraction layer and implementation details, see [DefaultProviderProxy](#5.1). For specific provider integrations and their capabilities, see [Provider Integrations](#6).

## Overview

Providers in the gateway are configured as a map of provider keys to `ProviderProxy` objects. Each provider configuration specifies:
- Which provider implementation to use (`providerId`)
- Where to forward requests (`baseUrl`)
- How to authenticate with the provider (`credentials`)
- Whether to inject cost estimates into responses (`injectCost`)
- Optional provider-specific settings

The provider key is user-defined and used to reference the provider in API key configurations and routing groups.

```mermaid
graph TB
    subgraph "Configuration File"
        Config["config object"]
        Providers["providers map"]
        ProviderA["provider key 'a'"]
        ProviderB["provider key 'b'"]
        ProviderC["provider key 'c'"]
    end
    
    subgraph "ProviderProxy Objects"
        ProxyA["ProviderProxy<br/>providerId: 'openai'<br/>baseUrl: api.openai.com<br/>credentials: API_KEY"]
        ProxyB["ProviderProxy<br/>providerId: 'anthropic'<br/>baseUrl: api.anthropic.com<br/>credentials: API_KEY"]
        ProxyC["ProviderProxy<br/>providerId: 'google-vertex'<br/>baseUrl: aiplatform.googleapis.com<br/>credentials: SERVICE_JSON"]
    end
    
    subgraph "API Key Configuration"
        KeyConfig["apiKeys map"]
        Key1["api key 'paig_xxx'"]
        KeyProviders["providers: ['a', 'b']"]
    end
    
    Config --> Providers
    Providers --> ProviderA
    Providers --> ProviderB
    Providers --> ProviderC
    ProviderA --> ProxyA
    ProviderB --> ProxyB
    ProviderC --> ProxyC
    
    KeyConfig --> Key1
    Key1 --> KeyProviders
    KeyProviders -.->|references| ProviderA
    KeyProviders -.->|references| ProviderB
```

**Sources:** [deploy/example.config.ts:38-70](), [deploy/test.config.ts:23-62]()

## ProviderProxy Interface

The `ProviderProxy` interface defines the configuration schema for each provider. This interface is used both in the configuration file and internally by the gateway to manage provider connections.

```mermaid
classDiagram
    class ProviderProxy {
        +ProviderID providerId
        +string baseUrl
        +boolean injectCost
        +string credentials
        +string? profile
        +boolean? disableKey
        +boolean? isBuiltIn
    }
    
    class ProviderID {
        <<enumeration>>
        openai
        anthropic
        google-vertex
        groq
        bedrock
        test
    }
    
    class ApiKeyInfo {
        +ProviderProxy[] providers
        +Record routingGroups
    }
    
    ProviderProxy --> ProviderID
    ApiKeyInfo --> ProviderProxy
```

The interface is defined at [gateway/src/types.ts:59-81]() and includes the following fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `providerId` | `ProviderID` | Yes | Determines which provider implementation handles the request |
| `baseUrl` | `string` | Yes | Target URL where requests are forwarded |
| `injectCost` | `boolean` | Yes | Whether to inject cost estimates from `@pydantic/genai-prices` |
| `credentials` | `string` | Yes | Authentication credentials (API key or service account JSON) |
| `profile` | `string` | No | Selects a specific provider when multiple share the same `providerId` |
| `disableKey` | `boolean` | No | Whether to disable the API key on error (defaults to `true`) |
| `isBuiltIn` | `boolean` | No | Marks platform-managed providers (vs. user-configured) |

**Sources:** [gateway/src/types.ts:59-81]()

## Configuration Fields

### providerId

The `providerId` field determines which provider implementation processes the request. Valid values are defined by the `ProviderID` type at [gateway/src/types.ts:41-53]():

```typescript
type ProviderID = 'groq' | 'openai' | 'google-vertex' | 'anthropic' | 'test' | 'bedrock'
```

Each provider ID maps to a specific provider implementation class that handles:
- Request preprocessing and URL construction
- Authentication header generation
- Response parsing and usage extraction
- Cost calculation using `@pydantic/genai-prices`

The gateway validates provider IDs using the `guardProviderID` function at [gateway/src/types.ts:55-57]().

### baseUrl

The `baseUrl` field specifies the target endpoint where the gateway forwards requests. This allows you to:
- Use official provider APIs (e.g., `https://api.openai.com/v1`)
- Use regional endpoints (e.g., Google Vertex AI regional URLs)
- Point to proxy or testing endpoints (e.g., `http://localhost:8005/openai` in tests)
- Use provider-compatible services (e.g., Azure OpenAI with OpenAI provider ID)

The base URL is combined with request paths by each provider implementation. For example:
- OpenAI requests to `/openai/chat/completions` become `{baseUrl}/chat/completions`
- Google Vertex requests include project and location information in the final URL

### credentials

The `credentials` field contains authentication information required to authenticate with the target provider. The format depends on the provider:

| Provider ID | Credential Format | Usage |
|-------------|-------------------|-------|
| `openai` | API Key | Added as `Authorization: Bearer {credentials}` |
| `anthropic` | API Key | Added as `x-api-key: {credentials}` |
| `groq` | API Key | Added as `Authorization: Bearer {credentials}` |
| `google-vertex` | Service Account JSON | Used for OAuth2 token generation |
| `bedrock` | AWS Bearer Token | Added as `Authorization: Bearer {credentials}` |

**Security Note:** Credentials should be loaded from environment variables using `env.VARIABLE_NAME` rather than hardcoded in configuration files.

### injectCost

When `injectCost` is `true`, the gateway calculates the cost of each request using the `@pydantic/genai-prices` library and injects it into the response's usage object. This provides clients with immediate cost visibility.

Example response with injected cost:
```json
{
  "usage": {
    "prompt_tokens": 100,
    "completion_tokens": 50,
    "total_tokens": 150,
    "cost": 0.00225
  }
}
```

Cost injection is performed after extracting usage information from the provider's response. See [DefaultProviderProxy](#5.1) for implementation details.

### profile

The optional `profile` field disambiguates between multiple providers with the same `providerId`. This is useful when you want to configure:
- Multiple OpenAI-compatible endpoints (e.g., Azure OpenAI, OpenRouter, local models)
- Different regions for the same provider
- Testing vs. production endpoints

When multiple providers share a provider ID, clients can specify which profile to use in their requests.

### disableKey

The `disableKey` field controls whether the gateway should disable an API key when a provider returns an error that indicates invalid credentials or blocked responses. Defaults to `true` if not specified.

Set to `false` for testing or when you want to manually manage key status rather than having the gateway automatically disable keys.

### isBuiltIn

The `isBuiltIn` field marks providers that are managed by the platform rather than user-configured. This is primarily used for internal provider management and doesn't affect provider behavior from a user perspective.

**Sources:** [gateway/src/types.ts:59-81]()

## Provider ID Reference

The gateway supports the following provider IDs, each mapping to a specific implementation:

```mermaid
graph LR
    subgraph "Provider IDs"
        OpenAI["openai"]
        Anthropic["anthropic"]
        GoogleVertex["google-vertex"]
        Groq["groq"]
        Bedrock["bedrock"]
        Test["test"]
    end
    
    subgraph "Implementation Classes"
        OpenAIProvider["OpenAIProvider"]
        AnthropicProvider["AnthropicProvider"]
        GoogleVertexProvider["GoogleVertexProvider"]
        GroqProvider["GroqProvider"]
        BedrockProvider["BedrockProvider"]
        TestProvider["Test Provider"]
    end
    
    subgraph "Base Class"
        DefaultProviderProxy["DefaultProviderProxy"]
    end
    
    OpenAI --> OpenAIProvider
    Anthropic --> AnthropicProvider
    GoogleVertex --> GoogleVertexProvider
    Groq --> GroqProvider
    Bedrock --> BedrockProvider
    Test --> TestProvider
    
    OpenAIProvider -.extends.-> DefaultProviderProxy
    AnthropicProvider -.extends.-> DefaultProviderProxy
    GoogleVertexProvider -.extends.-> DefaultProviderProxy
    GroqProvider -.extends.-> DefaultProviderProxy
    BedrockProvider -.extends.-> DefaultProviderProxy
```

| Provider ID | Provider | Authentication | Special Features |
|-------------|----------|----------------|------------------|
| `openai` | OpenAI | API Key (Bearer token) | Chat completions, embeddings, streaming |
| `anthropic` | Anthropic | API Key (x-api-key header) | Claude models, built-in tools, prompt caching |
| `google-vertex` | Google Vertex AI | Service Account JSON (OAuth2) | Multiple APIs, regional endpoints, Anthropic-on-Vertex |
| `groq` | Groq | API Key (Bearer token) | OpenAI-compatible API |
| `bedrock` | AWS Bedrock | AWS Bearer Token | EventStream format, AWS-specific streaming |
| `test` | Testing | Any string | Used in test configurations only |

**Sources:** [gateway/src/types.ts:41-53]()

## Example Configurations

### OpenAI Configuration

```typescript
providers: {
  'openai-prod': {
    providerId: 'openai',
    baseUrl: 'https://api.openai.com/v1',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,
  }
}
```

This configuration:
- Uses the OpenAI provider implementation
- Connects to the official OpenAI API
- Injects cost estimates into responses
- Authenticates using the OpenAI API key from environment

**Sources:** [deploy/example.config.ts:41-50]()

### Anthropic Configuration

```typescript
providers: {
  'anthropic-prod': {
    providerId: 'anthropic',
    baseUrl: 'https://api.anthropic.com',
    injectCost: true,
    credentials: env.ANTHROPIC_API_KEY,
  }
}
```

The Anthropic provider uses the `x-api-key` header for authentication and supports Claude models with features like prompt caching and built-in tools.

**Sources:** [deploy/example.config.ts:58-63]()

### Google Vertex AI Configuration

```typescript
providers: {
  'google-vertex-us': {
    providerId: 'google-vertex',
    baseUrl: 'https://us-central1-aiplatform.googleapis.com',
    injectCost: true,
    credentials: env.GOOGLE_SERVICE_ACCOUNT_KEY,
  }
}
```

Google Vertex requires:
- A service account JSON key as credentials
- A regional base URL (e.g., `us-central1`, `europe-west1`)
- The provider handles OAuth2 token generation automatically

**Sources:** [deploy/example.config.ts:52-57]()

### Groq Configuration

```typescript
providers: {
  'groq-prod': {
    providerId: 'groq',
    baseUrl: 'https://api.groq.com',
    injectCost: true,
    credentials: env.GROQ_API_KEY,
  }
}
```

Groq uses an OpenAI-compatible API, so the provider implementation is similar but with Groq-specific endpoints and pricing.

**Sources:** [deploy/example.config.ts:51]()

### AWS Bedrock Configuration

```typescript
providers: {
  'bedrock-us-east': {
    providerId: 'bedrock',
    baseUrl: 'https://bedrock-runtime.us-east-1.amazonaws.com',
    injectCost: true,
    credentials: env.AWS_BEARER_TOKEN_BEDROCK,
  }
}
```

Bedrock requires:
- A regional base URL (e.g., `us-east-1`, `us-west-2`)
- AWS bearer token for authentication
- The provider handles AWS EventStream format for streaming responses

**Sources:** [deploy/example.config.ts:64-69]()

### Test Configuration

Test configurations use proxy VCR endpoints for deterministic testing:

```typescript
providers: {
  'openai-test': {
    providerId: 'openai',
    baseUrl: 'http://localhost:8005/openai',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,
  }
}
```

The `localhost:8005` endpoint is the proxy-vcr server that records and replays provider interactions. See [VCR Proxy](#9.2) for more information.

**Sources:** [deploy/test.config.ts:26-35]()

## Linking Providers to API Keys

Providers are linked to API keys through the `providers` field in the API key configuration. This field can specify:

1. **Explicit Provider List:** An array of provider keys that the API key can use
2. **All Providers:** The special value `'__all__'` to grant access to all configured providers

```mermaid
graph TB
    subgraph "Provider Configuration"
        ProvA["Provider 'a'<br/>providerId: openai"]
        ProvB["Provider 'b'<br/>providerId: groq"]
        ProvC["Provider 'c'<br/>providerId: anthropic"]
    end
    
    subgraph "API Key Configurations"
        Key1["API Key 1<br/>providers: ['a', 'b']"]
        Key2["API Key 2<br/>providers: '__all__'"]
        Key3["API Key 3<br/>providers: ['c']"]
    end
    
    subgraph "Runtime Resolution"
        KeyInfo["ApiKeyInfo.providers<br/>(ProviderProxy & {key})[]"]
    end
    
    Key1 -.->|can access| ProvA
    Key1 -.->|can access| ProvB
    Key2 -.->|can access| ProvA
    Key2 -.->|can access| ProvB
    Key2 -.->|can access| ProvC
    Key3 -.->|can access| ProvC
    
    ProvA --> KeyInfo
    ProvB --> KeyInfo
    ProvC --> KeyInfo
```

Example configurations:

```typescript
apiKeys: {
  'api-key-1': {
    id: 1,
    project: 1,
    providers: ['openai-prod', 'groq-prod'],  // Explicit list
    // ...
  },
  'api-key-2': {
    id: 2,
    project: 1,
    providers: '__all__',  // Access to all providers
    // ...
  }
}
```

At runtime, the gateway resolves provider keys to `ProviderProxy` objects and attaches them to the `ApiKeyInfo` structure defined at [gateway/src/types.ts:11-39](). The resolved providers are available as `ApiKeyInfo.providers`, which is an array of `ProviderProxy` objects augmented with their configuration key.

**Sources:** [deploy/example.config.ts:88-104](), [deploy/test.config.ts:64-76](), [gateway/src/types.ts:33]()

## Configuration Flow

The following diagram shows how provider configuration flows from the configuration file through the deployment process to runtime:

```mermaid
sequenceDiagram
    participant ConfigFile as "config.ts"
    participant Build as "Build Process"
    participant Worker as "Cloudflare Worker"
    participant Request as "Client Request"
    participant KeysDb as "KeysDb"
    participant Provider as "Provider Implementation"
    
    ConfigFile->>Build: providers map
    ConfigFile->>Build: apiKeys map
    Build->>Worker: Deploy with config
    
    Request->>Worker: POST /openai/...
    Worker->>KeysDb: apiKeyAuth()
    KeysDb->>KeysDb: Resolve providers array
    KeysDb-->>Worker: ApiKeyInfo with ProviderProxy[]
    
    Worker->>Worker: getProviderProxies()
    Worker->>Provider: Create provider instance
    Provider->>Provider: Use baseUrl + credentials
    Provider-->>Request: Forwarded response
```

During deployment:
1. The configuration file defines providers and links them to API keys
2. The build process validates the configuration schema
3. Cloudflare Workers receives the configuration as part of the deployment

During request processing:
1. The authentication system looks up the API key
2. The `providers` array is resolved to full `ProviderProxy` objects
3. The gateway creates provider instances using the configuration
4. Providers use `baseUrl` and `credentials` to forward requests

**Sources:** [gateway/src/types.ts:11-39](), [gateway/src/types.ts:59-81]()

---

# Page: Routing Groups

# Routing Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)

</details>



## Purpose and Scope

Routing groups enable load balancing and automatic failover across multiple AI providers in the Pydantic AI Gateway. A routing group defines an ordered list of providers that can handle requests for a particular route, with configurable priority levels and weights to control selection behavior.

For information about configuring individual providers, see [Provider Configuration](#3.3). For details about API key provider access control, see [API Keys](#3.2).

**Sources:** [gateway/src/gateway.ts:94-149](), [deploy/example.config.ts:71-86]()

## Overview

Routing groups allow a single route (e.g., `/openai-with-fallback`) to map to multiple provider configurations. When a request arrives, the gateway selects providers from the routing group based on priority and weight, attempting each provider in order until one succeeds or all fail.

Key capabilities:
- **Failover**: Automatically retry with alternate providers if a provider returns retryable errors (429, 5xx)
- **Load balancing**: Distribute traffic across providers using weighted random sampling
- **Priority tiers**: Define primary and backup providers with explicit priority levels

**Sources:** [gateway/src/gateway.ts:94-149](), [Diagram 3 in system architecture]()

## Configuration Structure

### Basic Schema

Routing groups are defined in the `routingGroups` section of the configuration object. Each routing group is identified by a route name and contains an array of provider references with optional priority and weight values.

```typescript
routingGroups: {
  'route-name': [
    { key: 'provider-key', priority?: number, weight?: number },
    // ... more providers
  ],
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `key` | string | Yes | - | Reference to a provider key from `config.providers` |
| `priority` | number | No | Negative index | Higher values are tried first |
| `weight` | number | No | 1 | Relative probability within same priority level |

**Sources:** [deploy/example.config.ts:72-86]()

### Configuration Examples

#### Example 1: Priority-Based Failover

```typescript
'openai-with-fallback': [
  { key: 'a', priority: 10, weight: 1 },  // Try OpenAI first
  { key: 'b', priority: 5, weight: 1 },   // Fall back to Groq
]
```

This configuration attempts OpenAI (priority 10) first. If OpenAI fails with a retryable error (429, 5xx), the gateway automatically retries with Groq (priority 5).

#### Example 2: Weighted Load Balancing

```typescript
'balanced-llm': [
  { key: 'a', weight: 3 },  // OpenAI gets 75% of traffic
  { key: 'b', weight: 1 },  // Groq gets 25% of traffic
]
```

With identical (default) priority, providers are selected randomly based on weight. OpenAI receives 3/(3+1) = 75% of requests.

#### Example 3: Backward Compatible

```typescript
'all-providers': [
  { key: 'a' },
  { key: 'b' },
  { key: 'c' },
  { key: 'd' }
]
```

When priority and weight are omitted, providers receive default priority based on array position (priority = -index) and default weight of 1.

**Sources:** [deploy/example.config.ts:75-86]()

## Route Resolution

### Diagram: Route to Provider Resolution

```mermaid
graph TB
    Request["Incoming Request<br/>/route-name/path"]
    Extract["Extract route segment"]
    Check["Check routingGroups[route]"]
    Group["Routing Group Found"]
    Provider["Single Provider Found"]
    Error["404: Route not found"]
    
    Request --> Extract
    Extract --> Check
    Check -->|"routingGroup exists"| Group
    Check -->|"route in providerProxyMapping"| Provider
    Check -->|"neither exists"| Error
    
    Group --> Algorithm["Apply routing algorithm"]
    Provider --> Single["Return single provider"]
    
    Algorithm --> Ordered["Ordered ProviderProxy[]"]
    Single --> Ordered
    
    style Request fill:#f9f9f9
    style Ordered fill:#f9f9f9
```

**Sources:** [gateway/src/gateway.ts:94-110]()

### Resolution Logic

The `getProviderProxies` function implements route resolution with the following precedence:

1. **Routing group match**: If `routingGroups[route]` exists, use the routing algorithm
2. **Direct provider match**: If `providerProxyMapping[route]` exists, return that single provider
3. **Not found**: Return 404 error with list of supported routes

```typescript
const routingGroup = routingGroups?.[route]
if (!routingGroup) {
  if (route in providerProxyMapping) {
    return [providerProxyMapping[route]!]
  }
  return { status: 404, message: `Route not found: ${route}. Supported values: ...` }
}
```

**Note**: Routing groups take precedence over provider keys with the same name. If both `routingGroups['openai']` and `providers.openai` exist, the routing group is used.

**Sources:** [gateway/src/gateway.ts:99-110]()

## Routing Algorithm

### Diagram: Provider Selection Algorithm

```mermaid
flowchart TD
    Start["Input: routingGroup items"]
    Normalize["Normalize each item:<br/>priority = priority ?? -index<br/>weight = max(0, weight ?? 1)"]
    GroupByPriority["Group items by priority"]
    SortPriorities["Sort priorities descending<br/>(higher priority first)"]
    
    LoopStart{"More priority<br/>groups?"}
    GetGroup["Get next priority group"]
    WeightedSample["Apply weightedRandomSample()<br/>to group"]
    AppendResults["Append results to ordered list"]
    
    LoopEnd["Continue loop"]
    MapToProxies["Map keys to ProviderProxy objects<br/>from providerProxyMapping"]
    FilterValid["Filter out missing providers"]
    CheckEmpty{"Result<br/>empty?"}
    ReturnError["Return 400:<br/>No providers in routing group"]
    ReturnProxies["Return ProviderProxy[]"]
    
    Start --> Normalize
    Normalize --> GroupByPriority
    GroupByPriority --> SortPriorities
    SortPriorities --> LoopStart
    
    LoopStart -->|Yes| GetGroup
    GetGroup --> WeightedSample
    WeightedSample --> AppendResults
    AppendResults --> LoopEnd
    LoopEnd --> LoopStart
    
    LoopStart -->|No| MapToProxies
    MapToProxies --> FilterValid
    FilterValid --> CheckEmpty
    CheckEmpty -->|Yes| ReturnError
    CheckEmpty -->|No| ReturnProxies
    
    style Start fill:#f9f9f9
    style ReturnProxies fill:#f9f9f9
```

**Sources:** [gateway/src/gateway.ts:112-148]()

### Algorithm Steps

The routing algorithm consists of three phases:

#### Phase 1: Normalization

Each routing group item receives default values:
- `priority`: Defaults to `-index` (e.g., first item = 0, second = -1, third = -2)
- `weight`: Defaults to 1, negative values are normalized to 0

```typescript
const normalizedItems = routingGroup.map((item, index) => ({
  ...item,
  priority: item.priority ?? -index,
  weight: Math.max(0, item.weight ?? 1),
}))
```

**Sources:** [gateway/src/gateway.ts:114-118]()

#### Phase 2: Priority Grouping and Sorting

Items are grouped by priority level, then priorities are sorted in descending order (higher priority = earlier attempt):

```typescript
const priorityGroups = new Map<number, typeof normalizedItems>()
for (const item of normalizedItems) {
  const group = priorityGroups.get(item.priority) ?? []
  group.push(item)
  priorityGroups.set(item.priority, group)
}

const sortedPriorities = Array.from(priorityGroups.keys()).sort((a, b) => b - a)
```

**Sources:** [gateway/src/gateway.ts:121-129]()

#### Phase 3: Weighted Random Sampling

Within each priority group, items are ordered using weighted random sampling via `weightedRandomSample()`:

```typescript
const orderedItems: typeof normalizedItems = []
for (const priority of sortedPriorities) {
  const group = priorityGroups.get(priority)!
  orderedItems.push(...weightedRandomSample(group))
}
```

**Sources:** [gateway/src/gateway.ts:133-137]()

### Weighted Random Sampling

The `weightedRandomSample` function implements sampling without replacement, where:
- Items with positive weight are selected proportionally to their weight
- Items with zero weight are randomly shuffled and appended after all positive-weight items

**Algorithm:**
1. Separate items into positive-weight and zero-weight groups
2. For positive-weight items:
   - Calculate total weight of remaining items
   - Generate random value in [0, totalWeight)
   - Select item when cumulative weight exceeds random value
   - Remove selected item and repeat
3. Shuffle zero-weight items using Fisher-Yates
4. Append shuffled zero-weight items to result

**Sources:** [gateway/src/gateway.ts:53-92]()

### Example Execution

Given this routing group:
```typescript
[
  { key: 'a', priority: 10, weight: 2 },
  { key: 'b', priority: 10, weight: 1 },
  { key: 'c', priority: 5, weight: 3 },
  { key: 'd', priority: 5, weight: 0 }
]
```

Execution produces:
1. Priority 10 group `[a, b]` → Weighted sample → ~67% chance 'a' first, ~33% 'b' first
2. Priority 5 group `[c, d]` → 'c' always before 'd' (since d has weight 0)

Possible outcomes:
- `[a, b, c, d]` (67% × 100%)
- `[b, a, c, d]` (33% × 100%)

**Sources:** [gateway/src/gateway.ts:112-149]()

## Integration with Gateway Request Flow

### Diagram: Request Flow with Routing Groups

```mermaid
sequenceDiagram
    participant Client
    participant gateway as gatewayFetch
    participant auth as apiKeyAuth
    participant router as getProviderProxies
    participant dispatch as Provider Dispatch Loop
    participant provider as ProviderProxy
    
    Client->>gateway: POST /openai-with-fallback/chat/completions
    gateway->>auth: Authenticate request
    auth-->>gateway: ApiKeyInfo with routingGroups
    
    gateway->>router: getProviderProxies(route, providerProxyMapping, routingGroups)
    
    Note over router: 1. Check routingGroups['openai-with-fallback']
    Note over router: 2. Normalize priority & weight
    Note over router: 3. Group by priority & sort
    Note over router: 4. Apply weightedRandomSample()
    
    router-->>gateway: [providerA, providerB, ...]
    
    loop For each provider (with automatic failover)
        gateway->>dispatch: Try next provider
        dispatch->>provider: proxy.dispatch()
        provider-->>dispatch: Result
        
        alt Success or Non-retryable Error
            dispatch-->>Client: Response
        else Retryable Error (429, 5xx)
            Note over dispatch: Continue to next provider
        end
    end
```

**Sources:** [gateway/src/gateway.ts:151-223](), [Diagram 3 in system architecture]()

### Request Lifecycle Integration

After authentication, the gateway obtains an ordered list of providers for the requested route:

```typescript
const { routingGroups } = apiKeyInfo
const providerProxyMapping: Record<string, ProviderProxy> = Object.fromEntries(
  apiKeyInfo.providers.map((p) => [p.key, p]),
)
const providerProxies = getProviderProxies(route, providerProxyMapping, routingGroups)
```

The gateway then attempts each provider in sequence:

```typescript
for (const providerProxy of providerProxies) {
  const ProxyCls = getProvider(providerProxy.providerId)
  const proxy = new ProxyCls({ /* ... */ })
  
  try {
    result = await proxy.dispatch()
  } catch (error) {
    // Connection error, try next provider
    continue
  }
  
  // Check if we should retry with next provider
  if ('unexpectedStatus' in result && isRetryableError(result.unexpectedStatus)) {
    continue
  }
  
  // Success or non-retryable error, break out of loop
  break
}
```

**Retryable errors** (handled by automatic failover):
- `429`: Rate limit exceeded
- `5xx`: Server errors (500-599)

**Sources:** [gateway/src/gateway.ts:163-223](), [gateway/src/gateway.ts:383-385]()

## API Key Provider Access Control

Routing groups can only reference providers that the API key has access to. The gateway filters the routing group items to include only providers present in the API key's `providers` list:

```typescript
const providerProxies = orderedItems
  .map(({ key }) => providerProxyMapping[key])
  .filter((x): x is ProviderProxy & { key: string } => !!x)

if (providerProxies.length === 0) {
  return {
    status: 400,
    message: `No providers included in routing group '${route}'...`,
  }
}
```

This ensures that even if a routing group references providers 'a', 'b', and 'c', an API key with `providers: ['a']` will only attempt provider 'a'.

**Sources:** [gateway/src/gateway.ts:139-147]()

## Use Cases

### High Availability Setup

Configure primary and backup providers with different priority levels:

```typescript
routingGroups: {
  'production-llm': [
    { key: 'openai-primary', priority: 100 },
    { key: 'openai-backup', priority: 50 },
    { key: 'anthropic-backup', priority: 10 }
  ]
}
```

### Cost Optimization

Balance traffic across providers with different pricing:

```typescript
routingGroups: {
  'cost-optimized': [
    { key: 'cheap-provider', weight: 7 },   // 70% traffic
    { key: 'premium-provider', weight: 3 }  // 30% traffic
  ]
}
```

### Multi-Region Deployment

Distribute load across regional endpoints:

```typescript
routingGroups: {
  'global-llm': [
    { key: 'us-east', weight: 2 },
    { key: 'us-west', weight: 2 },
    { key: 'eu-central', weight: 1 }
  ]
}
```

**Sources:** [deploy/example.config.ts:72-86]()

## Error Handling

### Missing Routing Group

When a route matches neither a routing group nor a direct provider, the gateway returns a 404 error listing all available routes:

```
Route not found: invalid-route. Supported values: openai, anthropic, openai-with-fallback, balanced-llm
```

**Sources:** [gateway/src/gateway.ts:106-109]()

### Empty Routing Group

If all providers in a routing group are filtered out (due to API key access restrictions), the gateway returns a 400 error:

```
No providers included in routing group 'route-name'. Add one or more providers to this routing group in the Pydantic AI Gateway console.
```

**Sources:** [gateway/src/gateway.ts:142-146]()

### All Providers Failed

If all providers in a routing group return non-retryable errors or connection failures, the gateway returns a 500 error:

```
Internal Server Error
```

**Sources:** [gateway/src/gateway.ts:225-226]()

## Configuration Best Practices

1. **Use explicit priorities** for critical failover scenarios to avoid relying on array order
2. **Set weight to 0** for providers that should only be used after all others fail
3. **Group providers by purpose** (e.g., `production-primary`, `production-backup`, `testing`) rather than creating one large routing group
4. **Test failover behavior** by temporarily disabling primary providers to verify backup providers work correctly
5. **Monitor weight distribution** in observability tools to ensure traffic is balanced as expected

**Sources:** [deploy/example.config.ts:71-86]()

---

# Page: Gateway Core

# Gateway Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This page provides a deep dive into the gateway's core request processing logic. It covers the entry point (`gatewayFetch`), authentication flow, route resolution, provider selection, dispatch with automatic fallback, and response handling. 

For detailed information on specific subsystems, see:
- Authentication caching and project state invalidation: [Authentication System](#4.2)
- Multi-level spending limits and enforcement: [Rate Limiting and Spending Limits](#4.3)
- Extending gateway behavior with custom logic: [Middleware System](#4.4)

---

## Overview

The Gateway Core implements the main request processing pipeline that transforms incoming HTTP requests into AI provider API calls. The pipeline consists of several sequential stages:

1. **Entry and routing**: Parse the request URL to determine the target provider or routing group
2. **Authentication**: Validate the API key and retrieve associated configuration
3. **Rate limiting**: Check if the request should be throttled
4. **Provider selection**: Determine which provider(s) to use based on routing configuration
5. **Dispatch**: Forward the request to the selected provider with automatic fallback on retryable errors
6. **Cost tracking**: Record spending and enforce limits
7. **Response**: Return the provider's response to the client

The core logic is implemented in `gateway/src/gateway.ts` and exposed through `gateway/src/index.ts`.

**Sources**: [gateway/src/gateway.ts:11-43](), [gateway/src/index.ts:46-69]()

---

## Entry Point Architecture

```mermaid
graph TB
    Client["Client Request"]
    gatewayFetch["gatewayFetch()<br/>(index.ts:46)"]
    IndexRoute["Index Route<br/>'/'"]
    GatewayRoute["Gateway Route<br/>'/{provider}/{path}'"]
    gateway["gateway()<br/>(gateway.ts:11)"]
    IndexResponse["ASCII Art Response"]
    GatewayResponse["Provider Response"]
    RefreshPrices["refreshGenaiPrices()"]
    
    Client --> gatewayFetch
    gatewayFetch --> RefreshPrices
    gatewayFetch --> IndexRoute
    gatewayFetch --> GatewayRoute
    IndexRoute --> IndexResponse
    GatewayRoute --> gateway
    gateway --> GatewayResponse
    
    IndexResponse --> Client
    GatewayResponse --> Client
```

The `gatewayFetch` function is the primary entry point for all requests. It performs initial request classification and delegates to either the index handler (for `/` requests) or the main `gateway` function.

| Function | Location | Purpose |
|----------|----------|---------|
| `gatewayFetch` | [gateway/src/index.ts:46-69]() | Entry point, handles routing and error boundary |
| `gateway` | [gateway/src/gateway.ts:11-43]() | Main request handler, orchestrates authentication and dispatch |
| `index` | [gateway/src/index.ts:71-94]() | Handles root path requests, returns gateway information |

The entry point also triggers `refreshGenaiPrices()` asynchronously to keep pricing data up-to-date for cost calculation.

**Sources**: [gateway/src/index.ts:46-69](), [gateway/src/gateway.ts:11-43]()

---

## Request Lifecycle

The following sequence diagram shows the complete flow of a request through the gateway core:

```mermaid
sequenceDiagram
    participant Client
    participant gatewayFetch
    participant gateway
    participant apiKeyAuth
    participant rateLimiter
    participant getProviderProxies
    participant gatewayWithLimiter
    participant ProviderProxy
    participant Provider
    
    Client->>gatewayFetch: "POST /{route}/{path}"
    gatewayFetch->>gateway: "gateway(request, proxyPath, ctx, options)"
    
    gateway->>gateway: "Parse route<br/>(/^\/([^/]+)\/(.*)$/)"
    Note over gateway: "Normalize legacy routes<br/>(openai-chat → openai)"
    
    gateway->>apiKeyAuth: "apiKeyAuth(request, ctx, options, rateLimiter)"
    apiKeyAuth-->>gateway: "ApiKeyInfo or Response"
    
    alt Authentication Failed
        gateway-->>Client: "401/403 Response"
    else Authentication Success
        gateway->>rateLimiter: "requestStart(apiKeyInfo)"
        rateLimiter-->>gateway: "null or error string"
        
        alt Rate Limited
            gateway-->>Client: "429 Too Many Requests"
        else Not Rate Limited
            gateway->>gatewayWithLimiter: "gatewayWithLimiter(...)"
            gatewayWithLimiter->>getProviderProxies: "getProviderProxies(route, mapping, routingGroups)"
            getProviderProxies-->>gatewayWithLimiter: "ProviderProxy[] or error"
            
            alt No Providers Found
                gatewayWithLimiter-->>Client: "404/400 Response"
            else Providers Available
                loop "For each provider (with fallback)"
                    gatewayWithLimiter->>ProviderProxy: "dispatch()"
                    ProviderProxy->>Provider: "Forward request"
                    Provider-->>ProviderProxy: "Response"
                    
                    alt Retryable Error (429, 5xx)
                        Note over gatewayWithLimiter: "Try next provider"
                    else Success or Non-Retryable
                        gatewayWithLimiter->>gatewayWithLimiter: "recordSpend()"
                        gatewayWithLimiter-->>Client: "Provider Response"
                    end
                end
            end
        end
    end
    
    gateway->>rateLimiter: "requestFinish()"
```

**Sources**: [gateway/src/gateway.ts:11-43](), [gateway/src/gateway.ts:151-284](), [gateway/src/index.ts:46-69]()

---

## Route Resolution and Normalization

The gateway extracts the provider route from the URL path using a regular expression pattern. The first path segment after the prefix identifies either a specific provider or a routing group.

### Route Parsing

```mermaid
graph LR
    URL["Request URL<br/>/openai/v1/chat/completions"]
    Regex["Route Regex<br/>/^\/([^/]+)\/(.*)$/"]
    Route["route: 'openai'"]
    RestPath["restOfPath: 'v1/chat/completions'"]
    
    URL --> Regex
    Regex --> Route
    Regex --> RestPath
```

The route parsing occurs in [gateway/src/gateway.ts:17-21]():

```typescript
const routeMatch = /^\/([^/]+)\/(.*)$/.exec(proxyPath)
if (!routeMatch) {
  return textResponse(404, 'Path not found')
}
let [, route, restOfPath] = routeMatch
```

### Legacy Route Compatibility

The gateway maintains backwards compatibility with older route formats by normalizing them to current provider IDs:

| Legacy Route | Normalized To | Line Reference |
|--------------|---------------|----------------|
| `openai-responses` | `openai` | [gateway/src/gateway.ts:24]() |
| `openai-chat` | `openai` | [gateway/src/gateway.ts:24]() |
| `chat` | `openai` | [gateway/src/gateway.ts:24]() |
| `responses` | `openai` | [gateway/src/gateway.ts:24]() |
| `google-vertex` | `gemini` | [gateway/src/gateway.ts:26-27]() |
| `bedrock` | `converse` | [gateway/src/gateway.ts:28-29]() |

**Sources**: [gateway/src/gateway.ts:17-30]()

---

## Provider Selection and Routing Groups

The `getProviderProxies` function determines which providers to use for a given route. It supports both direct provider mapping and weighted routing groups with priority-based failover.

### Provider Selection Logic

```mermaid
graph TB
    Route["Route Name"]
    CheckRoutingGroup{"Routing Group<br/>Exists?"}
    CheckProvider{"Provider<br/>Exists?"}
    RoutingGroupLogic["Routing Group Logic<br/>1. Normalize priority/weight<br/>2. Group by priority<br/>3. Random sample by weight"]
    DirectProvider["Return Single Provider"]
    NotFound["404 Route Not Found"]
    
    Route --> CheckRoutingGroup
    CheckRoutingGroup -->|Yes| RoutingGroupLogic
    CheckRoutingGroup -->|No| CheckProvider
    CheckProvider -->|Yes| DirectProvider
    CheckProvider -->|No| NotFound
    
    RoutingGroupLogic --> OrderedProviders["Ordered ProviderProxy[]"]
```

The function implements a two-phase sorting strategy:

1. **Priority Grouping**: Items are grouped by their `priority` value (higher priority first)
2. **Weighted Sampling**: Within each priority group, items are randomly selected based on their `weight`

### Weighted Random Sampling

The `weightedRandomSample` function ([gateway/src/gateway.ts:53-92]()) implements weighted random sampling without replacement. Items with zero weight always appear after items with positive weight, but are randomly ordered among themselves.

```typescript
// Normalization example (gateway/src/gateway.ts:114-118)
const normalizedItems = routingGroup.map((item, index) => ({
  ...item,
  priority: item.priority ?? -index,  // Default: order by position
  weight: Math.max(0, item.weight ?? 1),  // Default: weight 1, min 0
}))
```

### Provider Selection Table

| Scenario | Result | Line Reference |
|----------|--------|----------------|
| Routing group exists for route | Use routing group with priority/weight logic | [gateway/src/gateway.ts:100-148]() |
| No routing group, provider exists | Return single provider in array | [gateway/src/gateway.ts:102-104]() |
| No routing group, no provider | Return 404 with list of supported values | [gateway/src/gateway.ts:106-109]() |
| Routing group with no valid providers | Return 400 error message | [gateway/src/gateway.ts:142-147]() |

**Sources**: [gateway/src/gateway.ts:94-149]()

---

## Dispatch Loop and Automatic Fallback

The `gatewayWithLimiter` function orchestrates the actual provider dispatch with automatic failover on retryable errors.

### Dispatch Flow

```mermaid
graph TB
    Start["gatewayWithLimiter"]
    CheckStatus{"apiKeyInfo.status<br/>== 'active'?"}
    GetProxies["getProviderProxies()"]
    ValidProxies{"Valid<br/>Providers?"}
    LoopStart["For each providerProxy"]
    CreateProxy["new ProxyCls({...})"]
    Dispatch["proxy.dispatch()"]
    CheckResult{"Result Type"}
    CheckRetryable{"Retryable Error?<br/>(429, 5xx)"}
    NextProvider["Continue to<br/>next provider"]
    RecordSpend["recordSpend()"]
    ReturnResponse["Return Response"]
    Return403["403 Unauthorized"]
    Return404["404/400 Error"]
    
    Start --> CheckStatus
    CheckStatus -->|No| Return403
    CheckStatus -->|Yes| GetProxies
    GetProxies --> ValidProxies
    ValidProxies -->|No| Return404
    ValidProxies -->|Yes| LoopStart
    LoopStart --> CreateProxy
    CreateProxy --> Dispatch
    Dispatch --> CheckResult
    CheckResult -->|unexpectedStatus| CheckRetryable
    CheckRetryable -->|Yes| NextProvider
    CheckRetryable -->|No| ReturnResponse
    CheckResult -->|Success/Error| RecordSpend
    RecordSpend --> ReturnResponse
    NextProvider --> LoopStart
```

### Retryable Error Logic

The gateway automatically retries with the next provider when it encounters retryable errors:

```typescript
// From gateway/src/gateway.ts:383-385
function isRetryableError(status: number): boolean {
  return status === 429 || (status >= 500 && status <= 599)
}
```

Retryable errors include:
- **429**: Rate limit exceeded at provider
- **5xx**: Server errors at provider

The retry logic is implemented in [gateway/src/gateway.ts:212-219]():

```typescript
if ('unexpectedStatus' in result && isRetryableError(result.unexpectedStatus)) {
  logfire.info('Provider failed with retryable error, trying next provider', {
    providerId: providerProxy.providerId,
    status: result.unexpectedStatus,
    route,
  })
  continue
}
```

### Dispatch Loop Context

For each provider in the ordered list, the gateway:

1. **Instantiates provider proxy**: Creates a new instance of the provider-specific class
2. **Creates OTel span**: Starts tracing for the provider request
3. **Dispatches request**: Calls `proxy.dispatch()` with cloned request (body is consumed)
4. **Handles errors**: Catches connection errors and continues to next provider
5. **Processes result**: Records spending, handles streaming, or returns errors
6. **Breaks on success**: Stops trying additional providers on successful response

**Sources**: [gateway/src/gateway.ts:151-284](), [gateway/src/gateway.ts:383-385]()

---

## Response Handling

The gateway handles multiple response types from provider proxies, each with different processing requirements.

### Response Types

```mermaid
graph TB
    Result["Provider Dispatch Result"]
    CheckType{"Result Type"}
    
    StreamResponse["responseStream<br/>Streaming response"]
    DirectResponse["response<br/>Pre-built Response"]
    SuccessResponse["successStatus<br/>Non-streaming success"]
    ErrorResponse["error<br/>Invalid request"]
    UnexpectedResponse["unexpectedStatus<br/>Provider error"]
    ModelNotFoundResponse["modelNotFound<br/>Unsupported model"]
    
    StreamHandling["1. Create streaming Response<br/>2. Record spend after stream<br/>3. Send OTel after complete"]
    DirectHandling["Return Response directly"]
    SuccessHandling["1. Record spend<br/>2. Create Response<br/>3. Send OTel"]
    ErrorHandling["1. Maybe block key<br/>2. Return 400 Response"]
    UnexpectedHandling["Return Response<br/>with provider status"]
    ModelNotFoundHandling["Return 404 with<br/>helpful message"]
    
    Result --> CheckType
    CheckType -->|"'responseStream' in result"| StreamResponse
    CheckType -->|"'response' in result"| DirectResponse
    CheckType -->|"'successStatus' in result"| SuccessResponse
    CheckType -->|"'error' in result"| ErrorResponse
    CheckType -->|"'unexpectedStatus' in result"| UnexpectedResponse
    CheckType -->|"'modelNotFound' in result"| ModelNotFoundResponse
    
    StreamResponse --> StreamHandling
    DirectResponse --> DirectHandling
    SuccessResponse --> SuccessHandling
    ErrorResponse --> ErrorHandling
    UnexpectedResponse --> UnexpectedHandling
    ModelNotFoundResponse --> ModelNotFoundHandling
```

### Response Type Details

| Result Type | Fields | Processing | Line Reference |
|-------------|--------|------------|----------------|
| **responseStream** | `successStatus`, `responseHeaders`, `responseStream`, `onStreamComplete` | Create streaming Response, record spend async via `runAfter` | [gateway/src/gateway.ts:232-255]() |
| **response** | `response` | Return pre-built Response directly | [gateway/src/gateway.ts:230-231]() |
| **successStatus** | `successStatus`, `responseHeaders`, `responseBody`, `cost` | Record spend, create Response with body | [gateway/src/gateway.ts:259-262]() |
| **error** | `error`, `disableKey` | Optionally block API key, return 400 with error message | [gateway/src/gateway.ts:263-273]() |
| **unexpectedStatus** | `unexpectedStatus`, `responseHeaders`, `responseBody` | Return Response with provider's status code | [gateway/src/gateway.ts:275-276]() |
| **modelNotFound** | `requestModel` | Return 404 with helpful message about unsupported model | [gateway/src/gateway.ts:256-258]() |

### Streaming Response Handling

For streaming responses, the gateway uses Cloudflare Workers' `ExecutionContext.waitUntil()` to record spending and send telemetry after the stream completes:

```typescript
// From gateway/src/gateway.ts:234-253
runAfter(
  ctx,
  'recordSpend',
  (async () => {
    const complete = await onStreamComplete
    if ('cost' in complete && complete.cost) {
      await recordSpend(apiKeyInfo, complete.cost, options)
    } else if ('error' in complete) {
      const { disableKey } = complete
      if (disableKey) {
        await blockApiKey(apiKeyInfo, options, JSON.stringify(complete.error))
      }
    }
    await otel.send()
  })(),
)
```

**Sources**: [gateway/src/gateway.ts:229-283]()

---

## Spending Enforcement

The gateway enforces multi-level spending limits at key, user, and project levels across multiple time scopes (daily, weekly, monthly, total).

### Spending Record Flow

```mermaid
graph TB
    Response["Provider Response<br/>with Usage Data"]
    RecordSpend["recordSpend(apiKey, cost, options)"]
    BuildScopes["Build SpendScope[]<br/>for all limits"]
    IncrementSpend["limitDb.incrementSpend()"]
    CheckExceeded{"Limits<br/>Exceeded?"}
    DisableKey["disableApiKey()<br/>with expiration TTL"]
    Continue["Continue"]
    
    Response --> RecordSpend
    RecordSpend --> BuildScopes
    BuildScopes --> IncrementSpend
    IncrementSpend --> CheckExceeded
    CheckExceeded -->|Yes| DisableKey
    CheckExceeded -->|No| Continue
```

The `recordSpend` function ([gateway/src/gateway.ts:303-351]()) constructs an array of `SpendScope` objects representing all applicable spending limits:

- **Key scopes**: daily, weekly, monthly, total
- **User scopes**: daily, weekly, monthly (if user exists)
- **Project scopes**: daily, weekly, monthly

Each scope includes its current interval boundary (`scopeInterval`) and configured limit. The `limitDb.incrementSpend()` method atomically increments spending across all scopes and returns any that were exceeded.

### Key Disabling on Limit Exceeded

When spending limits are exceeded, the gateway disables the API key with an automatic expiration:

```typescript
// From gateway/src/gateway.ts:364-381
function calculateExpirationTtl(ex: ExceededScope[]): number | undefined {
  const scopes = new Set(ex.map(({ scope }) => scope))
  if (scopes.has('total')) {
    return  // undefined = permanent disable
  } else if (scopes.has('monthly')) {
    d = endOfMonth(now)
  } else if (scopes.has('weekly')) {
    d = endOfWeek(now)
  } else if (scopes.has('daily')) {
    d = new Date(now)
  }
  d.setHours(23, 59, 59)
  return Math.floor((d.getTime() - now.getTime()) / 1000)
}
```

The TTL is calculated based on the most restrictive exceeded scope:
- **total**: No TTL (permanently disabled)
- **monthly**: TTL until end of month
- **weekly**: TTL until end of week
- **daily**: TTL until end of day

**Sources**: [gateway/src/gateway.ts:303-381]()

---

## Key Blocking for Invalid Requests

In addition to spending limits, the gateway can temporarily block API keys that make invalid requests to prevent abuse.

The `blockApiKey` function ([gateway/src/gateway.ts:286-289]()) disables a key for 5 minutes:

```typescript
async function blockApiKey(apiKey: ApiKeyInfo, options: GatewayOptions, reason: string): Promise<void> {
  const expirationTtl = 300 // block for 5 minutes
  await disableApiKey(apiKey, options, reason, 'blocked', expirationTtl)
}
```

This is triggered when a provider proxy returns `{ error: string, disableKey: true }`, indicating a malformed request that suggests the API key is being misused.

**Sources**: [gateway/src/gateway.ts:286-301]()

---

## Key Functions Reference

### Core Functions

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `gatewayFetch` | `(request, url, ctx, options)` | Main entry point for all gateway requests | [gateway/src/index.ts:46-69]() |
| `gateway` | `(request, proxyPath, ctx, options)` | Orchestrates authentication and calls `gatewayWithLimiter` | [gateway/src/gateway.ts:11-43]() |
| `gatewayWithLimiter` | `(request, restOfPath, route, apiKeyInfo, ctx, options)` | Implements provider selection, dispatch loop, and response handling | [gateway/src/gateway.ts:151-284]() |

### Provider Selection

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `getProviderProxies` | `(route, providerProxyMapping, routingGroups)` | Determines provider list for a route with priority/weight logic | [gateway/src/gateway.ts:94-149]() |
| `weightedRandomSample` | `(items[])` | Performs weighted random sampling for routing groups | [gateway/src/gateway.ts:53-92]() |

### Cost and Limits

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `recordSpend` | `(apiKey, spend, options)` | Records spending across all scopes and enforces limits | [gateway/src/gateway.ts:303-351]() |
| `calculateExpirationTtl` | `(ex[])` | Calculates TTL for disabled keys based on exceeded scopes | [gateway/src/gateway.ts:364-381]() |
| `disableApiKey` | `(apiKey, options, reason, newStatus, expirationTtl?)` | Disables an API key in cache and database | [gateway/src/gateway.ts:291-301]() |
| `blockApiKey` | `(apiKey, options, reason)` | Temporarily blocks an API key for 5 minutes | [gateway/src/gateway.ts:286-289]() |

### Error Handling

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `isRetryableError` | `(status)` | Determines if an HTTP status is retryable (429, 5xx) | [gateway/src/gateway.ts:383-385]() |

**Sources**: [gateway/src/index.ts:46-69](), [gateway/src/gateway.ts:11-385]()

---

## ExecutionContext and Asynchronous Operations

The gateway uses Cloudflare Workers' `ExecutionContext.waitUntil()` to perform operations that should not block the response. The `runAfter` utility ([gateway/src/utils.ts:33-44]()) wraps promises with error handling and logging:

```typescript
export function runAfter(ctx: ExecutionContext, name: string, promise: Promise<unknown>) {
  ctx.waitUntil(wrapLogfire(name, promise))
}
```

Operations deferred via `runAfter`:
- **Cache updates**: `setApiKeyCache()` after authentication
- **Spend recording**: `recordSpend()` for non-streaming responses
- **Telemetry**: `otel.send()` to export traces
- **Rate limiter cleanup**: `rateLimiter.requestFinish()`
- **Stream completion**: Cost calculation and spend recording for streaming responses

This ensures the gateway can return responses quickly while still performing necessary bookkeeping operations.

**Sources**: [gateway/src/utils.ts:33-44](), [gateway/src/gateway.ts:41](), [gateway/src/gateway.ts:56](), [gateway/src/gateway.ts:234-252]()

---

# Page: Request Lifecycle

# Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



## Purpose and Scope

This document traces a complete request through the Pydantic AI Gateway from the initial HTTP request to the final response. It covers the entry point, authentication, rate limiting, provider routing, request dispatch, and response handling including both streaming and non-streaming responses. For configuration of providers and routing groups, see [Provider Configuration](#3.3) and [Routing Groups](#3.4). For details on the provider abstraction layer itself, see [Provider System](#5).

---

## Entry Point: gatewayFetch

All requests to the gateway begin at the `gatewayFetch` function, which serves as the primary entry point for the Cloudflare Worker.

```mermaid
sequenceDiagram
    participant Client
    participant gatewayFetch
    participant gateway
    participant index
    
    Client->>gatewayFetch: "POST /openai/chat/completions"
    
    alt "pathname === /"
        gatewayFetch->>index: "index(request, options)"
        index-->>Client: "ASCII art + info response"
    else "pathname matches /provider/path"
        gatewayFetch->>gateway: "gateway(request, proxyPath, ctx, options)"
        gateway-->>Client: "Proxied response"
    end
```

The `gatewayFetch` function performs the following:

1. **Path preprocessing**: Strips the configured `proxyPrefixLength` from the pathname if set
2. **Root path handling**: Returns an ASCII art informational response for `GET /` requests
3. **Gateway dispatch**: Delegates all other requests to the `gateway` function
4. **Background tasks**: Initiates `refreshGenaiPrices()` via `ctx.waitUntil()` to keep pricing data current

**Sources:** [gateway/src/index.ts:46-69]()

---

## Route Parsing and Legacy Compatibility

The `gateway` function begins by parsing the URL path to extract the route (provider identifier) and remaining path:

| Legacy Route | Current Route | Purpose |
|--------------|---------------|---------|
| `openai-responses` | `openai` | OpenAI API compatibility |
| `openai-chat` | `openai` | OpenAI API compatibility |
| `chat` | `openai` | Short alias |
| `responses` | `openai` | Short alias |
| `google-vertex` | `gemini` | Google provider |
| `bedrock` | `converse` | AWS Bedrock provider |

The route extraction uses a regular expression: `/^\/([^/]+)\/(.*)$/` which captures:
- Group 1: The provider identifier (e.g., `openai`)
- Group 2: The rest of the path (e.g., `chat/completions`)

**Sources:** [gateway/src/gateway.ts:11-43]()

---

## Authentication Pipeline

```mermaid
flowchart TD
    Start["Request"] --> ExtractKey["Extract API key<br/>from Authorization or<br/>X-API-Key header"]
    ExtractKey --> CheckLength{"Key length<br/>> 200?"}
    CheckLength -->|Yes| TooLong["401 Unauthorized<br/>Key too long"]
    CheckLength -->|No| CheckCache["Check KV cache<br/>apiKeyAuth:kvVersion:key"]
    
    CheckCache --> CacheHit{"Cache hit?"}
    
    CacheHit -->|Yes| CheckProjectState["Get projectState from KV<br/>projectState:kvVersion:project"]
    CheckProjectState --> StateMatch{"projectState<br/>matches<br/>metadata?"}
    StateMatch -->|Yes| RateLimitCached["rateLimiter.requestStart"]
    StateMatch -->|No| FetchDB
    
    CacheHit -->|No| FetchDB["Fetch from KeysDb.getApiKey"]
    FetchDB --> DBFound{"Key found?"}
    DBFound -->|No| NotFound["401 Unauthorized<br/>Key not found"]
    DBFound -->|Yes| RateLimitDB["rateLimiter.requestStart"]
    
    RateLimitDB --> RateLimitCheck{"Rate limit<br/>exceeded?"}
    RateLimitCached --> RateLimitCheck
    RateLimitCheck -->|Yes| RateLimitResp["429 Too Many Requests"]
    RateLimitCheck -->|No| SetCache["runAfter: setApiKeyCache"]
    
    SetCache --> Return["Return ApiKeyInfo"]
    RateLimitCached --> Return
```

The authentication system implements a two-tier caching strategy:

### API Key Extraction

API keys are extracted from either the `Authorization` or `X-API-Key` header. The system supports:
- Raw keys (e.g., `paig_xxx`)
- Bearer token format (e.g., `Bearer paig_xxx`)
- Both headers cannot be set simultaneously

### KV Cache Strategy

The cache key format is `apiKeyAuth:{kvVersion}:{key}`. Each cached entry includes:
- **Value**: Complete `ApiKeyInfo` object as JSON
- **Metadata**: Project state UUID
- **TTL**: 30 days (86400 * 30 seconds)

### Project State Invalidation

When any project configuration changes (e.g., provider updates, spending limit modifications), the system calls `changeProjectState(projectId, options)` which generates a new UUID for the project state key: `projectState:{kvVersion}:{projectId}`. This invalidates all cached API keys for that project without requiring individual cache deletions.

**Sources:** [gateway/src/auth.ts:8-128](), [gateway/test/auth.spec.ts:46-111]()

---

## Spending Limit Pre-Check

Before dispatching to any provider, the gateway validates that the API key's status is `active`:

```typescript
if (apiKeyInfo.status !== 'active') {
  return textResponse(403, `Unauthorized - Key ${apiKeyInfo.status}`)
}
```

The key status can be:
- `active`: Normal operation
- `disabled`: Manually disabled by administrator
- `blocked`: Temporarily blocked due to invalid requests
- `limit-exceeded`: Spending limit reached

At this stage, only the key status is checked. The actual spending limits are enforced after the provider response when usage is known.

**Sources:** [gateway/src/gateway.ts:159-161]()

---

## Provider Routing and Failover

```mermaid
flowchart LR
    Route["Route: 'openai'"] --> CheckRouting{"routingGroup<br/>for route<br/>exists?"}
    
    CheckRouting -->|No| DirectProvider["Use providerProxyMapping['openai']"]
    CheckRouting -->|Yes| GetGroup["Get routingGroup['openai']"]
    
    GetGroup --> Normalize["Normalize:<br/>- priority defaults to -index<br/>- weight defaults to 1<br/>- negative weights → 0"]
    Normalize --> GroupByPriority["Group by priority value"]
    GroupByPriority --> SortPriorities["Sort priorities descending<br/>(higher priority first)"]
    
    SortPriorities --> WeightedSample["For each priority group:<br/>weightedRandomSample(items)"]
    WeightedSample --> FlattenList["Flatten to ordered list"]
    
    DirectProvider --> Return["Return ProviderProxy[]"]
    FlattenList --> Return
```

The `getProviderProxies` function determines which providers to use for a given route and their order:

### Direct Provider Access

If no routing group matches the route, the system looks for a provider with a matching key in `providerProxyMapping`. This returns a single-element array.

### Routing Group Resolution

When a routing group exists for the route:

1. **Normalization**: Each item receives default `priority` (negative of its index) and `weight` (1)
2. **Grouping**: Items are grouped by their `priority` value
3. **Sorting**: Priority groups are sorted in descending order (higher priority first)
4. **Weighted sampling**: Within each priority group, `weightedRandomSample` performs probabilistic selection based on weights
5. **Flattening**: Results are concatenated maintaining priority order

### Weighted Random Sampling Algorithm

The `weightedRandomSample` function implements selection without replacement:

```mermaid
flowchart TD
    Start["Input: items with weight"] --> Separate["Separate items:<br/>positiveWeightItems<br/>zeroWeightItems"]
    Separate --> InitResult["result = []"]
    InitResult --> LoopPositive{"positiveWeightItems<br/>remaining?"}
    
    LoopPositive -->|Yes| CalcTotal["totalWeight = sum of<br/>remaining weights"]
    CalcTotal --> Random["random = Math.random() * totalWeight"]
    Random --> SelectItem["Select item where<br/>cumulative weight > random"]
    SelectItem --> AddToResult["Add item to result<br/>Remove from remaining"]
    AddToResult --> LoopPositive
    
    LoopPositive -->|No| ShuffleZero["Fisher-Yates shuffle<br/>zeroWeightItems"]
    ShuffleZero --> AppendZero["Append shuffled items<br/>to result"]
    AppendZero --> Return["Return result"]
```

Items with zero weight always come after items with positive weight but are randomly ordered among themselves.

**Sources:** [gateway/src/gateway.ts:94-149](), [gateway/src/gateway.ts:53-92]()

---

## Provider Dispatch Loop

```mermaid
sequenceDiagram
    participant gatewayWithLimiter
    participant OtelTrace
    participant ProviderProxy
    participant Provider
    
    gatewayWithLimiter->>OtelTrace: "new OtelTrace(request, otelSettings, options)"
    
    loop "For each providerProxy in providerProxies[]"
        gatewayWithLimiter->>OtelTrace: "otel.startSpan()"
        gatewayWithLimiter->>ProviderProxy: "new ProxyCls({request: request.clone(), ...})"
        gatewayWithLimiter->>ProviderProxy: "proxy.dispatch()"
        
        alt "Connection error"
            ProviderProxy-->>gatewayWithLimiter: "throw error"
            Note over gatewayWithLimiter: "logfire.reportError<br/>continue to next provider"
        else "Unexpected status & isRetryableError(status)"
            ProviderProxy-->>gatewayWithLimiter: "{unexpectedStatus: 429|5xx}"
            Note over gatewayWithLimiter: "logfire.info<br/>continue to next provider"
        else "Success or non-retryable error"
            ProviderProxy-->>gatewayWithLimiter: "result"
            Note over gatewayWithLimiter: "break loop"
        end
    end
    
    gatewayWithLimiter->>gatewayWithLimiter: "Process result and return Response"
```

The dispatch loop implements automatic failover:

### Retryable Errors

The function `isRetryableError(status)` returns `true` for:
- `429` (Too Many Requests)
- `500-599` (Server errors)

When a retryable error occurs, the gateway logs it and tries the next provider in the ordered list.

### Request Cloning

Each provider receives `request.clone()` because the request body is consumed during processing. This allows retries with different providers.

### OpenTelemetry Span Management

Each provider attempt gets its own span. For streaming responses and unexpected status responses, the span is closed inside `DefaultProviderProxy.dispatchInner`. For other response types, the span is closed in `gatewayWithLimiter` using `genAiOtelAttributes`.

**Sources:** [gateway/src/gateway.ts:151-284]()

---

## DefaultProviderProxy Dispatch

```mermaid
flowchart TD
    Start["dispatch()"] --> ReduceMiddleware["Reduce middlewares right-to-left<br/>to build dispatch chain"]
    ReduceMiddleware --> ExecuteChain["Execute middleware chain<br/>ending with dispatchInner()"]
    
    ExecuteChain --> Check["check():<br/>Provider-specific validation"]
    Check --> CheckError{"check returned<br/>error?"}
    CheckError -->|Yes| ReturnError1["Return ProxyInvalidRequest"]
    
    CheckError -->|No| PrepareHeaders["Create request headers<br/>Set user-agent<br/>Delete authorization"]
    PrepareHeaders --> CallRequestHeaders["await requestHeaders(headers)"]
    CallRequestHeaders --> HeaderError{"requestHeaders<br/>returned error?"}
    HeaderError -->|Yes| ReturnError2["Return ProxyInvalidRequest"]
    
    HeaderError -->|No| PrepRequest["await prepRequest()"]
    PrepRequest --> PrepError{"prepRequest<br/>returned error?"}
    PrepError -->|Yes| ReturnError3["Return ProxyInvalidRequest"]
    
    PrepError -->|No| GetMethod["method = this.method()"]
    GetMethod --> GetUrl["url = this.url()"]
    GetUrl --> UrlError{"url is object<br/>(error)?"}
    UrlError -->|Yes| ReturnError4["Return ProxyInvalidRequest"]
    
    UrlError -->|No| ValidateModel["If requestModel exists:<br/>Validate calcPrice returns non-null"]
    ValidateModel --> ModelNotFound{"Model not<br/>found?"}
    ModelNotFound -->|Yes| ReturnModelNotFound["Return ProxyRequestModelNotFound"]
    
    ModelNotFound -->|No| Fetch["await this.fetch(url, {method, headers, body})"]
    Fetch --> Whitelist{"isWhitelistedEndpoint()?"}
    Whitelist -->|Yes| EndSpan1["otelSpan.end()<br/>with request/response attributes"]
    EndSpan1 --> ReturnWhitelist["Return ProxyWhitelistedEndpoint"]
    
    Whitelist -->|No| ResponseHeaders["responseHeaders = this.responseHeaders(response.headers)"]
    ResponseHeaders --> CheckOk{"response.ok?"}
    CheckOk -->|No| ReadText1["responseBody = await response.text()"]
    ReadText1 --> EndSpan2["otelSpan.end() with warn level"]
    EndSpan2 --> ReturnUnexpected["Return ProxyUnexpectedResponse"]
    
    CheckOk -->|Yes| CheckStreaming{"isStreaming(responseHeaders,<br/>requestBodyData)?"}
    CheckStreaming -->|Yes| CallDispatchStreaming["dispatchStreaming(...)"]
    CallDispatchStreaming --> ReturnStreaming["Return ProxyStreamingSuccess"]
    
    CheckStreaming -->|No| ExtractUsage["await extractUsage(response)"]
    ExtractUsage --> UsageError{"extractUsage<br/>returned error?"}
    UsageError -->|Yes| ReturnError5["Return ProxyInvalidRequest<br/>with disableKey flag"]
    
    UsageError -->|No| SetHeader["Set pydantic-ai-gateway-price-estimate header"]
    SetHeader --> InjectCost{"providerProxy.injectCost?"}
    InjectCost -->|Yes| Inject["injectCost(responseBody, cost)"]
    InjectCost -->|No| OtelAttrs
    Inject --> OtelAttrs["otelAttributes = safe(this.otelAttributes)(...)"]
    OtelAttrs --> ReturnSuccess["Return ProxySuccess"]
```

### Key Methods in Dispatch Flow

| Method | Purpose | Returns |
|--------|---------|---------|
| `check()` | Provider-specific validation (e.g., model support) | `ProxyInvalidRequest \| undefined` |
| `requestHeaders(headers)` | Set authentication headers (Bearer token, API keys, OAuth2) | `ProxyInvalidRequest \| null` |
| `prepRequest()` | Parse request body JSON, extract model name | `Prepare \| ProxyInvalidRequest` |
| `url()` | Construct full provider URL from baseUrl and restOfPath | `string \| ProxyInvalidRequest` |
| `extractUsage(response)` | Parse response, extract token usage, calculate cost | `ProcessResponse \| ProxyInvalidRequest` |
| `isStreaming()` | Detect streaming responses from headers or request body | `boolean` |
| `isWhitelistedEndpoint()` | Check if endpoint should bypass cost tracking | `boolean` |

### Middleware Pattern

Middlewares are reduced right-to-left to create a chain:

```typescript
const layers = this.middlewares.reduceRight(
  (next, middleware) => middleware.dispatch(next),
  (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
)
return await layers(this)
```

Each middleware receives a `next` function and can:
- Execute logic before calling `next(proxy)`
- Modify the proxy instance
- Execute logic after `next(proxy)` completes
- Short-circuit by not calling `next` and returning early

**Sources:** [gateway/src/providers/default.ts:274-403]()

---

## Request Preparation and Model Validation

The `prepRequest()` method parses the request body and extracts the model name:

```typescript
const requestBodyText = await this.request.text()
let requestBodyData: JsonData
let requestModel: string | undefined
try {
  requestBodyData = JSON.parse(requestBodyText) as JsonData
  if ('model' in requestBodyData) {
    requestModel = requestBodyData.model as string
  }
} catch {
  return { error: 'invalid request JSON' }
}
```

### Model Price Validation

Before making the provider request, if `providerProxy.disableKey` is `true`, the gateway validates that pricing data exists for the model:

```typescript
if (requestModel && this.providerProxy.disableKey) {
  const price = calcPrice({ input_tokens: 0, output_tokens: 0 }, requestModel, { provider: this.usageProvider() })
  if (!price) {
    return { modelNotFound: true, requestModel }
  }
}
```

This prevents requests to unsupported models that would incur costs we cannot track. If the model is not found, the gateway returns a 404 response indicating that the model is not yet supported.

**Sources:** [gateway/src/providers/default.ts:203-330]()

---

## Non-Streaming Response Handling

```mermaid
flowchart TD
    Response["response.ok === true"] --> ExtractUsage["extractUsage(response)"]
    ExtractUsage --> ParseJSON["Parse response.text() as JSON"]
    ParseJSON --> GetProvider["provider = this.usageProvider()"]
    GetProvider --> Extract["extractUsage(provider, responseBody, apiFlavor)"]
    
    Extract --> CheckModel{"responseModel<br/>extracted?"}
    CheckModel -->|No| InferModel["inferResponseModel()"]
    InferModel --> StillNoModel{"responseModel<br/>still null?"}
    StillNoModel -->|Yes| ErrorNoModel["Return error:<br/>'Unable to infer response model'"]
    
    CheckModel -->|Yes| CalcPrice["calcPrice(usage, responseModel, {provider})"]
    StillNoModel -->|No| CalcPrice
    CalcPrice --> PriceNull{"price === null?"}
    
    PriceNull -->|Yes| LogError["logfire.error('Unable to calculate spend')"]
    LogError --> ErrorNoPrice["Return error:<br/>'Unable to calculate spend'"]
    
    PriceNull -->|No| SetHeader["Set pydantic-ai-gateway-price-estimate header"]
    SetHeader --> CheckInjectCost{"providerProxy.injectCost?"}
    CheckInjectCost -->|Yes| InjectCost["Add pydantic_ai_gateway.cost_estimate<br/>to response.usage object"]
    CheckInjectCost -->|No| ExtractOtel
    InjectCost --> ExtractOtel["Extract OTel attributes"]
    ExtractOtel --> ReturnSuccess["Return ProxySuccess with:<br/>- cost<br/>- usage<br/>- responseModel<br/>- responseBody<br/>- otelAttributes"]
```

### Usage Extraction

The `extractUsage` method uses the `@pydantic/genai-prices` package to parse provider-specific response formats and extract:
- `input_tokens`: Number of tokens in the prompt
- `output_tokens`: Number of tokens in the completion
- `cache_creation_input_tokens`: Tokens used to create cache (if applicable)
- `cache_read_input_tokens`: Tokens read from cache (if applicable)

### Cost Calculation

The `calcPrice` function from `@pydantic/genai-prices` uses the extracted usage and model name to calculate the total cost in USD. The price data is periodically refreshed via `refreshGenaiPrices()`.

### Cost Injection

When `providerProxy.injectCost` is `true`, the gateway adds cost information directly to the response:

```typescript
if (this.usageField && this.usageField in responseBody) {
  const usage = (responseBody as Record<string, unknown>)[this.usageField]
  if (isMapping(usage)) {
    usage.pydantic_ai_gateway = { cost_estimate: cost }
  }
}
```

This modifies the `usage` object (or equivalent field) to include the cost estimate.

**Sources:** [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:265-272]()

---

## Streaming Response Handling

```mermaid
sequenceDiagram
    participant dispatchStreaming
    participant response.body
    participant tee
    participant responseStream
    participant processingStream
    participant parseSSE/EventStream
    participant processChunks
    participant ModelAPI
    
    dispatchStreaming->>response.body: "tee()"
    response.body-->>tee: "[responseStream, processingStream]"
    Note over tee: "IMPORTANT: Both streams must<br/>be consumed concurrently"
    
    dispatchStreaming->>parseSSE/EventStream: "Start parsing processingStream"
    parseSSE/EventStream->>processChunks: "AsyncIterable<JsonData>"
    
    par "Stream to client"
        dispatchStreaming-->>responseStream: "Return immediately to client"
    and "Extract usage in background"
        processChunks->>ModelAPI: "modelAPI.processChunk(chunk)<br/>for each chunk"
        processChunks->>processChunks: "Extract usage and model<br/>from accumulated chunks"
        processChunks->>processChunks: "calcPrice(usage, responseModel)"
        processChunks-->>dispatchStreaming: "onStreamComplete resolves<br/>with {cost} or {error}"
    end
    
    Note over dispatchStreaming: "runAfter('extract-stream', extractionPromise)"
```

### Stream Teeing

The response body is split into two streams using `tee()`:
1. **responseStream**: Immediately returned to the client
2. **processingStream**: Consumed in the background for usage extraction

**Critical constraint**: Both streams must be consumed concurrently. The `tee()` implementation buffers data if one stream falls behind, which can cause memory issues.

### Event Stream Parsing

The gateway supports two streaming formats:

#### SSE (Server-Sent Events)

Used by OpenAI, Anthropic, and Groq. Parsed using the `eventsource-parser` library:

```typescript
const parser = createParser({
  onEvent: (event: EventSourceMessage) => {
    if (event.data === '[DONE]') return
    try {
      events.push(JSON.parse(event.data))
    } catch (error) {
      logfire.reportError('Error parsing SSE event', error as Error)
    }
  },
})

for await (const chunk of stream) {
  parser.feed(decoder.decode(chunk, { stream: true }))
  while (events.length > 0) {
    yield events.shift()!
  }
}
```

#### AWS EventStream

Used by AWS Bedrock. Parsed using `@smithy/eventstream-codec`:

```typescript
while (buffer.length >= 4) {
  const messageLength = new DataView(buffer.buffer, buffer.byteOffset).getUint32(0, false)
  if (buffer.length < messageLength) break
  
  try {
    const message = codec.decode(buffer.subarray(0, messageLength))
    if (message.body?.length > 0) {
      yield JSON.parse(decoder.decode(message.body))
    }
    buffer = buffer.subarray(messageLength)
  } catch (error) {
    logfire.reportError('Error parsing Amazon EventStream', error as Error)
    break
  }
}
```

### ModelAPI Processing

Each provider implements a `ModelAPI` subclass that tracks state across chunks:

```typescript
const modelAPI = this.modelAPI()
modelAPI.processRequest(requestBodyData)

for await (const chunk of events) {
  modelAPI.processChunk(chunk)
}

const usage = modelAPI.extractedResponse.usage
const responseModel = modelAPI.extractedResponse.responseModel
```

The `ModelAPI` accumulates:
- Token counts from delta fields
- Model name from the first chunk
- Complete usage object by the final chunk

### Background Completion

The extraction promise runs in the background via `runAfter`:

```typescript
const onStreamComplete = extractionPromise
  .then((result) => {
    this.otelSpan.end(
      `chat ${modelAPI.extractedRequest?.requestModel ?? 'streaming'}`,
      {
        ...modelAPI.toGenAiOtelAttributes(),
        ...attributesFromRequest(this.request),
        ...attributesFromResponse(response),
      },
      { level: 'info' },
    )
    return result
  })
  .catch() // Swallow errors, already logged
```

The `onStreamComplete` promise is returned as part of `ProxyStreamingSuccess` and awaited in `gatewayWithLimiter` to record spend.

**Sources:** [gateway/src/providers/default.ts:405-493](), [gateway/src/providers/default.ts:495-550]()

---

## Spend Recording and Limit Enforcement

```mermaid
flowchart TD
    Start["Cost calculated"] --> GetIntervals["Calculate scope intervals:<br/>- day (YYYY-MM-DD)<br/>- endOfWeek (Sunday)<br/>- endOfMonth (last day)"]
    
    GetIntervals --> BuildScopes["Build SpendScope[] with:<br/>- key: daily, weekly, monthly, total<br/>- user: daily, weekly, monthly (if user != null)<br/>- project: daily, weekly, monthly"]
    
    BuildScopes --> Increment["limitDb.incrementSpend(intervalSpends, spend)"]
    
    Increment --> Database["D1 SQL:<br/>INSERT INTO spend ... ON CONFLICT UPDATE<br/>Returns scopes that exceeded limits"]
    
    Database --> CheckExceeded{"scopesExceeded.length > 0?"}
    
    CheckExceeded -->|No| Done["Complete"]
    
    CheckExceeded -->|Yes| CalcTTL["calculateExpirationTtl(scopesExceeded)"]
    CalcTTL --> TTLLogic["TTL logic:<br/>- total scope: undefined (permanent)<br/>- monthly: seconds until end of month<br/>- weekly: seconds until end of week<br/>- daily: seconds until end of day"]
    
    TTLLogic --> DisableKey["disableApiKey(apiKey, options,<br/>reason, 'limit-exceeded', ttl)"]
    DisableKey --> UpdateKV["Update KV cache with new status<br/>and expirationTtl"]
    UpdateKV --> UpdateDB["Update KeysDb with disabled status"]
    UpdateDB --> Done
```

### Spending Scope Hierarchy

Each request increments up to 10 spend records (7 for keys without users):

| Entity Type | Scope | Scope Interval | Spending Limit Source |
|-------------|-------|----------------|----------------------|
| `key` | `daily` | Current day (YYYY-MM-DD) | `apiKey.keySpendingLimitDaily` |
| `key` | `weekly` | End of week (Sunday) | `apiKey.keySpendingLimitWeekly` |
| `key` | `monthly` | End of month | `apiKey.keySpendingLimitMonthly` |
| `key` | `total` | `null` | `apiKey.keySpendingLimitTotal` |
| `user` | `daily` | Current day | `apiKey.userSpendingLimitDaily` |
| `user` | `weekly` | End of week | `apiKey.userSpendingLimitWeekly` |
| `user` | `monthly` | End of month | `apiKey.userSpendingLimitMonthly` |
| `project` | `daily` | Current day | `apiKey.projectSpendingLimitDaily` |
| `project` | `weekly` | End of week | `apiKey.projectSpendingLimitWeekly` |
| `project` | `monthly` | End of month | `apiKey.projectSpendingLimitMonthly` |

### Atomic Increment and Check

The `limitDb.incrementSpend` method performs an atomic SQL operation:

```sql
INSERT INTO spend (entityType, entityId, scope, scopeInterval, spend, spendingLimit)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT (entityType, entityId, scope, scopeInterval) 
DO UPDATE SET spend = spend.spend + excluded.spend
RETURNING CASE WHEN spend.spend > spend.spendingLimit THEN 1 ELSE 0 END as exceeded
```

This ensures that:
1. Multiple concurrent requests increment correctly
2. Limit checks happen atomically with the increment
3. No race conditions between check and increment

### TTL-Based Key Re-enablement

When a key exceeds a limit, the gateway calculates an expiration TTL based on the most restrictive exceeded scope:

- **Total scope**: Key is permanently disabled (TTL = `undefined`)
- **Monthly scope**: Key re-enables at the end of the month (23:59:59)
- **Weekly scope**: Key re-enables at the end of the week (Sunday 23:59:59)
- **Daily scope**: Key re-enables at the end of the day (23:59:59)

Both the KV cache and D1 database record are updated with this TTL, allowing automatic re-enablement without manual intervention.

**Sources:** [gateway/src/gateway.ts:303-381]()

---

## Response Construction

The `gatewayWithLimiter` function processes the dispatch result and constructs the final HTTP response:

| Result Type | Status Code | Response Body | Headers | Background Tasks |
|-------------|-------------|---------------|---------|------------------|
| `ProxyWhitelistedEndpoint` | Original | Original | Original | None |
| `ProxyStreamingSuccess` | Original | `responseStream` | Original + cost header | `recordSpend`, `otel.send` |
| `ProxySuccess` | Original | Modified JSON | Original + cost header | `recordSpend` |
| `ProxyInvalidRequest` (with `disableKey`) | 400 | Error message + "API key disabled" | Text | `blockApiKey` |
| `ProxyInvalidRequest` | 400 | Error message | Text | None |
| `ProxyUnexpectedResponse` | Original status | Original body | Original | None |
| `ProxyRequestModelNotFound` | 404 | Model not supported message | Text | None |

### Background Task Execution

All spend recording and OpenTelemetry span sending happens via `runAfter`, which wraps promises in `ctx.waitUntil()`:

```typescript
runAfter(ctx, 'recordSpend', recordSpend(apiKeyInfo, cost, options))
runAfter(ctx, 'otel.send', otel.send())
```

This ensures these operations complete even after the response is sent to the client, preventing them from delaying response delivery.

### Cost Header Injection

For successful non-streaming responses, the gateway adds:

```http
pydantic-ai-gateway-price-estimate: 0.0015USD
```

This header provides an immediate cost estimate without requiring the client to parse the response body.

**Sources:** [gateway/src/gateway.ts:229-284]()

---

## Error Handling and Key Blocking

### Key Blocking Scenarios

The gateway blocks keys (status = `blocked`) when:
1. Invalid request JSON that cannot be parsed
2. Unable to extract usage from response (provider format changed)
3. Unable to calculate cost (model pricing data missing)

Blocked keys have a 5-minute TTL (300 seconds) before automatic re-enablement.

### Disable vs. Block

| Status | Reason | TTL | Re-enablement |
|--------|--------|-----|---------------|
| `disabled` | Manual admin action | None | Manual |
| `blocked` | Invalid request / response parsing failure | 300s | Automatic |
| `limit-exceeded` | Spending limit reached | Calculated based on scope | Automatic at interval boundary |

### Error Logging

Different error severities are logged:

```typescript
// Warn level - unexpected provider response
this.otelSpan.end('chat unknown-model, unexpected response: {http.response.status_code}', {
  // ... attributes
}, { level: 'warn' })

// Error level - key blocked
logfire.error('api key blocked', { context, error })

// Report error - exceptions during processing
logfire.reportError('Connection error', error as Error, { providerId, route })
```

**Sources:** [gateway/src/gateway.ts:286-301](), [gateway/src/gateway.ts:264-274]()

---

## OpenTelemetry Span Lifecycle

```mermaid
flowchart TD
    Start["new OtelTrace(request, otelSettings, options)"] --> StartSpan["otelSpan = otel.startSpan()"]
    StartSpan --> Dispatch["Provider dispatch()"]
    
    Dispatch --> CheckType{"Result type?"}
    
    CheckType -->|"ProxySuccess"| EndSpanSuccess["otelSpan.end(spanName, attributes, {level: 'info'})"]
    CheckType -->|"ProxyInvalidRequest"| EndSpanError["otelSpan.end(spanName, attributes, {level: 'error'})"]
    CheckType -->|"ProxyStreamingSuccess"| DeferSpan["Span ended in onStreamComplete<br/>after stream finishes"]
    CheckType -->|"ProxyUnexpectedResponse"| EndSpanWarn["otelSpan.end() inside dispatchInner<br/>with warn level"]
    CheckType -->|"ProxyWhitelistedEndpoint"| EndSpanInfo["otelSpan.end() inside dispatchInner<br/>with info level"]
    
    EndSpanSuccess --> OtelSend["runAfter('otel.send', otel.send())"]
    EndSpanError --> OtelSend
    DeferSpan --> OtelSend
    EndSpanWarn --> OtelSend
    EndSpanInfo --> OtelSend
    
    OtelSend --> Export["Export via OTLP/HTTP<br/>to configured endpoint"]
```

Each request gets a single `OtelTrace` instance that manages span creation and export. The span captures:

- **Request attributes**: Method, URL, headers, body (truncated)
- **Response attributes**: Status code, headers, body (truncated)
- **GenAI attributes**: Model name, token counts, cost estimate, provider ID
- **Custom attributes**: API key ID, project ID, user ID

Spans are exported asynchronously via `ctx.waitUntil(otel.send())` to avoid blocking the response.

**Sources:** [gateway/src/gateway.ts:172-209]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



## Purpose and Scope

This document describes the API key authentication system in the Pydantic AI Gateway. The authentication system validates incoming requests, retrieves API key information including spending limits and provider configurations, and manages a two-tier caching strategy to minimize database queries. 

For information about spending limit enforcement after authentication, see [Rate Limiting and Spending Limits](#4.3). For details on the database schema that stores API keys, see [D1 Database Schema](#8.1).

---

## API Key Format and Extraction

The gateway accepts API keys through two HTTP headers:

| Header | Format | Example |
|--------|--------|---------|
| `Authorization` | `Bearer <key>` or `<key>` | `Bearer paig_abc123` or `paig_abc123` |
| `X-API-Key` | `<key>` | `paig_abc123` |

Valid API keys must have the prefix `paig_` and be at most 200 characters long. Requests cannot specify both headers simultaneously.

The `getApiKey()` function [gateway/src/auth.ts:90-118]() extracts the key from headers:

```
Authorization: paig_abc123       → Valid
X-API-Key: paig_xyz789          → Valid
Authorization: Bearer paig_def  → Valid (Bearer prefix stripped)
Authorization: other_key123     → Valid (no paig_ prefix required)
Both headers set                → Error: "use only one"
Neither header set              → Error: "Missing Authorization Header"
```

**Sources:** [gateway/src/auth.ts:90-118]()

---

## Authentication Flow

The authentication flow is the first step in request processing, occurring before provider routing and spending limit checks.

### Authentication Sequence

```mermaid
sequenceDiagram
    participant GW as "gateway()"
    participant Auth as "apiKeyAuth()"
    participant KV as "KV Store"
    participant DB as "KeysDb"
    participant RL as "RateLimiter"
    participant Next as "gatewayWithLimiter()"

    GW->>Auth: "apiKeyAuth(request, ctx, options, rateLimiter)"
    Auth->>Auth: "getApiKey(request)"
    
    alt "Cache Hit Path"
        Auth->>KV: "kv.getWithMetadata(apiKeyCacheKey)"
        KV-->>Auth: "{value: ApiKeyInfo, metadata: projectState}"
        Auth->>KV: "kv.get(projectStateCacheKey)"
        KV-->>Auth: "currentProjectState"
        Auth->>RL: "rateLimiter.requestStart(apiKeyInfo)"
        RL-->>Auth: "null or error message"
        
        alt "Project State Matches"
            Auth-->>GW: "ApiKeyInfo"
        else "Project State Changed"
            Note over Auth: "Cache invalidated, fall through to DB"
        end
    end
    
    alt "Cache Miss or Invalidated"
        Auth->>DB: "keysDb.getApiKey(key)"
        DB-->>Auth: "ApiKeyInfo or null"
        Auth->>RL: "rateLimiter.requestStart(apiKeyInfo)"
        RL-->>Auth: "null or error message"
        Auth->>KV: "setApiKeyCache(apiKeyInfo)"
        Auth-->>GW: "ApiKeyInfo"
    end
    
    alt "Authentication Failed"
        Auth-->>GW: "Response(401, 'Unauthorized')"
    end
    
    GW->>Next: "gatewayWithLimiter(..., apiKeyInfo, ...)"
```

**Sources:** [gateway/src/gateway.ts:11-43](), [gateway/src/auth.ts:8-60]()

---

## Two-Tier Caching Architecture

The authentication system uses a two-tier caching strategy to balance performance and consistency:

```mermaid
graph TB
    Request["HTTP Request<br/>with API Key"]
    
    subgraph "Tier 1: KV Store (Fast)"
        CacheKey["Cache Key:<br/>apiKeyAuth:v:key"]
        ProjectKey["Project State:<br/>projectState:v:project"]
        CacheData["ApiKeyInfo JSON<br/>+ metadata: projectState"]
    end
    
    subgraph "Tier 2: D1 Database (Authoritative)"
        KeyStatus["keyStatus table"]
        SpendData["spend table"]
        DBQuery["keysDb.getApiKey()"]
    end
    
    Request-->CacheKey
    CacheKey-->|"Cache Hit"|CacheData
    CacheKey-->|"Cache Miss"|DBQuery
    CacheData-->ProjectKey
    ProjectKey-->|"State Match"|Return["Return ApiKeyInfo"]
    ProjectKey-->|"State Mismatch"|DBQuery
    
    DBQuery-->KeyStatus
    DBQuery-->SpendData
    DBQuery-->Return
    
    Return-->SetCache["setApiKeyCache()<br/>TTL: 30 days"]
    SetCache-->CacheKey
```

### Cache Key Format

| Key Type | Format | Purpose |
|----------|--------|---------|
| API Key Cache | `apiKeyAuth:{kvVersion}:{key}` | Stores complete `ApiKeyInfo` object |
| Project State | `projectState:{kvVersion}:{project}` | Random UUID for invalidation signaling |

The `kvVersion` parameter [gateway/src/index.ts:38]() allows cache invalidation across deployments by changing the version string in the gateway configuration.

### Cache TTL Configuration

- **Default TTL**: 30 days (86,400 × 30 seconds) [gateway/src/auth.ts:6]()
- **Variable TTL**: When spending limits are exceeded, `expirationTtl` is calculated based on the next reset period [gateway/src/gateway.ts:364-381]()
- **Immediate expiry**: Setting `expirationTtl=0` forces immediate cache expiration

**Sources:** [gateway/src/auth.ts:1-128](), [gateway/src/gateway.ts:286-301]()

---

## Project State Invalidation Mechanism

The project state invalidation system provides targeted cache invalidation without requiring deletion of individual API key entries.

### How It Works

```mermaid
graph LR
    subgraph "Initial Request"
        R1["Request with<br/>API Key A"]
        PS1["projectState:v:1<br/>(null)"]
        Cache1["apiKeyAuth:v:keyA<br/>metadata: null"]
    end
    
    subgraph "After changeProjectState()"
        Change["changeProjectState(1)"]
        PS2["projectState:v:1<br/>UUID: abc-123"]
    end
    
    subgraph "Subsequent Request"
        R2["Request with<br/>API Key A"]
        Cache2["apiKeyAuth:v:keyA<br/>metadata: null"]
        Compare["Metadata null ≠<br/>State abc-123"]
        Invalid["Cache Invalid<br/>Query DB"]
    end
    
    R1-->PS1
    R1-->Cache1
    Cache1-->|"setApiKeyCache()"|Cache1
    
    Change-->PS2
    
    R2-->Cache2
    R2-->PS2
    Cache2-->Compare
    PS2-->Compare
    Compare-->Invalid
```

### Implementation Details

1. **On Cache Set** [gateway/src/auth.ts:62-76]():
   - Fetch current project state: `kv.get(projectStateCacheKey(...))`
   - Store API key with project state as metadata: `kv.put(cacheKey, json, {metadata: projectState})`

2. **On Cache Read** [gateway/src/auth.ts:29-45]():
   - Read cached API key: `kv.getWithMetadata(cacheKey)`
   - Fetch current project state: `kv.get(projectStateCacheKey(...))`
   - Compare `cacheResult.metadata === currentProjectState`
   - If mismatch, invalidate cache and query database

3. **On State Change** [gateway/src/auth.ts:85-88]():
   - Store new random UUID: `kv.put(projectStateCacheKey(...), crypto.randomUUID())`
   - All API keys for this project will be invalidated on next request

### Use Cases for Invalidation

- Provider configuration changes
- Routing group updates
- User permission modifications
- Spending limit adjustments
- Any project-level configuration change

**Sources:** [gateway/src/auth.ts:62-88](), [gateway/test/auth.spec.ts:74-111]()

---

## Rate Limiter Integration

The rate limiter is invoked during authentication to enforce request-level rate limits before provider dispatch.

### Rate Limiter Interface

The `RateLimiter` interface [gateway/src/rateLimiter.ts]() defines two methods:

```typescript
interface RateLimiter {
  requestStart(apiKeyInfo: ApiKeyInfo): Promise<string | null>
  requestFinish(): Promise<void>
}
```

### Integration Points

1. **During Authentication** [gateway/src/auth.ts:33-34, 50-54]():
   - Called with `apiKeyInfo` after cache lookup or DB query
   - Returns `null` on success or error message string on limit exceeded
   - Error message becomes response body: `Response(429, message)`

2. **After Request Completion** [gateway/src/gateway.ts:40-42]():
   - `rateLimiter.requestFinish()` called in `finally` block
   - Uses `runAfter()` to ensure completion even if response fails

### No-Op Implementation

The default `noopLimiter` [gateway/src/rateLimiter.ts]() provides a no-op implementation:

```typescript
export const noopLimiter: RateLimiter = {
  async requestStart(_apiKeyInfo: ApiKeyInfo) { return null },
  async requestFinish() {},
}
```

**Sources:** [gateway/src/auth.ts:8-60](), [gateway/src/gateway.ts:32-42](), [gateway/src/rateLimiter.ts]()

---

## ApiKeyInfo Data Structure

The `apiKeyAuth()` function returns an `ApiKeyInfo` object [gateway/src/types.ts]() that contains all information needed for the remainder of the request lifecycle:

| Field | Type | Purpose |
|-------|------|---------|
| `key` | `string` | Original API key string |
| `id` | `number` | Unique identifier in D1 database |
| `project` | `number` | Project ID (used for cache invalidation) |
| `user` | `number \| null` | Optional user ID for hierarchical limits |
| `status` | `'active' \| 'disabled' \| 'blocked' \| 'limit-exceeded'` | Current key status |
| `providers` | `ProviderProxy[]` | Configured providers for this key |
| `routingGroups` | `Record<string, RoutingGroup>` | Load balancing configuration |
| `otelSettings` | `OtelSettings` | OpenTelemetry configuration |
| `keySpendingLimit*` | `number \| undefined` | Daily/weekly/monthly/total limits at key level |
| `userSpendingLimit*` | `number \| undefined` | Daily/weekly/monthly limits at user level |
| `projectSpendingLimit*` | `number \| undefined` | Daily/weekly/monthly limits at project level |

### Status Field Handling

The gateway checks `apiKeyInfo.status` before provider dispatch [gateway/src/gateway.ts:159-161]():

```typescript
if (apiKeyInfo.status !== 'active') {
  return textResponse(403, `Unauthorized - Key ${apiKeyInfo.status}`)
}
```

Statuses are updated by:
- `disableApiKey()` when limits exceeded [gateway/src/gateway.ts:291-301]()
- `blockApiKey()` when invalid requests detected [gateway/src/gateway.ts:286-289]()

**Sources:** [gateway/src/types.ts](), [gateway/src/gateway.ts:159-161, 286-301]()

---

## Security Considerations

### Key Length Validation

API keys are limited to 200 characters [gateway/src/auth.ts:19-22]() to prevent:
- Denial of service through excessive database queries
- Memory exhaustion in caching layer
- Query parameter injection attacks

### Header Conflict Detection

The system rejects requests with both `Authorization` and `X-API-Key` headers [gateway/src/auth.ts:94-96]() to prevent:
- Ambiguous authentication state
- Potential security confusion
- Accidental credential exposure

### Cache Poisoning Prevention

Cache keys include the `kvVersion` parameter [gateway/src/auth.ts:120-121](), which:
- Isolates cache namespaces across deployments
- Prevents cache poisoning from previous deployments
- Enables cache invalidation via configuration change

### Asynchronous Cache Updates

Cache writes use `runAfter()` [gateway/src/auth.ts:56]() to:
- Avoid blocking request response on cache write
- Ensure cache updates complete via `ctx.waitUntil()`
- Maintain consistent error handling through `wrapLogfire()` [gateway/src/utils.ts:37-44]()

**Sources:** [gateway/src/auth.ts:19-22, 56, 94-96, 120-121](), [gateway/src/utils.ts:33-44]()

---

## Authentication Code Flow

The following diagram maps the authentication code entities and their relationships:

```mermaid
graph TB
    subgraph "gateway.ts"
        gateway["gateway()"]
        gatewayWithLimiter["gatewayWithLimiter()"]
        disableApiKey["disableApiKey()"]
        blockApiKey["blockApiKey()"]
    end
    
    subgraph "auth.ts"
        apiKeyAuth["apiKeyAuth()"]
        getApiKey["getApiKey()"]
        setApiKeyCache["setApiKeyCache()"]
        deleteApiKeyCache["deleteApiKeyCache()"]
        changeProjectState["changeProjectState()"]
        apiKeyCacheKey["apiKeyCacheKey()"]
        projectStateCacheKey["projectStateCacheKey()"]
    end
    
    subgraph "Storage Layer"
        KV["KVNamespace<br/>(options.kv)"]
        KeysDb["KeysDb<br/>(options.keysDb)"]
        getApiKeyDb["getApiKey()"]
        disableKeyDb["disableKey()"]
    end
    
    subgraph "Rate Limiting"
        RateLimiter["RateLimiter<br/>(options.rateLimiter)"]
        requestStart["requestStart()"]
        requestFinish["requestFinish()"]
    end
    
    gateway-->apiKeyAuth
    apiKeyAuth-->getApiKey
    apiKeyAuth-->RateLimiter
    apiKeyAuth-->KV
    apiKeyAuth-->KeysDb
    apiKeyAuth-->setApiKeyCache
    
    setApiKeyCache-->apiKeyCacheKey
    setApiKeyCache-->projectStateCacheKey
    setApiKeyCache-->KV
    
    changeProjectState-->projectStateCacheKey
    changeProjectState-->KV
    
    apiKeyAuth-->getApiKeyDb
    
    gatewayWithLimiter-->disableApiKey
    gatewayWithLimiter-->blockApiKey
    
    disableApiKey-->setApiKeyCache
    disableApiKey-->disableKeyDb
    
    blockApiKey-->disableApiKey
    
    requestStart-->apiKeyAuth
    requestFinish-->gateway
```

**Sources:** [gateway/src/gateway.ts:11-43, 159-161, 286-301](), [gateway/src/auth.ts:1-128]()

---

# Page: Rate Limiting and Spending Limits

# Rate Limiting and Spending Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)

</details>



## Purpose and Scope

This document describes the multi-level spending limit system implemented in Pydantic AI Gateway. The system tracks and enforces cost limits across three organizational levels (projects, users, and API keys) and four time scopes (daily, weekly, monthly, and total). 

For information about API key authentication and the caching layer, see [Authentication System](#4.2). For details on how costs are calculated from provider responses, see [DefaultProviderProxy](#5.1).

**Sources:** [gateway/src/gateway.ts:303-351](), [gateway/src/db.ts:48-103]()

## Spending Limit Hierarchy

The gateway implements a three-tier hierarchical spending limit system. Each tier can have independent spending limits that are enforced simultaneously:

| Entity Type | Identifier | Limit Scopes | Description |
|------------|------------|--------------|-------------|
| `project` | Project ID | daily, weekly, monthly | Top-level organizational unit |
| `user` | User ID | daily, weekly, monthly | Individual user within a project |
| `key` | API Key ID | daily, weekly, monthly, total | Individual API key associated with a user |

Every API request is associated with exactly one key, optionally one user (keys may exist without users), and exactly one project. When spend is recorded, it increments counters at all applicable levels simultaneously.

**Sources:** [gateway/src/db.ts:48-51](), [gateway/src/gateway.ts:306-338]()

## Time Scopes

Each entity type supports multiple time-based spending scopes:

| Scope | Entity Types | Interval Calculation | Reset Behavior |
|-------|--------------|---------------------|----------------|
| `daily` | project, user, key | Current UTC day (00:00:00) | Resets at midnight UTC |
| `weekly` | project, user, key | End of current week (Sunday) | Resets on Monday 00:00:00 UTC |
| `monthly` | project, user, key | End of current month | Resets on 1st of next month 00:00:00 UTC |
| `total` | key only | Never expires | Permanent limit, never resets |

The `currentScopeIntervals()` function calculates the current interval boundaries:

```typescript
// From gateway/src/db.ts
interface ScopeIntervals {
  day: number    // Days since epoch for today
  eow: number    // Days since epoch for end of this week
  eom: number    // Days since epoch for end of this month
}
```

**Sources:** [gateway/src/db.ts:53-56](), [gateway/src/db.ts:247-291](), [gateway/src/gateway.ts:304]()

## Database Schema

### Spend Table

The `spend` table tracks accumulated spending for each entity-scope combination:

```mermaid
erDiagram
    spend {
        INTEGER entityType "1=project, 2=user, 3=key"
        INTEGER entityId "project/user/key ID"
        INTEGER scope "1=daily, 2=weekly, 3=monthly, 4=total"
        INTEGER scopeInterval "days since epoch, 65536 for total"
        REAL spendingLimit "configured limit, nullable"
        REAL spend "accumulated cost in USD"
    }
```

Key characteristics:
- Primary key is `(entityType, entityId, scope, scopeInterval)`
- `scopeInterval` stores days since Unix epoch (1970-01-01)
- For `total` scope, `scopeInterval` is set to `65536` (year 2149) as a sentinel value
- `spendingLimit` is `null` when no limit is configured
- Index on `scopeInterval` for efficient cleanup of old records

**Sources:** [gateway/limits-schema.sql:1-16]()

### KeyStatus Table

The `keyStatus` table tracks disabled API keys and their expiration:

```mermaid
erDiagram
    keyStatus {
        INTEGER id "API key ID (primary key)"
        TEXT status "blocked or limit-exceeded"
        TIMESTAMP expiresAt "when to re-enable, null=permanent"
    }
```

When a key is disabled:
- `status` is set to either `'blocked'` (for invalid requests) or `'limit-exceeded'`
- `expiresAt` determines when the key should be automatically re-enabled
- `null` expiresAt indicates permanent disabling (e.g., for `total` scope exceeded)

**Sources:** [gateway/limits-schema.sql:18-24](), [gateway/src/db.ts:17-45]()

## Entity Type and Scope Encoding

The system uses integer encoding for efficient storage and queries:

```typescript
// Entity type mappings
const entityTypeLookup: Record<EntityType, number> = { 
  project: 1, 
  user: 2, 
  key: 3 
}

// Scope mappings
const scopeLookup: Record<Scope, number> = { 
  daily: 1, 
  weekly: 2, 
  monthly: 3, 
  total: 4 
}
```

**Sources:** [gateway/src/db.ts:48-56]()

## Spend Recording Flow

When a request completes successfully, the `recordSpend()` function increments spending counters across all applicable entity-scope combinations:

```mermaid
sequenceDiagram
    participant Proxy as "ProviderProxy"
    participant Gateway as "gatewayWithLimiter()"
    participant RecordSpend as "recordSpend()"
    participant CurrentIntervals as "currentScopeIntervals()"
    participant LimitDB as "LimitDbD1"
    participant D1 as "D1 Database"
    participant Disable as "disableApiKey()"

    Proxy->>Gateway: "Request completed with cost"
    Gateway->>RecordSpend: "recordSpend(apiKey, cost, options)"
    
    RecordSpend->>CurrentIntervals: "Get day, eow, eom"
    CurrentIntervals-->>RecordSpend: "{ day: 19800, eow: 19801, eom: 19823 }"
    
    RecordSpend->>RecordSpend: "Build SpendScope[] array"
    Note over RecordSpend: "Up to 10 scopes:<br/>- key: daily, weekly, monthly, total<br/>- user: daily, weekly, monthly<br/>- project: daily, weekly, monthly"
    
    RecordSpend->>LimitDB: "incrementSpend(intervalSpends, cost)"
    LimitDB->>D1: "INSERT ... ON CONFLICT UPDATE spend"
    D1-->>LimitDB: "Returns exceeded scopes"
    LimitDB-->>RecordSpend: "ExceededScope[]"
    
    alt "Limits exceeded"
        RecordSpend->>Disable: "disableApiKey(apiKey, reason, 'limit-exceeded', ttl)"
        Disable->>D1: "INSERT INTO keyStatus"
        Disable->>Gateway: "Update KV cache with new status"
    end
```

The `recordSpend()` function at [gateway/src/gateway.ts:303-351]() constructs a `SpendScope[]` array containing all applicable entity-scope combinations:

```typescript
const intervalSpends: SpendScope[] = [
  // Key scopes (4 entries)
  { entityId: keyId, entityType: 'key', scope: 'daily', scopeInterval: day, limit: keyDaily },
  { entityId: keyId, entityType: 'key', scope: 'weekly', scopeInterval: eow, limit: keyWeekly },
  { entityId: keyId, entityType: 'key', scope: 'monthly', scopeInterval: eom, limit: keyMonthly },
  { entityId: keyId, entityType: 'key', scope: 'total', limit: keyTotal },
  
  // Project scopes (3 entries)
  { entityId: project, entityType: 'project', scope: 'daily', scopeInterval: day, limit: projectDaily },
  { entityId: project, entityType: 'project', scope: 'weekly', scopeInterval: eow, limit: projectWeekly },
  { entityId: project, entityType: 'project', scope: 'monthly', scopeInterval: eom, limit: projectMonthly },
  
  // User scopes (3 entries, if user exists)
  // ...
]
```

**Sources:** [gateway/src/gateway.ts:303-351](), [gateway/src/db.ts:113-148]()

## Limit Enforcement

### Atomic Increment and Check

The `LimitDbD1.incrementSpend()` method performs an atomic operation that both increments the spend and checks for limit violations in a single SQL statement:

```sql
INSERT INTO spend (entityType, entityId, scope, scopeInterval, spendingLimit, spend)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT DO UPDATE SET spend = spend + EXCLUDED.spend
RETURNING entityType, scope, spend > spendingLimit as ex;
```

This query:
1. Inserts a new spend record or updates an existing one
2. Returns whether the new spend exceeds the limit (`ex = 1` if exceeded)
3. Ensures atomicity - no race conditions between check and increment

**Sources:** [gateway/src/db.ts:113-148]()

### Key Disabling

When any scope is exceeded, the gateway calls `disableApiKey()` to immediately block the key:

```mermaid
flowchart TD
    Check["incrementSpend() returns<br/>ExceededScope[]"]
    
    HasExceeded{"scopesExceeded.length > 0"}
    
    CalcTTL["calculateExpirationTtl()<br/>Determine when to re-enable"]
    
    UpdateDB["Insert into keyStatus table<br/>status='limit-exceeded'"]
    
    UpdateCache["setApiKeyCache()<br/>Update KV cache"]
    
    Complete["Key blocked immediately"]
    
    Check --> HasExceeded
    HasExceeded -->|"Yes"| CalcTTL
    HasExceeded -->|"No"| Complete
    CalcTTL --> UpdateDB
    UpdateDB --> UpdateCache
    UpdateCache --> Complete
```

The disabled key's new status is:
1. Written to the `keyStatus` table in D1 for persistence
2. Updated in the KV cache for immediate effect on subsequent requests
3. Set with an appropriate `expiresAt` timestamp based on the exceeded scope

**Sources:** [gateway/src/gateway.ts:342-350](), [gateway/src/gateway.ts:291-301](), [gateway/src/db.ts:25-45]()

## Expiration TTL Calculation

The `calculateExpirationTtl()` function determines when a disabled key should automatically re-enable based on which scopes were exceeded:

| Exceeded Scope | TTL Calculation | Re-enable Time |
|----------------|-----------------|----------------|
| `total` | `undefined` | Never (permanent) |
| `monthly` | Seconds until end of month (23:59:59) | Start of next month |
| `weekly` | Seconds until end of week (Sunday 23:59:59) | Monday 00:00:00 |
| `daily` | Seconds until end of day (23:59:59) | Next day 00:00:00 |

The function uses a priority system - if multiple scopes are exceeded, it returns the longest TTL:

```typescript
function calculateExpirationTtl(ex: ExceededScope[]): number | undefined {
  const scopes = new Set(ex.map(({ scope }) => scope))
  const now = new Date()
  let d: Date
  
  if (scopes.has('total')) {
    return undefined  // Permanent disable
  } else if (scopes.has('monthly')) {
    d = endOfMonth(now)
  } else if (scopes.has('weekly')) {
    d = endOfWeek(now)
  } else if (scopes.has('daily')) {
    d = new Date(now)
  }
  
  d.setHours(23, 59, 59)
  return Math.floor((d.getTime() - now.getTime()) / 1000)
}
```

**Sources:** [gateway/src/gateway.ts:364-381](), [gateway/src/db.ts:271-291]()

## Managing Spending Limits

### LimitDb Interface

The `LimitDb` abstract class defines methods for updating spending limits:

```typescript
abstract class LimitDb {
  abstract updateProjectLimits(projectId: number, update: LimitUpdate): Promise<void>
  abstract updateUserLimits(userId: number, update: LimitUpdate): Promise<void>
  abstract updateKeyLimits(keyId: number, update: KeyLimitUpdate): Promise<void>
}

interface LimitUpdate {
  daily?: number | null     // null = remove limit, undefined = no change
  weekly?: number | null
  monthly?: number | null
}

interface KeyLimitUpdate extends LimitUpdate {
  total?: number | null     // Keys can also have a total limit
}
```

**Sources:** [gateway/src/db.ts:73-100]()

### Update Implementation

The `LimitDbD1` implementation updates limits by modifying the `spendingLimit` column in the `spend` table:

```typescript
async updateProjectLimits(projectId: number, { daily, weekly, monthly }: LimitUpdate) {
  const stmts = []
  if (daily !== undefined) {
    stmts.push(this.updateSpend(daily, 'project', projectId, 'daily'))
  }
  if (weekly !== undefined) {
    stmts.push(this.updateSpend(weekly, 'project', projectId, 'weekly'))
  }
  if (monthly !== undefined) {
    stmts.push(this.updateSpend(monthly, 'project', projectId, 'monthly'))
  }
  if (stmts.length > 0) {
    await this.db.batch(stmts)
  }
}
```

The `updateSpend()` helper executes:
```sql
UPDATE spend 
SET spendingLimit = ? 
WHERE entityType = ? AND entityId = ? AND scope = ?
```

**Sources:** [gateway/src/db.ts:150-244]()

## Spend Status Queries

The `spendStatus()` method retrieves current spending information for monitoring and debugging:

```typescript
interface SpendStatus {
  entityId: number
  scope: Scope
  scopeInterval: { date: Date; raw: number } | null  // null for 'total' scope
  limit: number | null
  spend: number
}

// Example usage:
const keySpends = await limitDb.spendStatus('key', keyId)
const allProjectSpends = await limitDb.spendStatus('project')  // All projects
```

This method:
- Returns all spend records for a given entity type
- Optionally filters by specific entity ID
- Converts integer `scopeInterval` back to JavaScript `Date` objects
- Returns `null` for `scopeInterval` when scope is `'total'` (represented as 65536 in DB)

**Sources:** [gateway/src/db.ts:84-90](), [gateway/src/db.ts:202-233]()

## Complete System Diagram

```mermaid
graph TB
    subgraph "Request Processing"
        Request["API Request"]
        Gateway["gatewayWithLimiter()"]
        Proxy["ProviderProxy.dispatch()"]
        Cost["Cost Calculation"]
    end
    
    subgraph "Spend Recording"
        RecordSpend["recordSpend()<br/>gateway/src/gateway.ts:303-351"]
        BuildScopes["Build SpendScope[]<br/>key, user, project<br/>×<br/>daily, weekly, monthly, (total)"]
        CurrentIntervals["currentScopeIntervals()<br/>gateway/src/db.ts:254-259"]
    end
    
    subgraph "Database Layer"
        IncrementSpend["LimitDbD1.incrementSpend()<br/>gateway/src/db.ts:113-148"]
        SpendTable[("spend table<br/>entityType, entityId,<br/>scope, scopeInterval,<br/>spendingLimit, spend")]
        KeyStatusTable[("keyStatus table<br/>id, status, expiresAt")]
    end
    
    subgraph "Limit Enforcement"
        CheckExceeded{"Limits<br/>exceeded?"}
        CalcTTL["calculateExpirationTtl()<br/>gateway/src/gateway.ts:364-381"]
        DisableKey["disableApiKey()<br/>gateway/src/gateway.ts:291-301"]
        UpdateCache["setApiKeyCache()<br/>Update KV"]
    end
    
    Request --> Gateway
    Gateway --> Proxy
    Proxy --> Cost
    Cost --> RecordSpend
    
    RecordSpend --> CurrentIntervals
    RecordSpend --> BuildScopes
    BuildScopes --> IncrementSpend
    
    IncrementSpend --> SpendTable
    SpendTable --> CheckExceeded
    
    CheckExceeded -->|"Yes"| CalcTTL
    CalcTTL --> DisableKey
    DisableKey --> KeyStatusTable
    DisableKey --> UpdateCache
    
    CheckExceeded -->|"No"| Request
```

**Sources:** [gateway/src/gateway.ts:151-284](), [gateway/src/gateway.ts:303-351](), [gateway/src/db.ts:92-148]()

## Configuration Example

Spending limits are configured per API key in the gateway configuration. Each limit is specified in USD:

```typescript
// From deploy configuration
const apiKey = {
  key: 'paig_xxx',
  status: 'active',
  // Key-level limits
  keySpendingLimitDaily: 10.00,      // $10/day
  keySpendingLimitWeekly: 50.00,     // $50/week
  keySpendingLimitMonthly: 200.00,   // $200/month
  keySpendingLimitTotal: 1000.00,    // $1000 lifetime
  // User-level limits (if key belongs to a user)
  userSpendingLimitDaily: 20.00,
  userSpendingLimitWeekly: 100.00,
  userSpendingLimitMonthly: 400.00,
  // Project-level limits
  projectSpendingLimitDaily: 100.00,
  projectSpendingLimitWeekly: 500.00,
  projectSpendingLimitMonthly: 2000.00,
}
```

Limits are optional - omitting a limit means no restriction for that scope. All limits are enforced simultaneously, so a request will be blocked if **any** limit would be exceeded.

**Sources:** [gateway/src/types.ts](), [gateway/src/gateway.ts:306-320]()

---

# Page: Middleware System

# Middleware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/test/gateway.spec.ts](gateway/test/gateway.spec.ts)
- [gateway/test/gateway.spec.ts.snap](gateway/test/gateway.spec.ts.snap)

</details>



## Purpose and Scope

The middleware system provides an extensible mechanism for intercepting and modifying provider requests before they reach the underlying AI provider. Middleware enables custom logic such as request transformation, response interception, error handling, and telemetry collection to be injected into the request lifecycle without modifying the core provider implementations.

This document covers the middleware interface, chain execution model, and integration with the provider system. For information about the overall request lifecycle, see [Request Lifecycle](#4.1). For details on provider implementations, see [Provider System](#5).

## Middleware Architecture

The middleware system uses a chain-of-responsibility pattern where each middleware can:
- Transform or validate requests before dispatch
- Intercept and modify responses
- Short-circuit the chain by returning early
- Add cross-cutting concerns like logging or error handling

```mermaid
graph TB
    subgraph "Request Flow Through Middleware Chain"
        Request["HTTP Request"]
        Auth["Authentication<br/>(apiKeyAuth)"]
        
        MW1["Middleware 1<br/>dispatch(next)"]
        MW2["Middleware 2<br/>dispatch(next)"]
        MW3["Middleware 3<br/>dispatch(next)"]
        
        Inner["DefaultProviderProxy<br/>dispatchInner()"]
        
        Provider["AI Provider API"]
        
        Response["HTTP Response"]
    end
    
    Request --> Auth
    Auth --> MW1
    MW1 -->|"next(proxy)"| MW2
    MW2 -->|"next(proxy)"| MW3
    MW3 -->|"next(proxy)"| Inner
    Inner --> Provider
    Provider --> Inner
    Inner --> MW3
    MW3 --> MW2
    MW2 --> MW1
    MW1 --> Response
    
    MW1 -.->|"short-circuit"| Response
    MW2 -.->|"short-circuit"| Response
    MW3 -.->|"short-circuit"| Response
```

**Sources:** [gateway/src/providers/default.ts:274-287](), [gateway/test/gateway.spec.ts:240-270]()

## Core Types and Interfaces

### Middleware Interface

The `Middleware` interface defines a single method that wraps the dispatch function:

```typescript
interface Middleware {
  dispatch(next: Next): Next
}
```

The `Next` function type represents the continuation of the middleware chain:

```typescript
type Next = (
  proxy: DefaultProviderProxy,
) => Promise<
  | ProxyStreamingSuccess
  | ProxySuccess
  | ProxyInvalidRequest
  | ProxyUnexpectedResponse
  | ProxyWhitelistedEndpoint
  | ProxyRequestModelNotFound
>
```

Each middleware receives a `Next` function and must return a new `Next` function that wraps the provided one. The returned function takes a `DefaultProviderProxy` instance and returns one of several response types.

**Sources:** [gateway/src/providers/default.ts:81-94]()

### Response Types

| Type | Description |
|------|-------------|
| `ProxySuccess` | Successful non-streaming response with usage and cost |
| `ProxyStreamingSuccess` | Successful streaming response with deferred cost calculation |
| `ProxyInvalidRequest` | Request validation error, may trigger key disabling |
| `ProxyUnexpectedResponse` | Non-2xx response from provider |
| `ProxyWhitelistedEndpoint` | Passthrough endpoint (e.g., model listing) |
| `ProxyRequestModelNotFound` | Requested model not found in pricing data |

**Sources:** [gateway/src/providers/default.ts:20-64]()

## Middleware Chain Execution

### Chain Construction

The middleware chain is constructed in `DefaultProviderProxy.dispatch()` using `Array.reduceRight()`:

```mermaid
graph LR
    subgraph "Chain Construction (reduceRight)"
        Init["Initial: dispatchInner"]
        M3["Middleware 3 wraps"]
        M2["Middleware 2 wraps"]
        M1["Middleware 1 wraps"]
        Final["Final chain function"]
    end
    
    Init --> M3
    M3 --> M2
    M2 --> M1
    M1 --> Final
```

The `reduceRight` operation processes middlewares from last to first, building a nested chain where:
1. The innermost function is `dispatchInner` (the actual provider logic)
2. Each middleware wraps the next layer
3. The outermost middleware executes first

**Code Implementation:**

[gateway/src/providers/default.ts:282-287]()
```typescript
const layers = this.middlewares.reduceRight(
  (next, middleware) => middleware.dispatch(next),
  (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
)
return await layers(this)
```

### Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as DefaultProviderProxy
    participant MW1 as Middleware 1
    participant MW2 as Middleware 2
    participant Inner as dispatchInner()
    participant Provider as AI Provider
    
    Client->>Proxy: dispatch()
    Proxy->>MW1: next(proxy)
    
    Note over MW1: Pre-processing<br/>validation, logging
    
    MW1->>MW2: next(proxy)
    
    Note over MW2: Transform request<br/>add headers
    
    MW2->>Inner: next(proxy)
    
    Inner->>Provider: HTTP request
    Provider-->>Inner: HTTP response
    
    Inner-->>MW2: ProxySuccess
    
    Note over MW2: Post-processing<br/>modify response
    
    MW2-->>MW1: ProxySuccess
    
    Note over MW1: Record metrics<br/>log result
    
    MW1-->>Proxy: ProxySuccess
    Proxy-->>Client: Response
```

**Sources:** [gateway/src/providers/default.ts:274-287](), [gateway/src/providers/default.ts:289-403]()

## Creating Custom Middleware

### Basic Middleware Example

Here's a simple middleware that collects all responses for inspection:

[gateway/test/gateway.spec.ts:256-264]()
```typescript
class CollectMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      const response = await next(proxy)
      responses.push(response)
      return response
    }
  }
}
```

### Error Injection Middleware

Middleware can intercept and modify responses, useful for testing fallback behavior:

[gateway/test/gateway.spec.ts:277-299]()
```typescript
class FailFirstMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      const baseUrl = (proxy as unknown as { providerProxy: { baseUrl: string } })
        .providerProxy.baseUrl
      
      // Fail first provider with 503
      if (baseUrl.includes('provider1')) {
        return {
          requestModel: 'gpt-5',
          requestBody: '{}',
          unexpectedStatus: 503,
          responseHeaders: new Headers(),
          responseBody: JSON.stringify({ error: 'Service unavailable' }),
        }
      }
      
      // Pass through to next provider
      return await next(proxy)
    }
  }
}
```

**Sources:** [gateway/test/gateway.spec.ts:240-392]()

## Middleware Configuration

### Providing Middlewares to Gateway

Middlewares are passed through the `ProviderOptions` when constructing a `DefaultProviderProxy`:

[gateway/src/providers/default.ts:96-105]()
```typescript
interface ProviderOptions {
  request: Request
  gatewayOptions: GatewayOptions
  apiKeyInfo: ApiKeyInfo
  providerProxy: ProviderProxy
  restOfPath: string
  ctx: ExecutionContext
  middlewares?: Middleware[]  // Optional middleware array
  otelSpan: OtelSpan
}
```

The middlewares are stored in the proxy instance:

[gateway/src/providers/default.ts:133]()
```typescript
this.middlewares = options.middlewares ?? []
```

### Test Integration

In tests, middlewares are injected through the gateway environment:

[gateway/test/gateway.spec.ts:266-269]()
```typescript
const gatewayEnv = buildGatewayEnv(
  env, 
  [], 
  fetch, 
  undefined, 
  [new CollectMiddleware()]  // Middleware array
)
await gatewayFetch(request, new URL(request.url), ctx, gatewayEnv)
```

**Sources:** [gateway/src/providers/default.ts:96-135](), [gateway/test/gateway.spec.ts:266-269]()

## Use Cases

### 1. Request/Response Logging

Middleware can log all requests and responses for debugging or auditing:

```mermaid
graph LR
    subgraph "Logging Middleware"
        In["Request"] --> Log1["Log request details"]
        Log1 --> Next["Call next(proxy)"]
        Next --> Log2["Log response details"]
        Log2 --> Out["Response"]
    end
```

### 2. Provider Fallback Testing

The test suite uses middleware to simulate provider failures and validate fallback behavior:

| Test Scenario | Middleware Behavior | Expected Result |
|--------------|---------------------|-----------------|
| Retryable error (503) | First provider returns 503 | Gateway retries with second provider |
| Non-retryable error (400) | Returns 400 | Gateway returns error immediately |
| All providers fail | All return 503 | Gateway returns last error |

**Sources:** [gateway/test/gateway.spec.ts:272-392]()

### 3. Response Collection

Middleware can collect responses for analysis:

[gateway/test/gateway.spec.ts:240-270]()
```typescript
const responses: (ProxySuccess | ProxyInvalidRequest | ...)[] = []

class CollectMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      const response = await next(proxy)
      responses.push(response)  // Collect for later inspection
      return response
    }
  }
}
```

### 4. Request Transformation

Middleware can modify requests before they reach the provider (e.g., adding headers, transforming body):

```mermaid
graph TB
    subgraph "Transformation Pipeline"
        Req["Original Request"]
        
        Transform1["Add custom headers"]
        Transform2["Validate request body"]
        Transform3["Inject rate limit metadata"]
        
        Next["next(proxy)"]
        
        Resp["Response"]
    end
    
    Req --> Transform1
    Transform1 --> Transform2
    Transform2 --> Transform3
    Transform3 --> Next
    Next --> Resp
```

## Integration with Provider System

### Provider Dispatch Flow

The middleware system integrates with the provider dispatch mechanism at a specific point in the request lifecycle:

```mermaid
graph TB
    subgraph "Provider Integration Points"
        Entry["gatewayFetch"]
        Auth["apiKeyAuth"]
        Router["getProviderProxies"]
        
        subgraph "Per Provider Attempt"
            Create["Create ProviderProxy<br/>with middlewares"]
            Dispatch["proxy.dispatch()"]
            Chain["Middleware Chain"]
            Inner["dispatchInner()"]
            Fetch["fetch() to provider"]
        end
        
        Fallback{"Retryable<br/>Error?"}
        NextProvider["Try next provider"]
        Return["Return response"]
    end
    
    Entry --> Auth
    Auth --> Router
    Router --> Create
    Create --> Dispatch
    Dispatch --> Chain
    Chain --> Inner
    Inner --> Fetch
    Fetch --> Fallback
    Fallback -->|Yes| NextProvider
    Fallback -->|No| Return
    NextProvider --> Create
```

**Sources:** [gateway/src/providers/default.ts:274-287](), [gateway/src/providers/default.ts:289-403]()

### Middleware Access to Provider State

Middleware has access to the `DefaultProviderProxy` instance, which exposes:

| Property/Method | Description | Source |
|-----------------|-------------|--------|
| `providerId()` | Get the provider identifier | [gateway/src/providers/default.ts:147-149]() |
| `providerIsBuiltin()` | Check if provider is built-in | [gateway/src/providers/default.ts:151-153]() |
| `disableKey()` | Check if key should be disabled on error | [gateway/src/providers/default.ts:155-157]() |
| `apiKeyInfo` | API key information | [gateway/src/providers/default.ts:124]() |
| `request` | Original HTTP request | [gateway/src/providers/default.ts:108]() |
| `options` | Gateway configuration | [gateway/src/providers/default.ts:109]() |

Middleware can access these through the `proxy` parameter but should typically treat the proxy as opaque and only intercept the dispatch result.

**Sources:** [gateway/src/providers/default.ts:107-135](), [gateway/src/providers/default.ts:147-157]()

## Error Handling and Short-Circuiting

### Short-Circuit Example

Middleware can return early without calling `next()`:

```typescript
class ValidationMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      // Validate something
      if (invalid) {
        return {
          error: 'Validation failed',
          disableKey: false,
        } as ProxyInvalidRequest
      }
      
      // Continue chain
      return await next(proxy)
    }
  }
}
```

### Error Propagation

Errors thrown in middleware propagate up the chain:

```mermaid
graph TB
    MW1["Middleware 1"] -->|"try"| MW2["Middleware 2"]
    MW2 -->|"try"| Inner["dispatchInner()"]
    Inner -->|"throws"| Catch2["MW2 catch"]
    Catch2 -->|"re-throw or handle"| Catch1["MW1 catch"]
    Catch1 -->|"return error"| Response["Error Response"]
```

Middleware can catch and transform errors from downstream layers or propagate them unchanged.

**Sources:** [gateway/test/gateway.spec.ts:277-392]()

## Best Practices

### 1. Maintain Async Semantics

Always return the result of `next(proxy)` or an equivalent promise:

```typescript
// ✓ Good
return await next(proxy)

// ✗ Bad - breaks async flow
next(proxy)
return someOtherValue
```

### 2. Preserve Response Types

Return compatible response types without changing the discriminated union structure:

```typescript
const response = await next(proxy)
if ('unexpectedStatus' in response) {
  // Handle error case
  return response
}
// Handle success case
return response
```

### 3. Avoid Side Effects During Construction

Perform side effects in the dispatch function, not in the middleware constructor or `dispatch()` method itself:

```typescript
class GoodMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      // Side effects here ✓
      logRequest(proxy.request)
      return await next(proxy)
    }
  }
}
```

### 4. Document Middleware Behavior

Clearly document what each middleware does and any assumptions it makes about the request/response flow.

**Sources:** [gateway/test/gateway.spec.ts:240-392]()

---

**Page Sources:**
- [gateway/src/providers/default.ts:20-94]() - Core middleware interface and types
- [gateway/src/providers/default.ts:96-135]() - Provider options and middleware storage
- [gateway/src/providers/default.ts:274-287]() - Middleware chain construction
- [gateway/src/providers/default.ts:289-403]() - Inner dispatch implementation
- [gateway/test/gateway.spec.ts:240-270]() - Basic middleware test
- [gateway/test/gateway.spec.ts:272-392]() - Fallback and error handling tests

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



## Purpose and Scope

The Provider System is the core abstraction layer that enables the Pydantic AI Gateway to proxy requests to multiple AI provider APIs. It provides a unified interface for handling requests to different providers (OpenAI, Anthropic, Google Vertex AI, Groq, AWS Bedrock) while managing authentication, cost calculation, streaming responses, and observability.

This page covers the architecture and implementation of the provider abstraction layer, the request lifecycle, and the base `DefaultProviderProxy` class. For information about specific provider implementations, see [Provider Integrations](#6). For configuration of providers, see [Provider Configuration](#3.3).

**Sources:** [gateway/src/providers/default.ts:1-587]()

---

## Architecture Overview

The Provider System is built around a template method pattern where `DefaultProviderProxy` defines the complete request lifecycle, and concrete provider implementations override specific methods to handle provider-specific behavior.

### Class Hierarchy

```mermaid
classDiagram
    class DefaultProviderProxy {
        +request: Request
        +options: GatewayOptions
        +apiKeyInfo: ApiKeyInfo
        +providerProxy: ProviderProxy
        +otelSpan: OtelSpan
        +middlewares: Middleware[]
        #requestModel: string
        #usage: Usage
        #responseModel: string
        +cost: number
        +dispatch() Promise
        #dispatchInner() Promise
        #dispatchStreaming() ProxyStreamingSuccess
        #prepRequest() Promise
        #requestHeaders(headers) Promise
        #extractUsage(response) Promise
        #url() string
        #check() ProxyInvalidRequest
        #modelAPI() ModelAPI
        #otelAttributes() GenAIAttributes
        #isStreaming() boolean
        #parseSSE() AsyncIterable
        #parseAmazonEventStream() AsyncIterable
    }
    
    class OpenAIProvider {
        #defaultBaseUrl: string
        #modelAPI() ModelAPI
    }
    
    class AnthropicProvider {
        #defaultBaseUrl: string
        #requestHeaders(headers)
        #modelAPI() ModelAPI
    }
    
    class GoogleVertexProvider {
        #requestHeaders(headers)
        #url() string
        #modelAPI() ModelAPI
    }
    
    class GroqProvider {
        #defaultBaseUrl: string
        #modelAPI() ModelAPI
    }
    
    class BedrockProvider {
        #requestHeaders(headers)
        #url() string
        #parseAmazonEventStream() AsyncIterable
    }
    
    class ProviderProxy {
        <<interface>>
        +providerId: ProviderID
        +baseUrl: string
        +credentials: string
        +injectCost: boolean
        +disableKey: boolean
        +profile: string
        +isBuiltIn: boolean
    }
    
    DefaultProviderProxy ..> ProviderProxy : uses
    OpenAIProvider --|> DefaultProviderProxy
    AnthropicProvider --|> DefaultProviderProxy
    GoogleVertexProvider --|> DefaultProviderProxy
    GroqProvider --|> DefaultProviderProxy
    BedrockProvider --|> DefaultProviderProxy
```

**Sources:** [gateway/src/providers/default.ts:107-136](), [gateway/src/types.ts:59-81]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `DefaultProviderProxy` | Base class implementing the provider lifecycle | [gateway/src/providers/default.ts:107-568]() |
| `ProviderProxy` interface | Configuration for provider instances | [gateway/src/types.ts:59-81]() |
| `Middleware` interface | Extension point for custom behavior | [gateway/src/providers/default.ts:92-94]() |
| `ModelAPI` | Provider-specific API request/response handling | Referenced in [gateway/src/providers/default.ts:163-165]() |
| `@pydantic/genai-prices` | External package for cost calculation | [gateway/src/providers/default.ts:1-7]() |

**Sources:** [gateway/src/providers/default.ts:1-587](), [gateway/src/types.ts:59-81]()

---

## Provider Abstraction Layer

### Template Method Pattern

The `DefaultProviderProxy` class uses the template method pattern to define a standard request lifecycle while allowing provider-specific customization. The main lifecycle is implemented in `dispatch()` and `dispatchInner()`, which call template methods that can be overridden.

```mermaid
graph TD
    subgraph "Public API"
        dispatch["dispatch()"]
    end
    
    subgraph "Middleware Chain"
        middleware1["Middleware 1"]
        middleware2["Middleware 2"]
        middlewareN["Middleware N"]
    end
    
    subgraph "Core Lifecycle (dispatchInner)"
        check["check()"]
        prepRequest["prepRequest()"]
        requestHeaders["requestHeaders()"]
        url["url()"]
        method["method()"]
        fetch["fetch()"]
        isStreaming{"isStreaming()"}
        extractUsage["extractUsage()"]
        dispatchStreaming["dispatchStreaming()"]
        responseHeaders["responseHeaders()"]
        injectCost["injectCost()"]
        otelAttributes["otelAttributes()"]
    end
    
    dispatch --> middleware1
    middleware1 --> middleware2
    middleware2 --> middlewareN
    middlewareN --> check
    check --> prepRequest
    prepRequest --> requestHeaders
    requestHeaders --> url
    url --> method
    method --> fetch
    fetch --> isStreaming
    isStreaming -->|"No"| extractUsage
    isStreaming -->|"Yes"| dispatchStreaming
    extractUsage --> responseHeaders
    responseHeaders --> injectCost
    injectCost --> otelAttributes
    
    style dispatch fill:#e1f5ff
    style dispatchStreaming fill:#fff4e1
    style extractUsage fill:#fff4e1
```

**Sources:** [gateway/src/providers/default.ts:274-287](), [gateway/src/providers/default.ts:289-403]()

### Template Methods

Provider implementations can override these methods to customize behavior:

| Method | Default Behavior | Override Purpose |
|--------|------------------|------------------|
| `check()` | Returns `undefined` (no validation) | Validate model support before request | 
| `prepRequest()` | Parse JSON body and extract model | Custom request body parsing |
| `requestHeaders()` | Set `Authorization: Bearer {credentials}` | Provider-specific auth (OAuth2, x-api-key, AWS signing) |
| `url()` | Combine `baseUrl` with `restOfPath` | Custom URL construction (e.g., region handling) |
| `method()` | Return `request.method` | Override HTTP method |
| `modelAPI()` | Throw error (must override) | Provide API-specific request/response handler |
| `extractUsage()` | Parse JSON response and call `genai-prices` | Custom usage extraction logic |
| `responseHeaders()` | Clone response headers | Filter or modify response headers |
| `injectCost()` | Inject cost into `usage.pydantic_ai_gateway` | Custom cost injection location |
| `otelAttributes()` | Call `modelAPI.extractOtelAttributes()` | Custom OpenTelemetry attributes |
| `isStreaming()` | Check content-type and request body | Custom streaming detection |
| `parseSSE()` | Parse Server-Sent Events | Custom streaming format |
| `parseAmazonEventStream()` | Parse AWS EventStream format | Custom streaming format |
| `inferResponseModel()` | Return `null` | Infer model from URL when not in response |
| `apiFlavor()` | Return `undefined` | Specify API variant (e.g., "anthropic-vertex") |
| `usageProvider()` | Call `findProvider()` with providerId | Custom provider for cost calculation |
| `isWhitelistedEndpoint()` | Return `false` | Skip cost tracking for specific endpoints |

**Sources:** [gateway/src/providers/default.ts:171-173](), [gateway/src/providers/default.ts:183-190](), [gateway/src/providers/default.ts:197-201](), [gateway/src/providers/default.ts:203-220](), [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:257-259](), [gateway/src/providers/default.ts:261-263](), [gateway/src/providers/default.ts:265-272](), [gateway/src/providers/default.ts:552-558](), [gateway/src/providers/default.ts:495-518](), [gateway/src/providers/default.ts:520-550](), [gateway/src/providers/default.ts:159-161](), [gateway/src/providers/default.ts:175-177](), [gateway/src/providers/default.ts:560-562](), [gateway/src/providers/default.ts:564-567]()

---

## Request Lifecycle

### Complete Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "gatewayFetch"
    participant Middleware as "Middleware Chain"
    participant Proxy as "DefaultProviderProxy"
    participant Provider as "AI Provider API"
    participant GenAI as "@pydantic/genai-prices"
    participant DB as "LimitDb"
    participant OTel as "OtelSpan"
    
    Client->>Gateway: "POST /openai/chat/completions"
    Gateway->>Proxy: "new DefaultProviderProxy()"
    Gateway->>Proxy: "dispatch()"
    Proxy->>Middleware: "Apply middleware chain"
    Middleware->>Proxy: "dispatchInner()"
    
    Proxy->>Proxy: "check()"
    Note over Proxy: "Validate model support"
    
    Proxy->>Proxy: "prepRequest()"
    Note over Proxy: "Parse JSON, extract model"
    
    Proxy->>Proxy: "requestHeaders()"
    Note over Proxy: "Set Authorization header"
    
    Proxy->>Proxy: "url()"
    Note over Proxy: "Construct provider URL"
    
    Proxy->>GenAI: "calcPrice(0, 0, model)"
    Note over Proxy: "Validate model pricing exists"
    
    Proxy->>Provider: "fetch(url, { method, headers, body })"
    Provider-->>Proxy: "Response"
    
    alt "Streaming Response"
        Proxy->>Proxy: "dispatchStreaming()"
        Proxy->>Proxy: "parseSSE() or parseAmazonEventStream()"
        Proxy->>Client: "Return streaming response"
        Proxy->>Proxy: "processChunks() [async]"
        Proxy->>GenAI: "extractUsage()"
        Proxy->>GenAI: "calcPrice(usage, model)"
        Proxy->>DB: "Record spend"
        Proxy->>OTel: "end(span)"
    else "Non-Streaming Response"
        Proxy->>Proxy: "extractUsage(response)"
        Proxy->>GenAI: "extractUsage(provider, body)"
        Proxy->>GenAI: "calcPrice(usage, model)"
        Proxy->>Proxy: "injectCost(body, cost)"
        Proxy->>Proxy: "otelAttributes()"
        Proxy->>OTel: "end(span)"
        Proxy->>Client: "Return response + cost"
        Proxy->>DB: "Record spend [async]"
    end
```

**Sources:** [gateway/src/providers/default.ts:274-403](), [gateway/src/providers/default.ts:405-466]()

### Request Preparation

The `prepRequest()` method parses the incoming request body and extracts the model name:

```mermaid
graph TB
    start["prepRequest()"]
    readText["request.text()"]
    parseJSON["JSON.parse(text)"]
    extractModel["Extract 'model' field"]
    validateModel{"model is string?"}
    returnSuccess["Return { requestBodyText, requestBodyData, requestModel }"]
    returnError["Return { error: 'invalid request JSON' }"]
    returnModelError["Return { error: 'model should be a string' }"]
    
    start --> readText
    readText --> parseJSON
    parseJSON -->|"Success"| extractModel
    parseJSON -->|"Parse Error"| returnError
    extractModel --> validateModel
    validateModel -->|"Yes or undefined"| returnSuccess
    validateModel -->|"No"| returnModelError
    
    style start fill:#e1f5ff
    style returnSuccess fill:#e8f5e9
    style returnError fill:#ffe1e1
    style returnModelError fill:#ffe1e1
```

**Sources:** [gateway/src/providers/default.ts:203-220]()

### Response Processing

For non-streaming responses, the `extractUsage()` method handles cost calculation:

```mermaid
graph TB
    start["extractUsage(response)"]
    readText["response.text()"]
    parseJSON["JSON.parse(text)"]
    getProvider["usageProvider()"]
    extractUsageLib["@pydantic/genai-prices.extractUsage()"]
    inferModel{"responseModel exists?"}
    inferFromURL["inferResponseModel()"]
    calcPrice["@pydantic/genai-prices.calcPrice()"]
    checkPrice{"price calculated?"}
    returnSuccess["Return { responseBody, responseModel, usage, cost }"]
    returnError["Return { error: 'unable to extract usage' }"]
    
    start --> readText
    readText --> parseJSON
    parseJSON --> getProvider
    getProvider --> extractUsageLib
    extractUsageLib --> inferModel
    inferModel -->|"No"| inferFromURL
    inferModel -->|"Yes"| calcPrice
    inferFromURL --> calcPrice
    calcPrice --> checkPrice
    checkPrice -->|"Yes"| returnSuccess
    checkPrice -->|"No"| returnError
    
    style start fill:#e1f5ff
    style returnSuccess fill:#e8f5e9
    style returnError fill:#ffe1e1
```

**Sources:** [gateway/src/providers/default.ts:227-255]()

### Cost Injection

When `providerProxy.injectCost` is `true`, the calculated cost is injected into the response:

```mermaid
graph LR
    responseBody["Response Body"]
    usageField["usage field"]
    inject["Add pydantic_ai_gateway"]
    costEstimate["{ cost_estimate: 0.1234 }"]
    
    responseBody --> usageField
    usageField --> inject
    inject --> costEstimate
    
    style responseBody fill:#e1f5ff
    style costEstimate fill:#e8f5e9
```

Example response structure after cost injection:
```json
{
  "id": "chatcmpl-123",
  "model": "gpt-4",
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30,
    "pydantic_ai_gateway": {
      "cost_estimate": 0.0015
    }
  }
}
```

**Sources:** [gateway/src/providers/default.ts:265-272]()

---

## Streaming Support

The Provider System supports two streaming formats: Server-Sent Events (SSE) and Amazon EventStream.

### Streaming Detection

Streaming is detected by checking response headers or request body:

```mermaid
graph LR
    isStreaming{"isStreaming()"}
    checkSSE["content-type == 'text/event-stream'"]
    checkEventStream["content-type == 'application/vnd.amazon.eventstream'"]
    checkRequestBody["request.stream == true"]
    result["Boolean result"]
    
    isStreaming --> checkSSE
    isStreaming --> checkEventStream
    isStreaming --> checkRequestBody
    checkSSE --> result
    checkEventStream --> result
    checkRequestBody --> result
    
    style isStreaming fill:#e1f5ff
    style result fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:552-558]()

### Streaming Architecture

```mermaid
graph TB
    subgraph "Provider Response"
        responseBody["response.body"]
        tee["body.tee()"]
        stream1["Response Stream"]
        stream2["Processing Stream"]
    end
    
    subgraph "Client Flow"
        returnStream["Return to client immediately"]
        clientConsume["Client consumes stream"]
    end
    
    subgraph "Processing Flow (Async)"
        parseFormat{"Streaming format?"}
        parseSSE["parseSSE()"]
        parseEventStream["parseAmazonEventStream()"]
        processChunks["processChunks()"]
        extractUsage["Extract usage from chunks"]
        calcCost["Calculate cost"]
        recordSpend["Record spend to DB"]
        emitSpan["Emit OTel span"]
    end
    
    responseBody --> tee
    tee --> stream1
    tee --> stream2
    
    stream1 --> returnStream
    returnStream --> clientConsume
    
    stream2 --> parseFormat
    parseFormat -->|"SSE"| parseSSE
    parseFormat -->|"EventStream"| parseEventStream
    parseSSE --> processChunks
    parseEventStream --> processChunks
    processChunks --> extractUsage
    extractUsage --> calcCost
    calcCost --> recordSpend
    recordSpend --> emitSpan
    
    style responseBody fill:#e1f5ff
    style returnStream fill:#e8f5e9
    style emitSpan fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:424-433]()

### Server-Sent Events (SSE) Parsing

The `parseSSE()` method parses SSE format using the `eventsource-parser` library:

```mermaid
graph TB
    start["parseSSE(stream)"]
    createParser["createParser({ onEvent })"]
    loopChunks["for await (chunk of stream)"]
    decode["TextDecoder.decode(chunk)"]
    feed["parser.feed(decoded)"]
    parseEvent["onEvent callback"]
    checkDone{"event.data == '[DONE]'?"}
    parseJSON["JSON.parse(event.data)"]
    pushEvent["events.push(parsed)"]
    yieldEvent["yield event"]
    
    start --> createParser
    createParser --> loopChunks
    loopChunks --> decode
    decode --> feed
    feed --> parseEvent
    parseEvent --> checkDone
    checkDone -->|"No"| parseJSON
    checkDone -->|"Yes"| loopChunks
    parseJSON --> pushEvent
    pushEvent --> yieldEvent
    yieldEvent --> loopChunks
    
    style start fill:#e1f5ff
    style yieldEvent fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:495-518]()

### Amazon EventStream Parsing

The `parseAmazonEventStream()` method handles AWS EventStream format with length-prefixed messages:

```mermaid
graph TB
    start["parseAmazonEventStream(stream)"]
    createCodec["EventStreamCodec"]
    buffer["buffer = Uint8Array(0)"]
    loopChunks["for await (chunk of stream)"]
    appendBuffer["Append chunk to buffer"]
    checkLength{"buffer.length >= 4?"}
    readLength["Read 4-byte message length"]
    checkComplete{"buffer.length >= messageLength?"}
    decode["codec.decode(message)"]
    parseJSON["JSON.parse(body)"]
    yieldEvent["yield event"]
    advanceBuffer["buffer = buffer.subarray(messageLength)"]
    
    start --> createCodec
    createCodec --> buffer
    buffer --> loopChunks
    loopChunks --> appendBuffer
    appendBuffer --> checkLength
    checkLength -->|"Yes"| readLength
    checkLength -->|"No"| loopChunks
    readLength --> checkComplete
    checkComplete -->|"Yes"| decode
    checkComplete -->|"No"| loopChunks
    decode --> parseJSON
    parseJSON --> yieldEvent
    yieldEvent --> advanceBuffer
    advanceBuffer --> checkLength
    
    style start fill:#e1f5ff
    style yieldEvent fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:520-550]()

### Stream Processing

The `processChunks()` method accumulates usage data from streaming events:

```mermaid
graph TB
    start["processChunks(modelAPI, events)"]
    processRequest["modelAPI.processRequest(requestBody)"]
    loop["for await (chunk of events)"]
    processChunk["modelAPI.processChunk(chunk)"]
    extractUsage["modelAPI.extractedResponse.usage"]
    extractModel["modelAPI.extractedResponse.responseModel"]
    calcPrice["calcPrice(usage, model)"]
    checkPrice{"price calculated?"}
    returnCost["Return { cost }"]
    returnError["Return { error, disableKey }"]
    
    start --> processRequest
    processRequest --> loop
    loop --> processChunk
    processChunk --> loop
    loop -->|"Complete"| extractUsage
    extractUsage --> extractModel
    extractModel --> calcPrice
    calcPrice --> checkPrice
    checkPrice -->|"Yes"| returnCost
    checkPrice -->|"No"| returnError
    
    style start fill:#e1f5ff
    style returnCost fill:#e8f5e9
    style returnError fill:#ffe1e1
```

**Sources:** [gateway/src/providers/default.ts:468-493]()

---

## Middleware System

Middleware allows custom behavior to be injected into the request lifecycle without modifying provider implementations.

### Middleware Interface

```typescript
interface Middleware {
  dispatch(next: Next): Next
}

type Next = (proxy: DefaultProviderProxy) => Promise<
  | ProxyStreamingSuccess
  | ProxySuccess
  | ProxyInvalidRequest
  | ProxyUnexpectedResponse
  | ProxyWhitelistedEndpoint
  | ProxyRequestModelNotFound
>
```

**Sources:** [gateway/src/providers/default.ts:81-94]()

### Middleware Chain Execution

```mermaid
graph LR
    dispatch["dispatch()"]
    middleware1["Middleware 1"]
    middleware2["Middleware 2"]
    middlewareN["Middleware N"]
    dispatchInner["dispatchInner()"]
    
    dispatch --> middleware1
    middleware1 -->|"next(proxy)"| middleware2
    middleware2 -->|"next(proxy)"| middlewareN
    middlewareN -->|"next(proxy)"| dispatchInner
    
    style dispatch fill:#e1f5ff
    style dispatchInner fill:#fff4e1
```

The middleware chain is built using `reduceRight()`, executing from last to first:

```typescript
const layers = this.middlewares.reduceRight(
  (next, middleware) => middleware.dispatch(next),
  (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
)
return await layers(this)
```

**Sources:** [gateway/src/providers/default.ts:282-287]()

---

## Integration with External Systems

### GenAI Prices Integration

The Provider System integrates with `@pydantic/genai-prices` for cost calculation:

```mermaid
graph TB
    subgraph "Provider System"
        usageProvider["usageProvider()"]
        extractUsage["extractUsage()"]
        calcCost["calcPrice()"]
    end
    
    subgraph "@pydantic/genai-prices"
        findProvider["findProvider({ providerId })"]
        extractUsageLib["extractUsage(provider, body, apiFlavor)"]
        calcPriceLib["calcPrice(usage, model, { provider })"]
        priceData[("Pricing Data")]
    end
    
    usageProvider --> findProvider
    findProvider --> extractUsage
    extractUsage --> extractUsageLib
    extractUsageLib --> calcCost
    calcCost --> calcPriceLib
    calcPriceLib --> priceData
    
    style usageProvider fill:#e1f5ff
    style priceData fill:#e8f5e9
```

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `findProvider()` | Locate provider definition | `{ providerId: string }` | `UsageProvider` or `undefined` |
| `extractUsage()` | Extract token usage from response | `provider, body, apiFlavor` | `{ model: string, usage: Usage }` |
| `calcPrice()` | Calculate cost from usage | `usage, model, { provider }` | `{ total_price: number }` or `undefined` |

**Sources:** [gateway/src/providers/default.ts:1-7](), [gateway/src/providers/default.ts:175-177](), [gateway/src/providers/default.ts:227-255]()

### OpenTelemetry Integration

The Provider System creates detailed spans with GenAI semantic conventions:

```mermaid
graph TB
    start["dispatchInner() or dispatchStreaming()"]
    success["Successful response"]
    extractAttrs["otelAttributes(requestBody, responseBody)"]
    modelAPI["modelAPI.extractOtelAttributes()"]
    requestAttrs["attributesFromRequest(request)"]
    responseAttrs["attributesFromResponse(response)"]
    endSpan["otelSpan.end(name, attributes, options)"]
    
    start --> success
    success --> extractAttrs
    extractAttrs --> modelAPI
    success --> requestAttrs
    success --> responseAttrs
    modelAPI --> endSpan
    requestAttrs --> endSpan
    responseAttrs --> endSpan
    
    style start fill:#e1f5ff
    style endSpan fill:#e8f5e9
```

**Sources:** [gateway/src/providers/default.ts:390-402](), [gateway/src/providers/default.ts:444-453](), [gateway/src/providers/default.ts:564-567]()

### Database Integration

Provider results are recorded to the database asynchronously:

```mermaid
graph LR
    success["Successful response"]
    recordSpend["Record spend to LimitDb"]
    runAfter["ctx.waitUntil()"]
    continue["Return response to client"]
    
    success --> recordSpend
    recordSpend --> runAfter
    success --> continue
    
    style success fill:#e1f5ff
    style continue fill:#e8f5e9
```

The `runAfter()` utility method uses `ctx.waitUntil()` to ensure database operations complete even after the response is sent:

```typescript
runAfter(name: string, promise: Promise<unknown>) {
  runAfter(this.ctx, name, promise)
}
```

**Sources:** [gateway/src/providers/default.ts:143-145](), [gateway/src/providers/default.ts:439]()

---

## Provider Response Types

The Provider System defines several response types to handle different scenarios:

### Response Type Hierarchy

```mermaid
graph TB
    DispatchResult["Dispatch Result"]
    Success["ProxySuccess"]
    Streaming["ProxyStreamingSuccess"]
    Invalid["ProxyInvalidRequest"]
    Unexpected["ProxyUnexpectedResponse"]
    Whitelisted["ProxyWhitelistedEndpoint"]
    ModelNotFound["ProxyRequestModelNotFound"]
    
    DispatchResult --> Success
    DispatchResult --> Streaming
    DispatchResult --> Invalid
    DispatchResult --> Unexpected
    DispatchResult --> Whitelisted
    DispatchResult --> ModelNotFound
    
    style DispatchResult fill:#e1f5ff
    style Success fill:#e8f5e9
    style Streaming fill:#e8f5e9
    style Invalid fill:#ffe1e1
    style Unexpected fill:#fff4e1
```

### Response Type Details

| Type | Fields | When Used |
|------|--------|-----------|
| `ProxySuccess` | `requestModel`, `requestBody`, `successStatus`, `responseHeaders`, `responseBody`, `responseModel`, `otelAttributes`, `usage`, `cost` | Successful non-streaming response with cost calculated |
| `ProxyStreamingSuccess` | `requestModel`, `requestBody`, `successStatus`, `responseHeaders`, `responseStream`, `otelAttributes`, `onStreamComplete` | Successful streaming response, cost calculated async |
| `ProxyWhitelistedEndpoint` | `response` | Endpoint that bypasses cost tracking (e.g., embeddings, models list) |
| `ProxyInvalidRequest` | `error`, `disableKey`, `requestModel` | Request validation failed or response parsing failed |
| `ProxyRequestModelNotFound` | `modelNotFound: true`, `requestModel` | Model pricing not found in genai-prices |
| `ProxyUnexpectedResponse` | `requestModel`, `requestBody`, `unexpectedStatus`, `responseHeaders`, `responseBody` | Non-2xx HTTP status from provider |

**Sources:** [gateway/src/providers/default.ts:20-65]()

---

## Error Handling and Key Disabling

The Provider System implements a safety mechanism to disable API keys when errors indicate potential unbilled usage.

### Key Disabling Logic

```mermaid
graph TB
    error{"Error Type"}
    checkDisableKey{"providerProxy.disableKey?"}
    invalidRequest["ProxyInvalidRequest"]
    disableTrue["disableKey = true"]
    disableFalse["disableKey = false"]
    disableDefault["disableKey = true (default)"]
    
    error --> invalidRequest
    invalidRequest --> checkDisableKey
    checkDisableKey -->|"true"| disableTrue
    checkDisableKey -->|"false"| disableFalse
    checkDisableKey -->|"undefined"| disableDefault
    
    style error fill:#e1f5ff
    style disableTrue fill:#ffe1e1
    style disableFalse fill:#e8f5e9
```

Key disabling is triggered when:
1. Response parsing fails (`extractUsage()` returns error)
2. Provider configuration sets `disableKey: true` (default)
3. The error suggests potential unbilled usage

Example scenarios:
- Unable to parse usage from response → disable key
- Unable to calculate cost → disable key
- HTTP 401 (auth error) → disable key
- HTTP 429 (rate limit) → do NOT disable key (retryable)

**Sources:** [gateway/src/providers/default.ts:155-157](), [gateway/src/providers/default.ts:378-381]()

---

## Constructor and Initialization

### ProviderOptions

The `DefaultProviderProxy` constructor accepts a `ProviderOptions` object:

```typescript
interface ProviderOptions {
  request: Request
  gatewayOptions: GatewayOptions
  apiKeyInfo: ApiKeyInfo
  providerProxy: ProviderProxy
  restOfPath: string
  ctx: ExecutionContext
  middlewares?: Middleware[]
  otelSpan: OtelSpan
}
```

| Field | Purpose |
|-------|---------|
| `request` | Original HTTP request from client |
| `gatewayOptions` | Gateway configuration (subFetch, githubSha, etc.) |
| `apiKeyInfo` | Authenticated API key information with spending limits |
| `providerProxy` | Provider configuration (baseUrl, credentials, injectCost, etc.) |
| `restOfPath` | URL path after provider prefix (e.g., `chat/completions`) |
| `ctx` | Cloudflare Workers execution context for waitUntil |
| `middlewares` | Optional middleware chain |
| `otelSpan` | OpenTelemetry span for tracing |

**Sources:** [gateway/src/providers/default.ts:96-105](), [gateway/src/providers/default.ts:126-135]()

---

## Utility Methods

### Safe Function Wrapper

The `safe()` utility wraps functions to catch and log errors without throwing:

```mermaid
graph LR
    fn["Function"]
    safe["safe(fn)"]
    try["try { fn(...args) }"]
    catch["catch { logfire.reportError() }"]
    returnUndefined["return undefined"]
    
    fn --> safe
    safe --> try
    try --> catch
    catch --> returnUndefined
    
    style fn fill:#e1f5ff
    style returnUndefined fill:#fff4e1
```

Used for non-critical operations like OTel attribute extraction:

```typescript
const otelAttributes = safe(this.otelAttributes.bind(this))(requestBodyData, responseBody)
```

**Sources:** [gateway/src/providers/default.ts:574-586](), [gateway/src/providers/default.ts:390]()

### User Agent Construction

The `userAgent()` method adds gateway information to requests:

```typescript
protected userAgent(): string {
  const userAgent = this.request.headers.get('user-agent')
  return `${String(userAgent)} via Pydantic AI Gateway ${this.options.githubSha.substring(0, 7)}, contact engineering@pydantic.dev`
}
```

Example: `python-httpx/0.27.0 via Pydantic AI Gateway abc1234, contact engineering@pydantic.dev`

**Sources:** [gateway/src/providers/default.ts:192-195]()

---

## Summary

The Provider System is a sophisticated abstraction layer that:

1. **Unifies Multiple Providers**: Single interface for OpenAI, Anthropic, Google, Groq, and Bedrock
2. **Template Method Pattern**: Base class defines lifecycle, subclasses customize behavior
3. **Cost Tracking**: Integrates with `@pydantic/genai-prices` for accurate usage extraction
4. **Streaming Support**: Handles both SSE and Amazon EventStream formats
5. **Middleware Extensibility**: Chain custom behavior without modifying providers
6. **Observability**: Comprehensive OpenTelemetry spans with GenAI conventions
7. **Safety**: Disables keys when cost cannot be calculated to prevent unbilled usage
8. **Async Processing**: Uses `ctx.waitUntil()` for non-blocking database operations

The system's architecture allows easy addition of new providers by extending `DefaultProviderProxy` and overriding specific template methods as needed.

**Sources:** [gateway/src/providers/default.ts:1-587](), [gateway/src/types.ts:59-81]()

---

# Page: DefaultProviderProxy

# DefaultProviderProxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)

</details>



`DefaultProviderProxy` is the abstract base class that implements the core request lifecycle for proxying AI provider API calls. It provides a template method pattern where subclasses override specific methods to handle provider-specific authentication, URL construction, and response parsing.

For information about specific provider implementations, see [Provider Integrations](#6). For guidance on creating custom providers, see [Creating Custom Providers](#5.2).

**Sources:** [gateway/src/providers/default.ts:107-587]()

## Overview

The `DefaultProviderProxy` class orchestrates the entire request/response lifecycle for AI provider proxying. It handles:

- Request preparation and validation
- Authentication header injection
- Provider API dispatching
- Response processing (both streaming and non-streaming)
- Usage extraction and cost calculation
- OpenTelemetry span creation
- Middleware chain execution

```mermaid
graph TB
    subgraph "DefaultProviderProxy Lifecycle"
        Dispatch["dispatch()"]
        Middleware["Middleware Chain"]
        DispatchInner["dispatchInner()"]
        
        subgraph "Request Phase"
            Check["check()"]
            PrepRequest["prepRequest()"]
            URL["url()"]
            RequestHeaders["requestHeaders()"]
            Fetch["fetch()"]
        end
        
        subgraph "Response Phase - Non-Streaming"
            ExtractUsage["extractUsage()"]
            CalcPrice["calcPrice()"]
            InjectCost["injectCost()"]
            OtelAttributes["otelAttributes()"]
        end
        
        subgraph "Response Phase - Streaming"
            DispatchStreaming["dispatchStreaming()"]
            ParseSSE["parseSSE()"]
            ParseAmazon["parseAmazonEventStream()"]
            ProcessChunks["processChunks()"]
        end
    end
    
    Dispatch --> Middleware
    Middleware --> DispatchInner
    DispatchInner --> Check
    Check --> PrepRequest
    PrepRequest --> URL
    URL --> RequestHeaders
    RequestHeaders --> Fetch
    
    Fetch -->|"isStreaming=false"| ExtractUsage
    ExtractUsage --> CalcPrice
    CalcPrice --> InjectCost
    InjectCost --> OtelAttributes
    
    Fetch -->|"isStreaming=true"| DispatchStreaming
    DispatchStreaming --> ParseSSE
    DispatchStreaming --> ParseAmazon
    ParseSSE --> ProcessChunks
    ParseAmazon --> ProcessChunks
    ProcessChunks --> CalcPrice
```

**Sources:** [gateway/src/providers/default.ts:274-287](), [gateway/src/providers/default.ts:289-403]()

## Class Structure

### Constructor and Properties

The `DefaultProviderProxy` constructor accepts a `ProviderOptions` object containing all necessary context for request processing:

| Property | Type | Description |
|----------|------|-------------|
| `request` | `Request` | The incoming HTTP request |
| `options` | `GatewayOptions` | Gateway-wide configuration |
| `ctx` | `ExecutionContext` | Cloudflare Workers execution context |
| `apiKeyInfo` | `ApiKeyInfo` | Authenticated API key information |
| `providerProxy` | `ProviderProxy` | Provider-specific configuration |
| `restOfPath` | `string` | Path after the provider prefix |
| `middlewares` | `Middleware[]` | Optional middleware chain |
| `otelSpan` | `OtelSpan` | OpenTelemetry span for tracing |

**Sources:** [gateway/src/providers/default.ts:96-105](), [gateway/src/providers/default.ts:126-135]()

### Protected Properties

The base class maintains several protected properties that subclasses can access and modify:

```typescript
protected providerProxy: ProviderProxy
protected restOfPath: string
protected defaultBaseUrl: string | null = null
protected usageField: string | null = 'usage'
protected middlewares: Middleware[]
protected otelSpan: OtelSpan
protected requestModel: string | null = null
protected usage: Usage | null = null
protected responseModel: string | null = null
cost: number | undefined = undefined
```

**Sources:** [gateway/src/providers/default.ts:111-122]()

## Response Types

`DefaultProviderProxy` uses a discriminated union type system to represent different outcomes of request processing:

```mermaid
graph TB
    DispatchResult["dispatch() Return Type"]
    
    ProxySuccess["ProxySuccess<br/>successStatus, responseBody,<br/>usage, cost, otelAttributes"]
    ProxyStreamingSuccess["ProxyStreamingSuccess<br/>responseStream,<br/>onStreamComplete Promise"]
    ProxyInvalidRequest["ProxyInvalidRequest<br/>error, disableKey"]
    ProxyUnexpectedResponse["ProxyUnexpectedResponse<br/>unexpectedStatus,<br/>responseBody"]
    ProxyWhitelistedEndpoint["ProxyWhitelistedEndpoint<br/>response (pass-through)"]
    ProxyModelNotFound["ProxyRequestModelNotFound<br/>modelNotFound"]
    
    DispatchResult --> ProxySuccess
    DispatchResult --> ProxyStreamingSuccess
    DispatchResult --> ProxyInvalidRequest
    DispatchResult --> ProxyUnexpectedResponse
    DispatchResult --> ProxyWhitelistedEndpoint
    DispatchResult --> ProxyModelNotFound
```

### ProxySuccess

Represents a successful non-streaming response with complete usage and cost information:

| Field | Type | Description |
|-------|------|-------------|
| `requestModel` | `string?` | Model specified in request |
| `requestBody` | `string` | Original request body |
| `successStatus` | `number` | HTTP status code (200, etc.) |
| `responseHeaders` | `Headers` | Response headers to return |
| `responseBody` | `string` | JSON-stringified response |
| `responseModel` | `string` | Actual model used by provider |
| `otelAttributes` | `GenAIAttributes?` | OpenTelemetry attributes |
| `usage` | `Usage` | Token usage (input/output/cache) |
| `cost` | `number` | Calculated cost in USD |

**Sources:** [gateway/src/providers/default.ts:20-30](), [gateway/src/providers/default.ts:392-402]()

### ProxyStreamingSuccess

Represents a successful streaming response where usage/cost are calculated asynchronously:

| Field | Type | Description |
|-------|------|-------------|
| `requestModel` | `string?` | Model specified in request |
| `requestBody` | `string` | Original request body |
| `successStatus` | `number` | HTTP status code |
| `responseHeaders` | `Headers` | Response headers to return |
| `responseStream` | `ReadableStream` | Stream to pipe to client |
| `otelAttributes` | `GenAIAttributes?` | OpenTelemetry attributes |
| `onStreamComplete` | `Promise<{cost?} \| {error, disableKey}>` | Resolves when stream processing completes |

**Sources:** [gateway/src/providers/default.ts:36-44](), [gateway/src/providers/default.ts:458-466]()

### ProxyInvalidRequest

Represents a request that cannot be processed, with an optional flag to disable the API key:

| Field | Type | Description |
|-------|------|-------------|
| `error` | `string` | Human-readable error message |
| `disableKey` | `boolean?` | If true, key should be disabled to prevent unmeasured costs |
| `requestModel` | `string?` | Model if it could be extracted |

**Sources:** [gateway/src/providers/default.ts:46-51]()

### ProxyUnexpectedResponse

Represents a provider response with an unexpected status code (non-2xx):

| Field | Type | Description |
|-------|------|-------------|
| `requestModel` | `string?` | Model specified in request |
| `requestBody` | `string` | Original request body |
| `unexpectedStatus` | `number` | HTTP status code from provider |
| `responseHeaders` | `Headers` | Headers from provider |
| `responseBody` | `string` | Response body from provider |

**Sources:** [gateway/src/providers/default.ts:58-64](), [gateway/src/providers/default.ts:364-370]()

## Template Methods

The `DefaultProviderProxy` implements a template method pattern where subclasses override specific methods to customize behavior. These methods are called in a specific order during request processing.

### check()

Validates that the request can be processed. Called first in the dispatch chain.

```typescript
protected check(): ProxyInvalidRequest | undefined
```

Returns `ProxyInvalidRequest` if validation fails, `undefined` if validation passes. Subclasses override this to check provider-specific requirements.

**Sources:** [gateway/src/providers/default.ts:171-173](), [gateway/src/providers/default.ts:297-300]()

### prepRequest()

Parses and validates the request body. Extracts the JSON request and the `model` field:

```typescript
protected async prepRequest(): Promise<Prepare | ProxyInvalidRequest>
```

Returns `Prepare` with `requestBodyText`, `requestBodyData`, and `requestModel`, or `ProxyInvalidRequest` on parse errors.

**Sources:** [gateway/src/providers/default.ts:203-220](), [gateway/src/providers/default.ts:312-316]()

### url()

Constructs the target provider API URL. Combines `baseUrl` from configuration with `restOfPath`:

```typescript
protected url(): ProxyInvalidRequest | string
```

Returns the complete URL string or `ProxyInvalidRequest` if `baseUrl` is missing for custom providers.

**Sources:** [gateway/src/providers/default.ts:183-190](), [gateway/src/providers/default.ts:318-322]()

### requestHeaders()

Modifies request headers before forwarding to the provider. The default implementation sets the `Authorization` header:

```typescript
protected async requestHeaders(headers: Headers): Promise<ProxyInvalidRequest | null>
```

Subclasses override this for custom authentication schemes (e.g., OAuth2, AWS signing).

**Sources:** [gateway/src/providers/default.ts:198-201](), [gateway/src/providers/default.ts:307-310]()

### extractUsage()

Extracts token usage and calculates cost from a non-streaming response:

```typescript
protected async extractUsage(response: Response): Promise<ProcessResponse | ProxyInvalidRequest>
```

This method:
1. Parses the response body JSON
2. Calls `extractUsage()` from `@pydantic/genai-prices`
3. Infers `responseModel` if not in response body
4. Calls `calcPrice()` to compute cost

Returns `ProcessResponse` with `responseBody`, `responseModel`, `usage`, and `cost`, or `ProxyInvalidRequest` on failure.

**Sources:** [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:378-382]()

### responseHeaders()

Modifies response headers before returning to the client. The default implementation returns a copy:

```typescript
protected responseHeaders(headers: Headers): Headers
```

Subclasses override this to filter or transform headers (e.g., removing provider-specific headers).

**Sources:** [gateway/src/providers/default.ts:261-263](), [gateway/src/providers/default.ts:348]()

### otelAttributes()

Extracts OpenTelemetry GenAI semantic convention attributes from request and response bodies:

```typescript
protected otelAttributes(requestBody: JsonData, responseBody: JsonData): GenAIAttributes
```

Uses the `modelAPI()` instance to extract standardized attributes like `gen_ai.request.model`, `gen_ai.usage.input_tokens`, etc.

**Sources:** [gateway/src/providers/default.ts:564-567](), [gateway/src/providers/default.ts:390]()

### Helper Methods for Subclasses

```mermaid
graph LR
    subgraph "Provider Identity"
        ProviderId["providerId()"]
        ProviderIsBuiltin["providerIsBuiltin()"]
        DisableKey["disableKey()"]
    end
    
    subgraph "Configuration"
        ApiFlavor["apiFlavor()"]
        ModelAPI["modelAPI()"]
        UsageProvider["usageProvider()"]
    end
    
    subgraph "Response Processing"
        InferResponseModel["inferResponseModel()"]
        IsStreaming["isStreaming()"]
        IsWhitelistedEndpoint["isWhitelistedEndpoint()"]
        InjectCost["injectCost()"]
    end
    
    subgraph "HTTP"
        Method["method()"]
        UserAgent["userAgent()"]
        Fetch["fetch()"]
    end
```

| Method | Return Type | Description |
|--------|-------------|-------------|
| `providerId()` | `string` | Returns the provider ID from configuration |
| `providerIsBuiltin()` | `boolean` | Whether this is a built-in provider |
| `disableKey()` | `boolean` | Whether to disable key on cost calculation failure |
| `apiFlavor()` | `string?` | Provider-specific API variant identifier |
| `modelAPI()` | `ModelAPI` | Returns the ModelAPI instance for request/response parsing |
| `usageProvider()` | `UsageProvider?` | Returns the provider definition for price calculation |
| `inferResponseModel()` | `string?` | Infers model from URL when not in response |
| `isStreaming()` | `boolean` | Checks if response is streaming (SSE or EventStream) |
| `isWhitelistedEndpoint()` | `boolean` | Whether endpoint should bypass usage tracking |
| `method()` | `string` | Returns HTTP method from request |
| `userAgent()` | `string` | Constructs User-Agent header with gateway info |
| `fetch()` | `Promise<Response>` | Wraps gateway's `subFetch` for provider requests |

**Sources:** [gateway/src/providers/default.ts:147-225](), [gateway/src/providers/default.ts:552-567]()

## Middleware System

The middleware system allows intercepting and modifying the dispatch process. Middlewares are applied in reverse order using `reduceRight`:

```typescript
export interface Middleware {
  dispatch(next: Next): Next
}

export type Next = (
  proxy: DefaultProviderProxy,
) => Promise<
  | ProxyStreamingSuccess
  | ProxySuccess
  | ProxyInvalidRequest
  | ProxyUnexpectedResponse
  | ProxyWhitelistedEndpoint
  | ProxyRequestModelNotFound
>
```

```mermaid
sequenceDiagram
    participant Client
    participant Dispatch as "dispatch()"
    participant MW1 as "Middleware 1"
    participant MW2 as "Middleware 2"
    participant Inner as "dispatchInner()"
    participant Provider as "AI Provider"
    
    Client->>Dispatch: Call dispatch()
    Dispatch->>MW1: Apply middleware 1
    MW1->>MW2: Call next()
    MW2->>Inner: Call next()
    Inner->>Provider: Forward request
    Provider-->>Inner: Response
    Inner-->>MW2: ProxySuccess
    MW2-->>MW1: Modified result
    MW1-->>Dispatch: Modified result
    Dispatch-->>Client: Final result
```

Middlewares wrap the `dispatchInner()` method, allowing pre-processing, post-processing, or complete replacement of the dispatch logic.

**Sources:** [gateway/src/providers/default.ts:81-94](), [gateway/src/providers/default.ts:274-287]()

## Streaming Support

`DefaultProviderProxy` supports two streaming response formats:

### Server-Sent Events (SSE)

Used by OpenAI, Anthropic, Groq, and most providers. Detected by `content-type: text/event-stream`:

```mermaid
graph LR
    ResponseBody["Response Body<br/>(ReadableStream)"]
    Tee["stream.tee()"]
    ToClient["To Client<br/>(unchanged)"]
    Processing["Processing Stream"]
    ParseSSE["parseSSE()"]
    Parser["eventsource-parser<br/>createParser()"]
    Events["Async Iterator<br/>of JsonData"]
    ProcessChunks["processChunks()"]
    ModelAPI["ModelAPI.processChunk()"]
    CalcCost["Calculate Cost"]
    
    ResponseBody --> Tee
    Tee --> ToClient
    Tee --> Processing
    Processing --> ParseSSE
    ParseSSE --> Parser
    Parser --> Events
    Events --> ProcessChunks
    ProcessChunks --> ModelAPI
    ModelAPI --> CalcCost
```

The `parseSSE()` method uses `eventsource-parser` to parse SSE format, handling the `data:` prefix and `[DONE]` sentinel.

**Sources:** [gateway/src/providers/default.ts:495-518](), [gateway/src/providers/default.ts:429-433]()

### Amazon EventStream

Used by AWS Bedrock. Detected by `content-type: application/vnd.amazon.eventstream`:

The `parseAmazonEventStream()` method uses `@smithy/eventstream-codec` to parse binary EventStream format with 4-byte length prefixes.

**Sources:** [gateway/src/providers/default.ts:520-550](), [gateway/src/providers/default.ts:429-433]()

### Streaming Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant DispatchInner as "dispatchInner()"
    participant DispatchStream as "dispatchStreaming()"
    participant Tee as "stream.tee()"
    participant ModelAPI
    participant ProcessChunks as "processChunks()"
    participant OTel as "otelSpan"
    
    Client->>DispatchInner: Request (stream=true)
    DispatchInner->>DispatchStream: Response with body
    DispatchStream->>Tee: Split stream
    Tee-->>Client: responseStream (pipe to client)
    Tee->>ProcessChunks: processingStream
    
    Note over ProcessChunks,ModelAPI: Async processing<br/>(runAfter)
    
    loop For each chunk
        ProcessChunks->>ModelAPI: processChunk(chunk)
    end
    
    ProcessChunks->>ProcessChunks: Calculate cost
    ProcessChunks->>OTel: End span with cost
    ProcessChunks-->>DispatchStream: onStreamComplete resolves
```

The key insight is that the response stream is **tee'd** immediately:
- One branch pipes directly to the client (no buffering)
- The other branch is consumed asynchronously by `processChunks()`

This happens via `runAfter()`, which uses Cloudflare Workers' `ctx.waitUntil()` to keep processing after the response is sent.

**Sources:** [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:468-493]()

## Cost Calculation Integration

`DefaultProviderProxy` integrates with `@pydantic/genai-prices` for token usage and cost calculation:

```mermaid
graph TB
    Response["Provider Response"]
    
    subgraph "Non-Streaming Path"
        ExtractUsage1["extractUsage()<br/>from response"]
        FindProvider1["findProvider()<br/>by providerId"]
        ExtractUsageLib1["extractUsage()<br/>from @pydantic/genai-prices"]
        CalcPrice1["calcPrice()<br/>from @pydantic/genai-prices"]
    end
    
    subgraph "Streaming Path"
        ProcessChunks2["processChunks()"]
        ModelAPI2["ModelAPI.extractedResponse"]
        FindProvider2["usageProvider()"]
        CalcPrice2["calcPrice()"]
    end
    
    Response -->|"Non-streaming"| ExtractUsage1
    ExtractUsage1 --> FindProvider1
    FindProvider1 --> ExtractUsageLib1
    ExtractUsageLib1 --> CalcPrice1
    
    Response -->|"Streaming"| ProcessChunks2
    ProcessChunks2 --> ModelAPI2
    ModelAPI2 --> FindProvider2
    FindProvider2 --> CalcPrice2
    
    CalcPrice1 --> Cost["Cost in USD"]
    CalcPrice2 --> Cost
```

### Usage Type

```typescript
type Usage = {
  input_tokens: number
  output_tokens: number
  cache_creation_input_tokens?: number
  cache_read_input_tokens?: number
}
```

### Cost Injection

If `providerProxy.injectCost` is enabled, the cost is injected into the response body under `usage.pydantic_ai_gateway.cost_estimate`:

```typescript
protected injectCost(responseBody: JsonData, cost: number) {
  if (this.usageField && this.usageField in responseBody) {
    const usage = (responseBody as Record<string, unknown>)[this.usageField]
    if (isMapping(usage)) {
      usage.pydantic_ai_gateway = { cost_estimate: cost }
    }
  }
}
```

The cost is also added as a response header: `pydantic-ai-gateway-price-estimate: {cost}USD`.

**Sources:** [gateway/src/providers/default.ts:1-7](), [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:265-272](), [gateway/src/providers/default.ts:384-388](), [gateway/src/providers/default.ts:476-492]()

## OpenTelemetry Integration

Every request processed by `DefaultProviderProxy` generates an OpenTelemetry span with GenAI semantic conventions:

### Non-Streaming Spans

Created at the end of `dispatchInner()`:

```typescript
this.otelSpan.end(
  `chat ${requestModel ?? 'unknown-model'}`,
  {
    ...attributesFromRequest(this.request),
    ...attributesFromResponse(response),
    'http.request.body.text': requestBodyText,
    'http.response.body.text': responseBody,
    ...otelAttributes,
  },
  { level: 'info' },
)
```

### Streaming Spans

Created when the stream completes in `onStreamComplete`:

```typescript
this.otelSpan.end(
  `chat ${modelAPI.extractedRequest?.requestModel ?? 'streaming'}`,
  {
    ...modelAPI.toGenAiOtelAttributes(),
    ...attributesFromRequest(this.request),
    ...attributesFromResponse(response),
  },
  { level: 'info' },
)
```

### GenAI Attributes

The `otelAttributes()` method delegates to `ModelAPI.extractOtelAttributes()`, which returns attributes following the [OpenTelemetry GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/):

- `gen_ai.request.model`
- `gen_ai.response.model`
- `gen_ai.usage.input_tokens`
- `gen_ai.usage.output_tokens`
- `gen_ai.usage.cache_creation_input_tokens`
- `gen_ai.usage.cache_read_input_tokens`
- `gen_ai.system` (e.g., "openai", "anthropic")

**Sources:** [gateway/src/providers/default.ts:336-344](), [gateway/src/providers/default.ts:353-363](), [gateway/src/providers/default.ts:444-455](), [gateway/src/providers/default.ts:564-567]()

## Error Handling

`DefaultProviderProxy` handles errors at multiple levels:

### Invalid Request Errors

Return `ProxyInvalidRequest` with an error message and optional `disableKey` flag:

```mermaid
graph TD
    Error["Error Detected"]
    
    JSONParse["JSON Parse Error<br/>(prepRequest)"]
    NoURL["Missing baseUrl<br/>(url)"]
    AuthError["Auth Header Error<br/>(requestHeaders)"]
    UsageExtract["Usage Extraction Error<br/>(extractUsage)"]
    ModelNotFound["Model Not Found<br/>(price lookup)"]
    
    Error --> JSONParse
    Error --> NoURL
    Error --> AuthError
    Error --> UsageExtract
    Error --> ModelNotFound
    
    JSONParse --> DisableKey{"disableKey?"}
    UsageExtract --> DisableKey
    ModelNotFound --> DisableKey
    
    DisableKey -->|"Yes"| DisableAPI["Disable API Key<br/>(prevent unmeasured costs)"]
    DisableKey -->|"No"| Return["Return error to client"]
```

The `disableKey` flag is set when:
- Usage cannot be extracted from response
- Cost cannot be calculated for the model
- Request appears to be incurring unmeasured costs

**Sources:** [gateway/src/providers/default.ts:46-51](), [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:379-381]()

### Unexpected Response Errors

Return `ProxyUnexpectedResponse` when the provider returns a non-2xx status:

```typescript
if (!response.ok) {
  const responseBody = await response.text()
  this.otelSpan.end(
    `chat ${requestModel ?? 'unknown-model'}, unexpected response: {http.response.status_code}`,
    {
      ...attributesFromRequest(this.request),
      ...attributesFromResponse(response),
      'http.request.body.text': requestBodyText,
      'http.response.body.text': responseBody,
      'http.response.status_code': response.status,
    },
    { level: 'warn' },
  )
  return {
    requestModel,
    requestBody: requestBodyText,
    unexpectedStatus: response.status,
    responseHeaders,
    responseBody,
  }
}
```

These errors are typically retryable (429, 5xx) and handled by the routing system.

**Sources:** [gateway/src/providers/default.ts:350-371]()

### Safe Error Handling

The `safe()` utility wraps functions to catch and log exceptions:

```typescript
export function safe<Args extends unknown[], T>(fn: Fn<Args, T>): Fn<Args, T> {
  return (...args: Args): T | undefined => {
    try {
      return fn(...args)
    } catch (error) {
      console.warn(`Error in ${fn.name}`, error)
      logfire.reportError(`Error in ${fn.name}`, error as Error, { args })
      return undefined
    }
  }
}
```

Used for non-critical operations like `otelAttributes()` extraction:

```typescript
const otelAttributes = safe(this.otelAttributes.bind(this))(requestBodyData, responseBody)
```

**Sources:** [gateway/src/providers/default.ts:574-586](), [gateway/src/providers/default.ts:390]()

## Utility Functions

### runAfter()

Schedules work to run after the response is sent using `ctx.waitUntil()`:

```typescript
runAfter(name: string, promise: Promise<unknown>) {
  runAfter(this.ctx, name, promise)
}
```

Used for streaming usage extraction and cost calculation that shouldn't block the response.

**Sources:** [gateway/src/providers/default.ts:143-145](), [gateway/src/providers/default.ts:439]()

### isMapping()

Type guard to check if a value is a plain object:

```typescript
export function isMapping(v: unknown): v is Record<string, unknown> {
  return v !== null && !Array.isArray(v) && typeof v === 'object'
}
```

Used when injecting cost into the response body.

**Sources:** [gateway/src/providers/default.ts:570-572](), [gateway/src/providers/default.ts:268]()

## Summary

The `DefaultProviderProxy` class provides a robust, extensible framework for proxying AI provider APIs:

1. **Template Method Pattern**: Subclasses override specific methods (`url()`, `requestHeaders()`, etc.) while the base class orchestrates the request lifecycle
2. **Streaming Support**: Handles both SSE and Amazon EventStream formats with asynchronous cost calculation
3. **Cost Tracking**: Integrates with `@pydantic/genai-prices` for accurate usage and cost calculation
4. **Observability**: Generates comprehensive OpenTelemetry spans with GenAI semantic conventions
5. **Error Handling**: Multiple error types with detailed information and automatic key disabling for cost protection
6. **Middleware System**: Allows extending behavior without modifying the core dispatch logic

All provider implementations in the gateway extend this base class, making it the central abstraction for provider integration.

**Sources:** [gateway/src/providers/default.ts:1-587]()

---

# Page: Creating Custom Providers

# Creating Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/otel/attributes.ts](gateway/src/otel/attributes.ts)
- [gateway/src/providers/anthropic.ts](gateway/src/providers/anthropic.ts)
- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)

</details>



This page provides a comprehensive guide for implementing custom AI provider integrations in the Pydantic AI Gateway. A custom provider extends the `DefaultProviderProxy` base class to handle provider-specific authentication, URL construction, and response processing.

**Scope:** This document covers the template methods available for overriding, their execution order, and patterns for common provider integration scenarios. For details on the base class architecture, see [DefaultProviderProxy](#5.1). For documentation of existing provider implementations, see [Provider Integrations](#6).

---

## Provider Extension Architecture

Custom providers integrate with the gateway by extending `DefaultProviderProxy` and overriding specific template methods. The base class handles the common request lifecycle, while subclasses customize provider-specific behavior.

**Diagram: Provider Class Hierarchy**

```mermaid
classDiagram
    class DefaultProviderProxy {
        <<abstract>>
        +dispatch() Promise
        #dispatchInner() Promise
        #check() ProxyInvalidRequest?
        #prepRequest() Promise
        #requestHeaders(Headers) Promise
        #url() string
        #extractUsage(Response) Promise
        #responseHeaders(Headers) Headers
        #modelAPI() ModelAPI
        #isStreaming() boolean
        #isWhitelistedEndpoint() boolean
        #otelAttributes() GenAIAttributes
    }
    
    class AnthropicProvider {
        #modelAPI() AnthropicAPI
        #requestHeaders(Headers) Promise
        #responseHeaders(Headers) Headers
        #isWhitelistedEndpoint() boolean
    }
    
    class OpenAIProvider {
        #modelAPI() OpenAIAPI
        #url() string
        #check() ProxyInvalidRequest?
    }
    
    class CustomProvider {
        #modelAPI() ModelAPI
        #requestHeaders(Headers) Promise
        #url() string
        ... other overrides
    }
    
    DefaultProviderProxy <|-- AnthropicProvider
    DefaultProviderProxy <|-- OpenAIProvider
    DefaultProviderProxy <|-- CustomProvider
```

**Sources:** [gateway/src/providers/default.ts:107-568](), [gateway/src/providers/anthropic.ts:5-28]()

---

## Method Execution Lifecycle

Understanding the execution order of template methods is essential for implementing custom providers. The `dispatchInner()` method orchestrates the request lifecycle, calling template methods at specific stages.

**Diagram: Request Processing Flow**

```mermaid
sequenceDiagram
    participant Client
    participant dispatch
    participant check
    participant prepRequest
    participant requestHeaders
    participant url
    participant fetch
    participant extractUsage
    participant responseHeaders
    
    Client->>dispatch: dispatch()
    dispatch->>check: check()
    
    alt Invalid Request
        check-->>Client: ProxyInvalidRequest
    else Valid
        dispatch->>prepRequest: prepRequest()
        prepRequest-->>dispatch: requestBodyText, requestBodyData, requestModel
        
        dispatch->>requestHeaders: requestHeaders(Headers)
        requestHeaders-->>dispatch: null or ProxyInvalidRequest
        
        dispatch->>url: url()
        url-->>dispatch: URL string
        
        dispatch->>fetch: fetch(url, init)
        fetch-->>dispatch: Response
        
        alt Success Response
            dispatch->>extractUsage: extractUsage(Response)
            extractUsage-->>dispatch: usage, cost, responseModel
            
            dispatch->>responseHeaders: responseHeaders(Headers)
            responseHeaders-->>dispatch: Modified Headers
            
            dispatch-->>Client: ProxySuccess
        else Error Response
            dispatch-->>Client: ProxyUnexpectedResponse
        end
    end
```

**Sources:** [gateway/src/providers/default.ts:289-403]()

---

## Required vs Optional Methods

The following table categorizes template methods by whether they must be overridden or have default implementations:

| Method | Required | Default Behavior | Common Use Cases |
|--------|----------|------------------|------------------|
| `modelAPI()` | **Yes** | Throws Error | Return provider-specific ModelAPI instance (AnthropicAPI, OpenAIAPI, etc.) |
| `requestHeaders()` | No | Sets `Authorization: Bearer {credentials}` | Custom auth headers (x-api-key, OAuth2 tokens, AWS signing) |
| `url()` | No | `${baseUrl}/${restOfPath}` | Provider-specific URL construction, region handling |
| `check()` | No | Returns undefined (no validation) | Pre-flight validation of request models or parameters |
| `responseHeaders()` | No | Returns headers unchanged | Remove sensitive headers (org IDs, internal metadata) |
| `isWhitelistedEndpoint()` | No | Returns false | Mark non-LLM endpoints that don't need cost tracking |
| `apiFlavor()` | No | Returns undefined | Specify API flavor for multi-API providers (e.g., 'anthropic' for Vertex) |
| `isStreaming()` | No | Checks content-type and request.stream | Custom streaming detection logic |
| `inferResponseModel()` | No | Returns null | Extract model from URL when not in response body |
| `usageProvider()` | No | Calls `findProvider({ providerId })` | Override for custom provider ID mapping |
| `otelAttributes()` | No | Calls `modelAPI().extractOtelAttributes()` | Custom OpenTelemetry attribute extraction |

**Sources:** [gateway/src/providers/default.ts:107-568]()

---

## Implementing Authentication

The `requestHeaders()` method is the primary extension point for provider-specific authentication. The base class provides Bearer token authentication, but most providers require custom implementations.

**Diagram: Authentication Patterns**

```mermaid
graph TB
    subgraph "DefaultProviderProxy"
        Default["requestHeaders()<br/>Bearer Token"]
    end
    
    subgraph "AnthropicProvider"
        Anthropic["requestHeaders()<br/>x-api-key header"]
    end
    
    subgraph "GoogleVertexProvider"
        Google["requestHeaders()<br/>OAuth2 + x-goog-user-project"]
    end
    
    subgraph "BedrockProvider"
        Bedrock["requestHeaders()<br/>AWS SigV4 signing"]
    end
    
    Default -.->|"override"| Anthropic
    Default -.->|"override"| Google
    Default -.->|"override"| Bedrock
```

### Example: Anthropic API Key Authentication

```typescript
// AnthropicProvider overrides requestHeaders to use x-api-key
protected async requestHeaders(headers: Headers): Promise<ProxyInvalidRequest | null> {
  headers.set('x-api-key', this.providerProxy.credentials)
  return null
}
```

The method receives a `Headers` object pre-populated with request headers (minus the gateway's authorization header, which is removed at [gateway/src/providers/default.ts:305]()). It should:

1. Set provider-specific authentication headers
2. Return `null` on success
3. Return `ProxyInvalidRequest` if authentication cannot be performed

**Sources:** [gateway/src/providers/anthropic.ts:18-21](), [gateway/src/providers/default.ts:198-201]()

---

## URL Construction

The `url()` method constructs the final provider endpoint URL. The base implementation combines `baseUrl` from configuration with `restOfPath` from the request.

### Default Implementation

```typescript
protected url(): ProxyInvalidRequest | string {
  const baseUrl = this.providerProxy.baseUrl ?? this.defaultBaseUrl
  if (baseUrl) {
    return `${baseUrl}/${this.restOfPath}`
  } else {
    return { error: "Provider baseUrl is required unless you're using a known provider" }
  }
}
```

### When to Override

Override `url()` when you need to:

- Add query parameters (regions, API versions)
- Transform the path structure
- Handle multiple endpoints based on request type
- Set `this.defaultBaseUrl` for well-known providers

**Example Pattern:**

```typescript
protected url(): ProxyInvalidRequest | string {
  const baseUrl = this.providerProxy.baseUrl ?? 'https://api.provider.com'
  // Add region parameter
  return `${baseUrl}/${this.restOfPath}?region=us-east-1`
}
```

**Sources:** [gateway/src/providers/default.ts:183-190]()

---

## Request Validation

The `check()` method provides early validation before the request is processed. It runs before `prepRequest()` and can reject invalid requests without incurring provider costs.

### Validation Flow

```mermaid
graph LR
    A["check()"] --> B{Valid?}
    B -->|No| C["Return ProxyInvalidRequest"]
    B -->|Yes| D["Continue to prepRequest()"]
```

### Use Cases

1. **Model Support Validation:** Verify the requested model is supported
2. **Feature Compatibility:** Check if requested features (streaming, tools) are available
3. **Parameter Validation:** Validate provider-specific parameters

**Example Pattern:**

```typescript
protected check(): ProxyInvalidRequest | undefined {
  // Parse request to check model
  const model = this.requestModel
  if (model && !this.isSupportedModel(model)) {
    return { 
      error: `Model ${model} is not supported by this provider`,
      requestModel: model
    }
  }
  return undefined
}
```

**Sources:** [gateway/src/providers/default.ts:171-173](), [gateway/src/providers/default.ts:297-300]()

---

## Response Header Filtering

The `responseHeaders()` method allows filtering or modifying response headers before they are returned to the client. This is useful for removing provider-specific metadata.

### Example: Removing Sensitive Headers

```typescript
protected responseHeaders(headers: Headers): Headers {
  const newHeaders = super.responseHeaders(headers)
  // Remove organization ID to prevent leaking internal structure
  newHeaders.delete('anthropic-organization-id')
  return newHeaders
}
```

The method receives the provider's response headers and must return a `Headers` object. Common modifications:

- Remove organization/account identifiers
- Filter internal rate limit headers
- Add gateway-specific headers

**Sources:** [gateway/src/providers/anthropic.ts:23-27](), [gateway/src/providers/default.ts:261-263]()

---

## Cost Calculation and Usage Extraction

Cost calculation integrates with the `@pydantic/genai-prices` library. The base class handles this automatically via `extractUsage()`, which:

1. Parses the JSON response body
2. Calls `extractUsage()` from genai-prices with the appropriate provider
3. Calculates cost using `calcPrice()`
4. Returns `ProcessResponse` with usage and cost

### Provider Identification

The `usageProvider()` method identifies which pricing provider to use:

```typescript
protected usageProvider(): UsageProvider | undefined {
  return findProvider({ providerId: this.providerId() })
}
```

Override this method if your provider ID doesn't match the genai-prices provider ID.

### Model Inference

If the provider doesn't return the model name in the response, override `inferResponseModel()`:

```typescript
protected inferResponseModel(): string | null {
  // Extract model from URL path or other source
  const match = this.restOfPath.match(/models\/([^/]+)/)
  return match ? match[1] : null
}
```

**Sources:** [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:257-259](), [gateway/src/providers/default.ts:175-177]()

---

## Whitelisted Endpoints

Some provider endpoints don't perform LLM inference and shouldn't be cost-tracked (e.g., token counting utilities). The `isWhitelistedEndpoint()` method exempts these from usage extraction.

**Diagram: Whitelisted Endpoint Flow**

```mermaid
graph TB
    A["dispatch()"] --> B{isWhitelistedEndpoint()?}
    B -->|Yes| C["Return response directly<br/>Skip cost tracking"]
    B -->|No| D["Extract usage and cost<br/>Record spend"]
```

### Example: Anthropic Token Counter

```typescript
protected isWhitelistedEndpoint(): boolean {
  // If there is a query string, drop the query string from the path.
  const path = this.restOfPath.split('?')[0]
  // This endpoint is used by Claude Code.
  return path === 'v1/messages/count_tokens'
}
```

When `isWhitelistedEndpoint()` returns true:
- Response is returned immediately at [gateway/src/providers/default.ts:334-345]()
- No usage extraction or cost calculation occurs
- OpenTelemetry span still generated for observability

**Sources:** [gateway/src/providers/anthropic.ts:6-11](), [gateway/src/providers/default.ts:560-562]()

---

## OpenTelemetry Integration

Every provider must implement `modelAPI()` to return a `ModelAPI` instance. This object extracts OpenTelemetry attributes following GenAI semantic conventions.

**Diagram: ModelAPI Integration**

```mermaid
graph LR
    subgraph "Provider Implementation"
        A["modelAPI()"]
    end
    
    subgraph "ModelAPI Instance"
        B["processRequest()"]
        C["processChunk()"]
        D["extractOtelAttributes()"]
        E["toGenAiOtelAttributes()"]
    end
    
    subgraph "Output"
        F["GenAIAttributes<br/>input_tokens<br/>output_tokens<br/>model names<br/>finish reasons"]
    end
    
    A --> B
    B --> D
    D --> F
    A --> C
    C --> E
    E --> F
```

### Required Implementation

```typescript
protected modelAPI(): ModelAPI {
  // Return provider-specific ModelAPI implementation
  return new AnthropicAPI('anthropic')
}
```

Available ModelAPI implementations (from codebase):
- `AnthropicAPI` - for Anthropic and Anthropic-on-Vertex
- `OpenAIAPI` - for OpenAI-compatible APIs
- Custom implementations for other providers

The ModelAPI interface defines methods for:
- `processRequest(requestBody)` - extract request attributes
- `processChunk(chunk)` - process streaming chunks
- `extractOtelAttributes(request, response)` - generate GenAI attributes
- `toGenAiOtelAttributes()` - convert to OpenTelemetry format

**Sources:** [gateway/src/providers/default.ts:163-165](), [gateway/src/providers/anthropic.ts:13-15](), [gateway/src/providers/default.ts:564-567]()

---

## Streaming Support

Streaming responses require special handling to extract usage data as chunks arrive. The base class provides `dispatchStreaming()` and parsing methods.

### Streaming Detection

```typescript
protected isStreaming(responseHeaders: Headers, requestBodyData: JsonData): boolean {
  return (
    responseHeaders.get('content-type')?.toLowerCase().startsWith('text/event-stream') ||
    responseHeaders.get('content-type')?.toLowerCase().startsWith('application/vnd.amazon.eventstream') ||
    ('stream' in requestBodyData && requestBodyData.stream === true)
  )
}
```

### Stream Parsing Formats

The base class supports two streaming formats:

| Format | Content-Type | Method | Used By |
|--------|-------------|---------|---------|
| Server-Sent Events (SSE) | `text/event-stream` | `parseSSE()` | OpenAI, Anthropic, Google |
| Amazon EventStream | `application/vnd.amazon.eventstream` | `parseAmazonEventStream()` | AWS Bedrock |

Override `parseAmazonEventStream()` or add custom parsers for other streaming formats.

**Sources:** [gateway/src/providers/default.ts:552-558](), [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:495-518](), [gateway/src/providers/default.ts:520-550]()

---

## Complete Implementation Example

Here's a complete walkthrough of the `AnthropicProvider` implementation, demonstrating common override patterns:

```mermaid
graph TB
    subgraph "AnthropicProvider Overrides"
        A["modelAPI()<br/>Returns AnthropicAPI"]
        B["requestHeaders()<br/>Sets x-api-key"]
        C["responseHeaders()<br/>Removes org ID"]
        D["isWhitelistedEndpoint()<br/>Allows count_tokens"]
    end
    
    subgraph "Inherited from Default"
        E["url()<br/>Uses baseUrl + restOfPath"]
        F["extractUsage()<br/>Uses genai-prices"]
        G["dispatchStreaming()<br/>SSE parsing"]
    end
    
    A -.->|"required"| E
    B -.->|"auth"| E
    C -.->|"filtering"| E
    D -.->|"special case"| E
```

### Method-by-Method Breakdown

**1. ModelAPI Implementation (Required)**

```typescript
protected modelAPI(): ModelAPI {
  return new AnthropicAPI('anthropic')
}
```

Provides the `AnthropicAPI` instance for OpenTelemetry attribute extraction. The `'anthropic'` parameter specifies the API flavor.

**2. Custom Authentication**

```typescript
protected async requestHeaders(headers: Headers): Promise<ProxyInvalidRequest | null> {
  headers.set('x-api-key', this.providerProxy.credentials)
  return null
}
```

Anthropic uses `x-api-key` header instead of `Authorization: Bearer`. This method sets the correct header from `providerProxy.credentials`.

**3. Response Header Filtering**

```typescript
protected responseHeaders(headers: Headers): Headers {
  const newHeaders = super.responseHeaders(headers)
  newHeaders.delete('anthropic-organization-id')
  return newHeaders
}
```

Removes internal organization identifier to prevent information leakage.

**4. Endpoint Whitelisting**

```typescript
protected isWhitelistedEndpoint(): boolean {
  const path = this.restOfPath.split('?')[0]
  return path === 'v1/messages/count_tokens'
}
```

The token counting endpoint doesn't perform inference and shouldn't be cost-tracked.

**Sources:** [gateway/src/providers/anthropic.ts:5-28]()

---

## Best Practices

### Minimal Overrides

Only override methods when necessary. The base class provides sensible defaults for most operations. Common overrides:

| Provider Type | Typical Overrides |
|--------------|-------------------|
| Simple API | `modelAPI()`, `requestHeaders()` |
| Regional API | `modelAPI()`, `requestHeaders()`, `url()` |
| Complex Auth | `modelAPI()`, `requestHeaders()`, `check()` |
| Multiple Endpoints | All of the above + `isWhitelistedEndpoint()` |

### Error Handling

Return `ProxyInvalidRequest` objects with descriptive error messages:

```typescript
protected check(): ProxyInvalidRequest | undefined {
  if (someCondition) {
    return {
      error: 'Detailed error message for debugging',
      disableKey: true,  // Set if the error indicates misuse
      requestModel: this.requestModel ?? undefined
    }
  }
  return undefined
}
```

Set `disableKey: true` when the error suggests the API key is misconfigured or being misused (see [gateway/src/providers/default.ts:46-51]()).

### Testing Considerations

When implementing a custom provider:

1. Create test fixtures in `TestKeysDB` with your provider configuration
2. Use the VCR proxy (see [VCR Proxy](#9.2)) to record real provider responses
3. Test both streaming and non-streaming responses
4. Verify OpenTelemetry attributes are correctly extracted
5. Test error cases (invalid auth, unsupported models, rate limits)

**Sources:** [gateway/src/providers/default.ts:107-568](), [gateway/src/providers/anthropic.ts:5-28]()

---

## Configuration Integration

Custom providers must be configured in the gateway configuration. The provider configuration includes:

```typescript
{
  providerId: 'custom-provider',      // Unique identifier
  baseUrl: 'https://api.custom.com',  // Optional if defaultBaseUrl is set
  credentials: 'api-key-value',       // Authentication credentials
  injectCost: true,                   // Inject cost into response usage
  disableKey: true,                   // Disable key on usage extraction failure
  isBuiltIn: false                    // Set to true for built-in providers
}
```

For details on provider configuration structure, see [Provider Configuration](#3.3).

**Sources:** [gateway/src/providers/default.ts:96-105]()

---

# Page: Provider Integrations

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document provides an overview of all supported AI provider integrations in the Pydantic AI Gateway. It covers the common abstraction layer, configuration interface, and request lifecycle that applies to all providers.

For implementation details of specific providers, see:
- [OpenAI Provider](#6.1)
- [Anthropic Provider](#6.2)
- [Google Vertex AI Provider](#6.3)
- [Other Providers](#6.4) (Groq, AWS Bedrock)

For information about creating custom provider integrations, see [Creating Custom Providers](#5.2).

---

## Supported Providers

The gateway currently supports five AI providers, each with its own `ProviderID` and implementation class:

| Provider ID | Implementation Class | Default Base URL | Authentication Method | Streaming Support |
|------------|---------------------|------------------|----------------------|-------------------|
| `openai` | `OpenAIProvider` | `https://api.openai.com/v1` | Bearer token | SSE |
| `anthropic` | `AnthropicProvider` | `https://api.anthropic.com/v1` | `x-api-key` header | SSE |
| `google-vertex` | `GoogleVertexProvider` | Regional endpoints | OAuth2 / Service Account | SSE |
| `groq` | `GroqProvider` | `https://api.groq.com/openai/v1` | Bearer token | SSE |
| `bedrock` | `BedrockProvider` | Regional endpoints | AWS SigV4 | EventStream |

**Sources:** [gateway/src/types.ts:41-51]()

---

## Provider Configuration Interface

Each provider is configured through the `ProviderProxy` interface, which defines how the gateway communicates with the upstream AI service:

```typescript
interface ProviderProxy {
  providerId: ProviderID          // Determines which implementation class to use
  baseUrl: string                 // Target URL for API requests
  injectCost: boolean             // Whether to add cost estimates to responses
  credentials: string             // API key or service account JSON
  profile?: string                // Optional identifier for multiple configs
  disableKey?: boolean            // Whether to disable keys on error (default: true)
  isBuiltIn?: boolean             // Whether provider is platform-managed
}
```

The `providerId` field determines which concrete implementation class will handle requests. The `credentials` field may contain either:
- An API key string (OpenAI, Anthropic, Groq)
- A service account JSON string (Google Vertex)
- AWS credentials (Bedrock)

**Sources:** [gateway/src/types.ts:59-81]()

---

## Provider Implementation Architecture

All provider implementations extend the `DefaultProviderProxy` abstract base class, which implements a template method pattern for request processing.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["ProviderProxy Config"]
    end
    
    subgraph "Abstraction Layer"
        Base["DefaultProviderProxy<br/>(Abstract Base Class)"]
        
        subgraph "Template Methods"
            PrepReq["prepRequest()<br/>Parse JSON body"]
            ReqHeaders["requestHeaders()<br/>Add auth"]
            URL["url()<br/>Construct endpoint"]
            Extract["extractUsage()<br/>Parse tokens/cost"]
            Stream["dispatchStreaming()<br/>Handle SSE/EventStream"]
            Check["check()<br/>Validate request"]
        end
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        GoogleVertex["GoogleVertexProvider"]
        Groq["GroqProvider"]
        Bedrock["BedrockProvider"]
    end
    
    subgraph "External Integrations"
        GenAIPrices["@pydantic/genai-prices<br/>calcPrice()<br/>extractUsage()"]
        ModelAPI["ModelAPI<br/>extractOtelAttributes()"]
    end
    
    Config -->|"instantiates"| Base
    Base --> PrepReq
    Base --> ReqHeaders
    Base --> URL
    Base --> Extract
    Base --> Stream
    Base --> Check
    
    Base <-.->|"extends"| OpenAI
    Base <-.->|"extends"| Anthropic
    Base <-.->|"extends"| GoogleVertex
    Base <-.->|"extends"| Groq
    Base <-.->|"extends"| Bedrock
    
    Extract --> GenAIPrices
    Base --> ModelAPI
```

Each provider overrides specific template methods to implement provider-specific behavior while inheriting common functionality like middleware support, error handling, and observability.

**Sources:** [gateway/src/providers/default.ts:107-135](), [gateway/src/types.ts:59-81]()

---

## Core Provider Lifecycle

The `DefaultProviderProxy` defines the following request lifecycle through the `dispatch()` method:

```mermaid
sequenceDiagram
    participant Gateway as "gatewayFetch"
    participant Proxy as "DefaultProviderProxy"
    participant Middleware as "Middleware Chain"
    participant Provider as "AI Provider API"
    participant GenAI as "@pydantic/genai-prices"
    participant OTel as "OpenTelemetry"
    
    Gateway->>Proxy: dispatch()
    Proxy->>Middleware: Apply middleware layers
    Middleware->>Proxy: dispatchInner()
    
    Proxy->>Proxy: check()<br/>Validate request
    
    Proxy->>Proxy: prepRequest()<br/>Parse JSON body
    Note over Proxy: Extract model field
    
    Proxy->>Proxy: requestHeaders()<br/>Add authentication
    
    Proxy->>Proxy: url()<br/>Construct endpoint
    
    Proxy->>Provider: fetch(url, headers, body)
    Provider-->>Proxy: Response
    
    alt Streaming Response
        Proxy->>Proxy: dispatchStreaming()
        Note over Proxy: Parse SSE/EventStream
        Proxy->>Proxy: processChunks()
        Proxy->>GenAI: calcPrice(usage, model)
        Proxy->>OTel: Create span with GenAI attributes
    else Non-Streaming Response
        Proxy->>Proxy: extractUsage()
        Proxy->>GenAI: extractUsage(response)<br/>calcPrice(usage, model)
        Proxy->>Proxy: injectCost()<br/>(if enabled)
        Proxy->>OTel: Create span with GenAI attributes
    end
    
    Proxy-->>Gateway: ProxySuccess or ProxyStreamingSuccess
```

**Sources:** [gateway/src/providers/default.ts:274-403]()

---

## Template Methods Reference

The `DefaultProviderProxy` class defines the following template methods that providers can override:

### Core Request Processing

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `check()` | Validate request before dispatch | No validation | Rarely |
| `prepRequest()` | Parse request body and extract model | Parse JSON, extract `model` field | Rarely |
| `url()` | Construct target API URL | `${baseUrl}/${restOfPath}` | Often |
| `method()` | HTTP method for request | Use incoming request method | Rarely |
| `requestHeaders()` | Add authentication headers | `Authorization: Bearer ${credentials}` | Always |
| `userAgent()` | Construct User-Agent header | Include gateway version and contact | Never |

### Response Processing

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `extractUsage()` | Parse tokens and calculate cost | Use `@pydantic/genai-prices` | Rarely |
| `responseHeaders()` | Filter/modify response headers | Pass through all headers | Sometimes |
| `injectCost()` | Add cost estimate to response | Inject into `usage` object | Never |
| `inferResponseModel()` | Infer model from URL/request | Return `null` | Sometimes |

### Provider Identification

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `providerId()` | Return provider identifier | Read from `providerProxy.providerId` | Never |
| `apiFlavor()` | Specify API variant | Return `undefined` | Sometimes |
| `usageProvider()` | Get provider for cost calc | Find by `providerId` | Rarely |
| `modelAPI()` | Get API parser for streaming | Throw error (must override) | Always for streaming |

### Streaming Support

| Method | Purpose | Default Behavior | Override Frequency |
|--------|---------|------------------|-------------------|
| `isStreaming()` | Detect streaming responses | Check content-type and `stream` field | Sometimes |
| `dispatchStreaming()` | Handle streaming responses | Parse SSE, extract usage | Rarely |
| `parseSSE()` | Parse Server-Sent Events | Use `eventsource-parser` library | Never |
| `parseAmazonEventStream()` | Parse AWS EventStream format | Use `@smithy/eventstream-codec` | Never |

**Sources:** [gateway/src/providers/default.ts:137-567]()

---

## Cost Calculation and Usage Tracking

All providers integrate with the `@pydantic/genai-prices` library for consistent cost calculation:

```mermaid
graph LR
    subgraph "Response Processing"
        Response["AI Provider Response"]
        ExtractUsage["extractUsage()"]
        Usage["Usage Object<br/>{input_tokens, output_tokens,<br/>cache_read_tokens, etc.}"]
    end
    
    subgraph "@pydantic/genai-prices"
        FindProvider["findProvider()<br/>(by providerId)"]
        GenAIExtract["extractUsage()<br/>(parse response)"]
        CalcPrice["calcPrice()<br/>(usage, model, provider)"]
        Price["Price<br/>{total_price, breakdown}"]
    end
    
    subgraph "Gateway"
        RecordSpend["Record Spend<br/>(LimitDbD1)"]
        InjectCost["injectCost()<br/>(if enabled)"]
        OTelSpan["OTel Span<br/>(GenAI attributes)"]
    end
    
    Response --> ExtractUsage
    ExtractUsage --> FindProvider
    ExtractUsage --> GenAIExtract
    GenAIExtract --> Usage
    Usage --> CalcPrice
    CalcPrice --> Price
    
    Price --> RecordSpend
    Price --> InjectCost
    Price --> OTelSpan
```

The `extractUsage()` method performs the following steps:

1. Parse response JSON
2. Find the usage provider via `findProvider({ providerId })`
3. Extract usage data via `extractUsage(provider, responseBody, apiFlavor())`
4. Calculate cost via `calcPrice(usage, responseModel, { provider })`
5. Return `{ responseBody, responseModel, usage, cost }`

If cost calculation fails, the provider returns a `ProxyInvalidRequest` error and may disable the API key to prevent unmeasured spending.

**Sources:** [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:1-7]()

---

## Streaming Support

Providers support two streaming formats:

### Server-Sent Events (SSE)

Used by OpenAI, Anthropic, Google Vertex, and Groq. The gateway:

1. Detects streaming via `content-type: text/event-stream` header
2. Tees the response stream for concurrent processing
3. Parses events using the `eventsource-parser` library
4. Accumulates usage data from chunks via `ModelAPI.processChunk()`
5. Calculates final cost after stream completion
6. Returns stream immediately while processing runs in background via `runAfter()`

```typescript
// Detect streaming
protected isStreaming(responseHeaders: Headers, requestBodyData: JsonData): boolean {
  return (
    responseHeaders.get('content-type')?.toLowerCase().startsWith('text/event-stream') ||
    responseHeaders.get('content-type')?.toLowerCase().startsWith('application/vnd.amazon.eventstream') ||
    ('stream' in requestBodyData && requestBodyData.stream === true)
  )
}
```

### AWS EventStream

Used exclusively by AWS Bedrock. The format uses:
- 4-byte length prefix for each message
- Binary encoding via `@smithy/eventstream-codec`
- Chunked processing with buffer management

```mermaid
graph TB
    subgraph "Stream Processing"
        Response["Provider Response<br/>(ReadableStream)"]
        Tee["stream.tee()<br/>(split into 2 streams)"]
        Client["responseStream<br/>(to client)"]
        Processing["processingStream<br/>(for usage tracking)"]
    end
    
    subgraph "Parser Selection"
        ContentType["Check content-type header"]
        SSEParser["parseSSE()<br/>(eventsource-parser)"]
        EventParser["parseAmazonEventStream()<br/>(@smithy/eventstream-codec)"]
    end
    
    subgraph "Usage Extraction"
        ModelAPI["modelAPI.processRequest()"]
        Chunks["for await (chunk of events)"]
        ProcessChunk["modelAPI.processChunk()"]
        Extract["modelAPI.extractedResponse"]
        CalcCost["calcPrice()"]
    end
    
    Response --> Tee
    Tee --> Client
    Tee --> Processing
    
    Processing --> ContentType
    ContentType -->|"text/event-stream"| SSEParser
    ContentType -->|"application/vnd.amazon.eventstream"| EventParser
    
    SSEParser --> ModelAPI
    EventParser --> ModelAPI
    
    ModelAPI --> Chunks
    Chunks --> ProcessChunk
    ProcessChunk --> Extract
    Extract --> CalcCost
    
    Client -.->|"return immediately"| Gateway["Gateway Response"]
    CalcCost -.->|"runAfter()"| RecordSpend["Record Spend"]
```

The `onStreamComplete` promise tracks cost calculation and resolves to either `{ cost }` or `{ error, disableKey }`.

**Sources:** [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:495-550](), [gateway/src/providers/default.ts:552-558]()

---

## Provider-Specific Features

Each provider implementation overrides template methods to handle its unique characteristics:

### Authentication Variations

| Provider | Method | Implementation |
|----------|--------|----------------|
| OpenAI | `requestHeaders()` | `Authorization: Bearer ${credentials}` |
| Anthropic | `requestHeaders()` | `x-api-key: ${credentials}` |
| Google Vertex | `requestHeaders()` | OAuth2 token from service account JSON |
| Groq | `requestHeaders()` | `Authorization: Bearer ${credentials}` |
| Bedrock | `requestHeaders()` | AWS SigV4 signing with credentials |

### URL Construction

Providers construct different URL patterns:

- **OpenAI/Groq**: Direct path append: `${baseUrl}/${restOfPath}`
- **Anthropic**: Direct path append with version header
- **Google Vertex**: Regional URLs with project/location interpolation
- **Bedrock**: Regional URLs with AWS service endpoints

### API Flavors

The `apiFlavor()` method allows providers to specify API variants for cost calculation:

- **Google Vertex**: Returns `'anthropic'` when using Anthropic-on-Vertex API
- **Other providers**: Return `undefined` (use default flavor)

This ensures the `@pydantic/genai-prices` library applies the correct pricing model.

**Sources:** [gateway/src/providers/default.ts:159-161](), [gateway/src/providers/default.ts:183-190](), [gateway/src/providers/default.ts:197-201]()

---

## Error Handling and Key Disabling

When a provider cannot calculate costs for a response, it returns a `ProxyInvalidRequest` with the `disableKey` flag:

```typescript
export interface ProxyInvalidRequest {
  error: string
  disableKey?: boolean  // If true, immediately disable the API key
  requestModel?: string
}
```

The `disableKey()` method determines whether to disable keys on error:

```typescript
disableKey(): boolean {
  return this.providerProxy.disableKey ?? true  // Default: true
}
```

This prevents unmeasured spending when:
- Response usage data cannot be parsed
- Model is not found in pricing database
- Cost calculation fails unexpectedly

API keys are marked with status `'blocked'` and must be manually re-enabled after investigation.

**Sources:** [gateway/src/providers/default.ts:46-51](), [gateway/src/providers/default.ts:155-157](), [gateway/src/types.ts:3-8]()

---

## Middleware Integration

Providers support middleware via the `Middleware` interface, which allows intercepting the dispatch process:

```typescript
export interface Middleware {
  dispatch(next: Next): Next
}

type Next = (proxy: DefaultProviderProxy) => Promise<
  ProxyStreamingSuccess | ProxySuccess | ProxyInvalidRequest | ...
>
```

Middlewares are applied in reverse order (right-to-left) to create a nested chain:

```typescript
async dispatch(): Promise<...> {
  const layers = this.middlewares.reduceRight(
    (next, middleware) => middleware.dispatch(next),
    (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
  )
  return await layers(this)
}
```

This allows middleware to:
- Modify requests before dispatch
- Transform responses after dispatch
- Implement retry logic
- Add custom logging or metrics

**Sources:** [gateway/src/providers/default.ts:92-94](), [gateway/src/providers/default.ts:274-287]()

---

## OpenTelemetry Integration

All providers generate comprehensive OpenTelemetry spans via the `modelAPI()` method:

```typescript
protected otelAttributes(requestBody: JsonData, responseBody: JsonData): GenAIAttributes {
  const modelAPI = this.modelAPI()
  return modelAPI.extractOtelAttributes(requestBody, responseBody)
}
```

The `GenAIAttributes` include:
- `gen_ai.system`: Provider identifier (e.g., `'openai'`)
- `gen_ai.request.model`: Requested model name
- `gen_ai.response.model`: Actual model used
- `gen_ai.usage.input_tokens`: Input token count
- `gen_ai.usage.output_tokens`: Output token count
- `gen_ai.usage.total_tokens`: Total token count
- Additional provider-specific attributes

For streaming requests, spans are created after the entire stream is processed, using accumulated usage data from chunks.

**Sources:** [gateway/src/providers/default.ts:564-567](), [gateway/src/providers/default.ts:419-422](), [gateway/src/providers/default.ts:444-453]()

---

## Whitelisted Endpoints

Providers can designate certain endpoints as "whitelisted," meaning they bypass cost calculation and spending limits:

```typescript
protected isWhitelistedEndpoint(): boolean {
  return false  // Override to return true for specific endpoints
}
```

Whitelisted endpoints:
- Skip usage extraction
- Don't record spending
- Return responses directly via `ProxyWhitelistedEndpoint`
- Still generate basic HTTP spans for observability

This is useful for endpoints like model listing (`/models`) that don't incur costs.

**Sources:** [gateway/src/providers/default.ts:560-562](), [gateway/src/providers/default.ts:334-345](), [gateway/src/providers/default.ts:32-34]()

---

# Page: OpenAI Provider

# OpenAI Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/test/providers/openai.spec.ts](gateway/test/providers/openai.spec.ts)
- [gateway/test/providers/openai.spec.ts.snap](gateway/test/providers/openai.spec.ts.snap)

</details>



The OpenAI Provider implements integration with OpenAI's APIs, including chat completions, embeddings, and the newer Responses API. This provider extends `DefaultProviderProxy` to handle OpenAI-specific request formatting, streaming with automatic `stream_options` injection, usage extraction, and cost calculation.

For information about the base provider abstraction, see [DefaultProviderProxy](#5.1). For implementing custom providers, see [Creating Custom Providers](#5.2). For other provider integrations, see [Provider Integrations](#6).

## Supported Endpoints

The OpenAI provider supports multiple API endpoints with both streaming and non-streaming modes:

| Endpoint Pattern | API Type | Streaming Support | Models |
|------------------|----------|-------------------|---------|
| `/openai/chat/completions` | Chat Completions | Yes (SSE) | GPT-4, GPT-3.5, etc. |
| `/responses` | Responses API | Yes (SSE) | GPT-4, GPT-3.5 |
| `/openai/embeddings` | Embeddings | No | text-embedding-3-small, etc. |

The provider uses the path prefix to route requests appropriately. The legacy endpoint `/openai-responses` is also supported as an alias for the Responses API.

Sources: [gateway/test/providers/openai.spec.ts:10-317]()

## Request Lifecycle

```mermaid
sequenceDiagram
    participant Client as "OpenAI Client"
    participant Gateway as "gatewayFetch"
    participant OpenAI as "OpenAIProvider"
    participant Base as "DefaultProviderProxy"
    participant API as "OpenAI API"
    participant Prices as "@pydantic/genai-prices"
    
    Client->>Gateway: "POST /openai/chat/completions"
    Gateway->>OpenAI: "dispatch()"
    OpenAI->>Base: "prepRequest()"
    Base-->>OpenAI: "{ requestBodyText, requestModel }"
    
    alt Streaming Request
        OpenAI->>OpenAI: "injectStreamOptions()"
        Note over OpenAI: "Add stream_options.include_usage"
    end
    
    OpenAI->>Base: "requestHeaders()"
    Base-->>OpenAI: "Authorization: Bearer <token>"
    OpenAI->>OpenAI: "url()"
    OpenAI->>API: "fetch(url, headers, body)"
    API-->>OpenAI: "Response with usage"
    
    alt Non-Streaming
        OpenAI->>Base: "extractUsage(response)"
        Base->>Prices: "extractUsage(provider, body)"
        Prices-->>Base: "{ model, usage }"
        Base->>Prices: "calcPrice(usage, model)"
        Prices-->>Base: "{ total_price }"
        Base-->>OpenAI: "{ responseBody, cost, usage }"
        OpenAI->>OpenAI: "injectCost(responseBody, cost)"
    else Streaming
        OpenAI->>Base: "dispatchStreaming()"
        Base->>Base: "parseSSE(stream)"
        Base->>OpenAI: "processChunks(events)"
        OpenAI->>Prices: "extractUsage() + calcPrice()"
        Note over OpenAI: "Cost calculated after stream completes"
    end
    
    OpenAI->>Base: "otelAttributes()"
    Base-->>Gateway: "Response with cost_estimate"
```

Sources: [gateway/src/providers/default.ts:274-403](), [gateway/src/providers/default.ts:405-466]()

## Stream Options Injection

The OpenAI provider automatically injects `stream_options.include_usage: true` for streaming requests to ensure usage information is included in the final stream chunk. This enables accurate cost tracking for streaming responses.

```mermaid
graph TB
    subgraph "Request Processing"
        PrepReq["prepRequest()"]
        CheckStream{"stream === true?"}
        CheckOptions{"stream_options exists?"}
        InjectOptions["Inject stream_options"]
        ValidateOptions["Validate include_usage"]
        Error["Return ProxyInvalidRequest"]
        Forward["Forward to OpenAI API"]
    end
    
    PrepReq --> CheckStream
    CheckStream -->|Yes| CheckOptions
    CheckStream -->|No| Forward
    CheckOptions -->|No| InjectOptions
    CheckOptions -->|Yes| ValidateOptions
    InjectOptions --> Forward
    ValidateOptions -->|include_usage === false| Error
    ValidateOptions -->|include_usage === true or undefined| Forward
```

**Validation Logic:**
- If `stream: true` and no `stream_options` → inject `{ include_usage: true }`
- If `stream: true` and `stream_options.include_usage === false` → return error
- If `stream: false` → no injection needed

This ensures cost tracking works reliably across all streaming scenarios while allowing users to configure other stream options.

Sources: [gateway/test/providers/openai.spec.ts:175-243]()

## Usage Extraction

The OpenAI provider relies on the base class's `extractUsage()` method, which uses the `@pydantic/genai-prices` library to parse usage information from responses.

### Non-Streaming Responses

For non-streaming responses, usage is extracted directly from the response body:

```typescript
// Example response structure
{
  "id": "chatcmpl-...",
  "model": "gpt-4o-2024-08-06",
  "usage": {
    "prompt_tokens": 23,
    "completion_tokens": 11,
    "total_tokens": 34,
    "prompt_tokens_details": {
      "cached_tokens": 0,
      "audio_tokens": 0
    },
    "completion_tokens_details": {
      "reasoning_tokens": 0,
      "audio_tokens": 0,
      "accepted_prediction_tokens": 0,
      "rejected_prediction_tokens": 0
    }
  }
}
```

The `extractUsage()` function parses this into standardized token counts:
- `input_tokens` (from `prompt_tokens`)
- `output_tokens` (from `completion_tokens`)
- `cache_read_tokens` (from `cached_tokens`)
- `input_audio_tokens`, `output_audio_tokens` (from audio token details)

Sources: [gateway/src/providers/default.ts:227-255](), [gateway/test/providers/openai.spec.ts.snap:160-177]()

### Streaming Responses

For streaming responses, usage appears in the final SSE chunk:

```typescript
// Final chunk structure
{
  "id": "chatcmpl-...",
  "model": "gpt-4o-2024-08-06",
  "choices": [],
  "usage": {
    "prompt_tokens": 23,
    "completion_tokens": 11,
    "total_tokens": 34,
    "prompt_tokens_details": { "cached_tokens": 0, "audio_tokens": 0 },
    "completion_tokens_details": { 
      "reasoning_tokens": 0,
      "audio_tokens": 0,
      "accepted_prediction_tokens": 0,
      "rejected_prediction_tokens": 0
    }
  }
}
```

The streaming handler (`dispatchStreaming`) uses `parseSSE()` to extract events from the Server-Sent Events stream, then processes chunks to accumulate usage information asynchronously.

Sources: [gateway/src/providers/default.ts:405-466](), [gateway/src/providers/default.ts:495-518](), [gateway/test/providers/openai.spec.ts.snap:832-935]()

## Cost Calculation and Injection

```mermaid
graph LR
    subgraph "Cost Calculation Pipeline"
        Usage["Usage Tokens"]
        Model["Response Model<br/>(e.g., gpt-4o-2024-08-06)"]
        Provider["Provider Info<br/>(openai)"]
        CalcPrice["calcPrice()"]
        Cost["Total Cost USD"]
        Inject["injectCost()"]
        Response["Modified Response Body"]
    end
    
    Usage --> CalcPrice
    Model --> CalcPrice
    Provider --> CalcPrice
    CalcPrice --> Cost
    Cost --> Inject
    Inject --> Response
    
    style CalcPrice fill:#e1f5ff
    style Cost fill:#fff4e1
```

The provider uses `@pydantic/genai-prices` to calculate costs based on:
1. **Usage tokens** - Input, output, cached tokens
2. **Model identifier** - Full model name from response
3. **Provider pricing data** - OpenAI's published rates

The calculated cost is injected into the response under `usage.pydantic_ai_gateway.cost_estimate`:

```json
{
  "usage": {
    "prompt_tokens": 23,
    "completion_tokens": 11,
    "total_tokens": 34,
    "pydantic_ai_gateway": {
      "cost_estimate": 0.00013875
    }
  }
}
```

This injection occurs only when `providerProxy.injectCost` is enabled in the configuration (default: `true`).

Sources: [gateway/src/providers/default.ts:227-255](), [gateway/src/providers/default.ts:265-272](), [gateway/src/providers/default.ts:384-388]()

## Embeddings Support

The OpenAI provider handles embeddings requests through the `/openai/embeddings` endpoint with a simplified usage structure:

```mermaid
graph TB
    subgraph "Embeddings Processing"
        Request["POST /openai/embeddings<br/>{model, input}"]
        Response["Response with embedding vectors"]
        Usage["usage: {<br/>  prompt_tokens: 7,<br/>  total_tokens: 7<br/>}"]
        Cost["cost_estimate: 0.00000014"]
    end
    
    Request --> Response
    Response --> Usage
    Usage --> Cost
    
    style Usage fill:#e1f5ff
```

Embeddings use a simpler token counting model:
- Only `prompt_tokens` are counted (no completion tokens)
- `total_tokens` equals `prompt_tokens`
- Cost is calculated based on input tokens only

Sources: [gateway/test/providers/openai.spec.ts:303-316](), [gateway/test/providers/openai.spec.ts.snap:993-2549]()

## Responses API Support

The OpenAI provider supports the newer Responses API, which provides a higher-level interface for building AI features:

**Endpoints:**
- `/responses` (preferred)
- `/openai-responses` (legacy alias)

**Key Differences from Chat Completions:**
- Uses `instructions` instead of system messages
- Simplified input/output format
- Supports built-in tools (e.g., `code_interpreter`)

```typescript
// Example Responses API request
{
  "model": "gpt-4o",
  "instructions": "reply concisely",
  "input": "what color is the sky?",
  "tools": [
    {
      "type": "code_interpreter",
      "container": { "type": "auto" }
    }
  ]
}
```

The provider handles both streaming and non-streaming modes, with identical usage extraction and cost calculation logic to chat completions.

Sources: [gateway/test/providers/openai.spec.ts:104-149](), [gateway/test/providers/openai.spec.ts:245-263]()

## OpenTelemetry Attributes

The OpenAI provider generates comprehensive GenAI semantic convention attributes for observability:

```mermaid
graph TB
    subgraph "GenAI Attributes"
        System["gen_ai.system: 'openai'"]
        Operation["gen_ai.operation.name: 'chat'"]
        RequestModel["gen_ai.request.model"]
        ResponseModel["gen_ai.response.model"]
        ResponseId["gen_ai.response.id"]
        InputTokens["gen_ai.usage.input_tokens"]
        OutputTokens["gen_ai.usage.output_tokens"]
        CacheRead["gen_ai.usage.cache_read_tokens"]
        InputAudio["gen_ai.usage.input_audio_tokens"]
        OutputAudio["gen_ai.usage.output_audio_tokens"]
        InputMessages["gen_ai.input.messages[]"]
        OutputMessages["gen_ai.output.messages[]"]
        FinishReasons["gen_ai.response.finish_reasons[]"]
        MaxTokens["gen_ai.request.max_tokens"]
    end
    
    subgraph "HTTP Attributes"
        RequestBody["http.request.body.text"]
        ResponseBody["http.response.body.text"]
        StatusCode["http.response.status_code"]
    end
    
    System --> Operation
    Operation --> RequestModel
    RequestModel --> ResponseModel
    ResponseModel --> InputTokens
    InputTokens --> OutputTokens
    OutputTokens --> CacheRead
```

**Extracted Attributes:**
- **System identification** - `gen_ai.system: "openai"`
- **Model information** - Request model (e.g., `gpt-4`) and response model (e.g., `gpt-4o-2024-08-06`)
- **Token usage** - Input, output, cached, and audio tokens
- **Message content** - Structured input/output messages with roles and content
- **Completion details** - Response ID, finish reasons, max tokens configuration
- **Full payloads** - Complete request and response bodies for debugging

These attributes enable detailed cost analysis, performance monitoring, and debugging through the OpenTelemetry pipeline.

Sources: [gateway/src/providers/default.ts:564-567](), [gateway/test/providers/openai.spec.ts.snap:44-138]()

## Provider Configuration

The OpenAI provider is configured through the gateway's configuration system:

```typescript
// Example configuration
{
  providers: {
    'openai-main': {
      providerId: 'openai',
      credentials: 'sk-...',  // OpenAI API key
      baseUrl: 'https://api.openai.com/v1',  // Optional, defaults to OpenAI
      injectCost: true,  // Inject cost_estimate into response (default: true)
      disableKey: true,  // Disable API key if unable to track cost (default: true)
    }
  }
}
```

**Configuration Options:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `providerId` | string | Required | Must be `"openai"` |
| `credentials` | string | Required | OpenAI API key (Bearer token) |
| `baseUrl` | string | `https://api.openai.com/v1` | API base URL |
| `injectCost` | boolean | `true` | Inject cost estimate into responses |
| `disableKey` | boolean | `true` | Disable key if cost tracking fails |

The provider inherits authentication, rate limiting, and observability features from the base `DefaultProviderProxy` implementation.

Sources: [gateway/src/providers/default.ts:96-105](), [gateway/src/providers/default.ts:184-201]()

## Model Support and Pricing

The provider relies on `@pydantic/genai-prices` for model identification and pricing. If a model is not recognized by the pricing library:

1. **With `disableKey: true`** (default) - The request is rejected with `modelNotFound: true` to prevent untracked costs
2. **With `disableKey: false`** - The request proceeds but may fail cost calculation

This ensures the gateway never incurs unmeasurable costs when enforcing spending limits.

Sources: [gateway/src/providers/default.ts:324-330]()

---

# Page: Anthropic Provider

# Anthropic Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/otel/attributes.ts](gateway/src/otel/attributes.ts)
- [gateway/src/providers/anthropic.ts](gateway/src/providers/anthropic.ts)
- [gateway/test/providers/anthropic.spec.ts](gateway/test/providers/anthropic.spec.ts)
- [gateway/test/providers/anthropic.spec.ts.snap](gateway/test/providers/anthropic.spec.ts.snap)
- [proxy-vcr/proxy_vcr/cassettes/anthropic-6f790aa5ed012c0702a8220c3507790e5636ee2f1c52e66e110d1dac712b2d63.yaml](proxy-vcr/proxy_vcr/cassettes/anthropic-6f790aa5ed012c0702a8220c3507790e5636ee2f1c52e66e110d1dac712b2d63.yaml)

</details>



The Anthropic Provider integrates Anthropic's Claude models into the gateway, supporting chat completions, built-in tools (code execution), streaming responses, and token counting. This provider implements Anthropic's API format and authentication scheme.

For information about the base provider abstraction, see [DefaultProviderProxy](#5.1). For creating custom providers, see [Creating Custom Providers](#5.2).

## Overview

The `AnthropicProvider` class extends `DefaultProviderProxy` and implements Anthropic-specific request handling. It supports:

- Chat completions via `/v1/messages` endpoint
- Token counting via `/v1/messages/count_tokens` endpoint (whitelisted)
- Built-in tools including code execution
- Streaming responses with Server-Sent Events (SSE)
- API key authentication using `x-api-key` header

The provider uses the `AnthropicAPI` class from `@pydantic/genai-prices` for cost calculation and token usage extraction.

**Sources:** [gateway/src/providers/anthropic.ts:1-29]()

## Class Structure

```mermaid
classDiagram
    class DefaultProviderProxy {
        <<abstract>>
        +dispatch()
        +dispatchStreaming()
        #prepRequest()
        #requestHeaders()
        #responseHeaders()
        #modelAPI()
        #isWhitelistedEndpoint()
    }
    
    class AnthropicProvider {
        #isWhitelistedEndpoint() boolean
        #modelAPI() ModelAPI
        #requestHeaders() ProxyInvalidRequest | null
        #responseHeaders() Headers
    }
    
    class AnthropicAPI {
        +extractUsage()
        +calcPrice()
        +extractOtelAttributes()
    }
    
    class ModelAPI {
        <<interface>>
    }
    
    DefaultProviderProxy <|-- AnthropicProvider
    ModelAPI <|.. AnthropicAPI
    AnthropicProvider --> AnthropicAPI : creates
```

**Sources:** [gateway/src/providers/anthropic.ts:5-28](), [gateway/src/providers/default.ts]()

## Method Implementations

### isWhitelistedEndpoint

The `isWhitelistedEndpoint()` method allows specific endpoints to bypass standard gateway processing, including spend tracking and GenAI-specific observability. This is used for utility endpoints that don't consume model tokens.

```mermaid
flowchart TD
    A["isWhitelistedEndpoint()"] --> B{"Extract path<br/>from restOfPath"}
    B --> C["Split on '?' to<br/>remove query string"]
    C --> D{"path === <br/>'v1/messages/count_tokens'"}
    D -->|Yes| E["Return true<br/>(whitelisted)"]
    D -->|No| F["Return false<br/>(not whitelisted)"]
```

The implementation strips query strings before checking the path, allowing endpoints like `/v1/messages/count_tokens?beta=true` to be whitelisted.

**Sources:** [gateway/src/providers/anthropic.ts:6-11]()

### modelAPI

Returns an instance of `AnthropicAPI` configured with the provider ID `'anthropic'`. This API instance handles:

- Usage extraction from response bodies
- Cost calculation using current pricing data
- OpenTelemetry attribute extraction

**Sources:** [gateway/src/providers/anthropic.ts:13-15]()

### requestHeaders

Configures authentication by setting the `x-api-key` header with the provider's credentials. The method signature uses `async` to maintain compatibility with other providers (like Google Vertex AI) that perform asynchronous authentication operations.

| Header | Value | Purpose |
|--------|-------|---------|
| `x-api-key` | `providerProxy.credentials` | Authenticates with Anthropic API |

**Sources:** [gateway/src/providers/anthropic.ts:17-21]()

### responseHeaders

Filters response headers to remove Anthropic-specific metadata before returning the response to clients. This prevents leakage of internal organizational information.

| Removed Header | Reason |
|----------------|--------|
| `anthropic-organization-id` | Internal metadata not relevant to gateway users |

**Sources:** [gateway/src/providers/anthropic.ts:23-27]()

## Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as gatewayFetch
    participant Provider as AnthropicProvider
    participant API as Anthropic API
    
    Client->>Gateway: POST /anthropic/v1/messages<br/>Authorization: Bearer paig_xxx
    Gateway->>Gateway: apiKeyAuth validates key
    Gateway->>Provider: dispatch(request)
    Provider->>Provider: prepRequest()<br/>validates request body
    Provider->>Provider: requestHeaders()<br/>sets x-api-key
    Note over Provider: headers.set('x-api-key',<br/>providerProxy.credentials)
    Provider->>API: Forward request with<br/>x-api-key header
    API-->>Provider: Response with usage data
    Provider->>Provider: responseHeaders()<br/>filters headers
    Note over Provider: newHeaders.delete<br/>('anthropic-organization-id')
    Provider->>Provider: extractUsage()<br/>calcPrice()
    Provider-->>Client: Response with cost estimate
```

**Sources:** [gateway/src/providers/anthropic.ts:18-27](), [gateway/test/providers/anthropic.spec.ts:7-26]()

## Supported Endpoints

### Chat Completions: `/v1/messages`

The primary endpoint for chat interactions with Claude models. Supports:

| Feature | Supported | Notes |
|---------|-----------|-------|
| Standard chat | ✓ | All Claude models |
| System prompts | ✓ | Via `system` field |
| Temperature | ✓ | Controls randomness |
| Top-k sampling | ✓ | Controls diversity |
| Top-p sampling | ✓ | Nucleus sampling |
| Stop sequences | ✓ | Terminates generation |
| Max tokens | ✓ | Required parameter |
| Built-in tools | ✓ | Code execution, etc. |
| Streaming | ✓ | Server-Sent Events |

**Sources:** [gateway/test/providers/anthropic.spec.ts:13-26]()

### Token Counting: `/v1/messages/count_tokens`

A whitelisted endpoint that counts input tokens without consuming model capacity. This endpoint:

- Does not create OpenTelemetry spans with GenAI attributes
- Does not record spending in the database
- Bypasses standard rate limiting for model requests
- Still validates API keys and authentication

The endpoint is commonly used by tools like Claude Code to pre-calculate token usage before making actual API calls.

**Sources:** [gateway/src/providers/anthropic.ts:6-11](), [gateway/test/providers/anthropic.spec.ts:68-81]()

## Built-in Tools Support

Anthropic provides server-side built-in tools through beta features. The gateway transparently proxies these tool interactions, including code execution capabilities.

### Code Execution Tool

The `code_execution_20250825` tool allows Claude to write and execute Python code in a sandboxed environment. The response includes:

- Tool use requests (`server_tool_use` type)
- Tool results with execution output
- Multiple tool invocations in a single response

```mermaid
flowchart LR
    A["Client Request<br/>with code_execution tool"] --> B["AnthropicProvider<br/>forwards to API"]
    B --> C["Claude creates<br/>Python script"]
    C --> D["Anthropic executes<br/>in container"]
    D --> E["Tool result<br/>returned in content[]"]
    E --> F["Gateway tracks<br/>input/output tokens"]
    F --> G["Client receives<br/>complete response"]
```

Example response structure:

```json
{
  "content": [
    {"type": "text", "text": "I'll calculate..."},
    {
      "type": "server_tool_use",
      "id": "srvtoolu_xxx",
      "name": "text_editor_code_execution",
      "input": {"command": "create", "path": "/tmp/script.py", "file_text": "..."}
    },
    {
      "type": "text_editor_code_execution_tool_result",
      "tool_use_id": "srvtoolu_xxx",
      "content": {"type": "text_editor_code_execution_create_result"}
    },
    {
      "type": "server_tool_use",
      "id": "srvtoolu_yyy",
      "name": "bash_code_execution",
      "input": {"command": "python /tmp/script.py"}
    },
    {
      "type": "bash_code_execution_tool_result",
      "tool_use_id": "srvtoolu_yyy",
      "content": {"stdout": "...", "return_code": 0}
    }
  ],
  "container": {
    "id": "container_xxx",
    "expires_at": "2025-11-11T12:45:48Z"
  }
}
```

**Sources:** [gateway/test/providers/anthropic.spec.ts:28-45](), [gateway/test/providers/anthropic.spec.ts.snap:114-272]()

## Streaming Support

The Anthropic provider supports streaming responses using Server-Sent Events (SSE). The gateway proxies streaming responses transparently using `dispatchStreaming()` from the base class.

### Event Types

| Event Type | Description |
|------------|-------------|
| `message_start` | Initial message metadata and usage |
| `content_block_start` | New content block begins |
| `content_block_delta` | Incremental text content |
| `content_block_stop` | Content block complete |
| `message_delta` | Final usage and stop reason |
| `message_stop` | Stream complete |

### Token Usage in Streaming

Token usage is provided in multiple events:

1. **Initial estimate** in `message_start` event
2. **Final counts** in `message_delta` event with updated input/output tokens

The gateway extracts the final token counts from the last event for cost calculation and observability.

**Sources:** [gateway/test/providers/anthropic.spec.ts:47-66](), [gateway/test/providers/anthropic.spec.ts.snap:475-591]()

## OpenTelemetry Attributes

The provider captures comprehensive GenAI semantic convention attributes for observability. For streaming requests, only token usage is captured (not full messages due to streaming nature).

### Request Attributes

```mermaid
graph LR
    subgraph "Request Body"
        A["model"]
        B["max_tokens"]
        C["temperature"]
        D["top_p"]
        E["top_k"]
        F["stop_sequences"]
        G["system"]
        H["messages"]
    end
    
    subgraph "OpenTelemetry Span"
        I["gen_ai.request.model"]
        J["gen_ai.request.max_tokens"]
        K["gen_ai.request.temperature"]
        L["gen_ai.request.top_p"]
        M["gen_ai.request.top_k"]
        N["gen_ai.request.stop_sequences"]
        O["gen_ai.system_instructions"]
        P["gen_ai.input.messages"]
    end
    
    A --> I
    B --> J
    C --> K
    D --> L
    E --> M
    F --> N
    G --> O
    H --> P
```

### Response Attributes

| Attribute | Source | Example |
|-----------|--------|---------|
| `gen_ai.response.id` | `response.id` | `msg_01Dk1uac...` |
| `gen_ai.response.model` | `response.model` | `claude-sonnet-4-20250514` |
| `gen_ai.response.finish_reasons` | `[response.stop_reason]` | `["end_turn"]` |
| `gen_ai.usage.input_tokens` | `response.usage.input_tokens` | `20` |
| `gen_ai.usage.output_tokens` | `response.usage.output_tokens` | `10` |
| `gen_ai.usage.cache_read_tokens` | `response.usage.cache_read_input_tokens` | `0` |
| `gen_ai.usage.cache_write_tokens` | `response.usage.cache_creation_input_tokens` | `0` |

### Built-in Tool Attributes

Tool use is captured in `gen_ai.output.messages` as structured parts:

- Tool calls have `type: "tool_call"` with `builtin: true`
- Tool results have `type: "tool_call_response"` with `builtin: true`
- Tool names like `text_editor_code_execution` and `bash_code_execution` are preserved

**Sources:** [gateway/test/providers/anthropic.spec.ts.snap:34-112](), [gateway/test/providers/anthropic.spec.ts.snap:274-472](), [gateway/src/otel/attributes.ts:1-108]()

## Error Handling

The provider returns standardized errors for unsupported models:

```
404 PAIG does not support the model `unsupported-model-xyz` yet. We're working on it!
```

This error is generated by the `@pydantic/genai-prices` package when it cannot find pricing information for the requested model, indicating the model is not yet supported by the gateway.

**Sources:** [gateway/test/providers/anthropic.spec.ts:83-97]()

## Configuration Example

To configure an Anthropic provider in your gateway deployment:

```typescript
{
  providers: {
    'anthropic-main': {
      provider: 'anthropic',
      credentials: env.ANTHROPIC_API_KEY,
      // Optional: override base URL (defaults to https://api.anthropic.com)
      // baseUrl: 'https://custom-endpoint.example.com'
    }
  },
  providerMappings: {
    anthropic: ['anthropic-main']
  }
}
```

API keys can then access the provider using the `/anthropic/` URL prefix:

```bash
curl https://your-gateway.workers.dev/anthropic/v1/messages \
  -H "Authorization: Bearer paig_xxx" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

**Sources:** [gateway/test/providers/anthropic.spec.ts:7-26](), [deploy/example.config.ts]()

---

# Page: Google Vertex AI Provider

# Google Vertex AI Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [deploy/test/index.spec.ts.snap](deploy/test/index.spec.ts.snap)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/providers/google/index.ts](gateway/src/providers/google/index.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This document describes the Google Vertex AI provider integration in the Pydantic AI Gateway. The provider enables routing requests to Google's Vertex AI platform, supporting both native Google models and Anthropic models hosted on Vertex AI.

For information about the provider abstraction layer and base class functionality, see [Provider System](#5) and [DefaultProviderProxy](#5.1). For implementation details of other providers, see [Provider Integrations](#6).

---

## Overview

The Google Vertex AI provider (`GoogleVertexProvider`) is implemented in [gateway/src/providers/google/index.ts:7-148]() and extends the `DefaultProviderProxy` base class. It provides two distinct capabilities:

1. **Native Google Vertex AI API**: Access to Google's foundation models (Gemini, etc.)
2. **Anthropic-on-Vertex**: Access to Anthropic's Claude models hosted on Google's infrastructure

The provider handles OAuth2 authentication using Google service account credentials, dynamic URL construction based on project ID and region, and automatic API flavor detection.

**Sources:** [gateway/src/providers/google/index.ts:1-148]()

---

## Architecture

```mermaid
graph TB
    subgraph "Request Flow"
        Request["HTTP Request"]
        Gateway["gateway()"]
        Router["getProviderProxies()"]
    end
    
    subgraph "GoogleVertexProvider"
        GVP["GoogleVertexProvider"]
        PrepReq["prepRequest()"]
        ReqHeaders["requestHeaders()"]
        URL["url()"]
        IsStreaming["isStreaming()"]
        ModelAPIMethod["modelAPI()"]
        
        subgraph "API Flavor Detection"
            Flavor["flavor: 'default' | 'anthropic'"]
            GoogleAPI["GoogleAPI"]
            AnthropicAPI["AnthropicAPI"]
        end
    end
    
    subgraph "Authentication Module"
        AuthToken["authToken()"]
        GetSA["getServiceAccount()"]
        JWTSign["jwtSign()"]
        GetAccessToken["getAccessToken()"]
        KVCache["KV Cache<br/>gcp-auth:{hash}"]
    end
    
    subgraph "External Services"
        OAuthEndpoint["oauth2.googleapis.com/token"]
        VertexEndpoint["aiplatform.googleapis.com"]
    end
    
    Request --> Gateway
    Gateway --> Router
    Router --> GVP
    GVP --> PrepReq
    PrepReq --> Flavor
    GVP --> ReqHeaders
    ReqHeaders --> AuthToken
    AuthToken --> KVCache
    AuthToken --> GetSA
    GetSA --> JWTSign
    JWTSign --> GetAccessToken
    GetAccessToken --> OAuthEndpoint
    OAuthEndpoint --> AuthToken
    GVP --> URL
    GVP --> IsStreaming
    GVP --> ModelAPIMethod
    ModelAPIMethod --> Flavor
    Flavor --> GoogleAPI
    Flavor --> AnthropicAPI
    GVP --> VertexEndpoint
```

**Sources:** [gateway/src/providers/google/index.ts:1-148](), [gateway/src/providers/google/auth.ts:1-113]()

---

## Configuration

The Google Vertex AI provider requires specific configuration in the gateway's provider configuration:

| Configuration Field | Required | Description |
|-------------------|----------|-------------|
| `baseUrl` | Yes | Google Vertex AI endpoint URL (e.g., `https://europe-west4-aiplatform.googleapis.com`) |
| `credentials` | Yes | JSON string containing Google service account credentials |
| `injectCost` | Optional | Whether to inject cost estimates in responses |

**Example Configuration:**

```typescript
{
  "google-vertex": {
    baseUrl: "https://europe-west4-aiplatform.googleapis.com",
    credentials: JSON.stringify({
      client_email: "service-account@project.iam.gserviceaccount.com",
      private_key: "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
      project_id: "my-gcp-project"
    })
  }
}
```

**Sources:** [gateway/src/providers/google/index.ts:14-33](), [gateway/src/providers/google/auth.ts:27-44]()

---

## Authentication System

### OAuth2 Flow with Service Accounts

The Google Vertex AI provider uses OAuth2 authentication with JWT bearer tokens. The authentication flow is implemented in [gateway/src/providers/google/auth.ts:3-25]():

```mermaid
sequenceDiagram
    participant GVP as GoogleVertexProvider
    participant Auth as authToken()
    participant KV as KV Cache
    participant JWT as jwtSign()
    participant OAuth as oauth2.googleapis.com
    
    GVP->>Auth: requestHeaders()
    Auth->>KV: Check gcp-auth:{hash}
    
    alt Token Cached
        KV-->>Auth: Cached token
    else Token Not Cached
        Auth->>JWT: Generate JWT
        Note over JWT: RS256 signature with<br/>service account private key
        JWT-->>Auth: Signed JWT
        Auth->>OAuth: POST /token<br/>grant_type=jwt-bearer
        OAuth-->>Auth: access_token
        Auth->>KV: Cache token (3000s TTL)
    end
    
    Auth-->>GVP: Bearer token
    GVP->>GVP: Set Authorization header
```

**Sources:** [gateway/src/providers/google/auth.ts:3-105]()

### Service Account Credentials

The `getServiceAccount()` function [gateway/src/providers/google/auth.ts:27-44]() validates and parses service account credentials:

- **Required fields**: `client_email`, `private_key`, `project_id`
- **Validation**: Ensures all fields are strings
- **Error handling**: Returns `ProxyInvalidRequest` for invalid credentials

### Token Caching Strategy

Authentication tokens are cached in Cloudflare KV with the following parameters:

| Cache Parameter | Value | Description |
|----------------|-------|-------------|
| Cache Key | `gcp-auth:{SHA-1 hash of credentials}` | Unique key per service account |
| Cache TTL | 300s | Read-through cache timeout |
| Expiration TTL | 3000s | Token validity period (50 minutes) |

**Sources:** [gateway/src/providers/google/auth.ts:3-25]()

---

## URL Construction and Region Handling

### Region Extraction

The provider extracts the region from the `baseUrl` configuration using the `regionFromUrl()` function [gateway/src/providers/google/index.ts:156-159]():

| URL Pattern | Extracted Region |
|-------------|------------------|
| `https://aiplatform.googleapis.com` | `global` |
| `https://europe-west4-aiplatform.googleapis.com` | `europe-west4` |
| `https://us-central1-aiplatform.googleapis.com` | `us-central1` |

### Path Construction

The `url()` method [gateway/src/providers/google/index.ts:14-33]() constructs the full endpoint URL by:

1. Extracting the service account's `project_id`
2. Extracting the region from `baseUrl`
3. Calling `replacePath()` to generate the proper Vertex AI path

### Path Formats

The `replacePath()` method [gateway/src/providers/google/index.ts:63-93]() handles multiple path format variations:

```mermaid
graph TB
    Input["Request Path"]
    
    subgraph "Path Format Detection"
        Anthropic["v1/messages<br/>(Anthropic format)"]
        FullPath["/{version}/projects/{projectId}/<br/>locations/{region}/publishers/<br/>{publisher}/models/{model}:{api}"]
        ShortPath["/{version}/models/{model}:{api}"]
        PublisherPath["/{version}/publishers/<br/>{publisher}/models/{model}:{api}"]
    end
    
    subgraph "Output Generation"
        SetFlavor["Set flavor = 'anthropic'"]
        NormalizeVersion["Normalize version (default: v1)"]
        NormalizePublisher["Normalize publisher (default: google)"]
        ConstructPath["Construct full path with<br/>projectId and region"]
    end
    
    Input --> Anthropic
    Input --> FullPath
    Input --> ShortPath
    Input --> PublisherPath
    
    Anthropic --> SetFlavor
    Anthropic --> ConstructPath
    FullPath --> NormalizeVersion
    ShortPath --> NormalizeVersion
    PublisherPath --> NormalizeVersion
    NormalizeVersion --> NormalizePublisher
    NormalizePublisher --> ConstructPath
```

**Example Path Transformations:**

| Input Path | Output Path |
|-----------|-------------|
| `v1/messages` (with model in body) | `/v1/projects/{projectId}/locations/{region}/publishers/anthropic/models/{model}:streamRawPredict` |
| `v1/models/gemini-pro:generateContent` | `/v1/projects/{projectId}/locations/{region}/publishers/google/models/gemini-pro:generateContent` |
| `publishers/anthropic/models/claude-3-opus:streamRawPredict` | `/v1/projects/{projectId}/locations/{region}/publishers/anthropic/models/claude-3-opus:streamRawPredict` |

**Sources:** [gateway/src/providers/google/index.ts:14-93]()

---

## Dual API Support

### API Flavor Detection

The provider supports two distinct API flavors, detected during request processing:

```mermaid
graph LR
    PrepReq["prepRequest()"]
    
    subgraph "Detection Logic"
        CheckPath["Check path == 'v1/messages'"]
        CheckPublisher["Check publisher == 'anthropic'"]
    end
    
    subgraph "Flavor Setting"
        SetAnth["flavor = 'anthropic'"]
        SetDefault["flavor = 'default'"]
    end
    
    subgraph "ModelAPI Selection"
        AnthAPI["AnthropicAPI<br/>('google-vertex')"]
        GoogleAPI["GoogleAPI<br/>('google-vertex')"]
    end
    
    PrepReq --> CheckPath
    PrepReq --> CheckPublisher
    CheckPath -->|Yes| SetAnth
    CheckPublisher -->|Yes| SetAnth
    CheckPath -->|No| SetDefault
    CheckPublisher -->|No| SetDefault
    
    SetAnth --> AnthAPI
    SetDefault --> GoogleAPI
```

**Sources:** [gateway/src/providers/google/index.ts:35-45](), [gateway/src/providers/google/index.ts:67-93]()

### Native Google Vertex API

When `flavor = 'default'`, the provider uses `GoogleAPI` [gateway/src/api/google.ts]() which:

- Expects models in the URL path (e.g., `/models/gemini-pro:generateContent`)
- Uses the `usageMetadata` field for token counting [gateway/src/providers/google/index.ts:8]()
- Supports standard Vertex AI request/response formats

### Anthropic-on-Vertex API

When `flavor = 'anthropic'`, the provider:

1. Extracts the `model` field from the request body [gateway/src/providers/google/index.ts:107-111]()
2. Removes the `model` field before forwarding to Vertex (not expected by the API) [gateway/src/providers/google/index.ts:113-114]()
3. Always uses the `streamRawPredict` action (handles both streaming and non-streaming) [gateway/src/providers/google/index.ts:69]()
4. Uses `AnthropicAPI` for usage extraction and OpenTelemetry attributes [gateway/src/providers/google/index.ts:40-41]()

**Sources:** [gateway/src/providers/google/index.ts:35-45](), [gateway/src/providers/google/index.ts:95-128]()

---

## Request Processing

### prepRequest Method

The `prepRequest()` method [gateway/src/providers/google/index.ts:95-128]() performs the following operations:

```mermaid
flowchart TD
    Start["prepRequest()"]
    ParseJSON["Parse request body JSON"]
    CheckPath{"Path == 'v1/messages'?"}
    
    subgraph "Anthropic Path Processing"
        SetAnthFlavor["Set flavor = 'anthropic'"]
        ExtractModel["Extract model from body"]
        DeleteModel["Delete model field"]
        ReturnAnth["Return with model in requestModel"]
    end
    
    subgraph "Standard Path Processing"
        ExtractFromPath["Extract model from path regex"]
        ReturnStandard["Return with model from path"]
    end
    
    Start --> ParseJSON
    ParseJSON --> CheckPath
    CheckPath -->|Yes| SetAnthFlavor
    SetAnthFlavor --> ExtractModel
    ExtractModel --> DeleteModel
    DeleteModel --> ReturnAnth
    
    CheckPath -->|No| ExtractFromPath
    ExtractFromPath --> ReturnStandard
```

**Key Operations:**

1. **JSON Parsing**: Parses request body text into a structured object
2. **Path Analysis**: Determines if the request is for Anthropic or native Google API
3. **Model Extraction**: Gets model identifier from body (Anthropic) or path (Google)
4. **Body Modification**: For Anthropic requests, removes the `model` field to comply with Vertex API requirements

**Sources:** [gateway/src/providers/google/index.ts:95-128]()

---

## Streaming Support

### Stream Detection

The provider overrides the `isStreaming()` method [gateway/src/providers/google/index.ts:130-137]() to handle streaming differently based on API flavor:

| Flavor | Stream Detection Logic |
|--------|------------------------|
| `anthropic` | Checks for `stream: true` in request body |
| `default` | Uses parent class logic (checks response `Content-Type` header) |

The `shouldStream` field [gateway/src/providers/google/index.ts:12]() is set during this detection and used by the base class for response processing.

**Sources:** [gateway/src/providers/google/index.ts:12](), [gateway/src/providers/google/index.ts:130-137]()

---

## Implementation Details

### Class Structure

```mermaid
classDiagram
    class DefaultProviderProxy {
        <<abstract>>
        +dispatch()
        +prepRequest()
        +requestHeaders()
        +url()
        +isStreaming()
        #modelAPI()
    }
    
    class GoogleVertexProvider {
        -flavor: 'default' | 'anthropic'
        -shouldStream: boolean
        -usageField: 'usageMetadata'
        -requestModel: string
        +url() string | ProxyInvalidRequest
        +prepRequest() PrepRequestResult
        +requestHeaders() ProxyInvalidRequest | null
        +apiFlavor() string
        #modelAPI() ModelAPI
        #isStreaming() boolean
        -replacePath() string | null
    }
    
    class ModelAPI {
        <<interface>>
        +extractUsage()
        +extractOtelAttributes()
    }
    
    class GoogleAPI {
        +providerName: 'google-vertex'
    }
    
    class AnthropicAPI {
        +providerName: 'google-vertex'
    }
    
    DefaultProviderProxy <|-- GoogleVertexProvider
    GoogleVertexProvider ..> ModelAPI
    ModelAPI <|.. GoogleAPI
    ModelAPI <|.. AnthropicAPI
```

**Sources:** [gateway/src/providers/google/index.ts:7-148](), [gateway/src/providers/default.ts]()

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `flavor` | `'default' \| 'anthropic'` | Tracks which API format is being used |
| `shouldStream` | `boolean` | Indicates if response should be streamed |
| `usageField` | `'usageMetadata'` | Field name for usage data in Google responses |
| `requestModel` | `string \| undefined` | Extracted model identifier |

**Sources:** [gateway/src/providers/google/index.ts:8-12]()

### Method Override Summary

| Method | Override Purpose |
|--------|------------------|
| `url()` | Construct Vertex AI endpoint with project ID and region |
| `prepRequest()` | Extract model and handle Anthropic body modifications |
| `requestHeaders()` | Add OAuth2 bearer token via `authToken()` |
| `isStreaming()` | Detect streaming based on API flavor |
| `modelAPI()` | Return appropriate `ModelAPI` implementation |
| `apiFlavor()` | Return current flavor for observability |

**Sources:** [gateway/src/providers/google/index.ts:7-148]()

---

## Error Handling

The provider returns `ProxyInvalidRequest` objects (containing an `error` field) for various failure scenarios:

| Error Scenario | Error Message Pattern |
|----------------|----------------------|
| Missing `baseUrl` | `"baseUrl is required for the Google Provider"` |
| Invalid service account JSON | `"provider credentials are not valid JSON: {error}"` |
| Missing service account field | `"{field} should be a string, not {type}"` |
| Region extraction failure | `"Unable to extract region from URL"` |
| Path parsing failure | `"Unable to parse path"` |
| Model not in path | `"unable to find model in path"` |
| Model not in Anthropic body | `"model not found in Anthropic request body"` |
| Token fetch failure | `"Failed to get GCP access token, response:\n{status}: {text}"` |

**Sources:** [gateway/src/providers/google/index.ts:17-31](), [gateway/src/providers/google/index.ts:108](), [gateway/src/providers/google/index.ts:126](), [gateway/src/providers/google/auth.ts:27-104]()

---

## Usage Example

### Configuration Setup

```typescript
// In config.ts
export const config = {
  providers: {
    "google-vertex": {
      baseUrl: "https://europe-west4-aiplatform.googleapis.com",
      credentials: JSON.stringify({
        client_email: "my-sa@project.iam.gserviceaccount.com",
        private_key: "-----BEGIN PRIVATE KEY-----\n...",
        project_id: "my-project-id"
      }),
      injectCost: true
    }
  },
  // ... other config
}
```

### Making Requests

**Native Google API (Gemini):**
```http
POST /google-vertex/v1/models/gemini-pro:generateContent
Authorization: Bearer paig_xxx
Content-Type: application/json

{
  "contents": [{"role": "user", "parts": [{"text": "Hello"}]}]
}
```

**Anthropic-on-Vertex (Claude):**
```http
POST /google-vertex/v1/messages
Authorization: Bearer paig_xxx
Content-Type: application/json

{
  "model": "claude-3-5-sonnet@20240620",
  "messages": [{"role": "user", "content": "Hello"}],
  "max_tokens": 1024
}
```

**Sources:** [gateway/src/providers/google/index.ts:95-128]()

---

# Page: Other Providers

# Other Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/providers/default.ts](gateway/src/providers/default.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document covers the Groq and AWS Bedrock provider integrations in the Pydantic AI Gateway. These providers extend the base `DefaultProviderProxy` class to support their specific API formats and authentication mechanisms. For documentation on OpenAI, Anthropic, and Google Vertex AI providers, see [OpenAI Provider](#6.1), [Anthropic Provider](#6.2), and [Google Vertex AI Provider](#6.3). For details on the base provider abstraction, see [DefaultProviderProxy](#5.1).

## Supported Providers

The gateway currently supports two additional AI providers beyond the major three:

| Provider ID | Provider Name | Authentication Method | Streaming Format |
|-------------|---------------|----------------------|------------------|
| `groq` | Groq | Bearer Token (API Key) | Server-Sent Events (SSE) |
| `bedrock` | AWS Bedrock | AWS Signature V4 | Amazon EventStream |

**Sources:** [gateway/src/types.ts:41-51]()

## Provider Registration

Both Groq and Bedrock are registered as valid provider IDs in the gateway's type system. The `ProviderID` type union and validation function ensure only recognized providers can be configured:

```typescript
export type ProviderID = 'groq' | 'openai' | 'google-vertex' | 'anthropic' | 'test' | 'bedrock'

export function guardProviderID(id: string): id is ProviderID {
  return id in providerIds
}
```

**Sources:** [gateway/src/types.ts:41-57]()

## Provider Architecture

```mermaid
graph TB
    subgraph "Base Provider System"
        Default["DefaultProviderProxy<br/>(Abstract Base)"]
        
        subgraph "Core Template Methods"
            PrepReq["prepRequest()<br/>Parse & Validate"]
            Headers["requestHeaders()<br/>Authentication"]
            URL["url()<br/>Endpoint Construction"]
            Extract["extractUsage()<br/>Cost Calculation"]
            Stream["dispatchStreaming()<br/>Stream Processing"]
        end
    end
    
    subgraph "Groq Provider"
        GroqImpl["GroqProvider"]
        GroqAuth["Bearer Token Auth"]
        GroqSSE["SSE Streaming"]
        GroqBase["Groq API BaseURL"]
    end
    
    subgraph "Bedrock Provider"
        BedrockImpl["BedrockProvider"]
        BedrockAuth["AWS SigV4 Auth"]
        BedrockEventStream["EventStream Parsing"]
        BedrockBase["AWS Bedrock BaseURL"]
    end
    
    Default --> PrepReq
    Default --> Headers
    Default --> URL
    Default --> Extract
    Default --> Stream
    
    Default -.extends.-> GroqImpl
    Default -.extends.-> BedrockImpl
    
    GroqImpl --> GroqAuth
    GroqImpl --> GroqSSE
    GroqImpl --> GroqBase
    
    BedrockImpl --> BedrockAuth
    BedrockImpl --> BedrockEventStream
    BedrockImpl --> BedrockBase
    
    Stream --> GroqSSE
    Stream --> BedrockEventStream
```

**Sources:** [gateway/src/providers/default.ts:107-287]()

## Groq Provider

### Overview

The Groq provider implements integration with Groq's fast inference API. It follows the standard OpenAI-compatible API format, using Bearer token authentication and Server-Sent Events (SSE) for streaming responses.

### Authentication

Groq uses the standard Bearer token authentication pattern implemented in the base class:

```typescript
protected async requestHeaders(headers: Headers): Promise<ProxyInvalidRequest | null> {
  headers.set('Authorization', `Bearer ${this.providerProxy.credentials}`)
  return null
}
```

The `credentials` field in the `ProviderProxy` configuration should contain the Groq API key.

**Sources:** [gateway/src/providers/default.ts:198-201]()

### Streaming Support

Groq responses use the standard SSE (Server-Sent Events) format, which is automatically detected and processed by the base provider's streaming logic:

```typescript
protected isStreaming(responseHeaders: Headers, requestBodyData: JsonData): boolean {
  return (
    responseHeaders.get('content-type')?.toLowerCase().startsWith('text/event-stream') ||
    responseHeaders.get('content-type')?.toLowerCase().startsWith('application/vnd.amazon.eventstream') ||
    ('stream' in requestBodyData && requestBodyData.stream === true)
  )
}
```

**Sources:** [gateway/src/providers/default.ts:552-558]()

### Configuration Example

```typescript
{
  providerId: 'groq',
  baseUrl: 'https://api.groq.com/openai/v1',
  credentials: 'gsk_...',
  injectCost: true,
  disableKey: true
}
```

## AWS Bedrock Provider

### Overview

AWS Bedrock provides access to foundation models from various providers (Anthropic Claude, Amazon Titan, etc.). It uses AWS Signature V4 authentication and a custom EventStream format for streaming responses.

### EventStream Format

Unlike standard SSE, Bedrock uses the Amazon EventStream binary format with length-prefixed messages. The gateway includes specialized parsing logic for this format:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "BedrockProvider"
    participant Parser as "parseAmazonEventStream"
    participant Codec as "EventStreamCodec"
    participant Stream as "Response Body"
    
    Client->>Gateway: "POST with stream=true"
    Gateway->>Stream: "Fetch response"
    Stream->>Parser: "ReadableStream chunks"
    
    loop "For each chunk"
        Parser->>Parser: "Append to buffer"
        Parser->>Parser: "Read 4-byte length"
        
        alt "Complete message in buffer"
            Parser->>Codec: "decode(buffer)"
            Codec-->>Parser: "Message with body"
            Parser->>Parser: "JSON.parse(body)"
            Parser-->>Gateway: "yield JsonData"
        else "Incomplete message"
            Note over Parser: "Keep buffering"
        end
    end
    
    Gateway->>Client: "Stream events to client"
```

**Sources:** [gateway/src/providers/default.ts:520-550]()

### EventStream Parsing Implementation

The EventStream parser handles binary message frames with length prefixes:

```typescript
protected async *parseAmazonEventStream(stream: ReadableStream<Uint8Array>): AsyncIterable<JsonData> {
  const encoder = new TextEncoder()
  const codec = new EventStreamCodec((str) => str, encoder.encode)
  const decoder = new TextDecoder()
  let buffer = new Uint8Array(0)

  for await (const chunk of stream) {
    // Append incoming chunk to buffer since messages can span multiple network chunks
    const combined = new Uint8Array(buffer.length + chunk.length)
    combined.set(buffer, 0)
    combined.set(chunk, buffer.length)
    buffer = combined

    // Extract complete messages from buffer (eventstream format: 4-byte length prefix + message data)
    while (buffer.length >= 4) {
      const messageLength = new DataView(buffer.buffer, buffer.byteOffset).getUint32(0, false)
      if (buffer.length < messageLength) break

      try {
        const message = codec.decode(buffer.subarray(0, messageLength))
        if (message.body?.length > 0) {
          yield JSON.parse(decoder.decode(message.body))
        }
        buffer = buffer.subarray(messageLength)
      } catch (error) {
        logfire.reportError('Error parsing Amazon EventStream', error as Error)
        break
      }
    }
  }
}
```

**Key characteristics:**
- **Binary Format**: Uses length-prefixed binary frames instead of text-based SSE
- **Buffering**: Messages may span multiple network chunks, requiring careful buffer management
- **4-byte Length Prefix**: Each message starts with a big-endian uint32 indicating total message length
- **Error Handling**: Parsing errors break the stream to prevent corrupt data from propagating

**Sources:** [gateway/src/providers/default.ts:520-550]()

## Common Provider Features

Both Groq and Bedrock inherit all standard features from `DefaultProviderProxy`:

### Cost Calculation

All providers integrate with `@pydantic/genai-prices` to calculate request costs:

```typescript
protected async extractUsage(response: Response): Promise<ProcessResponse | ProxyInvalidRequest> {
  const bodyText = await response.text()
  const responseBody = JSON.parse(bodyText) as unknown as JsonData
  const provider = this.usageProvider()
  
  let { model: responseModel, usage } = extractUsage(provider, responseBody, this.apiFlavor())
  const price = calcPrice(usage, responseModel, { provider })
  
  if (price) {
    return { responseBody, responseModel, usage, cost: price.total_price }
  } else {
    return { error: 'Unable to calculate spend' }
  }
}
```

**Sources:** [gateway/src/providers/default.ts:227-255]()

### OpenTelemetry Integration

Both providers automatically generate OpenTelemetry spans with GenAI semantic conventions:

| Attribute Category | Examples | Purpose |
|-------------------|----------|---------|
| HTTP Attributes | `http.request.method`, `http.response.status_code` | Request/response metadata |
| GenAI Attributes | `gen_ai.request.model`, `gen_ai.usage.input_tokens` | Model and token usage |
| Cost Attributes | `gen_ai.usage.cost` | Estimated request cost |

**Sources:** [gateway/src/providers/default.ts:444-453]()

### Spending Limit Enforcement

The gateway checks spending limits before dispatching to any provider:

```typescript
// Validate that it's possible to calculate the price for the request model.
if (requestModel && this.providerProxy.disableKey) {
  const price = calcPrice({ input_tokens: 0, output_tokens: 0 }, requestModel, { provider: this.usageProvider() })
  if (!price) {
    return { modelNotFound: true, requestModel }
  }
}
```

**Sources:** [gateway/src/providers/default.ts:324-330]()

### Middleware Support

Both providers support the middleware chain for custom request processing:

```typescript
async dispatch(): Promise<...> {
  const layers = this.middlewares.reduceRight(
    (next, middleware) => middleware.dispatch(next),
    (proxy: DefaultProviderProxy) => proxy.dispatchInner(),
  )
  return await layers(this)
}
```

**Sources:** [gateway/src/providers/default.ts:274-287]()

## Provider Configuration Fields

All providers support the standard `ProviderProxy` configuration interface:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `providerId` | `'groq' \| 'bedrock'` | Yes | Determines which provider implementation to use |
| `baseUrl` | `string` | Yes | API endpoint URL for the provider |
| `credentials` | `string` | Yes | API key or authentication credentials |
| `injectCost` | `boolean` | Yes | Whether to inject cost estimates into response `usage` field |
| `profile` | `string` | No | Identifier when multiple instances of same provider exist |
| `disableKey` | `boolean` | No | Whether to disable API key on cost calculation failure (default: `true`) |
| `isBuiltIn` | `boolean` | No | Whether provider is platform-managed |

**Sources:** [gateway/src/types.ts:59-81]()

## Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "gatewayFetch"
    participant Provider as "GroqProvider / BedrockProvider"
    participant API as "External API"
    participant Prices as "@pydantic/genai-prices"
    participant DB as "D1 Database"
    
    Client->>Gateway: "POST /groq/v1/chat/completions"
    Gateway->>Provider: "dispatch()"
    
    Provider->>Provider: "prepRequest()"
    Note over Provider: "Parse JSON, extract model"
    
    Provider->>Prices: "calcPrice() validation"
    Note over Provider: "Check model pricing exists"
    
    Provider->>Provider: "requestHeaders()"
    Note over Provider: "Set Authorization header"
    
    Provider->>API: "fetch(url, { method, headers, body })"
    API-->>Provider: "Response (streaming or JSON)"
    
    alt "Streaming Response"
        Provider->>Provider: "dispatchStreaming()"
        Provider->>Client: "Stream events"
        Provider->>Provider: "processChunks() async"
        Provider->>Prices: "calcPrice(usage, model)"
        Provider->>DB: "Record spend"
    else "Standard Response"
        Provider->>Provider: "extractUsage()"
        Provider->>Prices: "extractUsage() + calcPrice()"
        Provider->>DB: "Record spend"
        Provider->>Client: "JSON response + cost header"
    end
```

**Sources:** [gateway/src/providers/default.ts:274-403]()

## Error Handling

Both providers inherit error handling from the base class:

### Model Not Found

If a model's pricing cannot be calculated, the gateway returns a model not found error:

```typescript
if (requestModel && this.providerProxy.disableKey) {
  const price = calcPrice({ input_tokens: 0, output_tokens: 0 }, requestModel, { provider: this.usageProvider() })
  if (!price) {
    return { modelNotFound: true, requestModel }
  }
}
```

### Key Disabling

When `disableKey: true`, the gateway will disable API keys that generate responses with uncalculable costs:

```typescript
if ('error' in processResponse) {
  return { ...processResponse, disableKey: this.disableKey(), requestModel }
}
```

**Sources:** [gateway/src/providers/default.ts:324-330](), [gateway/src/providers/default.ts:378-381]()

## Testing Support

Both providers are tested using the VCR (Video Cassette Recorder) proxy system, which records real API interactions to YAML cassettes for deterministic replay. For details on testing infrastructure, see [VCR Proxy](#9.2) and [Integration Testing](#9.3).

**Sources:** [gateway/src/providers/default.ts:1-587]()

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/package.json](gateway/package.json)
- [gateway/src/otel/attributes.ts](gateway/src/otel/attributes.ts)
- [gateway/src/providers/anthropic.ts](gateway/src/providers/anthropic.ts)
- [package-lock.json](package-lock.json)

</details>



## Purpose and Scope

This document provides an overview of the observability system in the Pydantic AI Gateway. The gateway captures detailed telemetry for every AI provider request using OpenTelemetry (OTel), enabling monitoring, debugging, and cost analysis of AI API usage.

For detailed information on configuring OpenTelemetry exporters and span creation, see [OpenTelemetry Integration](#7.1). For specifics on GenAI semantic conventions and attribute extraction, see [GenAI Semantic Conventions](#7.2).

## Overview

The observability system is built on OpenTelemetry standards and generates distributed traces for every request processed by the gateway. Each trace captures:

- **HTTP-level details**: Request/response headers, status codes, URLs
- **GenAI-specific metrics**: Model names, token usage, costs, prompts, and completions
- **Custom metadata**: Project/user/key identifiers, provider routing decisions, timing information

All telemetry is exported to an observability backend (typically Logfire) via OTLP/HTTP protocol, enabling real-time monitoring and historical analysis of AI API usage patterns.

**Sources**: High-level diagrams (Diagram 5), [gateway/package.json:10-18]()

## Architecture

The observability system is integrated throughout the request lifecycle, from authentication through provider dispatch to response handling.

### Component Integration

```mermaid
graph TB
    subgraph "Gateway Request Flow"
        Entry["gatewayFetch<br/>gateway/src/index.ts"]
        Auth["apiKeyAuth<br/>gateway/src/auth.ts"]
        Dispatch["dispatch()<br/>DefaultProviderProxy"]
    end
    
    subgraph "Observability Components"
        SpanCreator["genAiOtelAttributes()<br/>gateway/src/otel/attributes.ts"]
        AttrExtractor["GenAIAttributesExtractor<br/>gateway/src/otel/attributes.ts"]
        GenAIAPI["ModelAPI<br/>gateway/src/api/"]
    end
    
    subgraph "OpenTelemetry SDK"
        OtelAPI["@opentelemetry/api<br/>Span, Tracer"]
        OtelExporter["@opentelemetry/exporter-trace-otlp-http<br/>OTLPTraceExporter"]
        OtelResources["@opentelemetry/resources<br/>Resource"]
    end
    
    subgraph "External Systems"
        LogfireCollector["Logfire Collector<br/>OTLP/HTTP endpoint"]
    end
    
    Entry --> Auth
    Auth --> Dispatch
    Dispatch --> SpanCreator
    SpanCreator --> AttrExtractor
    AttrExtractor --> GenAIAPI
    
    SpanCreator --> OtelAPI
    OtelAPI --> OtelExporter
    OtelExporter --> OtelResources
    OtelResources --> LogfireCollector
    
    GenAIAPI -.->|"extractOtelAttributes()"| AttrExtractor
    
    style SpanCreator fill:#f9f9f9
    style OtelAPI fill:#f9f9f9
    style LogfireCollector fill:#f9f9f9
```

**Sources**: [gateway/src/otel/attributes.ts:5-44](), [gateway/package.json:10-15]()

### Telemetry Data Flow

```mermaid
sequenceDiagram
    participant Request as "Client Request"
    participant Provider as "DefaultProviderProxy<br/>dispatch()"
    participant API as "ModelAPI<br/>extractOtelAttributes()"
    participant Attrs as "genAiOtelAttributes()<br/>attributes.ts"
    participant Span as "OTel Span"
    participant Exporter as "OTLPTraceExporter"
    participant Collector as "Logfire"
    
    Request->>Provider: POST /openai/chat/completions
    Provider->>Provider: prepRequest()
    Note over Provider: Parse request body
    
    Provider->>API: Forward to provider
    API-->>Provider: Response + Usage
    
    Provider->>API: extractOtelAttributes(req, resp)
    API-->>Provider: GenAIAttributes
    
    Provider->>Attrs: genAiOtelAttributes(result, provider)
    Note over Attrs: Combine HTTP + GenAI attributes
    Attrs-->>Provider: [spanName, attributes, level]
    
    Provider->>Span: createSpan(spanName, attributes)
    Note over Span: Record timing, model, tokens,<br/>cost, prompts, responses
    
    Span->>Exporter: export()
    Note over Exporter: OTLP/HTTP protocol
    
    Exporter->>Collector: POST spans
    Note over Collector: Store for analysis
```

**Sources**: [gateway/src/otel/attributes.ts:5-63](), high-level diagram (Diagram 3)

## Key Components

### Span Attribute Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `genAiOtelAttributes()` | [gateway/src/otel/attributes.ts:5-44]() | Creates span name and attribute set from proxy result |
| `attributesFromRequest()` | [gateway/src/otel/attributes.ts:46-54]() | Extracts HTTP-level attributes from Request object |
| `attributesFromResponse()` | [gateway/src/otel/attributes.ts:56-63]() | Extracts HTTP-level attributes from Response object |

### Type Definitions

| Type | Location | Purpose |
|------|----------|---------|
| `GenAIAttributes` | [gateway/src/otel/attributes.ts:68-93]() | Interface defining GenAI semantic convention attributes |
| `GenAIAttributesExtractor` | [gateway/src/otel/attributes.ts:95-107]() | Interface for extracting attributes from request/response bodies |
| `Attributes` | Referenced from `@opentelemetry/api` | Key-value pairs for span attributes |

**Sources**: [gateway/src/otel/attributes.ts:1-108]()

## Attribute Categories

The gateway captures three primary categories of telemetry attributes:

### HTTP Attributes

Standard HTTP semantic conventions captured from the request/response cycle:

- `http.request.method` - HTTP method (GET, POST, etc.)
- `url.full` - Complete request URL
- `http.request.header.*` - All request headers (prefixed)
- `http.response.status_code` - Response status code
- `http.response.header.*` - All response headers (prefixed)
- `http.request.body.text` - Full request body (for non-streaming)
- `http.response.body.text` - Full response body (for non-streaming)

**Sources**: [gateway/src/otel/attributes.ts:46-63]()

### GenAI Attributes

Standardized attributes following OpenTelemetry GenAI semantic conventions:

| Attribute | Type | Description |
|-----------|------|-------------|
| `gen_ai.system` | `string` | Provider identifier (e.g., "openai", "anthropic") |
| `gen_ai.operation.name` | `string` | Operation type (typically "chat") |
| `gen_ai.request.model` | `string` | Model requested by client |
| `gen_ai.response.model` | `string` | Actual model used by provider |
| `gen_ai.usage.input_tokens` | `number` | Input tokens consumed |
| `gen_ai.usage.output_tokens` | `number` | Output tokens generated |
| `gen_ai.usage.cache_read_tokens` | `number` | Tokens read from cache (e.g., Anthropic prompt caching) |
| `gen_ai.usage.cache_write_tokens` | `number` | Tokens written to cache |
| `gen_ai.usage.input_audio_tokens` | `number` | Input audio tokens (multimodal models) |
| `gen_ai.usage.output_audio_tokens` | `number` | Output audio tokens (multimodal models) |
| `gen_ai.request.temperature` | `number` | Sampling temperature parameter |
| `gen_ai.request.max_tokens` | `number` | Maximum tokens to generate |
| `gen_ai.request.top_p` | `number` | Top-p sampling parameter |
| `gen_ai.request.top_k` | `number` | Top-k sampling parameter |
| `gen_ai.response.id` | `string` | Provider's response identifier |
| `gen_ai.response.finish_reasons` | `string[]` | Completion finish reasons |
| `gen_ai.input.messages` | `InputMessages` | Structured prompt messages |
| `gen_ai.output.messages` | `OutputMessages` | Structured completion messages |
| `gen_ai.system_instructions` | `TextPart[]` | System instructions/prompts |

**Sources**: [gateway/src/otel/attributes.ts:68-93](), OpenTelemetry GenAI semantic conventions

### Custom Attributes

Provider-specific attributes extracted by individual `ModelAPI` implementations. Each provider's `ModelAPI` class (e.g., `OpenAIAPI`, `AnthropicAPI`) implements extraction logic for its specific response format.

**Sources**: [gateway/src/api/]() (various provider implementations)

## Span Creation Flow

```mermaid
graph TB
    subgraph "Provider Proxy"
        DispatchStart["dispatch() entry"]
        PrepRequest["prepRequest()<br/>Parse request body"]
        CallProvider["Forward to AI provider"]
        ReceiveResp["Receive response"]
        ExtractUsage["extractUsage()<br/>ModelAPI"]
    end
    
    subgraph "Attribute Generation"
        BuildResult["Build ProxySuccess/<br/>ProxyInvalidRequest"]
        GenAttrs["genAiOtelAttributes()<br/>returns [spanName, attributes, level]"]
        
        subgraph "Attribute Sources"
            HTTPAttrs["HTTP request/response"]
            GenAIAttrs["GenAI usage/model info"]
            OtelAttrs["Provider-specific attributes<br/>from ModelAPI"]
        end
    end
    
    subgraph "OpenTelemetry"
        CreateSpan["Create span with attributes"]
        ExportSpan["Export via OTLPTraceExporter"]
    end
    
    DispatchStart --> PrepRequest
    PrepRequest --> CallProvider
    CallProvider --> ReceiveResp
    ReceiveResp --> ExtractUsage
    
    ExtractUsage --> BuildResult
    BuildResult --> GenAttrs
    
    HTTPAttrs --> GenAttrs
    GenAIAttrs --> GenAttrs
    OtelAttrs --> GenAttrs
    
    GenAttrs --> CreateSpan
    CreateSpan --> ExportSpan
    
    style GenAttrs fill:#f9f9f9
    style CreateSpan fill:#f9f9f9
```

**Sources**: [gateway/src/otel/attributes.ts:5-44](), [gateway/src/providers/default.ts]() (dispatch method)

## Error Handling

When requests fail or are invalid, the observability system captures error information:

- For invalid requests (`ProxyInvalidRequest`):
  - Span name includes "invalid request" and error message
  - `error` attribute contains the error description
  - Span level set to `'error'`
  - Request model captured if parseable

- For provider errors (HTTP 4xx/5xx):
  - Full HTTP response status and body captured
  - Standard HTTP error attributes included
  - Retry attempts logged as separate spans (if failover occurs)

**Sources**: [gateway/src/otel/attributes.ts:37-42]()

## Dependencies

The observability system relies on the following npm packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `@opentelemetry/api` | ^1.9.0 | Core OpenTelemetry API (Span, Tracer, Context) |
| `@opentelemetry/exporter-trace-otlp-http` | ^0.203.0 | OTLP/HTTP trace exporter |
| `@opentelemetry/resources` | ^2.0.1 | Resource attributes (service name, version, etc.) |
| `@pydantic/logfire-api` | ^0.9.0 | Logfire-specific integrations |

**Sources**: [gateway/package.json:11-15]()

## Related Documentation

- [OpenTelemetry Integration](#7.1) - Detailed configuration and span creation mechanics
- [GenAI Semantic Conventions](#7.2) - Comprehensive attribute extraction and structured data formats
- [Provider System](#5) - How providers integrate with observability
- [DefaultProviderProxy](#5.1) - Base class implementing telemetry capture

---

# Page: OpenTelemetry Integration

# OpenTelemetry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/otel/attributes.ts](gateway/src/otel/attributes.ts)
- [gateway/src/providers/anthropic.ts](gateway/src/providers/anthropic.ts)

</details>



This document explains how the Pydantic AI Gateway integrates with OpenTelemetry to provide distributed tracing and observability for AI provider requests. It covers trace generation, attribute capture, GenAI semantic conventions, and exporter configuration.

For details about GenAI semantic conventions and attribute schemas, see [GenAI Semantic Conventions](#7.2). For information about the provider proxy system that generates traces, see [DefaultProviderProxy](#5.1).

---

## Overview

The gateway generates OpenTelemetry spans for every proxied request to AI providers. Each span captures:

- **HTTP attributes**: Request method, URL, headers, response status
- **GenAI attributes**: Model names, token usage, finish reasons, message content
- **Custom attributes**: Cost estimates, provider-specific metadata
- **Error information**: Invalid requests, rate limits, provider errors

Traces are exported via OTLP/HTTP to observability backends like Logfire, enabling cost analysis, performance monitoring, and debugging.

**Trace Generation Architecture**

```mermaid
graph TB
    Request["Client Request"]
    Gateway["gatewayFetch"]
    Auth["apiKeyAuth"]
    Router["getProviderProxies"]
    Proxy["DefaultProviderProxy.dispatch"]
    GenAttrs["genAiOtelAttributes"]
    AttrReq["attributesFromRequest"]
    AttrResp["attributesFromResponse"]
    Exporter["OTelExporter"]
    Collector["OTLP/HTTP Collector<br/>(Logfire)"]
    
    Request --> Gateway
    Gateway --> Auth
    Auth --> Router
    Router --> Proxy
    
    Proxy --> GenAttrs
    Proxy --> AttrReq
    Proxy --> AttrResp
    
    GenAttrs --> Exporter
    AttrReq --> Exporter
    AttrResp --> Exporter
    
    Exporter -->|"POST /v1/traces"| Collector
    
    AttrReq -.->|"extracts from"| Request
    AttrResp -.->|"extracts from"| Response["Provider Response"]
    Proxy --> Response
```

Sources: [gateway/src/otel/attributes.ts:46-63](), [deploy/test/index.spec.ts:40-52]()

---

## Configuration

OpenTelemetry is configured per-project in the deployment configuration. Each project can have its own OTel settings, including separate write tokens for different observability backends.

### Project OTel Configuration

**Configuration Structure**

```mermaid
graph LR
    Config["Config Object"]
    Projects["projects: Record<number, Project>"]
    Project["Project"]
    OTel["otel?: OTelConfig"]
    WriteToken["writeToken: string"]
    BaseUrl["baseUrl?: string"]
    Protocol["exporterProtocol?: string"]
    
    Config --> Projects
    Projects --> Project
    Project --> OTel
    OTel --> WriteToken
    OTel --> BaseUrl
    OTel --> Protocol
    
    WriteToken -.->|"e.g."| TokenEx["'pylf_...'"]
    BaseUrl -.->|"default"| UrlEx["'https://logfire.pydantic.dev'"]
    Protocol -.->|"default"| ProtEx["'http/json'"]
```

The `otel` configuration object accepts:

| Property | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `writeToken` | `string` | Yes | - | Authentication token for OTel collector |
| `baseUrl` | `string` | No | `'https://logfire.pydantic.dev'` | OTel collector endpoint |
| `exporterProtocol` | `string` | No | `'http/json'` | OTLP protocol (`'http/json'` or `'http/protobuf'`) |

**Example Configuration**

```typescript
projects: {
  1: {
    name: 'production',
    otel: {
      writeToken: 'pylf_prod_token_xyz123',
      baseUrl: 'https://logfire.pydantic.dev',
      exporterProtocol: 'http/json'
    },
    users: { /* ... */ }
  }
}
```

Sources: [deploy/example.config.ts:18-21](), [deploy/test.config.ts:10]()

### Multiple Projects with Different OTel Backends

Each project can send traces to different observability backends by configuring separate `otel` objects:

```typescript
projects: {
  1: {
    name: 'production',
    otel: {
      writeToken: 'pylf_prod_token',
      baseUrl: 'https://logfire.pydantic.dev'
    }
  },
  2: {
    name: 'development',
    otel: {
      writeToken: 'custom_dev_token',
      baseUrl: 'https://custom-otel-collector.example.com',
      exporterProtocol: 'http/protobuf'
    }
  }
}
```

Projects without `otel` configuration will not export traces.

Sources: [deploy/example.config.ts:14-36]()

---

## Trace Generation

Traces are generated by `DefaultProviderProxy` during request dispatch. The trace generation happens after the provider returns a response (or error), capturing the full request-response lifecycle.

### Trace Generation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Proxy as DefaultProviderProxy.dispatch
    participant Provider as AI Provider
    participant GenAttrs as genAiOtelAttributes
    participant ReqAttrs as attributesFromRequest
    participant RespAttrs as attributesFromResponse
    participant Exporter as OTelExporter
    
    Client->>Proxy: Request with API key
    Proxy->>Proxy: "prepRequest()<br/>Extract model, body"
    Proxy->>Provider: "Forward request"
    Provider-->>Proxy: "Response or Error"
    
    alt Success
        Proxy->>Proxy: "extractUsage()<br/>Calculate cost"
        Proxy->>GenAttrs: "Generate GenAI attributes"
        GenAttrs-->>Proxy: "Span name + attributes"
    else Invalid Request
        Proxy->>GenAttrs: "Generate error attributes"
        GenAttrs-->>Proxy: "Error span + attributes"
    end
    
    Proxy->>ReqAttrs: "Extract HTTP request attrs"
    ReqAttrs-->>Proxy: "http.request.* attributes"
    
    Proxy->>RespAttrs: "Extract HTTP response attrs"
    RespAttrs-->>Proxy: "http.response.* attributes"
    
    Proxy->>Exporter: "Create span with all attributes"
    Exporter->>Exporter: "POST to OTLP endpoint"
    
    Proxy-->>Client: "Response with x-estimated-cost"
```

Sources: [gateway/src/otel/attributes.ts:5-44]()

### Span Attributes

Each span includes three categories of attributes:

**1. HTTP Attributes**

Captured by `attributesFromRequest` and `attributesFromResponse`:

- `http.request.method`: HTTP method (e.g., `"POST"`)
- `url.full`: Complete request URL
- `http.request.header.*`: All request headers (e.g., `http.request.header.authorization`)
- `http.response.status_code`: HTTP status code
- `http.response.header.*`: All response headers

**2. GenAI Attributes**

Captured by `genAiOtelAttributes` for successful requests:

- `gen_ai.operation.name`: Always `"chat"` for chat completions
- `gen_ai.system`: Provider ID (e.g., `"openai"`, `"anthropic"`)
- `gen_ai.request.model`: Model requested by client
- `gen_ai.response.model`: Actual model used by provider
- `gen_ai.usage.input_tokens`: Input token count
- `gen_ai.usage.cache_read_tokens`: Cache hit tokens
- `gen_ai.usage.cache_write_tokens`: Cache write tokens
- `gen_ai.usage.output_tokens`: Output token count
- `gen_ai.usage.input_audio_tokens`: Audio input tokens (if supported)
- `gen_ai.usage.cache_audio_read_tokens`: Audio cache tokens (if supported)
- `gen_ai.usage.output_audio_tokens`: Audio output tokens (if supported)

**3. Body Text Attributes**

- `http.request.body.text`: Full request body JSON
- `http.response.body.text`: Full response body JSON

These enable debugging of exact requests and responses without accessing provider logs.

Sources: [gateway/src/otel/attributes.ts:5-63]()

### Span Names

Span names follow the pattern `"chat {model}"` for successful requests:

- Success: `"chat gpt-4o"`, `"chat claude-3-5-sonnet-20241022"`
- Invalid request: `"chat {model}, invalid request {error}"`

Sources: [gateway/src/otel/attributes.ts:21-39]()

### Span Levels

Spans are tagged with severity levels:

- `'info'`: Successful requests
- `'error'`: Invalid requests or provider errors

Sources: [gateway/src/otel/attributes.ts:17-42]()

---

## GenAI Attribute Extraction

The gateway uses extensible extractors to parse provider-specific request and response formats into standardized GenAI attributes. Each provider's `ModelAPI` implementation defines how to extract attributes.

### Attribute Extractor Interface

```mermaid
graph TB
    Extractor["GenAIAttributesExtractor<br/>&lt;RequestBody, ResponseBody&gt;"]
    
    subgraph "Request Extractors"
        ReqMax["requestMaxTokens"]
        ReqSeed["requestSeed"]
        ReqStop["requestStopSequences"]
        ReqTemp["requestTemperature"]
        ReqTopK["requestTopK"]
        ReqTopP["requestTopP"]
        InMsg["inputMessages"]
        SysInst["systemInstructions"]
    end
    
    subgraph "Response Extractors"
        RespId["responseId"]
        RespFinish["responseFinishReasons"]
        OutMsg["outputMessages"]
    end
    
    Extractor --> ReqMax
    Extractor --> ReqSeed
    Extractor --> ReqStop
    Extractor --> ReqTemp
    Extractor --> ReqTopK
    Extractor --> ReqTopP
    Extractor --> InMsg
    Extractor --> SysInst
    
    Extractor --> RespId
    Extractor --> RespFinish
    Extractor --> OutMsg
```

The `GenAIAttributesExtractor` interface defines optional functions for extracting each GenAI attribute:

| Extractor | Input | Output | Description |
|-----------|-------|--------|-------------|
| `requestMaxTokens` | `RequestBody` | `number \| undefined` | Extract `max_tokens` parameter |
| `requestSeed` | `RequestBody` | `number \| undefined` | Extract `seed` for reproducibility |
| `requestStopSequences` | `RequestBody` | `string[] \| undefined` | Extract stop sequences |
| `requestTemperature` | `RequestBody` | `number \| undefined` | Extract temperature parameter |
| `requestTopK` | `RequestBody` | `number \| undefined` | Extract top-k sampling parameter |
| `requestTopP` | `RequestBody` | `number \| undefined` | Extract top-p (nucleus) sampling |
| `responseId` | `ResponseBody` | `string \| undefined` | Extract unique response ID |
| `responseFinishReasons` | `ResponseBody` | `string[] \| undefined` | Extract completion finish reasons |
| `inputMessages` | `RequestBody` | `InputMessages \| undefined` | Extract input message array |
| `outputMessages` | `ResponseBody` | `OutputMessages \| undefined` | Extract assistant responses |
| `systemInstructions` | `RequestBody` | `TextPart[] \| undefined` | Extract system prompt |

Each extractor is optional—if undefined, the attribute is omitted from the span.

Sources: [gateway/src/otel/attributes.ts:95-107]()

### Provider-Specific Extraction

Each provider implements a `ModelAPI` subclass that defines extractors for its API format:

```mermaid
graph LR
    ModelAPI["ModelAPI (abstract)"]
    OpenAIAPI["OpenAIAPI"]
    AnthropicAPI["AnthropicAPI"]
    GoogleAPI["GoogleVertexAPI"]
    
    OpenAIProvider["OpenAIProvider"]
    AnthropicProvider["AnthropicProvider"]
    GoogleProvider["GoogleVertexProvider"]
    
    ModelAPI --> OpenAIAPI
    ModelAPI --> AnthropicAPI
    ModelAPI --> GoogleAPI
    
    OpenAIProvider -.->|"modelAPI()"| OpenAIAPI
    AnthropicProvider -.->|"modelAPI()"| AnthropicAPI
    GoogleProvider -.->|"modelAPI()"| GoogleAPI
```

Example: `AnthropicProvider` returns an `AnthropicAPI` instance that knows how to extract attributes from Anthropic's message format:

```typescript
protected modelAPI(): ModelAPI {
  return new AnthropicAPI('anthropic')
}
```

Sources: [gateway/src/providers/anthropic.ts:13-15]()

---

## OTel Attributes Reference

### GenAI Attributes Interface

The `GenAIAttributes` interface defines all possible GenAI semantic convention attributes:

```typescript
interface GenAIAttributes {
  // System & Operation
  'gen_ai.system'?: string
  'gen_ai.operation.name'?: string
  
  // Model
  'gen_ai.request.model'?: string
  'gen_ai.response.model'?: string
  
  // Request Parameters
  'gen_ai.request.max_tokens'?: number
  'gen_ai.request.seed'?: number
  'gen_ai.request.stop_sequences'?: string[]
  'gen_ai.request.temperature'?: number
  'gen_ai.request.top_k'?: number
  'gen_ai.request.top_p'?: number
  
  // Response Metadata
  'gen_ai.response.id'?: string
  'gen_ai.response.finish_reasons'?: string[]
  
  // Token Usage
  'gen_ai.usage.input_tokens'?: number
  'gen_ai.usage.cache_read_tokens'?: number
  'gen_ai.usage.cache_write_tokens'?: number
  'gen_ai.usage.output_tokens'?: number
  'gen_ai.usage.input_audio_tokens'?: number
  'gen_ai.usage.cache_audio_read_tokens'?: number
  'gen_ai.usage.output_audio_tokens'?: number
  
  // Messages
  'gen_ai.input.messages'?: InputMessages
  'gen_ai.output.messages'?: OutputMessages
  'gen_ai.system_instructions'?: TextPart[]
}
```

Sources: [gateway/src/otel/attributes.ts:68-93]()

### Attributes by Scope

**Always Present (for all requests)**

- `gen_ai.operation.name`: `"chat"`
- `gen_ai.request.model`: Model from client request
- `gen_ai.system`: Provider ID
- `http.request.method`: Request method
- `url.full`: Full request URL

**Success-Only Attributes**

- `http.response.status_code`: HTTP 200-299
- `gen_ai.response.model`: Actual model used
- `gen_ai.usage.*`: Token counts and costs
- `http.request.body.text`: Request JSON
- `http.response.body.text`: Response JSON

**Error-Only Attributes**

- `error`: Error message string
- Span level set to `'error'`

Sources: [gateway/src/otel/attributes.ts:5-44]()

---

## Testing OpenTelemetry Traces

The test suite captures and validates OTel traces using fetch mocking:

### Capturing OTel Batches in Tests

```mermaid
graph LR
    Test["Vitest Test"]
    RecordFunc["recordOtelBatch"]
    FetchMock["fetchMock"]
    Gateway["Gateway Under Test"]
    OtelExporter["OTel Exporter"]
    Batch["otelBatch: string[]"]
    
    Test --> RecordFunc
    RecordFunc --> FetchMock
    FetchMock -.->|"intercepts"| OtelExporter
    Gateway --> OtelExporter
    OtelExporter -.->|"POST /v1/traces"| FetchMock
    FetchMock --> Batch
    Test --> Batch
```

**Test Setup**

```typescript
const otelBatch: string[] = []
recordOtelBatch(otelBatch)

// recordOtelBatch intercepts OTLP exports
fetchMock
  .get('https://logfire.pydantic.dev')
  .intercept({ 
    method: 'POST', 
    path: '/v1/traces', 
    headers: { Authorization: 'write-token' } 
  })
  .reply(({ body }) => {
    otelBatch.push(body as string)
    return { statusCode: 200, body }
  })
```

After making a request through the gateway:

```typescript
const completion = await client.chat.completions.create({
  model: 'gpt-5',
  messages: [/* ... */]
})

// Validate trace was captured
expect(otelBatch.length).toBe(1)

// Extract and validate span attributes
const trace = JSON.parse(otelBatch[0]!)
const span = trace.resourceSpans?.[0].scopeSpans?.[0].spans?.[0]
expect(span?.attributes).toMatchSnapshot('span')
```

Sources: [deploy/test/index.spec.ts:40-89]()

### Snapshot Testing Span Attributes

The test suite uses snapshot testing to validate span structure:

```typescript
expect(JSON.parse(otelBatch[0]!)
  .resourceSpans?.[0]
  .scopeSpans?.[0]
  .spans?.[0]
  ?.attributes
).toMatchSnapshot('span')
```

This ensures that:
- All expected GenAI attributes are present
- HTTP attributes capture request/response details
- Token usage counts are correctly extracted
- Cost estimates are included

Sources: [deploy/test/index.spec.ts:88-89]()

---

## Trace Export Flow

### OTLP/HTTP Export

```mermaid
sequenceDiagram
    participant Proxy as DefaultProviderProxy
    participant Exporter as OTelExporter
    participant Config as Project OTel Config
    participant Collector as OTLP Collector
    
    Proxy->>Proxy: "Generate span attributes"
    Proxy->>Config: "Get writeToken, baseUrl"
    Config-->>Proxy: "OTel configuration"
    
    Proxy->>Exporter: "createSpan(name, attributes, level)"
    Exporter->>Exporter: "Serialize to OTLP format"
    
    Exporter->>Collector: "POST {baseUrl}/v1/traces<br/>Authorization: {writeToken}<br/>Body: OTLP JSON"
    
    alt Success
        Collector-->>Exporter: "200 OK"
    else Failure
        Collector-->>Exporter: "4xx/5xx Error"
        Note over Exporter: "Export failure logged,<br/>but request succeeds"
    end
```

The OTel exporter operates asynchronously—export failures do not affect the proxied request. Clients receive their AI provider response even if trace export fails.

Sources: [deploy/test/index.spec.ts:40-52](), [deploy/test.config.ts:10]()

---

## Best Practices

### 1. Separate Tokens per Environment

Use different write tokens for each environment:

```typescript
projects: {
  1: { 
    name: 'production',
    otel: { writeToken: env.LOGFIRE_PROD_TOKEN }
  },
  2: { 
    name: 'staging',
    otel: { writeToken: env.LOGFIRE_STAGING_TOKEN }
  }
}
```

### 2. Monitor Token Usage Attributes

Key attributes for cost monitoring:
- `gen_ai.usage.input_tokens`
- `gen_ai.usage.output_tokens`
- `gen_ai.usage.cache_read_tokens` (for providers with caching)

### 3. Use Body Text for Debugging

The `http.request.body.text` and `http.response.body.text` attributes contain full JSON payloads. These are invaluable for debugging unexpected model behavior or token counts.

### 4. Filter Sensitive Headers

The gateway captures all headers as `http.request.header.*` attributes. If you need to filter sensitive headers, implement custom middleware to redact them before trace export.

### 5. Correlate with Spend Records

Each trace corresponds to a row in the `spend` table (see [D1 Database Schema](#8.1)). Use the timestamp and API key ID to correlate traces with spending records for cost analysis.

---

## Summary

The OpenTelemetry integration provides comprehensive observability for every AI provider request:

- **Configuration**: Per-project OTel settings with flexible backends
- **Trace generation**: Automatic span creation by `DefaultProviderProxy`
- **Attributes**: HTTP, GenAI semantic conventions, and custom metadata
- **Extensibility**: Provider-specific attribute extraction via `ModelAPI`
- **Testing**: Fetch-based mocking for trace validation

For GenAI attribute schemas and semantic conventions, see [GenAI Semantic Conventions](#7.2). For implementing custom providers with OTel support, see [Creating Custom Providers](#5.2).

Sources: [gateway/src/otel/attributes.ts](), [deploy/example.config.ts:18-21](), [deploy/test/index.spec.ts:40-99]()

---

# Page: GenAI Semantic Conventions

# GenAI Semantic Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/otel/attributes.ts](gateway/src/otel/attributes.ts)
- [gateway/src/providers/anthropic.ts](gateway/src/providers/anthropic.ts)
- [gateway/test/providers/openai.spec.ts](gateway/test/providers/openai.spec.ts)
- [gateway/test/providers/openai.spec.ts.snap](gateway/test/providers/openai.spec.ts.snap)

</details>



This page documents the standardized OpenTelemetry attributes used by the Pydantic AI Gateway to capture Generative AI model interactions. These attributes follow the [OpenTelemetry Semantic Conventions for Generative AI](https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/), enabling consistent observability across different AI providers and models.

For information about the overall OpenTelemetry integration and span creation, see [OpenTelemetry Integration](#7.1). For details on provider-specific implementations, see [Provider System](#5).

## Overview

The gateway captures comprehensive metadata about every AI model interaction in OpenTelemetry spans. This metadata enables:

- **Cost tracking**: Token usage and cost estimates for billing and budgeting
- **Performance monitoring**: Response times, token throughput, and model selection
- **Debugging**: Full request/response bodies and error details
- **Usage analytics**: Model utilization patterns and feature adoption

All attributes follow a standardized naming convention with the `gen_ai.` prefix, ensuring compatibility with OpenTelemetry-aware observability tools.

**Sources:**
- [gateway/src/otel/attributes.ts:65-93]()

## Attribute Categories

### Operation Attributes

These attributes identify the type of AI operation and the provider being used.

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `gen_ai.system` | `string` | AI provider identifier | `"openai"`, `"anthropic"` |
| `gen_ai.operation.name` | `string` | Operation type | `"chat"` |
| `gen_ai.request.model` | `string` | Requested model identifier | `"gpt-5"`, `"claude-3-5-sonnet-20241022"` |
| `gen_ai.response.model` | `string` | Actual model that processed the request | `"gpt-5-2025-08-07"` |

The `request.model` may differ from `response.model` when the provider resolves an alias to a specific model version.

```mermaid
graph LR
    Request["Request<br/>model: 'gpt-5'"] --> Gateway["Gateway"]
    Gateway --> Provider["OpenAI Provider"]
    Provider --> Response["Response<br/>model: 'gpt-5-2025-08-07'"]
    
    Gateway --> Span["OTel Span"]
    Span --> ReqModel["gen_ai.request.model:<br/>'gpt-5'"]
    Span --> ResModel["gen_ai.response.model:<br/>'gpt-5-2025-08-07'"]
    Span --> System["gen_ai.system:<br/>'openai'"]
```

**Sources:**
- [gateway/src/otel/attributes.ts:8-15]()
- [gateway/test/providers/openai.spec.ts.snap:202-217]()

### Request Configuration Attributes

These attributes capture the request parameters that control model behavior.

| Attribute | Type | Description |
|-----------|------|-------------|
| `gen_ai.request.max_tokens` | `number` | Maximum tokens to generate |
| `gen_ai.request.temperature` | `number` | Sampling temperature (0-2) |
| `gen_ai.request.top_p` | `number` | Nucleus sampling threshold |
| `gen_ai.request.top_k` | `number` | Top-k sampling parameter |
| `gen_ai.request.seed` | `number` | Random seed for reproducibility |
| `gen_ai.request.stop_sequences` | `string[]` | Stop generation sequences |

Attributes with undefined values are omitted from spans. The gateway uses an empty object `{}` to represent explicitly set but empty values.

**Example from OpenAI chat request:**
```typescript
{
  "gen_ai.request.model": "gpt-5",
  "gen_ai.request.max_tokens": 1024,
  "gen_ai.request.temperature": {},     // Not set
  "gen_ai.request.top_k": {},           // Not set
  "gen_ai.request.top_p": {},           // Not set
  "gen_ai.request.seed": {},            // Not set
  "gen_ai.request.stop_sequences": {}   // Not set
}
```

**Sources:**
- [gateway/src/otel/attributes.ts:69-74]()
- [gateway/test/providers/openai.spec.ts.snap:220-244]()

### Response Metadata Attributes

These attributes capture information about the model's response.

| Attribute | Type | Description |
|-----------|------|-------------|
| `gen_ai.response.id` | `string` | Provider-assigned response ID |
| `gen_ai.response.finish_reasons` | `string[]` | Completion reasons for each choice |

The `finish_reasons` array contains one entry per output choice, with values like:
- `"stop"`: Natural completion
- `"length"`: Max tokens reached
- `"content_filter"`: Content policy violation
- `"tool_calls"`: Tool invocation required

**Sources:**
- [gateway/src/otel/attributes.ts:75-76]()
- [gateway/test/providers/openai.spec.ts.snap:246-261]()

### Token Usage Attributes

Token usage tracking is critical for cost management and spending limit enforcement. The gateway captures detailed token breakdowns including cache hits and audio tokens.

```mermaid
graph TB
    subgraph "Token Usage Categories"
        Input["gen_ai.usage.input_tokens<br/>Prompt + Context"]
        CacheRead["gen_ai.usage.cache_read_tokens<br/>Cached Input"]
        CacheWrite["gen_ai.usage.cache_write_tokens<br/>Newly Cached"]
        Output["gen_ai.usage.output_tokens<br/>Generated Tokens"]
        
        InputAudio["gen_ai.usage.input_audio_tokens<br/>Audio Input"]
        CacheAudio["gen_ai.usage.cache_audio_read_tokens<br/>Cached Audio"]
        OutputAudio["gen_ai.usage.output_audio_tokens<br/>Audio Output"]
    end
    
    subgraph "Cost Calculation"
        Input --> Cost["calcPrice()"]
        CacheRead --> Cost
        Output --> Cost
        InputAudio --> Cost
        OutputAudio --> Cost
        
        Cost --> Estimate["pydantic_ai_gateway.cost_estimate"]
    end
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `gen_ai.usage.input_tokens` | `number` | Total input tokens (prompt + context) |
| `gen_ai.usage.cache_read_tokens` | `number` | Input tokens served from cache |
| `gen_ai.usage.cache_write_tokens` | `number` | Input tokens written to cache |
| `gen_ai.usage.output_tokens` | `number` | Generated output tokens |
| `gen_ai.usage.input_audio_tokens` | `number` | Audio input tokens |
| `gen_ai.usage.cache_audio_read_tokens` | `number` | Cached audio input tokens |
| `gen_ai.usage.output_audio_tokens` | `number` | Audio output tokens |

**Example usage object from OpenAI:**
```json
{
  "gen_ai.usage.input_tokens": 23,
  "gen_ai.usage.cache_read_tokens": 0,
  "gen_ai.usage.cache_write_tokens": {},
  "gen_ai.usage.output_tokens": 11,
  "gen_ai.usage.input_audio_tokens": 0,
  "gen_ai.usage.cache_audio_read_tokens": {},
  "gen_ai.usage.output_audio_tokens": 0
}
```

The gateway uses these values to calculate cost estimates via the `@pydantic/genai-prices` package and enforce spending limits.

**Sources:**
- [gateway/src/otel/attributes.ts:86-92]()
- [gateway/test/providers/openai.spec.ts.snap:446-482]()

### Message Attributes

Message attributes capture the conversation structure in a provider-agnostic format. This enables cross-provider analysis and debugging.

#### Input Messages

The `gen_ai.input.messages` attribute contains an array of message objects representing the conversation history and current prompt.

**Message Structure:**
```typescript
{
  role: "system" | "user" | "assistant" | "tool",
  parts: [
    {
      type: "text" | "image" | "audio" | "video",
      content: string
    }
  ]
}
```

**Example from OpenAI chat:**
```json
{
  "gen_ai.input.messages": [
    {
      "role": "system",
      "parts": [
        {
          "type": "text",
          "content": "You are a helpful assistant."
        }
      ]
    },
    {
      "role": "user",
      "parts": [
        {
          "type": "text",
          "content": "What is the capital of France?"
        }
      ]
    }
  ]
}
```

**Sources:**
- [gateway/test/providers/openai.spec.ts.snap:264-348]()

#### Output Messages

The `gen_ai.output.messages` attribute captures the model's response in the same normalized format.

**Example output message:**
```json
{
  "gen_ai.output.messages": [
    {
      "role": "assistant",
      "parts": [
        {
          "type": "text",
          "content": "Paris."
        }
      ],
      "finish_reason": "stop"
    }
  ]
}
```

Each output message includes a `finish_reason` field explaining why generation stopped.

**Sources:**
- [gateway/test/providers/openai.spec.ts.snap:350-402]()

#### System Instructions

The `gen_ai.system_instructions` attribute captures system-level prompts separately from conversational messages. This is currently represented as an empty object `{}` when not present.

**Sources:**
- [gateway/src/otel/attributes.ts:79]()
- [gateway/test/providers/openai.spec.ts.snap:405-407]()

## Attribute Extraction Pattern

The gateway uses a two-phase approach to extract GenAI attributes:

1. **Provider-specific extraction**: Each provider implements `extractOtelAttributes()` on their `ModelAPI` class
2. **Common attributes**: The `genAiOtelAttributes()` function adds standard attributes like operation name and system identifier

```mermaid
graph TB
    Request["Request Body"] --> PrepRequest["prepRequest()"]
    PrepRequest --> RequestBody["Parsed Request"]
    
    Response["Response Body"] --> ExtractUsage["extractUsage()"]
    ExtractUsage --> ResponseBody["Parsed Response"]
    
    RequestBody --> ModelAPI["ModelAPI<br/>extractOtelAttributes()"]
    ResponseBody --> ModelAPI
    
    ModelAPI --> GenAIAttrs["GenAI Attributes<br/>max_tokens, messages,<br/>finish_reasons, etc."]
    
    GenAIAttrs --> GenAIOtel["genAiOtelAttributes()"]
    RequestBody --> GenAIOtel
    ResponseBody --> GenAIOtel
    
    GenAIOtel --> FinalAttrs["Final Attributes<br/>+ operation.name<br/>+ system<br/>+ usage tokens<br/>+ status codes"]
    
    FinalAttrs --> Span["OTel Span"]
```

**Sources:**
- [gateway/src/otel/attributes.ts:5-44]()

### GenAIAttributesExtractor Interface

The `GenAIAttributesExtractor` interface defines optional extraction functions for each attribute category. Providers implement only the extractors relevant to their API.

```typescript
interface GenAIAttributesExtractor<RequestBody, ResponseBody> {
  requestMaxTokens?: (request: RequestBody) => number | undefined
  requestSeed?: (request: RequestBody) => number | undefined
  requestStopSequences?: (request: RequestBody) => string[] | undefined
  requestTemperature?: (request: RequestBody) => number | undefined
  requestTopK?: (request: RequestBody) => number | undefined
  requestTopP?: (request: RequestBody) => number | undefined
  responseFinishReasons?: (response: ResponseBody) => string[] | undefined
  responseId?: (response: ResponseBody) => string | undefined
  inputMessages?: (request: RequestBody) => InputMessages | undefined
  outputMessages?: (response: ResponseBody) => OutputMessages | undefined
  systemInstructions?: (request: RequestBody) => TextPart[] | undefined
}
```

Each extractor function:
- Takes the typed request or response body
- Returns the attribute value or `undefined` if not present
- Is called only when the corresponding data is available

**Sources:**
- [gateway/src/otel/attributes.ts:95-107]()

### Complete Attribute Assembly

The `genAiOtelAttributes()` function combines provider-specific attributes with standard metadata:

| Phase | Attributes Added |
|-------|------------------|
| **Provider extraction** | Request parameters, messages, response metadata |
| **Success path** | HTTP status, request/response bodies, model names, token usage |
| **Error path** | Error message, level set to `"error"` |
| **Common** | `gen_ai.operation.name`, `gen_ai.system`, `gen_ai.request.model` |

**Success result attributes:**
```typescript
{
  ...otelAttributes,                      // From ModelAPI
  'gen_ai.operation.name': 'chat',
  'gen_ai.system': providerId,
  'gen_ai.request.model': requestModel,
  'gen_ai.response.model': responseModel,
  'http.response.status_code': 200,
  'http.request.body.text': requestBody,
  'http.response.body.text': responseBody,
  'gen_ai.usage.input_tokens': usage.input_tokens,
  'gen_ai.usage.output_tokens': usage.output_tokens,
  // ... other usage attributes
}
```

**Sources:**
- [gateway/src/otel/attributes.ts:19-36]()

## HTTP Attributes

In addition to GenAI-specific attributes, the gateway captures standard HTTP semantic conventions for request/response correlation.

### Request Attributes

The `attributesFromRequest()` function extracts HTTP request metadata:

```typescript
{
  'http.request.method': 'POST',
  'url.full': 'https://example.com/openai/chat/completions',
  'http.request.header.accept': 'application/json',
  'http.request.header.content-type': 'application/json',
  'http.request.header.authorization': 'Bearer healthy',
  'http.request.header.user-agent': 'OpenAI/JS 4.104.0',
  // ... all request headers
}
```

All request headers are captured with the `http.request.header.` prefix. This includes client metadata like SDK version and retry counts.

**Sources:**
- [gateway/src/otel/attributes.ts:46-54]()
- [gateway/test/providers/openai.spec.ts.snap:953-966]()

### Response Attributes

The `attributesFromResponse()` function captures response metadata:

```typescript
{
  'http.response.status_code': 200,
  'http.response.header.content-type': 'text/event-stream; charset=utf-8',
  'http.response.header.server': 'uvicorn',
  'http.response.header.transfer-encoding': 'chunked',
  // ... all response headers
}
```

**Sources:**
- [gateway/src/otel/attributes.ts:56-63]()
- [gateway/test/providers/openai.spec.ts.snap:967-970]()

## Complete Span Example

Here is a complete span from an OpenAI chat completion request, showing all attribute categories:

```json
{
  "name": "chat gpt-5-2025-08-07",
  "kind": 1,
  "status": { "code": 1 },
  "attributes": {
    // Operation attributes
    "gen_ai.operation.name": "chat",
    "gen_ai.system": "openai",
    "gen_ai.request.model": "gpt-5",
    "gen_ai.response.model": "gpt-5-2025-08-07",
    "gen_ai.response.id": "chatcmpl-CagpeM1SJL1btImFBBsJ3DlGZ2nKb",
    
    // Request configuration
    "gen_ai.request.max_tokens": 1024,
    "gen_ai.request.temperature": {},
    "gen_ai.request.top_k": {},
    "gen_ai.request.top_p": {},
    "gen_ai.request.seed": {},
    "gen_ai.request.stop_sequences": {},
    
    // Token usage
    "gen_ai.usage.input_tokens": 23,
    "gen_ai.usage.cache_read_tokens": 0,
    "gen_ai.usage.cache_write_tokens": {},
    "gen_ai.usage.output_tokens": 11,
    "gen_ai.usage.input_audio_tokens": 0,
    "gen_ai.usage.cache_audio_read_tokens": {},
    "gen_ai.usage.output_audio_tokens": 0,
    
    // Response metadata
    "gen_ai.response.finish_reasons": ["stop"],
    
    // Messages
    "gen_ai.input.messages": [
      {
        "role": "system",
        "parts": [{"type": "text", "content": "You are a helpful assistant."}]
      },
      {
        "role": "user",
        "parts": [{"type": "text", "content": "What is the capital of France?"}]
      }
    ],
    "gen_ai.output.messages": [
      {
        "role": "assistant",
        "parts": [{"type": "text", "content": "Paris."}],
        "finish_reason": "stop"
      }
    ],
    "gen_ai.system_instructions": {},
    
    // HTTP attributes
    "http.request.method": "POST",
    "http.response.status_code": 200,
    "http.request.body.text": "{...}",
    "http.response.body.text": "{...}",
    
    // Logfire metadata
    "logfire.msg": "chat gpt-5-2025-08-07",
    "logfire.level_num": 9,
    "logfire.json_schema": "{...}"
  }
}
```

This span enables comprehensive analysis:
- **Cost**: 23 input + 11 output tokens = $0.00013875 (visible in response body)
- **Performance**: Span duration shows latency
- **Debugging**: Full request/response bodies available
- **Analytics**: Model usage, finish reasons, message patterns

**Sources:**
- [gateway/test/providers/openai.spec.ts.snap:44-138]()

## Provider Implementation

Each provider's `ModelAPI` class implements attribute extraction for its specific API format. Here's how different providers handle the same conversation:

```mermaid
graph TB
    subgraph "OpenAI"
        OAIReq["OpenAI Request<br/>{messages: [{role, content}]}"]
        OAIResp["OpenAI Response<br/>{choices: [{message, finish_reason}]}"]
        OAIAPI["OpenAIAPI"]
        
        OAIReq --> OAIAPI
        OAIResp --> OAIAPI
        OAIAPI --> OAIAttrs["inputMessages: role + content<br/>outputMessages: role + content<br/>finish_reasons: from choices"]
    end
    
    subgraph "Anthropic"
        AntReq["Anthropic Request<br/>{messages: [{role, content}],<br/>system: string}"]
        AntResp["Anthropic Response<br/>{content: [{text}],<br/>stop_reason}"]
        AntAPI["AnthropicAPI"]
        
        AntReq --> AntAPI
        AntResp --> AntAPI
        AntAPI --> AntAttrs["inputMessages: role + content<br/>systemInstructions: system<br/>outputMessages: content blocks<br/>finish_reasons: [stop_reason]"]
    end
    
    OAIAttrs --> Normalized["Normalized GenAI Attributes"]
    AntAttrs --> Normalized
    
    Normalized --> Span["OTel Span"]
```

Each `ModelAPI` implementation:
1. Parses provider-specific request/response formats
2. Transforms to normalized message structure
3. Extracts configuration parameters
4. Returns `GenAIAttributes` object

The `DefaultProviderProxy` base class then combines these with usage data and HTTP metadata to create the final span.

**Sources:**
- [gateway/src/providers/anthropic.ts:13-14]()
- [gateway/src/otel/attributes.ts:5-44]()

---

# Page: Database and Storage

# Database and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This document describes the database and storage infrastructure of the Pydantic AI Gateway, including the D1 database schema for persistent data, the KV store for high-performance caching, and the abstraction layers (`KeysDb` and `LimitDb`) that provide type-safe database access.

**Scope**: This page covers the storage layer architecture, database schemas, and caching strategies. For information about how spending limits are enforced at the request level, see [Rate Limiting and Spending Limits](#4.3). For details on authentication flows that use these storage systems, see [Authentication System](#4.2). For the specific implementation details of database tables and queries, see [D1 Database Schema](#8.1).

---

## Storage Architecture Overview

The gateway uses a two-tier storage architecture combining Cloudflare's D1 (SQLite) database for persistent data with KV (key-value) store for high-performance caching. This hybrid approach balances consistency requirements with performance needs.

### Two-Tier Storage Model

```mermaid
graph TB
    subgraph "Client Request Flow"
        Request["Client Request"]
    end
    
    subgraph "Storage Layer"
        KV["KVNamespace<br/>High-speed cache"]
        D1["D1Database<br/>Persistent SQLite"]
        
        subgraph "Abstraction APIs"
            KeysDb["KeysDb<br/>abstract class"]
            KeysDbD1["KeysDbD1<br/>extends KeysDb"]
            LimitDb["LimitDb<br/>abstract class"]
            LimitDbD1["LimitDbD1<br/>extends LimitDb"]
        end
    end
    
    subgraph "Data Types"
        APIKeysCache["API Key Info<br/>apiKeyAuth:v:key"]
        ProjectState["Project State<br/>projectState:v:id"]
        GCPAuthCache["GCP OAuth Tokens<br/>gcp-auth:hash"]
        
        SpendTable["spend table<br/>Cost tracking"]
        KeyStatusTable["keyStatus table<br/>Key state"]
    end
    
    Request --> KeysDb
    Request --> LimitDb
    
    KeysDb --> KeysDbD1
    KeysDbD1 --> D1
    KeysDbD1 -.reads.-> KV
    
    LimitDb --> LimitDbD1
    LimitDbD1 --> D1
    
    KV --> APIKeysCache
    KV --> ProjectState
    KV --> GCPAuthCache
    
    D1 --> SpendTable
    D1 --> KeyStatusTable
```

**Sources**: [gateway/src/db.ts:1-292](), [gateway/src/auth.ts:1-128](), [gateway/limits-schema.sql:1-25]()

### Storage Responsibilities

| Component | Storage System | Purpose | Consistency |
|-----------|---------------|---------|-------------|
| API Key Information | KV Cache + D1 | Cache authenticated API key data with project state validation | Eventually consistent (30-day TTL) |
| Spending Limits | D1 | Track and enforce hierarchical spending limits across projects, users, and keys | Strongly consistent |
| Key Status | D1 | Store temporary key state changes (disabled, rate-limited) with expiration | Strongly consistent |
| Project State | KV | Invalidation token for project-level cache busting | Eventually consistent |
| GCP OAuth Tokens | KV | Cache Google Cloud Platform access tokens | Eventually consistent (50-minute TTL) |

**Sources**: [gateway/src/auth.ts:6-88](), [gateway/src/db.ts:1-46](), [gateway/src/providers/google/auth.ts:1-113]()

---

## Database Abstraction Layer

The gateway defines abstract base classes (`KeysDb` and `LimitDb`) that provide a clean interface for database operations, with concrete implementations (`KeysDbD1` and `LimitDbD1`) for Cloudflare D1.

### KeysDb Architecture

```mermaid
graph TB
    subgraph "Abstract Layer"
        KeysDb["KeysDb<br/>abstract class"]
        getApiKey["getApiKey(key: string)<br/>Promise&lt;ApiKeyInfo | null&gt;"]
        disableKey["disableKey(id, reason,<br/>newStatus, expirationTtl)<br/>Promise&lt;void&gt;"]
    end
    
    subgraph "D1 Implementation"
        KeysDbD1["KeysDbD1<br/>extends KeysDb"]
        constructor["constructor(db: D1Database)"]
        getDbKeyStatus["getDbKeyStatus(keyId)<br/>Promise&lt;KeyStatus | undefined&gt;"]
        disableKeyImpl["disableKey implementation<br/>INSERT INTO keyStatus"]
    end
    
    subgraph "Database"
        D1DB["D1Database instance"]
        keyStatusTable["keyStatus table<br/>(id, status, expiresAt)"]
    end
    
    KeysDb --> getApiKey
    KeysDb --> disableKey
    
    KeysDbD1 --> KeysDb
    KeysDbD1 --> constructor
    KeysDbD1 --> getDbKeyStatus
    KeysDbD1 --> disableKeyImpl
    
    constructor --> D1DB
    getDbKeyStatus --> D1DB
    disableKeyImpl --> D1DB
    D1DB --> keyStatusTable
```

**Sources**: [gateway/src/db.ts:3-46]()

The `KeysDb` abstract class defines two core operations:

- **`getApiKey(key: string)`**: Retrieves complete API key information including project, user, status, and spending limits. This method must be implemented by the concrete database class.
- **`disableKey(id, reason, newStatus, expirationTtl?)`**: Updates a key's status in the database, optionally with a TTL for temporary status changes.

The `KeysDbD1` implementation [gateway/src/db.ts:9-46]() extends this base class and adds a helper method:

- **`getDbKeyStatus(keyId: number)`**: Queries the `keyStatus` table to retrieve a key's current status, filtering out expired entries using `datetime('now')` comparison [gateway/src/db.ts:17-23]().

**Sources**: [gateway/src/db.ts:3-46]()

### LimitDb Architecture

```mermaid
graph TB
    subgraph "Abstract Layer"
        LimitDb["LimitDb<br/>abstract class"]
        incrementSpend["incrementSpend(spendScopes, spend)<br/>Promise&lt;ExceededScope[]&gt;"]
        updateProjectLimits["updateProjectLimits(projectId, update)<br/>Promise&lt;void&gt;"]
        updateUserLimits["updateUserLimits(userId, update)<br/>Promise&lt;void&gt;"]
        updateKeyLimits["updateKeyLimits(keyId, update)<br/>Promise&lt;void&gt;"]
        spendStatus["spendStatus(entityType, entityId?)<br/>Promise&lt;SpendStatus[]&gt;"]
    end
    
    subgraph "D1 Implementation"
        LimitDbD1["LimitDbD1<br/>extends LimitDb"]
        incrementImpl["incrementSpend<br/>INSERT INTO spend<br/>ON CONFLICT UPDATE"]
        updateSpendHelper["updateSpend helper<br/>UPDATE spend SET spendingLimit"]
    end
    
    subgraph "Database"
        D1DB["D1Database instance"]
        spendTable["spend table<br/>(entityType, entityId, scope,<br/>scopeInterval, spendingLimit, spend)"]
    end
    
    subgraph "Type System"
        EntityType["EntityType<br/>'project' | 'user' | 'key'"]
        Scope["Scope<br/>'daily' | 'weekly' | 'monthly' | 'total'"]
        SpendScope["SpendScope<br/>{entityType, entityId, scope,<br/>scopeInterval?, limit?}"]
    end
    
    LimitDb --> incrementSpend
    LimitDb --> updateProjectLimits
    LimitDb --> updateUserLimits
    LimitDb --> updateKeyLimits
    LimitDb --> spendStatus
    
    LimitDbD1 --> LimitDb
    LimitDbD1 --> incrementImpl
    LimitDbD1 --> updateSpendHelper
    
    incrementImpl --> D1DB
    updateSpendHelper --> D1DB
    D1DB --> spendTable
    
    incrementSpend -.uses.-> SpendScope
    SpendScope -.contains.-> EntityType
    SpendScope -.contains.-> Scope
```

**Sources**: [gateway/src/db.ts:92-245]()

The `LimitDb` abstract class provides five core operations:

1. **`incrementSpend(spendScopes: SpendScope[], spend: number)`**: Atomically increments spending across multiple scopes and returns which scopes exceeded their limits [gateway/src/db.ts:94]()
2. **`updateProjectLimits(projectId, update)`**: Updates daily/weekly/monthly spending limits for a project [gateway/src/db.ts:96]()
3. **`updateUserLimits(userId, update)`**: Updates daily/weekly/monthly spending limits for a user [gateway/src/db.ts:98]()
4. **`updateKeyLimits(keyId, update)`**: Updates daily/weekly/monthly/total spending limits for an API key [gateway/src/db.ts:100]()
5. **`spendStatus(entityType, entityId?)`**: Retrieves current spending and limits for all entities of a given type [gateway/src/db.ts:102]()

**Sources**: [gateway/src/db.ts:92-103]()

---

## Entity and Scope Type System

The database uses numeric encodings for entity types and time scopes to optimize storage and indexing performance.

### Type Mappings

```mermaid
graph LR
    subgraph "TypeScript Enums"
        EntityType["EntityType<br/>'project' | 'user' | 'key'"]
        Scope["Scope<br/>'daily' | 'weekly' | 'monthly' | 'total'"]
    end
    
    subgraph "Lookup Tables"
        entityTypeLookup["entityTypeLookup<br/>{project: 1, user: 2, key: 3}"]
        reverseEntityTypeLookup["reverseEntityTypeLookup<br/>{1: 'project', 2: 'user', 3: 'key'}"]
        scopeLookup["scopeLookup<br/>{daily: 1, weekly: 2,<br/>monthly: 3, total: 4}"]
        reverseScopeLookup["reverseScopeLookup<br/>{1: 'daily', 2: 'weekly',<br/>3: 'monthly', 4: 'total'}"]
    end
    
    subgraph "Database Storage"
        D1EntityType["entityType INTEGER<br/>CHECK(entityType IN (1, 2, 3))"]
        D1Scope["scope INTEGER<br/>CHECK(scope IN (1, 2, 3, 4))"]
    end
    
    EntityType --> entityTypeLookup
    entityTypeLookup --> D1EntityType
    D1EntityType --> reverseEntityTypeLookup
    reverseEntityTypeLookup --> EntityType
    
    Scope --> scopeLookup
    scopeLookup --> D1Scope
    D1Scope --> reverseScopeLookup
    reverseScopeLookup --> Scope
```

**Entity Type Encoding**:

| TypeScript Type | Numeric Value | Database Storage |
|-----------------|---------------|------------------|
| `'project'` | `1` | `entityType = 1` |
| `'user'` | `2` | `entityType = 2` |
| `'key'` | `3` | `entityType = 3` |

**Scope Encoding**:

| TypeScript Type | Numeric Value | Database Storage |
|-----------------|---------------|------------------|
| `'daily'` | `1` | `scope = 1` |
| `'weekly'` | `2` | `scope = 2` |
| `'monthly'` | `3` | `scope = 3` |
| `'total'` | `4` | `scope = 4` |

The lookup tables [gateway/src/db.ts:50-56]() provide bidirectional mapping between TypeScript string types and database integers, enabling type-safe queries and results.

**Sources**: [gateway/src/db.ts:48-56](), [gateway/limits-schema.sql:1-16]()

---

## Spending Increment Operations

The `incrementSpend` method atomically updates spending across multiple entity/scope combinations and identifies which scopes exceeded their limits.

### Increment Flow

```mermaid
sequenceDiagram
    participant Gateway as "Gateway Request"
    participant LimitDb as "LimitDbD1"
    participant D1 as "D1Database"
    participant SpendTable as "spend table"
    
    Gateway->>LimitDb: incrementSpend(intervalSpends, spend)
    Note over Gateway,LimitDb: intervalSpends: SpendScope[]<br/>spend: number (cost in dollars)
    
    LimitDb->>LimitDb: Build SQL VALUES clauses
    Note over LimitDb: For each SpendScope:<br/>(entityType, entityId, scope,<br/>scopeInterval, limit, spend)
    
    LimitDb->>D1: INSERT INTO spend<br/>VALUES (...)<br/>ON CONFLICT DO UPDATE<br/>SET spend = spend + EXCLUDED.spend<br/>RETURNING entityType, scope,<br/>spend > spendingLimit as ex
    
    D1->>SpendTable: Insert or update rows
    SpendTable-->>D1: Return exceeded rows (ex=1)
    
    D1-->>LimitDb: results: {entityType, scope, ex}[]
    
    LimitDb->>LimitDb: Filter ex=1 rows<br/>Map to ExceededScope[]
    
    LimitDb-->>Gateway: ExceededScope[]<br/>{entityType, scope}
```

**Implementation Details**:

The `incrementSpend` implementation [gateway/src/db.ts:113-148]() performs the following steps:

1. **Build SQL values**: Constructs a multi-row INSERT statement with placeholders for each `SpendScope` [gateway/src/db.ts:118-130]()
2. **Atomic upsert**: Uses `ON CONFLICT DO UPDATE` to either insert new rows or increment existing spend values [gateway/src/db.ts:134-137]()
3. **Return exceeded scopes**: The SQL query includes `spend > spendingLimit as ex` to identify which rows exceed their limits [gateway/src/db.ts:137]()
4. **Map results**: Converts numeric entity types and scopes back to TypeScript string types [gateway/src/db.ts:142-147]()

**Special handling for `DISTANT_FUTURE`**: For the `'total'` scope which has no time interval, the system uses the constant `DISTANT_FUTURE = 65536` (equivalent to the date 2149-06-07) as the `scopeInterval` value [gateway/src/db.ts:82](), [gateway/src/db.ts:126](). This allows the schema to maintain a NOT NULL constraint on `scopeInterval` while still supporting unlimited time ranges.

**Sources**: [gateway/src/db.ts:113-148](), [gateway/src/db.ts:82]()

---

## KV Cache Strategy

The gateway uses Cloudflare KV store for high-performance caching with a sophisticated invalidation mechanism based on project state tokens.

### Cache Key Structure

```mermaid
graph TB
    subgraph "KV Cache Keys"
        APIKeyCache["apiKeyAuth:&lt;version&gt;:&lt;key&gt;<br/>Value: ApiKeyInfo JSON<br/>Metadata: projectState UUID<br/>TTL: 30 days"]
        
        ProjectStateKey["projectState:&lt;version&gt;:&lt;projectId&gt;<br/>Value: Random UUID<br/>TTL: 30 days"]
        
        GCPAuthCache["gcp-auth:&lt;serviceAccountHash&gt;<br/>Value: OAuth token string<br/>TTL: 50 minutes"]
    end
    
    subgraph "Cache Operations"
        Set["setApiKeyCache()<br/>1. Get current projectState<br/>2. Store ApiKeyInfo with<br/>projectState as metadata"]
        
        Get["apiKeyAuth()<br/>1. Get cached ApiKeyInfo + metadata<br/>2. Get current projectState<br/>3. Compare: cached metadata<br/>== current projectState"]
        
        Invalidate["changeProjectState()<br/>Generate new UUID<br/>for projectState key"]
    end
    
    APIKeyCache -.linked to.-> ProjectStateKey
    Set --> APIKeyCache
    Set --> ProjectStateKey
    Get --> APIKeyCache
    Get --> ProjectStateKey
    Invalidate --> ProjectStateKey
```

**Cache Key Patterns**:

1. **API Key Cache**: `apiKeyAuth:${kvVersion}:${key}`
   - Stores complete `ApiKeyInfo` as JSON
   - Metadata field contains the project's state UUID at cache time
   - 30-day TTL (configurable per key with `expirationTtl` parameter)

2. **Project State**: `projectState:${kvVersion}:${projectId}`
   - Stores a random UUID generated by `crypto.randomUUID()`
   - Changed whenever project configuration updates
   - 30-day TTL

3. **GCP Auth Tokens**: `gcp-auth:${serviceAccountHash}`
   - Caches Google Cloud OAuth2 access tokens
   - Key is SHA-1 hash of service account JSON
   - 50-minute TTL (token lifetime is 60 minutes, cached for 50)

**Sources**: [gateway/src/auth.ts:120-121](), [gateway/src/auth.ts:6](), [gateway/src/providers/google/auth.ts:9-24]()

### Cache Invalidation Mechanism

The project state invalidation mechanism ensures that all API keys belonging to a project are invalidated when project configuration changes.

**Validation Flow** [gateway/src/auth.ts:24-45]():

1. Request arrives with API key
2. KV returns cached `ApiKeyInfo` **with metadata** (the project state UUID from cache time)
3. Gateway fetches current `projectState` from KV
4. Compare cached metadata to current project state:
   - **Match**: Cache is valid, use cached `ApiKeyInfo`
   - **Mismatch or null**: Cache is stale, query D1 and refresh cache

**Invalidation Flow** [gateway/src/auth.ts:85-88]():

```typescript
async function changeProjectState(project: number, options: Pick<GatewayOptions, 'kv' | 'kvVersion'>) {
  const cacheKey = projectStateCacheKey(project, options.kvVersion)
  await options.kv.put(cacheKey, crypto.randomUUID(), { expirationTtl: CACHE_TTL })
}
```

When project configuration changes, calling `changeProjectState()` generates a new UUID for that project's state key. On subsequent requests, the comparison in step 4 above will fail, forcing a fresh database lookup and cache refresh.

**Sources**: [gateway/src/auth.ts:24-45](), [gateway/src/auth.ts:85-88]()

---

## Scope Interval Calculations

Time-based spending scopes use integer encoding to represent dates efficiently.

### Date to Integer Conversion

```mermaid
graph LR
    subgraph "Time Functions"
        currentScopeIntervals["currentScopeIntervals()<br/>{day, eow, eom}"]
        dateAsInt["dateAsInt(date: Date)<br/>floor(timestamp / MS_PER_DAY)"]
        intAsDate["intAsDate(days: number)<br/>new Date(days * MS_PER_DAY)"]
        endOfWeek["endOfWeek(date)<br/>next Sunday at 00:00 UTC"]
        endOfMonth["endOfMonth(date)<br/>last day of month at 00:00 UTC"]
    end
    
    subgraph "Database Storage"
        scopeInterval["scopeInterval INTEGER<br/>Days since 1970-01-01<br/>OR DISTANT_FUTURE (65536)"]
    end
    
    currentScopeIntervals --> dateAsInt
    dateAsInt --> scopeInterval
    scopeInterval --> intAsDate
    
    currentScopeIntervals --> endOfWeek
    currentScopeIntervals --> endOfMonth
    endOfWeek --> dateAsInt
    endOfMonth --> dateAsInt
```

**Conversion Constants**:

- **`MS_PER_DAY = 24 * 60 * 60 * 1000`**: Milliseconds per day [gateway/src/db.ts:261]()
- **`DISTANT_FUTURE = 65536`**: Represents 2149-06-07, used for total scope [gateway/src/db.ts:82]()

**Key Functions** [gateway/src/db.ts:254-291]():

| Function | Purpose | Example |
|----------|---------|---------|
| `dateAsInt(date)` | Converts Date to days since epoch | `dateAsInt(new Date('2024-01-15'))` → `19737` |
| `intAsDate(days)` | Converts integer back to Date | `intAsDate(19737)` → `Date('2024-01-15')` |
| `endOfWeek(date)` | Returns next Sunday at 00:00 UTC | `endOfWeek(new Date('2024-01-15'))` → `Date('2024-01-21')` |
| `endOfMonth(date)` | Returns last day of current month | `endOfMonth(new Date('2024-01-15'))` → `Date('2024-01-31')` |
| `currentScopeIntervals()` | Returns current day, end-of-week, end-of-month | `{day: 19737, eow: 19743, eom: 19753}` |

**Usage in Spending Limits**: When incrementing spend for daily/weekly/monthly scopes, the gateway calls `currentScopeIntervals()` to determine which time intervals are active, then uses these integer values as the `scopeInterval` in database rows.

**Sources**: [gateway/src/db.ts:247-291]()

---

## Limit Update Operations

The `LimitDb` API provides methods to update spending limits for projects, users, and keys.

### Update Flow

```mermaid
sequenceDiagram
    participant Config as "Configuration Update"
    participant LimitDb as "LimitDbD1"
    participant D1 as "D1Database"
    
    Config->>LimitDb: updateProjectLimits(projectId,<br/>{daily: 100, weekly: 500})
    
    LimitDb->>LimitDb: Build batch statements<br/>for each defined limit
    Note over LimitDb: Check undefined (not truthiness)<br/>to distinguish null (remove limit)<br/>from undefined (no change)
    
    LimitDb->>D1: db.batch([<br/>  updateSpend(100, 'project', id, 'daily'),<br/>  updateSpend(500, 'project', id, 'weekly')<br/>])
    
    D1->>D1: Execute batch:<br/>UPDATE spend<br/>SET spendingLimit = ?<br/>WHERE entityType = ?<br/>AND entityId = ?<br/>AND scope = ?
    
    D1-->>LimitDb: Batch complete
    LimitDb-->>Config: Success
```

**Implementation Notes**:

All three update methods (`updateProjectLimits`, `updateUserLimits`, `updateKeyLimits`) follow the same pattern [gateway/src/db.ts:150-200]():

1. **Check for `undefined`**: Only update limits that are explicitly passed (not `undefined`)
2. **Build statements**: Create a `D1PreparedStatement` for each defined limit
3. **Batch execution**: Use `db.batch()` to execute all updates atomically
4. **Handle `null` values**: Passing `null` removes the limit (sets `spendingLimit` to `NULL` in database)

The `updateSpend` helper method [gateway/src/db.ts:235-244]() constructs the SQL UPDATE statement:

```typescript
protected updateSpend(
  limit: number | null,
  entityType: EntityType,
  entityId: number,
  scope: Scope,
): D1PreparedStatement {
  return this.db
    .prepare(`UPDATE spend SET spendingLimit = ? WHERE entityType = ? AND entityId = ? and scope = ?`)
    .bind(limit, entityTypeLookup[entityType], entityId, scopeLookup[scope])
}
```

**Sources**: [gateway/src/db.ts:150-244]()

---

## Spend Status Queries

The `spendStatus` method retrieves current spending and limits for analysis and monitoring.

### Query Pattern

```mermaid
graph TB
    subgraph "Query Input"
        entityType["entityType: EntityType<br/>'project' | 'user' | 'key'"]
        entityId["entityId?: number<br/>Optional filter for specific ID"]
    end
    
    subgraph "SQL Query"
        Select["SELECT entityId, scope,<br/>scopeInterval, spendingLimit, spend<br/>FROM spend<br/>WHERE entityType = ?<br/>[AND entityId = ?]"]
    end
    
    subgraph "Result Mapping"
        Raw["Raw D1 Results<br/>{entityId: number,<br/>scope: 1|2|3|4,<br/>scopeInterval: number,<br/>spendingLimit: number | null,<br/>spend: number}"]
        
        Mapped["SpendStatus[]<br/>{entityId: number,<br/>scope: Scope,<br/>scopeInterval: {date, raw} | null,<br/>limit: number | null,<br/>spend: number}"]
    end
    
    entityType --> Select
    entityId -.optional.-> Select
    Select --> Raw
    Raw --> Mapped
```

**Return Type**: The method returns an array of `SpendStatus` objects [gateway/src/db.ts:84-90]():

```typescript
interface SpendStatus {
  entityId: number
  scope: Scope
  scopeInterval: { date: Date; raw: number } | null
  limit: number | null
  spend: number
}
```

**Special Handling** [gateway/src/db.ts:226-232]():

- **`scopeInterval`**: If the raw value equals `DISTANT_FUTURE` (65536), returns `null` to indicate total scope. Otherwise, converts the integer to a `Date` object using `intAsDate()` and includes both the converted date and raw integer value.
- **`scope`**: Numeric values (1-4) are mapped back to string types ('daily', 'weekly', 'monthly', 'total') using `reverseScopeLookup`.

**Sources**: [gateway/src/db.ts:202-233](), [gateway/src/db.ts:84-90]()

---

## Database Schema Details

For complete information about the D1 database schema including table structures, indexes, and constraints, see [D1 Database Schema](#8.1). For details on the specific implementations of `KeysDbD1` and `LimitDbD1` including query patterns and transaction handling, see [KeysDb and LimitDb APIs](#8.2). For information about KV caching patterns including TTL values and invalidation strategies, see [KV Cache Strategy](#8.3).

**Sources**: [gateway/limits-schema.sql:1-25](), [gateway/src/db.ts:1-292]()

---

# Page: D1 Database Schema

# D1 Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)

</details>



This document describes the structure of the D1 database used by the Pydantic AI Gateway for persistent storage of spending limits and API key status. The database consists of two tables: `spend` for tracking usage and limits across organizational entities, and `keyStatus` for managing API key state changes.

For information about the database abstraction APIs that interact with this schema, see [KeysDb and LimitDb APIs](#8.2). For information about the caching layer built on top of the database, see [KV Cache Strategy](#8.3).

## Database Overview

The gateway uses Cloudflare's D1 database for persistent storage. D1 is a serverless SQL database built on SQLite, designed for high-performance reads at the edge with eventual consistency for writes.

The schema is defined in [gateway/limits-schema.sql]() and supports two primary use cases:

1. **Spending limit tracking** - Multi-level, multi-scope cost tracking for projects, users, and API keys
2. **Key status management** - Temporary or permanent status changes for API keys (e.g., disabling keys that exceed limits)

**Sources:** [gateway/limits-schema.sql:1-25]()

## Schema Architecture

```mermaid
erDiagram
    spend {
        INTEGER entityType "1=project, 2=user, 3=key"
        INTEGER entityId "project/user/key ID"
        INTEGER scope "1=daily, 2=weekly, 3=monthly, 4=total"
        INTEGER scopeInterval "days since epoch or 65536"
        REAL spendingLimit "nullable limit value"
        REAL spend "current spend amount"
    }
    
    keyStatus {
        INTEGER id "API key ID (primary key)"
        TEXT status "enabled, disabled, rate_limited"
        TIMESTAMP expiresAt "nullable expiration timestamp"
    }
    
    spend ||--o{ keyStatus : "entityType=3 entityId references"
```

**Diagram 1: D1 Database Schema**

The two tables are logically related: when a key (identified by `keyStatus.id`) exceeds spending limits tracked in the `spend` table (where `entityType=3` and `entityId` matches the key ID), the gateway can disable the key by inserting a record into `keyStatus`.

**Sources:** [gateway/limits-schema.sql:1-25]()

## The `spend` Table

The `spend` table is the core of the spending limit system, storing both current usage and limits for each entity across multiple time scopes.

### Schema Definition

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `entityType` | INTEGER | NOT NULL, CHECK(IN 1,2,3) | Entity type: 1=project, 2=user, 3=key |
| `entityId` | INTEGER | NOT NULL | ID of the project, user, or key |
| `scope` | INTEGER | NOT NULL, CHECK(IN 1,2,3,4) | Time scope: 1=daily, 2=weekly, 3=monthly, 4=total |
| `scopeInterval` | INTEGER | NOT NULL | Days since epoch (UTC) or 65536 for total scope |
| `spendingLimit` | REAL | nullable | Maximum allowed spend (null = no limit) |
| `spend` | REAL | NOT NULL | Current spend in this scope/interval |

**Primary Key:** `(entityType, entityId, scope, scopeInterval)`

**Indexes:**
- `idxSpendScopeInterval` on `(scopeInterval)` - optimizes cleanup of old intervals

**Sources:** [gateway/limits-schema.sql:1-16]()

### Entity Type and Scope Encoding

The schema uses integer encoding for entity types and scopes to optimize storage and query performance. The mappings are defined in TypeScript:

```mermaid
graph LR
    subgraph "EntityType Encoding"
        Project["'project'"] --> P1["1"]
        User["'user'"] --> P2["2"]
        Key["'key'"] --> P3["3"]
    end
    
    subgraph "Scope Encoding"
        Daily["'daily'"] --> S1["1"]
        Weekly["'weekly'"] --> S2["2"]
        Monthly["'monthly'"] --> S3["3"]
        Total["'total'"] --> S4["4"]
    end
    
    subgraph "TypeScript Constants"
        Lookup1["entityTypeLookup"]
        Lookup2["scopeLookup"]
        Reverse1["reverseEntityTypeLookup"]
        Reverse2["reverseScopeLookup"]
    end
    
    Lookup1 -.-> P1
    Lookup1 -.-> P2
    Lookup1 -.-> P3
    Lookup2 -.-> S1
    Lookup2 -.-> S2
    Lookup2 -.-> S3
    Lookup2 -.-> S4
```

**Diagram 2: Entity Type and Scope Encoding**

**Sources:** [gateway/src/db.ts:48-56]()

The encoding constants are defined as:

```typescript
// From gateway/src/db.ts
entityTypeLookup: Record<EntityType, number> = { project: 1, user: 2, key: 3 }
reverseEntityTypeLookup: Record<1 | 2 | 3, EntityType> = { 1: 'project', 2: 'user', 3: 'key' }

scopeLookup: Record<Scope, number> = { daily: 1, weekly: 2, monthly: 3, total: 4 }
reverseScopeLookup: Record<1 | 2 | 3 | 4, Scope> = { 1: 'daily', 2: 'weekly', 3: 'monthly', 4: 'total' }
```

**Sources:** [gateway/src/db.ts:48-56]()

### Scope Interval Calculation

The `scopeInterval` column stores time intervals as days since the Unix epoch (1970-01-01), with special handling for each scope type:

| Scope | scopeInterval Value | Meaning |
|-------|---------------------|---------|
| `daily` (1) | Days since epoch at 00:00 UTC | The current day |
| `weekly` (2) | Days since epoch for the upcoming Sunday | End of current week |
| `monthly` (3) | Days since epoch for the last day of current month | End of current month |
| `total` (4) | `65536` (constant = DISTANT_FUTURE) | All-time total (date: 2149-06-07) |

The constant `DISTANT_FUTURE = 65536` is used for total scope records because the primary key requires a non-null `scopeInterval` value. This date is far enough in the future to never conflict with actual time-based intervals.

**Sources:** [gateway/src/db.ts:82](), [gateway/limits-schema.sql:8]()

### Scope Interval Calculation Functions

```mermaid
graph TB
    Now["new Date()"]
    
    subgraph "currentScopeIntervals()"
        DayCalc["day: setUTCHours(0,0,0,0)"]
        WeekCalc["eow: endOfWeek()"]
        MonthCalc["eom: endOfMonth()"]
    end
    
    subgraph "Helper Functions"
        EOW["endOfWeek():<br/>Find next Sunday"]
        EOM["endOfMonth():<br/>Last day of month"]
        D2I["dateAsInt():<br/>ms / MS_PER_DAY"]
        I2D["intAsDate():<br/>days * MS_PER_DAY"]
    end
    
    Now --> DayCalc
    Now --> WeekCalc
    Now --> MonthCalc
    
    WeekCalc --> EOW
    MonthCalc --> EOM
    
    DayCalc --> D2I
    EOW --> D2I
    EOM --> D2I
    
    D2I --> ScopeIntervals["{ day, eow, eom }"]
```

**Diagram 3: Scope Interval Calculation Pipeline**

The gateway calculates scope intervals using utility functions in [gateway/src/db.ts:254-291]():

- `currentScopeIntervals()` - Returns the current day, end-of-week, and end-of-month intervals
- `dateAsInt(date)` - Converts a Date to days since epoch
- `intAsDate(days)` - Converts days since epoch back to a Date
- `endOfWeek(date)` - Returns the next Sunday (or current date if it's Sunday)
- `endOfMonth(date)` - Returns the last day of the current month

**Sources:** [gateway/src/db.ts:254-291]()

### Example Spend Records

Here's how spend records appear for a single API key with multiple scopes:

| entityType | entityId | scope | scopeInterval | spendingLimit | spend |
|------------|----------|-------|---------------|---------------|-------|
| 3 (key) | 42 | 1 (daily) | 19723 | 10.00 | 5.43 |
| 3 (key) | 42 | 2 (weekly) | 19728 | 50.00 | 23.15 |
| 3 (key) | 42 | 3 (monthly) | 19751 | 200.00 | 98.67 |
| 3 (key) | 42 | 4 (total) | 65536 | null | 1543.21 |

In this example:
- The key (ID=42) has spent $5.43 today with a $10 daily limit
- Weekly spend is $23.15 against a $50 limit (week ends on day 19728)
- Monthly spend is $98.67 against a $200 limit (month ends on day 19751)
- All-time total is $1,543.21 with no limit

**Sources:** [gateway/limits-schema.sql:1-16](), [gateway/src/db.ts:113-148]()

## The `keyStatus` Table

The `keyStatus` table stores temporary or permanent status changes for API keys. This table is separate from the main API key configuration (which is stored in KV cache and derived from config files) to allow runtime status changes.

### Schema Definition

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY | API key ID |
| `status` | TEXT | NOT NULL | Key status value (e.g., "disabled", "rate_limited") |
| `expiresAt` | TIMESTAMP | nullable | Optional expiration time for the status |

**Indexes:**
- `idxKeyStatusExpiresAt` on `(expiresAt)` - optimizes cleanup of expired statuses

**Sources:** [gateway/limits-schema.sql:18-24]()

### Status Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Normal: "Key enabled (no record in keyStatus)"
    Normal --> Disabled: "disableKey() called"
    Normal --> RateLimited: "disableKey() with TTL"
    
    Disabled --> Normal: "Manual re-enable"
    RateLimited --> Normal: "expiresAt reached"
    
    note right of RateLimited
        Temporary status with expiresAt
        Automatically clears when expired
    end note
    
    note right of Disabled
        Permanent status (expiresAt = null)
        Requires manual intervention
    end note
```

**Diagram 4: API Key Status State Machine**

**Sources:** [gateway/src/db.ts:25-45]()

### Status Management Operations

The `KeysDbD1` class provides methods for managing key status:

**Getting Key Status:**
```typescript
// From KeysDbD1.getDbKeyStatus()
SELECT status FROM keyStatus 
WHERE id = ? and expiresAt > datetime('now')
```

This query only returns the status if it's still valid (not expired). Expired statuses are automatically ignored.

**Disabling a Key (Permanent):**
```typescript
// From KeysDbD1.disableKey() with no TTL
INSERT INTO keyStatus (id, status) VALUES (?, ?)
ON CONFLICT (id) DO UPDATE SET status = excluded.status, expiresAt = null
```

**Disabling a Key (Temporary):**
```typescript
// From KeysDbD1.disableKey() with TTL
INSERT INTO keyStatus (id, status, expiresAt) 
VALUES (?, ?, datetime('now', ? seconds))
ON CONFLICT (id) DO UPDATE SET status = excluded.status, expiresAt = excluded.expiresAt
```

The `UPSERT` pattern (INSERT ... ON CONFLICT DO UPDATE) ensures that status updates are idempotent and atomic.

**Sources:** [gateway/src/db.ts:17-45]()

## Common Query Patterns

### Incrementing Spend and Checking Limits

The `LimitDbD1.incrementSpend()` method performs an atomic increment and limit check in a single query:

```mermaid
sequenceDiagram
    participant App as "Gateway"
    participant DB as "D1 Database"
    
    App->>DB: "INSERT INTO spend VALUES (...)<br/>ON CONFLICT DO UPDATE<br/>SET spend = spend + EXCLUDED.spend<br/>RETURNING entityType, scope,<br/>spend > spendingLimit as ex"
    
    DB->>DB: "Update all scope records atomically"
    DB-->>App: "Return rows where ex=1 (limit exceeded)"
    
    App->>App: "Convert integer codes to EntityType/Scope"
    App-->>App: "Return ExceededScope[]"
```

**Diagram 5: Atomic Spend Increment and Limit Check**

This single query:
1. Inserts new spend records or updates existing ones
2. Atomically increments the `spend` column
3. Returns only the records where spending exceeds the limit
4. Supports bulk operations for multiple scopes in one transaction

**Sources:** [gateway/src/db.ts:113-148]()

### Updating Spending Limits

The `LimitDbD1` class provides separate methods for updating limits at each entity level:

```typescript
// Update project limits
updateProjectLimits(projectId, { daily: 100, weekly: 500, monthly: null })

// Update user limits  
updateUserLimits(userId, { daily: 50, weekly: 250 })

// Update key limits (includes 'total' scope)
updateKeyLimits(keyId, { daily: 10, total: 1000 })
```

Each method uses batched SQL statements to update multiple scopes efficiently:

```typescript
// From LimitDbD1.updateSpend()
UPDATE spend 
SET spendingLimit = ? 
WHERE entityType = ? AND entityId = ? and scope = ?
```

Setting a limit to `null` removes the limit; setting to a number updates it. Omitting a scope in the update object leaves it unchanged.

**Sources:** [gateway/src/db.ts:150-200]()

### Querying Spend Status

The `LimitDbD1.spendStatus()` method retrieves all spend records for an entity:

```typescript
// Get all spend records for a specific user
spendStatus('user', userId)

// Get all spend records for all keys
spendStatus('key')
```

The query structure:
```sql
SELECT entityId, scope, scopeInterval, spendingLimit, spend
FROM spend
WHERE entityType = ? [AND entityId = ?]
```

Results are returned as `SpendStatus[]` with human-readable scope names and parsed dates:

```typescript
interface SpendStatus {
  entityId: number
  scope: 'daily' | 'weekly' | 'monthly' | 'total'
  scopeInterval: { date: Date; raw: number } | null  // null for total scope
  limit: number | null
  spend: number
}
```

**Sources:** [gateway/src/db.ts:202-233]()

## Schema Design Considerations

### Composite Primary Key

The primary key `(entityType, entityId, scope, scopeInterval)` ensures that each entity can have exactly one spend record per scope per interval. This design:

- Prevents duplicate entries
- Enables efficient upserts using `ON CONFLICT` clauses
- Supports natural partitioning by entity type
- Allows querying all scopes for an entity with a single index lookup

**Sources:** [gateway/limits-schema.sql:14]()

### Integer Encoding Trade-offs

Using integer codes for `entityType` and `scope` instead of text:

**Advantages:**
- Smaller storage footprint
- Faster comparisons and joins
- Consistent with SQLite's internal optimizations

**Disadvantages:**
- Requires lookup tables in application code
- Less readable in raw SQL queries
- Must maintain bidirectional mappings

The TypeScript layer provides type-safe conversions via `entityTypeLookup`, `scopeLookup`, and their reverse mappings.

**Sources:** [gateway/src/db.ts:48-56]()

### Scope Interval Design

Storing `scopeInterval` as days since epoch rather than using timestamps:

**Advantages:**
- Compact integer storage (4 bytes vs 8 bytes for timestamp)
- Natural grouping of records by day/week/month
- Easier to query ranges and compare intervals
- Simple arithmetic for date calculations

**Disadvantages:**
- Requires conversion functions between Date and integer
- Less intuitive than standard timestamps
- Precision limited to day granularity

The special value `65536` (DISTANT_FUTURE) for total scope is a pragmatic solution to SQLite's constraint that primary key columns cannot be null.

**Sources:** [gateway/src/db.ts:82](), [gateway/src/db.ts:262-268](), [gateway/limits-schema.sql:8]()

### Index Strategy

The schema includes two indexes:

1. **`idxSpendScopeInterval`** on `spend(scopeInterval)` - Enables efficient cleanup of old intervals and aggregation queries by time period
2. **`idxKeyStatusExpiresAt`** on `keyStatus(expiresAt)` - Supports queries filtering by expiration time and cleanup of expired statuses

Both indexes optimize maintenance operations while the primary keys handle the majority of lookup patterns.

**Sources:** [gateway/limits-schema.sql:16](), [gateway/limits-schema.sql:24]()

---

# Page: KeysDb and LimitDb APIs

# KeysDb and LimitDb APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)

</details>



## Purpose and Scope

This document describes the database abstraction layer that provides programmatic access to API key management and spending limit tracking. The `KeysDb` and `LimitDb` classes define abstract interfaces for these operations, while `KeysDbD1` and `LimitDbD1` provide concrete implementations using Cloudflare's D1 database.

For details on the underlying database schema, see [D1 Database Schema](#8.1). For information on how these APIs are used in authentication, see [Authentication System](#4.2). For spending limit enforcement, see [Rate Limiting and Spending Limits](#4.3).

## Overview

The gateway uses two separate database abstraction classes to manage persistent state:

```mermaid
graph TB
    subgraph "Abstract Layer"
        KeysDb["KeysDb<br/>(abstract)"]
        LimitDb["LimitDb<br/>(abstract)"]
    end
    
    subgraph "D1 Implementation"
        KeysDbD1["KeysDbD1<br/>(extends KeysDb)"]
        LimitDbD1["LimitDbD1<br/>(extends LimitDb)"]
    end
    
    subgraph "D1 Database Tables"
        KeyStatusTable["keyStatus table<br/>(id, status, expiresAt)"]
        SpendTable["spend table<br/>(entityType, entityId, scope,<br/>scopeInterval, spendingLimit, spend)"]
    end
    
    subgraph "Gateway Usage"
        ApiKeyAuth["apiKeyAuth()<br/>gateway/src/auth.ts"]
        RecordSpend["recordSpend()<br/>gateway/src/gateway.ts"]
        DisableApiKey["disableApiKey()<br/>gateway/src/gateway.ts"]
    end
    
    KeysDb --> KeysDbD1
    LimitDb --> LimitDbD1
    
    KeysDbD1 --> KeyStatusTable
    LimitDbD1 --> SpendTable
    
    ApiKeyAuth --> KeysDbD1
    RecordSpend --> LimitDbD1
    DisableApiKey --> KeysDbD1
    DisableApiKey --> LimitDbD1
```

**Sources:** [gateway/src/db.ts:3-292](), [gateway/src/gateway.ts:1-386]()

## KeysDb API

### Abstract Base Class

The `KeysDb` abstract class defines the interface for API key management operations:

```typescript
abstract class KeysDb {
  abstract getApiKey(key: string): Promise<ApiKeyInfo | null>
  abstract disableKey(id: number, reason: string, newStatus: KeyStatus, expirationTtl?: number): Promise<void>
}
```

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `getApiKey` | `key: string` | `Promise<ApiKeyInfo \| null>` | Retrieve complete API key information including providers, spending limits, and status |
| `disableKey` | `id: number`<br/>`reason: string`<br/>`newStatus: KeyStatus`<br/>`expirationTtl?: number` | `Promise<void>` | Disable an API key by setting its status (blocked or limit-exceeded) with optional expiration |

**Sources:** [gateway/src/db.ts:3-7]()

### KeysDbD1 Implementation

`KeysDbD1` provides the D1 database implementation of the `KeysDb` interface:

```mermaid
graph LR
    KeysDbD1["KeysDbD1"]
    Constructor["constructor(db: D1Database)"]
    GetDbKeyStatus["getDbKeyStatus(keyId: number)"]
    DisableKey["disableKey(...)"]
    
    D1DB[("D1Database<br/>this.db")]
    KeyStatusTable[("keyStatus table")]
    
    KeysDbD1 --> Constructor
    KeysDbD1 --> GetDbKeyStatus
    KeysDbD1 --> DisableKey
    
    Constructor --> D1DB
    GetDbKeyStatus --> D1DB
    DisableKey --> D1DB
    
    D1DB --> KeyStatusTable
```

#### Constructor

The constructor accepts a `D1Database` instance and stores it for subsequent queries:

[gateway/src/db.ts:12-15]()

#### getDbKeyStatus Method

Retrieves the current status of a key from the `keyStatus` table, filtering out expired entries:

```sql
SELECT status FROM keyStatus 
WHERE id = ? and expiresAt > datetime('now')
```

This method returns `KeyStatus | undefined`. If no record exists or the record has expired, it returns `undefined`.

**Sources:** [gateway/src/db.ts:17-23]()

#### disableKey Method

Inserts or updates a key's status in the `keyStatus` table. The method handles two scenarios:

**With Expiration TTL:**
```sql
INSERT INTO keyStatus (id, status, expiresAt) 
VALUES (?, ?, datetime('now', ?))
ON CONFLICT (id) DO UPDATE SET 
  status = excluded.status, 
  expiresAt = excluded.expiresAt
```

**Permanent Disable (no TTL):**
```sql
INSERT INTO keyStatus (id, status) VALUES (?, ?)
ON CONFLICT (id) DO UPDATE SET 
  status = excluded.status, 
  expiresAt = null
```

The `expirationTtl` parameter is specified in seconds and converted to SQLite's interval format (e.g., `"300 seconds"`).

**Sources:** [gateway/src/db.ts:25-45]()

## LimitDb API

### Abstract Base Class

The `LimitDb` abstract class defines the interface for spending limit management:

```typescript
abstract class LimitDb {
  abstract incrementSpend(spendScopes: SpendScope[], spend: number): Promise<ExceededScope[]>
  abstract updateProjectLimits(projectId: number, update: LimitUpdate): Promise<void>
  abstract updateUserLimits(userId: number, update: LimitUpdate): Promise<void>
  abstract updateKeyLimits(keyId: number, update: KeyLimitUpdate): Promise<void>
  abstract spendStatus(entityType: EntityType, entityId?: number): Promise<SpendStatus[]>
}
```

| Method | Purpose |
|--------|---------|
| `incrementSpend` | Atomically increment spending across multiple scopes and return which limits were exceeded |
| `updateProjectLimits` | Update spending limits for a project (daily/weekly/monthly) |
| `updateUserLimits` | Update spending limits for a user (daily/weekly/monthly) |
| `updateKeyLimits` | Update spending limits for an API key (daily/weekly/monthly/total) |
| `spendStatus` | Query current spending and limits for entities |

**Sources:** [gateway/src/db.ts:92-103]()

### LimitDbD1 Implementation

```mermaid
graph TB
    LimitDbD1["LimitDbD1"]
    
    subgraph "Core Methods"
        IncrementSpend["incrementSpend()<br/>Atomic spend tracking"]
        UpdateProject["updateProjectLimits()"]
        UpdateUser["updateUserLimits()"]
        UpdateKey["updateKeyLimits()"]
        SpendStatus["spendStatus()"]
    end
    
    subgraph "Helper"
        UpdateSpendHelper["updateSpend()<br/>(protected)"]
    end
    
    subgraph "Database"
        SpendTable["spend table<br/>INSERT ON CONFLICT UPDATE"]
        BatchStmts["db.batch()<br/>Multiple statements"]
    end
    
    LimitDbD1 --> IncrementSpend
    LimitDbD1 --> UpdateProject
    LimitDbD1 --> UpdateUser
    LimitDbD1 --> UpdateKey
    LimitDbD1 --> SpendStatus
    
    IncrementSpend --> SpendTable
    UpdateProject --> UpdateSpendHelper
    UpdateUser --> UpdateSpendHelper
    UpdateKey --> UpdateSpendHelper
    UpdateSpendHelper --> BatchStmts
    BatchStmts --> SpendTable
    SpendStatus --> SpendTable
```

**Sources:** [gateway/src/db.ts:105-245]()

#### incrementSpend Method

The most critical method in `LimitDbD1`, `incrementSpend` performs atomic spend tracking across multiple scopes:

**Process Flow:**

1. Constructs a multi-row INSERT statement with all spend scopes
2. Uses `ON CONFLICT DO UPDATE` to increment existing spend values
3. Returns rows where `spend > spendingLimit` (exceeded limits)

**SQL Template:**
```sql
INSERT INTO spend (entityType, entityId, scope, scopeInterval, spendingLimit, spend)
VALUES (?, ?, ?, ?, ?, ?), (?, ?, ?, ?, ?, ?), ...
ON CONFLICT DO UPDATE SET spend = spend + EXCLUDED.spend
RETURNING entityType, scope, spend > spendingLimit as ex;
```

**Key Implementation Details:**

- `scopeInterval` uses `DISTANT_FUTURE` (65536) for total scope entries
- All values are batched into a single atomic transaction
- Returns `ExceededScope[]` containing entity types and scopes that exceeded limits

**Sources:** [gateway/src/db.ts:113-148]()

#### Update Limits Methods

The three update methods (`updateProjectLimits`, `updateUserLimits`, `updateKeyLimits`) follow a similar pattern:

1. Check which limit fields are defined (not `undefined`)
2. Build an array of update statements using the protected `updateSpend` helper
3. Execute all statements in a batch using `db.batch()`

**Limit Update Types:**

| Type | Scopes | Notes |
|------|--------|-------|
| `LimitUpdate` | `daily`, `weekly`, `monthly` | Used for projects and users |
| `KeyLimitUpdate` | `daily`, `weekly`, `monthly`, `total` | Used for keys only |

**Semantic Meanings:**
- `undefined`: Don't change the limit
- `null`: Remove the limit (unlimited)
- `number`: Set specific limit value

**Example for projects:**

[gateway/src/db.ts:150-165]()

**Sources:** [gateway/src/db.ts:150-200]()

#### spendStatus Method

Queries the current spending status for entities:

```sql
SELECT entityId, scope, scopeInterval, spendingLimit, spend
FROM spend
WHERE entityType = ? [AND entityId = ?]
```

Returns an array of `SpendStatus` objects containing:
- `entityId`: The entity's numeric ID
- `scope`: One of `'daily' | 'weekly' | 'monthly' | 'total'`
- `scopeInterval`: Date object for the interval boundary (null for total)
- `limit`: Current spending limit (null if unlimited)
- `spend`: Current accumulated spend

**Sources:** [gateway/src/db.ts:202-233]()

## Type System and Enumerations

### Entity Type System

The gateway uses numeric codes internally for entity types with bidirectional lookup tables:

```typescript
type EntityType = 'project' | 'user' | 'key'

const entityTypeLookup: Record<EntityType, number> = { 
  project: 1, 
  user: 2, 
  key: 3 
}

const reverseEntityTypeLookup: Record<1 | 2 | 3, EntityType> = { 
  1: 'project', 
  2: 'user', 
  3: 'key' 
}
```

**Sources:** [gateway/src/db.ts:48-51]()

### Scope Type System

Similar encoding for spending limit time scopes:

```typescript
type Scope = 'daily' | 'weekly' | 'monthly' | 'total'

const scopeLookup: Record<Scope, number> = { 
  daily: 1, 
  weekly: 2, 
  monthly: 3, 
  total: 4 
}

const reverseScopeLookup: Record<1 | 2 | 3 | 4, Scope> = { 
  1: 'daily', 
  2: 'weekly', 
  3: 'monthly', 
  4: 'total' 
}
```

**Sources:** [gateway/src/db.ts:53-56]()

### Core Data Types

#### SpendScope

Defines a spending scope to be incremented:

```typescript
interface SpendScope {
  entityType: EntityType
  entityId: number
  scope: Scope
  scopeInterval?: number  // null for total scope
  limit?: number          // optional limit value
}
```

**Sources:** [gateway/src/db.ts:58-66]()

#### ExceededScope

Returned when a spending limit is exceeded:

```typescript
interface ExceededScope {
  entityType: EntityType
  scope: Scope
}
```

**Sources:** [gateway/src/db.ts:68-71]()

#### LimitUpdate and KeyLimitUpdate

Used for updating spending limits:

```typescript
interface LimitUpdate {
  daily?: number | null
  weekly?: number | null
  monthly?: number | null
}

type KeyLimitUpdate = LimitUpdate & { 
  total?: number | null 
}
```

**Sources:** [gateway/src/db.ts:73-80]()

#### SpendStatus

Returned by `spendStatus` queries:

```typescript
interface SpendStatus {
  entityId: number
  scope: Scope
  scopeInterval: { date: Date; raw: number } | null
  limit: number | null
  spend: number
}
```

**Sources:** [gateway/src/db.ts:84-90]()

### Special Constants

**DISTANT_FUTURE:**
```typescript
const DISTANT_FUTURE = 65536  // Equates to 2149-06-07
```

Used as the `scopeInterval` value for `scope='total'` entries, since SQLite doesn't support null in primary keys. This date is far enough in the future to effectively represent "infinite."

**Sources:** [gateway/src/db.ts:82]()

## Usage in Gateway Operations

### Authentication Flow

```mermaid
sequenceDiagram
    participant Auth as "apiKeyAuth()"
    participant Cache as "KV Cache"
    participant KeysDb as "KeysDbD1"
    participant D1 as "D1 Database"
    
    Auth->>Cache: Check cached key
    alt Cache Miss
        Auth->>KeysDb: getApiKey(key)
        KeysDb->>D1: Query key + status
        D1-->>KeysDb: ApiKeyInfo
        KeysDb->>D1: getDbKeyStatus(id)
        D1-->>KeysDb: KeyStatus
        KeysDb-->>Auth: ApiKeyInfo
        Auth->>Cache: Store in KV
    else Cache Hit
        Cache-->>Auth: ApiKeyInfo
    end
```

The `KeysDb.getApiKey` method is called during authentication when the KV cache misses. Custom implementations must join configuration data with the `keyStatus` table to determine the current key status.

**Sources:** [gateway/src/gateway.ts:33-37]()

### Spend Recording Flow

```mermaid
sequenceDiagram
    participant Gateway as "gatewayWithLimiter()"
    participant Proxy as "ProviderProxy"
    participant RecordSpend as "recordSpend()"
    participant LimitDb as "LimitDbD1"
    participant Disable as "disableApiKey()"
    
    Gateway->>Proxy: dispatch request
    Proxy-->>Gateway: response + cost
    Gateway->>RecordSpend: cost
    RecordSpend->>RecordSpend: Build SpendScope[]
    RecordSpend->>LimitDb: incrementSpend(scopes, cost)
    LimitDb-->>RecordSpend: ExceededScope[]
    
    alt Limits Exceeded
        RecordSpend->>Disable: disable key
        Disable->>LimitDb: Set cache
        Disable->>KeysDb: disableKey()
    end
```

After a successful AI provider request:

1. Cost is extracted from the response
2. `recordSpend` constructs up to 10 `SpendScope` entries (key/user/project × daily/weekly/monthly/total)
3. `incrementSpend` atomically updates all scopes
4. If any limits are exceeded, the key is disabled with calculated TTL

**Sources:** [gateway/src/gateway.ts:303-351]()

### Key Disabling Process

When an API key exceeds spending limits or is blocked for other reasons:

```mermaid
graph TB
    DisableCall["disableApiKey()"]
    SetCache["setApiKeyCache()<br/>Update KV with new status"]
    UpdateDb["keysDb.disableKey()<br/>Update keyStatus table"]
    CalcTTL["calculateExpirationTtl()<br/>Determine when to re-enable"]
    
    DisableCall --> CalcTTL
    CalcTTL --> SetCache
    CalcTTL --> UpdateDb
    
    SetCache -.->|"expirationTtl"| KV["KV Store"]
    UpdateDb -.->|"expirationTtl"| D1["D1 keyStatus table"]
```

The `expirationTtl` is calculated based on which scope was exceeded:
- **Total**: No expiration (permanently disabled)
- **Monthly**: Expires at end of current month
- **Weekly**: Expires at end of current week (Sunday)
- **Daily**: Expires at end of current day

**Sources:** [gateway/src/gateway.ts:286-301](), [gateway/src/gateway.ts:364-381]()

## Time Interval Calculations

The gateway uses integer representations of dates for efficient storage and comparison:

```typescript
function dateAsInt(date: Date): number {
  return Math.floor(date.getTime() / MS_PER_DAY)
}

function intAsDate(days: number): Date {
  return new Date(days * MS_PER_DAY)
}
```

**Current Scope Intervals:**
```typescript
function currentScopeIntervals(): ScopeIntervals {
  const now = new Date()
  const day = new Date(now)
  day.setUTCHours(0, 0, 0, 0)
  return { 
    day: dateAsInt(day), 
    eow: dateAsInt(endOfWeek(now)), 
    eom: dateAsInt(endOfMonth(now)) 
  }
}
```

**End of Week Calculation:**
- Week ends on Sunday (UTC day 0)
- If current day is Sunday, returns the current date
- Otherwise, advances to next Sunday

**End of Month Calculation:**
- Advances to next month, then sets day to 0 (last day of current month)

**Sources:** [gateway/src/db.ts:247-291]()

## Implementation Considerations

### Abstraction Pattern

The abstract base classes (`KeysDb` and `LimitDb`) enable:

1. **Testing**: Mock implementations can be provided for unit tests without requiring a D1 database
2. **Alternative Backends**: Future implementations could use different storage systems
3. **Configuration Sources**: `KeysDb.getApiKey` can be implemented to read from configuration files, APIs, or databases

### Atomic Operations

`LimitDbD1.incrementSpend` uses a single SQL statement to ensure atomicity. This prevents race conditions when multiple concurrent requests from the same key attempt to increment spending simultaneously.

### Performance Optimization

- The `keyStatus` table is queried separately from API key configuration to enable caching strategies
- Batch operations (`db.batch()`) are used when updating multiple limits
- The `DISTANT_FUTURE` constant avoids null checks in queries

### Error Handling

Neither `KeysDb` nor `LimitDb` throw exceptions for normal conditions:
- `getApiKey` returns `null` for non-existent keys
- `incrementSpend` returns empty array when no limits are exceeded
- Update methods succeed silently if the entity doesn't exist

**Sources:** [gateway/src/db.ts:3-292]()

---

# Page: KV Cache Strategy

# KV Cache Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)
- [gateway/test/gateway.spec.ts](gateway/test/gateway.spec.ts)
- [gateway/test/gateway.spec.ts.snap](gateway/test/gateway.spec.ts.snap)

</details>



This document describes the KV-based caching system used for API key authentication in the Pydantic AI Gateway. The caching strategy is designed to minimize database queries while maintaining the ability to invalidate cached entries when project configuration changes or spending limits are exceeded.

For information about the underlying database schema and API key storage, see [D1 Database Schema](#8.1). For details on API key management operations, see [KeysDb and LimitDb APIs](#8.2). For the authentication flow that uses this cache, see [Authentication System](#4.2).

## Cache Architecture Overview

The KV cache strategy uses a two-tier caching mechanism consisting of API key cache entries and project state markers. Each cached API key entry includes metadata that references the project state at the time of caching. This design enables efficient project-wide cache invalidation without scanning or deleting individual cache entries.

```mermaid
graph TB
    subgraph "Request Flow"
        Request["Request with API Key"]
        Auth["apiKeyAuth()"]
        CacheCheck["Check KV Cache"]
        ProjectStateCheck["Validate Project State"]
        CacheHit["Return Cached ApiKeyInfo"]
        DBFetch["Fetch from D1 Database"]
        CacheSet["Cache ApiKeyInfo with Project State Metadata"]
    end
    
    subgraph "KV Store"
        APIKeyCache["apiKeyAuth:v:key<br/>Value: ApiKeyInfo JSON<br/>Metadata: projectState UUID"]
        ProjectStateCache["projectState:v:projectId<br/>Value: UUID"]
    end
    
    subgraph "D1 Database"
        KeysTable["Keys Table<br/>(Source of Truth)"]
    end
    
    Request --> Auth
    Auth --> CacheCheck
    CacheCheck --> APIKeyCache
    
    CacheCheck --> ProjectStateCheck
    ProjectStateCheck --> ProjectStateCache
    
    ProjectStateCheck -->|"State Matches"| CacheHit
    ProjectStateCheck -->|"State Mismatch or Cache Miss"| DBFetch
    
    DBFetch --> KeysTable
    DBFetch --> CacheSet
    CacheSet --> APIKeyCache
    CacheSet --> ProjectStateCache
```

**Sources:** [gateway/src/auth.ts:1-128](), [gateway/test/gateway.spec.ts:462-530]()

## Cache Key Structure

The cache uses namespaced keys to separate API key data from project state markers. The `kvVersion` parameter allows for cache versioning across deployments, enabling cache invalidation by changing the version string.

| Cache Type | Key Format | Value Type | Metadata Type | Purpose |
|------------|-----------|------------|---------------|---------|
| API Key | `apiKeyAuth:{kvVersion}:{key}` | `ApiKeyInfo` JSON | Project state UUID (string) | Stores full API key information including providers, limits, and status |
| Project State | `projectState:{kvVersion}:{projectId}` | UUID string | None | Invalidation marker for all keys in a project |

The cache key construction functions ensure consistent formatting:

```typescript
const apiKeyCacheKey = (key: string, kvVersion: string) => 
  `apiKeyAuth:${kvVersion}:${key}`

const projectStateCacheKey = (project: number, kvVersion: string) => 
  `projectState:${kvVersion}:${project}`
```

**Sources:** [gateway/src/auth.ts:120-121]()

## Cache Lookup and Validation

The cache lookup process implements a validation mechanism that checks both cache presence and project state consistency. This ensures that cached entries are only used when the project configuration has not changed since caching.

```mermaid
sequenceDiagram
    participant Request
    participant apiKeyAuth
    participant KV_APIKey as "KV: apiKeyAuth:v:key"
    participant KV_Project as "KV: projectState:v:projectId"
    participant RateLimiter
    participant D1_Database as "D1 Database"
    
    Request->>apiKeyAuth: "API Key: healthy"
    
    apiKeyAuth->>KV_APIKey: "getWithMetadata()"
    KV_APIKey-->>apiKeyAuth: "{ value: ApiKeyInfo, metadata: 'uuid-123' }"
    
    alt Cache Hit
        apiKeyAuth->>KV_Project: "get(projectStateCacheKey)"
        KV_Project-->>apiKeyAuth: "'uuid-123'"
        
        apiKeyAuth->>RateLimiter: "requestStart(apiKeyInfo)"
        RateLimiter-->>apiKeyAuth: "null (allowed)"
        
        apiKeyAuth->>apiKeyAuth: "Compare: 'uuid-123' === 'uuid-123'"
        Note over apiKeyAuth: "Project state matches"
        apiKeyAuth-->>Request: "Return cached ApiKeyInfo"
    else Cache Miss or State Mismatch
        Note over apiKeyAuth: "Project state mismatch or null cache"
        apiKeyAuth->>D1_Database: "keysDb.getApiKey(key)"
        D1_Database-->>apiKeyAuth: "ApiKeyInfo"
        
        apiKeyAuth->>RateLimiter: "requestStart(apiKeyInfo)"
        RateLimiter-->>apiKeyAuth: "null (allowed)"
        
        apiKeyAuth->>apiKeyAuth: "runAfter: setApiKeyCache()"
        Note over apiKeyAuth: "Cache set asynchronously"
        apiKeyAuth-->>Request: "Return ApiKeyInfo from DB"
    end
```

The validation logic handles three scenarios:

1. **Cache hit with matching state**: Returns cached value immediately
2. **Cache hit with mismatched state**: Refetches from database
3. **Cache miss or null project state**: Fetches from database and caches

**Sources:** [gateway/src/auth.ts:8-60](), [gateway/test/gateway.spec.ts:462-512](), [gateway/test/auth.spec.ts:46-111]()

## Cache Lifecycle

### Cache Lookup

The `apiKeyAuth` function performs cache lookup as the first step in authentication:

```typescript
const cacheKey = apiKeyCacheKey(key, options.kvVersion)
const cacheResult = await options.kv.getWithMetadata<ApiKeyInfo, string>(cacheKey, { type: 'json' })

if (cacheResult?.value) {
  const apiKeyInfo = cacheResult.value
  const projectState = await options.kv.get(projectStateCacheKey(apiKeyInfo.project, options.kvVersion))
  
  // Cache is valid if project state matches metadata, or if projectState is null (first deployment)
  if (projectState === null || projectState === cacheResult.metadata) {
    return apiKeyInfo
  }
}
```

**Key behaviors:**
- Uses `getWithMetadata()` to retrieve both value and project state metadata
- Fetches current project state separately
- Validates cache by comparing metadata with current project state
- Treats `null` project state as valid (for first deployment scenario)

**Sources:** [gateway/src/auth.ts:24-45]()

### Cache Setting

Cache entries are set asynchronously using the `runAfter` utility to avoid blocking the request:

```typescript
export async function setApiKeyCache(
  apiKey: ApiKeyInfo,
  options: Pick<GatewayOptions, 'kv' | 'kvVersion'>,
  expirationTtl?: number,
) {
  const projectState = await options.kv.get(projectStateCacheKey(apiKey.project, options.kvVersion))

  await options.kv.put(apiKeyCacheKey(apiKey.key, options.kvVersion), JSON.stringify(apiKey), {
    metadata: projectState,
    expirationTtl: expirationTtl ?? CACHE_TTL,
  })
}
```

**Configuration:**
- **Default TTL**: 30 days (`CACHE_TTL = 86400 * 30`)
- **Custom TTL**: Can be overridden via `expirationTtl` parameter (used for rate limiting)
- **Metadata**: Stores current project state UUID for validation
- **Async execution**: Called via `runAfter(ctx, 'setApiKeyCache', setApiKeyCache(...))`

**Sources:** [gateway/src/auth.ts:6](), [gateway/src/auth.ts:62-76]()

### Cache Expiration Scenarios

| Scenario | TTL | Reason |
|----------|-----|--------|
| Normal caching | 30 days | Default behavior for valid API keys |
| Rate limit exceeded | Custom (0 to 86400 seconds) | Matches the time until limit scope resets |
| Manual invalidation | Immediate deletion | Administrative action via `deleteApiKeyCache` |

**Sources:** [gateway/src/auth.ts:6](), [gateway/src/auth.ts:72-74]()

## Project State Invalidation

The project state invalidation mechanism enables cache invalidation for all API keys within a project without iterating through individual cache entries. This is critical when project configuration changes (e.g., provider settings, spending limits).

```mermaid
graph TB
    subgraph "Before Invalidation"
        ProjectState1["projectState:v:2<br/>Value: 'uuid-old'"]
        Key1["apiKeyAuth:v:key1<br/>Metadata: 'uuid-old'"]
        Key2["apiKeyAuth:v:key2<br/>Metadata: 'uuid-old'"]
        Key3["apiKeyAuth:v:key3<br/>Metadata: 'uuid-old'"]
        
        ProjectState1 -.->|"Validates"| Key1
        ProjectState1 -.->|"Validates"| Key2
        ProjectState1 -.->|"Validates"| Key3
    end
    
    Change["changeProjectState(2, options)"]
    
    subgraph "After Invalidation"
        ProjectState2["projectState:v:2<br/>Value: 'uuid-new'"]
        Key1b["apiKeyAuth:v:key1<br/>Metadata: 'uuid-old'"]
        Key2b["apiKeyAuth:v:key2<br/>Metadata: 'uuid-old'"]
        Key3b["apiKeyAuth:v:key3<br/>Metadata: 'uuid-old'"]
        
        ProjectState2 -.->|"Invalidates"| Key1b
        ProjectState2 -.->|"Invalidates"| Key2b
        ProjectState2 -.->|"Invalidates"| Key3b
    end
    
    Change --> ProjectState2
    
    style Key1b fill:#ffcccc
    style Key2b fill:#ffcccc
    style Key3b fill:#ffcccc
```

### Implementation

The `changeProjectState` function updates the project state marker with a new UUID:

```typescript
export async function changeProjectState(project: number, options: Pick<GatewayOptions, 'kv' | 'kvVersion'>) {
  const cacheKey = projectStateCacheKey(project, options.kvVersion)
  await options.kv.put(cacheKey, crypto.randomUUID(), { expirationTtl: CACHE_TTL })
}
```

**How invalidation works:**
1. New UUID is generated via `crypto.randomUUID()`
2. Project state key is updated with the new UUID
3. All cached API keys for this project retain old UUID in metadata
4. Next cache lookup compares metadata (old UUID) with current state (new UUID)
5. Mismatch triggers refetch from database
6. New cache entry stored with new UUID in metadata

**Sources:** [gateway/src/auth.ts:85-88](), [gateway/test/auth.spec.ts:74-110]()

## Cache Management Operations

### Delete API Key Cache

Removes a specific API key from the cache. Typically used when an API key is deleted or its permissions change in a way that requires immediate effect:

```typescript
export async function deleteApiKeyCache(
  apiKey: Pick<ApiKeyInfo, 'key'>,
  options: Pick<GatewayOptions, 'kv' | 'kvVersion'>,
) {
  await options.kv.delete(apiKeyCacheKey(apiKey.key, options.kvVersion))
}
```

**Use cases:**
- API key is permanently deleted
- API key credentials are rotated
- Immediate cache invalidation required for a single key

**Sources:** [gateway/src/auth.ts:78-83](), [gateway/test/gateway.spec.ts:532-550]()

### Set API Key Cache

Manually sets or updates a cache entry. Used internally by `apiKeyAuth` but can also be called directly:

```typescript
await setApiKeyCache(apiKeyInfo, options, customTTL)
```

**Parameters:**
- `apiKeyInfo`: Complete `ApiKeyInfo` object to cache
- `options`: Contains `kv` namespace and `kvVersion`
- `expirationTtl`: Optional custom TTL (defaults to 30 days)

**Sources:** [gateway/src/auth.ts:62-76]()

### Change Project State

Invalidates all cached API keys for a project by updating the project state UUID:

```typescript
await changeProjectState(projectId, options)
```

**When to use:**
- Project provider configuration changes
- Project spending limits are updated
- Any project-level setting that affects API key behavior

**Sources:** [gateway/src/auth.ts:85-88](), [gateway/src/index.ts:26]()

## Integration with Rate Limiting

The cache strategy integrates closely with the rate limiting system to handle spending limit enforcement. When an API key exceeds its spending limit, the cache entry can be updated with a shortened TTL that matches the time until the limit scope resets.

```mermaid
sequenceDiagram
    participant Request
    participant apiKeyAuth
    participant RateLimiter
    participant LimitDb
    participant KV_Cache as "KV Cache"
    participant KeysDb
    
    Request->>apiKeyAuth: "API Key: tiny-limit"
    apiKeyAuth->>KV_Cache: "Get cached ApiKeyInfo"
    KV_Cache-->>apiKeyAuth: "Cache miss"
    
    apiKeyAuth->>KeysDb: "getApiKey('tiny-limit')"
    KeysDb-->>apiKeyAuth: "ApiKeyInfo"
    
    apiKeyAuth->>RateLimiter: "requestStart(apiKeyInfo)"
    RateLimiter->>LimitDb: "Check spending limits"
    LimitDb-->>RateLimiter: "Limit exceeded"
    
    RateLimiter->>KeysDb: "disableKey(id, 'limit-exceeded', expirationTtl)"
    Note over RateLimiter: "expirationTtl = seconds until scope resets"
    
    RateLimiter->>KV_Cache: "setApiKeyCache(updatedInfo, expirationTtl)"
    Note over KV_Cache: "Cache expires when limit scope resets"
    
    RateLimiter-->>apiKeyAuth: "'Key limit-exceeded' error"
    apiKeyAuth-->>Request: "403 Forbidden"
```

**Key behaviors:**

1. **Rate limiter checks limits**: Before request proceeds, rate limiter validates spending limits
2. **Limit exceeded**: If any limit is exceeded, key status is updated to `limit-exceeded`
3. **Dynamic TTL calculation**: `expirationTtl` is set to the time until the limit scope resets (e.g., seconds until end of day for daily limits)
4. **Cache updated**: Key is cached with new status and custom TTL
5. **Automatic expiry**: Cache entry expires when the limit scope resets, allowing automatic re-enabling

**TTL calculation example:**
- If daily limit exceeded at 3:00 PM, `expirationTtl = 9 hours = 32400 seconds`
- Cache expires at midnight, allowing requests to proceed the next day
- No manual intervention required to re-enable the key

**Sources:** [gateway/test/gateway.spec.ts:81-148](), [gateway/src/auth.ts:72-74]()

## Cache Behavior Edge Cases

### First Deployment Scenario

When the gateway is first deployed, no project state keys exist in KV. The cache validation logic treats `null` project state as valid to avoid unnecessary database queries:

```typescript
if (projectState === null || projectState === cacheResult.metadata) {
  return apiKeyInfo
}
```

**Rationale:** On first deployment, all caches are fresh and there's no prior configuration to invalidate against.

**Sources:** [gateway/src/auth.ts:41](), [gateway/test/gateway.spec.ts:495-512]()

### Rate Limiter Started Flag

The cache lookup includes rate limiter integration, but the `rateLimiterStarted` flag prevents double-counting:

```typescript
let rateLimiterStarted = false

if (cacheResult?.value) {
  const limiterResult = await rateLimiter.requestStart(apiKeyInfo)
  // ... validation logic ...
  rateLimiterStarted = true
}

if (!rateLimiterStarted) {
  const limiterResult = await rateLimiter.requestStart(apiKeyInfo)
  // ... process result ...
}
```

This ensures that even if cache validation fails and database fetch is required, the rate limiter is only called once per request.

**Sources:** [gateway/src/auth.ts:26-55]()

### Zero TTL for Immediate Expiry

The cache setting logic explicitly handles `0` as a valid TTL for immediate expiry:

```typescript
expirationTtl: expirationTtl ?? CACHE_TTL
```

**Important:** Uses nullish coalescing (`??`) instead of logical OR (`||`) because:
- `0 || CACHE_TTL` would incorrectly default to `CACHE_TTL` (treating 0 as falsy)
- `0 ?? CACHE_TTL` correctly uses `0` for immediate expiration

This is critical for rate limiting scenarios where the limit resets in less than a second.

**Sources:** [gateway/src/auth.ts:71-74]()

## Performance Characteristics

| Operation | Typical Latency | KV Reads | KV Writes | D1 Queries |
|-----------|----------------|----------|-----------|------------|
| Cache hit (valid state) | ~5-10ms | 2 (key + project state) | 0 | 0 |
| Cache miss | ~20-50ms | 1 (cache miss) | 1 (async cache set) | 1 (getApiKey) |
| Cache invalidation (project) | ~5ms | 0 | 1 (project state) | 0 |
| Cache deletion (single key) | ~5ms | 0 | 0 (delete) | 0 |

**Cache hit rate optimization:**
- 30-day TTL maximizes cache hits for stable configurations
- Project state validation adds minimal overhead (single KV read)
- Asynchronous cache setting (`runAfter`) doesn't block request processing

**Sources:** [gateway/src/auth.ts:1-128](), [gateway/src/utils.ts:33-44]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/test/worker.ts](gateway/test/worker.ts)
- [proxy-vcr/proxy_vcr/main.py](proxy-vcr/proxy_vcr/main.py)

</details>



This document explains the testing infrastructure and development workflows for the Pydantic AI Gateway. The gateway uses a hybrid testing approach that combines mock database fixtures with a VCR-based proxy system to record and replay real AI provider interactions.

For information about the gateway's core request processing, see [Gateway Core](#4). For details on specific provider implementations, see [Provider Integrations](#6).

## Testing Architecture

The gateway's testing system consists of three main components:

1. **Test Worker** - A TypeScript test environment that provides mock database implementations and predefined API key scenarios
2. **VCR Proxy** - A Python HTTP proxy that records real AI provider interactions to YAML cassettes for deterministic replay
3. **Test Suite** - Vitest-based tests that exercise the gateway's functionality with both unit and integration tests

### Test Environment Flow

```mermaid
graph TB
    TestSuite["Test Suite<br/>(Vitest)"]
    TestWorker["buildGatewayEnv()<br/>gateway/test/worker.ts"]
    TestKeysDB["TestKeysDB<br/>Mock Database"]
    
    subgraph "Test Fixtures"
        HealthyKey["paig_healthy<br/>normal limits"]
        DisabledKey["paig_disabled<br/>disabled status"]
        TinyLimit["paig_tiny-limit<br/>$0.01 daily limit"]
        FallbackKey["paig_fallback-test<br/>multi-provider"]
    end
    
    Gateway["Gateway Code<br/>gatewayFetch()"]
    VCRProxy["VCR Proxy Server<br/>localhost:8005<br/>proxy-vcr/main.py"]
    
    subgraph "VCR System"
        VCRLib["VCR Library<br/>Record Mode: ONCE"]
        Cassettes["YAML Cassettes<br/>proxy_vcr/cassettes/"]
        HashKey["SHA256 Hash<br/>of request body"]
    end
    
    LiveAPI["Live AI Providers<br/>OpenAI, Anthropic, etc."]
    
    TestSuite --> TestWorker
    TestWorker --> TestKeysDB
    TestKeysDB --> HealthyKey
    TestKeysDB --> DisabledKey
    TestKeysDB --> TinyLimit
    TestKeysDB --> FallbackKey
    
    TestWorker --> Gateway
    Gateway --> VCRProxy
    VCRProxy --> VCRLib
    VCRLib --> HashKey
    HashKey --> Cassettes
    
    VCRLib -.->|"first request"| LiveAPI
    Cassettes -.->|"replay"| VCRLib
    
    style TestWorker fill:#f9f9f9
    style VCRProxy fill:#f9f9f9
    style Cassettes fill:#f9f9f9
```

**Sources:** [gateway/test/worker.ts:1-217](), [proxy-vcr/proxy_vcr/main.py:1-164]()

## Test Worker Environment

The test worker provides a complete gateway environment for testing through the `buildGatewayEnv()` function. This function constructs a `GatewayOptions` object with mock database implementations and test-specific configurations.

### Key Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `TestKeysDB` | Extends `KeysDbD1` | Provides predefined API key fixtures without database queries |
| `LimitDbD1` | Real implementation | Uses actual D1 database for spend tracking (reset between tests) |
| `subFetch` | Mock function | Allows tests to intercept and control HTTP requests |
| `kvVersion` | `"test"` | Ensures cache keys are isolated during testing |

**Sources:** [gateway/test/worker.ts:28-47]()

### API Key Fixtures

The `TestKeysDB` class defines four predefined API key scenarios accessible through string keys:

```mermaid
graph LR
    subgraph "TestKeysDB.getApiKey()"
        Switch["Switch on key"]
    end
    
    subgraph "Test Key Scenarios"
        Healthy["paig_healthy<br/>ID: 4<br/>Normal limits<br/>All providers"]
        Disabled["paig_disabled<br/>ID: 5<br/>Status: disabled<br/>All providers"]
        TinyLimit["paig_tiny-limit<br/>ID: 6<br/>$0.01 daily limit<br/>Test provider only"]
        Fallback["paig_fallback-test<br/>ID: 7<br/>Multi-provider<br/>Fallback routing"]
    end
    
    Switch --> Healthy
    Switch --> Disabled
    Switch --> TinyLimit
    Switch --> Fallback
```

**Sources:** [gateway/test/worker.ts:118-211]()

#### Fixture Details

**`paig_healthy`** - Standard test key with realistic limits:
- Key daily limit: $1
- Key total limit: $2
- User weekly limit: $3
- Project monthly limit: $4
- Access to all providers (openai, groq, anthropic, bedrock, google-vertex)
- Routing groups configured for each provider
- OpenTelemetry settings included

**`paig_disabled`** - Tests disabled key handling:
- Status: `"disabled"`
- Should reject all requests with 403 Forbidden
- Used to verify authentication enforcement

**`paig_tiny-limit`** - Tests spending limit enforcement:
- Key daily limit: $0.01 (very low)
- Used to test limit-exceeded scenarios
- Only has access to test provider

**`paig_fallback-test`** - Tests provider fallback logic:
- Two test providers configured: `test1` and `test2`
- Routing group with both providers
- Used to verify failover behavior when first provider fails

**Sources:** [gateway/test/worker.ts:122-207]()

### Provider Configuration

Each test key's providers point to the VCR proxy running on `localhost:8005`:

```typescript
{
  key: 'openai',
  baseUrl: 'http://localhost:8005/openai',
  providerId: 'openai',
  injectCost: true,
  credentials: env.OPENAI_API_KEY,
}
```

This configuration ensures all provider requests during tests are routed through the VCR proxy for recording/replay.

**Sources:** [gateway/test/worker.ts:66-116]()

### Disable Event Tracking

The test environment tracks when API keys are disabled due to spending limit violations:

```typescript
export interface DisableEvent {
  id: number
  reason: string
  newStatus: string
  expirationTtl?: number
}
```

Tests can pass a `disableEvents` array to `buildGatewayEnv()`, and the `TestKeysDB.disableKey()` method will append to this array whenever a key is disabled. This allows tests to verify that spending limits trigger the correct key disabling behavior.

**Sources:** [gateway/test/worker.ts:21-26](), [gateway/test/worker.ts:213-216]()

## VCR Proxy System

The VCR proxy is a Python-based HTTP proxy server that records real AI provider interactions and replays them deterministically in tests. This approach provides several benefits:

- **Deterministic tests** - Recorded responses are consistent across test runs
- **No API costs** - After initial recording, tests replay cached responses
- **No rate limits** - Tests don't hit provider rate limits
- **Offline testing** - Tests work without internet connectivity

### VCR Proxy Architecture

```mermaid
graph TB
    Request["HTTP Request<br/>from Gateway"]
    ProxyEndpoint["Starlette Route<br/>/{path:path}"]
    
    subgraph "VCR Decision Flow"
        SelectProvider["select_provider()<br/>Extract provider from path"]
        CalculateHash["SHA256 hash<br/>of request body"]
        BuildCassetteName["cassette_name()<br/>provider-hash.yaml"]
        CheckCassette["VCR Check"]
    end
    
    subgraph "VCR Library"
        CassetteExists{"Cassette<br/>exists?"}
        RecordMode["Record Mode: ONCE"]
    end
    
    Cassettes["YAML Cassettes<br/>proxy_vcr/cassettes/"]
    LiveProvider["Live AI Provider"]
    Response["HTTP Response<br/>to Gateway"]
    
    Request --> ProxyEndpoint
    ProxyEndpoint --> SelectProvider
    SelectProvider --> CalculateHash
    CalculateHash --> BuildCassetteName
    BuildCassetteName --> CheckCassette
    CheckCassette --> CassetteExists
    
    CassetteExists -->|"Yes"| Cassettes
    CassetteExists -->|"No"| LiveProvider
    LiveProvider --> RecordMode
    RecordMode --> Cassettes
    
    Cassettes --> Response
```

**Sources:** [proxy-vcr/proxy_vcr/main.py:43-116]()

### VCR Configuration

The VCR library is configured with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `serializer` | `"yaml"` | Human-readable cassette format |
| `cassette_library_dir` | `proxy_vcr/cassettes/` | Storage location for recordings |
| `record_mode` | `RecordMode.ONCE` | Record new interactions, replay existing |
| `match_on` | `['uri', 'method', 'query']` | How to match requests to cassettes |
| `filter_headers` | `['Authorization', 'x-api-key', ...]` | Sensitive headers to exclude from recordings |

The `ONCE` record mode means:
- If a cassette doesn't exist, the proxy forwards the request to the real provider and records the response
- If a cassette exists, the proxy replays the recorded response without contacting the provider
- To re-record a cassette, delete the YAML file and run the test again

**Sources:** [proxy-vcr/proxy_vcr/main.py:28-34]()

### Cassette Naming

Cassettes are named using a provider prefix and a unique identifier:

```python
def cassette_name(provider: str, vcr_suffix: str) -> str:
    return f'{provider}-{vcr_suffix}.yaml'
```

The `vcr_suffix` is determined by:
1. The `x-vcr-filename` header if present (for custom naming)
2. Otherwise, a SHA256 hash of the request body

This ensures each unique request gets its own cassette file, allowing tests to use different requests without collision.

**Sources:** [proxy-vcr/proxy_vcr/main.py:142-143](), [proxy-vcr/proxy_vcr/main.py:48]()

### Provider Support

The proxy supports five AI providers with provider-specific handling:

| Provider | Path Prefix | Base URL | Authentication |
|----------|------------|----------|----------------|
| OpenAI | `/openai` | `https://api.openai.com/v1` | Authorization header |
| Groq | `/groq` | `https://api.groq.com` | Authorization header |
| Anthropic | `/anthropic` | `https://api.anthropic.com` | x-api-key header |
| AWS Bedrock | `/bedrock` | `https://bedrock-runtime.us-east-1.amazonaws.com` | Authorization + x-amz-security-token |
| Google Vertex | `/google-vertex` | `https://aiplatform.googleapis.com` | Authorization header + host header |

Each provider has custom header handling to match the provider's API requirements. For example, Anthropic requires the `anthropic-version` header, and Google Vertex requires the `host` header to be set correctly.

**Sources:** [proxy-vcr/proxy_vcr/main.py:18-22](), [proxy-vcr/proxy_vcr/main.py:52-104]()

### Streaming Response Support

The proxy handles streaming responses (Server-Sent Events and AWS EventStream):

```python
content_type = response.headers.get('content-type')
if content_type and content_type.startswith(('text/event-stream', 'application/vnd.amazon.eventstream')):
    async def generator():
        async for chunk in response.aiter_bytes():
            yield chunk
    return StreamingResponse(generator(), status_code=response.status_code, headers={'content-type': content_type})
```

This ensures that streaming responses from providers are correctly proxied and recorded to cassettes.

**Sources:** [proxy-vcr/proxy_vcr/main.py:107-114]()

## Running Tests

### Prerequisites

1. **Install Dependencies**
   ```bash
   # TypeScript dependencies
   npm install
   
   # Python dependencies (for VCR proxy)
   cd proxy-vcr
   uv sync
   ```

2. **Start VCR Proxy**
   ```bash
   cd proxy-vcr
   uv run python -m proxy_vcr.main
   ```
   
   The proxy starts on `http://localhost:8005` and watches for code changes.

3. **Configure Environment Variables**
   
   Create a `.dev.vars` file with provider credentials:
   ```bash
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   GROQ_API_KEY=gsk_...
   GOOGLE_SERVICE_ACCOUNT_KEY={"type":"service_account",...}
   AWS_BEARER_TOKEN_BEDROCK=...
   ```
   
   These are only needed when recording new cassettes. For replaying existing cassettes, dummy values work.

### Running the Test Suite

```bash
# Run all tests
npm test

# Run specific test file
npm test -- gateway/test/providers/openai.test.ts

# Watch mode for development
npm test -- --watch

# Update snapshots
npm test -- -u
```

**Sources:** Files referenced from standard npm test workflows

### Test Database Setup

The gateway tests use Cloudflare's D1 database. The test environment:

1. **Database Initialization** - Tests use a real D1 instance (configured in `wrangler.toml`)
2. **Schema Application** - The database schema is applied before tests run
3. **Isolation** - Each test should clean up its spend records to avoid interference
4. **Reset** - The `spend` table is typically cleared between test runs

The `LimitDbD1` implementation is used in tests with a real D1 database, ensuring spending limit logic is tested against actual SQL queries.

**Sources:** [gateway/test/worker.ts:39]()

## Writing Tests

### Basic Test Structure

A typical gateway test follows this pattern:

```typescript
import { expect, test } from 'vitest'
import worker, { buildGatewayEnv } from './worker'

test('description', async () => {
  const env = getMiniflareBindings()
  const disableEvents: DisableEvent[] = []
  
  const request = new Request('http://localhost/openai/chat/completions', {
    method: 'POST',
    headers: {
      'Authorization': 'Bearer paig_healthy',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: 'gpt-4',
      messages: [{role: 'user', content: 'test'}],
    }),
  })
  
  const options = buildGatewayEnv(env, disableEvents, fetch)
  const response = await gatewayFetch(request, new URL(request.url), ctx, options)
  
  expect(response.status).toBe(200)
})
```

**Sources:** Inferred from test patterns in [gateway/test/worker.ts:1-217]()

### Testing Different Scenarios

**Test Disabled Key:**
```typescript
test('rejects disabled key', async () => {
  const request = new Request('http://localhost/openai/chat/completions', {
    method: 'POST',
    headers: { 'Authorization': 'Bearer paig_disabled' },
    body: JSON.stringify({...}),
  })
  
  const response = await gatewayFetch(request, url, ctx, options)
  expect(response.status).toBe(403)
})
```

**Test Spending Limits:**
```typescript
test('enforces daily spending limit', async () => {
  const disableEvents: DisableEvent[] = []
  const options = buildGatewayEnv(env, disableEvents, fetch)
  
  // Make request that exceeds tiny-limit key's $0.01 daily limit
  const request = new Request('http://localhost/openai/chat/completions', {
    method: 'POST',
    headers: { 'Authorization': 'Bearer paig_tiny-limit' },
    body: JSON.stringify({
      model: 'gpt-4',
      messages: [{role: 'user', content: 'long message...'}],
    }),
  })
  
  const response = await gatewayFetch(request, url, ctx, options)
  
  // Check that key was disabled
  expect(disableEvents).toHaveLength(1)
  expect(disableEvents[0].reason).toContain('daily')
})
```

**Test Provider Fallback:**
```typescript
test('falls back to second provider on error', async () => {
  // Use fallback-test key which has test1 and test2 providers
  const mockFetch = vi.fn()
    .mockResolvedValueOnce(new Response(null, { status: 500 })) // test1 fails
    .mockResolvedValueOnce(new Response(JSON.stringify({...}), { status: 200 })) // test2 succeeds
  
  const options = buildGatewayEnv(env, [], mockFetch)
  const request = new Request('http://localhost/test/endpoint', {
    method: 'POST',
    headers: { 'Authorization': 'Bearer paig_fallback-test' },
    body: JSON.stringify({...}),
  })
  
  const response = await gatewayFetch(request, url, ctx, options)
  expect(response.status).toBe(200)
  expect(mockFetch).toHaveBeenCalledTimes(2)
})
```

**Sources:** Inferred from test worker structure

### Custom VCR Cassette Names

For specific test scenarios, you can control the cassette filename using the `x-vcr-filename` header:

```typescript
const request = new Request('http://localhost/openai/chat/completions', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer paig_healthy',
    'x-vcr-filename': 'custom-test-scenario',
  },
  body: JSON.stringify({...}),
})
```

This creates a cassette named `openai-custom-test-scenario.yaml` instead of using the body hash.

**Sources:** [proxy-vcr/proxy_vcr/main.py:48]()

## Development Workflow

### Typical Development Cycle

```mermaid
graph TB
    Start["Start Development"]
    VCR["Start VCR Proxy<br/>uv run python -m proxy_vcr.main"]
    WriteCode["Modify Gateway Code"]
    WriteTest["Write/Update Test"]
    
    RunTest["Run Test<br/>npm test"]
    TestPasses{"Test<br/>Passes?"}
    
    RecordNew["VCR Records<br/>New Cassette"]
    ReplayExisting["VCR Replays<br/>Existing Cassette"]
    
    Commit["Commit Changes<br/>+ New Cassettes"]
    
    Start --> VCR
    VCR --> WriteCode
    WriteCode --> WriteTest
    WriteTest --> RunTest
    
    RunTest --> TestPasses
    TestPasses -->|"New Request"| RecordNew
    TestPasses -->|"Existing Request"| ReplayExisting
    TestPasses -->|"No"| WriteCode
    
    RecordNew --> TestPasses
    ReplayExisting --> TestPasses
    TestPasses -->|"Yes"| Commit
```

### Adding Provider Support

When adding a new provider:

1. **Implement Provider Class** - Create new provider class extending `DefaultProviderProxy`
2. **Add to VCR Proxy** - Add provider support in `proxy-vcr/proxy_vcr/main.py`:
   ```python
   elif provider == 'new-provider':
       client = cast(httpx.AsyncClient, request.scope['state']['httpx_client'])
       url = NEW_PROVIDER_BASE_URL + request.url.path[len('/new-provider'):]
       with vcr.use_cassette(cassette_name('new-provider', vcr_suffix)):
           headers = {'Authorization': auth_header}
           response = await client.post(url, content=body, headers=headers)
   ```
3. **Add Test Fixture** - Add provider to `TestKeysDB.allProviders` in test worker
4. **Write Tests** - Create test file in `gateway/test/providers/`
5. **Record Cassettes** - Run tests with real credentials to record interactions

**Sources:** [proxy-vcr/proxy_vcr/main.py:52-104](), [gateway/test/worker.ts:66-116]()

### Cassette Management

**View Cassette Contents:**
```bash
cat proxy-vcr/proxy_vcr/cassettes/openai-<hash>.yaml
```

Cassettes contain:
- Request details (URI, method, headers, body)
- Response details (status, headers, body)
- Metadata (version, recorded timestamp)

**Re-record a Cassette:**
```bash
# Delete the cassette
rm proxy-vcr/proxy_vcr/cassettes/openai-<hash>.yaml

# Run the test again with real credentials
npm test -- gateway/test/providers/openai.test.ts
```

**Bulk Re-record:**
```bash
# Delete all cassettes for a provider
rm proxy-vcr/proxy_vcr/cassettes/anthropic-*.yaml

# Re-run provider tests
npm test -- gateway/test/providers/anthropic.test.ts
```

### Debugging Tests

**Enable Verbose Logging:**

The VCR proxy runs with uvicorn, which logs all requests:
```
INFO:     127.0.0.1:50001 - "POST /openai/v1/chat/completions HTTP/1.1" 200 OK
```

**Inspect Gateway Traces:**

Tests can be configured with OpenTelemetry settings to export traces:
```typescript
{
  otelSettings: {
    writeToken: 'write-token',
    baseUrl: 'https://logfire.pydantic.dev',
    exporterProtocol: 'http/json',
  },
}
```

**Test Isolation Issues:**

If tests interfere with each other:
1. Check that spend records are being cleaned up
2. Verify KV cache is isolated with unique `kvVersion`
3. Ensure test keys have different IDs

**Sources:** [gateway/test/worker.ts:148-152]()

## Test Coverage Areas

The test suite covers:

| Area | What's Tested | Test Files |
|------|--------------|------------|
| Authentication | API key validation, disabled keys, missing auth | `auth.test.ts` |
| Spending Limits | Daily/weekly/monthly limits, key disabling | `limits.test.ts` |
| Provider Dispatch | Request transformation, response parsing | `providers/*.test.ts` |
| Streaming | SSE streaming, chunk parsing | `streaming.test.ts` |
| Cost Calculation | Token counting, price calculation | `cost.test.ts` |
| Routing Groups | Failover logic, weighted routing | `routing.test.ts` |
| OpenTelemetry | Span creation, attribute extraction | `otel.test.ts` |

**Sources:** Inferred from test infrastructure capabilities

## Continuous Integration

The test suite is designed to run in CI environments:

1. **No External Dependencies** - Tests replay from cassettes, no live API calls needed
2. **Deterministic** - Same inputs always produce same outputs
3. **Fast** - No network requests after initial cassette recording
4. **Isolated** - Each test run uses fresh D1 database state

CI configuration should:
- Install Node.js and Python dependencies
- Start VCR proxy in background
- Run test suite with `npm test`
- Upload coverage reports

**Sources:** Inferred from test architecture design

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/test/gateway.spec.ts](gateway/test/gateway.spec.ts)
- [gateway/test/gateway.spec.ts.snap](gateway/test/gateway.spec.ts.snap)
- [gateway/test/worker.ts](gateway/test/worker.ts)

</details>



## Purpose and Scope

This document describes the test infrastructure for the Pydantic AI Gateway, specifically the TypeScript/Vitest test suite located in the `gateway/test/` directory. The test infrastructure provides a complete mock environment for testing gateway functionality without requiring live AI provider APIs or real database instances.

For information about recording and replaying actual AI provider interactions, see [VCR Proxy](#9.2). For information about integration testing patterns with providers, see [Integration Testing](#9.3).

**Sources:** [gateway/test/worker.ts](), [gateway/test/gateway.spec.ts]()

---

## Test Worker Architecture

The test infrastructure is built around a test worker that creates an isolated gateway environment for each test. The core function is `buildGatewayEnv`, which constructs a `GatewayOptions` object with test-specific implementations.

```mermaid
graph TB
    TestSuite["Vitest Test Suite<br/>gateway.spec.ts"]
    BuildEnv["buildGatewayEnv()<br/>worker.ts"]
    
    subgraph "Test Gateway Options"
        TestKeysDB["TestKeysDB<br/>extends KeysDbD1"]
        LimitDb["LimitDbD1<br/>env.limitsDB"]
        KVStore["KV Store<br/>env.KV"]
        SubFetch["subFetch<br/>fetch implementation"]
        Middlewares["proxyMiddlewares<br/>optional[]"]
        RateLimiter["rateLimiter<br/>optional"]
    end
    
    GatewayFetch["gatewayFetch()<br/>@pydantic/ai-gateway"]
    
    TestSuite --> BuildEnv
    BuildEnv --> TestKeysDB
    BuildEnv --> LimitDb
    BuildEnv --> KVStore
    BuildEnv --> SubFetch
    BuildEnv --> Middlewares
    BuildEnv --> RateLimiter
    
    TestKeysDB --> GatewayFetch
    LimitDb --> GatewayFetch
    KVStore --> GatewayFetch
    SubFetch --> GatewayFetch
    Middlewares --> GatewayFetch
    RateLimiter --> GatewayFetch
```

**Sources:** [gateway/test/worker.ts:28-47]()

### buildGatewayEnv Function

The `buildGatewayEnv` function signature:

```typescript
function buildGatewayEnv(
  env: Env,
  disableEvents: DisableEvent[],
  subFetch: SubFetch,
  proxyPrefixLength?: number,
  proxyMiddlewares?: Middleware[],
  rateLimiter?: RateLimiter,
): GatewayOptions
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env` | `Env` | Cloudflare Workers environment containing D1 database and KV store |
| `disableEvents` | `DisableEvent[]` | Array to collect key disable events during test execution |
| `subFetch` | `SubFetch` | Fetch implementation for making provider requests |
| `proxyPrefixLength` | `number?` | Optional URL prefix length for custom routing paths |
| `proxyMiddlewares` | `Middleware[]?` | Optional middleware chain for intercepting requests |
| `rateLimiter` | `RateLimiter?` | Optional rate limiter implementation |

**Sources:** [gateway/test/worker.ts:28-47]()

### DisableEvent Interface

Tests track key disablement through the `DisableEvent` interface, which records when and why keys are disabled:

```typescript
interface DisableEvent {
  id: number
  reason: string
  newStatus: string
  expirationTtl?: number
}
```

**Sources:** [gateway/test/worker.ts:21-26]()

---

## TestKeysDB Implementation

The `TestKeysDB` class extends `KeysDbD1` to provide predefined API keys and mock provider configurations. This eliminates the need for a populated D1 database during testing.

```mermaid
graph TB
    KeysDbD1["KeysDbD1<br/>@pydantic/ai-gateway"]
    TestKeysDB["TestKeysDB<br/>gateway/test/worker.ts"]
    
    subgraph "Test Key Implementations"
        Healthy["getApiKey('healthy')<br/>active, full limits"]
        Disabled["getApiKey('disabled')<br/>disabled status"]
        TinyLimit["getApiKey('tiny-limit')<br/>$0.01/day limit"]
        FallbackTest["getApiKey('fallback-test')<br/>multi-provider routing"]
    end
    
    subgraph "Provider Configurations"
        TestProvider["test provider<br/>http://test.example.com"]
        OpenAI["openai provider<br/>localhost:8005/openai"]
        Groq["groq provider<br/>localhost:8005/groq"]
        Anthropic["anthropic provider<br/>localhost:8005/anthropic"]
        Bedrock["bedrock provider<br/>localhost:8005/bedrock"]
        GoogleVertex["google-vertex provider<br/>localhost:8005/google-vertex"]
    end
    
    DisableTracking["disableKey()<br/>records to disableEvents[]"]
    
    KeysDbD1 --> TestKeysDB
    TestKeysDB --> Healthy
    TestKeysDB --> Disabled
    TestKeysDB --> TinyLimit
    TestKeysDB --> FallbackTest
    
    Healthy --> TestProvider
    Healthy --> OpenAI
    Healthy --> Groq
    Healthy --> Anthropic
    Healthy --> Bedrock
    Healthy --> GoogleVertex
    
    TestKeysDB --> DisableTracking
```

**Sources:** [gateway/test/worker.ts:59-217]()

### Constructor and Provider Setup

The `TestKeysDB` constructor initializes all available provider configurations:

```typescript
constructor(env: Env, disableEvents: DisableEvent[]) {
  super(env.limitsDB)
  this.disableEvents = disableEvents
  this.allProviders = [
    {
      key: 'test',
      baseUrl: 'http://test.example.com/test',
      providerId: 'test',
      injectCost: true,
      credentials: 'test',
    },
    {
      key: 'openai',
      baseUrl: 'http://localhost:8005/openai',
      providerId: 'openai',
      injectCost: true,
      credentials: env.OPENAI_API_KEY,
    },
    // ... additional providers
  ]
}
```

All providers are configured to route through `localhost:8005`, which is the VCR proxy server port. This enables recording and replaying of provider interactions.

**Sources:** [gateway/test/worker.ts:63-116]()

### getApiKey Method

The `getApiKey` method returns predefined `ApiKeyInfo` objects based on the normalized key string:

```typescript
async getApiKey(key: string): Promise<ApiKeyInfo | null> {
  // Strip paig_ prefix if present
  const normalizedKey = key.startsWith('paig_') ? key.substring(5) : key
  
  switch (normalizedKey) {
    case 'healthy':
      return {
        id: IDS.keyHealthy,
        user: IDS.userDefault,
        project: IDS.projectDefault,
        // ... full configuration
      }
    // ... other cases
  }
}
```

**Sources:** [gateway/test/worker.ts:118-211]()

---

## Predefined Test Keys

The test infrastructure defines several predefined API keys with specific configurations for testing different scenarios.

### ID Constants

Test entity IDs are defined in the `IDS` namespace:

```typescript
namespace IDS {
  export const orgDefault = 'org1'
  export const projectDefault = 2
  export const userDefault = 3
  export const keyHealthy = 4
  export const keyDisabled = 5
  export const keyTinyLimit = 6
  export const keyFallbackTest = 7
}
```

**Sources:** [gateway/test/worker.ts:49-57]()

### Test Key Configurations

| Key Name | ID | Status | Key Limits | User Limits | Project Limits | Purpose |
|----------|-----|--------|-----------|-------------|----------------|---------|
| `healthy` | 4 | `active` | Daily: $1.00<br/>Total: $2.00 | Weekly: $3.00 | Monthly: $4.00 | Standard testing with normal limits |
| `disabled` | 5 | `disabled` | None | None | None | Testing disabled key rejection |
| `tiny-limit` | 6 | `active` | Daily: $0.01 | None | Monthly: $4.00 | Testing limit enforcement and key disablement |
| `fallback-test` | 7 | `active` | None | None | None | Testing routing group fallback logic |

**Sources:** [gateway/test/worker.ts:123-207]()

### healthy Key Configuration

The `healthy` key provides complete functionality with realistic spending limits:

- **Organizational Hierarchy**: Org `org1` → Project `2` → User `3` → Key `4`
- **All Providers**: Access to test, openai, groq, anthropic, bedrock, google-vertex
- **Routing Groups**: Configured for all provider types including fallback chains
- **OpenTelemetry**: Includes test OTEL settings with write token and base URL
- **Spending Limits**: Multi-tier limits at key, user, and project levels

**Sources:** [gateway/test/worker.ts:123-153]()

### tiny-limit Key Configuration

The `tiny-limit` key has an extremely low daily limit ($0.01) to test limit enforcement:

- **Limited Providers**: Only has access to the `test` provider
- **Low Daily Limit**: `keySpendingLimitDaily: 0.01`
- **Status Tracking**: Status retrieved from D1 `keyStatus` table via `getDbKeyStatus()`
- **Use Case**: Triggers `limit-exceeded` status after a single request

**Sources:** [gateway/test/worker.ts:171-182]()

### fallback-test Key Configuration

The `fallback-test` key defines multiple providers in a routing group to test fallback behavior:

```typescript
{
  providers: [
    {
      key: 'test1',
      baseUrl: 'http://test.example.com/provider1',
      providerId: 'test',
      injectCost: true,
      credentials: 'test1',
    },
    {
      key: 'test2',
      baseUrl: 'http://test.example.com/provider2',
      providerId: 'test',
      injectCost: true,
      credentials: 'test2',
    },
  ],
  routingGroups: { test: [{ key: 'test1' }, { key: 'test2' }] },
}
```

**Sources:** [gateway/test/worker.ts:183-207]()

---

## Test Execution and Database Management

Each test runs in an isolated environment with a fresh D1 database and KV store. The test setup automatically resets state between tests.

```mermaid
graph TB
    ViTest["Vitest Test Runner"]
    
    subgraph "Per-Test Lifecycle"
        Setup["Setup Phase<br/>createExecutionContext()"]
        
        subgraph "Test Environment"
            FreshD1["Fresh D1 Database<br/>env.limitsDB<br/>empty spend, keyStatus tables"]
            FreshKV["Fresh KV Store<br/>env.KV<br/>empty cache"]
            DisableEvents["DisableEvent[]<br/>empty array"]
        end
        
        TestExec["Test Execution<br/>gateway requests"]
        
        subgraph "Assertions"
            DBAssert["D1 Assertions<br/>spend table checks"]
            KVAssert["KV Assertions<br/>cache key checks"]
            EventAssert["DisableEvent Assertions<br/>key disable tracking"]
            SnapAssert["Snapshot Assertions<br/>.snap file comparisons"]
        end
        
        Cleanup["Cleanup Phase<br/>waitOnExecutionContext()"]
    end
    
    ViTest --> Setup
    Setup --> FreshD1
    Setup --> FreshKV
    Setup --> DisableEvents
    
    FreshD1 --> TestExec
    FreshKV --> TestExec
    DisableEvents --> TestExec
    
    TestExec --> DBAssert
    TestExec --> KVAssert
    TestExec --> EventAssert
    TestExec --> SnapAssert
    
    DBAssert --> Cleanup
    KVAssert --> Cleanup
    EventAssert --> Cleanup
    SnapAssert --> Cleanup
```

**Sources:** [gateway/test/gateway.spec.ts:1-4](), [gateway/test/setup.ts]()

### Database Assertions

Tests verify D1 database state by querying the `spend` and `keyStatus` tables:

**Spend Table Queries:**
```typescript
const allSpends = await env.limitsDB
  .prepare(
    `SELECT entityId, entityType, scope, round(spend, 3) spend, spendingLimit 
     FROM spend order by spendingLimit`,
  )
  .run<{ entityId: number; entityType: number; scope: number; spend: string; spendingLimit: number }>()
```

**KeyStatus Table Queries:**
```typescript
const keyStatusQuery = await env.limitsDB
  .prepare("SELECT id, status, strftime('%s', expiresAt) - strftime('%s','now') as expiresAtDiff FROM keyStatus")
  .run<{ id: string; status: string; expiresAtDiff: number }>()
```

**Sources:** [gateway/test/gateway.spec.ts:53-62](), [gateway/test/gateway.spec.ts:125-131]()

### KV Store Assertions

Tests verify KV cache behavior by checking cached values:

```typescript
const cachedValue = await env.KV.get('apiKeyAuth:test:healthy')
expect(cachedValue).toBeTypeOf('string')
const cachedApiKey = JSON.parse(cachedValue!)
expect(cachedApiKey.key).toBe('healthy')
expect(cachedApiKey.id).toBe(IDS.keyHealthy)
```

**Sources:** [gateway/test/gateway.spec.ts:471-475](), [gateway/test/gateway.spec.ts:524-528]()

### DisableEvent Tracking

The `disableKey` method is overridden in `TestKeysDB` to record disable events:

```typescript
async disableKey(id: number, reason: string, newStatus: KeyStatus, expirationTtl?: number): Promise<void> {
  await super.disableKey(id, reason, newStatus, expirationTtl)
  this.disableEvents.push({ id, reason, newStatus, expirationTtl })
}
```

Tests can then verify that keys were disabled with the correct reason:

```typescript
expect(disableEvents).toEqual([
  {
    id: IDS.keyTinyLimit,
    reason: 'limits exceeded: key-daily',
    newStatus: 'limit-exceeded',
    expirationTtl: expect.any(Number),
  },
])
```

**Sources:** [gateway/test/worker.ts:213-216](), [gateway/test/gateway.spec.ts:114-123]()

### Snapshot Testing

Tests use Vitest snapshots to verify complex response structures:

```typescript
const completion = await client.chat.completions.create({
  model: 'gpt-5',
  messages: [
    { role: 'developer', content: 'You are a helpful assistant.' },
    { role: 'user', content: 'What is the capital of France?' },
  ],
  max_completion_tokens: 1024,
})
expect(completion).toMatchSnapshot('proxyPrefixLength')
```

Snapshots are stored in `gateway/test/gateway.spec.ts.snap` and contain the full response structure including usage tokens and cost estimates.

**Sources:** [gateway/test/gateway.spec.ts:218-227](), [gateway/test/gateway.spec.ts.snap:3-42]()

---

## Testing Patterns

The test suite demonstrates several common testing patterns for gateway functionality.

### Authentication Testing

Authentication tests verify header extraction, prefix handling, and key validation:

```mermaid
graph LR
    subgraph "Auth Header Tests"
        NoAuth["No Authorization Header<br/>→ 401"]
        UnknownKey["Unknown Key<br/>→ 401"]
        BothHeaders["Both Auth + X-API-Key<br/>→ 401 if both paig_"]
        ValidAuth["Valid Auth Header<br/>→ 200"]
        ValidXAPI["Valid X-API-Key<br/>→ 200"]
        BearerPrefix["Bearer prefix<br/>→ stripped"]
        TooLong["Key > 200 chars<br/>→ 401"]
    end
```

**Test Examples:**

- **No Auth Header**: `401 Unauthorized - Missing Authorization Header`
- **Unknown Key**: `401 Unauthorized - Key not found`
- **Both Headers with paig_ prefix**: `401 Unauthorized - Both Authorization and X-API-Key headers are set, use only one`
- **Bearer Prefix Stripping**: `Authorization: Bearer healthy` → normalized to `healthy`
- **Key Too Long**: Keys exceeding 200 characters are rejected

**Sources:** [gateway/test/gateway.spec.ts:394-460]()

### Cache Behavior Testing

Cache tests verify the two-tier caching strategy with project state invalidation:

```mermaid
graph TB
    Request["API Request"]
    
    CacheCheck["Check KV Cache<br/>apiKeyAuth:kvVersion:key"]
    
    CacheMiss["Cache Miss"]
    CacheHit["Cache Hit"]
    
    ProjectState["Check Project State<br/>projectState:kvVersion:projectId"]
    
    StateMatch["State Matches"]
    StateMismatch["State Mismatch"]
    StateNull["State is Null<br/>(first deployment)"]
    
    DBFetch["Fetch from D1<br/>TestKeysDB.getApiKey()"]
    SetCache["Set KV Cache<br/>with project state"]
    
    UseCached["Use Cached ApiKeyInfo"]
    
    Request --> CacheCheck
    CacheCheck --> CacheMiss
    CacheCheck --> CacheHit
    
    CacheMiss --> DBFetch
    DBFetch --> SetCache
    
    CacheHit --> ProjectState
    ProjectState --> StateMatch
    ProjectState --> StateMismatch
    ProjectState --> StateNull
    
    StateMatch --> UseCached
    StateNull --> UseCached
    StateMismatch --> DBFetch
```

**Test Scenarios:**

1. **Cache Miss**: First request populates KV cache from `TestKeysDB`
2. **Cache Hit with Matching State**: Second request uses cached `ApiKeyInfo`
3. **Cache Hit with State Mismatch**: Re-fetches from DB when project state changes
4. **Cache Hit with Null State**: Uses cache when project state is null (first deployment)

**Sources:** [gateway/test/gateway.spec.ts:462-530]()

### Rate Limiting and Spend Tracking

Tests verify the multi-level spending limit system and key status changes:

**Test Flow:**
1. Request made with `tiny-limit` key
2. Request succeeds and spend is recorded
3. Daily limit ($0.01) is exceeded
4. Key status changes to `limit-exceeded` in D1
5. `DisableEvent` is recorded with expiration TTL
6. Subsequent requests are rejected with `403 Forbidden`

**Database State Verification:**

The test verifies spend records across all entity types and scopes:

```typescript
expect(patchSpends(await limitDb.spendStatus('key'))).toMatchSnapshot('key-spends')
expect(patchSpends(await limitDb.spendStatus('user'))).toMatchSnapshot('user-spends')
expect(patchSpends(await limitDb.spendStatus('project'))).toMatchSnapshot('project-spends')
```

**Sources:** [gateway/test/gateway.spec.ts:81-148]()

### Routing Group Fallback Testing

Tests verify automatic failover when providers return retryable errors:

**Fallback Scenarios:**

| Scenario | Provider 1 | Provider 2 | Expected Behavior |
|----------|-----------|------------|-------------------|
| Retryable error (503) | Fails with 503 | Succeeds | Fallback to provider 2 |
| Non-retryable error (400) | Fails with 400 | Not tried | Return 400 immediately |
| All providers fail | Fails with 503 | Fails with 503 | Return last error (503) |

**Implementation:**

Tests use a custom middleware to inject failures:

```typescript
class FailFirstMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      const baseUrl = (proxy as unknown as { providerProxy: { baseUrl: string } }).providerProxy.baseUrl
      
      if (baseUrl.includes('provider1')) {
        return {
          requestModel: 'gpt-5',
          requestBody: '{}',
          unexpectedStatus: 503,
          responseHeaders: new Headers(),
          responseBody: JSON.stringify({ error: 'Service unavailable' }),
        }
      }
      
      return await next(proxy)
    }
  }
}
```

**Sources:** [gateway/test/gateway.spec.ts:272-392]()

### Middleware Testing

Tests demonstrate custom middleware integration for intercepting provider requests:

```typescript
class CollectMiddleware implements Middleware {
  dispatch(next: Next): Next {
    return async (proxy: DefaultProviderProxy) => {
      const response = await next(proxy)
      responses.push(response)
      return response
    }
  }
}

const gatewayEnv = buildGatewayEnv(env, [], fetch, undefined, [new CollectMiddleware()])
await gatewayFetch(request, new URL(request.url), ctx, gatewayEnv)
```

Middleware can intercept and modify:
- Request before sending to provider
- Response after receiving from provider
- Provider selection and routing

**Sources:** [gateway/test/gateway.spec.ts:240-270]()

### Custom Proxy Prefix Testing

Tests verify custom URL routing with `proxyPrefixLength`:

```typescript
const mockFetch = mockFetchFactory(disableEvents)
const client = new OpenAI({ 
  apiKey: 'healthy', 
  baseURL: 'https://example.com/proxy/openai', 
  fetch: mockFetch 
})
```

With `proxyPrefixLength` set to `/proxy`.length (6), the gateway strips the `/proxy` prefix before routing:
- Request URL: `https://example.com/proxy/openai/chat/completions`
- Routed as: `https://example.com/openai/chat/completions`

**Sources:** [gateway/test/gateway.spec.ts:212-238]()

---

## Mock Fetch Factory

The test suite includes a utility function for creating mock fetch implementations that integrate with the gateway:

```typescript
function mockFetchFactory(
  disableEvents: DisableEvent[],
): (url: RequestInfo | URL, init?: RequestInit) => Promise<Response> {
  const ctx = createExecutionContext()

  async function mockFetch(url: RequestInfo | URL, init?: RequestInit): Promise<Response> {
    const request = new Request(url, init as RequestInit<IncomingRequestCfProperties>)
    const url_ = new URL(url instanceof Request ? url.url : url)
    const response = await gatewayFetch(
      request,
      url_,
      ctx,
      buildGatewayEnv(env, disableEvents, fetch, '/proxy'.length),
    )
    await waitOnExecutionContext(ctx)
    return response
  }

  return mockFetch
}
```

This factory allows tests to:
- Create custom execution contexts
- Configure custom `proxyPrefixLength` values
- Track disable events
- Wait for background operations to complete

**Sources:** [gateway/test/gateway.spec.ts:191-210]()

---

## Key Testing Files

| File | Purpose | Lines |
|------|---------|-------|
| `gateway/test/worker.ts` | Test worker, `TestKeysDB`, and `buildGatewayEnv` implementation | 218 |
| `gateway/test/gateway.spec.ts` | Main test suite with authentication, caching, rate limiting, and routing tests | 590 |
| `gateway/test/gateway.spec.ts.snap` | Vitest snapshot file for response structure validation | 224 |
| `gateway/test/setup.ts` | Test setup and configuration (referenced but not provided) | - |

**Sources:** [gateway/test/worker.ts](), [gateway/test/gateway.spec.ts](), [gateway/test/gateway.spec.ts.snap]()

---

# Page: VCR Proxy

# VCR Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy-vcr/proxy_vcr/main.py](proxy-vcr/proxy_vcr/main.py)
- [proxy-vcr/pyproject.toml](proxy-vcr/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The VCR Proxy is a Python-based HTTP proxy server that records and replays AI provider API interactions for deterministic testing. It intercepts requests to AI providers (OpenAI, Anthropic, Google Vertex, Groq, AWS Bedrock), records the first real API response to a YAML cassette file, and replays that response on subsequent requests with identical request bodies. This enables fast, reliable tests without API costs or rate limits.

For information about the test infrastructure that uses this proxy, see [Test Infrastructure](#9.1). For information about integration tests that leverage recorded cassettes, see [Integration Testing](#9.3).

## Purpose and Architecture

The VCR Proxy serves as an intermediary between the gateway under test and live AI provider APIs. It uses the `vcrpy` library to implement record-once, replay-many semantics.

**VCR Proxy Architecture**

```mermaid
graph TB
    subgraph "Gateway Test Suite"
        Tests["Test Cases<br/>(Vitest)"]
        Gateway["Gateway Code<br/>Under Test"]
    end
    
    subgraph "proxy-vcr Server"
        ProxyMain["main.py<br/>proxy() function"]
        VCR["VCR Instance<br/>RecordMode.ONCE"]
        SelectProvider["select_provider()<br/>URL-based routing"]
        CassetteName["cassette_name()<br/>SHA256 hash"]
        HTTPXClient["httpx.AsyncClient<br/>timeout=600s"]
    end
    
    subgraph "Cassette Storage"
        Cassettes["proxy_vcr/cassettes/<br/>provider-hash.yaml"]
    end
    
    subgraph "Live AI Providers"
        OpenAI["api.openai.com"]
        Anthropic["api.anthropic.com"]
        Google["aiplatform.googleapis.com"]
        Groq["api.groq.com"]
        Bedrock["bedrock-runtime.us-east-1.amazonaws.com"]
    end
    
    Tests --> Gateway
    Gateway -->|"HTTP POST<br/>via baseUrl override"| ProxyMain
    ProxyMain --> SelectProvider
    SelectProvider --> CassetteName
    CassetteName --> VCR
    
    VCR -->|"First request"| HTTPXClient
    HTTPXClient --> OpenAI
    HTTPXClient --> Anthropic
    HTTPXClient --> Google
    HTTPXClient --> Groq
    HTTPXClient --> Bedrock
    
    VCR -->|"Record"| Cassettes
    VCR -->|"Subsequent requests"| Cassettes
    
    Cassettes -.->|"Replay response"| VCR
    VCR --> ProxyMain
    ProxyMain --> Gateway
```

Sources: [proxy-vcr/proxy_vcr/main.py:1-164]()

## Core Components

### VCR Configuration

The proxy uses a globally configured VCR instance with specific settings optimized for AI provider testing:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `serializer` | `yaml` | Human-readable cassette format |
| `cassette_library_dir` | `proxy_vcr/cassettes/` | Storage location for recordings |
| `record_mode` | `RecordMode.ONCE` | Record first request, replay subsequent |
| `match_on` | `['uri', 'method', 'query']` | Request matching criteria |
| `filter_headers` | `['Authorization', 'x-api-key', 'x-amz-security-token', 'cookie']` | Remove sensitive headers from cassettes |

Sources: [proxy-vcr/proxy_vcr/main.py:28-34]()

### Provider Base URLs

The proxy defines constant base URLs for each supported AI provider:

```python
OPENAI_BASE_URL = 'https://api.openai.com/v1'
GROQ_BASE_URL = 'https://api.groq.com'
ANTHROPIC_BASE_URL = 'https://api.anthropic.com'
BEDROCK_BASE_URL = 'https://bedrock-runtime.us-east-1.amazonaws.com'
GOOGLE_BASE_URL = 'https://aiplatform.googleapis.com'
```

These constants are used to construct the actual provider URLs when forwarding requests.

Sources: [proxy-vcr/proxy_vcr/main.py:18-22]()

## Request Flow

The proxy handles requests through a multi-stage pipeline that determines the provider, computes a cassette identifier, and either records or replays the response.

**Request Processing Pipeline**

```mermaid
sequenceDiagram
    participant Test as "Gateway Test"
    participant Proxy as "proxy()<br/>handler"
    participant Select as "select_provider()"
    participant Hash as "SHA256<br/>Hash"
    participant VCR as "VCR Context<br/>Manager"
    participant Client as "httpx.AsyncClient"
    participant Provider as "Live AI Provider"
    participant Cassette as "YAML Cassette<br/>File"
    
    Test->>Proxy: POST /openai/chat/completions
    Proxy->>Proxy: await request.body()
    Proxy->>Hash: hashlib.sha256(body).hexdigest()
    Hash-->>Proxy: vcr_suffix (e.g., "a3f2...")
    
    Proxy->>Select: select_provider(request)
    Select-->>Proxy: "openai"
    
    Proxy->>Proxy: cassette_name("openai", vcr_suffix)
    Note over Proxy: Returns "openai-a3f2....yaml"
    
    Proxy->>VCR: with vcr.use_cassette("openai-a3f2....yaml")
    
    alt Cassette exists
        VCR->>Cassette: Load recorded response
        Cassette-->>VCR: Response data
        VCR-->>Proxy: Replayed response
    else First request (no cassette)
        VCR->>Client: Forward request
        Client->>Provider: POST /v1/chat/completions
        Provider-->>Client: Response + usage data
        Client-->>VCR: Live response
        VCR->>Cassette: Record response to YAML
        VCR-->>Proxy: Live response
    end
    
    Proxy->>Proxy: Check content-type
    
    alt Streaming response
        Proxy-->>Test: StreamingResponse(generator())
    else JSON response
        Proxy-->>Test: JSONResponse(response.json())
    end
```

Sources: [proxy-vcr/proxy_vcr/main.py:43-115]()

### Request Body Hashing

The proxy uses SHA256 hashing of the request body to generate a unique identifier for each cassette. This allows different requests with different parameters to be recorded separately:

1. Extract request body: `body: bytes = await request.body()`
2. Compute hash: `hashlib.sha256(body).hexdigest()`
3. Allow override via header: `request.headers.get('x-vcr-filename', hash_value)`

The `x-vcr-filename` header can override the hash-based naming for special cases (e.g., forcing a specific cassette name for testing).

Sources: [proxy-vcr/proxy_vcr/main.py:45-48]()

## Provider Routing

The proxy routes requests to different AI providers based on URL path prefixes. The `select_provider()` function implements this routing logic.

**Provider Selection Logic**

```mermaid
flowchart TD
    Start["Request<br/>path"] --> CheckVCR{"x-vcr-filename<br/>header?"}
    
    CheckVCR -->|"google-vertex-anthropic-client"| GoogleVertex["Return<br/>'google-vertex'"]
    CheckVCR -->|"None or other"| CheckPath
    
    CheckPath{"Path starts<br/>with?"} -->|"/openai"| OpenAI["Return<br/>'openai'"]
    CheckPath -->|"/groq"| Groq["Return<br/>'groq'"]
    CheckPath -->|"/bedrock"| Bedrock["Return<br/>'bedrock'"]
    CheckPath -->|"/anthropic"| Anthropic["Return<br/>'anthropic'"]
    CheckPath -->|"/google-vertex"| GoogleVertex2["Return<br/>'google-vertex'"]
    CheckPath -->|"Other"| Error404["HTTPException<br/>404"]
    
    style Error404 fill:#fee
```

Sources: [proxy-vcr/proxy_vcr/main.py:146-163]()

### Provider-Specific Handling

Each provider has custom handling in the `proxy()` function for authentication and headers:

**OpenAI Provider** ([proxy-vcr/proxy_vcr/main.py:52-57]()):
- URL: `OPENAI_BASE_URL + path[len('/openai'):]`
- Headers: `Authorization` (pass-through), `content-type: application/json`

**Anthropic Provider** ([proxy-vcr/proxy_vcr/main.py:74-89]()):
- URL: `ANTHROPIC_BASE_URL + path[len('/anthropic'):]`
- Headers: `x-api-key`, `anthropic-version`, optional `anthropic-beta`

**Google Vertex Provider** ([proxy-vcr/proxy_vcr/main.py:90-104]()):
- URL: `GOOGLE_BASE_URL + path[len('/google-vertex'):] + query`
- Headers: `Authorization`, `host: aiplatform.googleapis.com`, `anthropic-version`
- Note: Explicit `host` header required for Google API

**Groq Provider** ([proxy-vcr/proxy_vcr/main.py:58-63]()):
- URL: `GROQ_BASE_URL + path[len('/groq'):]`
- Headers: `Authorization` (pass-through), `content-type: application/json`

**Bedrock Provider** ([proxy-vcr/proxy_vcr/main.py:64-73]()):
- URL: `BEDROCK_BASE_URL + path[len('/bedrock'):]`
- Headers: `Authorization`, `x-amz-security-token` (derived from Bearer token)

## Cassette Management

### Cassette Naming

The `cassette_name()` function generates filenames using the pattern:

```
{provider}-{vcr_suffix}.yaml
```

For example:
- `openai-a3f2e8b9c1d4f6a2.yaml`
- `anthropic-7c8e9f1a2b3d4e5f.yaml`

This naming scheme ensures that:
1. Each provider's cassettes are easily identifiable
2. Different request bodies generate different cassettes
3. Identical request bodies reuse the same cassette

Sources: [proxy-vcr/proxy_vcr/main.py:142-143]()

### Cassette Storage Location

Cassettes are stored in the `proxy_vcr/cassettes/` directory relative to the `main.py` file:

```python
current_file_dir = pathlib.Path(__file__).parent
cassette_library_dir=(current_file_dir / 'cassettes').as_posix()
```

Sources: [proxy-vcr/proxy_vcr/main.py:24-30]()

### Header Filtering

The VCR configuration filters sensitive authentication headers from recorded cassettes to prevent credential leakage:

- `Authorization`: OAuth tokens, API keys
- `x-api-key`: Anthropic API keys
- `x-amz-security-token`: AWS session tokens
- `cookie`: Session cookies

This ensures cassettes can be safely committed to version control.

Sources: [proxy-vcr/proxy_vcr/main.py:33]()

## Streaming Response Support

The proxy detects streaming responses by inspecting the `content-type` header and handles them differently from JSON responses:

```python
content_type = cast(str | None, response.headers.get('content-type'))
if content_type and content_type.startswith(('text/event-stream', 'application/vnd.amazon.eventstream')):
    async def generator():
        async for chunk in response.aiter_bytes():
            yield chunk
    return StreamingResponse(generator(), status_code=response.status_code, headers={'content-type': content_type})
return JSONResponse(response.json(), status_code=response.status_code)
```

Supported streaming formats:
- **Server-Sent Events (SSE)**: `text/event-stream` (OpenAI, Anthropic, Groq, Google Vertex)
- **AWS EventStream**: `application/vnd.amazon.eventstream` (Bedrock)

Sources: [proxy-vcr/proxy_vcr/main.py:107-115]()

## Server Configuration

### Application Setup

The proxy uses Starlette as the ASGI framework with a lifespan context manager for resource management:

```python
@asynccontextmanager
async def lifespan(_: Starlette):
    async with httpx.AsyncClient(timeout=600) as client:
        yield {'httpx_client': client}

app = Starlette(
    lifespan=lifespan,
    routes=[
        Route('/{path:path}', proxy, methods=['POST']),
        Route('/', health_check, methods=['GET']),
    ],
)
```

The `httpx.AsyncClient` is configured with a 600-second timeout to accommodate long-running AI provider requests (e.g., large context windows, function calling).

Sources: [proxy-vcr/proxy_vcr/main.py:37-128]()

### Running the Server

The proxy can be started directly as a Python module:

```bash
python -m proxy_vcr.main
```

Default configuration:
- **Host**: `0.0.0.0` (all interfaces)
- **Port**: `8005`
- **Reload**: Enabled (watches for file changes)
- **Reload dirs**: `[proxy-vcr/proxy_vcr/]`

The `date_header=False` setting prevents uvicorn from adding `Date` headers, which improves cassette determinism.

Sources: [proxy-vcr/proxy_vcr/main.py:130-139]()

## Integration with Tests

Gateway tests configure provider `baseUrl` settings to point to the VCR proxy instead of real provider APIs:

```typescript
// Test configuration
{
  providers: {
    'openai': {
      baseUrl: 'http://localhost:8005/openai'
    },
    'anthropic': {
      baseUrl: 'http://localhost:8005/anthropic'
    }
  }
}
```

When tests run:
1. Gateway makes requests to `localhost:8005/openai/v1/chat/completions`
2. Proxy extracts provider from path: `openai`
3. Proxy hashes request body: `a3f2e8b9...`
4. Proxy checks for cassette: `openai-a3f2e8b9....yaml`
5. If exists: replay from cassette (fast, no API call)
6. If not exists: forward to `https://api.openai.com/v1/chat/completions` and record

This approach enables:
- **Deterministic tests**: Same input always produces same output
- **Fast test execution**: No network latency or API processing time
- **Cost-free testing**: No API charges after initial recording
- **Offline testing**: Tests work without internet connectivity
- **Version control**: Cassettes document expected API behavior

Sources: [proxy-vcr/proxy_vcr/main.py:1-164]()

## Dependencies

The VCR proxy relies on several key Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `starlette` | ≥0.47.2 | ASGI web framework |
| `uvicorn` | ≥0.35.0 | ASGI server with auto-reload |
| `httpx` | ≥0.28.1 | Async HTTP client for proxying |
| `vcrpy` | ≥7.0.0 | Record/replay HTTP interactions |
| `uvloop` | ≥0.21.0 | High-performance event loop |
| `httptools` | ≥0.6.4 | Fast HTTP parsing |
| `watchfiles` | ≥1.1.0 | File change detection for reload |

Sources: [proxy-vcr/pyproject.toml:1-27]()

---

# Page: Integration Testing

# Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/test/providers/anthropic.spec.ts](gateway/test/providers/anthropic.spec.ts)
- [gateway/test/providers/anthropic.spec.ts.snap](gateway/test/providers/anthropic.spec.ts.snap)
- [gateway/test/providers/openai.spec.ts](gateway/test/providers/openai.spec.ts)
- [gateway/test/providers/openai.spec.ts.snap](gateway/test/providers/openai.spec.ts.snap)
- [proxy-vcr/proxy_vcr/cassettes/anthropic-6f790aa5ed012c0702a8220c3507790e5636ee2f1c52e66e110d1dac712b2d63.yaml](proxy-vcr/proxy_vcr/cassettes/anthropic-6f790aa5ed012c0702a8220c3507790e5636ee2f1c52e66e110d1dac712b2d63.yaml)

</details>



## Purpose and Scope

This document explains how integration tests validate provider implementations against real AI provider APIs. Integration tests use recorded API interactions (VCR cassettes), snapshot-based validation, and comprehensive OpenTelemetry span verification to ensure the gateway correctly proxies requests, calculates costs, and generates telemetry data.

For information about the test infrastructure and fixtures (TestKeysDB, test workers), see [Test Infrastructure](#9.1). For information about the VCR proxy recording system, see [VCR Proxy](#9.2).

---

## Test Architecture

Integration tests are organized into two categories: provider-specific tests and deploy-level tests. Provider tests validate individual `ProviderProxy` implementations, while deploy tests validate the complete gateway deployment with real configuration.

### Test File Organization

| Test Type | Location | Purpose |
|-----------|----------|---------|
| Provider Tests | `gateway/test/providers/*.spec.ts` | Validate `ProviderProxy` implementations |
| Deploy Tests | `deploy/test/index.spec.ts` | Validate complete gateway with real config |
| Snapshots | `gateway/test/providers/*.spec.ts.snap` | Store expected LLM responses and spans |
| Cassettes | `proxy-vcr/proxy_vcr/cassettes/*.yaml` | Store recorded API interactions |

**Provider Test Structure**

Provider tests ([gateway/test/providers/openai.spec.ts:9-317](), [gateway/test/providers/anthropic.spec.ts:6-98]()) follow a consistent pattern:

```typescript
test('provider operation', async ({ gateway }) => {
  const { fetch, otelBatch } = gateway
  
  // Create provider client pointing at gateway
  const client = new OpenAI({ 
    apiKey: 'healthy', 
    baseURL: 'https://example.com/openai', 
    fetch 
  })
  
  // Make API request (routed through VCR proxy)
  const completion = await client.chat.completions.create({ ... })
  
  // Validate response against snapshot
  expect(completion).toMatchSnapshot('llm')
  
  // Validate OpenTelemetry spans
  expect(otelBatch).toHaveLength(1)
  expect(deserializeRequest(otelBatch[0]!)).toMatchSnapshot('span')
})
```

Sources: [gateway/test/providers/openai.spec.ts:10-26](), [gateway/test/providers/anthropic.spec.ts:7-26]()

**Deploy Test Structure**

Deploy tests ([deploy/test/index.spec.ts:54-100]()) validate the complete system including configuration loading, authentication, and spending limit enforcement:

```typescript
it('should call openai via gateway', async () => {
  const otelBatch: string[] = []
  recordOtelBatch(otelBatch)  // Mock OTel collector
  
  const client = new OpenAI({
    apiKey: 'healthy-key',
    baseURL: 'https://example.com/openai',
    fetch: SELF.fetch.bind(SELF)
  })
  
  const completion = await client.chat.completions.create({ ... })
  
  expect(completion).toMatchSnapshot('llm')
  // Validate status endpoint reflects spending
  const response = await SELF.fetch('https://example.com/status/')
  expect(await response.text()).toMatchSnapshot('status-after-requests')
})
```

Sources: [deploy/test/index.spec.ts:69-99]()

---

## Test Execution Flow

### Integration Test Request Lifecycle

```mermaid
sequenceDiagram
    participant Test as "Test Suite<br/>(openai.spec.ts)"
    participant Gateway as "Gateway Worker<br/>(gatewayFetch)"
    participant VCR as "VCR Proxy<br/>(localhost:8005)"
    participant Cassette as "Cassette File<br/>(*.yaml)"
    participant Provider as "Real AI Provider<br/>(api.openai.com)"
    
    Test->>Gateway: fetch('https://example.com/openai/chat/completions')
    Note over Test,Gateway: Authorization: healthy
    
    Gateway->>Gateway: apiKeyAuth()<br/>TestKeysDB lookup
    Gateway->>Gateway: Check spending limits<br/>(LimitDbD1)
    
    Gateway->>VCR: Forward to baseUrl<br/>(http://localhost:8005/openai)
    Note over Gateway,VCR: Provider credentials added
    
    VCR->>VCR: SHA256 hash request body
    VCR->>Cassette: Check for cassette<br/>(hash-based filename)
    
    alt Cassette Exists
        Cassette-->>VCR: Return recorded response
    else First Run
        VCR->>Provider: Forward request
        Provider-->>VCR: Real API response
        VCR->>Cassette: Record interaction
        Cassette-->>VCR: Response saved
    end
    
    VCR-->>Gateway: HTTP response + usage
    Gateway->>Gateway: extractUsage()<br/>calcPrice()
    Gateway->>Gateway: Record spend (D1)
    Gateway->>Gateway: Create OTel span
    Gateway-->>Test: Response with cost_estimate
    
    Test->>Test: expect(response).toMatchSnapshot('llm')
    Test->>Test: expect(otelBatch).toMatchSnapshot('span')
```

**VCR Integration Flow Diagram**

Sources: [gateway/test/providers/openai.spec.ts:10-26](), [deploy/test/index.spec.ts:69-99]()

### Test Setup and Teardown

**Before All Tests**

Tests verify the VCR proxy is running ([deploy/test/index.spec.ts:6-13]()):

```typescript
beforeAll(async () => {
  const response = await fetch('http://localhost:8005')
  expect(response.status).toBe(204)
})
```

**Before Each Test**

Tests reset state to ensure isolation ([deploy/test/index.spec.ts:21-28]()):

```typescript
beforeEach(async () => {
  // Verify KV is empty
  const keys = await env.KV.list()
  if (keys.keys.length !== 0) {
    throw new Error('KV store is not empty before test.')
  }
  
  // Reset D1 database
  await env.limitsDB.prepare(RESET_SQL).run()
  
  // Activate fetch mocking
  fetchMock.activate()
})
```

The `RESET_SQL` drops and recreates the `spend` and `keyStatus` tables ([deploy/test/index.spec.ts:15-19]()).

Sources: [deploy/test/index.spec.ts:6-31]()

---

## VCR Cassette Integration

### Cassette File Structure

VCR cassettes store recorded HTTP interactions in YAML format. The filename is a SHA256 hash of the request body, ensuring deterministic replay.

**Example Cassette**

[proxy-vcr/proxy_vcr/cassettes/anthropic-6f790aa5ed012c0702a8220c3507790e5636ee2f1c52e66e110d1dac712b2d63.yaml:1-57]():

```yaml
interactions:
- request:
    body: '{"model":"claude-sonnet-4-20250514","messages":[...]}'
    headers:
      anthropic-version: ['2023-06-01']
      content-type: ['application/json']
    method: POST
    uri: https://api.anthropic.com/v1/messages/count_tokens
  response:
    body:
      string: '{"input_tokens":14}'
    headers:
      Content-Type: ['application/json']
    status:
      code: 200
      message: OK
```

### Request Hash Computation

The VCR proxy computes a deterministic hash for each request:

1. Extract request body
2. Compute `SHA256(provider_prefix + request_body)`
3. Look up `cassettes/{provider}-{hash}.yaml`
4. If exists: replay from cassette
5. If not exists: forward to real provider and record

### Custom VCR Headers

Tests can control cassette selection using the `x-vcr-filename` header:

```typescript
const stream = await client.chat.completions.create(
  { ... },
  { headers: { 'x-vcr-filename': 'stream-options' } }
)
```

This allows multiple tests to share the same request body but use different cassettes.

Sources: [gateway/test/providers/openai.spec.ts:190-199]()

---

## Snapshot Testing

### What Gets Snapshotted

Integration tests snapshot two critical outputs:

1. **LLM Response** - The complete response object from the provider
2. **OpenTelemetry Span** - The structured telemetry data generated by the gateway

**LLM Response Snapshot**

[gateway/test/providers/openai.spec.ts.snap:140-179]() shows a typical response snapshot:

```javascript
{
  "choices": [
    {
      "finish_reason": "stop",
      "message": { "content": "Paris.", "role": "assistant" }
    }
  ],
  "usage": {
    "prompt_tokens": 23,
    "completion_tokens": 11,
    "pydantic_ai_gateway": {
      "cost_estimate": 0.00013875
    }
  }
}
```

**OpenTelemetry Span Snapshot**

[gateway/test/providers/openai.spec.ts.snap:181-484]() shows span attributes:

```javascript
[
  {
    "key": "gen_ai.operation.name",
    "value": { "stringValue": "chat" }
  },
  {
    "key": "gen_ai.request.model",
    "value": { "stringValue": "gpt-5" }
  },
  {
    "key": "gen_ai.usage.input_tokens",
    "value": { "intValue": 23 }
  },
  {
    "key": "http.request.body.text",
    "value": { "stringValue": "{...}" }
  }
]
```

Sources: [gateway/test/providers/openai.spec.ts:24-26](), [gateway/test/providers/openai.spec.ts.snap:140-484]()

### Snapshot Validation Flow

```mermaid
flowchart TB
    Test["Test Execution"]
    Gateway["Gateway Response"]
    ExtractLLM["Extract LLM Response<br/>(completion object)"]
    ExtractSpan["Extract OTel Span<br/>(otelBatch[0])"]
    DeserializeSpan["deserializeRequest()<br/>Parse OTLP JSON"]
    
    SnapshotLLM["Snapshot: 'llm'<br/>(*.spec.ts.snap)"]
    SnapshotSpan["Snapshot: 'span'<br/>(*.spec.ts.snap)"]
    
    CompareLLM{"Response matches<br/>snapshot?"}
    CompareSpan{"Span matches<br/>snapshot?"}
    
    Pass["✓ Test Passes"]
    Fail["✗ Test Fails"]
    
    Test --> Gateway
    Gateway --> ExtractLLM
    Gateway --> ExtractSpan
    
    ExtractLLM --> SnapshotLLM
    ExtractSpan --> DeserializeSpan
    DeserializeSpan --> SnapshotSpan
    
    SnapshotLLM --> CompareLLM
    SnapshotSpan --> CompareSpan
    
    CompareLLM -->|Yes| CompareSpan
    CompareLLM -->|No| Fail
    CompareSpan -->|Yes| Pass
    CompareSpan -->|No| Fail
```

**Snapshot Validation Process**

Sources: [gateway/test/providers/openai.spec.ts:24-26](), [gateway/test/providers/anthropic.spec.ts:23-25]()

### OpenTelemetry Span Deserialization

The `deserializeRequest()` function ([gateway/test/otel.ts]()) transforms the raw OTLP JSON into a structured format for snapshot comparison:

```typescript
// Raw otelBatch contains OTLP/HTTP JSON
const rawSpan = JSON.parse(otelBatch[0]!)
  .resourceSpans[0].scopeSpans[0].spans[0]

// Deserialize for readability
const span = deserializeRequest(otelBatch[0]!)
```

This ensures snapshots contain human-readable span data rather than nested OTLP structures.

Sources: [gateway/test/providers/openai.spec.ts:5](), [gateway/test/providers/anthropic.spec.ts:3]()

---

## Test Fixtures and Configuration

### API Key Fixtures

Provider tests use test API keys defined in `TestKeysDB` ([gateway/test/worker.ts]()):

| API Key | ID | Status | Limits | Purpose |
|---------|----|----|--------|---------|
| `healthy` | 4 | `live` | Daily: $1, Total: $2 | Normal operation tests |
| `disabled` | 5 | `disabled` | - | Authentication failure tests |
| `tiny-limit` | 6 | `live` | Daily: $0.01 | Spending limit tests |
| `fallback-test` | 7 | `live` | - | Routing group tests |

Deploy tests use configuration-defined keys ([deploy/test.config.ts:64-76]()):

```typescript
apiKeys: {
  'healthy-key': {
    id: 3,
    project: 1,
    user: 2,
    providers: ['openai', 'groq', 'anthropic', 'test'],
    spendingLimitMonthly: 3,
    spendingLimitTotal: 4,
  },
  'low-limit-key': { 
    id: 4, 
    project: 1, 
    providers: '__all__', 
    spendingLimitDaily: 0.01 
  },
}
```

Sources: [gateway/test/worker.ts](), [deploy/test.config.ts:64-76]()

### Provider Configuration

Deploy tests configure providers to route through the VCR proxy ([deploy/test.config.ts:24-61]()):

```typescript
providers: {
  openai: {
    baseUrl: 'http://localhost:8005/openai',  // VCR proxy
    providerId: 'openai',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,
  },
  anthropic: {
    baseUrl: 'http://localhost:8005/anthropic',
    providerId: 'anthropic',
    injectCost: true,
    credentials: env.ANTHROPIC_API_KEY,
  },
}
```

This routes all provider requests through the VCR proxy running on `localhost:8005`.

Sources: [deploy/test.config.ts:24-61]()

---

## Testing Specific Provider Features

### Streaming Responses

Tests validate streaming responses by collecting chunks and snapshotting them ([gateway/test/providers/openai.spec.ts:151-173]()):

```typescript
test('openai chat stream', async ({ gateway }) => {
  const stream = await client.chat.completions.create({
    stream: true,
    model: 'gpt-5',
    messages: [...],
    stream_options: { include_usage: true },
  })
  
  const chunks: object[] = []
  for await (const chunk of stream) {
    chunks.push(chunk)
  }
  
  expect(chunks).toMatchSnapshot('chunks')
  expect(otelBatch).toHaveLength(1)
  expect(deserializeRequest(otelBatch[0]!)).toMatchSnapshot('span')
})
```

The snapshot ([gateway/test/providers/openai.spec.ts.snap:832-936]()) contains all streamed chunks including the final usage chunk.

Sources: [gateway/test/providers/openai.spec.ts:151-173](), [gateway/test/providers/openai.spec.ts.snap:832-936]()

### Built-in Tools

Tests validate provider-specific features like Anthropic's built-in code execution ([gateway/test/providers/anthropic.spec.ts:28-45]()):

```typescript
test('should call anthropic via gateway with builtin tools', async ({ gateway }) => {
  const response = await client.beta.messages.create({
    model: 'claude-opus-4-1-20250805',
    betas: ['code-execution-2025-08-25'],
    tools: [{ type: 'code_execution_20250825', name: 'code_execution' }],
    messages: [{ role: 'user', content: 'Calculate the mean...' }],
  })
  
  expect(response).toMatchSnapshot('llm')
  expect(deserializeRequest(otelBatch[0]!)).toMatchSnapshot('span')
})
```

The snapshot ([gateway/test/providers/anthropic.spec.ts.snap:114-272]()) captures the complete tool execution flow including intermediate tool calls and results.

Sources: [gateway/test/providers/anthropic.spec.ts:28-45](), [gateway/test/providers/anthropic.spec.ts.snap:114-272]()

### Error Handling

Tests validate error responses for unsupported features ([gateway/test/providers/anthropic.spec.ts:83-97]()):

```typescript
test('should return 404 for unsupported model', async ({ gateway }) => {
  await expect(async () => {
    await client.messages.create({
      model: 'unsupported-model-xyz',
      max_tokens: 1024,
      messages: [...],
    })
  }).rejects.toThrowErrorMatchingInlineSnapshot(
    `[Error: 404 PAIG does not support the model...]`
  )
})
```

Sources: [gateway/test/providers/anthropic.spec.ts:83-97]()

---

## Writing New Integration Tests

### Adding a New Provider Test

1. **Create test file**: `gateway/test/providers/{provider}.spec.ts`
2. **Import provider client** and test utilities
3. **Write test cases** following the pattern:

```typescript
import { describe, expect } from 'vitest'
import { deserializeRequest } from '../otel'
import { test } from '../setup'
import ProviderClient from 'provider-sdk'

describe('provider-name', () => {
  test('basic operation', async ({ gateway }) => {
    const { fetch, otelBatch } = gateway
    
    const client = new ProviderClient({
      apiKey: 'healthy',
      baseURL: 'https://example.com/provider-name',
      fetch
    })
    
    const response = await client.someOperation({ ... })
    
    expect(response).toMatchSnapshot('llm')
    expect(otelBatch).toHaveLength(1)
    expect(deserializeRequest(otelBatch[0]!)).toMatchSnapshot('span')
  })
})
```

4. **Run test** to generate cassettes: `npm test -- providers/{provider}.spec.ts`
5. **Review snapshots** and cassettes for correctness
6. **Commit cassettes and snapshots** to version control

Sources: [gateway/test/providers/openai.spec.ts:1-318](), [gateway/test/providers/anthropic.spec.ts:1-99]()

### Updating Existing Tests

When provider APIs change or new features are added:

1. **Update test code** with new parameters or assertions
2. **Delete affected cassettes** from `proxy-vcr/proxy_vcr/cassettes/`
3. **Run tests** to re-record cassettes with real API calls
4. **Review snapshot diffs** using `npm test -- -u` to update snapshots
5. **Verify cost estimates** are accurate by checking `pydantic_ai_gateway.cost_estimate`

### Testing with Real Provider Credentials

For re-recording cassettes with real API calls:

1. **Set environment variables** in `.dev.vars`:
   ```
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   ```

2. **Start VCR proxy**: `make run-proxy-vcr`

3. **Delete cassette** to force re-recording:
   ```bash
   rm proxy-vcr/proxy_vcr/cassettes/{provider}-{hash}.yaml
   ```

4. **Run test**: `npm test -- providers/{provider}.spec.ts`

5. **Commit new cassette** after verifying correctness

Sources: [deploy/test/index.spec.ts:6-13]()

---

## Key Test Patterns

### Pattern 1: Response and Span Validation

Every integration test validates both the LLM response and the OpenTelemetry span:

```typescript
expect(completion).toMatchSnapshot('llm')
expect(otelBatch).toHaveLength(1)
expect(deserializeRequest(otelBatch[0]!)).toMatchSnapshot('span')
```

This ensures both functional correctness and observability correctness.

### Pattern 2: Spending Limit Verification

Deploy tests verify spending is correctly tracked ([deploy/test/index.spec.ts:91-98]()):

```typescript
const response = await SELF.fetch('https://example.com/status/')
let data = await response.text()
data = data.replace(/\d{4}-\d{2}-\d{2}/g, 'YYYY-MM-DD')
expect(data).toMatchSnapshot('status-after-requests')
```

The date normalization ensures deterministic snapshots across test runs.

### Pattern 3: OTel Batch Recording

Deploy tests mock the OTel collector to capture telemetry ([deploy/test/index.spec.ts:40-52]()):

```typescript
function recordOtelBatch(otelBatch: string[]) {
  fetchMock
    .get('https://logfire.pydantic.dev')
    .intercept({ 
      method: 'POST', 
      path: '/v1/traces', 
      headers: { Authorization: 'write-token' } 
    })
    .reply(({ body }) => {
      otelBatch.push(body as string)
      return { statusCode: 200, body }
    })
}
```

Sources: [deploy/test/index.spec.ts:40-52](), [deploy/test/index.spec.ts:91-98]()

---

## Summary

Integration tests validate the Pydantic AI Gateway's provider implementations through:

- **VCR cassettes** for deterministic, fast test execution without API rate limits
- **Snapshot testing** for response and OpenTelemetry span validation
- **Test fixtures** with predefined API keys and spending limits
- **Complete request/response validation** including cost calculation and telemetry

This testing approach ensures the gateway correctly proxies requests, calculates costs, enforces limits, and generates comprehensive observability data for all supported AI providers.

Sources: [gateway/test/providers/openai.spec.ts](), [gateway/test/providers/anthropic.spec.ts](), [deploy/test/index.spec.ts](), [proxy-vcr/proxy_vcr/cassettes/]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document provides a complete TypeScript API reference for the Pydantic AI Gateway. It covers all exported types, interfaces, classes, and functions that developers need when working with the gateway codebase or extending its functionality.

The API is organized into three main areas:
- **Core Types** ([#10.1](#10.1)) - Data structures for API keys, providers, and OpenTelemetry configuration
- **Gateway Functions** ([#10.2](#10.2)) - Request handling and authentication functions
- **Database APIs** ([#10.3](#10.3)) - Abstractions for API key management and spending limit enforcement

For architectural context and how these APIs fit into the overall system, see [Architecture Overview](#1.1). For practical usage examples, see [Getting Started](#2).

---

## Module Organization

The gateway's API is exported from three primary source files:

```mermaid
graph TB
    subgraph "gateway/src/"
        Types["types.ts<br/>Core Types & Interfaces"]
        DB["db.ts<br/>Database Abstractions"]
        Gateway["gateway.ts<br/>Request Handlers"]
    end
    
    subgraph "Exported Types"
        ApiKeyInfo["ApiKeyInfo<br/>API key metadata"]
        ProviderProxy["ProviderProxy<br/>Provider configuration"]
        KeyStatus["KeyStatus<br/>Key state enum"]
        OtelSettings["OtelSettings<br/>Observability config"]
        ProviderID["ProviderID<br/>Provider identifier"]
    end
    
    subgraph "Exported Classes"
        KeysDb["KeysDb<br/>Abstract base"]
        KeysDbD1["KeysDbD1<br/>D1 implementation"]
        LimitDb["LimitDb<br/>Abstract base"]
        LimitDbD1["LimitDbD1<br/>D1 implementation"]
    end
    
    subgraph "Exported Functions"
        gatewayFetch["gatewayFetch()<br/>Main entry point"]
        apiKeyAuth["apiKeyAuth()<br/>Authentication"]
        getProviderProxies["getProviderProxies()<br/>Provider selection"]
    end
    
    Types --> ApiKeyInfo
    Types --> ProviderProxy
    Types --> KeyStatus
    Types --> OtelSettings
    Types --> ProviderID
    
    DB --> KeysDb
    DB --> KeysDbD1
    DB --> LimitDb
    DB --> LimitDbD1
    
    Gateway --> gatewayFetch
    Gateway --> apiKeyAuth
    Gateway --> getProviderProxies
    
    style Types fill:#f9f9f9
    style DB fill:#f9f9f9
    style Gateway fill:#f9f9f9
```

**Sources:** [gateway/src/types.ts](), [gateway/src/db.ts]()

---

## Core Type System

The gateway's type system defines the data structures used throughout the request lifecycle. These types enforce compile-time safety and provide clear contracts for extension developers.

### Type Hierarchy and Relationships

```mermaid
graph TB
    subgraph "API Key Authentication"
        ApiKeyInfo["ApiKeyInfo&lt;ProviderKey&gt;<br/>lines 11-39"]
        KeyStatus["KeyStatus<br/>lines 3-8"]
        
        ApiKeyInfo -->|"status: KeyStatus"| KeyStatus
        ApiKeyInfo -->|"providers: Array"| ProviderProxy
        ApiKeyInfo -->|"routingGroups: Record"| RoutingGroup["Routing Group Entry<br/>lines 37"]
        ApiKeyInfo -->|"otelSettings?: OtelSettings"| OtelSettings
    end
    
    subgraph "Provider Configuration"
        ProviderProxy["ProviderProxy<br/>lines 59-81"]
        ProviderID["ProviderID<br/>line 41"]
        
        ProviderProxy -->|"providerId: ProviderID"| ProviderID
    end
    
    subgraph "Observability"
        OtelSettings["OtelSettings<br/>lines 83-95"]
    end
    
    subgraph "Spending Limits"
        SpendingLimits["Spending Limit Fields<br/>lines 21-32"]
        ApiKeyInfo -.->|"contains"| SpendingLimits
    end
    
    subgraph "Utility Types"
        SubFetch["SubFetch<br/>line 1"]
    end
```

**Sources:** [gateway/src/types.ts:1-96]()

### KeyStatus Enumeration

The `KeyStatus` type defines the possible states of an API key:

| Status | Description | Line Reference |
|--------|-------------|----------------|
| `active` | Key is functioning normally | [gateway/src/types.ts:4]() |
| `expired` | Key has reached its expiration date | [gateway/src/types.ts:5]() |
| `limit-exceeded` | Key has exceeded spending limits | [gateway/src/types.ts:6]() |
| `disabled` | Manually disabled by user | [gateway/src/types.ts:7]() |
| `blocked` | Blocked due to unparseable response | [gateway/src/types.ts:8]() |

**Sources:** [gateway/src/types.ts:3-8]()

### ProviderID Type

The `ProviderID` type is a union of supported provider identifiers:

```typescript
type ProviderID = 'groq' | 'openai' | 'google-vertex' | 'anthropic' | 'test' | 'bedrock'
```

Available utility functions:
- `guardProviderID(id: string): id is ProviderID` - Type guard for runtime validation ([gateway/src/types.ts:55-57]())
- `providerIdsArray` - Array of all valid provider IDs ([gateway/src/types.ts:53]())

**Sources:** [gateway/src/types.ts:41-57]()

---

## Database API Architecture

The gateway uses abstract base classes to define database operations, with concrete implementations for Cloudflare D1.

### Database Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        KeysDb["KeysDb<br/>lines 3-7"]
        LimitDb["LimitDb<br/>lines 92-103"]
    end
    
    subgraph "D1 Implementations"
        KeysDbD1["KeysDbD1 extends KeysDb<br/>lines 9-46"]
        LimitDbD1["LimitDbD1 extends LimitDb<br/>lines 105-245"]
    end
    
    subgraph "KeysDb Methods"
        getApiKey["getApiKey(key: string)<br/>Promise&lt;ApiKeyInfo | null&gt;<br/>line 4"]
        disableKey["disableKey(id, reason, newStatus, expirationTtl)<br/>Promise&lt;void&gt;<br/>line 6"]
        getDbKeyStatus["getDbKeyStatus(keyId: number)<br/>Promise&lt;KeyStatus | undefined&gt;<br/>lines 17-23"]
    end
    
    subgraph "LimitDb Methods"
        incrementSpend["incrementSpend(spendScopes, spend)<br/>Promise&lt;ExceededScope[]&gt;<br/>line 94"]
        updateProjectLimits["updateProjectLimits(projectId, update)<br/>Promise&lt;void&gt;<br/>line 96"]
        updateUserLimits["updateUserLimits(userId, update)<br/>Promise&lt;void&gt;<br/>line 98"]
        updateKeyLimits["updateKeyLimits(keyId, update)<br/>Promise&lt;void&gt;<br/>line 100"]
        spendStatus["spendStatus(entityType, entityId?)<br/>Promise&lt;SpendStatus[]&gt;<br/>line 102"]
    end
    
    KeysDb --> getApiKey
    KeysDb --> disableKey
    KeysDbD1 --> getDbKeyStatus
    
    LimitDb --> incrementSpend
    LimitDb --> updateProjectLimits
    LimitDb --> updateUserLimits
    LimitDb --> updateKeyLimits
    LimitDb --> spendStatus
    
    KeysDb -.extends.-> KeysDbD1
    LimitDb -.extends.-> LimitDbD1
    
    KeysDbD1 -->|"uses"| D1Database["D1Database<br/>Cloudflare"]
    LimitDbD1 -->|"uses"| D1Database
```

**Sources:** [gateway/src/db.ts:3-245]()

### Spending Limit Types

The spending limit system uses several supporting types:

```mermaid
graph LR
    subgraph "Entity Types"
        EntityType["EntityType<br/>lines 48"]
        entityTypeLookup["entityTypeLookup<br/>line 50"]
        reverseEntityTypeLookup["reverseEntityTypeLookup<br/>line 51"]
    end
    
    subgraph "Scope Types"
        Scope["Scope<br/>line 53"]
        scopeLookup["scopeLookup<br/>line 55"]
        reverseScopeLookup["reverseScopeLookup<br/>line 56"]
    end
    
    subgraph "Spend Tracking"
        SpendScope["SpendScope<br/>lines 58-66"]
        ExceededScope["ExceededScope<br/>lines 68-71"]
        SpendStatus["SpendStatus<br/>lines 84-90"]
    end
    
    subgraph "Limit Updates"
        LimitUpdate["LimitUpdate<br/>lines 73-78"]
        KeyLimitUpdate["KeyLimitUpdate<br/>line 80"]
    end
    
    EntityType -->|"project | user | key"| entityTypeLookup
    Scope -->|"daily | weekly | monthly | total"| scopeLookup
    
    SpendScope -->|"uses"| EntityType
    SpendScope -->|"uses"| Scope
    ExceededScope -->|"uses"| EntityType
    ExceededScope -->|"uses"| Scope
    SpendStatus -->|"uses"| Scope
    
    LimitUpdate -.extends.-> KeyLimitUpdate
```

**Sources:** [gateway/src/db.ts:48-90]()

#### EntityType and Scope Lookups

The gateway uses integer encoding for efficient database storage:

| Type | Values | Integer Mapping |
|------|--------|-----------------|
| `EntityType` | `project`, `user`, `key` | 1, 2, 3 |
| `Scope` | `daily`, `weekly`, `monthly`, `total` | 1, 2, 3, 4 |

Lookup objects provide bidirectional mapping:
- `entityTypeLookup`: `Record<EntityType, number>` ([gateway/src/db.ts:50]())
- `reverseEntityTypeLookup`: `Record<1 | 2 | 3, EntityType>` ([gateway/src/db.ts:51]())
- `scopeLookup`: `Record<Scope, number>` ([gateway/src/db.ts:55]())
- `reverseScopeLookup`: `Record<1 | 2 | 3 | 4, Scope>` ([gateway/src/db.ts:56]())

**Sources:** [gateway/src/db.ts:48-56]()

---

## Database Schema Constants

The database implementation uses several constants for interval calculations:

| Constant | Value | Purpose | Line Reference |
|----------|-------|---------|----------------|
| `DISTANT_FUTURE` | 65536 | Represents "total" scope (2149-06-07) | [gateway/src/db.ts:82]() |
| `MS_PER_DAY` | 86400000 | Milliseconds per day for date conversion | [gateway/src/db.ts:261]() |

**Sources:** [gateway/src/db.ts:82-291]()

### Date Utility Functions

```mermaid
graph LR
    subgraph "Date Conversion"
        dateAsInt["dateAsInt(date: Date)<br/>number<br/>lines 262-264"]
        intAsDate["intAsDate(days: number)<br/>Date<br/>lines 266-268"]
    end
    
    subgraph "Interval Calculation"
        endOfWeek["endOfWeek(date: Date)<br/>Date<br/>lines 271-283"]
        endOfMonth["endOfMonth(date: Date)<br/>Date<br/>lines 286-291"]
        currentScopeIntervals["currentScopeIntervals()<br/>ScopeIntervals<br/>lines 254-259"]
    end
    
    currentScopeIntervals -->|"uses"| dateAsInt
    currentScopeIntervals -->|"uses"| endOfWeek
    currentScopeIntervals -->|"uses"| endOfMonth
    
    ScopeIntervals["ScopeIntervals<br/>{ day, eow, eom }<br/>lines 247-251"]
    currentScopeIntervals -->|"returns"| ScopeIntervals
```

**Sources:** [gateway/src/db.ts:247-291]()

---

## Type Interfaces Reference

### ApiKeyInfo Interface

The central data structure containing all information about an authenticated API key:

```typescript
interface ApiKeyInfo<ProviderKey extends string = string> {
  id: number
  user?: number
  project: number
  org: string
  orgLimit?: number
  key: string
  status: KeyStatus
  
  // Key-level spending limits
  keySpendingLimitDaily?: number
  keySpendingLimitWeekly?: number
  keySpendingLimitMonthly?: number
  keySpendingLimitTotal?: number
  
  // Project-level spending limits
  projectSpendingLimitDaily?: number
  projectSpendingLimitWeekly?: number
  projectSpendingLimitMonthly?: number
  
  // User-level spending limits
  userSpendingLimitDaily?: number
  userSpendingLimitWeekly?: number
  userSpendingLimitMonthly?: number
  
  providers: (ProviderProxy & { key: ProviderKey })[]
  routingGroups: Record<string, { key: ProviderKey; priority?: number; weight?: number }[]>
  otelSettings?: OtelSettings
}
```

**Sources:** [gateway/src/types.ts:11-39]()

### ProviderProxy Interface

Configuration for a single AI provider endpoint:

| Field | Type | Description | Line Reference |
|-------|------|-------------|----------------|
| `providerId` | `ProviderID` | Provider logic identifier | [gateway/src/types.ts:61]() |
| `baseUrl` | `string` | Target URL for forwarding | [gateway/src/types.ts:64]() |
| `injectCost` | `boolean` | Whether to inject cost in response | [gateway/src/types.ts:67]() |
| `credentials` | `string` | API key or service JSON | [gateway/src/types.ts:71]() |
| `profile` | `string?` | Profile selector for multiple providers | [gateway/src/types.ts:74]() |
| `disableKey` | `boolean?` | Disable key on error (default: true) | [gateway/src/types.ts:77]() |
| `isBuiltIn` | `boolean?` | Platform-managed provider flag | [gateway/src/types.ts:80]() |

**Sources:** [gateway/src/types.ts:59-81]()

### OtelSettings Interface

Configuration for OpenTelemetry exporters:

| Field | Type | Description | Line Reference |
|-------|------|-------------|----------------|
| `writeToken` | `string` | Authentication token for OTel service | [gateway/src/types.ts:86]() |
| `baseUrl` | `string?` | Custom OTel collector URL | [gateway/src/types.ts:91]() |
| `exporterProtocol` | `'http/protobuf' \| 'http/json'?` | Export format (default: protobuf) | [gateway/src/types.ts:94]() |

**Sources:** [gateway/src/types.ts:83-95]()

---

## Detailed Sub-Pages

For comprehensive documentation of each API category:

- **[Core Types](#10.1)** - Complete reference for all type definitions, including detailed field descriptions and usage examples
- **[Gateway Functions](#10.2)** - Documentation of `gatewayFetch`, `apiKeyAuth`, provider routing, and middleware functions
- **[Database APIs](#10.3)** - Full method signatures, SQL implementations, and usage patterns for `KeysDb` and `LimitDb`

**Sources:** [gateway/src/types.ts](), [gateway/src/db.ts]()

---

# Page: Core Types

# Core Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This page documents the fundamental TypeScript type definitions exported from `gateway/src/types.ts`. These types form the foundation of the gateway's type system and are used throughout the codebase for type safety and API contracts.

For documentation of exported gateway functions, see [Gateway Functions](#10.2). For database interface types, see [Database APIs](#10.3).

## Overview

The core types define the structure of API keys, provider configurations, spending limits, and observability settings. All types are located in [gateway/src/types.ts:1-96]() and are exported for use by the gateway runtime, deployment configurations, and test infrastructure.

**Type Categories**

| Category | Types | Purpose |
|----------|-------|---------|
| **HTTP Utilities** | `SubFetch` | Type-safe fetch abstraction |
| **API Key Management** | `KeyStatus`, `ApiKeyInfo` | API key state and metadata |
| **Provider System** | `ProviderID`, `ProviderProxy` | Provider identification and configuration |
| **Observability** | `OtelSettings` | OpenTelemetry configuration |

Sources: [gateway/src/types.ts:1-96]()

## Type Hierarchy and Relationships

The following diagram shows how the core types relate to each other and their role in the gateway architecture:

```mermaid
graph TB
    subgraph "Request Processing Types"
        SubFetch["SubFetch<br/>type alias"]
    end
    
    subgraph "API Key Management Types"
        KeyStatus["KeyStatus<br/>union type"]
        ApiKeyInfo["ApiKeyInfo&lt;ProviderKey&gt;<br/>interface"]
        
        ApiKeyInfo -->|contains| KeyStatus
        ApiKeyInfo -->|contains array of| ProviderProxy
        ApiKeyInfo -->|contains optional| OtelSettings
    end
    
    subgraph "Provider Configuration Types"
        ProviderID["ProviderID<br/>union type"]
        ProviderProxy["ProviderProxy<br/>interface"]
        
        ProviderProxy -->|uses| ProviderID
    end
    
    subgraph "Observability Types"
        OtelSettings["OtelSettings<br/>interface"]
    end
    
    subgraph "Spending Limits"
        KeyLimits["keySpendingLimit*<br/>fields in ApiKeyInfo"]
        UserLimits["userSpendingLimit*<br/>fields in ApiKeyInfo"]
        ProjectLimits["projectSpendingLimit*<br/>fields in ApiKeyInfo"]
        
        ApiKeyInfo -->|contains| KeyLimits
        ApiKeyInfo -->|contains| UserLimits
        ApiKeyInfo -->|contains| ProjectLimits
    end
    
    subgraph "Routing Configuration"
        RoutingGroups["routingGroups<br/>field in ApiKeyInfo"]
        ApiKeyInfo -->|contains| RoutingGroups
    end
```

Sources: [gateway/src/types.ts:1-96]()

## SubFetch

`SubFetch` is a type alias for a function signature compatible with the Fetch API, used throughout the gateway for making HTTP requests.

**Type Definition**

```typescript
type SubFetch = (url: RequestInfo | URL, init?: RequestInit) => Promise<Response>
```

This type is used primarily for:
- Provider proxy dispatch methods
- Middleware request forwarding
- Test infrastructure mocking

The type signature matches the standard `fetch()` API, enabling seamless substitution of custom fetch implementations for testing or middleware purposes.

Sources: [gateway/src/types.ts:1]()

## KeyStatus

`KeyStatus` is a union type representing the possible states of an API key. The gateway uses this status to determine whether to allow requests and how to handle rate limiting.

**Type Definition**

```typescript
type KeyStatus =
  | 'active'           // when the key is active
  | 'expired'          // when the key expires
  | 'limit-exceeded'   // when the key exceeds the limits
  | 'disabled'         // when the user sets in the UI
  | 'blocked'          // when we got a valid response that we couldn't calculate the cost for
```

**Status Meanings**

| Status | Description | Request Handling |
|--------|-------------|------------------|
| `active` | Key is operational and within all limits | Requests are processed normally |
| `expired` | Key has passed its expiration date | Requests are rejected with 403 |
| `limit-exceeded` | One or more spending limits exceeded | Requests are rejected with 403 |
| `disabled` | Manually disabled by user or admin | Requests are rejected with 403 |
| `blocked` | Key blocked due to unparseable response | Requests are rejected with 403 |

The `blocked` status is particularly important—it's set when the gateway receives a valid response from a provider but cannot extract usage/cost information. This prevents untracked spending.

Sources: [gateway/src/types.ts:3-8]()

## ApiKeyInfo

`ApiKeyInfo` is the central interface for API key metadata, aggregating information about the key, its owner, spending limits, provider access, and observability settings. This type is returned by the authentication system and used throughout the request lifecycle.

**Interface Structure**

```mermaid
graph TB
    subgraph "ApiKeyInfo Interface"
        Identity["Identity Fields<br/>id, key, org, status"]
        Hierarchy["Organizational Hierarchy<br/>project, user (optional)"]
        KeyLimits["Key Spending Limits<br/>Daily, Weekly, Monthly, Total"]
        UserLimits["User Spending Limits<br/>Daily, Weekly, Monthly"]
        ProjectLimits["Project Spending Limits<br/>Daily, Weekly, Monthly"]
        Providers["providers array<br/>ProviderProxy + key"]
        RoutingGroups["routingGroups Record<br/>priority & weight config"]
        OTel["otelSettings (optional)<br/>Observability config"]
    end
    
    Identity -.->|references| Hierarchy
    Hierarchy -.->|governs| KeyLimits
    Hierarchy -.->|governs| UserLimits
    Hierarchy -.->|governs| ProjectLimits
    Identity -.->|has access to| Providers
    Providers -.->|organized by| RoutingGroups
    Identity -.->|may configure| OTel
```

Sources: [gateway/src/types.ts:11-39]()

### Identity and Hierarchy Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `number` | Yes | Unique identifier for the API key |
| `key` | `string` | Yes | The API key string itself (typically `paig_*`) |
| `org` | `string` | Yes | Organization identifier |
| `status` | `KeyStatus` | Yes | Current operational status of the key |
| `project` | `number` | Yes | Project ID this key belongs to |
| `user` | `number` | No | Optional user ID for user-level limits |
| `orgLimit` | `number` | No | Custom limit for rate limiting logic |

Sources: [gateway/src/types.ts:12-19]()

### Spending Limit Fields

The spending limits follow a three-tier hierarchy: key → user → project. Each tier supports multiple time scopes. All limit values are in USD.

**Key-Level Limits**

| Field | Time Scope | Description |
|-------|-----------|-------------|
| `keySpendingLimitDaily` | 24 hours | Maximum spend per day for this key |
| `keySpendingLimitWeekly` | 7 days | Maximum spend per week for this key |
| `keySpendingLimitMonthly` | 30 days | Maximum spend per month for this key |
| `keySpendingLimitTotal` | Lifetime | Maximum total spend for this key |

**User-Level Limits** (if `user` is set)

| Field | Time Scope | Description |
|-------|-----------|-------------|
| `userSpendingLimitDaily` | 24 hours | Maximum spend per day across all keys for this user |
| `userSpendingLimitWeekly` | 7 days | Maximum spend per week across all keys for this user |
| `userSpendingLimitMonthly` | 30 days | Maximum spend per month across all keys for this user |

**Project-Level Limits**

| Field | Time Scope | Description |
|-------|-----------|-------------|
| `projectSpendingLimitDaily` | 24 hours | Maximum spend per day across all keys in this project |
| `projectSpendingLimitWeekly` | 7 days | Maximum spend per week across all keys in this project |
| `projectSpendingLimitMonthly` | 30 days | Maximum spend per month across all keys in this project |

**Limit Enforcement Diagram**

```mermaid
graph TB
    Request["Incoming Request"]
    
    subgraph "Limit Checks (All Must Pass)"
        KeyDaily["keySpendingLimitDaily"]
        KeyWeekly["keySpendingLimitWeekly"]
        KeyMonthly["keySpendingLimitMonthly"]
        KeyTotal["keySpendingLimitTotal"]
        
        UserDaily["userSpendingLimitDaily<br/>(if user is set)"]
        UserWeekly["userSpendingLimitWeekly<br/>(if user is set)"]
        UserMonthly["userSpendingLimitMonthly<br/>(if user is set)"]
        
        ProjectDaily["projectSpendingLimitDaily"]
        ProjectWeekly["projectSpendingLimitWeekly"]
        ProjectMonthly["projectSpendingLimitMonthly"]
    end
    
    Allow["Request Allowed"]
    Reject["403 Forbidden<br/>status: limit-exceeded"]
    
    Request --> KeyDaily
    Request --> KeyWeekly
    Request --> KeyMonthly
    Request --> KeyTotal
    Request --> UserDaily
    Request --> UserWeekly
    Request --> UserMonthly
    Request --> ProjectDaily
    Request --> ProjectWeekly
    Request --> ProjectMonthly
    
    KeyDaily -->|All Pass| Allow
    KeyWeekly -->|All Pass| Allow
    KeyMonthly -->|All Pass| Allow
    KeyTotal -->|All Pass| Allow
    UserDaily -->|All Pass| Allow
    UserWeekly -->|All Pass| Allow
    UserMonthly -->|All Pass| Allow
    ProjectDaily -->|All Pass| Allow
    ProjectWeekly -->|All Pass| Allow
    ProjectMonthly -->|All Pass| Allow
    
    KeyDaily -->|Any Fails| Reject
    KeyWeekly -->|Any Fails| Reject
    KeyMonthly -->|Any Fails| Reject
    KeyTotal -->|Any Fails| Reject
    UserDaily -->|Any Fails| Reject
    UserWeekly -->|Any Fails| Reject
    UserMonthly -->|Any Fails| Reject
    ProjectDaily -->|Any Fails| Reject
    ProjectWeekly -->|Any Fails| Reject
    ProjectMonthly -->|Any Fails| Reject
```

Sources: [gateway/src/types.ts:20-32]()

### Provider Access

The `providers` field is an array of `ProviderProxy` objects with an additional `key` field that uniquely identifies each provider configuration.

```typescript
providers: (ProviderProxy & { key: ProviderKey })[]
```

This field determines which AI providers this API key can access. Each provider entry includes:
- Base configuration from `ProviderProxy`
- A unique `key` (typically a string identifier) for referencing in routing groups

Sources: [gateway/src/types.ts:33]()

### Routing Groups

The `routingGroups` field enables sophisticated load balancing and failover strategies:

```typescript
routingGroups: Record<string, { key: ProviderKey; priority?: number; weight?: number }[]>
```

**Structure:**
- **Key**: Routing group name (arbitrary string)
- **Value**: Array of provider references with optional priority and weight

**Routing Logic:**
1. Providers with higher `priority` values are tried first
2. If `priority` is missing, providers are ordered by their index in the array (0, -1, -2, ...)
3. Among providers with the same priority, `weight` determines random load balancing
4. If `weight` is missing, it defaults to 1

**Example Routing Configuration:**

```mermaid
graph LR
    Request["API Request<br/>routing-group: production"]
    
    subgraph "Production Routing Group"
        Primary["OpenAI Provider<br/>priority: 10<br/>weight: 80"]
        Secondary["Anthropic Provider<br/>priority: 10<br/>weight: 20"]
        Fallback["Groq Provider<br/>priority: 0<br/>weight: 1"]
    end
    
    Success["Response"]
    
    Request -->|80% chance| Primary
    Request -->|20% chance| Secondary
    Primary -->|on 429/5xx| Fallback
    Secondary -->|on 429/5xx| Fallback
    
    Primary -->|on success| Success
    Secondary -->|on success| Success
    Fallback -->|on success| Success
```

Sources: [gateway/src/types.ts:34-37]()

### OpenTelemetry Settings

The optional `otelSettings` field configures observability for this specific API key's requests:

```typescript
otelSettings?: OtelSettings
```

When set, requests using this key will export traces and metrics to the configured OpenTelemetry endpoint. See [OtelSettings](#otelsettings) for details.

Sources: [gateway/src/types.ts:38]()

## ProviderID

`ProviderID` is a union type of supported AI provider identifiers. The gateway uses these IDs to determine which provider-specific logic to apply.

**Type Definition**

```typescript
type ProviderID = 'groq' | 'openai' | 'google-vertex' | 'anthropic' | 'test' | 'bedrock'
```

**Supported Providers**

| Provider ID | AI Service | Provider Class |
|-------------|-----------|----------------|
| `openai` | OpenAI API | See [OpenAI Provider](#6.1) |
| `anthropic` | Anthropic API | See [Anthropic Provider](#6.2) |
| `google-vertex` | Google Vertex AI / Anthropic on Vertex | See [Google Vertex AI Provider](#6.3) |
| `groq` | Groq API | See [Other Providers](#6.4) |
| `bedrock` | AWS Bedrock | See [Other Providers](#6.4) |
| `test` | Test provider | Used in test infrastructure |

Sources: [gateway/src/types.ts:41-57]()

### Helper Functions and Constants

**`providerIdsArray`**: An array of all valid `ProviderID` values, derived from the `providerIds` record:

```typescript
const providerIdsArray = Object.keys(providerIds) as ProviderID[]
```

**`guardProviderID(id: string)`**: A type guard function that checks if a string is a valid `ProviderID`:

```typescript
function guardProviderID(id: string): id is ProviderID {
  return id in providerIds
}
```

This function is used to safely narrow string types to `ProviderID` when parsing configuration or validating requests.

Sources: [gateway/src/types.ts:44-57]()

## ProviderProxy

`ProviderProxy` is the interface that defines how to connect to and authenticate with an AI provider. Each `ProviderProxy` instance represents a configured connection to a single provider endpoint.

**Interface Definition**

```typescript
interface ProviderProxy {
  providerId: ProviderID
  baseUrl: string
  injectCost: boolean
  credentials: string
  profile?: string
  disableKey?: boolean
  isBuiltIn?: boolean
}
```

**Provider Configuration Mapping**

```mermaid
graph TB
    subgraph "ProviderProxy Configuration"
        ProviderId["providerId<br/>ProviderID<br/>Determines request processing logic"]
        BaseUrl["baseUrl<br/>string<br/>Target API endpoint"]
        InjectCost["injectCost<br/>boolean<br/>Add cost to response usage"]
        Credentials["credentials<br/>string<br/>API key or service JSON"]
        Profile["profile<br/>string (optional)<br/>Named provider variant"]
        DisableKey["disableKey<br/>boolean (optional)<br/>Auto-disable on error"]
        IsBuiltIn["isBuiltIn<br/>boolean (optional)<br/>Platform-managed provider"]
    end
    
    subgraph "Runtime Behavior"
        Logic["Request Processing<br/>Selected by providerId"]
        Forwarding["HTTP Forwarding<br/>To baseUrl"]
        Auth["Authentication<br/>Using credentials"]
        CostInjection["Cost Injection<br/>If injectCost=true"]
        ErrorHandling["Error Handling<br/>Based on disableKey"]
    end
    
    ProviderId --> Logic
    BaseUrl --> Forwarding
    Credentials --> Auth
    InjectCost --> CostInjection
    DisableKey --> ErrorHandling
```

Sources: [gateway/src/types.ts:59-81]()

### Field Descriptions

**`providerId: ProviderID`** (required)

Determines which provider-specific logic class is instantiated to handle requests. This field links the configuration to a concrete implementation like `OpenAIProvider` or `AnthropicProvider`.

**`baseUrl: string`** (required)

The base URL where requests will be forwarded. This URL is combined with the request path to construct the final destination URL. Examples:
- `https://api.openai.com/v1`
- `https://api.anthropic.com`
- `https://us-east5-aiplatform.googleapis.com`

**`injectCost: boolean`** (required)

When `true`, the gateway calculates the estimated cost using `@pydantic/genai-prices` and injects it into the `usage` object in the response. This allows clients to see cost estimates directly in the API response.

**`credentials: string`** (required)

Provider-specific authentication credentials:
- **API Key**: For OpenAI, Anthropic, Groq (string starting with `sk-`, `api-`, etc.)
- **Service JSON**: For Google Vertex AI (JSON string containing OAuth2 credentials)
- **AWS Credentials**: For Bedrock (JSON with access key and secret)

**`profile?: string`** (optional)

Allows multiple configurations for the same `providerId`. For example, you might have:
- `providerId: 'openai'`, `profile: 'gpt-4'`
- `providerId: 'openai'`, `profile: 'gpt-3.5'`

The profile can be used in routing groups to select specific configurations.

**`disableKey?: boolean`** (optional)

When `true` (default if not specified), the gateway will automatically set the API key status to `disabled` if the provider returns an unrecoverable error. This prevents continued use of a broken key.

**`isBuiltIn?: boolean`** (optional)

Marks this provider as managed by the platform rather than user-configured. Built-in providers may receive special handling in the UI or deployment pipeline.

Sources: [gateway/src/types.ts:59-81]()

## OtelSettings

`OtelSettings` configures OpenTelemetry trace and metric export for observability. These settings can be configured at the project level (in `ApiKeyInfo`) to enable granular observability per API key.

**Interface Definition**

```typescript
interface OtelSettings {
  writeToken: string
  baseUrl?: string
  exporterProtocol?: 'http/protobuf' | 'http/json'
}
```

**Configuration Flow**

```mermaid
graph LR
    Request["API Request<br/>with otelSettings"]
    
    subgraph "OTel Configuration"
        WriteToken["writeToken<br/>Authentication"]
        BaseUrl["baseUrl (optional)<br/>Defaults to Logfire"]
        Protocol["exporterProtocol<br/>protobuf or JSON"]
    end
    
    subgraph "Trace Generation"
        Span["Create OTel Span<br/>with GenAI attributes"]
        Export["OTLP Export"]
    end
    
    subgraph "Collector"
        Logfire["Logfire<br/>logfire.pydantic.dev"]
        Custom["Custom OTel Collector"]
    end
    
    Request --> WriteToken
    Request --> BaseUrl
    Request --> Protocol
    
    WriteToken --> Span
    Span --> Export
    
    Export -->|default| Logfire
    Export -->|if baseUrl set| Custom
```

Sources: [gateway/src/types.ts:83-95]()

### Field Descriptions

**`writeToken: string`** (required)

Authentication token for the OpenTelemetry collector. For Pydantic Logfire, generate this token at `logfire.pydantic.dev`. The token authorizes the gateway to export traces and metrics.

**`baseUrl?: string`** (optional)

The base URL of the OpenTelemetry collector endpoint. If not specified, the gateway derives the URL from the Pydantic Logfire write token. Set this to use a custom OTel collector:
- Example: `https://your-collector.example.com`

**`exporterProtocol?: 'http/protobuf' | 'http/json'`** (optional)

The OTLP export format:
- `'http/protobuf'` (default): Binary protobuf format, more efficient
- `'http/json'`: JSON format, easier to debug but larger payloads

For details on what attributes are exported, see [GenAI Semantic Conventions](#7.2).

Sources: [gateway/src/types.ts:83-95]()

## Type Usage in the Gateway

The following diagram shows how these core types flow through the gateway request lifecycle:

```mermaid
sequenceDiagram
    participant Client
    participant gatewayFetch
    participant apiKeyAuth
    participant KeysDb
    participant ProviderProxies
    participant Provider
    
    Client->>gatewayFetch: Request with API key
    
    gatewayFetch->>apiKeyAuth: Authenticate
    apiKeyAuth->>KeysDb: getKeyStatus(key)
    KeysDb-->>apiKeyAuth: ApiKeyInfo
    Note over apiKeyAuth: Contains:<br/>- KeyStatus<br/>- ProviderProxy[]<br/>- routingGroups<br/>- spending limits
    
    apiKeyAuth-->>gatewayFetch: ApiKeyInfo
    
    gatewayFetch->>gatewayFetch: Check spending limits<br/>(key/user/project)
    
    alt status != 'active' or limits exceeded
        gatewayFetch-->>Client: 403 Forbidden
    else status == 'active' and within limits
        gatewayFetch->>ProviderProxies: getProviderProxies(ApiKeyInfo)
        Note over ProviderProxies: Uses providerId to<br/>instantiate correct<br/>provider class
        
        ProviderProxies-->>gatewayFetch: Provider instance array
        
        gatewayFetch->>Provider: dispatch(request)
        Note over Provider: Uses:<br/>- baseUrl<br/>- credentials<br/>- injectCost<br/>- disableKey
        
        Provider->>Provider: Forward to AI API
        Provider-->>gatewayFetch: Response
        
        alt otelSettings is set
            gatewayFetch->>gatewayFetch: Export OTel span<br/>using OtelSettings
        end
        
        gatewayFetch-->>Client: Response
    end
```

Sources: [gateway/src/types.ts:1-96]()

## Summary Table

| Type | Category | Location | Primary Usage |
|------|----------|----------|---------------|
| `SubFetch` | Utility | [types.ts:1]() | HTTP request abstraction |
| `KeyStatus` | Enum | [types.ts:3-8]() | API key state management |
| `ApiKeyInfo` | Interface | [types.ts:11-39]() | Authentication, authorization, limits |
| `ProviderID` | Enum | [types.ts:41]() | Provider identification |
| `ProviderProxy` | Interface | [types.ts:59-81]() | Provider configuration |
| `OtelSettings` | Interface | [types.ts:83-95]() | Observability configuration |

All types are exported from `gateway/src/types.ts` and are used throughout the gateway for type-safe request processing, authentication, provider routing, and observability.

Sources: [gateway/src/types.ts:1-96]()

---

# Page: Gateway Functions

# Gateway Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/gateway.ts](gateway/src/gateway.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This page provides API reference documentation for the core exported functions in the Pydantic AI Gateway. These functions handle request routing, authentication, caching, and API key management. For type definitions like `ApiKeyInfo` and `ProviderProxy`, see [Core Types](#10.1). For database interfaces, see [Database APIs](#10.3).

## Main Entry Point

### `gatewayFetch`

The primary exported function that serves as the entry point for all gateway requests. It routes requests to either the index page or the gateway proxy logic.

**Signature:**
```typescript
async function gatewayFetch(
  request: Request,
  url: URL,
  ctx: ExecutionContext,
  options: GatewayOptions,
): Promise<Response>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `request` | `Request` | The incoming HTTP request |
| `url` | `URL` | Parsed URL object from the request |
| `ctx` | `ExecutionContext` | Cloudflare Workers execution context for `waitUntil` |
| `options` | `GatewayOptions` | Gateway configuration including databases, KV, and middleware |

**Returns:** `Promise<Response>` - HTTP response to send to the client

**Behavior:**
- Initiates background refresh of GenAI pricing data via `ctx.waitUntil`
- Strips configured prefix from pathname if `options.proxyPrefixLength` is set
- Routes to index page if path is `/`
- Otherwise delegates to `gateway()` function for provider proxying
- Wraps all errors with OpenTelemetry reporting

**Flow Diagram:**

```mermaid
graph TD
    Start["gatewayFetch()"] --> RefreshPrices["ctx.waitUntil(refreshGenaiPrices())"]
    RefreshPrices --> StripPrefix["Strip prefix from pathname<br/>if proxyPrefixLength set"]
    StripPrefix --> CheckPath{"pathname === '/'?"}
    CheckPath -->|Yes| IndexPage["index() - Show ASCII art<br/>and GitHub link"]
    CheckPath -->|No| Gateway["gateway() - Proxy to provider"]
    Gateway --> RunAfter["runAfter(ctx, 'gatewayPromise', promise)"]
    RunAfter --> Return["Return Response"]
    IndexPage --> Return
    Gateway -.->|Error| ErrorReport["logfire.reportError()"]
```

**Sources:**
- [gateway/src/index.ts:46-69]()

---

## Core Gateway Functions

### `gateway`

Routes incoming requests to the appropriate provider after authentication and validation.

**Signature:**
```typescript
async function gateway(
  request: Request,
  proxyPath: string,
  ctx: ExecutionContext,
  options: GatewayOptions,
): Promise<Response>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `request` | `Request` | The incoming HTTP request with authorization headers |
| `proxyPath` | `string` | Path including route and query string (e.g., `/openai/chat/completions?...`) |
| `ctx` | `ExecutionContext` | Execution context for async operations |
| `options` | `GatewayOptions` | Gateway configuration |

**Returns:** `Promise<Response>` - Provider response or error response

**Route Parsing:**

The function parses the path using regex pattern `/^\/([^/]+)\/(.*)$/` to extract:
- `route` - Provider identifier (e.g., `openai`, `anthropic`, `gemini`)
- `restOfPath` - Remaining path to forward to provider

**Backwards Compatibility Mappings:**

| Legacy Route | Current Route |
|--------------|---------------|
| `openai-responses`, `openai-chat`, `chat`, `responses` | `openai` |
| `google-vertex` | `gemini` |
| `bedrock` | `converse` |

**Processing Flow:**
1. Parse and normalize route from path
2. Get rate limiter from options (defaults to `noopLimiter`)
3. Call `apiKeyAuth()` for authentication and rate limiting
4. If auth fails, return error response
5. Otherwise, call `gatewayWithLimiter()` for provider dispatch
6. Call `rateLimiter.requestFinish()` in background via `runAfter()`

**Sources:**
- [gateway/src/gateway.ts:11-43]()

---

### `gatewayWithLimiter`

Core request processing function that handles provider selection, dispatch, failover, and cost tracking.

**Signature:**
```typescript
async function gatewayWithLimiter(
  request: Request,
  restOfPath: string,
  route: string,
  apiKeyInfo: ApiKeyInfo,
  ctx: ExecutionContext,
  options: GatewayOptions,
): Promise<Response>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `request` | `Request` | Incoming HTTP request |
| `restOfPath` | `string` | Path to forward to provider |
| `route` | `string` | Provider or routing group identifier |
| `apiKeyInfo` | `ApiKeyInfo` | Authenticated API key information |
| `ctx` | `ExecutionContext` | Execution context |
| `options` | `GatewayOptions` | Gateway configuration |

**Returns:** `Promise<Response>` - Provider response or error response

**Key Steps:**

1. **Status Check:** Return 403 if `apiKeyInfo.status !== 'active'`
2. **Provider Selection:** Call `getProviderProxies()` to determine provider order
3. **OpenTelemetry Setup:** Create `OtelTrace` instance for request tracing
4. **Provider Loop:** Iterate through providers with automatic failover:
   - Instantiate provider class via `getProvider()`
   - Create `otelSpan` and provider proxy instance
   - Call `proxy.dispatch()` to forward request
   - Log connection errors and continue to next provider
   - Close spans for non-streaming responses
   - Check for retryable errors (429, 5xx) and continue to next provider
   - Break on success or non-retryable errors
5. **Response Handling:** Process different result types:
   - `response` - Direct response object
   - `responseStream` - Streaming response with cost tracking in background
   - `modelNotFound` - 404 for unsupported models
   - `successStatus` - Non-streaming success with immediate cost recording
   - `error` - 400 error, potentially disabling API key
   - `unexpectedStatus` - Pass through provider error
6. **Background Tasks:** Use `runAfter()` for:
   - `recordSpend()` - Update spending records
   - `blockApiKey()` - Disable key if request was invalid
   - `otel.send()` - Export OpenTelemetry spans

**Provider Dispatch Loop Diagram:**

```mermaid
graph TD
    Start["gatewayWithLimiter()"] --> CheckStatus{"apiKeyInfo.status<br/>== 'active'?"}
    CheckStatus -->|No| Return403["Return 403 Forbidden"]
    CheckStatus -->|Yes| GetProviders["getProviderProxies()<br/>Get ordered provider list"]
    GetProviders --> InitOTel["new OtelTrace()"]
    InitOTel --> ProviderLoop["For each provider<br/>in order"]
    
    ProviderLoop --> CreateProxy["getProvider(providerId)<br/>new ProxyCls(...)"]
    CreateProxy --> Dispatch["proxy.dispatch()"]
    Dispatch -.->|Error| LogError["logfire.reportError()<br/>Try next provider"]
    LogError --> ProviderLoop
    
    Dispatch --> CheckResult{"Result type?"}
    CheckResult -->|"unexpectedStatus<br/>+ retryable<br/>(429, 5xx)"| LogRetry["logfire.info()<br/>Try next provider"]
    LogRetry --> ProviderLoop
    
    CheckResult -->|Success or<br/>non-retryable| ProcessResult["Process result:<br/>- response<br/>- responseStream<br/>- successStatus<br/>- error<br/>- unexpectedStatus"]
    ProcessResult --> RunBackground["runAfter():<br/>- recordSpend()<br/>- blockApiKey() if needed<br/>- otel.send()"]
    RunBackground --> ReturnResponse["Return Response"]
```

**Response Type Handling:**

| Result Type | Processing | Background Tasks |
|-------------|------------|------------------|
| `response` | Return response object directly | OTel send |
| `responseStream` | Create streaming response, track cost on completion | Record spend on stream complete, OTel send |
| `modelNotFound` | Return 404 with helpful message | OTel send |
| `successStatus` | Create response with body, headers, status | Record spend, OTel send |
| `error` | Return 400, optionally block API key | Block key if `disableKey=true`, OTel send |
| `unexpectedStatus` | Pass through provider error | OTel send |

**Sources:**
- [gateway/src/gateway.ts:151-284]()

---

## Authentication

### `apiKeyAuth`

Authenticates API keys, enforces rate limits, and manages caching with project state invalidation.

**Signature:**
```typescript
async function apiKeyAuth(
  request: Request,
  ctx: ExecutionContext,
  options: GatewayOptions,
  rateLimiter: RateLimiter,
): Promise<ApiKeyInfo | Response>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `request` | `Request` | HTTP request with authorization headers |
| `ctx` | `ExecutionContext` | Execution context |
| `options` | `GatewayOptions` | Gateway configuration |
| `rateLimiter` | `RateLimiter` | Rate limiter instance |

**Returns:** `Promise<ApiKeyInfo | Response>` - API key info on success, error response on failure

**Authentication Flow:**

```mermaid
graph TD
    Start["apiKeyAuth()"] --> GetKey["getApiKey(request)<br/>Extract from Authorization<br/>or X-API-Key header"]
    GetKey --> ValidateLength{"key.length > 200?"}
    ValidateLength -->|Yes| Return401a["Return 401<br/>Key too long"]
    ValidateLength -->|No| CheckCache["options.kv.getWithMetadata()<br/>apiKeyAuth:v:key"]
    
    CheckCache --> CacheHit{"Cache hit?"}
    CacheHit -->|Yes| GetProjectState["options.kv.get()<br/>projectState:v:projectId"]
    GetProjectState --> StartLimiter1["rateLimiter.requestStart()"]
    StartLimiter1 --> CheckLimiterResult1{"Limiter result?"}
    CheckLimiterResult1 -->|"Rate limited"| Return429a["Return 429"]
    CheckLimiterResult1 -->|OK| CheckProjectState{"projectState matches<br/>cache metadata?"}
    CheckProjectState -->|Yes| ReturnCached["Return cached ApiKeyInfo"]
    CheckProjectState -->|No| QueryDB["options.keysDb.getApiKey()"]
    
    CacheHit -->|No| QueryDB
    QueryDB --> KeyExists{"Key found?"}
    KeyExists -->|No| Return401b["Return 401<br/>Key not found"]
    KeyExists -->|Yes| StartLimiter2["rateLimiter.requestStart()"]
    StartLimiter2 --> CheckLimiterResult2{"Limiter result?"}
    CheckLimiterResult2 -->|"Rate limited"| Return429b["Return 429"]
    CheckLimiterResult2 -->|OK| RunAfterCache["runAfter(ctx,<br/>setApiKeyCache())"]
    RunAfterCache --> ReturnDB["Return ApiKeyInfo"]
```

**Header Extraction:**

The function accepts API keys from two headers:
- `Authorization` header (with or without `Bearer` prefix)
- `X-API-Key` header

Keys must start with `paig_` prefix. Returns 401 if both headers are set to prevent confusion.

**Cache Strategy:**

1. **Cache Key Format:** `apiKeyAuth:{kvVersion}:{key}`
2. **Cache TTL:** 30 days (86400 * 30 seconds)
3. **Metadata:** Project state UUID stored as metadata
4. **Invalidation:** Cache is invalidated when project state changes
5. **Two-Stage Check:**
   - First check KV cache
   - If cached, verify project state hasn't changed
   - If project state mismatch, fall through to DB query
   - On DB query, schedule cache update via `runAfter()`

**Sources:**
- [gateway/src/auth.ts:8-60]()
- [gateway/test/auth.spec.ts:46-111]()

---

## Provider Routing

### `getProviderProxies`

Determines the ordered list of providers to try for a given route, implementing routing groups with priority and weight-based selection.

**Signature:**
```typescript
function getProviderProxies(
  route: string,
  providerProxyMapping: Record<string, ProviderProxy>,
  routingGroups: ApiKeyInfo['routingGroups'],
): ProviderProxy[] | { status: number; message: string }
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `route` | `string` | Provider or routing group identifier from URL path |
| `providerProxyMapping` | `Record<string, ProviderProxy>` | Map of provider keys to proxy instances |
| `routingGroups` | `ApiKeyInfo['routingGroups']` | Routing group configuration from API key |

**Returns:** `ProviderProxy[]` or error object with `status` and `message`

**Selection Logic:**

```mermaid
graph TD
    Start["getProviderProxies()"] --> CheckRoutingGroup{"routingGroup[route]<br/>exists?"}
    CheckRoutingGroup -->|No| CheckProvider{"route in<br/>providerProxyMapping?"}
    CheckProvider -->|Yes| ReturnSingle["Return [provider]<br/>single provider"]
    CheckProvider -->|No| Return404["Return 404<br/>Route not found"]
    
    CheckRoutingGroup -->|Yes| Normalize["Normalize items:<br/>- Set priority = -index if unset<br/>- Set weight = 1 if unset<br/>- Normalize weight to max(0, weight)"]
    Normalize --> GroupByPriority["Group items by priority<br/>Map<number, items[]>"]
    GroupByPriority --> SortPriorities["Sort priority groups<br/>descending (higher first)"]
    SortPriorities --> ProcessGroups["For each priority group"]
    ProcessGroups --> WeightedSample["weightedRandomSample(group)<br/>Randomize within priority"]
    WeightedSample --> Flatten["Flatten to ordered list"]
    Flatten --> MapToProxies["Map keys to ProviderProxy<br/>instances from mapping"]
    MapToProxies --> CheckEmpty{"providerProxies.length<br/>== 0?"}
    CheckEmpty -->|Yes| Return400["Return 400<br/>No providers in group"]
    CheckEmpty -->|No| ReturnList["Return ProviderProxy[]"]
```

**Priority and Weight Behavior:**

1. **Default Values:**
   - If `priority` is not set, use negative index: `priority = -index`
   - If `weight` is not set, use 1: `weight = 1`
   - Negative weights are normalized to 0

2. **Priority Ordering:**
   - Items are grouped by priority
   - Higher priority values come first
   - Within same priority, items are randomized by weight

3. **Weight-Based Randomization:**
   - Uses `weightedRandomSample()` for probabilistic selection
   - Items with weight > 0 are selected randomly based on weight proportion
   - Items with weight = 0 are shuffled randomly and appended last

**Example Configuration:**

```typescript
// Routing group with priorities and weights
routingGroups: {
  "anthropic": [
    { key: "primary", priority: 10, weight: 3 },    // Higher priority, 3x weight
    { key: "secondary", priority: 10, weight: 1 },  // Same priority, 1x weight
    { key: "fallback", priority: 5, weight: 1 }     // Lower priority
  ]
}
// Result: 75% chance primary, 25% chance secondary, then fallback if both fail
```

**Sources:**
- [gateway/src/gateway.ts:94-149]()

---

### `weightedRandomSample`

Performs weighted random sampling without replacement for routing group items.

**Signature:**
```typescript
function weightedRandomSample<T extends { weight: number }>(items: T[]): T[]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `items` | `T[]` | Array of items with `weight` property |

**Returns:** `T[]` - Randomly ordered array with weighted probability

**Algorithm:**

```mermaid
graph TD
    Start["weightedRandomSample()"] --> CheckEmpty{"items.length == 0?"}
    CheckEmpty -->|Yes| ReturnEmpty["Return []"]
    CheckEmpty -->|No| CheckSingle{"items.length == 1?"}
    CheckSingle -->|Yes| ReturnSingle["Return [...items]"]
    
    CheckSingle -->|No| Separate["Separate items:<br/>- positiveWeightItems (weight > 0)<br/>- zeroWeightItems (weight == 0)"]
    Separate --> LoopPositive["While positiveWeightItems<br/>has items"]
    LoopPositive --> CalcTotal["totalWeight = sum(item.weight)"]
    CalcTotal --> Random["random = Math.random()<br/>* totalWeight"]
    Random --> CumulativeLoop["For each item,<br/>add weight to cumulative"]
    CumulativeLoop --> CheckThreshold{"random < cumulative?"}
    CheckThreshold -->|Yes| SelectItem["Add item to result<br/>Remove from remaining"]
    SelectItem --> LoopPositive
    CheckThreshold -->|No| CumulativeLoop
    
    LoopPositive -->|Done| Shuffle["Fisher-Yates shuffle<br/>zeroWeightItems"]
    Shuffle --> Append["Append shuffled zero-weight<br/>items to result"]
    Append --> Return["Return result"]
```

**Behavior:**

1. **Weighted Selection (weight > 0):**
   - Calculate total weight of remaining items
   - Generate random number in [0, totalWeight)
   - Select item based on cumulative weight threshold
   - Remove selected item and repeat

2. **Zero-Weight Handling:**
   - Items with `weight = 0` always come after positive-weight items
   - Shuffled randomly among themselves using Fisher-Yates algorithm
   - Maintains fairness for fallback providers

3. **Probability Example:**
   - Items: `[{w:3}, {w:1}, {w:1}]`
   - First selection: 60% chance for w:3, 20% for each w:1
   - After selecting w:3, second selection: 50% for each w:1

**Sources:**
- [gateway/src/gateway.ts:45-92]()

---

## Cache Management

### `setApiKeyCache`

Updates the KV cache with API key information, including project state metadata for invalidation.

**Signature:**
```typescript
async function setApiKeyCache(
  apiKey: ApiKeyInfo,
  options: Pick<GatewayOptions, 'kv' | 'kvVersion'>,
  expirationTtl?: number,
): Promise<void>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `apiKey` | `ApiKeyInfo` | API key information to cache |
| `options` | `Pick<GatewayOptions, 'kv' \| 'kvVersion'>` | KV namespace and version |
| `expirationTtl` | `number \| undefined` | Optional custom TTL in seconds (defaults to 30 days) |

**Cache Entry Format:**

| Cache Key | Value | Metadata | Expiration |
|-----------|-------|----------|------------|
| `apiKeyAuth:{kvVersion}:{key}` | JSON-serialized `ApiKeyInfo` | Current project state UUID | `expirationTtl` or 30 days |

**Important Note on TTL:**

The function correctly handles `expirationTtl = 0` (immediate expiry) using nullish coalescing (`??`) instead of logical OR (`||`). This prevents accidentally caching a rate-limited key for 30 days when it should expire immediately.

**Sources:**
- [gateway/src/auth.ts:62-76]()

---

### `deleteApiKeyCache`

Removes an API key from the KV cache.

**Signature:**
```typescript
async function deleteApiKeyCache(
  apiKey: Pick<ApiKeyInfo, 'key'>,
  options: Pick<GatewayOptions, 'kv' | 'kvVersion'>,
): Promise<void>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `apiKey` | `Pick<ApiKeyInfo, 'key'>` | Object with key property |
| `options` | `Pick<GatewayOptions, 'kv' \| 'kvVersion'>` | KV namespace and version |

**Use Cases:**
- Manual cache invalidation for specific keys
- Administrative operations
- Testing and debugging

**Sources:**
- [gateway/src/auth.ts:78-83]()

---

### `setProjectState` (exported as `changeProjectState`)

Invalidates all cached API keys for a project by updating the project state UUID.

**Signature:**
```typescript
async function changeProjectState(
  project: number,
  options: Pick<GatewayOptions, 'kv' | 'kvVersion'>,
): Promise<void>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `project` | `number` | Project ID |
| `options` | `Pick<GatewayOptions, 'kv' \| 'kvVersion'>` | KV namespace and version |

**Invalidation Mechanism:**

```mermaid
graph TD
    Start["setProjectState(projectId)"] --> GenerateUUID["crypto.randomUUID()<br/>Generate new state UUID"]
    GenerateUUID --> WriteProjState["kv.put(projectState:v:projectId,<br/>uuid, TTL=30days)"]
    WriteProjState --> CacheCheck["apiKeyAuth checks cache"]
    CacheCheck --> GetCachedKey["kv.getWithMetadata()<br/>Returns cached ApiKeyInfo<br/>+ project state metadata"]
    GetCachedKey --> GetCurrentState["kv.get(projectState:v:projectId)<br/>Get current project state"]
    GetCurrentState --> Compare{"cached metadata<br/>== current state?"}
    Compare -->|No| InvalidateCache["Cache miss<br/>Query DB and update cache"]
    Compare -->|Yes| UseCache["Cache hit<br/>Use cached ApiKeyInfo"]
```

**Usage Scenarios:**
- Project configuration changes
- Provider updates for all keys in project
- Security responses (revoke all access)
- Testing (force cache refresh)

**Export Note:**

This function is exported as `setProjectState` (not `changeProjectState`) in [gateway/src/index.ts:26]():
```typescript
export { changeProjectState as setProjectState, ... } from './auth'
```

**Sources:**
- [gateway/src/auth.ts:85-88]()
- [gateway/src/index.ts:26]()
- [gateway/test/auth.spec.ts:74-110]()

---

## API Key Management

### `disableApiKey`

Disables an API key by updating its status in both cache and database.

**Signature:**
```typescript
async function disableApiKey(
  apiKey: ApiKeyInfo,
  options: GatewayOptions,
  reason: string,
  newStatus: 'blocked' | 'limit-exceeded',
  expirationTtl?: number,
): Promise<void>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `apiKey` | `ApiKeyInfo` | API key to disable (mutated in place) |
| `options` | `GatewayOptions` | Gateway configuration |
| `reason` | `string` | Human-readable reason for disabling |
| `newStatus` | `'blocked' \| 'limit-exceeded'` | New key status |
| `expirationTtl` | `number \| undefined` | Optional TTL for temporary disabling |

**Status Types:**

| Status | Description | Typical TTL |
|--------|-------------|-------------|
| `blocked` | Invalid request, temporarily blocked | 300 seconds (5 minutes) |
| `limit-exceeded` | Spending limit exceeded | Calculated based on scope reset time |

**Actions:**

1. **Update In-Memory:** Mutates `apiKey.status` to `newStatus`
2. **Update Cache:** Calls `setApiKeyCache()` with `expirationTtl`
3. **Update Database:** Calls `options.keysDb.disableKey()`

**Expiration TTL Calculation:**

For `limit-exceeded` status, the TTL is calculated by `calculateExpirationTtl()` based on the exceeded scope:

| Exceeded Scope | Expiration Time |
|----------------|-----------------|
| `total` | `undefined` (permanent) |
| `monthly` | End of current month at 23:59:59 |
| `weekly` | End of current week at 23:59:59 |
| `daily` | End of current day at 23:59:59 |

**Sources:**
- [gateway/src/gateway.ts:291-301]()
- [gateway/src/gateway.ts:364-381]()

---

## Internal Helper Functions

### `recordSpend`

Records spending across multiple scopes and disables API key if any limits are exceeded.

**Function:** Internal, called by `gatewayWithLimiter()` via `runAfter()`

**Scope Matrix:**

| Entity Type | Scopes | Interval |
|-------------|--------|----------|
| Key | daily, weekly, monthly, total | day, eow, eom, null |
| User | daily, weekly, monthly | day, eow, eom |
| Project | daily, weekly, monthly | day, eow, eom |

**Processing:**
1. Calculate current scope intervals (day, end-of-week, end-of-month)
2. Build `SpendScope[]` array with all applicable limits
3. Call `options.limitDb.incrementSpend()` atomically
4. If any scopes exceeded, call `disableApiKey()` with calculated TTL

**Sources:**
- [gateway/src/gateway.ts:303-351]()

---

### `blockApiKey`

Temporarily blocks an API key for 5 minutes due to invalid requests.

**Function:** Internal wrapper around `disableApiKey()`

**Parameters:**
- `apiKey: ApiKeyInfo` - API key to block
- `options: GatewayOptions` - Gateway configuration
- `reason: string` - Reason for blocking

**Behavior:**
- Sets status to `'blocked'`
- Sets TTL to 300 seconds (5 minutes)
- Used for malformed requests or provider errors indicating invalid input

**Sources:**
- [gateway/src/gateway.ts:286-289]()

---

### `calculateExpirationTtl`

Calculates TTL in seconds until the next reset period for spending limits.

**Function:** Internal, called by `recordSpend()` when limits are exceeded

**Logic:**

```mermaid
graph TD
    Start["calculateExpirationTtl(exceededScopes)"] --> CheckTotal{"Has 'total' scope?"}
    CheckTotal -->|Yes| ReturnUndef["Return undefined<br/>(permanent)"]
    CheckTotal -->|No| CheckMonthly{"Has 'monthly' scope?"}
    CheckMonthly -->|Yes| EndOfMonth["d = endOfMonth(now)"]
    CheckMonthly -->|No| CheckWeekly{"Has 'weekly' scope?"}
    CheckWeekly -->|Yes| EndOfWeek["d = endOfWeek(now)"]
    CheckWeekly -->|No| CheckDaily{"Has 'daily' scope?"}
    CheckDaily -->|Yes| EndOfDay["d = new Date(now)"]
    CheckDaily -->|No| ThrowError["Throw Error"]
    
    EndOfMonth --> SetTime["d.setHours(23, 59, 59)"]
    EndOfWeek --> SetTime
    EndOfDay --> SetTime
    SetTime --> CalcSeconds["seconds = (d - now) / 1000"]
    CalcSeconds --> ReturnSeconds["Return floor(seconds)"]
```

**Examples:**
- Daily limit exceeded at 10:00 AM → TTL = ~14 hours
- Weekly limit exceeded on Monday → TTL = ~6 days + 14 hours
- Monthly limit exceeded on Jan 15 → TTL = ~16 days + 14 hours
- Total limit exceeded → TTL = undefined (permanently disabled)

**Sources:**
- [gateway/src/gateway.ts:364-381]()

---

### `isRetryableError`

Determines if an HTTP status code should trigger provider failover.

**Function:** Internal, called by `gatewayWithLimiter()`

**Signature:**
```typescript
function isRetryableError(status: number): boolean
```

**Returns:** `true` for status codes: 429 or 500-599

**Retryable Status Codes:**
- `429` - Too Many Requests (rate limited by provider)
- `5xx` - Server errors (500-599)

**Non-Retryable (Return Immediately):**
- `4xx` (except 429) - Client errors (bad request, auth failed, etc.)
- `2xx` - Success
- `3xx` - Redirects

**Sources:**
- [gateway/src/gateway.ts:383-385]()

---

## Usage Example

The following example shows how these functions work together in a typical request flow:

```typescript
// Example from tests
const request = new Request('https://example.com/openai/chat/completions', {
  headers: { Authorization: 'Bearer paig_xxx' }
})

// 1. Entry point
const response = await gatewayFetch(request, new URL(request.url), ctx, options)

// Internal flow:
// 2. gateway() parses route as "openai"
// 3. apiKeyAuth() validates key, checks KV cache, returns ApiKeyInfo
// 4. gatewayWithLimiter() called with ApiKeyInfo
// 5. getProviderProxies() returns [OpenAIProvider]
// 6. OpenAIProvider.dispatch() forwards to OpenAI
// 7. recordSpend() updates spending in background
// 8. otel.send() exports traces in background
```

**Sources:**
- [gateway/test/auth.spec.ts:46-72]()

---

## GatewayOptions Interface

All gateway functions accept a `GatewayOptions` object with the following structure:

**Type Definition:**
```typescript
interface GatewayOptions {
  githubSha: string              // Deployment version identifier
  keysDb: KeysDb                 // Database for API key queries
  limitDb: LimitDb               // Database for spending limits
  rateLimiter?: RateLimiter      // Optional rate limiter (defaults to noopLimiter)
  kv: KVNamespace                // Cloudflare KV for caching
  kvVersion: string              // Cache key version for invalidation
  subFetch: SubFetch             // Fetch function for provider requests
  proxyPrefixLength?: number     // Characters to strip from path
  proxyMiddlewares?: Middleware[] // Custom middleware chain
}
```

**Sources:**
- [gateway/src/index.ts:32-44]()

---

# Page: Database APIs

# Database APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)

</details>



This page provides API reference documentation for the database abstraction layer used by the Pydantic AI Gateway. These APIs provide interfaces for managing API keys and tracking spending limits across the organizational hierarchy.

For information about the D1 database schema and storage strategy, see [Database and Storage](#8). For details on how spending limits are enforced during request processing, see [Rate Limiting and Spending Limits](#4.3).

## Overview

The gateway uses two abstract base classes to interact with persistent storage:

- **`KeysDb`** - Manages API key information and status
- **`LimitDb`** - Tracks spending and enforces limits across projects, users, and keys

Both classes have concrete implementations (`KeysDbD1` and `LimitDbD1`) that use Cloudflare's D1 SQLite database. The abstract base classes allow for alternative storage backends in testing or custom deployments.

**Architecture**

```mermaid
classDiagram
    class KeysDb {
        <<abstract>>
        +getApiKey(key: string) Promise~ApiKeyInfo | null~
        +disableKey(id, reason, newStatus, expirationTtl?) Promise~void~
    }
    
    class KeysDbD1 {
        #db: D1Database
        +constructor(db: D1Database)
        +getDbKeyStatus(keyId: number) Promise~KeyStatus | undefined~
        +disableKey(id, reason, newStatus, expirationTtl?) Promise~void~
    }
    
    class LimitDb {
        <<abstract>>
        +incrementSpend(spendScopes, spend) Promise~ExceededScope[]~
        +updateProjectLimits(projectId, update) Promise~void~
        +updateUserLimits(userId, update) Promise~void~
        +updateKeyLimits(keyId, update) Promise~void~
        +spendStatus(entityType, entityId?) Promise~SpendStatus[]~
    }
    
    class LimitDbD1 {
        -db: D1Database
        +constructor(db: D1Database)
        +incrementSpend(spendScopes, spend) Promise~ExceededScope[]~
        +updateProjectLimits(projectId, update) Promise~void~
        +updateUserLimits(userId, update) Promise~void~
        +updateKeyLimits(keyId, update) Promise~void~
        +spendStatus(entityType, entityId?) Promise~SpendStatus[]~
        #updateSpend(limit, entityType, entityId, scope) D1PreparedStatement
    }
    
    KeysDb <|-- KeysDbD1
    LimitDb <|-- LimitDbD1
```

Sources: [gateway/src/db.ts:3-46](), [gateway/src/db.ts:92-245]()

## KeysDb Interface

The `KeysDb` abstract class provides operations for managing API key authentication and status.

### Abstract Methods

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `getApiKey` | `key: string` | `Promise<ApiKeyInfo \| null>` | Retrieve complete API key information including project, user, and provider access |
| `disableKey` | `id: number, reason: string, newStatus: KeyStatus, expirationTtl?: number` | `Promise<void>` | Set a key's status to disabled, expired, or rate-limited |

### KeysDbD1 Implementation

The `KeysDbD1` class extends `KeysDb` and implements storage using Cloudflare's D1 database.

**Constructor**

```typescript
constructor(db: D1Database)
```

Initializes the D1 implementation with a database handle.

**Additional Methods**

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `getDbKeyStatus` | `keyId: number` | `Promise<KeyStatus \| undefined>` | Check if a key has an active status override in the `keyStatus` table |

**Status Override Behavior**

The `disableKey` method supports two modes:

1. **Temporary Status** - When `expirationTtl` is provided (in seconds), the status override expires automatically
2. **Permanent Status** - When `expirationTtl` is omitted, the status persists indefinitely

The implementation uses SQL `INSERT ... ON CONFLICT DO UPDATE` to upsert status records:

- Temporary: `INSERT INTO keyStatus (id, status, expiresAt) VALUES (?, ?, datetime('now', ? seconds))`
- Permanent: `INSERT INTO keyStatus (id, status) VALUES (?, ?) ... SET expiresAt = null`

Sources: [gateway/src/db.ts:3-46](), [gateway/limits-schema.sql:18-24]()

**Status Check Query**

```mermaid
sequenceDiagram
    participant Client
    participant KeysDbD1
    participant D1 as "D1 Database<br/>(keyStatus table)"
    
    Client->>KeysDbD1: getDbKeyStatus(keyId)
    KeysDbD1->>D1: SELECT status FROM keyStatus<br/>WHERE id = ? AND expiresAt > now()
    D1-->>KeysDbD1: KeyStatus or null
    KeysDbD1-->>Client: KeyStatus | undefined
```

Sources: [gateway/src/db.ts:17-23]()

## LimitDb Interface

The `LimitDb` abstract class provides operations for tracking spending and enforcing limits across the organizational hierarchy (projects, users, keys).

### Abstract Methods

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `incrementSpend` | `spendScopes: SpendScope[], spend: number` | `Promise<ExceededScope[]>` | Atomically increment spending across multiple scopes and return any that exceeded limits |
| `updateProjectLimits` | `projectId: number, update: LimitUpdate` | `Promise<void>` | Update daily, weekly, and monthly spending limits for a project |
| `updateUserLimits` | `userId: number, update: LimitUpdate` | `Promise<void>` | Update daily, weekly, and monthly spending limits for a user |
| `updateKeyLimits` | `keyId: number, update: KeyLimitUpdate` | `Promise<void>` | Update daily, weekly, monthly, and total spending limits for a key |
| `spendStatus` | `entityType: EntityType, entityId?: number` | `Promise<SpendStatus[]>` | Query current spending status for entities |

### LimitDbD1 Implementation

The `LimitDbD1` class extends `LimitDb` and implements storage using Cloudflare's D1 database with the `spend` table.

**Constructor**

```typescript
constructor(db: D1Database)
```

Initializes the D1 implementation with a database handle.

**Spend Increment Flow**

```mermaid
sequenceDiagram
    participant Gateway
    participant LimitDbD1
    participant D1 as "D1 Database<br/>(spend table)"
    
    Gateway->>LimitDbD1: incrementSpend([<br/>  {entityType: 'key', entityId: 42, scope: 'daily', limit: 10},<br/>  {entityType: 'user', entityId: 5, scope: 'weekly', limit: 50}<br/>], spend: 0.05)
    
    LimitDbD1->>D1: INSERT INTO spend VALUES<br/>(3, 42, 1, 19750, 10, 0.05),<br/>(2, 5, 2, 19753, 50, 0.05)<br/>ON CONFLICT UPDATE spend = spend + 0.05<br/>RETURNING entityType, scope, spend > limit
    
    D1-->>LimitDbD1: [{entityType: 3, scope: 1, ex: 0},<br/>{entityType: 2, scope: 2, ex: 1}]
    
    LimitDbD1-->>Gateway: [{entityType: 'key', scope: 'daily'},<br/>{entityType: 'user', scope: 'weekly'}]
```

Sources: [gateway/src/db.ts:113-148]()

**Key Implementation Details**

1. **Batch Upsert** - All spend scopes are updated in a single SQL statement using multiple value tuples
2. **Atomic Limit Check** - The SQL `RETURNING` clause checks `spend > spendingLimit` atomically with the update
3. **Entity Type Encoding** - Entity types are stored as integers (1=project, 2=user, 3=key) for database efficiency
4. **Scope Encoding** - Time scopes are stored as integers (1=daily, 2=weekly, 3=monthly, 4=total)
5. **Interval Encoding** - Time intervals are stored as days since epoch; total scope uses `DISTANT_FUTURE` constant (65536)

Sources: [gateway/src/db.ts:48-56](), [gateway/src/db.ts:82]()

### Limit Update Methods

All three update methods (`updateProjectLimits`, `updateUserLimits`, `updateKeyLimits`) follow the same pattern:

1. Build a batch of `UPDATE` statements for each scope being modified
2. Execute statements together using `db.batch()`
3. `undefined` values are ignored (no change)
4. `null` values remove the limit
5. Numeric values set or update the limit

**Update Statement Pattern**

```sql
UPDATE spend 
SET spendingLimit = ? 
WHERE entityType = ? AND entityId = ? AND scope = ?
```

Sources: [gateway/src/db.ts:150-200](), [gateway/src/db.ts:235-244]()

### Spend Status Query

The `spendStatus` method retrieves current spending information for entities:

**Query with Entity Filter**
```sql
SELECT entityId, scope, scopeInterval, spendingLimit, spend
FROM spend
WHERE entityType = ? AND entityId = ?
```

**Query without Entity Filter**
```sql
SELECT entityId, scope, scopeInterval, spendingLimit, spend
FROM spend
WHERE entityType = ?
```

The returned `SpendStatus` objects include:
- `scopeInterval` - Decoded to a `Date` object (or `null` for total scope)
- `limit` - Current spending limit (or `null` if not set)
- `spend` - Current spend amount

Sources: [gateway/src/db.ts:202-233]()

## Type Definitions

### Entity and Scope Types

```typescript
type EntityType = 'project' | 'user' | 'key'
type Scope = 'daily' | 'weekly' | 'monthly' | 'total'
```

**Encoding Lookups**

| Type | Value | Numeric Code |
|------|-------|--------------|
| `project` | EntityType | 1 |
| `user` | EntityType | 2 |
| `key` | EntityType | 3 |
| `daily` | Scope | 1 |
| `weekly` | Scope | 2 |
| `monthly` | Scope | 3 |
| `total` | Scope | 4 |

These mappings are provided by `entityTypeLookup`, `reverseEntityTypeLookup`, `scopeLookup`, and `reverseScopeLookup` constants.

Sources: [gateway/src/db.ts:48-56]()

### SpendScope Interface

```typescript
interface SpendScope {
  entityType: EntityType
  entityId: number
  scope: Scope
  scopeInterval?: number  // null for total scope
  limit?: number          // undefined means no limit set
}
```

Defines a spending scope for the `incrementSpend` operation. The `scopeInterval` field represents days since epoch for time-bounded scopes (daily, weekly, monthly).

Sources: [gateway/src/db.ts:58-66]()

### ExceededScope Interface

```typescript
interface ExceededScope {
  entityType: EntityType
  scope: Scope
}
```

Returned by `incrementSpend` to indicate which entity type and scope combination exceeded its spending limit.

Sources: [gateway/src/db.ts:68-71]()

### LimitUpdate Interfaces

```typescript
interface LimitUpdate {
  daily?: number | null
  weekly?: number | null
  monthly?: number | null
}

type KeyLimitUpdate = LimitUpdate & { 
  total?: number | null 
}
```

Used to update spending limits:
- `undefined` - Do not change the limit
- `null` - Remove the limit
- `number` - Set or update to this value

`KeyLimitUpdate` extends `LimitUpdate` with a `total` field, since only keys have total spending limits.

Sources: [gateway/src/db.ts:73-80]()

### SpendStatus Interface

```typescript
interface SpendStatus {
  entityId: number
  scope: Scope
  scopeInterval: { date: Date; raw: number } | null
  limit: number | null
  spend: number
}
```

Returned by `spendStatus` to provide current spending information:
- `scopeInterval` - The time interval (or null for total scope), includes both decoded `Date` and raw integer
- `limit` - Current spending limit (or null if not set)
- `spend` - Current spend amount

Sources: [gateway/src/db.ts:84-90]()

## Utility Functions

### currentScopeIntervals()

```typescript
function currentScopeIntervals(): ScopeIntervals
```

Returns the current time intervals for tracking spending:

```typescript
interface ScopeIntervals {
  day: number   // Today at 00:00 UTC
  eow: number   // End of current week (Sunday)
  eom: number   // End of current month
}
```

All values are represented as days since Unix epoch (1970-01-01).

**Usage Example**

When a request increments spending, this function determines which interval records to update:

```typescript
const { day, eow, eom } = currentScopeIntervals()
// Creates SpendScope entries with:
// - scopeInterval = day for daily scopes
// - scopeInterval = eow for weekly scopes  
// - scopeInterval = eom for monthly scopes
```

Sources: [gateway/src/db.ts:254-259]()

### Date Conversion Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `dateAsInt` | `(date: Date) => number` | Convert Date to days since epoch |
| `intAsDate` | `(days: number) => Date` | Convert days since epoch to Date |
| `endOfWeek` | `(date: Date) => Date` | Get the next Sunday (00:00 UTC) |
| `endOfMonth` | `(date: Date) => Date` | Get last day of current month (00:00 UTC) |

**Date Encoding**

The gateway stores dates as integers representing days since Unix epoch:

```typescript
const MS_PER_DAY = 24 * 60 * 60 * 1000

function dateAsInt(date: Date): number {
  return Math.floor(date.getTime() / MS_PER_DAY)
}

function intAsDate(days: number): Date {
  return new Date(days * MS_PER_DAY)
}
```

**Week Calculation**

Weeks run from Monday to Sunday. The `endOfWeek` function returns the upcoming or current Sunday:

- If today is Sunday → return today at 00:00 UTC
- Otherwise → return next Sunday at 00:00 UTC

**Month Calculation**

The `endOfMonth` function uses JavaScript's Date API trick: setting day-of-month to 0 rolls back to the last day of the previous month:

```typescript
d.setUTCMonth(d.getUTCMonth() + 1, 0)  // Next month, day 0 = last day of current month
```

Sources: [gateway/src/db.ts:261-291]()

## Database Schema Reference

### spend Table

```sql
CREATE TABLE spend (
  entityType INTEGER CHECK(entityType IN (1, 2, 3)) NOT NULL,
  entityId INTEGER NOT NULL,
  scope INTEGER CHECK(scope IN (1, 2, 3, 4)) NOT NULL,
  scopeInterval INTEGER NOT NULL,
  spendingLimit REAL,
  spend REAL NOT NULL,
  PRIMARY KEY (entityType, entityId, scope, scopeInterval)
);
CREATE INDEX idxSpendScopeInterval ON spend (scopeInterval);
```

**Columns**

| Column | Type | Description |
|--------|------|-------------|
| `entityType` | INTEGER | 1=project, 2=user, 3=key |
| `entityId` | INTEGER | ID of the project, user, or key |
| `scope` | INTEGER | 1=daily, 2=weekly, 3=monthly, 4=total |
| `scopeInterval` | INTEGER | Days since epoch; 65536 for total scope |
| `spendingLimit` | REAL | Spending limit in USD (null if no limit) |
| `spend` | REAL | Current spend in USD |

**Primary Key**: `(entityType, entityId, scope, scopeInterval)` ensures each entity has at most one record per scope/interval combination.

**Index**: `idxSpendScopeInterval` optimizes cleanup queries that remove expired intervals.

Sources: [gateway/limits-schema.sql:1-16]()

### keyStatus Table

```sql
CREATE TABLE keyStatus (
  id INTEGER NOT NULL PRIMARY KEY,
  status TEXT NOT NULL,
  expiresAt TIMESTAMP
);
CREATE INDEX idxKeyStatusExpiresAt ON keyStatus (expiresAt);
```

**Columns**

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | API key ID (matches key from configuration) |
| `status` | TEXT | Override status (e.g., 'disabled', 'rate-limited') |
| `expiresAt` | TIMESTAMP | Expiration time (null for permanent) |

**Primary Key**: `id` ensures each key has at most one status override.

**Index**: `idxKeyStatusExpiresAt` optimizes queries that filter out expired status records.

Sources: [gateway/limits-schema.sql:18-24]()

## Database API Usage Example

```mermaid
sequenceDiagram
    participant Gateway as "Gateway Request"
    participant KeysDbD1
    participant LimitDbD1
    participant D1 as "D1 Database"
    
    Note over Gateway: Request arrives with API key
    
    Gateway->>KeysDbD1: getApiKey("paig_...")
    KeysDbD1->>D1: Query keyStatus + config
    D1-->>KeysDbD1: ApiKeyInfo with limits
    KeysDbD1-->>Gateway: ApiKeyInfo
    
    Note over Gateway: Calculate request cost: $0.05
    
    Gateway->>LimitDbD1: incrementSpend([<br/>  key daily scope,<br/>  user weekly scope,<br/>  project monthly scope<br/>], 0.05)
    
    LimitDbD1->>D1: INSERT ... ON CONFLICT<br/>UPDATE spend, RETURNING exceeded
    D1-->>LimitDbD1: [user weekly scope exceeded]
    
    LimitDbD1-->>Gateway: [{entityType: 'user', scope: 'weekly'}]
    
    Note over Gateway: User exceeded weekly limit
    
    Gateway->>KeysDbD1: disableKey(keyId, "weekly limit",<br/>"rate-limited", 3600)
    KeysDbD1->>D1: INSERT INTO keyStatus<br/>expires in 1 hour
    D1-->>KeysDbD1: ✓
    KeysDbD1-->>Gateway: ✓
    
    Gateway-->>Gateway: Return 429 rate limit error
```

Sources: [gateway/src/db.ts:3-291](), [gateway/limits-schema.sql:1-24]()