<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 2 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/CHANGELOG.md](packages/logfire-api/CHANGELOG.md)
- [packages/logfire-api/package.json](packages/logfire-api/package.json)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-browser/CHANGELOG.md](packages/logfire-browser/CHANGELOG.md)
- [packages/logfire-browser/package.json](packages/logfire-browser/package.json)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)

</details>



This document describes the high-level architecture of the logfire-js SDK, including its package structure, OpenTelemetry integration layer, data processing pipeline, and platform-specific implementations.

## Overview

The logfire-js SDK is structured as a multi-package monorepo that provides observability capabilities across different JavaScript runtimes. The architecture follows a layered design where a runtime-agnostic core API is extended by platform-specific SDKs, all built on top of the OpenTelemetry ecosystem.

The SDK transforms logging calls and span operations into OpenTelemetry traces, processes them through security and formatting layers, and exports them to the Logfire backend via the OTLP/HTTP protocol.

**Sources:** [packages/logfire-api/package.json:2-13](), [packages/logfire-node/src/logfireConfig.ts:18-27]()

## Package Structure and Dependencies

The monorepo consists of several primary packages organized in a clear dependency hierarchy. The core logic resides in `logfire`, which is consumed by runtime-specific packages.

### Monorepo Dependency Graph

Title: Logfire JS Monorepo Dependency Hierarchy
```mermaid
graph TB
    subgraph "Platform SDKs"
        LogfireNode["@pydantic/logfire-node<br/>Node.js SDK"]
        LogfireBrowser["@pydantic/logfire-browser<br/>Browser SDK"]
        LogfireCF["@pydantic/logfire-cf-workers<br/>Cloudflare Workers SDK"]
    end
    
    subgraph "Core Layer"
        LogfireCore["logfire<br/>Core API Package"]
    end
    
    subgraph "OpenTelemetry Dependencies"
        OTelAPI["@opentelemetry/api"]
        OTelSDKNode["@opentelemetry/sdk-node"]
        OTelSDKWeb["@opentelemetry/sdk-trace-web"]
        OTelSDKBase["@opentelemetry/sdk-trace-base"]
        OTelCF["@pydantic/otel-cf-workers"]
    end
    
    LogfireNode --> LogfireCore
    LogfireBrowser --> LogfireCore
    LogfireCF --> LogfireCore
    
    LogfireCore --> OTelAPI
    LogfireCore --> OTelSDKBase
    
    LogfireNode --> OTelSDKNode
    LogfireBrowser --> OTelSDKWeb
    LogfireCF --> OTelCF
    
    style LogfireCore stroke-width:3px
```

The `logfire` package (formerly `@pydantic/logfire-api`) provides the runtime-agnostic core functionality. Platform SDKs declare `logfire` as a direct dependency and extend it with platform-specific capabilities.

**Sources:** [packages/logfire-browser/package.json:55-62](), [packages/logfire-api/package.json:119-124](), [packages/logfire-browser/CHANGELOG.md:171-172]()

## Core Design Principles

### Runtime-Agnostic Core (`logfire`)

The `logfire` core package is designed to work in any JavaScript runtime environment. It provides:

| Component | Responsibility |
|-----------|---------------|
| **Logging Methods** | `trace()`, `debug()`, `info()`, `notice()`, `warning()`, `error()`, `fatal()` convenience functions. [packages/logfire-api/src/index.ts:33-58]() |
| **Span Management** | `span()`, `startSpan()`, and `startPendingSpan()` for creating and managing OpenTelemetry spans. [packages/logfire-api/src/index.ts:49-51]() |
| **Attribute Processing** | Scrubbing via `LogfireAttributeScrubber` and serialization via `serializeAttributes`. [packages/logfire-api/src/index.ts:12-30]() |
| **Sampling** | Two-layer sampling system: Head sampling (probabilistic) and Tail sampling (callback-based). [packages/logfire-api/src/index.ts:33-34]() |
| **Evals Framework** | Offline and online evaluations via `logfire/evals`. [packages/logfire-api/package.json:51-60]() |

### Platform-Specific Extension

Each platform SDK extends the core by:
1. **Initialization:** Setting up the appropriate OpenTelemetry `TracerProvider` (e.g., `WebTracerProvider` for browsers). [packages/logfire-browser/src/index.ts:8-14]()
2. **Instrumentation:** Registering platform-specific auto-instrumentations. [packages/logfire-browser/src/index.ts:108-109]()
3. **Resource Attributes:** Adding platform-specific resource attributes like browser language or service name. [packages/logfire-browser/src/index.ts:200-206]()

**Sources:** [packages/logfire-browser/src/index.ts:178-208](), [packages/logfire-node/src/logfireConfig.ts:53-176]()

## OpenTelemetry Integration Architecture

The SDK wraps OpenTelemetry primitives to provide a simpler API while maintaining full compatibility with the OTel ecosystem.

