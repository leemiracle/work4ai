<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 7 Observability · fetched 2026-11-25 -->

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

