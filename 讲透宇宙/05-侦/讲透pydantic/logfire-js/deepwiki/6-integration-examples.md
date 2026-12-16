<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 6 Integration Examples · fetched 2026-11-25 -->

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cf-producer-worker/CHANGELOG.md](examples/cf-producer-worker/CHANGELOG.md)
- [examples/cf-producer-worker/package.json](examples/cf-producer-worker/package.json)
- [examples/cf-tail-worker/CHANGELOG.md](examples/cf-tail-worker/CHANGELOG.md)
- [examples/cf-tail-worker/package.json](examples/cf-tail-worker/package.json)
- [examples/cf-worker/CHANGELOG.md](examples/cf-worker/CHANGELOG.md)
- [examples/cf-worker/package.json](examples/cf-worker/package.json)
- [examples/express/package.json](examples/express/package.json)
- [examples/nextjs-client-side-instrumentation/CHANGELOG.md](examples/nextjs-client-side-instrumentation/CHANGELOG.md)
- [examples/nextjs-client-side-instrumentation/package.json](examples/nextjs-client-side-instrumentation/package.json)
- [examples/node/package.json](examples/node/package.json)

</details>



This page provides an overview of integration patterns for Logfire across different JavaScript environments and frameworks. The Logfire JavaScript SDK supports a wide range of platforms, each with environment-specific configuration and initialization strategies.