Title: Data Flow from Application to Logfire Backend
```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code<br/>logfire.info(), logfire.span()"]
    end
    
    subgraph "Logfire API Layer (logfire)"
        LoggingMethods["Logging Methods<br/>info, debug, error, etc."]
        SpanMethods["Span Methods<br/>span, startSpan"]
        ErrorReporting["reportError"]
    end
    
    subgraph "Processing Layer"
        AttributeScrubber["LogfireAttributeScrubber<br/>Sensitive data removal"]
        AttributeSerializer["serializeAttributes<br/>Type conversion"]
        PendingProcessor["PendingSpanProcessor<br/>Placeholder spans"]
    end
    
    subgraph "OpenTelemetry Primitives"
        Tracer["OTel Tracer"]
        Context["Context Manager<br/>AsyncLocalStorage/Stack"]
        TailSampler["TailSamplingProcessor<br/>Buffering and filtering"]
    end
    
    subgraph "Export Layer"
        OTLPExporter["OTLPTraceExporter<br/>HTTP/Protobuf"]
        LogProcessor["logfireLogRecordProcessor<br/>Node-only logs"]
    end
    
    AppCode --> LoggingMethods
    AppCode --> SpanMethods
    AppCode --> ErrorReporting
    
    LoggingMethods --> AttributeScrubber
    SpanMethods --> AttributeScrubber
    ErrorReporting --> AttributeScrubber
    
    AttributeScrubber --> AttributeSerializer
    AttributeSerializer --> Tracer
    
    Tracer --> Context
    Tracer --> PendingProcessor
    Context --> TailSampler
    
    TailSampler --> OTLPExporter
    LogProcessor --> OTLPExporter
    
    OTLPExporter --> Backend["Logfire Backend<br/>v1/traces, v1/metrics"]
```

### Context and Sampling

- **Context Management:** Node.js uses `AsyncLocalStorageContextManager` [packages/logfire-node/src/sdk.ts:6](), while Browser uses `StackContextManager` [packages/logfire-browser/src/index.ts:11]().
- **Tail Sampling:** The `TailSamplingProcessor` buffers spans in memory until a decision is made (e.g., an error occurs or the root span ends). [packages/logfire-api/src/index.ts:34](), [packages/logfire-browser/src/index.ts:121-125]()
- **Pending Spans:** The `PendingSpanProcessor` emits placeholder spans for long-running operations so they appear in the UI before completion. [packages/logfire-api/src/index.ts:31](), [packages/logfire-node/src/sdk.ts:25]()

**Sources:** [packages/logfire-api/src/index.ts:31-34](), [packages/logfire-browser/src/index.ts:1-14](), [packages/logfire-node/src/sdk.ts:1-25]()

## Data Processing Pipeline

When application code calls a Logfire method, data flows through several internal entities.

Title: Internal Entity Sequence for logfire.info()
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "logfire.info()"
    participant Scrubber as "LogfireAttributeScrubber"
    participant Serializer as "serializeAttributes"
    participant OTel as "@opentelemetry/api"
    participant Pending as "PendingSpanProcessor"
    participant Exporter as "OTLPTraceExporter"
    
    App->>API: logfire.info("User {id} login", {id: 1})
    API->>Scrubber: Filter sensitive attributes
    Scrubber->>Serializer: Prepare for OTel
    Serializer->>OTel: startSpan(name, attributes)
    OTel->>Pending: onStart(span)
    Note over Pending: Export "pending" placeholder
    OTel->>OTel: end()
    OTel->>Exporter: export(batch)
```

### Attribute Scrubbing and Serialization

- **Scrubbing:** `LogfireAttributeScrubber` removes sensitive data based on configurable patterns. [packages/logfire-api/src/index.ts:12]()
- **Serialization:** `serializeAttributes` handles complex types like `BigInt`, `Date`, and `Error`. It also adds `json_schema` metadata for rich UI rendering. [packages/logfire-api/src/index.ts:30](), [packages/logfire-browser/CHANGELOG.md:45]()
- **Fingerprinting:** Node.js defaults `errorFingerprinting: true` to group similar errors, while Browser defaults to `false` due to minification. [packages/logfire-browser/CHANGELOG.md:139-145]()

**Sources:** [packages/logfire-api/src/index.ts:12-30](), [packages/logfire-browser/src/index.ts:95-104](), [packages/logfire-node/src/logfireConfig.ts:98-102]()

## Platform-Specific Implementations

### Node.js (`@pydantic/logfire-node`)
- **Initialization:** Uses `NodeSDK` from `@opentelemetry/sdk-node`. [packages/logfire-node/src/sdk.ts:10]()
- **Credentials:** Supports local project credentials in `.logfire/logfire_credentials.json` via the `npx logfire` CLI. [packages/logfire-node/src/logfireConfig.ts:13](), [packages/logfire-node/src/logfireConfig.ts:88-91]()
- **Lifecycle:** Manages process listeners for `SIGTERM` and `beforeExit` to ensure telemetry is flushed. [packages/logfire-node/src/sdk.ts:50-55](), [packages/logfire-node/src/sdk.ts:187-208]()

### Browser (`@pydantic/logfire-browser`)
- **Instrumentation:** Includes auto-instrumentation for `fetch` and user interactions. [packages/logfire-browser/src/index.ts:106-108]()
- **Resource Attributes:** Captures `browser.language`, `browser.platform`, and `user_agent.original`. [packages/logfire-browser/src/index.ts:21-30](), [packages/logfire-browser/src/index.ts:200-205]()
- **Export:** Uses `OTLPTraceExporter` configured with a `traceUrl` proxy. [packages/logfire-browser/src/index.ts:3](), [packages/logfire-browser/src/index.ts:162]()

### Cloudflare Workers (`@pydantic/logfire-cf-workers`)
- **Modes:** Supports "In-Process" (direct export) and "Tail Worker" (async export via `exportTailEventsToLogfire`). [packages/logfire-browser/CHANGELOG.md:105-107]()
- **Runtime:** Built on `@pydantic/otel-cf-workers` to handle the specific constraints of the V8 isolate environment. [packages/logfire-browser/package.json:105-107]()

**Sources:** [packages/logfire-node/src/sdk.ts:1-208](), [packages/logfire-browser/src/index.ts:1-208](), [packages/logfire-node/src/logfireConfig.ts:1-181]()

---

