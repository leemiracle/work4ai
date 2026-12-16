<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 1 Overview · fetched 2026-11-25 -->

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