For detailed setup instructions for specific platforms, see:
- [Node.js Applications](#6.1) — Details on Express and Node instrumentation using `logfire.configure()` and `instrumentation.ts`.
- [Browser Applications](#6.2) — Details on browser-specific SDK usage, including document load and user interaction tracking.
- [Cloudflare Workers](#6.3) — Details on edge integration using `instrument()` and the `nodejs_compat` flag.
- [Next.js Applications](#6.4) — Details on using `@vercel/otel` for server-side tracing and client-side patterns.
- [Deno Applications](#6.5) — Details on native Deno OpenTelemetry support using `--unstable-otel`.
- [Vercel AI SDK](#6.6) — Details on capturing AI-specific spans (LLM calls) in Logfire.

For configuration options and API methods, see [Configuration and Setup](#4) and [API Reference](#5).

## Integration Strategy Overview

The Logfire JavaScript SDK provides three distinct integration approaches based on the target environment:

1. **Direct SDK Integration**: Use the environment-specific SDK package (`logfire`, `@pydantic/logfire-browser`, `@pydantic/logfire-cf-workers`) for full control over instrumentation.
2. **OTLP Environment Variables**: Leverage existing OpenTelemetry infrastructure by configuring OTLP endpoints and headers (common in Deno and Next.js).
3. **Wrapper-based Instrumentation**: Use request/handler wrappers that inject tracing context per-request (standard for Cloudflare Workers).

### Runtime Decision Tree

```mermaid
graph TD
    subgraph "Integration Decision Tree"
        Start["Select Integration Approach"]
        
        EnvCheck{"Runtime Environment?"}
        Start --> EnvCheck
        
        EnvCheck -->|"Node.js Server"| NodeApproach{"Use Existing<br/>OTEL Setup?"}
        EnvCheck -->|"Browser/SPA"| BrowserSDK["@pydantic/logfire-browser"]
        EnvCheck -->|"Cloudflare Workers"| CFWorker["@pydantic/logfire-cf-workers"]
        EnvCheck -->|"Next.js/Vercel"| NextJS["Vercel OTEL + Env Vars"]
        EnvCheck -->|"Deno"| DenoOTEL["Built-in OTEL + Env Vars"]
        
        NodeApproach -->|"No"| NodeSDK["logfire package"]
        NodeApproach -->|"Yes"| NodeOTEL["OTLP Env Vars"]
        
        NodeSDK --> ConfigureCall["logfire.configure()"]
        BrowserSDK --> ConfigureCall
        CFWorker --> InstrumentCall["instrument(handler)"]
        NextJS --> EnvVars["OTEL_EXPORTER_OTLP_*"]
        DenoOTEL --> EnvVars
        NodeOTEL --> EnvVars
        
        ConfigureCall --> AutoInst["Auto-Instrumentation<br/>Available"]
        InstrumentCall --> RequestWrap["Per-Request<br/>Context"]
        EnvVars --> ExistingSetup["Use Existing<br/>OTEL Providers"]
    end
```

Sources: [examples/express/package.json:25-30](), [examples/cf-worker/package.json:17-18](), [examples/nextjs-client-side-instrumentation/package.json:21-23]()

## Integration Patterns Comparison

The following table summarizes the key characteristics of each integration pattern:

| Environment | Package | Configuration Method | Token Source | Auto-Instrumentation |
|-------------|---------|---------------------|--------------|---------------------|
| Node.js Script | `logfire` | `logfire.configure()` | `LOGFIRE_TOKEN` env var | ✓ (opt-in) |
| Express Server | `logfire` | `logfire.configure()` via `--import` | `LOGFIRE_TOKEN` env var | ✓ (HTTP, DB) |
| Browser/SPA | `@pydantic/logfire-browser` | `logfire.configure()` | `traceUrl` parameter | ✓ (Load, Click) |
| Cloudflare Workers | `@pydantic/logfire-cf-workers` | `instrument(handler)` | `env.LOGFIRE_TOKEN` secret | ✓ (Fetch/D1/KV) |
| Next.js/Vercel | `@vercel/otel` | Environment variables | `OTEL_EXPORTER_OTLP_HEADERS` | ✓ (Vercel native) |
| Deno | Native OTEL | Environment variables | `OTEL_EXPORTER_OTLP_HEADERS` | ✓ (Deno native) |

Sources: [examples/express/package.json:8-25](), [examples/node/package.json:8-25](), [examples/cf-worker/package.json:17-18](), [examples/nextjs-client-side-instrumentation/package.json:21-22]()

## Service Metadata Configuration

All integrations require service metadata to identify the application in the Logfire platform.

| Property | Type | Purpose |
|----------|------|---------|
| `serviceName` | `string` | Identifies the application/service |
| `serviceVersion` | `string` | Tracks deployment versions |
| `environment` | `string` | Differentiates dev/staging/prod |

**Node.js Example:**
```typescript
logfire.configure({
  serviceName: 'my-express-app',
  serviceVersion: '1.2.3',
  environment: 'production'
})
```

Sources: [examples/node/package.json:23-25](), [examples/express/package.json:25]()

## Authentication and Token Management

Token handling varies by environment based on security model and deployment patterns:

```mermaid
graph TB
    subgraph "Token Sources by Environment"
        NodeToken["Node.js: LOGFIRE_TOKEN<br/>env var or config object"]
        BrowserToken["Browser: Embedded in traceUrl<br/>(public endpoint)"]
        CFToken["CF Workers: env.LOGFIRE_TOKEN<br/>(platform secret)"]
        VercelToken["Next.js/Vercel:<br/>OTEL_EXPORTER_OTLP_HEADERS"]
    end
    
    subgraph "Token Resolution Flow"
        ResolveToken["resolveBaseUrl()"]
        ExtractRegion["Extract region from token"]
        MapEndpoint["Map to regional endpoint"]
    end
    
    subgraph "Regional Endpoints"
        USEndpoint["us: logfire-api.pydantic.dev"]
        EUEndpoint["eu: eu.logfire-api.pydantic.dev"]
    end
    
    NodeToken --> ResolveToken
    CFToken --> ResolveToken
    
    ResolveToken --> ExtractRegion
    ExtractRegion --> MapEndpoint
    MapEndpoint --> USEndpoint
    MapEndpoint --> EUEndpoint
```

Sources: [examples/cf-producer-worker/package.json:17-18](), [examples/node/package.json:23-25]()

## Instrumentation Initialization Patterns

### Pattern 1: Programmatic Configuration (Node.js, Browser)

The `configure()` function initializes the SDK. In Node.js, this should be done in a dedicated file (e.g., `instrumentation.ts`) and loaded using the `--import` or `--require` flag to ensure instrumentation is active before the application code runs.

Sources: [examples/express/package.json:8-8]()

### Pattern 2: Wrapper-based Instrumentation (Cloudflare Workers)

The `@pydantic/logfire-cf-workers` package uses an `instrument()` function that wraps the worker's exported handler. This handles the request/response lifecycle and ensures spans are exported before the worker terminates.

Sources: [examples/cf-worker/package.json:17-18]()

### Pattern 3: Vercel AI SDK Integration

Logfire can capture spans from the Vercel AI SDK by passing `experimental_telemetry` options to AI functions. This allows for deep visibility into LLM prompts, completions, and tool usage within a Logfire trace.

For details, see [Vercel AI SDK](#6.6).

## Data Export Mechanisms

Each environment uses different export strategies based on runtime capabilities:

| Environment | Export Mechanism | Protocol |
|-------------|------------------|----------|
| Node.js | Batch processor with OTLP exporter | OTLP/HTTP |
| Browser | HTTP exporter (web variant) | OTLP/HTTP |
| CF Workers | In-process export or Tail Worker | OTLP/HTTP or Tail Events |

**Tail Worker Export**: Cloudflare Workers can use a secondary "Tail Worker" to export traces asynchronously, reducing the latency impact on the primary request.

Sources: [examples/cf-tail-worker/package.json:17](), [examples/cf-producer-worker/package.json:17-18]()

## Environment-Specific Considerations

### Node.js Specific
- **Import timing**: Instrumentation must load before application code [examples/express/package.json:8-8]().
- **Auto-instrumentation**: Requires `@opentelemetry/auto-instrumentations-node` [examples/express/package.json:16-16]().

### Browser Specific
- **Public endpoints**: Tokens are typically embedded in the ingestion URL.
- **Resource attributes**: Automatically captures browser-specific metadata like User-Agent and URL.

### Cloudflare Workers Specific
- **Compatibility**: Requires `nodejs_compat` flag in `wrangler.toml`.
- **Secret management**: Use `env.LOGFIRE_TOKEN` to securely provide the API token.

### Next.js/Vercel Specific
- **Dual environment**: Requires server-side setup via `@vercel/otel` and client-side setup via `@pydantic/logfire-browser` [examples/nextjs-client-side-instrumentation/package.json:21-22]().

Sources: [examples/express/package.json:8-16](), [examples/cf-worker/package.json:17-18](), [examples/nextjs-client-side-instrumentation/package.json:21-22]()

---

