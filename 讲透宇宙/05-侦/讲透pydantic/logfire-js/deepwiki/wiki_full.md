# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [examples/browser/package.json](examples/browser/package.json)
- [examples/nextjs-bun/package.json](examples/nextjs-bun/package.json)
- [examples/nextjs/package.json](examples/nextjs/package.json)
- [package.json](package.json)
- [packages/logfire-api/README.md](packages/logfire-api/README.md)
- [packages/logfire-browser/src/index.test.ts](packages/logfire-browser/src/index.test.ts)
- [packages/logfire-node/README.md](packages/logfire-node/README.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

The `logfire-js` repository contains the JavaScript/TypeScript SDK for Pydantic Logfire, an observability platform built on OpenTelemetry [README.md:1-13](). This repository provides runtime-agnostic logging and tracing capabilities for JavaScript applications across Node.js, browsers, Cloudflare Workers, and other JavaScript runtimes [docs/index.md:6-10](). The SDK wraps OpenTelemetry primitives with a developer-friendly API that includes automatic message formatting, sensitive data scrubbing, and platform-specific optimizations [README.md:9-10]().

This overview provides a high-level introduction to the repository structure, available packages, and core concepts.

**Sources:** [README.md:1-13](), [docs/index.md:6-10]()

## Repository Organization

The `logfire-js` repository is structured as a monorepo using `pnpm` workspaces [package.json:35-36](). It contains multiple publishable packages and integration examples [pnpm-workspace.yaml:1-3]().

### Monorepo Structure

```mermaid
graph TB
    subgraph "Packages Directory [/packages]"
        CoreAPI["logfire<br/>(Core API)"]
        NodeSDK["@pydantic/logfire-node<br/>(Node.js SDK)"]
        BrowserSDK["@pydantic/logfire-browser<br/>(Browser SDK)"]
        CFWorkersSDK["@pydantic/logfire-cf-workers<br/>(Cloudflare Workers SDK)"]
    end
    
    subgraph "Examples Directory [/examples]"
        ExpressExample["examples/express"]
        BrowserExample["examples/browser"]
        NextJSExample["examples/nextjs"]
        CFWorkerExample["examples/cf-worker"]
        CFTailExample["examples/cf-tail-worker"]
    end
    
    subgraph "Build Configuration"
        RootPackage["package.json<br/>(workspaces)"]
        Changesets[".changeset/<br/>(version management)"]
        VitePlus["vite-plus<br/>(build tooling)"]
    end
    
    NodeSDK --> CoreAPI
    BrowserSDK --> CoreAPI
    CFWorkersSDK --> CoreAPI
    
    ExpressExample -.-> NodeSDK
    BrowserExample -.-> BrowserSDK
    NextJSExample -.-> CoreAPI
    CFWorkerExample -.-> CFWorkersSDK
    CFTailExample -.-> CFWorkersSDK
    
    RootPackage --> CoreAPI
    RootPackage --> NodeSDK
    RootPackage --> BrowserSDK
    RootPackage --> CFWorkersSDK
```

The monorepo organization is defined in `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-3](). Build and development tasks are managed via `vite-plus` and `vp` commands [package.json:6-17]().

**Sources:** [package.json:1-36](), [pnpm-workspace.yaml:1-3]()

## Core Packages

The repository publishes four primary npm packages that form the Logfire JavaScript SDK ecosystem [docs/index.md:12-18]():

### Package Comparison

| Package | Purpose | Implementation Details |
|---------|---------|------------------------|
| `logfire` | Core API | Runtime-agnostic manual tracing API (spans, logs, levels, evaluations) [docs/index.md:14](). |
| `@pydantic/logfire-node` | Node.js SDK | Integrates `opentelemetry/sdk-node` and automatic instrumentation for Node.js environments [docs/index.md:15](). |
| `@pydantic/logfire-browser` | Browser SDK | Configures `opentelemetry/sdk-trace-web` for client-side tracing [docs/index.md:16](). |
| `@pydantic/logfire-cf-workers` | Cloudflare SDK | Specialized instrumentation for Cloudflare Workers edge runtime [docs/index.md:17](). |

### Dependency Hierarchy

The SDK is built as a layered system where platform-specific packages depend on the core `logfire` API.

```mermaid
graph LR
    subgraph "Logfire Packages"
        logfire["logfire<br/>(packages/logfire-api)"]
        node["@pydantic/logfire-node"]
        browser["@pydantic/logfire-browser"]
        cfworkers["@pydantic/logfire-cf-workers"]
    end
    
    subgraph "External OTel Dependencies"
        otelapi["@opentelemetry/api"]
        otelnode["@opentelemetry/sdk-node"]
        otelweb["@opentelemetry/sdk-trace-web"]
    end
    
    node --> logfire
    browser --> logfire
    cfworkers --> logfire
    
    logfire --> otelapi
    node --> otelnode
    browser --> otelweb
```

**Sources:** [docs/index.md:12-18](), [packages/logfire-node/README.md:1-19](), [packages/logfire-api/README.md:1-5]()

## Platform Support Matrix

The SDK provides tailored integration patterns for different JavaScript runtime environments [docs/index.md:19-27]():

### Initialization Patterns

*   **Node.js**: Uses `logfire.configure()` to set up the OpenTelemetry Node SDK, supporting `resourceAttributes`, `minLevel` filtering, and automatic process hooks for graceful shutdown [packages/logfire-node/README.md:39-201]().
*   **Browser**: Configured via `@pydantic/logfire-browser`, adding browser-specific resource attributes like `browser.language` and `browser.user_agent` [packages/logfire-browser/src/index.test.ts:195-212]().
*   **Cloudflare Workers**: Uses an `instrument()` wrapper around the worker handler to manage the trace lifecycle in the edge runtime [README.md:104-118]().
*   **Next.js**: Integrates with `@vercel/otel` for server-side tracing while providing a `logfire` package for manual span creation [README.md:144-185]().

**Sources:** [README.md:144-185](), [packages/logfire-node/README.md:39-201](), [packages/logfire-browser/src/index.test.ts:195-212]()

## Core API Surface

The `logfire` package provides the primary interface for manual instrumentation.

### Logging and Spans

The API includes high-level methods for various observability signals:
*   **Logging**: Level-based functions (`info`, `warn`, `error`, etc.) [packages/logfire-node/README.md:45-54]().
*   **Spans**: `span()` for callback-based tracing and `startSpan()` for manual lifecycle management [packages/logfire-api/README.md:21-25]().
*   **Function Instrumentation**: `instrument()` to wrap sync or async functions without changing their bodies [packages/logfire-api/README.md:32-52]().
*   **Scoped Clients**: `withTags()` and `withSettings()` to create clients with stable default attributes [packages/logfire-api/README.md:7-30]().

### Data Flow Pipeline

```mermaid
graph LR
    UserCode["User Code<br/>logfire.info()"] --> API["logfire API<br/>(packages/logfire-api)"]
    API --> Formatting["Message Formatting<br/>{placeholder} extraction"]
    Formatting --> Serialization["Attribute Serialization<br/>JSON & Schema Metadata"]
    Serialization --> OTel["OpenTelemetry SDK<br/>(Node/Browser/CF)"]
    OTel --> Exporter["OTLP Exporter"]
    Exporter --> Backend["Logfire Backend"]
```

**Sources:** [packages/logfire-api/README.md:7-72](), [packages/logfire-node/README.md:45-54]()

## Key Technical Features

### Message Template Formatting
The SDK extracts attributes from message template strings using `{placeholder}` syntax. This allows the Logfire backend to store structured data while displaying human-readable logs [packages/logfire-api/README.md:17-19]().

### Attribute Serialization
Object and array attributes are serialized as JSON strings. The SDK adds `logfire.json_schema` metadata to allow the backend to render these as structured values [packages/logfire-api/README.md:98-121]().

### Scoping and Context
The SDK supports scoped clients via `withTags()`, allowing developers to attach persistent metadata to all telemetry emitted within a specific module or logical flow [packages/logfire-api/README.md:7-30]().

### Error Reporting
A dedicated `reportError()` function captures `unknown` error types (standard in modern TypeScript catch blocks), recording stack traces and error messages using OpenTelemetry semantic conventions [packages/logfire-api/README.md:122-138]().

**Sources:** [packages/logfire-api/README.md:7-138]()

## Build and Release Process

The monorepo uses `vite-plus` for building and `changesets` for versioning [package.json:6-24]().

*   **Build**: Triggered via `pnpm run build`, which executes `vp run build` across all packages [package.json:8]().
*   **Testing**: Uses `vitest` (aliased through `vp test`) for unit and integration testing [package.json:10]().
*   **Releasing**: Uses `pnpm changeset` to manage version bumps and `pnpm publish -r` for distribution [package.json:16-17]().

**Sources:** [package.json:6-24](), [pnpm-workspace.yaml:10-28]()

---

# Page: Architecture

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

# Page: Core Packages

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/logfire-api/CHANGELOG.md](packages/logfire-api/CHANGELOG.md)
- [packages/logfire-api/package.json](packages/logfire-api/package.json)
- [packages/logfire-browser/CHANGELOG.md](packages/logfire-browser/CHANGELOG.md)
- [packages/logfire-browser/package.json](packages/logfire-browser/package.json)
- [packages/logfire-cf-workers/CHANGELOG.md](packages/logfire-cf-workers/CHANGELOG.md)
- [packages/logfire-cf-workers/package.json](packages/logfire-cf-workers/package.json)
- [packages/logfire-node/CHANGELOG.md](packages/logfire-node/CHANGELOG.md)
- [packages/logfire-node/package.json](packages/logfire-node/package.json)

</details>



The Logfire JavaScript SDK consists of five main npm packages organized as a monorepo. This page provides an overview of each package's purpose, when to use it, and how they relate to each other.

For detailed configuration information for each package, see [Configuration and Setup](#4). For practical integration examples, see [Integration Examples](#6).

## Which Package Should I Use?

| Runtime Environment | Package Name | Installation Command |
|---------------------|--------------|----------------------|
| Node.js (servers, CLIs, scripts) | `@pydantic/logfire-node` | `npm install @pydantic/logfire-node` |
| Web browsers (React, Vue, vanilla JS) | `@pydantic/logfire-browser` | `npm install @pydantic/logfire-browser` |
| Cloudflare Workers | `@pydantic/logfire-cf-workers` | `npm install @pydantic/logfire-cf-workers` |
| Library/framework authors | `logfire` | `npm install logfire` |
| Low-level OTel for Cloudflare | `@pydantic/otel-cf-workers` | `npm install @pydantic/otel-cf-workers` |

All packages share the same core API surface (defined in `logfire`) for logging and tracing. The environment-specific packages provide appropriate OpenTelemetry SDK initialization and export configuration.

**Sources:** [packages/logfire-node/package.json:2-3](), [packages/logfire-browser/package.json:2-3](), [packages/logfire-cf-workers/package.json:2-4](), [packages/logfire-api/package.json:2-4]()

## Package Dependency Architecture

**Package Dependency Graph**

```mermaid
graph TB
    API["logfire<br/>Core: LogfireApi class"]
    Node["@pydantic/logfire-node<br/>configure()"]
    Browser["@pydantic/logfire-browser<br/>configure()"]
    CF["@pydantic/logfire-cf-workers<br/>instrument()"]
    
    OTelAPI["@opentelemetry/api<br/>Tracer, Span"]
    OTelNodeSDK["@opentelemetry/sdk-node<br/>NodeSDK"]
    OTelWebSDK["@opentelemetry/sdk-trace-web<br/>WebTracerProvider"]
    OTelCFWorkers["@pydantic/otel-cf-workers<br/>Provider / Exporter"]
    
    Node --> API
    Browser --> API
    CF --> API
    CF --> OTelCFWorkers
    
    API --> OTelAPI
    Node --> OTelNodeSDK
    Browser --> OTelWebSDK
    
    OTelNodeSDK --> OTelAPI
    OTelWebSDK --> OTelAPI
    OTelCFWorkers --> OTelAPI
```

The dependency structure follows a layered approach:
- **Layer 1:** `logfire` (formerly `@pydantic/logfire-api`) - Shared `LogfireApi` class and utilities [packages/logfire-api/CHANGELOG.md:140-143]().
- **Layer 2:** Environment-specific SDKs (`@pydantic/logfire-node`, `@pydantic/logfire-browser`, `@pydantic/logfire-cf-workers`).
- **Layer 3:** OpenTelemetry SDK implementations and platform-specific wrappers like `@pydantic/otel-cf-workers` [packages/logfire-cf-workers/package.json:51]().

**Sources:** [packages/logfire-api/package.json:50-91](), [packages/logfire-node/package.json:75-78](), [packages/logfire-browser/package.json:55-62](), [packages/logfire-cf-workers/package.json:50-53]()

## Package Summary

| Package | Version | Primary Export | Key Functions |
|---------|---------|----------------|---------------|
| `logfire` | 0.20.1 | `LogfireApi` class | `info()`, `error()`, `span()`, `reportError()` |
| `@pydantic/logfire-node` | 0.18.3 | `configure()` function | Returns configured `LogfireApi` instance |
| `@pydantic/logfire-browser` | 0.16.4 | `configure()` function | Returns configured `LogfireApi` instance |
| `@pydantic/logfire-cf-workers` | 2.0.0 | `instrument()` function | Wraps worker handler, returns `LogfireApi` |
| `@pydantic/otel-cf-workers` | 2.0.0 | OTel Providers | Low-level OTel implementation for Edge |

All packages support both default import (`import logfire from 'logfire'`) and named imports, which are equivalent [packages/logfire-api/CHANGELOG.md:181]().

**Sources:** [packages/logfire-api/package.json:32](), [packages/logfire-node/package.json:28](), [packages/logfire-browser/package.json:28](), [packages/logfire-cf-workers/package.json:29]()

## Package Descriptions

### logfire (Core API)
Formerly `@pydantic/logfire-api`, this is the core package that all other packages depend on. It is runtime-agnostic and defines the foundation for the SDK. For details, see [logfire (Core API)](#3.1).

**Key features:**
- Shared `LogfireApi` class.
- Message template formatting and attribute scrubbing.
- Subpaths for `evals` (offline/online evaluations) and `vars` (managed variables) [packages/logfire-api/package.json:51-90]().
- `npx logfire` CLI for authentication and project management [packages/logfire-api/package.json:37-39]().

### @pydantic/logfire-node
The Node.js SDK package that wraps the OpenTelemetry Node SDK. It is designed for server-side applications, CLIs, and scripts. For details, see [@pydantic/logfire-node](#3.2).

**Key features:**
- Automatic instrumentation for common Node.js libraries [packages/logfire-node/package.json:82]().
- Support for `LOGFIRE_TOKEN` and local project credentials via CLI [packages/logfire-node/CHANGELOG.md:30-32]().
- OTLP over Protobuf for efficient data export [packages/logfire-node/package.json:85-87]().

### @pydantic/logfire-browser
The browser SDK package that wraps the OpenTelemetry Web SDK. It is optimized for frontend environments where security and performance constraints differ from servers. For details, see [@pydantic/logfire-browser](#3.3).

**Key features:**
- Web-specific instrumentations (fetch, user interactions) [packages/logfire-browser/CHANGELOG.md:235-236]().
- Browser resource attributes like user-agent data [packages/logfire-browser/package.json:70]().
- Default `errorFingerprinting: false` to handle minified code mangling [packages/logfire-browser/CHANGELOG.md:144]().

### @pydantic/logfire-cf-workers
The Cloudflare Workers SDK package. It uses a specialized instrumentation approach to handle the unique constraints of the Cloudflare Edge runtime. For details, see [@pydantic/logfire-cf-workers](#3.4).

**Key features:**
- `instrument()` wrapper for fetch handlers [packages/logfire-cf-workers/CHANGELOG.md:71]().
- Tail worker export support via `exportTailEventsToLogfire()` [packages/logfire-cf-workers/CHANGELOG.md:257]().
- Opt-in header capture for request/response [packages/logfire-cf-workers/CHANGELOG.md:7-11]().

### @pydantic/otel-cf-workers
A low-level OpenTelemetry SDK implementation specifically for Cloudflare Workers. It provides the underlying machinery that `@pydantic/logfire-cf-workers` uses. For details, see [@pydantic/otel-cf-workers](#3.5).

**Key features:**
- ESM-only package exports [packages/logfire-cf-workers/CHANGELOG.md:22-24]().
- Support for Cloudflare-specific OTel bindings (D1, KV, etc.).

## Module Format Support

All packages support dual module formats (ES modules and CommonJS) to ensure compatibility across different Node.js and bundler configurations, with the exception of the Cloudflare-specific packages which are ESM-only.

**Build Output Mapping**

```mermaid
graph LR
    Src["TypeScript Source"]
    
    ESM["dist/index.js (ESM)"]
    CJS["dist/index.cjs (CJS)"]
    DTS["dist/index.d.ts (Types)"]
    
    Src --> ESM
    Src --> CJS
    Src --> DTS
```

**Package.json Export Map**

Each package defines conditional exports to ensure the correct version is loaded based on the environment:

```json
"exports": {
  ".": {
    "import": {
      "types": "./dist/index.d.ts",
      "default": "./dist/index.js"
    },
    "require": {
      "types": "./dist/index.d.cts",
      "default": "./dist/index.cjs"
    }
  }
}
```

**Sources:** [packages/logfire-node/package.json:33-43](), [packages/logfire-browser/package.json:33-44](), [packages/logfire-api/package.json:40-50]()

---

# Page: logfire (Core API)

# logfire (Core API)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [docs/nav.json](docs/nav.json)
- [docs/packages/logfire.md](docs/packages/logfire.md)
- [docs/packages/node.md](docs/packages/node.md)
- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/CHANGELOG.md](packages/logfire-api/CHANGELOG.md)
- [packages/logfire-api/package.json](packages/logfire-api/package.json)
- [packages/logfire-api/src/constants.ts](packages/logfire-api/src/constants.ts)
- [packages/logfire-api/src/formatter.ts](packages/logfire-api/src/formatter.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-api/src/logfireApiConfig.ts](packages/logfire-api/src/logfireApiConfig.ts)
- [packages/logfire-browser/CHANGELOG.md](packages/logfire-browser/CHANGELOG.md)
- [packages/logfire-browser/package.json](packages/logfire-browser/package.json)
- [packages/logfire-cf-workers/src/OtlpTransformerTypes.ts](packages/logfire-cf-workers/src/OtlpTransformerTypes.ts)

</details>



## Purpose and Scope

The `logfire` package (formerly `@pydantic/logfire-api`) is the runtime-agnostic core API that provides the fundamental logging and tracing functionality shared across all Logfire JavaScript SDKs. This package defines the public API surface for creating spans, logging messages, reporting errors, formatting message templates, and scrubbing sensitive attributes. [packages/logfire-api/package.json:2-4](), [packages/logfire-api/CHANGELOG.md:140-142]()

It does not configure a runtime SDK by itself; instead, it serves as the foundation for platform-specific packages like `@pydantic/logfire-node`, `@pydantic/logfire-browser`, and `@pydantic/logfire-cf-workers`. [docs/packages/logfire.md:8-9]()

**Sources:** [packages/logfire-api/package.json:2-4](), [packages/logfire-api/CHANGELOG.md:140-142](), [docs/packages/logfire.md:8-9]()

## Package Overview

The `logfire` package was renamed from `@pydantic/logfire-api` in version 0.11.0 to establish it as the canonical core API. [packages/logfire-api/CHANGELOG.md:140-142]() It publishes dual-format outputs (ESM and CommonJS) with corresponding TypeScript declarations, making it compatible with all JavaScript runtimes and module systems. [packages/logfire-api/package.json:33-91]()

### Package Metadata

| Property | Value |
|----------|-------|
| Package Name | `logfire` |
| Former Name | `@pydantic/logfire-api` |
| Current Version | 0.20.1 |
| License | MIT |
| Entry Points | `./dist/index.js` (ESM), `./dist/index.cjs` (CJS) |
| Type Definitions | `./dist/index.d.ts` (ESM), `./dist/index.d.cts` (CJS) |
| Peer Dependency | `@opentelemetry/api ^1.9.0` |

**Sources:** [packages/logfire-api/package.json:1-91](), [packages/logfire-api/CHANGELOG.md:3-12]()

## Core Architecture

The `logfire` package serves as a thin wrapper over OpenTelemetry's tracing API, providing an opinionated interface with automatic message formatting, attribute scrubbing, and simplified span management. [packages/logfire-api/src/index.ts:1-8]()

### Package Structure

```mermaid
graph TB
    subgraph "Public API Surface [packages/logfire-api/src/index.ts]"
        INDEX["index.ts<br/>Main entry point"]
        LOGGING["Logging Functions<br/>trace(), debug(), info(), etc."]
        SPANS["Span Functions<br/>startSpan(), span()"]
        INSTRUMENT["instrument()"]
        ERROR["reportError()"]
    end
    
    subgraph "Configuration Layer [packages/logfire-api/src/logfireApiConfig.ts]"
        CONFIG["logfireApiConfig.ts<br/>configureLogfireApi()"]
        SCRUB_OPTS["ScrubbingOptions"]
        API_CONFIG["LogfireApiConfig<br/>tracer, scrubber, context"]
    end
    
    subgraph "Processing Pipeline"
        FORMATTER["formatter.ts<br/>ChunksFormatter<br/>logfireFormatWithExtras()"]
        SCRUBBER["AttributeScrubber.ts<br/>LogfireAttributeScrubber"]
        SERIALIZER["serializeAttributes.ts<br/>JSON compatibility"]
        SAMPLING["sampling.ts<br/>Head/Tail Sampling"]
    end
    
    subgraph "Utilities"
        ULID["ULIDGenerator.ts<br/>Time-sortable IDs"]
        CONSTANTS["constants.ts<br/>Attribute keys, limits"]
    end
    
    INDEX --> LOGGING
    INDEX --> SPANS
    INDEX --> ERROR
    INDEX --> CONFIG
    INDEX --> INSTRUMENT
    
    LOGGING --> FORMATTER
    SPANS --> FORMATTER
    
    FORMATTER --> SCRUBBER
    SCRUBBER --> SERIALIZER
    
    CONFIG --> SCRUBBER
    CONFIG --> API_CONFIG
    
    API_CONFIG -->|"@opentelemetry/api"| OTEL_TRACE["Tracer, Span"]
```

**Sources:** [packages/logfire-api/src/index.ts:1-231](), [packages/logfire-api/src/logfireApiConfig.ts:1-143]()

### Core Exports

The package exports all functionality through both named exports and a default export object. [packages/logfire-api/src/index.ts:37-56]()

```mermaid
graph LR
    subgraph "Named Exports [packages/logfire-api/src/index.ts]"
        LOG_FUNCS["Logging<br/>trace, debug, info<br/>notice, warning<br/>error, fatal"]
        SPAN_FUNCS["Spans<br/>startSpan, span, startPendingSpan"]
        INSTRUMENT_FUNC["instrument"]
        ERROR_FUNC["reportError"]
        SCOPED["Scoped Clients<br/>withTags, withSettings"]
        CONFIG_FUNC["configureLogfireApi"]
    end
    
    DEFAULT["default export<br/>Object with all exports"]
    
    LOG_FUNCS --> DEFAULT
    SPAN_FUNCS --> DEFAULT
    ERROR_FUNC --> DEFAULT
    SCOPED --> DEFAULT
    CONFIG_FUNC --> DEFAULT
```

**Sources:** [packages/logfire-api/src/index.ts:37-56](), [packages/logfire-api/src/index.test.ts:18-34]()

## Log Levels

The `Level` enum defines severity levels compatible with OpenTelemetry semantic conventions. [packages/logfire-api/src/levels.ts]()

| Level | Numeric Value | Method |
|-------|--------------|--------|
| `Level.Trace` | 1 | `trace()` |
| `Level.Debug` | 5 | `debug()` |
| `Level.Info` | 9 | `info()` |
| `Level.Notice` | 10 | `notice()` |
| `Level.Warning` | 13 | `warning()` |
| `Level.Error` | 17 | `error()` |
| `Level.Fatal` | 21 | `fatal()` |

The numeric values are stored in the `logfire.level_num` attribute. [packages/logfire-api/src/constants.ts:6]() Default log level is `Level.Info`. [packages/logfire-api/src/index.ts:188]()

**Sources:** [packages/logfire-api/src/index.ts:24-32](), [packages/logfire-api/src/constants.ts:6](), [packages/logfire-api/src/levels.ts]()

## Span Creation API

The core package provides three patterns for creating spans: manual with `startSpan()`, automatic with `span()`, and immediate placeholders with `startPendingSpan()`. [packages/logfire-api/src/index.ts:61-153](), [docs/packages/logfire.md:145-156]()

### Span Creation Flow

```mermaid
graph TB
    USER["Application Code"]
    
    subgraph "startSpan() Pattern"
        START["startSpan(msgTemplate, attrs, options)"]
        FORMAT1["logfireFormatWithExtras()"]
        CREATE1["tracer.startSpan()"]
    end
    
    subgraph "span() Pattern"
        SPAN["span(msgTemplate, options)"]
        FORMAT2["logfireFormatWithExtras()"]
        CREATE2["tracer.startActiveSpan()"]
        CALLBACK["Execute callback(span)"]
        AUTO_END["Automatic span.end()"]
    end
    
    subgraph "startPendingSpan() Pattern"
        PENDING["startPendingSpan(msgTemplate, options)"]
        EMIT["Emit 'pending_span' log"]
        RETURN["Return real startSpan()"]
    end
    
    USER --> START
    USER --> SPAN
    USER --> PENDING
    
    SPAN --> CALLBACK
    CALLBACK -->|"Promise.finally()"| AUTO_END
```

**Sources:** [packages/logfire-api/src/index.ts:61-153](), [docs/packages/logfire.md:145-156]()

### Scoped Clients

Use `withTags()` or `withSettings()` to create a bound manual API client with stable defaults. [docs/packages/logfire.md:16-20]() Scoped clients do not mutate global defaults and merge their settings with per-call options. [docs/packages/logfire.md:51-55]()

**Sources:** [docs/packages/logfire.md:16-55](), [packages/logfire-api/src/index.ts:285-309]()

### Function Instrumentation

`instrument(fn, options?)` wraps a function in a span while preserving its signature, `this` context, and return/error behavior. [docs/packages/logfire.md:57-61]()

- **`extractArgs`**: Extracts positional arguments into span attributes. [docs/packages/logfire.md:85]()
- **`recordReturn`**: Records successful return values as attributes. [docs/packages/logfire.md:86]()

**Sources:** [docs/packages/logfire.md:57-102](), [packages/logfire-api/src/index.ts:311-380]()

## Message Formatting System

The message formatting system extracts attributes from template strings (e.g., `"User {user_id} logged in"`) and generates formatted output. [packages/logfire-api/src/formatter.ts:224-256]()

### Template Syntax

The formatter supports Python-style format strings. [packages/logfire-api/src/formatter.ts:93-131]()

| Syntax | Behavior | Example |
|--------|----------|---------|
| `{field}` | Basic interpolation | `"User {id}"` → `"User 123"` |
| `{field:spec}` | Format specification | `"{value:.2f}"` → `"3.14"` |
| `{field=}` | Debug format (shows name) | `"{x=}"` → `"x=5"` |

**Sources:** [packages/logfire-api/src/formatter.ts:93-180]()

## Attribute Scrubbing

The attribute scrubbing system automatically redacts sensitive data (passwords, tokens, etc.) based on regex patterns and custom callbacks. [packages/logfire-api/src/AttributeScrubber.ts]()

### Default Scrubbing Patterns
Patterns include `password`, `secret`, `api[._-]?key`, `token`, and `authorization`. [packages/logfire-api/src/AttributeScrubber.ts]() When values are scrubbed, metadata is stored in the `logfire.scrubbed` attribute. [packages/logfire-api/src/constants.ts:13]()

**Sources:** [packages/logfire-api/src/AttributeScrubber.ts](), [packages/logfire-api/src/constants.ts:13]()

## Attribute Serialization

Logfire serializes object and array attributes as JSON strings and adds `logfire.json_schema` metadata. [docs/packages/logfire.md:175-180]()

- **`jsonSchema` modes**: `rich` (default), `basic` (legacy broad), or `false` (disabled). [packages/logfire-api/src/logfireApiConfig.ts:32]()
- **Depth Limits**: Schema inference is bounded by internal depth and object-property limits to prevent performance issues. [docs/packages/logfire.md:194-198]()

**Sources:** [docs/packages/logfire.md:175-212](), [packages/logfire-api/src/serializeAttributes.ts]()

## Configuration System

The `configureLogfireApi()` function updates the global configuration for the core API. [packages/logfire-api/src/logfireApiConfig.ts:103-130]()

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `minLevel` | `MinLevel` | `undefined` | Suppress telemetry below this level. [packages/logfire-api/src/logfireApiConfig.ts:53]() |
| `errorFingerprinting` | `boolean` | `true` (Node) | Enable backend error grouping. [packages/logfire-api/src/logfireApiConfig.ts:41]() |
| `baggage` | `BaggageOptions` | `[]` | Keys to copy from OTel baggage to spans. [packages/logfire-api/src/logfireApiConfig.ts:35]() |

**Sources:** [packages/logfire-api/src/logfireApiConfig.ts:34-130](), [docs/configuration.md:117-143]()

## Error Reporting

`reportError()` provides structured error reporting using OpenTelemetry semantic conventions. [packages/logfire-api/src/index.ts:446-465]()

It records `exception.message`, `exception.stacktrace`, and structured `exception.cause` attributes for error chains. [packages/logfire-api/CHANGELOG.md:7-9](), [packages/logfire-api/src/index.ts:446-465]()

**Sources:** [packages/logfire-api/src/index.ts:446-465](), [packages/logfire-api/CHANGELOG.md:7-9]()

## Sampling

The core API implements a two-layer sampling system:
1. **Head Sampling**: Probabilistic sampling at trace creation. [packages/logfire-api/CHANGELOG.md:108-111]()
2. **Tail Sampling**: Callback-based sampling via `TailSamplingProcessor`. [packages/logfire-api/src/TailSamplingProcessor.ts]()

**Sources:** [packages/logfire-api/src/sampling.ts](), [packages/logfire-api/src/TailSamplingProcessor.ts](), [packages/logfire-api/CHANGELOG.md:108-111]()

---

# Page: @pydantic/logfire-node

# @pydantic/logfire-node

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [docs/nav.json](docs/nav.json)
- [docs/packages/logfire.md](docs/packages/logfire.md)
- [docs/packages/node.md](docs/packages/node.md)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-node/CHANGELOG.md](packages/logfire-node/CHANGELOG.md)
- [packages/logfire-node/package.json](packages/logfire-node/package.json)
- [packages/logfire-node/src/__test__/logsExporter.test.ts](packages/logfire-node/src/__test__/logsExporter.test.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/logsExporter.ts](packages/logfire-node/src/logsExporter.ts)
- [packages/logfire-node/src/metricExporter.ts](packages/logfire-node/src/metricExporter.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)
- [packages/logfire-node/src/traceExporter.ts](packages/logfire-node/src/traceExporter.ts)

</details>



The `@pydantic/logfire-node` package is the Node.js-specific SDK for Pydantic Logfire. It provides automatic instrumentation for Node.js applications using OpenTelemetry's auto-instrumentation packages and re-exports the core `logfire` API for manual tracing and logging. This package is designed for server-side JavaScript environments including Express applications, standalone scripts, and other Node.js-based services.

**Scope**: This document covers the Node.js SDK package structure, dependencies, configuration, and auto-instrumentation capabilities. For the runtime-agnostic core API that this package re-exports, see [logfire (Core API)](#3.1). For integration examples and usage patterns, see [Node.js Applications](#6.1). For other runtime environments, see [@pydantic/logfire-browser](#3.3) and [@pydantic/logfire-cf-workers](#3.4).

Sources: [packages/logfire-node/package.json:2-3](), [packages/logfire-node/CHANGELOG.md:1-123]()

## Package Structure and Exports

The `@pydantic/logfire-node` package provides both ESM and CommonJS module formats with corresponding TypeScript type definitions. It also includes subpaths for specialized functionality:

| Export Path | Purpose | Files |
|-------------|---------|-------|
| `.` | Main SDK Entry | `dist/index.js`, `dist/index.cjs` |
| `./datasets` | Logfire Datasets API | `dist/datasets.js`, `dist/datasets.cjs` |
| `./vars` | Managed Variables | `dist/vars.js`, `dist/vars.cjs` |

The package exports are configured in [packages/logfire-node/package.json:33-64]() using conditional exports to ensure proper resolution in both module systems.

```mermaid
graph TB
    subgraph "Package: @pydantic/logfire-node"
        ENTRY["index.js/index.cjs<br/>Package Entry Point"]
        CONFIGURE["configure()<br/>Node.js Setup Function"]
        REEXPORTS["Re-exported Core API<br/>logfire.info(), span(), etc."]
        DATASETS["./datasets<br/>Dataset Management"]
        VARS["./vars<br/>Managed Variables"]
    end
    
    subgraph "Dependencies"
        CORE["logfire<br/>Core API Package"]
        PICOCOLORS["picocolors<br/>Terminal Colors"]
    end
    
    subgraph "Peer Dependencies (User-Installed)"
        OTEL_API["@opentelemetry/api"]
        OTEL_SDK_NODE["@opentelemetry/sdk-node<br/>NodeSDK"]
        OTEL_AUTO["@opentelemetry/auto-instrumentations-node"]
        OTEL_ASYNC["@opentelemetry/context-async-hooks"]
        OTEL_EXPORTERS["@opentelemetry/exporter-*-otlp-proto"]
        OTEL_METRICS["@opentelemetry/sdk-metrics"]
    end
    
    ENTRY --> CONFIGURE
    ENTRY --> REEXPORTS
    REEXPORTS -.inherits from.-> CORE
    CONFIGURE --> OTEL_SDK_NODE
    CONFIGURE --> OTEL_AUTO
    CONFIGURE --> OTEL_ASYNC
    CONFIGURE --> OTEL_EXPORTERS
    CONFIGURE --> OTEL_METRICS
    CONFIGURE --> OTEL_API
    CONFIGURE --> PICOCOLORS
    DATASETS --> CORE
    VARS --> CORE
```

**Diagram: @pydantic/logfire-node package structure and dependencies**

Sources: [packages/logfire-node/package.json:33-112]()

## OpenTelemetry Peer Dependencies

The Node.js SDK relies on a comprehensive set of OpenTelemetry packages as peer dependencies. These allow the package to configure OpenTelemetry without bundling the entire SDK, reducing bundle size and allowing users to control OpenTelemetry versions.

| Package | Purpose | Version |
|---------|---------|---------|
| `@opentelemetry/api` | Core OpenTelemetry API | catalog |
| `@opentelemetry/sdk-node` | NodeSDK and NodeTracerProvider | catalog |
| `@opentelemetry/auto-instrumentations-node` | Automatic instrumentation libraries | catalog |
| `@opentelemetry/context-async-hooks` | AsyncHooksContextManager for context propagation | catalog |
| `@opentelemetry/exporter-trace-otlp-proto` | OTLP trace exporter (Protobuf) | catalog |
| `@opentelemetry/exporter-logs-otlp-proto` | OTLP logs exporter (Protobuf) | catalog |
| `@opentelemetry/exporter-metrics-otlp-proto` | OTLP metrics exporter (Protobuf) | catalog |
| `@opentelemetry/sdk-metrics` | Metrics SDK | catalog |
| `@opentelemetry/sdk-trace-base` | Base tracing SDK | catalog |

Sources: [packages/logfire-node/package.json:96-112]()

## Configuration API

The primary entry point for Node.js applications is the `configure()` function, which initializes OpenTelemetry instrumentation and configures exporters to send data to Logfire.

```mermaid
graph TB
    subgraph "User Application"
        APP_CODE["Node.js Application Code"]
        ENV_VARS["Environment Variables<br/>LOGFIRE_TOKEN<br/>LOGFIRE_MIN_LEVEL"]
        CLI_CREDS[".logfire/logfire_credentials.json"]
    end
    
    subgraph "configure() Function"
        LOGFIRE_CONFIG["logfireConfig.ts<br/>Config Resolution"]
        SDK_START["sdk.ts: start()<br/>NodeSDK Initialization"]
        TOKEN_RESOLVE["Credentials Resolution<br/>Token/API Key/Base URL"]
    end
    
    subgraph "OpenTelemetry Initialization"
        NODE_SDK["NodeSDK.start()<br/>@opentelemetry/sdk-node"]
        AUTO_INST["getNodeAutoInstrumentations()<br/>@opentelemetry/auto-instrumentations-node"]
        TRACE_PROC["logfireSpanProcessor()<br/>traceExporter.ts"]
        LOG_PROC["logfireLogRecordProcessor()<br/>logsExporter.ts"]
        METRIC_READER["periodicMetricReader()<br/>metricExporter.ts"]
    end
    
    APP_CODE --> LOGFIRE_CONFIG
    ENV_VARS --> LOGFIRE_CONFIG
    CLI_CREDS --> LOGFIRE_CONFIG
    
    LOGFIRE_CONFIG --> SDK_START
    SDK_START --> TOKEN_RESOLVE
    SDK_START --> NODE_SDK
    
    NODE_SDK --> AUTO_INST
    NODE_SDK --> TRACE_PROC
    NODE_SDK --> LOG_PROC
    NODE_SDK --> METRIC_READER
```

**Diagram: configure() function initialization flow**

### Configuration Sources

Configuration can be provided through three mechanisms with specific precedence:

1. **Programmatic Configuration**: Passed to `configure()` function [packages/logfire-node/src/logfireConfig.ts:53-176]().
2. **Environment Variables**: `LOGFIRE_TOKEN`, `LOGFIRE_API_KEY`, `LOGFIRE_SERVICE_NAME`, etc. [docs/configuration.md:30-45]().
3. **Local Credentials**: The SDK reads `.logfire/logfire_credentials.json` written by the `npx logfire` CLI if no token is explicitly provided [packages/logfire-node/CHANGELOG.md:30-32](), [docs/configuration.md:58-64]().

### Configuration Options

Key options in `LogfireConfigOptions` include:
- `serviceName`: Name of the service (defaults to `LOGFIRE_SERVICE_NAME` or `OTEL_SERVICE_NAME`) [packages/logfire-node/src/logfireConfig.ts:154-157]().
- `token`: Project token or an async function for rotating auth [packages/logfire-node/src/logfireConfig.ts:164-169]().
- `console`: Boolean or `ConsoleConfig` object for terminal output control [packages/logfire-node/src/logfireConfig.ts:78]().
- `minLevel`: Minimum severity level to emit for manual telemetry [packages/logfire-node/src/logfireConfig.ts:113-120]().
- `nodeAutoInstrumentations`: Configuration map for fine-tuning auto-instrumentation [packages/logfire-node/src/logfireConfig.ts:128]().

Sources: [packages/logfire-node/src/logfireConfig.ts:53-176](), [docs/configuration.md:30-64]()

## Auto-Instrumentation Capabilities

The Node.js SDK automatically instruments common Node.js libraries using `@opentelemetry/auto-instrumentations-node`. This is initialized via `getNodeAutoInstrumentations()` in the SDK start sequence [packages/logfire-node/src/sdk.ts:5]().

### Customization
Users can customize which instrumentations are enabled or their specific settings via the `nodeAutoInstrumentations` option:

```ts
logfire.configure({
  nodeAutoInstrumentations: {
    '@opentelemetry/instrumentation-fs': { enabled: false },
    '@opentelemetry/instrumentation-http': { enabled: true },
  },
})
```

Sources: [packages/logfire-node/src/sdk.ts:5](), [docs/packages/node.md:77-87]()

## Logs and Metrics

### Logs Exporter
The SDK includes a `logfireLogRecordProcessor` that wires up a `BatchLogRecordProcessor` to the Logfire OTLP logs endpoint [packages/logfire-node/src/logsExporter.ts:34-45](). It supports both legacy and options-object constructor shapes for compatibility across OpenTelemetry releases [packages/logfire-node/src/logsExporter.ts:12-25]().

### Metrics Exporter
Metrics are sent by default when a token is present, using a `periodicMetricReader` [packages/logfire-node/src/sdk.ts:31](). This can be disabled by setting `metrics: false` in the configuration [packages/logfire-node/src/logfireConfig.ts:124]().

Sources: [packages/logfire-node/src/logsExporter.ts:12-45](), [packages/logfire-node/src/sdk.ts:31]()

## Console Output Options

Node.js supports rich console output configuration via the `console` option [packages/logfire-node/src/logfireConfig.ts:78]().

- **Simple Enable**: `console: true` enables output with a default `info` minimum level [packages/logfire-node/CHANGELOG.md:59-63]().
- **Detailed Config**:
  ```ts
  logfire.configure({
    console: {
      minLevel: 'debug',
      includeTags: true,
      includeTimestamps: false,
    }
  })
  ```
The console output is handled by `LogfireConsoleSpanExporter`, which is wrapped in a `SimpleSpanProcessor` for immediate terminal feedback [packages/logfire-node/src/traceExporter.ts:40-46]().

Sources: [packages/logfire-node/src/logfireConfig.ts:78](), [packages/logfire-node/src/traceExporter.ts:40-46](), [packages/logfire-node/CHANGELOG.md:59-63]()

## SDK Lifecycle: Flush and Shutdown

Logfire manages process hooks for clean exits. It installs listeners for `beforeExit`, `SIGTERM`, `uncaughtExceptionMonitor`, and `unhandledRejection` [packages/logfire-node/src/sdk.ts:223-224]().

- **`forceFlush(options)`**: Drains all managed span processors, log processors, and metric readers [packages/logfire-node/src/sdk.ts:117-127]().
- **`shutdown(options)`**: Flushes all telemetry and then shuts down the OpenTelemetry SDK and managed variables [packages/logfire-node/src/sdk.ts:187-210]().

On `SIGTERM`, the SDK attempts a best-effort shutdown within a 3-second timeout before potentially re-emitting the signal to allow standard Node.js termination [packages/logfire-node/src/sdk.ts:170-185]().

Sources: [packages/logfire-node/src/sdk.ts:117-224]()

---

# Page: @pydantic/logfire-browser

# @pydantic/logfire-browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/frameworks/express.md](docs/frameworks/express.md)
- [docs/packages/browser.md](docs/packages/browser.md)
- [docs/packages/cloudflare.md](docs/packages/cloudflare.md)
- [packages/logfire-api/CHANGELOG.md](packages/logfire-api/CHANGELOG.md)
- [packages/logfire-api/package.json](packages/logfire-api/package.json)
- [packages/logfire-browser/CHANGELOG.md](packages/logfire-browser/CHANGELOG.md)
- [packages/logfire-browser/package.json](packages/logfire-browser/package.json)
- [packages/logfire-browser/src/LogfireSpanProcessor.ts](packages/logfire-browser/src/LogfireSpanProcessor.ts)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)

</details>



The `@pydantic/logfire-browser` package is the browser-specific SDK for Logfire, providing observability and tracing capabilities for web applications. This package extends the core `logfire` functionality with browser-specific features including automatic instrumentation for web APIs, browser resource attribute collection, and OTLP trace export over HTTP.

**Scope**: This page covers the browser SDK configuration, browser-specific features, and integration patterns. For the core logging API methods (e.g., `info()`, `span()`, `reportError()`), see [#3.1](). For Node.js server-side usage, see [#3.2](). For Cloudflare Workers, see [#3.4]().

## Architecture Overview

The browser SDK adapts OpenTelemetry's web tracing capabilities to the Logfire platform, providing a simplified configuration surface while maintaining full compatibility with OpenTelemetry instrumentations.

```mermaid
graph TB
    subgraph "Browser Application"
        App["Web Application Code"]
        LogfireAPI["logfire (Core API)"]
    end
    
    subgraph "Browser SDK [packages/logfire-browser/src/index.ts]"
        Configure["configure()<br/>LogfireConfigOptions"]
        TracerProvider["WebTracerProvider<br/>OpenTelemetry"]
        ResourceAttrs["Browser Resource Attributes<br/>navigator.userAgent<br/>navigator.language"]
        ULIDGen["ULIDGenerator<br/>Span ID Generation"]
    end
    
    subgraph "Instrumentation Layer"
        AutoInst["Web Auto-Instrumentations<br/>Document Load, Fetch, User Interaction"]
        CustomInst["Custom Instrumentations<br/>via options.instrumentations"]
    end
    
    subgraph "Processing Pipeline"
        LogfireProc["LogfireSpanProcessor<br/>Console Logging"]
        BatchProc["BatchSpanProcessor<br/>Span Batching"]
        TailSampling["TailSamplingProcessor<br/>Trace Filtering"]
        Scrubber["LogfireAttributeScrubber<br/>Sensitive Data Redaction"]
    end
    
    subgraph "Export Layer"
        OTLPExporter["OTLPTraceExporter<br/>OTLP over HTTP"]
    end
    
    subgraph "Backend"
        ProxyURL["options.traceUrl<br/>Proxy Endpoint"]
        Backend["Logfire Platform<br/>logfire-api.pydantic.dev"]
    end
    
    App --> LogfireAPI
    App --> Configure
    
    Configure --> TracerProvider
    Configure --> ResourceAttrs
    Configure --> ULIDGen
    Configure --> AutoInst
    Configure --> CustomInst
    
    LogfireAPI --> Scrubber
    AutoInst --> TracerProvider
    CustomInst --> TracerProvider
    
    TracerProvider --> LogfireProc
    LogfireProc --> TailSampling
    TailSampling --> BatchProc
    Scrubber --> BatchProc
    BatchProc --> OTLPExporter
    
    OTLPExporter --> ProxyURL
    ProxyURL --> Backend
```

**Sources**: [packages/logfire-browser/src/index.ts:1-180](), [packages/logfire-browser/package.json:1-76]()

## Configuration

The `configure()` function is the primary entry point for initializing the browser SDK. It must be called before any logging operations.

### LogfireConfigOptions Interface

[packages/logfire-browser/src/index.ts:66-163]() defines the configuration interface:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `traceUrl` | `string` | **Yes** | URL of the trace exporter proxy endpoint |
| `serviceName` | `string` | No | Service name (default: `'logfire-browser'`) |
| `serviceVersion` | `string` | No | Service version (default: `'0.0.1'`) |
| `environment` | `string` | No | Deployment environment (e.g., `'staging'`, `'prod'`) |
| `instrumentations` | `(Instrumentation \| Instrumentation[])[]` | No | OpenTelemetry instrumentations to register |
| `scrubbing` | `false \| ScrubbingOptions` | No | Sensitive data scrubbing configuration |
| `sampling` | `SamplingOptions` | No | Head and tail sampling configuration |
| `console` | `boolean` | No | Whether to log spans to console |
| `diagLogLevel` | `DiagLogLevel` | No | OpenTelemetry diagnostic logging level |
| `errorFingerprinting` | `boolean` | No | Default `false` for browser (prevents unstable fingerprints from minified code) |
| `batchSpanProcessorConfig` | `BufferConfig` | No | Batch span processor configuration |
| `traceExporterHeaders` | `() => Record<string, string>` | No | Function returning dynamic HTTP headers |
| `contextManager` | `ContextManager` | No | Custom context manager (e.g., `ZoneContextManager`) |

**Sources**: [packages/logfire-browser/src/index.ts:66-163](), [packages/logfire-browser/CHANGELOG.md:137-147]()

### Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Initialization"
        ConfigCall["configure(options)"]
        DiagSetup["diag.setLogger()<br/>options.diagLogLevel"]
        ApiConfig["configureLogfireApi()<br/>errorFingerprinting, scrubbing, minLevel"]
    end
    
    subgraph "Resource Attributes Collection"
        NavLang["navigator.language<br/>ATTR_BROWSER_LANGUAGE"]
        ServiceMeta["serviceName, serviceVersion<br/>ATTR_SERVICE_NAME/VERSION"]
        SDKMeta["SDK Metadata<br/>ATTR_TELEMETRY_SDK_*"]
        UserAgentData["navigator.userAgentData<br/>brands, mobile, platform"]
        UserAgentFallback["navigator.userAgent<br/>ATTR_USER_AGENT_ORIGINAL"]
        EnvName["options.environment<br/>ATTR_DEPLOYMENT_ENVIRONMENT_NAME"]
    end
    
    subgraph "Provider Setup"
        ResourceCreate["resourceFromAttributes()"]
        SamplerSetup["ParentBasedSampler<br/>options.sampling.head"]
        ProviderInit["new WebTracerProvider()<br/>idGenerator: ULIDGenerator<br/>resource, sampler"]
    end
    
    subgraph "Registration"
        ProviderReg["tracerProvider.register()<br/>contextManager"]
        InstReg["registerInstrumentations()<br/>options.instrumentations"]
        ShutdownFn["Return async shutdown function"]
    end
    
    ConfigCall --> DiagSetup
    ConfigCall --> ApiConfig
    ConfigCall --> NavLang
    
    NavLang --> ResourceCreate
    ServiceMeta --> ResourceCreate
    SDKMeta --> ResourceCreate
    UserAgentData --> ResourceCreate
    UserAgentFallback --> ResourceCreate
    EnvName --> ResourceCreate
    
    ResourceCreate --> ProviderInit
    SamplerSetup --> ProviderInit
    
    ProviderInit --> ProviderReg
    ProviderReg --> InstReg
    InstReg --> ShutdownFn
```

**Sources**: [packages/logfire-browser/src/index.ts:178-245]()

### Trace URL Requirement

Unlike the Node.js SDK, the browser SDK **requires** an explicit `traceUrl` [packages/logfire-browser/src/index.ts:162](). Browser telemetry must be sent through a backend proxy to avoid exposing write tokens and to bypass CORS restrictions on the Logfire API [docs/packages/browser.md:10-11]().

**Sources**: [packages/logfire-browser/src/index.ts:162](), [docs/packages/browser.md:10-11]()

## Browser-Specific Resource Attributes

The browser SDK automatically collects browser-specific resource attributes [packages/logfire-browser/src/index.ts:202-220]():

### User Agent Detection

The SDK uses the modern `navigator.userAgentData` API when available, falling back to the legacy `navigator.userAgent` [packages/logfire-browser/src/index.ts:211-219]():

```mermaid
graph LR
    subgraph "User Agent Data Detection"
        CheckAPI["Check navigator.userAgentData"]
        Modern["Use navigator.userAgentData"]
        Legacy["Use navigator.userAgent"]
        
        ModernAttrs["ATTR_BROWSER_BRANDS<br/>ATTR_BROWSER_MOBILE<br/>ATTR_BROWSER_PLATFORM"]
        LegacyAttr["ATTR_USER_AGENT_ORIGINAL"]
    end
    
    CheckAPI -->|Available| Modern
    CheckAPI -->|Not Available| Legacy
    
    Modern --> ModernAttrs
    Legacy --> LegacyAttr
```

**Sources**: [packages/logfire-browser/src/index.ts:211-219]()

### Collected Attributes

| Attribute | Source | Description |
|-----------|--------|-------------|
| `browser.language` | `navigator.language` | Browser language setting |
| `browser.brands` | `navigator.userAgentData.brands` | Array of browser brands and versions |
| `browser.mobile` | `navigator.userAgentData.mobile` | Whether the browser is on a mobile device |
| `browser.platform` | `navigator.userAgentData.platform` | Operating system platform |
| `user_agent.original` | `navigator.userAgent` | Full user agent string (fallback) |
| `service.name` | `options.serviceName` | Service name (default: `logfire-browser`) |
| `telemetry.sdk.language` | Constant | `'webjs'` |
| `deployment.environment.name` | `options.environment` | Deployment environment |

**Sources**: [packages/logfire-browser/src/index.ts:202-220]()

## Instrumentation

The browser SDK supports OpenTelemetry web instrumentations through the `instrumentations` configuration option [packages/logfire-browser/src/index.ts:108]().

### Automatic Instrumentation Setup

```mermaid
graph TB
    subgraph "Configuration Phase"
        ConfigOpts["options.instrumentations<br/>Array of Instrumentation objects"]
    end
    
    subgraph "Registration"
        RegFunc["registerInstrumentations()<br/>tracerProvider<br/>instrumentations"]
    end
    
    subgraph "Common Web Instrumentations"
        DocLoad["DocumentLoadInstrumentation"]
        FetchInst["FetchInstrumentation"]
        UserInt["UserInteractionInstrumentation"]
    end
    
    ConfigOpts --> RegFunc
    DocLoad --> RegFunc
    FetchInst --> RegFunc
    UserInt --> RegFunc
```

**Sources**: [packages/logfire-browser/src/index.ts:241-244](), [docs/packages/browser.md:21-32]()

## Processing Pipeline

### LogfireSpanProcessor

The browser SDK uses a custom `LogfireSpanProcessor` [packages/logfire-browser/src/LogfireSpanProcessor.ts:97-142]() that provides:
1. **Console Logging**: If `enableConsole` is true, spans are logged to the browser console with colored levels (trace, debug, info, etc.) [packages/logfire-browser/src/LogfireSpanProcessor.ts:102-104]().
2. **Enhanced Span Names**: Automatically appends URL pathnames to fetch spans and XPath/event types to interaction spans [packages/logfire-browser/src/LogfireSpanProcessor.ts:123-133]().

### Sampling

The SDK supports both head and tail sampling [packages/logfire-browser/src/index.ts:117-126]():
- **Head Sampling**: Probabilistic sampling at trace creation via `ParentBasedSampler` [packages/logfire-browser/src/index.ts:223-225]().
- **Tail Sampling**: Callback-based sampling via `TailSamplingProcessor` [packages/logfire-browser/src/index.ts:233-235]().

**Sources**: [packages/logfire-browser/src/LogfireSpanProcessor.ts:97-142](), [packages/logfire-browser/src/index.ts:223-235]()

## Proxy Requirement

Because the browser cannot safely hold a Logfire write token, a backend proxy is required [docs/packages/browser.md:112-121](). The proxy should:
1. Accept requests from the frontend origin only.
2. Inject the `Authorization: <write-token>` header server-side.
3. Forward to the Logfire OTLP trace endpoint.

**Python Backend Example (FastAPI)**:
[docs/packages/browser.md:129-146]()
```python
@app.post('/logfire-proxy/{path:path}')
async def proxy_browser_telemetry(request: Request):
    return await logfire.forward_export_request_starlette(request)
```

**Sources**: [docs/packages/browser.md:112-146]()

## Runtime Lifecycle

The `configure()` function returns an async cleanup function [packages/logfire-browser/src/index.ts:245](). This cleanup is idempotent and handles:
1. Unregistering instrumentations [docs/packages/browser.md:188]().
2. Flushing and shutting down the tracer provider [docs/packages/browser.md:189-190]().

**Sources**: [packages/logfire-browser/src/index.ts:245](), [docs/packages/browser.md:182-190]()

## Manual Events and Errors

The SDK re-exports all core `logfire` API methods [packages/logfire-browser/src/index.ts:62]().

### Error Reporting
`reportError()` is used to capture caught or uncaught exceptions [docs/packages/browser.md:59-65](). In the browser, `errorFingerprinting` defaults to `false` because minified code produces unstable fingerprints [packages/logfire-browser/src/index.ts:98]().

**Sources**: [docs/packages/browser.md:59-65](), [packages/logfire-browser/src/index.ts:98]()

## Package Metadata

| Property | Value |
|----------|-------|
| Package Name | `@pydantic/logfire-browser` |
| Version | 0.16.4 |
| Repository | https://github.com/pydantic/logfire-js |
| License | MIT |
| Module Format | Dual (ESM + CommonJS) |

**Sources**: [packages/logfire-browser/package.json:1-76]()

---

# Page: @pydantic/logfire-cf-workers

# @pydantic/logfire-cf-workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/frameworks/express.md](docs/frameworks/express.md)
- [docs/packages/browser.md](docs/packages/browser.md)
- [docs/packages/cloudflare.md](docs/packages/cloudflare.md)
- [examples/nextjs/app/page.tsx](examples/nextjs/app/page.tsx)
- [packages/logfire-browser/README.md](packages/logfire-browser/README.md)
- [packages/logfire-cf-workers/CHANGELOG.md](packages/logfire-cf-workers/CHANGELOG.md)
- [packages/logfire-cf-workers/README.md](packages/logfire-cf-workers/README.md)
- [packages/logfire-cf-workers/package.json](packages/logfire-cf-workers/package.json)
- [packages/logfire-cf-workers/src/index.ts](packages/logfire-cf-workers/src/index.ts)
- [packages/logfire-cf-workers/vite.config.ts](packages/logfire-cf-workers/vite.config.ts)
- [vite.config.ts](vite.config.ts)

</details>



The `@pydantic/logfire-cf-workers` package provides specialized OpenTelemetry instrumentation for Cloudflare Workers environments. This package enables observability in serverless edge computing contexts where traditional Node.js instrumentation approaches are not available due to runtime constraints.

This document covers the Cloudflare Workers-specific SDK implementation, configuration options, and integration patterns. For general Node.js applications, see [logfire (Node.js SDK)](./3.2). For browser-based instrumentation, see [logfire-browser](./3.3).

## Package Overview

The `logfire-cf-workers` package is built on top of the `@pydantic/otel-cf-workers` library [packages/logfire-cf-workers/package.json:51]() and provides two distinct instrumentation strategies:

- **In-Process Export**: Direct telemetry export from the worker execution context using OTLP.
- **Tail Worker Export**: Background telemetry processing using Cloudflare's Tail Worker functionality to minimize request latency.

The package extends the core `logfire` API while adapting to Cloudflare Workers' unique execution model, specifically managing the request lifetime via `ctx.waitUntil()`.

Sources: [packages/logfire-cf-workers/package.json:1-70](), [packages/logfire-cf-workers/src/index.ts:1-35](), [packages/logfire-cf-workers/README.md:83-100]()

## Configuration Approaches

### In-Process Configuration

The `InProcessConfigOptions` interface [packages/logfire-cf-workers/src/index.ts:47-61]() extends base tracing configuration with Cloudflare-specific settings:

| Option | Type | Description |
|--------|------|-------------|
| `console` | `boolean` | Whether to log spans to the console using `LogfireCloudflareConsoleSpanExporter`. |
| `scrubbing` | `false \| ScrubbingOptions` | Configuration for redacting sensitive data. |
| `additionalSpanProcessors` | `SpanProcessor[]` | Custom OTel span processors. |
| `baseUrl` | `string` | Override for the Logfire API endpoint. |

The `getInProcessConfig` function [packages/logfire-cf-workers/src/index.ts:80-106]() creates a configuration factory that:
1. Resolves `LOGFIRE_TOKEN` and `LOGFIRE_ENVIRONMENT` from the Worker `env` object [packages/logfire-cf-workers/src/index.ts:82-83]().
2. Resolves the base URL using `resolveBaseUrl` [packages/logfire-cf-workers/src/index.ts:85]().
3. Configures a `SimpleSpanProcessor` with `LogfireCloudflareConsoleSpanExporter` if `console: true` is set [packages/logfire-cf-workers/src/index.ts:90-92]().
4. Sets the `idGenerator` to `ULIDGenerator` for Logfire compatibility [packages/logfire-cf-workers/src/index.ts:101]().

Sources: [packages/logfire-cf-workers/src/index.ts:47-61](), [packages/logfire-cf-workers/src/index.ts:80-106]()

### Tail Worker Configuration

Tail worker configuration uses the `TailWorkerExporter` [packages/logfire-cf-workers/src/index.ts:34]() to defer telemetry processing to a dedicated background worker.

```typescript
export function getTailConfig(config: TailConfigOptions): (env: Env) => TraceConfig {
  return (_env: Env): TraceConfig => {
    return {
      ...config,
      exporter: new TailWorkerExporter(),
      idGenerator: new ULIDGenerator(),
    }
  }
}
```

Sources: [packages/logfire-cf-workers/src/index.ts:108-116]()

## Core Functions

### instrumentInProcess / instrument

The primary function for in-process instrumentation. `instrument` is an alias for `instrumentInProcess` [packages/logfire-cf-workers/src/index.ts:135]().

```typescript
export function instrumentInProcess<T>(handler: T, config: InProcessConfigOptions): T {
  configureScrubbing(config)
  return baseInstrument(handler as WorkerHandler, getInProcessConfig(config)) as T
}
```

This function wraps the `ExportedHandler` and ensures that span export is scheduled via `ctx.waitUntil()` after the handler finishes [packages/logfire-cf-workers/README.md:85-87]().

Sources: [packages/logfire-cf-workers/src/index.ts:118-121](), [packages/logfire-cf-workers/src/index.ts:135]()

### instrumentDO

Used for instrumenting Durable Object classes. It ensures Durable Objects use the same Logfire configuration (token, scrubbing, etc.) as the main worker [packages/logfire-cf-workers/README.md:33-35]().

```typescript
export function instrumentDO<Env = unknown, T extends DOClass<Env> = DOClass<Env>>(
  doClass: T, 
  config: InProcessConfigOptions
): T
```

Sources: [packages/logfire-cf-workers/src/index.ts:123-126](), [docs/packages/cloudflare.md:78-82]()

### instrumentTail

Configures the worker to use `TailWorkerExporter`. This is used in the "producer" worker when using Cloudflare Tail Workers [packages/logfire-cf-workers/src/index.ts:128-130]().

Sources: [packages/logfire-cf-workers/src/index.ts:128-130](), [docs/packages/cloudflare.md:120-127]()

## Data Flow and Post-Processing

The package implements attribute post-processing to handle Cloudflare Workers' serialization requirements and ensure data integrity before export.

### Attribute Post-Processing Logic

The `postProcessAttributes` function [packages/logfire-cf-workers/src/index.ts:137-149]() performs:
1. **Cleanup**: Deletes attributes that are `undefined` or `null` [packages/logfire-cf-workers/src/index.ts:141-144]().
2. **Serialization**: Applies `serializeAttributes` from the core API to handle complex objects [packages/logfire-cf-workers/src/index.ts:146]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Worker Request Context"
        Handler["ExportedHandler.fetch()"]
        ManualLog["logfire.info()"]
        Handler --> ManualLog
    end

    subgraph "@pydantic/logfire-cf-workers"
        instrument["instrument() / instrumentInProcess()"]
        PostProcess["postProcessAttributes()"]
        ConsoleExp["LogfireCloudflareConsoleSpanExporter"]
    end

    subgraph "@pydantic/otel-cf-workers"
        BaseInstr["baseInstrument()"]
        WaitUntil["ctx.waitUntil(export)"]
    end

    Handler --> instrument
    instrument --> BaseInstr
    BaseInstr --> WaitUntil
    WaitUntil --> PostProcess
    PostProcess --> ConsoleExp
    PostProcess --> LogfireAPI["Logfire API /v1/traces"]
```

Sources: [packages/logfire-cf-workers/src/index.ts:80-106](), [packages/logfire-cf-workers/src/index.ts:137-149](), [packages/logfire-cf-workers/README.md:85-100]()

## Implementation Mapping

The following diagram maps high-level Cloudflare concepts to specific code entities within the SDK.

```mermaid
graph LR
    subgraph "Cloudflare Entities"
        CF_Worker["Cloudflare Worker"]
        CF_DO["Durable Object"]
        CF_Tail["Tail Worker"]
        CF_Env["Environment Variables"]
    end

    subgraph "Code Entities"
        instrumentInProcess["instrumentInProcess()"]
        instrumentDO["instrumentDO()"]
        exportTail["exportTailEventsToLogfire()"]
        getInProcessConfig["getInProcessConfig()"]
        TailWorkerExporter["TailWorkerExporter"]
    end

    CF_Worker --- instrumentInProcess
    CF_DO --- instrumentDO
    CF_Tail --- exportTail
    CF_Env --- getInProcessConfig
    CF_Tail --- TailWorkerExporter
```

Sources: [packages/logfire-cf-workers/src/index.ts:32-34](), [packages/logfire-cf-workers/src/index.ts:118-130](), [docs/packages/cloudflare.md:78-82]()

## Runtime Constraints and Requirements

### Node.js Compatibility
Cloudflare Workers must have the `nodejs_compat` compatibility flag enabled to support the OpenTelemetry dependencies used by Logfire [docs/packages/cloudflare.md:16-28]().

### Header Capture
By default, request and response headers are **not** captured. Users must explicitly opt-in via the `fetch` and `handlers` configuration options [packages/logfire-cf-workers/README.md:55-78]().

```ts
export default instrument(handler, {
  handlers: {
    fetch: {
      captureHeaders: {
        request: ['x-request-id'],
        response: ['content-type'],
      },
    },
  },
})
```

### Scrubbing
Scrubbing is configured during instrumentation. If `config.scrubbing` is provided, `configureLogfireApi` is called to set the global scrubbing behavior [packages/logfire-cf-workers/src/index.ts:74-78]().

Sources: [packages/logfire-cf-workers/src/index.ts:74-78](), [packages/logfire-cf-workers/README.md:55-78](), [docs/packages/cloudflare.md:16-28]()

---

# Page: @pydantic/otel-cf-workers

# @pydantic/otel-cf-workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/otel-cf-workers/CHANGELOG.md](packages/otel-cf-workers/CHANGELOG.md)
- [packages/otel-cf-workers/README.md](packages/otel-cf-workers/README.md)
- [packages/otel-cf-workers/package.json](packages/otel-cf-workers/package.json)
- [packages/otel-cf-workers/src/config.ts](packages/otel-cf-workers/src/config.ts)
- [packages/otel-cf-workers/src/index.ts](packages/otel-cf-workers/src/index.ts)
- [packages/otel-cf-workers/src/instrumentation/d1.ts](packages/otel-cf-workers/src/instrumentation/d1.ts)
- [packages/otel-cf-workers/src/instrumentation/kv.ts](packages/otel-cf-workers/src/instrumentation/kv.ts)
- [packages/otel-cf-workers/src/types.ts](packages/otel-cf-workers/src/types.ts)
- [packages/otel-cf-workers/test/instrumentation/do.test.ts](packages/otel-cf-workers/test/instrumentation/do.test.ts)
- [packages/otel-cf-workers/test/instrumentation/fetch.test.ts](packages/otel-cf-workers/test/instrumentation/fetch.test.ts)
- [packages/otel-cf-workers/test/instrumentation/service.test.ts](packages/otel-cf-workers/test/instrumentation/service.test.ts)

</details>



The `@pydantic/otel-cf-workers` package provides a low-level OpenTelemetry SDK implementation specifically optimized for the Cloudflare Workers edge runtime. While `@pydantic/logfire-cf-workers` offers a high-level wrapper for Logfire users, this package serves as the foundational instrumentation layer that handles the unique constraints of the Workers environment, such as the lack of a persistent event loop and the requirement for the `nodejs_compat` flag [packages/otel-cf-workers/README.md:3-25]().

## Architecture and Design

The SDK is designed as an ESM-only package that adapts standard OpenTelemetry concepts (Providers, SpanProcessors, and Exporters) to the serverless execution model of Cloudflare Workers [packages/otel-cf-workers/README.md:8-11]().

### Data Flow and Lifecycle
In a standard Node.js environment, spans are often buffered and exported in the background. In Cloudflare Workers, the runtime may terminate the process as soon as a response is sent. To prevent data loss, this SDK integrates with the `ExecutionContext` (via `ctx.waitUntil`) to ensure that spans are exported before the worker shuts down [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:45-51]().

The following diagram illustrates how the SDK intercepts Worker triggers and manages the telemetry lifecycle:

**Worker Instrumentation Lifecycle**
```mermaid
graph TD
    Trigger["Trigger (Request, Queue, Scheduled, DO)"] --> Handler["Instrumented Handler"]
    Handler --> SDK["@pydantic/otel-cf-workers SDK"]
    SDK --> Config["parseConfig()"]
    Config --> Tracer["Tracer (startActiveSpan)"]
    
    subgraph "Instrumentation Modules"
        Tracer --> KV["KV Instrumentation"]
        Tracer --> D1["D1 Instrumentation"]
        Tracer --> DO["Durable Object Instrumentation"]
        Tracer --> Fetch["Fetch/Cache Instrumentation"]
    end
    
    Tracer --> Processor["BatchTraceSpanProcessor"]
    Processor --> Exporter["OTLPExporter / Custom Exporter"]
    Exporter --> WaitUntil["ctx.waitUntil(export)"]
    WaitUntil --> Cloudflare["Cloudflare Runtime Shutdown"]
```
Sources: [packages/otel-cf-workers/src/config.ts:33-80](), [packages/otel-cf-workers/src/types.ts:92-97](), [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:45-51]()

## Core Configuration

Configuration is handled via the `TraceConfig` interface, which allows for dynamic initialization based on the environment and the specific trigger (e.g., a specific HTTP request or a scheduled event) [packages/otel-cf-workers/src/types.ts:52-74]().

### Configuration Resolution
The `parseConfig` function transforms user-provided options into a `ResolvedTraceConfig`. If a simple `ExporterConfig` is provided, the SDK automatically wraps it in a `BatchTraceSpanProcessor` [packages/otel-cf-workers/src/config.ts:33-80]().

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Sampler** | Supports head sampling (ratio-based) and tail sampling (function-based) | `SamplingConfig` [src/types.ts:42-45]() |
| **Exporter** | OTLP-based exporter or custom `SpanExporter` implementation | `ExporterConfig` [src/types.ts:10]() |
| **Propagator** | Defaults to `W3CTraceContextPropagator` for distributed tracing | `propagator` [src/config.ts:65]() |
| **ID Generator** | Defaults to `RandomIdGenerator` | `idGenerator` [src/config.ts:71]() |

Sources: [packages/otel-cf-workers/src/config.ts:33-80](), [packages/otel-cf-workers/src/types.ts:1-90]()

## Cloudflare Binding Instrumentation

A key feature of this package is the automatic instrumentation of Cloudflare-specific bindings using Proxy-based wrappers defined in `wrap.js`.

### KV (Key-Value Storage)
The KV instrumentation captures operations like `get`, `put`, `list`, and `delete`. It extracts metadata such as `db.cf.kv.cache_ttl` and `db.cf.kv.list_limit` as span attributes [packages/otel-cf-workers/src/instrumentation/kv.ts:10-69]().

### D1 (SQL Database)
The D1 instrumentation (experimental) tracks SQL queries and batch operations. It maps D1 metadata (rows read/written, duration) to OpenTelemetry semantic conventions [packages/otel-cf-workers/src/instrumentation/d1.ts:15-40]().

**Binding Instrumentation Map**
```mermaid
classDiagram
    class KVNamespace {
        +get(key)
        +put(key, value)
        +list()
    }
    class D1Database {
        +prepare(sql)
        +batch(statements)
        +exec(sql)
    }
    class DurableObject {
        +fetch(request)
        +alarm()
    }

    KVNamespace <.. instrumentKV : Proxies
    D1Database <.. instrumentD1 : Proxies
    DurableObject <.. instrumentDOClass : Wraps Methods

    instrumentKV ..> KVAttributes : Extracts metadata
    instrumentD1 ..> ATTR_DB_QUERY_TEXT : Captures SQL
    instrumentDOClass ..> waitUntil : Schedules Export
```
Sources: [packages/otel-cf-workers/src/instrumentation/kv.ts:119-128](), [packages/otel-cf-workers/src/instrumentation/d1.ts:144-156](), [packages/otel-cf-workers/src/instrumentation/do.ts:9-10]()

## Durable Objects Instrumentation

Durable Objects (DO) require a different instrumentation pattern than standard Workers. Instead of wrapping a handler object, developers wrap the DO class using `instrumentDOClass` [packages/otel-cf-workers/README.md:73-100]().

Key characteristics:
- **Method Wrapping**: Automatically instruments `fetch`, `alarm`, and custom class methods [packages/otel-cf-workers/test/instrumentation/do.test.ts:130-166]().
- **State Integration**: Uses the DO `state.waitUntil` to ensure spans generated within the DO are exported correctly [packages/otel-cf-workers/test/instrumentation/do.test.ts:150-166]().
- **RPC Support**: Handles binding for `RpcProperty` to ensure telemetry is captured during inter-object communication [packages/otel-cf-workers/CHANGELOG.md:140-145]().

## Fetch and Header Capture

The SDK provides granular control over HTTP telemetry via `FetchHandlerConfig` and `FetcherConfig`.

### Header Capture Logic
By default, the SDK does not capture request/response headers to avoid leaking sensitive data like `Authorization` or `Cookie`. Users must opt-in using:
- **String Arrays**: Case-insensitive matching of specific headers [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:80-92]().
- **Predicates**: Functions that return a boolean based on the header name [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:108-121]().
- **Boolean `true`**: Captures all headers (use with caution) [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:94-106]().

Captured headers are stored as arrays in attributes like `http.request.header.<name>` to support repeated headers (e.g., `Set-Cookie`) [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:158-170]().

Sources: [packages/otel-cf-workers/CHANGELOG.md:7-11](), [packages/otel-cf-workers/src/instrumentation/fetch.ts:10-14](), [packages/otel-cf-workers/test/instrumentation/fetch.test.ts:53-170]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [docs/get-started.md](docs/get-started.md)
- [docs/nav.json](docs/nav.json)
- [docs/packages/logfire.md](docs/packages/logfire.md)
- [docs/packages/node.md](docs/packages/node.md)
- [docs/reference/api.md](docs/reference/api.md)
- [docs/reference/environment-variables.md](docs/reference/environment-variables.md)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-node/src/__test__/logfireConfig.test.ts](packages/logfire-node/src/__test__/logfireConfig.test.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)

</details>



This document provides comprehensive guidance on configuring Logfire JavaScript SDKs across different runtime environments. It covers authentication, regional endpoints, service metadata, scrubbing options, and runtime-specific setup procedures. For information on the core API methods available after configuration, see [API Reference](#5). For details on runtime-specific SDK features beyond configuration, see [Core Packages](#3).

## Overview

Configuration in Logfire JavaScript SDKs follows a flexible pattern that supports both environment variables and programmatic configuration. The configuration system handles:

- **Authentication**: Token-based authentication with the Logfire backend.
- **Regional Selection**: Automatic or explicit selection of US/EU endpoints.
- **Service Metadata**: Identification of service name, version, and deployment environment.
- **Data Scrubbing**: Pattern-based redaction of sensitive information.
- **Runtime Integration**: OpenTelemetry SDK setup tailored to each environment (Node.js, Browser, Cloudflare Workers).

Sources: [docs/configuration.md:1-13](), [packages/logfire-node/src/logfireConfig.ts:53-176]()

## Configuration Sources and Precedence

```mermaid
graph TB
    ENV_VARS["Environment Variables<br/>LOGFIRE_TOKEN<br/>LOGFIRE_BASE_URL<br/>LOGFIRE_MIN_LEVEL<br/>LOGFIRE_SEND_TO_LOGFIRE"]
    LOCAL_CREDS["Local Credentials<br/>.logfire/logfire_credentials.json<br/>(Node.js only)"]
    PROG_CONFIG["Programmatic Configuration<br/>configure() options<br/>instrument() options"]
    DEFAULTS["Default Values<br/>US region<br/>Default scrubbing patterns<br/>OTEL_* Fallbacks"]
    
    RESOLUTION["Configuration Resolution"]
    
    DEFAULTS -->|"Lowest priority"| RESOLUTION
    LOCAL_CREDS -->|"Fallback for Token"| RESOLUTION
    ENV_VARS -->|"Medium priority"| RESOLUTION
    PROG_CONFIG -->|"Highest priority"| RESOLUTION
    
    RESOLUTION --> FINAL["Final Configuration<br/>Applied to OpenTelemetry"]
```

**Configuration Precedence (highest to lowest):**

| Priority | Source | Example |
|----------|--------|---------|
| 1 | Programmatic options | `configure({ serviceName: '...' })` |
| 2 | Logfire Environment variables | `LOGFIRE_SERVICE_NAME=...` |
| 3 | OTEL Environment variables | `OTEL_SERVICE_NAME=...` |
| 4 | Local project credentials | `.logfire/logfire_credentials.json` (Node only) |

Sources: [docs/configuration.md:44-64](), [packages/logfire-node/src/logfireConfig.ts:153-162](), [packages/logfire-node/src/__test__/logfireConfig.test.ts:193-201]()

## Authentication and Token Management

### Token Resolution (Node.js)

In Node.js, the SDK attempts to find a token in the following order:
1. Explicit `token` option in `configure()` [packages/logfire-node/src/logfireConfig.ts:169]().
2. `LOGFIRE_TOKEN` environment variable [packages/logfire-node/src/logfireConfig.ts:167]().
3. Local project credentials written by the CLI in `.logfire/logfire_credentials.json` [docs/configuration.md:58-62]().

### Token Structure and Regions

Logfire tokens typically encode the region (e.g., `us` or `eu`). If a `baseUrl` is not explicitly provided, the SDK infers the regional endpoint from the token [docs/configuration.md:64-65]().

| Region | Base URL |
|--------|----------|
| `us` | `https://logfire-us.pydantic.dev` |
| `eu` | `https://logfire-eu.pydantic.dev` |

**Note for Browser:** The browser SDK must not receive a raw token. Instead, configure a `traceUrl` pointing to a backend proxy [packages/logfire-browser/src/index.ts:162]().

Sources: [docs/configuration.md:47-82](), [packages/logfire-node/src/logfireConfig.ts:164-169]()

## Service Metadata

Service metadata identifies your application in the Logfire backend using OpenTelemetry resource attributes.

| Option | Env Var | OTEL Env Var | Resource Attribute |
|--------|---------|--------------|--------------------|
| `serviceName` | `LOGFIRE_SERVICE_NAME` | `OTEL_SERVICE_NAME` | `service.name` |
| `serviceVersion` | `LOGFIRE_SERVICE_VERSION` | `OTEL_SERVICE_VERSION` | `service.version` |
| `environment` | `LOGFIRE_ENVIRONMENT` | N/A | `deployment.environment.name` |

Sources: [docs/configuration.md:16-45](), [packages/logfire-node/src/sdk.ts:12-24]()

## Minimum Level Filtering

Use `minLevel` to suppress low-severity manual Logfire telemetry before spans or logs are created. This is separate from console output filtering.

```typescript
logfire.configure({
  minLevel: 'warning', // Accepts 'trace', 'debug', 'info', 'notice', 'warning', 'error', 'fatal'
  serviceName: 'checkout-api',
});
```

- **Node.js**: Also reads `LOGFIRE_MIN_LEVEL` [docs/reference/environment-variables.md:20]().
- **Filtering**: Applies to log helpers (`info`, `error`, etc.) and `reportError`. `span()` and `instrument()` are only filtered if an explicit level is provided to the call [docs/configuration.md:135-143]().

Sources: [docs/configuration.md:117-143](), [packages/logfire-node/src/logfireConfig.ts:114-120]()

## Node.js Configuration

### SDK Initialization

The Node.js SDK configures the `NodeSDK` from OpenTelemetry, including auto-instrumentation and exporters for traces, logs, and metrics.

```mermaid
graph TD
    INIT["logfire.configure()"]
    CONFIG["logfireConfig Object"]
    SDK_START["sdk.ts: start()"]
    
    INIT --> CONFIG
    CONFIG --> SDK_START
    
    SDK_START --> TRACE["logfireSpanProcessor"]
    SDK_START --> LOGS["logfireLogRecordProcessor"]
    SDK_START --> METRICS["periodicMetricReader"]
    SDK_START --> AUTO["getNodeAutoInstrumentations"]
```

### Automatic Instrumentation

To use auto-instrumentation, call `configure()` in a separate file (e.g., `instrumentation.ts`) and load it via the `--import` (Node 20+) or `--require` flag.

```typescript
// instrumentation.ts
import * as logfire from '@pydantic/logfire-node';

logfire.configure({
  serviceName: 'my-app',
  nodeAutoInstrumentations: {
    '@opentelemetry/instrumentation-http': { enabled: true },
  }
});
```

Sources: [docs/packages/node.md:59-87](), [packages/logfire-node/src/sdk.ts:5-10]()

## Browser Configuration

The browser SDK requires a `traceUrl` (usually a proxy) and sets up browser-specific resource attributes like `user_agent.original` and `browser.language`.

```typescript
import { configure } from '@pydantic/logfire-browser';

configure({
  traceUrl: '/api/logfire-proxy',
  serviceName: 'frontend',
  instrumentations: [/* list of instrumentations */],
});
```

**Key Options:**
- `contextManager`: Defaults to `StackContextManager`. Can be overridden with `ZoneContextManager` for Angular [packages/logfire-browser/src/index.ts:80-82]().
- `resourceAttributes`: Custom attributes for the browser session [packages/logfire-browser/src/index.ts:132-136]().

Sources: [packages/logfire-browser/src/index.ts:53-163](), [docs/configuration.md:49]()

## Scrubbing Configuration

Logfire provides a `LogfireAttributeScrubber` to redact sensitive data from attributes.

```typescript
configure({
  scrubbing: {
    extraPatterns: ['ssn', 'credit_card'],
    callback: (path, value) => {
      if (path.includes('password')) return '***';
      return value;
    }
  }
});
```

- **Default Patterns**: Includes `password`, `token`, `secret`, `api_key`, `auth`, `credit` [docs/configuration.md:111]().
- **Disabling**: Set `scrubbing: false` to disable redaction [packages/logfire-node/src/logfireConfig.ts:147]().

Sources: [docs/configuration.md:111](), [packages/logfire-browser/src/index.ts:128-130]()

## Environment Variables Reference

| Variable | Node | Browser | CF Workers | Purpose |
|----------|------|---------|------------|---------|
| `LOGFIRE_TOKEN` | Yes | No | Yes | Write token for authentication |
| `LOGFIRE_API_KEY` | Yes | No | No | Key for Managed Variables/Evals |
| `LOGFIRE_BASE_URL` | Yes | No | Yes | Override API endpoint |
| `LOGFIRE_MIN_LEVEL` | Yes | No | No | Filter manual telemetry |
| `LOGFIRE_CONSOLE` | Yes | No | No | Enable console output (`true`) |
| `LOGFIRE_ENVIRONMENT` | Yes | No | Yes | Set `deployment.environment.name` |
| `LOGFIRE_TRACE_SAMPLE_RATE` | Yes | No | No | Probabilistic head sampling (0-1) |

Sources: [docs/reference/environment-variables.md:1-72](), [packages/logfire-node/src/logfireConfig.ts:18-176]()

## Child Pages

- [Environment Variables](#4.1) — Detailed list of all supported variables and their precedence.
- [CLI Reference](#4.2) — Documentation for the `npx logfire` tool for authentication and project management.

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get-started.md](docs/get-started.md)
- [docs/reference/api.md](docs/reference/api.md)
- [docs/reference/environment-variables.md](docs/reference/environment-variables.md)
- [packages/logfire-node/src/__test__/logfireConfig.test.ts](packages/logfire-node/src/__test__/logfireConfig.test.ts)

</details>



This page documents the environment variables supported by the Logfire JavaScript SDKs. Environment variables provide a mechanism for configuring the SDK without modifying code, which is essential for managing secrets like tokens and adjusting behavior across different deployment environments (e.g., staging vs. production).

## Overview of Support

The SDK packages handle environment variables differently based on the constraints of their respective runtimes:

*   **`@pydantic/logfire-node`**: Full support for `process.env` and local credential files.
*   **`@pydantic/logfire-cf-workers`**: Reads from the Worker's `env` object provided during initialization.
*   **`@pydantic/logfire-browser`**: **No support** for environment variables due to security risks (exposing tokens in client-side code). Browser configuration must be performed via code-level options.

### Precedence Rules

When a configuration value is defined in multiple places, the SDK follows this order of precedence (highest to lowest):

1.  **Code Configuration**: Options passed explicitly to `configure()` or `instrument()`.
2.  **Logfire Environment Variables**: Variables prefixed with `LOGFIRE_*`.
3.  **OpenTelemetry Environment Variables**: Variables prefixed with `OTEL_*` (used as fallbacks).
4.  **Local Credentials**: Values read from `.logfire/logfire_credentials.json` (Node.js only).

Sources: [docs/reference/environment-variables.md:29-30](), [packages/logfire-node/src/__test__/logfireConfig.test.ts:193-201]()

---

## Node.js Environment Variables

The Node.js SDK (`@pydantic/logfire-node`) automatically reads from `process.env` during the `configure()` call.

### Primary Variables

| Variable | Purpose |
| :--- | :--- |
| `LOGFIRE_TOKEN` | The write token used to authenticate and send telemetry to Logfire. |
| `LOGFIRE_API_KEY` | API key for platform-level features such as Remote Managed Variables. |
| `LOGFIRE_SERVICE_NAME` | Identifies the service in the Logfire UI. |
| `LOGFIRE_SERVICE_VERSION` | The version of the service being monitored. |
| `LOGFIRE_ENVIRONMENT` | The deployment environment (e.g., `production`, `staging`). |
| `LOGFIRE_BASE_URL` | Overrides the default Logfire API endpoint (useful for proxies or on-prem). |
| `LOGFIRE_TRACE_SAMPLE_RATE` | A float between `0` and `1` for head-based sampling. |

### Behavior Control Variables

| Variable | Purpose |
| :--- | :--- |
| `LOGFIRE_CONSOLE` | Set to `true` to enable span/log printing to the Node console. |
| `LOGFIRE_MIN_LEVEL` | Minimum Logfire level (`trace` to `fatal`) to emit. |
| `LOGFIRE_SEND_TO_LOGFIRE` | If set to `if-token-present`, telemetry is only sent if a token is found. |
| `LOGFIRE_DISTRIBUTED_TRACING` | Set to `false` to ignore incoming W3C Trace Context headers. |
| `LOGFIRE_CREDENTIALS_DIR` | Custom directory to search for `logfire_credentials.json`. |

### OpenTelemetry Fallbacks

If Logfire-specific variables are missing, the SDK checks standard OTel variables:
*   `OTEL_SERVICE_NAME` (Fallback for `LOGFIRE_SERVICE_NAME`)
*   `OTEL_SERVICE_VERSION` (Fallback for `LOGFIRE_SERVICE_VERSION`)

Sources: [docs/reference/environment-variables.md:12-27](), [packages/logfire-node/src/__test__/logfireConfig.test.ts:18-28](), [packages/logfire-node/src/__test__/logfireConfig.test.ts:144-158]()

---

## Cloudflare Workers Environment Variables

In Cloudflare Workers, environment variables are accessed via the `env` object passed to the Worker's `fetch` handler. The `@pydantic/logfire-cf-workers` package extracts these values during the `instrument()` process.

| Variable | Purpose |
| :--- | :--- |
| `LOGFIRE_TOKEN` | Write token for the Worker exporter. Should be stored as a **Secret**. |
| `LOGFIRE_ENVIRONMENT` | Deployment environment metadata. |
| `LOGFIRE_BASE_URL` | Override for the Logfire API base URL. |

Sources: [docs/reference/environment-variables.md:50-54]()

---

## Configuration Data Flow

The following diagram illustrates how the Node.js SDK resolves configuration by merging environment variables with code-level options.

### Diagram: Node.js Configuration Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        ENV["Environment Variables"]
        CODE["Code Configuration"]
        FILE["Credentials File"]
    end

    subgraph "Code Entity Space"
        PROC["process.env"]
        CONF_CALL["configure(options)"]
        RESOLVE_CRED["resolveCredentialsDir()"]
        LOGFIRE_CONF["logfireConfig (Object)"]
        API_CONF["logfireApiConfig (Object)"]
    end

    PROC -->|Reads LOGFIRE_TOKEN| LOGFIRE_CONF
    PROC -->|Reads OTEL_SERVICE_NAME| LOGFIRE_CONF
    CONF_CALL -->|Overrides ENV| LOGFIRE_CONF
    RESOLVE_CRED -->|Reads .logfire/logfire_credentials.json| LOGFIRE_CONF
    
    LOGFIRE_CONF -->|Propagates minLevel/jsonSchema| API_CONF
```
Sources: [packages/logfire-node/src/__test__/logfireConfig.test.ts:10-11](), [packages/logfire-node/src/__test__/logfireConfig.test.ts:106-124](), [packages/logfire-node/src/__test__/logfireConfig.test.ts:186-191]()

---

## Technical Details

### Log Level Parsing
The `LOGFIRE_MIN_LEVEL` variable is case-insensitive. It supports the following string values: `trace`, `debug`, `info`, `notice`, `warning`, `error`, or `fatal`. Numeric strings are not supported and will trigger a `console.warn`.

Sources: [docs/reference/environment-variables.md:32-34]()

### Local Credentials Search
When `LOGFIRE_TOKEN` is not provided in the environment or code, the Node.js SDK looks for a file named `logfire_credentials.json`.
1.  It checks the directory specified by `LOGFIRE_CREDENTIALS_DIR`.
2.  If unset, it defaults to the `.logfire` directory in the current working directory.
This file is typically generated by the CLI command `npx logfire auth`.

Sources: [docs/reference/environment-variables.md:41-44](), [docs/get-started.md:25-32]()

### Generic OTLP Support
For environments where a specific Logfire SDK is not used (like Deno or generic Vercel OTel integrations), standard OpenTelemetry environment variables can be used to point telemetry at Logfire:

| Variable | Example Value |
| :--- | :--- |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `https://logfire-api.pydantic.dev` |
| `OTEL_EXPORTER_OTLP_HEADERS` | `Authorization=your-write-token` |

Sources: [docs/reference/environment-variables.md:66-71]()

### Cloudflare Worker Integration Entity Map
This diagram shows how environment variables provided by the Cloudflare runtime are ingested by the SDK entities.

```mermaid
graph LR
    subgraph "Cloudflare Runtime"
        W_ENV["env (Object)"]
    end

    subgraph "Code Entity Space (@pydantic/logfire-cf-workers)"
        INST["instrument(handler, config)"]
        TAIL_EXP["exportTailEventsToLogfire(events, env)"]
        CF_EXPORT["LogfireCloudflareConsoleSpanExporter"]
    end

    W_ENV -->|Passed to| INST
    W_ENV -->|Passed to| TAIL_EXP
    INST -->|Extracts LOGFIRE_TOKEN| CF_EXPORT
```
Sources: [docs/reference/api.md:136-140](), [docs/reference/environment-variables.md:48-54]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get-started.md](docs/get-started.md)
- [docs/reference/api.md](docs/reference/api.md)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/environment-variables.md](docs/reference/environment-variables.md)
- [packages/logfire-api/src/cli/authClient.ts](packages/logfire-api/src/cli/authClient.ts)
- [packages/logfire-api/src/cli/client.test.ts](packages/logfire-api/src/cli/client.test.ts)
- [packages/logfire-api/src/cli/client.ts](packages/logfire-api/src/cli/client.ts)
- [packages/logfire-api/src/cli/commands/auth.ts](packages/logfire-api/src/cli/commands/auth.ts)

</details>



The `logfire` package includes a Node.js-only command-line interface (CLI) used for authentication, project management, and environment setup. It is designed to bridge the gap between local development and the Logfire platform by managing credentials and local project configurations.

## Overview and Purpose

The CLI tool, typically invoked via `npx logfire`, provides a suite of commands to manage the developer lifecycle with Logfire [docs/reference/cli.md:6-12](). It handles:
- **Authentication**: Managing user-level tokens stored globally on the machine.
- **Project Configuration**: Selecting or creating Logfire projects for local Node.js applications.
- **Token Management**: Generating read-only tokens for programmatic access.
- **Diagnostic Info**: Inspecting the current SDK and runtime environment.

### Command Execution Flow

The CLI interacts with the Logfire API using a specialized `LogfireApiClient` and manages credentials via the `UserTokenCollection` class.

```mermaid
graph TD
    CLI["npx logfire [command]"] --> Parser["Argument Parser"]
    Parser --> Context["CliContext (homeDir, fetch, prompt)"]
    Context --> Cmd["Command Handler (e.g., runAuthCommand)"]
    
    subgraph "Data Access Layer"
        Cmd --> Creds["UserTokenCollection (TOML storage)"]
        Cmd --> API["LogfireApiClient (v1/ API calls)"]
    end
    
    API --> Backend["Logfire Backend (pydantic.dev)"]
    Creds --> Disk["~/.logfire/default.toml"]
```
**Sources:** [packages/logfire-api/src/cli/commands/auth.ts:8-49](), [packages/logfire-api/src/cli/client.ts:63-75](), [packages/logfire-api/src/cli/credentials.ts:3-7]()

---

## Global Options

The CLI supports global flags that affect the target environment and API behavior across all commands [docs/reference/cli.md:28-33]().

| Option | Description |
| :--- | :--- |
| `--version` | Prints the CLI version, Node.js version, and platform details. |
| `--region <region>` | Selects a data region (`us` or `eu`). |
| `--base-url <url>` | Overrides the API endpoint (e.g., for self-hosted instances). Mutually exclusive with `--region`. |
| `--data-dir <dir>` | Specifies a custom directory for local project credentials (default: `.logfire`). |

**Sources:** [docs/reference/cli.md:28-33](), [docs/reference/cli.md:79-79]()

---

## Command Reference

### `auth` and `auth logout`
Used to authenticate a machine with the Logfire platform. It initiates a device-code flow, opening a browser for the user to sign in [packages/logfire-api/src/cli/commands/auth.ts:35-43]().

- **Implementation**: `runAuthCommand` calls `requestDeviceCode` to get a `frontend_auth_url` and then calls `pollForToken` until the user completes the login [packages/logfire-api/src/cli/commands/auth.ts:37-45]().
- **Storage**: Tokens are stored in `~/.logfire/default.toml` [docs/reference/cli.md:49-50]().
- **Logout**: `runLogout` removes the token for the specified `baseUrl` from the global collection [packages/logfire-api/src/cli/commands/auth.ts:51-60]().

### `projects`
Manages the relationship between a local directory and a Logfire project.

- `projects list`: Fetches available projects via `LogfireApiClient.getUserProjects()` [packages/logfire-api/src/cli/client.ts:85-87]().
- `projects use [name]`: Generates a write token for an existing project and saves it to `.logfire/logfire_credentials.json` [docs/reference/cli.md:65-77]().
- `projects new [name]`: Creates a new project via `LogfireApiClient.createNewProject()` and initializes local credentials [packages/logfire-api/src/cli/client.ts:89-105]().

### `read-tokens`
Generates read-only tokens for programmatic access to project data.
- **Command**: `npx logfire read-tokens --project <org>/<project> create`
- **Logic**: Calls `LogfireApiClient.createReadToken()`, which hits the `/v1/organizations/.../read-tokens` endpoint [packages/logfire-api/src/cli/client.ts:115-121]().

### `whoami`, `clean`, and `info`
- `whoami`: Displays the current authenticated user and the project resolved from the local environment [docs/reference/cli.md:83-87]().
- `clean`: Deletes the `.logfire/` directory containing local credentials [docs/reference/cli.md:89-95]().
- `info`: Prints diagnostic information about the SDK version and runtime [docs/reference/cli.md:24-24]().

**Sources:** [docs/reference/cli.md:14-24](), [packages/logfire-api/src/cli/client.ts:77-121]()

---

## Credential Management

Logfire uses a tiered credential resolution system. The CLI is the primary tool for managing these credentials on disk.

### Credential Hierarchy and Code Entities

The following diagram illustrates how the CLI entities relate to the filesystem and the `LogfireApiClient`.

```mermaid
classDiagram
    class UserTokenCollection {
        +authFile: string
        +getToken(baseUrl)
        +addToken(baseUrl, token)
        +logout(baseUrl)
    }
    class LogfireApiClient {
        +baseUrl: string
        +headers: { Authorization: string }
        +getUserProjects()
        +createWriteToken()
    }
    class LocalCredentials {
        <<File>>
        .logfire/logfire_credentials.json
    }
    class GlobalCredentials {
        <<File>>
        ~/.logfire/default.toml
    }

    UserTokenCollection ..> GlobalCredentials : "Reads/Writes TOML"
    LogfireApiClient --> UserTokenCollection : "Uses token for Auth header"
    CLI_Projects_Command ..> LocalCredentials : "Writes project token"
```
**Sources:** [packages/logfire-api/src/cli/credentials.ts:3-7](), [packages/logfire-api/src/cli/client.ts:63-75](), [docs/reference/cli.md:77-77]()

### Storage Locations

1.  **Global User Auth**: Stored in `~/.logfire/default.toml`. This file is shared with the Python Logfire SDK and contains user-level tokens for various regions [docs/reference/cli.md:49-50]().
2.  **Local Project Auth**: Stored in `.logfire/logfire_credentials.json` within your project root. This file contains the `LOGFIRE_TOKEN` for a specific project [docs/reference/cli.md:77-77]().

### Integration with `@pydantic/logfire-node`

The Node.js SDK automatically looks for these credentials if no token is provided in code or environment variables:
1.  Checks `LOGFIRE_TOKEN` environment variable [docs/reference/environment-variables.md:14-14]().
2.  Checks `.logfire/logfire_credentials.json` in the current working directory [docs/reference/environment-variables.md:41-44]().
3.  The directory can be overridden using the `LOGFIRE_CREDENTIALS_DIR` environment variable [docs/reference/environment-variables.md:25-25]().

> [!WARNING]
> **Browser Safety**: Local credential files and the CLI are Node-only. Browser applications should never use these tokens directly. Instead, use a backend proxy via the `traceUrl` configuration [docs/reference/cli.md:98-99]().

**Sources:** [docs/reference/environment-variables.md:41-45](), [docs/get-started.md:25-32]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/README.md](packages/logfire-api/README.md)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-node/README.md](packages/logfire-node/README.md)

</details>



This page provides comprehensive API documentation for the core `logfire` package (formerly `@pydantic/logfire-api`). The `logfire` package is runtime-agnostic and provides the foundational logging and span management APIs that are extended by platform-specific SDKs.

For detailed information about specific API categories:
- Logging convenience functions: see [Logging Methods](#5.1)
- Span creation and lifecycle management: see [Span Creation and Management](#5.2)  
- Error reporting functionality: see [Error Reporting](#5.3)

For configuration and setup instructions, see [Configuration and Setup](#4).

## Overview

The `logfire` package exports a minimal, focused API surface that wraps OpenTelemetry span creation and management. All exports are designed to be runtime-agnostic, with platform-specific behavior handled by the SDK packages (`@pydantic/logfire-node`, `@pydantic/logfire-browser`, `@pydantic/logfire-cf-workers`).

```mermaid
graph TB
    subgraph "User-Facing API"
        ConvenienceLogs["Convenience Log Functions<br/>trace(), debug(), info(),<br/>notice(), warning(),<br/>error(), fatal()"]
        GenericLog["Generic log() Function"]
        SpanManagement["Span Management<br/>span(), startSpan()"]
        ErrorReporting["reportError()"]
    end
    
    subgraph "Core Types"
        Level["Level Constants<br/>Trace=1, Debug=5,<br/>Info=9, Notice=10,<br/>Warning=13, Error=17,<br/>Fatal=21"]
        LogOptions["LogOptions Interface<br/>level, log, parentSpan, tags"]
        LogFireLevel["LogFireLevel Type"]
    end
    
    subgraph "Internal Processing"
        StartSpan["startSpan()<br/>Creates span without context"]
        Formatter["logfireFormatWithExtras()<br/>Template parsing"]
        Scrubber["AttributeScrubber<br/>Sensitive data removal"]
        Serializer["serializeAttributes()<br/>Type conversion"]
    end
    
    subgraph "OpenTelemetry Layer"
        OTelTracer["logfireApiConfig.tracer<br/>@opentelemetry/api Tracer"]
        OTelSpan["Span Object<br/>startSpan(), startActiveSpan()"]
    end
    
    ConvenienceLogs --> GenericLog
    GenericLog --> StartSpan
    SpanManagement --> StartSpan
    ErrorReporting --> StartSpan
    
    StartSpan --> Formatter
    Formatter --> Scrubber
    Scrubber --> Serializer
    Serializer --> OTelTracer
    
    OTelTracer --> OTelSpan
    
    Level -.->|"Used by"| ConvenienceLogs
    LogOptions -.->|"Accepted by"| ConvenienceLogs
    LogOptions -.->|"Accepted by"| SpanManagement
```

**Sources:** [packages/logfire-api/src/index.ts:1-231](), [packages/logfire-api/src/levels.ts:1-27]()

## Level Constants

The `Level` object defines numeric severity levels that map to OpenTelemetry log severity values. These constants are used throughout the API to specify log severity.

| Constant | Value | Description |
|----------|-------|-------------|
| `Level.Trace` | 1 | Finest-grained informational events |
| `Level.Debug` | 5 | Detailed debug information |
| `Level.Info` | 9 | General informational messages |
| `Level.Notice` | 10 | Normal but significant conditions |
| `Level.Warning` | 13 | Warning conditions |
| `Level.Error` | 17 | Error conditions |
| `Level.Fatal` | 21 | Critical conditions causing termination |

```mermaid
graph LR
    Trace["Level.Trace<br/>value: 1"]
    Debug["Level.Debug<br/>value: 5"]
    Info["Level.Info<br/>value: 9"]
    Notice["Level.Notice<br/>value: 10"]
    Warning["Level.Warning<br/>value: 13"]
    Error["Level.Error<br/>value: 17"]
    Fatal["Level.Fatal<br/>value: 21"]
    
    Trace -->|"Increasing Severity"| Debug
    Debug --> Info
    Info --> Notice
    Notice --> Warning
    Warning --> Error
    Error --> Fatal
```

**Sources:** [packages/logfire-api/src/levels.ts:1-27](), [packages/logfire-api/src/index.ts:28-29]()

## Core Functions

### Logging Functions

The following convenience functions create log spans (spans without children) at specific severity levels:

| Function | Level | Description |
|----------|-------|-------------|
| `trace(message, attributes?, options?)` | `Level.Trace` | Trace-level logging |
| `debug(message, attributes?, options?)` | `Level.Debug` | Debug-level logging |
| `info(message, attributes?, options?)` | `Level.Info` | Info-level logging |
| `notice(message, attributes?, options?)` | `Level.Notice` | Notice-level logging |
| `warning(message, attributes?, options?)` | `Level.Warning` | Warning-level logging |
| `error(message, attributes?, options?)` | `Level.Error` | Error-level logging |
| `fatal(message, attributes?, options?)` | `Level.Fatal` | Fatal-level logging |

All convenience functions delegate to the generic `log()` function with the appropriate level set. See [Logging Methods](#5.1) for detailed documentation.

**Sources:** [packages/logfire-api/src/index.ts:326-368](), [README.md:48-56]()

### Generic Log Function

```typescript
function log(
  message: string,
  attributes?: Record<string, unknown>,
  options?: LogOptions
): void
```

Creates a log span (a span marked with `log: true` that cannot have children) and immediately ends it. This is the underlying implementation for all convenience log functions.

**Sources:** [packages/logfire-api/src/index.ts:318-324]()

### Span Management Functions

```typescript
function startSpan(
  msgTemplate: string,
  attributes?: Record<string, unknown>,
  options?: LogOptions
): Span
```

Creates a new OpenTelemetry `Span` without setting it on context. The returned span must be manually ended by calling `span.end()`. See [Span Creation and Management](#5.2) for details.

```typescript
function span<R>(
  msgTemplate: string,
  options: {
    attributes?: Record<string, unknown>;
    callback: (span: Span) => R;
    level?: LogFireLevel;
    parentSpan?: Span;
    tags?: string[];
  }
): R

function span<R>(
  msgTemplate: string,
  attributes: Record<string, unknown>,
  options: LogOptions,
  callback: (span: Span) => R
): R
```

Creates a span, executes a callback within that span's context, and automatically ends the span when the callback completes. Supports both synchronous and asynchronous callbacks. See [Span Creation and Management](#5.2) for details.

**Sources:** [packages/logfire-api/src/index.ts:241-316](), [README.md:173-184]()

### Error Reporting

```typescript
function reportError(
  message: string,
  error: Exception,
  attributes?: Attributes,
  options?: ReportErrorOptions
): void
```

Reports an error to Logfire by creating a span with error-level severity, capturing the error's message and stack trace using OpenTelemetry semantic conventions. See [Error Reporting](#5.3) for details.

**Sources:** [packages/logfire-api/src/index.ts:370-403](), [packages/logfire-api/README.md:124-138]()

## Types and Interfaces

### LogFireLevel

```typescript
type LogFireLevel = 1 | 5 | 9 | 10 | 13 | 17 | 21
```

A union type representing valid log level values. Derived from the `Level` constants.

**Sources:** [packages/logfire-api/src/levels.ts:29]()

### LogOptions

```typescript
export interface LogOptions {
  /**
   * The log level for the span.
   * Defaults to Level.Info.
   */
  level?: LogFireLevel
  /**
   * Set to true to indicate that this span is a log. logs don't have child spans.
   */
  log?: true
  /**
   * Set a span started with `startSpan` as parentSpan to create a child span.
   */
  parentSpan?: Span
  /**
   * Tags to add to the span.
   */
  tags?: string[]
}
```

Options interface accepted by log and span creation functions. The `log` property marks a span as a log entry (preventing child spans), while `parentSpan` enables manual parent-child relationships.

**Sources:** [packages/logfire-api/src/index.ts:58-85]()

## Configuration Exports

The package re-exports configuration functions and utilities from internal modules:

### From logfireApiConfig Module

- `configureLogfireApi(config: LogfireApiConfigOptions)` - Configures the global logfire API state.
- `logfireApiConfig` - Singleton configuration object containing tracer and scrubber.
- `resolveBaseUrl(token?: string)` - Determines API base URL from token (US/EU region detection).
- `resolveSendToLogfire(options)` - Determines whether to send telemetry.

### From AttributeScrubber Module

- `LogfireAttributeScrubber` - Class for removing sensitive data from attributes.
- `NoopAttributeScrubber` - Default scrubber that does nothing.

### From ULIDGenerator Module

- `ULIDGenerator` - Utilities for generating ULIDs used in internal tracking.

```mermaid
graph TB
    subgraph "Exported Configuration API"
        ConfigureAPI["configureLogfireApi()"]
        GlobalConfig["logfireApiConfig<br/>singleton"]
        ResolveURL["resolveBaseUrl()"]
        ResolveSend["resolveSendToLogfire()"]
    end
    
    subgraph "AttributeScrubber Exports"
        Scrubber["LogfireAttributeScrubber<br/>class"]
        NoopScrubber["NoopAttributeScrubber"]
    end
    
    subgraph "ULIDGenerator Exports"
        ULID["ULIDGenerator<br/>class"]
    end
    
    subgraph "Internal State"
        TracerInstance["Tracer instance<br/>from @opentelemetry/api"]
        ScrubberInstance["Scrubber instance<br/>applied to all spans"]
    end
    
    ConfigureAPI --> GlobalConfig
    GlobalConfig --> TracerInstance
    GlobalConfig --> ScrubberInstance
    
    Scrubber -.->|"Creates"| ScrubberInstance
    NoopScrubber -.->|"Default"| ScrubberInstance
```

**Sources:** [packages/logfire-api/src/index.ts:30-56](), [packages/logfire-api/src/logfireApiConfig.ts:1-135]()

## Attribute Processing Pipeline

All attributes passed to logging and span functions flow through a processing pipeline before being sent to OpenTelemetry:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "logfire.info()<br/>or span()"
    participant Formatter as "logfireFormatWithExtras()"
    participant Scrubber as "LogfireAttributeScrubber"
    participant Serializer as "serializeAttributes()"
    participant OTel as "OTel Span"

    User->>API: "User {id} logged in"<br/>{id: 123, password: 'secret'}
    
    API->>Formatter: msgTemplate, attributes
    Note over Formatter: Extract template variables<br/>'{id}' → extra attributes
    Formatter->>Scrubber: attributes + extraAttributes
    
    Note over Scrubber: Pattern matching:<br/>password → '[Scrubbed due to password]'
    Scrubber->>Serializer: scrubbed attributes
    
    Note over Serializer: Type conversion:<br/>BigInt → string<br/>Date → ISO string
    Serializer->>OTel: serialized attributes
    
    Note over OTel: Adds special keys:<br/>logfire.msg_template<br/>logfire.msg<br/>logfire.level<br/>logfire.tags
```

**Key Attributes Added by Pipeline:**

| Attribute Key | Constant Reference | Description |
|---------------|--------------------|-------------|
| `logfire.msg_template` | `ATTRIBUTES_MESSAGE_TEMPLATE_KEY` | Original message template with `{placeholder}` syntax |
| `logfire.msg` | `ATTRIBUTES_MESSAGE_KEY` | Formatted message with placeholders replaced |
| `logfire.level` | `ATTRIBUTES_LEVEL_KEY` | Numeric severity level (1-21) |
| `logfire.tags` | `ATTRIBUTES_TAGS_KEY` | Array of string tags |
| `logfire.span_type` | `ATTRIBUTES_SPAN_TYPE_KEY` | Either `"log"` or `"span"` |

**Sources:** [packages/logfire-api/src/index.ts:241-260](), [packages/logfire-api/src/constants.ts:1-35](), [packages/logfire-api/src/formatter.ts:1-40]()

## Usage Patterns

### Basic Logging with Attributes

```typescript
import * as logfire from 'logfire';

logfire.info('User {userId} logged in', {
  userId: 123,
  sessionId: 'abc-def',
});
```

The message template uses `{userId}` syntax, which extracts `userId` from attributes and formats the message.

**Sources:** [README.md:48-56]()

### Creating Nested Spans

```typescript
import * as logfire from 'logfire';

await logfire.span('parent operation', async (parentSpan) => {
  logfire.info('nested operation 1');
  logfire.info('nested operation 2');
});
```

The `span()` function automatically manages the span lifecycle and context propagation.

**Sources:** [README.md:173-184]()

### Manual Span Management

```typescript
import * as logfire from 'logfire';

const mySpan = logfire.startSpan('manual parent span');

logfire.info('child span', {}, { parentSpan: mySpan });

mySpan.end(); // Must manually end the span
```

Use `startSpan()` when you need explicit control over span lifecycle, such as for spans that cross function boundaries.

**Sources:** [packages/logfire-api/README.md:191-206]()

### Error Reporting

```typescript
import * as logfire from 'logfire';

try {
  throw new Error('Something went wrong');
} catch (error) {
  logfire.reportError('Operation failed', error, {
    operation: 'data-processing',
  });
}
```

The `reportError()` function captures the error's stack trace and sets the span status to ERROR.

**Sources:** [packages/logfire-api/README.md:124-138]()

## Type Definitions Summary

```mermaid
classDiagram
    class Level {
        +Trace: 1
        +Debug: 5
        +Info: 9
        +Notice: 10
        +Warning: 13
        +Error: 17
        +Fatal: 21
    }
    
    class LogOptions {
        +level?: LogFireLevel
        +log?: true
        +parentSpan?: Span
        +tags?: string[]
    }
    
    class LogFireLevel {
        <<type>>
        1 | 5 | 9 | 10 | 13 | 17 | 21
    }
    
    class ReportErrorOptions {
        +parentSpan?: Span
        +tags?: string[]
    }
    
    Level --|> LogFireLevel : "values are"
    LogOptions --> LogFireLevel : "uses"
    LogOptions --> Span : "references"
    ReportErrorOptions --> Span : "references"
```

**Sources:** [packages/logfire-api/src/index.ts:58-103](), [packages/logfire-api/src/levels.ts:1-29]()

---

# Page: Logging Methods

# Logging Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/src/constants.ts](packages/logfire-api/src/constants.ts)
- [packages/logfire-api/src/formatter.ts](packages/logfire-api/src/formatter.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-api/src/logfireApiConfig.ts](packages/logfire-api/src/logfireApiConfig.ts)
- [packages/logfire-cf-workers/src/OtlpTransformerTypes.ts](packages/logfire-cf-workers/src/OtlpTransformerTypes.ts)

</details>



This document provides comprehensive reference documentation for the logging methods provided by the core `logfire` package. These methods offer convenient APIs for creating log entries at various severity levels, including `trace()`, `debug()`, `info()`, `notice()`, `warning()`, `error()`, and `fatal()`, as well as the generic `log()` function.

For information about creating spans with lifecycle management, see [Span Creation and Management](5.2). For error reporting with exception capture, see [Error Reporting](5.3).

## Overview

The `logfire` package provides seven convenience functions for logging at predefined severity levels, plus a generic `log()` function that accepts a custom level parameter. All logging methods are thin wrappers around the span creation system, creating spans marked with the `'log'` type that are automatically closed immediately after creation.

These methods share a common signature and behavior:

- Accept a message template string with optional attribute placeholders.
- Accept an attributes object for structured data.
- Accept optional configuration via `LogOptions` [packages/logfire-api/src/index.ts:58-85]().
- Process attributes through scrubbing and serialization.
- Create OpenTelemetry spans with appropriate metadata.
- Return immediately (spans are auto-closed).

Sources: [packages/logfire-api/src/index.ts:155-185](), [packages/logfire-api/src/index.ts:58-85]()

## Log Levels

The package defines seven standard log levels with associated numeric values, represented in the `Level` constant object [packages/logfire-api/src/levels.ts:1-21]().

| Level     | Numeric Value | Constant          | Use Case                                |
|-----------|---------------|-------------------|-----------------------------------------|
| Trace     | 1             | `Level.Trace`     | Most verbose debugging information      |
| Debug     | 5             | `Level.Debug`     | Debugging information                   |
| Info      | 9             | `Level.Info`      | General informational messages          |
| Notice    | 10            | `Level.Notice`    | Notable events (more important than Info) |
| Warning   | 13            | `Level.Warning`   | Warning conditions                      |
| Error     | 17            | `Level.Error`     | Error conditions                        |
| Fatal     | 21            | `Level.Fatal`     | Critical errors causing termination     |

### Natural Language to Code Entity Space: Log Levels
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Trace Level"]
        L2["Debug Level"]
        L3["Info Level"]
        L4["Notice Level"]
        L5["Warning Level"]
        L6["Error Level"]
        L7["Fatal Level"]
    end

    subgraph "Code Entity Space (packages/logfire-api/src/levels.ts)"
        Level["const Level"]
        Level --> Trace["Trace: 1"]
        Level --> Debug["Debug: 5"]
        Level --> Info["Info: 9"]
        Level --> Notice["Notice: 10"]
        Level --> Warning["Warning: 13"]
        Level --> Error["Error: 17"]
        Level --> Fatal["Fatal: 21"]
    end

    L1 -.-> Trace
    L2 -.-> Debug
    L3 -.-> Info
    L4 -.-> Notice
    L5 -.-> Warning
    L6 -.-> Error
    L7 -.-> Fatal
```

Sources: [packages/logfire-api/src/index.ts:28](), [packages/logfire-api/src/levels.ts:1-21]()

## Logging Function Hierarchy

All logging convenience functions internally delegate to the generic `log()` function, which in turn uses the span creation system.

### Natural Language to Code Entity Space: Logging Data Flow
```mermaid
graph TD
    subgraph "Public API (packages/logfire-api/src/index.ts)"
        trace["trace()"]
        debug["debug()"]
        info["info()"]
        notice["notice()"]
        warning["warning()"]
        error["error()"]
        fatal["fatal()"]
        log["log(message, attributes, options)"]
    end
    
    subgraph "Internal Processing"
        startSpan["startSpan()"]
        formatter["logfireFormatWithExtras()"]
        scrubber["LogfireAttributeScrubber"]
        serializer["serializeAttributes()"]
        otelTracer["logfireApiConfig.tracer.startSpan()"]
    end
    
    trace --> log
    debug --> log
    info --> log
    notice --> log
    warning --> log
    error --> log
    fatal --> log
    
    log --> startSpan
    
    startSpan --> formatter
    startSpan --> scrubber
    startSpan --> serializer
    startSpan --> otelTracer
```

Sources: [packages/logfire-api/src/index.ts:400-435](), [packages/logfire-api/src/index.ts:240-280]()

## The Generic log() Function

The `log()` function is the base implementation for all level-specific logging methods. It accepts an optional `level` parameter in its options argument.

**Function Signature:**
```typescript
function log(
  message: string, 
  attributes: Record<string, unknown> = {}, 
  options: LogOptions = {}
): void
```

**Implementation:**
The function creates a span marked as a log entry (not a regular span) and immediately closes it. The key difference from regular spans is the `log: true` option, which sets the `ATTRIBUTES_SPAN_TYPE_KEY` to `'log'` [packages/logfire-api/src/index.ts:58-76](), indicating this is a point-in-time event rather than a duration-based span.

Sources: [packages/logfire-api/src/index.ts:392-398](), [packages/logfire-api/src/index.ts:76]()

## Level-Specific Logging Functions

Each level-specific function is a convenience wrapper that calls `log()` with a predefined level:

*   **trace()**: Logs at `Level.Trace` (value: 1). [packages/logfire-api/src/index.ts:412-414]()
*   **debug()**: Logs at `Level.Debug` (value: 5). [packages/logfire-api/src/index.ts:400-402]()
*   **info()**: Logs at `Level.Info` (value: 9). [packages/logfire-api/src/index.ts:404-406]()
*   **notice()**: Logs at `Level.Notice` (value: 10). [packages/logfire-api/src/index.ts:428-430]()
*   **warning()**: Logs at `Level.Warning` (value: 13). [packages/logfire-api/src/index.ts:432-434]()
*   **error()**: Logs at `Level.Error` (value: 17). This does not capture stack traces; use `reportError()` for exceptions. [packages/logfire-api/src/index.ts:416-418]()
*   **fatal()**: Logs at `Level.Fatal` (value: 21). [packages/logfire-api/src/index.ts:420-422]()

Sources: [packages/logfire-api/src/index.ts:400-435]()

## Parameters

### message (required)
**Type:** `string`
The message template string. May contain placeholders like `{userId}` which are extracted into attributes. The original template is stored in `logfire.msg_template` [packages/logfire-api/src/constants.ts:9](), while the formatted result is in `logfire.msg` [packages/logfire-api/src/constants.ts:10]().

### attributes (optional)
**Type:** `Record<string, unknown>`
Key-value data. These are scrubbed via `LogfireAttributeScrubber` [packages/logfire-api/src/AttributeScrubber.ts:101]() and serialized via `serializeAttributes()` [packages/logfire-api/src/serializeAttributes.ts:13]().

### options (optional)
**Type:** `LogOptions` [packages/logfire-api/src/index.ts:58-85]()
*   **level**: Override the log level.
*   **parentSpan**: Link the log to an existing OpenTelemetry `Span`.
*   **tags**: `string[]` added to `logfire.tags` [packages/logfire-api/src/constants.ts:8]().

Sources: [packages/logfire-api/src/index.ts:58-85](), [packages/logfire-api/src/constants.ts:6-10]()

## Data Flow

The following diagram illustrates the internal sequence when a logging function is invoked:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant LogFunc as "info/debug/etc."
    participant GenLog as "log()"
    participant StartSpan as "startSpan()"
    participant Formatter as "ChunksFormatter"
    participant Scrubber as "LogfireAttributeScrubber"
    participant Tracer as "OTel Tracer"

    App->>LogFunc: info('User {id} login', {id: 123})
    LogFunc->>GenLog: log(message, attrs, {level: Level.Info})
    GenLog->>StartSpan: startSpan(message, attrs, {log: true})
    StartSpan->>Formatter: ChunksFormatter.chunks()
    Note over Formatter: Interpolates {id} into message
    StartSpan->>Scrubber: scrubValue()
    Note over Scrubber: Removes sensitive data
    StartSpan->>Tracer: startSpan()
    Tracer-->>StartSpan: OTel Span
    StartSpan-->>GenLog: Span
    GenLog->>Tracer: span.end()
    GenLog-->>App: void
```

Sources: [packages/logfire-api/src/index.ts:240-330](), [packages/logfire-api/src/formatter.ts:23-36](), [packages/logfire-api/src/AttributeScrubber.ts:101]()

## Usage Examples

### Basic and Structured Logging
```typescript
import * as logfire from '@pydantic/logfire-node'

// Basic
logfire.info('Server started')

// Structured with template
logfire.info('User {userId} performed {action}', { 
  userId: 'user_123', 
  action: 'checkout',
  cart_value: 99.50 
})
```

### With Tags and Parent Spans
```typescript
logfire.span('request-handler', {}, {}, (span) => {
  logfire.debug('Processing step 1', { detail: '...' }, { 
    parentSpan: span,
    tags: ['internal', 'high-priority'] 
  })
})
```

Sources: [examples/express/app.ts:41-44](), [packages/logfire-api/src/index.test.ts:34-50]()

---

# Page: Span Creation and Management

# Span Creation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/src/constants.ts](packages/logfire-api/src/constants.ts)
- [packages/logfire-api/src/formatter.ts](packages/logfire-api/src/formatter.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-api/src/logfireApiConfig.ts](packages/logfire-api/src/logfireApiConfig.ts)
- [packages/logfire-cf-workers/src/OtlpTransformerTypes.ts](packages/logfire-cf-workers/src/OtlpTransformerTypes.ts)

</details>



This document describes the span creation and lifecycle management APIs provided by the Logfire JavaScript SDK. Spans are the fundamental building blocks of distributed tracing, representing individual units of work or events within your application.

**Scope**: This page covers the `startSpan()` and `span()` methods for creating and managing spans. For logging convenience methods (`info()`, `debug()`, `error()`, etc.), see [Logging Methods](5.1). For error-specific span creation, see [Error Reporting](5.3).

## Span Creation Methods

The Logfire SDK provides two primary methods for creating spans, each serving different use cases:

| Method | Lifecycle | Context Propagation | Use Case |
|--------|-----------|-------------------|----------|
| `startSpan()` | Manual (`span.end()` required) | No automatic activation | Fine-grained control, complex scenarios, manual parent-child relationships |
| `span()` | Automatic (callback-based) | Automatic activation and propagation | Standard instrumentation, clean scope management, automatic nesting |

Both methods are exported from `logfire-api` and available in all environment-specific SDKs.

Sources: [packages/logfire-api/src/index.ts:28-30](), [packages/logfire-api/src/index.ts:58-85]()

## Method Signatures and Overloads

### startSpan()

```mermaid
graph LR
    subgraph "startSpan_Signature"
        Input["startSpan(msgTemplate, attributes?, options?)"]
        Input --> Processing["Processing Pipeline"]
        Processing --> Output["Returns: OpenTelemetry Span"]
    end
    
    subgraph "Options_Parameter"
        Opts["LogOptions"]
        Opts --> Level["level?: LogFireLevel"]
        Opts --> Log["log?: true"]
        Opts --> Parent["parentSpan?: Span"]
        Opts --> Tags["tags?: string[]"]
    end
    
    Input --> Opts
    
    subgraph "Returns_Behavior"
        Output --> Manual["Caller must call span.end()"]
        Output --> NoContext["Span NOT set on context"]
        Output --> NoActivation["Nested calls don't auto-detect parent"]
    end
```

The `startSpan()` function creates a new OpenTelemetry span without modifying the current context. This provides maximum control but requires manual lifecycle management.

**Parameters**:
- `msgTemplate` (string): Message template with placeholder syntax (e.g., `"User {user_id} logged in"`)
- `attributes` (Record<string, unknown>): Key-value pairs for span attributes
- `options` (LogOptions): Configuration object with optional fields:
  - `level`: Log level (defaults to `Level.Info`) [packages/logfire-api/src/index.ts:72]()
  - `log`: If `true`, marks span as log-type (no child spans expected) [packages/logfire-api/src/index.ts:76]()
  - `parentSpan`: Explicitly set a parent span for hierarchy [packages/logfire-api/src/index.ts:80]()
  - `tags`: Array of string tags for categorization [packages/logfire-api/src/index.ts:84]()

**Return Value**: OpenTelemetry `Span` object that must be manually ended.

Sources: [packages/logfire-api/src/index.ts:58-85](), [packages/logfire-api/src/index.ts:581-610]()

### span()

The `span()` function provides overloaded signatures for different usage patterns, including object-based options and positional arguments. The callback-based approach automatically:
1. Creates the span
2. Sets it on context (activates it) [packages/logfire-api/src/index.ts:654-678]()
3. Executes the callback within that context
4. Detects Promise returns and waits for completion [packages/logfire-api/src/index.ts:669-676]()
5. Ends the span automatically

Sources: [packages/logfire-api/src/index.ts:627-681]()

## Span Creation Pipeline

Both `startSpan()` and `span()` execute spans through the same processing pipeline before delegation to OpenTelemetry:

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        MsgTemplate["Message Template<br/>'User {user_id} logged in'"]
        Attrs["Attributes<br/>{user_id: 123, role: 'admin'}"]
        Opts["Options<br/>{level: Level.Info, tags: ['auth']}"]
    end
    
    subgraph "Code_Entity_Space"
        Format["logfireFormatWithExtras()"]
        Scrubber["logfireApiConfig.scrubber"]
        Serialize["serializeAttributes()"]
        OTel["TheTraceAPI.startSpan()"]
        ActiveOTel["TheTraceAPI.startActiveSpan()"]
    end
    
    MsgTemplate --> Format
    Attrs --> Format
    Format --> Scrubber
    Scrubber --> Serialize
    Serialize --> Enrich["Add logfire.* Metadata"]
    Enrich --> Context["Resolve Parent Context"]
    
    Context --> Decision{"Which method?"}
    Decision -->|startSpan| OTel
    Decision -->|span| ActiveOTel
```

**Key Processing Steps**:

1. **Message Formatting**: `logfireFormatWithExtras()` parses the template and substitutes values using the `ChunksFormatter`. [packages/logfire-api/src/formatter.ts:23-36]()
2. **Attribute Scrubbing**: Applied via `logfireApiConfig.scrubber` to redact sensitive patterns. [packages/logfire-api/src/logfireApiConfig.ts:82]()
3. **Attribute Serialization**: `serializeAttributes()` converts complex objects into JSON strings, as OpenTelemetry only accepts primitives. [packages/logfire-api/src/logfireApiConfig.ts:14]()
4. **Enrichment**: Standard Logfire metadata keys (e.g., `logfire.msg`, `logfire.level_num`) are added. [packages/logfire-api/src/constants.ts:6-10]()
5. **Context Resolution**: If `parentSpan` is provided in `LogOptions`, it is used to create a new context. [packages/logfire-api/src/index.ts:592]()
6. **OpenTelemetry Delegation**: `startSpan` calls `tracer.startSpan`, while `span` calls `tracer.startActiveSpan`. [packages/logfire-api/src/index.ts:602](), [packages/logfire-api/src/index.ts:654]()

Sources: [packages/logfire-api/src/index.ts:581-681](), [packages/logfire-api/src/formatter.ts:23-36](), [packages/logfire-api/src/constants.ts:6-10]()

## Manual Span Lifecycle with startSpan()

Manual span creation requires explicit lifecycle management:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "startSpan()"
    participant OTel as "OpenTelemetry Tracer"
    
    App->>API: startSpan('operation', {key: 'value'})
    API->>API: logfireFormatWithExtras()
    API->>API: scrubber.scrubValue()
    API->>API: serializeAttributes()
    API->>OTel: tracer.startSpan(name, options, context)
    OTel-->>API: Span object
    API-->>App: Span object (NOT active)
    
    Note over App: Perform operations
    App->>App: span.end()
```

**Key Characteristics**:
- Span is created but **not** set on the active context. [packages/logfire-api/src/index.ts:602]()
- Subsequent spans created without explicit `parentSpan` option will **not** be children of this span.
- Caller **must** call `span.end()` to complete the span lifecycle.

Sources: [packages/logfire-api/src/index.ts:581-610]()

## Automatic Lifecycle with span()

The `span()` callback pattern provides automatic lifecycle management and context propagation:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "span()"
    participant OTel as "OpenTelemetry Tracer"
    participant Callback as "User Callback"
    
    App->>API: span('operation', {...}, callback)
    API->>OTel: tracer.startActiveSpan()
    OTel->>Callback: Execute callback(span)
    
    alt Callback returns Promise
        Callback-->>API: Promise
        API->>API: promise.finally(() => span.end())
    else Callback returns sync value
        Callback-->>API: value
        API->>API: span.end()
    end
```

**Promise Detection**: The SDK checks if the return value of the callback has a `.finally` method to handle both native and third-party (e.g., Zone.js) promises. [packages/logfire-api/src/index.ts:669-676]()

Sources: [packages/logfire-api/src/index.ts:627-681]()

## Parent-Child Span Relationships

Span hierarchies are established through OpenTelemetry's context propagation mechanism or the explicit `parentSpan` option.

**Parent Resolution Logic**:
If `parentSpan` is provided in `LogOptions`, the SDK creates a new context using `TheTraceAPI.setSpan`. Otherwise, it defaults to the active context. [packages/logfire-api/src/index.ts:592](), [packages/logfire-api/src/index.ts:652]()

**Hierarchy Rules**:
1. **Automatic Nesting**: Inside a `span()` callback, new spans automatically become children of the active span.
2. **Explicit Parent**: Passing `parentSpan` overrides any active context. [packages/logfire-api/src/index.ts:80]()
3. **Pending Spans**: In specific environments like Cloudflare Workers, "pending spans" may track the real parent ID using `ATTRIBUTES_PENDING_SPAN_REAL_PARENT_KEY`. [packages/logfire-api/src/constants.ts:17]()

Sources: [packages/logfire-api/src/index.ts:592](), [packages/logfire-api/src/index.ts:652](), [packages/logfire-api/src/constants.ts:17]()

## Span Attributes and Metadata

Every span created through Logfire's API is enriched with standardized attributes defined in `constants.ts`.

| Attribute Key | Code Constant | Description |
|---------------|---------------|-------------|
| `logfire.level_num` | `ATTRIBUTES_LEVEL_KEY` | Numeric log level (e.g., 9 for Info). [packages/logfire-api/src/constants.ts:6]() |
| `logfire.msg_template` | `ATTRIBUTES_MESSAGE_TEMPLATE_KEY` | The original message template. [packages/logfire-api/src/constants.ts:9]() |
| `logfire.msg` | `ATTRIBUTES_MESSAGE_KEY` | The formatted message. [packages/logfire-api/src/constants.ts:10]() |
| `logfire.span_type` | `ATTRIBUTES_SPAN_TYPE_KEY` | Classified as `"span"` or `"log"`. [packages/logfire-api/src/constants.ts:7]() |
| `logfire.tags` | `ATTRIBUTES_TAGS_KEY` | Array of deduplicated tags. [packages/logfire-api/src/constants.ts:8]() |

**Log Level Enum**:
Logfire uses a numeric level system: Trace (1), Debug (5), Info (9), Notice (10), Warning (13), Error (17), Fatal (21). [packages/logfire-api/src/levels.ts:1-9]()

Sources: [packages/logfire-api/src/constants.ts:1-22](), [packages/logfire-api/src/levels.ts:1-9]()

## Integration with OpenTelemetry Tracer

The Logfire SDK wraps the standard OpenTelemetry Tracer. The tracer instance is configured via `configureLogfireApi` and stored in the global `logfireApiConfig`. [packages/logfire-api/src/logfireApiConfig.ts:101-130]()

**Tracer Access**:
Spans are created using `logfireApiConfig.tracer`, which defaults to a tracer with the scope `'logfire'`. [packages/logfire-api/src/logfireApiConfig.ts:98]()

Sources: [packages/logfire-api/src/logfireApiConfig.ts:86-101](), [packages/logfire-api/src/index.ts:602]()

---

# Page: Error Reporting

# Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/src/fingerprint.test.ts](packages/logfire-api/src/fingerprint.test.ts)
- [packages/logfire-api/src/fingerprint.ts](packages/logfire-api/src/fingerprint.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)

</details>



## Purpose and Scope

This document describes the `reportError` method for capturing exceptions with full stack traces and error metadata in the Logfire JavaScript SDK. This method is specifically designed for reporting caught exceptions rather than general error-level logging. It leverages OpenTelemetry semantic conventions for exception reporting and includes advanced features like error fingerprinting for stable grouping.

## Overview

The `reportError` function provides a specialized mechanism for reporting exceptions to Logfire. Unlike the `error()` logging method which creates a simple log entry, `reportError()` captures the full exception context including stack traces, error messages, and sets the appropriate OpenTelemetry span status to indicate failure. It also integrates with the `canonicalizeError` system to generate stable fingerprints for error grouping.

**Sources:** [packages/logfire-api/src/index.ts:27-28](), [packages/logfire-api/src/index.ts:187-208]()

## Function Signature

```typescript
reportError(message: string, error: Error, extraAttributes?: Record<string, unknown>): void
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `message` | `string` | Yes | Descriptive message providing context about where/why the error occurred |
| `error` | `Error` | Yes | The Error object to report (must have `message` and `stack` properties) |
| `extraAttributes` | `Record<string, unknown>` | No | Additional attributes to attach to the error span (e.g., user IDs, request IDs) |

**Sources:** [packages/logfire-api/src/index.ts:191-208]()

## Error Reporting Data Flow

```mermaid
graph TB
    UserCode["User Code<br/>(try-catch block)"]
    reportError["reportError(message, error, extraAttributes)<br/>[packages/logfire-api/src/index.ts:191]"]
    fingerprint["computeFingerprint(error)<br/>[packages/logfire-api/src/fingerprint.ts:150]"]
    startSpan["startSpan()<br/>[packages/logfire-api/src/index.ts:61]"]
    
    subgraph "Attribute Processing"
        exceptionMsg["ATTR_EXCEPTION_MESSAGE<br/>error.message"]
        exceptionStack["ATTR_EXCEPTION_STACKTRACE<br/>error.stack"]
        fingerprintAttr["ATTRIBUTES_EXCEPTION_FINGERPRINT_KEY<br/>Stable hash"]
        extraAttrs["extraAttributes<br/>(user-provided)"]
        formatter["logfireFormatWithExtras()<br/>Message template processing"]
        scrubber["Attribute Scrubbing<br/>Sensitive data redaction"]
    end
    
    subgraph "OpenTelemetry Span Operations"
        createSpan["tracer.startSpan()<br/>Creates OTel span"]
        recordException["span.recordException(error)<br/>OTel exception recording"]
        setStatus["span.setStatus({code: ERROR})<br/>Marks span as failed"]
        endSpan["span.end()<br/>Completes span"]
    end
    
    subgraph "Span Attributes"
        levelAttr["logfire.level = Level.Error (17)"]
        spanTypeAttr["logfire.span_type = 'log'"]
        messageAttr["logfire.message"]
        templateAttr["logfire.message_template"]
    end
    
    UserCode --> reportError
    reportError --> fingerprint
    reportError --> exceptionMsg
    reportError --> exceptionStack
    reportError --> extraAttrs
    
    fingerprint --> fingerprintAttr
    exceptionMsg --> formatter
    exceptionStack --> formatter
    extraAttrs --> formatter
    
    formatter --> scrubber
    scrubber --> startSpan
    
    startSpan --> createSpan
    startSpan --> levelAttr
    startSpan --> spanTypeAttr
    startSpan --> messageAttr
    startSpan --> templateAttr
    fingerprintAttr --> startSpan
    
    createSpan --> recordException
    recordException --> setStatus
    setStatus --> endSpan
```

**Title:** reportError Function Execution Flow

**Sources:** [packages/logfire-api/src/index.ts:191-208](), [packages/logfire-api/src/index.ts:61-85](), [packages/logfire-api/src/fingerprint.ts:150-153]()

## Implementation Details

### Span Creation and Attributes

The `reportError` function creates a span through `startSpan` with the following attributes:

```typescript
{
  [ATTR_EXCEPTION_MESSAGE]: error.message ?? 'error',
  [ATTR_EXCEPTION_STACKTRACE]: error.stack,
  [ATTRIBUTES_EXCEPTION_FINGERPRINT_KEY]: computeFingerprint(error),
  ...extraAttributes,
  // Plus standard logfire attributes added by startSpan:
  [ATTRIBUTES_MESSAGE_TEMPLATE_KEY]: newTemplate,
  [ATTRIBUTES_MESSAGE_KEY]: formattedMessage,
  [ATTRIBUTES_LEVEL_KEY]: Level.Error, // Value: 17
  [ATTRIBUTES_SPAN_TYPE_KEY]: 'log'
}
```

The `ATTR_EXCEPTION_MESSAGE` and `ATTR_EXCEPTION_STACKTRACE` constants are imported from `@opentelemetry/semantic-conventions`, ensuring compatibility with the OpenTelemetry ecosystem.

**Sources:** [packages/logfire-api/src/index.ts:10](), [packages/logfire-api/src/index.ts:14-17](), [packages/logfire-api/src/index.ts:191-208]()

### Error Fingerprinting

To group similar errors into issues, Logfire computes a stable fingerprint using `computeFingerprint(error)`.

1.  **`canonicalizeError(error)`**: Generates a stable string representation of the error. It includes the error type, function names from stack frames (excluding line numbers for stability), and recursively handles `error.cause` and `AggregateError`. [packages/logfire-api/src/fingerprint.ts:94-140]()
2.  **`parseStackFrames(stack)`**: Parses V8/Node.js and Firefox stack formats to extract function and module names. [packages/logfire-api/src/fingerprint.ts:21-64]()
3.  **Hashing**: The canonical string is hashed using MurmurHash3 (128-bit) to produce a 32-character hex string. [packages/logfire-api/src/fingerprint.ts:150-153]()

**Sources:** [packages/logfire-api/src/fingerprint.ts:94-153]()

### OpenTelemetry Integration

After creating the span, `reportError` performs two critical OpenTelemetry operations:

1.  **`span.recordException(error)`**: Records the exception using OpenTelemetry's standard API, which may add exception events to the span. [packages/logfire-api/src/index.ts:206]()
2.  **`span.setStatus({ code: SpanStatusCode.ERROR })`**: Sets the span's status code to `ERROR` (Value: 2), marking it as a failed operation. [packages/logfire-api/src/index.ts:205]()

**Sources:** [packages/logfire-api/src/index.ts:205-207](), [packages/logfire-api/src/index.ts:2-8]()

## Comparison with Other Error Methods

```mermaid
graph LR
    subgraph "Error-Level Logging"
        errorFn["error(message, attributes, options)<br/>[packages/logfire-api/src/index.ts:171]"]
        fatalFn["fatal(message, attributes, options)<br/>[packages/logfire-api/src/index.ts:175]"]
    end
    
    subgraph "Exception Reporting"
        reportError2["reportError(message, error, extraAttributes)<br/>[packages/logfire-api/src/index.ts:191]"]
    end
    
    subgraph "Common Path"
        logFn["log() function<br/>[packages/logfire-api/src/index.ts:155]"]
        startSpan2["startSpan()<br/>[packages/logfire-api/src/index.ts:61]"]
    end
    
    errorFn --> logFn
    fatalFn --> logFn
    logFn --> startSpan2
    
    reportError2 --> startSpan2
    
    subgraph "reportError Specific"
        recordEx["span.recordException(error)"]
        setStatusErr["span.setStatus(ERROR)"]
        fingerprinting["computeFingerprint(error)"]
        exceptionAttrs["Exception semantic attributes"]
    end
    
    reportError2 --> exceptionAttrs
    reportError2 --> recordEx
    reportError2 --> setStatusErr
    reportError2 --> fingerprinting
```

**Title:** Error Reporting Methods Comparison

| Method | Level | Captures Stack Trace | Records Exception Event | Sets Error Status | Fingerprinting | Auto-Ends Span |
|--------|-------|---------------------|------------------------|-------------------|----------------|----------------|
| `reportError()` | `Level.Error` (17) | ✓ | ✓ | ✓ | ✓ | ✓ |
| `error()` | `Level.Error` (17) | ✗ | ✗ | ✗ | ✗ | ✓ |
| `fatal()` | `Level.Fatal` (21) | ✗ | ✗ | ✗ | ✗ | ✓ |

**Sources:** [packages/logfire-api/src/index.ts:155-185](), [packages/logfire-api/src/index.ts:191-208]()

## Usage Examples

### Reporting Errors with Cause (Structured Errors)

Logfire handles nested error causes, which are reflected in the fingerprint and the span attributes.

```typescript
app.use((err: Error, _req: Request, res: Response, _next: () => unknown) => {
  logfire.reportError(err.message, err, {
    demo: 'structured-error-cause',
    expectedAttributes: ['exception.cause', 'logfire.json_schema'],
  })
  res.status(500).send('An error occurred')
})
```

**Sources:** [examples/express/app.ts:54-61]()

### Manual Reporting in Try-Catch

```typescript
try {
  throw new Error('Database connection failed');
} catch (error) {
  logfire.reportError("Failed to connect to database", error as Error);
}
```

## Best Practices

### When to Use reportError

Use `reportError` when:
- You have caught an exception and want to report it with a full stack trace.
- You need the span to be marked as failed (`ERROR` status) for alerting and dashboarding.
- You want the error to be grouped with similar errors via fingerprinting.

### Adding Context with Extra Attributes

Always include relevant context in `extraAttributes` to help with debugging:
```typescript
logfire.reportError(
  "API call failed",
  error as Error,
  {
    endpoint: '/api/resource',
    method: 'POST',
    userId: currentUser.id
  }
);
```

**Sources:** [packages/logfire-api/src/index.ts:191-208]()

---

# Page: Integration Examples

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

# Page: Node.js Applications

# Node.js Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [docs/frameworks/express.md](docs/frameworks/express.md)
- [docs/packages/browser.md](docs/packages/browser.md)
- [docs/packages/cloudflare.md](docs/packages/cloudflare.md)
- [examples/express/CHANGELOG.md](examples/express/CHANGELOG.md)
- [examples/express/package.json](examples/express/package.json)
- [examples/nextjs-client-side-instrumentation/package.json](examples/nextjs-client-side-instrumentation/package.json)
- [examples/node/CHANGELOG.md](examples/node/CHANGELOG.md)
- [examples/node/index.ts](examples/node/index.ts)
- [examples/node/package.json](examples/node/package.json)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This page documents the integration of Logfire in Node.js server applications using the `@pydantic/logfire-node` package. It covers the `configure()` function, automatic instrumentation via `@opentelemetry/auto-instrumentations-node`, and server-specific features including process lifecycle management and Express.js integration.

For browser applications, see page 6.2. For Cloudflare Workers, see page 6.3. For Next.js applications, see page 6.4.

## Basic Node.js Integration

### Package Installation and Import

The `@pydantic/logfire-node` package provides the Node.js-specific SDK. It re-exports all APIs from the core `logfire` package and adds Node-specific configuration and automatic instrumentation capabilities.

**Installation:**
```sh
npm install @pydantic/logfire-node
```

The package is published as an ESM package [CLAUDE.md:116-117](). For basic scripts, ensure your `package.json` includes `"type": "module"` [examples/node/package.json:6]().

### Configuration with configure()

The `configure()` function initializes the Node.js SDK. It resolves configuration from options and environment variables, then starts the OpenTelemetry Node SDK with appropriate instrumentations and exporters.

**Basic Node.js Script Integration Diagram**

```mermaid
graph TB
    subgraph "Application Code [examples/node/index.ts]"
        Import["import * as logfire from '@pydantic/logfire-node'"]
        ConfigureCall["logfire.configure({ serviceName, ... })"]
        LogfireAPI["logfire.info(), logfire.span(), etc."]
    end
    
    subgraph "SDK Initialization Logic"
        ConfigFunc["configure(config: LogfireConfigOptions)"]
        ResolveConfig["Resolve process.env (LOGFIRE_TOKEN, etc.)"]
        NodeSDKInit["new NodeSDK({ instrumentations, spanProcessors })"]
        SDKStart["sdk.start()"]
    end
    
    subgraph "Instrumentation [examples/express/instrumentation.ts]"
        AutoInst["@opentelemetry/auto-instrumentations-node"]
        HTTPInst["@opentelemetry/instrumentation-http"]
        ExpressInst["@opentelemetry/instrumentation-express"]
    end
    
    Import --> ConfigureCall
    ConfigureCall --> ConfigFunc
    ConfigFunc --> ResolveConfig
    ResolveConfig --> NodeSDKInit
    NodeSDKInit --> SDKStart
    
    SDKStart --> AutoInst
    AutoInst --> HTTPInst
    AutoInst --> ExpressInst
    
    LogfireAPI -.-> SDKStart
```

The `configure()` function performs several steps:
1. Resolves configuration from `LogfireConfigOptions` and environment variables like `LOGFIRE_TOKEN` [CLAUDE.md:117-118]().
2. Sets up the `serviceName`, `serviceVersion`, and `environment` [examples/node/index.ts:4-10]().
3. Initializes OpenTelemetry auto-instrumentations, excluding noisy ones like `fs` by default.
4. Registers process event handlers for error reporting and graceful shutdown.

**Sources:** [examples/node/index.ts:1-10](), [CLAUDE.md:116-118]()

### Environment Variables

The Node.js SDK reads several environment variables to configure the runtime behavior without code changes:

| Variable | Purpose | Example |
|----------|---------|---------|
| `LOGFIRE_TOKEN` | Authentication write token | `'your-write-token'` |
| `LOGFIRE_SERVICE_NAME` | Service identifier | `'example-node-script'` |
| `LOGFIRE_ENVIRONMENT` | Deployment environment | `'production'`, `'staging'` |
| `LOGFIRE_CONSOLE` | Enable/disable console span exporter | `'true'`, `'false'` |
| `LOGFIRE_SEND_TO_LOGFIRE` | Enable/disable backend export | `'true'`, `'false'` |

**Sources:** [CLAUDE.md:117-118](), [examples/node/index.ts:1-10]()

### Example: Basic Script

The following example demonstrates a Node.js script using `@pydantic/logfire-node`. It uses `dotenv` to load environment variables and creates manual spans.

```ts
import 'dotenv/config'
import * as logfire from '@pydantic/logfire-node'

logfire.configure({
  serviceName: 'example-node-script',
  environment: 'staging',
})

logfire.span('Hello from Node.js', { 'attribute-key': 'value' }, (span) => {
  logfire.info('Inside a span')
})
```

**Sources:** [examples/node/index.ts:1-29]()

## Automatic Instrumentation

### Auto-Instrumentation Setup

Logfire leverages `@opentelemetry/auto-instrumentations-node` to automatically capture telemetry from popular libraries. In Node.js, this often requires the SDK to be initialized before the application code is loaded.

**Node.js Auto-Instrumentation Architecture**

```mermaid
graph TB
    subgraph "Node.js Process"
        Runtime["node --import ./instrumentation.ts app.ts"]
        InstFile["instrumentation.ts: logfire.configure()"]
        AppFile["app.ts: import express from 'express'"]
    end
    
    subgraph "@pydantic/logfire-node"
        SDK["OpenTelemetry NodeSDK"]
        Batcher["BatchSpanProcessor"]
    end
    
    subgraph "Instrumentations"
        HttpInst["@opentelemetry/instrumentation-http"]
        ExpressInst["@opentelemetry/instrumentation-express"]
    end
    
    Runtime --> InstFile
    InstFile --> SDK
    SDK --> HttpInst
    SDK --> ExpressInst
    InstFile --> AppFile
    
    HttpInst -.->|Patches| AppFile
    ExpressInst -.->|Patches| AppFile
```

**Sources:** [examples/express/package.json:8](), [docs/frameworks/express.md:20-27]()

## Express.js Integration

### Pre-Import Requirement

For frameworks like Express, Logfire must be configured before `express` is imported so that OpenTelemetry can patch the necessary internal methods.

**Instrumentation File Pattern:**
Create an `instrumentation.ts` file:
```ts
import * as logfire from '@pydantic/logfire-node'
import 'dotenv/config'

logfire.configure({
  serviceName: 'express-api',
})
```

**Application Code:**
```ts
import express from 'express'
import * as logfire from '@pydantic/logfire-node'

const app = express()

app.get('/rolldice', (_req, res) => {
  logfire.info('rolling dice')
  res.send('6')
})
```

**Running the Application:**
Use the `--import` flag (Node.js 20.6+) to ensure the instrumentation runs first:
```bash
node --import ./instrumentation.ts app.ts
```

**Sources:** [docs/frameworks/express.md:20-60](), [examples/express/package.json:8]()

### Error Reporting in Express

You can use `logfire.reportError()` within Express error-handling middleware to capture stack traces and associate them with the failing request.

```ts
app.use((err: Error, req: express.Request, res: express.Response, _next: () => unknown) => {
  logfire.reportError('express request failed', err, { path: req.path }, { tags: ['express'] })
  res.status(500).send('internal server error')
})
```

**Sources:** [docs/frameworks/express.md:48-51]()

## Advanced Usage

### Manual Span Management

While auto-instrumentation captures HTTP lifecycle events, you can manually create spans for business logic using `logfire.span()` or `logfire.startSpan()`.

```ts
const mySpan = logfire.startSpan('a manual parent span', { foo: 'foo' })
logfire.info('manual child span', {}, { parentSpan: mySpan })
mySpan.end()
```

**Sources:** [examples/node/index.ts:48-54]()

### Error Reporting

The `reportError` function is used to capture exceptions. It automatically extracts the error message and stack trace according to OpenTelemetry semantic conventions.

```ts
try {
  throw new Error('This is an error')
} catch (error) {
  logfire.reportError('An error occurred', error as Error)
}
```

**Sources:** [examples/node/index.ts:56-63]()

### Dependencies for Node.js Applications

A typical Node.js integration requires the following dependencies in `package.json`:

| Package | Role |
|---------|------|
| `@pydantic/logfire-node` | Primary SDK for Node.js |
| `logfire` | Core API (optional, re-exported by Node SDK) |
| `@opentelemetry/api` | OpenTelemetry standard API |
| `@opentelemetry/auto-instrumentations-node` | Automatic library patching |
| `dotenv` | Environment variable loading |

**Sources:** [examples/express/package.json:14-32](), [examples/node/package.json:22-26]()

---

# Page: Browser Applications

# Browser Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/browser/.gitignore](examples/browser/.gitignore)
- [examples/browser/README.md](examples/browser/README.md)
- [examples/browser/index.html](examples/browser/index.html)
- [examples/browser/src/main.ts](examples/browser/src/main.ts)
- [examples/browser/src/proxy.ts](examples/browser/src/proxy.ts)
- [examples/browser/src/vite-env.d.ts](examples/browser/src/vite-env.d.ts)
- [examples/browser/tsconfig.json](examples/browser/tsconfig.json)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)

</details>



This page demonstrates how to integrate Logfire in browser applications using the `@pydantic/logfire-browser` package. It covers automatic instrumentation for document load and user interactions, manual span creation, and configuration of trace export proxies.

The `@pydantic/logfire-browser` package extends the core `logfire` package with browser-specific capabilities:

- `WebTracerProvider` from `@opentelemetry/sdk-trace-web` for browser tracing [[packages/logfire-browser/src/index.ts:13]]().
- Integration with OpenTelemetry instrumentations for document load, fetch, and user interaction tracing [[packages/logfire-browser/src/index.ts:108]]().
- Browser resource attribute detection (language, user agent, platform) [[packages/logfire-browser/src/index.ts:202-218]]().
- Support for dynamic header generation for OTLP exports [[packages/logfire-browser/src/index.ts:157]]().
- `LogfireSpanProcessor` with optional console logging [[packages/logfire-browser/src/index.ts:60]]().

For shared API methods (`info()`, `span()`, `error()`), see page 5.1 (Logging Methods) and page 5.2 (Span Creation and Management).

## Package Architecture

The browser SDK integrates OpenTelemetry's web tracing capabilities with the Logfire backend through a CORS-enabled proxy.

### Component Flow

```mermaid
graph TB
    App["Browser Application"]
    
    Configure["configure()<br/>packages/logfire-browser/src/index.ts"]
    LogfireAPI["logfire.info()<br/>logfire.span()<br/>from logfire package"]
    
    WebAutoInst["getWebAutoInstrumentations()<br/>@opentelemetry/auto-instrumentations-web"]
    
    WebTracerProvider["WebTracerProvider<br/>@opentelemetry/sdk-trace-web"]
    RegisterInst["registerInstrumentations()<br/>@opentelemetry/instrumentation"]
    
    LogfireSpanProc["LogfireSpanProcessor<br/>packages/logfire-browser/src/LogfireSpanProcessor.ts"]
    OTLPExporter["OTLPTraceExporter<br/>@opentelemetry/exporter-trace-otlp-http"]
    
    ProxyServer["Proxy Server<br/>examples/browser/src/proxy.ts"]
    Backend["Logfire Backend<br/>v1/traces"]
    
    App --> Configure
    App --> LogfireAPI
    App --> WebAutoInst
    
    Configure --> WebTracerProvider
    Configure --> RegisterInst
    WebAutoInst --> RegisterInst
    
    WebTracerProvider --> LogfireSpanProc
    LogfireSpanProc --> OTLPExporter
    
    OTLPExporter --> ProxyServer
    ProxyServer --> Backend
```

**Sources:** [packages/logfire-browser/src/index.ts:178-251](), [examples/browser/src/main.ts:1-40](), [examples/browser/src/proxy.ts:23-33]()

### Key Components

| Component | Source | Responsibility |
|-----------|--------|---------------|
| `configure()` | [packages/logfire-browser/src/index.ts:178]() | Initializes `WebTracerProvider`, registers instrumentations, and configures the OTLP exporter. |
| `LogfireSpanProcessor` | [packages/logfire-browser/src/index.ts:60]() | Wraps span processing and optionally logs spans to the browser console. |
| `OTLPTraceExporter` | [packages/logfire-browser/src/index.ts:3]() | Standard OpenTelemetry exporter used to send spans to the configured `traceUrl`. |
| `WebTracerProvider` | [packages/logfire-browser/src/index.ts:13]() | Browser-specific tracer provider using `StackContextManager` and `ULIDGenerator`. |
| `getWebAutoInstrumentations()` | [examples/browser/src/main.ts:1]() | External utility to generate an array of web instrumentations. |

**Sources:** [packages/logfire-browser/src/index.ts:1-251](), [examples/browser/src/main.ts:1-23]()

## Configuration

### Basic Setup

The `configure()` function initializes the SDK. Unlike the Node.js SDK, it requires a `traceUrl` pointing to a CORS-enabled proxy endpoint, as browsers cannot directly send traces to the Logfire API due to security restrictions [[packages/logfire-browser/src/index.ts:162]]().

**Initialization Flow**

```mermaid
graph TD
    ConfigCall["logfire.configure(options)<br/>packages/logfire-browser/src/index.ts"]
    
    CreateResource["Create Resource<br/>resourceFromAttributes()"]
    
    CreateProvider["new WebTracerProvider<br/>idGenerator: ULIDGenerator"]
    
    CreateExporter["new OTLPTraceExporter<br/>url: options.traceUrl"]
    
    CreateProcessor["new LogfireSpanProcessor<br/>wraps BatchSpanProcessor"]
    
    AddProcessor["tracerProvider.addSpanProcessor()"]
    
    RegisterProvider["tracerProvider.register()"]
    
    RegisterInst["registerInstrumentations()"]
    
    ConfigCall --> CreateResource
    CreateResource --> CreateProvider
    ConfigCall --> CreateExporter
    CreateExporter --> CreateProcessor
    CreateProvider --> AddProcessor
    AddProcessor --> RegisterProvider
    RegisterProvider --> RegisterInst
```

**Sources:** [packages/logfire-browser/src/index.ts:178-251]()

### Configuration Options

The `LogfireConfigOptions` interface defines the available configuration parameters [[packages/logfire-browser/src/index.ts:66-163]]():

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `traceUrl` | `string` | **Yes** | Proxy endpoint URL for OTLP trace export. |
| `serviceName` | `string` | No | Service name (default: `'logfire-browser'`). |
| `serviceVersion` | `string` | No | Service version (default: `'0.0.1'`). |
| `environment` | `string` | No | Deployment environment (sets `deployment.environment.name`). |
| `instrumentations` | `(Instrumentation \| Instrumentation[])[]` | No | Array of OpenTelemetry instrumentations. |
| `traceExporterHeaders` | `() => Record<string, string>` | No | Function returning dynamic headers for each export request. |
| `batchSpanProcessorConfig` | `BufferConfig` | No | Configuration for `BatchSpanProcessor`. |
| `console` | `boolean` | No | Whether to log spans to the browser console. |
| `sampling` | `SamplingOptions` | No | Head and tail sampling configuration [[packages/logfire-browser/src/index.ts:117-126]](). |
| `diagLogLevel` | `DiagLogLevel` | No | Internal OTel diagnostic logging level. |

**Sources:** [packages/logfire-browser/src/index.ts:66-163]()

### Example: Basic Configuration with Auto-Instrumentation

```typescript
import { getWebAutoInstrumentations } from '@opentelemetry/auto-instrumentations-web';
import * as logfire from '@pydantic/logfire-browser';

logfire.configure({
  traceUrl: 'http://localhost:8989/client-traces',
  serviceName: 'my-service',
  serviceVersion: '0.1.0',
  instrumentations: [
    getWebAutoInstrumentations({
      '@opentelemetry/instrumentation-document-load': { enabled: true },
      '@opentelemetry/instrumentation-user-interaction': {
        eventNames: ['click'],
      },
    }),
  ],
  diagLogLevel: logfire.DiagLogLevel.ALL,
})
```

**Sources:** [examples/browser/src/main.ts:4-23]()

## Browser Resource Attributes

The SDK automatically collects browser-specific metadata during initialization to populate resource attributes.

### Resource Attribute Collection

```mermaid
graph TD
    Navigator["navigator object"]
    
    Lang["navigator.language"]
    UAData["navigator.userAgentData"]
    
    AttrLang["ATTR_BROWSER_LANGUAGE"]
    AttrBrands["ATTR_BROWSER_BRANDS"]
    AttrMobile["ATTR_BROWSER_MOBILE"]
    AttrPlatform["ATTR_BROWSER_PLATFORM"]
    
    Resource["Resource Attributes"]
    
    Navigator --> Lang
    Navigator --> UAData
    
    Lang --> AttrLang
    UAData --> AttrBrands
    UAData --> AttrMobile
    UAData --> AttrPlatform
    
    AttrLang --> Resource
    AttrBrands --> Resource
    AttrMobile --> Resource
    AttrPlatform --> Resource
```

**Sources:** [packages/logfire-browser/src/index.ts:201-218]()

The SDK captures:
- `ATTR_BROWSER_LANGUAGE`: The browser's language setting [[packages/logfire-browser/src/index.ts:202]]().
- `ATTR_BROWSER_BRANDS`, `ATTR_BROWSER_MOBILE`, `ATTR_BROWSER_PLATFORM`: Extracted from `navigator.userAgentData` if available [[packages/logfire-browser/src/index.ts:213-215]]().
- `ATTR_TELEMETRY_SDK_LANGUAGE`: Always set to `webjs` [[packages/logfire-browser/src/index.ts:205]]().

## Manual Span Creation

Browser applications use the standard `logfire` API for manual instrumentation.

### Example: Interaction Handling

```typescript
document.querySelector('button')?.addEventListener('click', () => {
  logfire.info('Button clicked!')
  
  logfire.span('fetch wrapper', {
    callback: async () => {
      return fetch('https://jsonplaceholder.typicode.com/posts/1')
    },
  })
})
```

**Sources:** [examples/browser/src/main.ts:25-31]()

Manual spans use the `ULIDGenerator` to ensure ID compatibility with the Logfire platform [[packages/logfire-browser/src/index.ts:54]]().

## Trace Export Proxy

Since browsers cannot directly access the Logfire API (due to CORS and secret management), a proxy server is required.

### Proxy Implementation Example

A simple Node.js proxy can be implemented using Express to forward traces with the necessary authentication tokens:

```typescript
// examples/browser/src/proxy.ts
app.post('/client-traces', async (req, res) => {
  const response = await fetch(logfireUrl, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: token, // LOGFIRE_TOKEN
    },
    body: JSON.stringify(req.body),
  })
  res.status(response.status).send(response.body)
})
```

**Sources:** [examples/browser/src/proxy.ts:23-33]()

### Dynamic Headers

If the proxy requires rotating tokens, use the `traceExporterHeaders` option to provide a function that is called for every export batch [[packages/logfire-browser/src/index.ts:157]]().

**Sources:** [packages/logfire-browser/src/index.ts:169-176]()

---

# Page: Cloudflare Workers

# Cloudflare Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cf-producer-worker/CHANGELOG.md](examples/cf-producer-worker/CHANGELOG.md)
- [examples/cf-producer-worker/package.json](examples/cf-producer-worker/package.json)
- [examples/cf-producer-worker/src/index.ts](examples/cf-producer-worker/src/index.ts)
- [examples/cf-tail-worker/CHANGELOG.md](examples/cf-tail-worker/CHANGELOG.md)
- [examples/cf-tail-worker/package.json](examples/cf-tail-worker/package.json)
- [examples/cf-worker/CHANGELOG.md](examples/cf-worker/CHANGELOG.md)
- [examples/cf-worker/README.md](examples/cf-worker/README.md)
- [examples/cf-worker/package.json](examples/cf-worker/package.json)
- [examples/cf-worker/src/index.ts](examples/cf-worker/src/index.ts)
- [examples/nextjs-client-side-instrumentation/CHANGELOG.md](examples/nextjs-client-side-instrumentation/CHANGELOG.md)
- [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts](packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts)

</details>



This document covers the integration of Logfire with Cloudflare Workers using the `@pydantic/logfire-cf-workers` package. It explains the two instrumentation patterns available for Cloudflare Workers: in-process export and tail worker export, along with their configuration options, environment setup, and example implementations.

## Overview

The `@pydantic/logfire-cf-workers` package provides specialized instrumentation for Cloudflare Workers, supporting two export strategies:

1.  **In-Process Export** (`instrumentInProcess` or `instrument`): Exports telemetry data directly from the worker during request handling.
2.  **Tail Worker Export** (`instrumentTail`): Collects telemetry data and exports it asynchronously via Cloudflare's tail worker mechanism.

Sources: [packages/logfire-cf-workers/src/index.ts:95-109]()

## Prerequisites and Setup

### Required Configuration

Before using Logfire with Cloudflare Workers, you must enable the Node.js compatibility flag. This is required because the SDK uses Node.js-compatible APIs for OpenTelemetry functionality.

**In wrangler.toml:**
```toml
compatibility_flags = ["nodejs_compat"]
```

**In wrangler.jsonc:**
```json
{
  "compatibility_flags": ["nodejs_compat"]
}
```

Sources: [examples/cf-worker/README.md:1-5]()

### Package Installation

Install both the Cloudflare Workers SDK and the core Logfire package:

```sh
npm install @pydantic/logfire-cf-workers logfire
```

Sources: [examples/cf-worker/package.json:16-19](), [examples/cf-producer-worker/package.json:16-19]()

## Architecture

### Export Strategy Comparison

The choice between in-process and tail instrumentation determines how spans are delivered to the Logfire backend.

| Feature | In-Process (`instrument`) | Tail Worker (`instrumentTail`) |
| :--- | :--- | :--- |
| **Data Flow** | Synchronous (within request lifecycle) | Asynchronous (via Tail events) |
| **Performance** | Minimal impact on request latency | Zero impact on request latency |
| **Setup** | Single worker | Requires a secondary Tail Worker |
| **Reliability** | Higher (direct connection) | Depends on Tail event delivery |

Sources: [packages/logfire-cf-workers/src/index.ts:95-104]()

### Code Entity Mapping

This diagram maps natural language concepts to the specific code entities in the SDK.

```mermaid
graph TD
    subgraph "Public API (@pydantic/logfire-cf-workers)"
        API_INST["instrument()"]
        API_TAIL["instrumentTail()"]
    end

    subgraph "Internal Logic (index.ts)"
        CFG_PROC["getInProcessConfig()"]
        CFG_TAIL["getTailConfig()"]
        ATTR_PROC["postProcessAttributes()"]
    end

    subgraph "Exporters"
        CONS_EXP["LogfireCloudflareConsoleSpanExporter"]
        OTLP_EXP["OTLPTraceExporter"]
    end

    API_INST --> CFG_PROC
    API_TAIL --> CFG_TAIL
    CFG_PROC --> OTLP_EXP
    CFG_PROC -.-> CONS_EXP
    CFG_PROC --> ATTR_PROC
```

Sources: [packages/logfire-cf-workers/src/index.ts:59-124](), [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:18-18]()

## Environment Variables

The SDK requires authentication credentials through environment variables. These are typically managed via `wrangler`.

| Variable | Purpose | Required |
| :--- | :--- | :--- |
| `LOGFIRE_TOKEN` | Write token for Logfire API authentication | Yes |
| `LOGFIRE_ENVIRONMENT` | Deployment environment identifier (e.g., "development") | No |

Sources: [packages/logfire-cf-workers/src/index.ts:61-63]()

## Configuration Options

### InProcessConfigOptions

The `InProcessConfigOptions` interface extends base trace configuration with in-process export options.

| Option | Type | Description |
| :--- | :--- | :--- |
| `service` | `object` | Service identification (name, namespace, version) |
| `environment` | `string` | Deployment environment name |
| `baseUrl` | `string` | Optional base URL for the Logfire API endpoint |
| `console` | `boolean` | Whether to log spans to console using `LogfireCloudflareConsoleSpanExporter` |
| `scrubbing` | `false \| ScrubbingOptions` | Options for scrubbing sensitive data |
| `additionalSpanProcessors` | `SpanProcessor[]` | Additional custom span processors |

Sources: [packages/logfire-cf-workers/src/index.ts:40-54](), [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:18-18]()

### TailConfigOptions

The `TailConfigOptions` interface provides base configuration for tail worker export. It excludes in-process-specific options like `baseUrl` and `console`.

Sources: [packages/logfire-cf-workers/src/index.ts:56-57]()

## Implementation Patterns

### In-Process Export Implementation

The `instrument` function (alias for `instrumentInProcess`) configures workers to export telemetry data directly during request processing.

```typescript
import * as logfire from 'logfire';
import { instrument } from '@pydantic/logfire-cf-workers';

const handler = {
  async fetch(): Promise<Response> {
    logfire.info('span from inside the worker body', { foo: 'bar' });
    return new Response('Hello World!');
  },
} satisfies ExportedHandler;

export default instrument(handler, {
  service: {
    name: 'cloudflare-worker',
    version: '1.0.0',
  },
  console: true, // Optional: log to CF dashboard console
});
```

Sources: [examples/cf-worker/src/index.ts:13-30](), [packages/logfire-cf-workers/src/index.ts:106-109]()

### Tail Worker Export Implementation

The `instrumentTail` function configures workers to collect telemetry data and export it asynchronously via Cloudflare's tail worker mechanism.

```typescript
import * as logfire from 'logfire';
import { instrumentTail } from '@pydantic/logfire-cf-workers';

const handler = {
  async fetch(): Promise<Response> {
    logfire.info('span1');
    await fetch('https://example.com/1');
    return new Response('Hello World!');
  },
} satisfies ExportedHandler;

export default instrumentTail(handler, {
  service: {
    name: 'cloudflare-worker',
    version: '1.0.0',
  },
});
```

Sources: [examples/cf-producer-worker/src/index.ts:13-33](), [packages/logfire-cf-workers/src/index.ts:102-104]()

## Data Processing

### Attribute Post-Processing

The `postProcessAttributes` function handles attribute serialization and cleanup before export. It performs two critical operations:
1.  Removes attributes with `null` or `undefined` values.
2.  Serializes complex JavaScript types (e.g., BigInt, Date) using the `serializeAttributes` utility from the core `logfire` package.

```mermaid
graph LR
    subgraph "Data Transformation"
        RAW["Raw Span Attributes"]
        CLEAN["Filter Null/Undefined"]
        SER["serializeAttributes()"]
        FINAL["Ready for OTLP Export"]
    end
    RAW --> CLEAN --> SER --> FINAL
```

Sources: [packages/logfire-cf-workers/src/index.ts:111-124]()

### Console Exporting

When `console: true` is set in `InProcessConfigOptions`, the SDK uses the `LogfireCloudflareConsoleSpanExporter`. This exporter maps OpenTelemetry level numbers to Logfire-specific labels (trace, debug, info, notice, warning, error, fatal) and logs them to the worker's standard output.

Sources: [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:5-13](), [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:56-69]()

## Integration Points

### Core Dependencies

The Cloudflare Workers SDK integrates with several internal and external packages:

-   `logfire`: Core API for manual instrumentation (`logfire.info`, `logfire.span`).
-   `@pydantic/otel-cf-workers`: The underlying OpenTelemetry SDK provider for the edge runtime.
-   `@opentelemetry/sdk-trace-base`: Base tracing interfaces used by `LogfireCloudflareConsoleSpanExporter`.

Sources: [packages/logfire-cf-workers/src/index.ts:3-10](), [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:1-3]()

---

# Page: Next.js Applications

# Next.js Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/frameworks/deno.md](docs/frameworks/deno.md)
- [docs/frameworks/nextjs.md](docs/frameworks/nextjs.md)
- [docs/frameworks/vercel-ai.md](docs/frameworks/vercel-ai.md)
- [examples/nextjs-client-side-instrumentation/README.md](examples/nextjs-client-side-instrumentation/README.md)
- [examples/nextjs-client-side-instrumentation/app/api/hello/route.ts](examples/nextjs-client-side-instrumentation/app/api/hello/route.ts)
- [examples/nextjs-client-side-instrumentation/app/components/ClientInstrumentationProvider.tsx](examples/nextjs-client-side-instrumentation/app/components/ClientInstrumentationProvider.tsx)
- [examples/nextjs-client-side-instrumentation/app/components/HelloButton.tsx](examples/nextjs-client-side-instrumentation/app/components/HelloButton.tsx)
- [examples/nextjs-client-side-instrumentation/app/layout.tsx](examples/nextjs-client-side-instrumentation/app/layout.tsx)
- [examples/nextjs-client-side-instrumentation/app/page.tsx](examples/nextjs-client-side-instrumentation/app/page.tsx)
- [examples/nextjs-client-side-instrumentation/instrumentation.ts](examples/nextjs-client-side-instrumentation/instrumentation.ts)
- [examples/nextjs-client-side-instrumentation/next.config.ts](examples/nextjs-client-side-instrumentation/next.config.ts)
- [examples/nextjs/app/layout.tsx](examples/nextjs/app/layout.tsx)
- [examples/nextjs/instrumentation.ts](examples/nextjs/instrumentation.ts)
- [examples/nextjs/next.config.ts](examples/nextjs/next.config.ts)
- [packages/logfire-browser/tsconfig.json](packages/logfire-browser/tsconfig.json)

</details>



This document explains how to integrate Logfire into Next.js applications. Next.js integration typically involves two distinct layers: server-side instrumentation using Vercel's native OpenTelemetry support and client-side instrumentation using the `@pydantic/logfire-browser` SDK.

## Server-Side Instrumentation

Next.js server-side tracing is achieved through the `@vercel/otel` package. This captures traces from React Server Components (RSC), Route Handlers, and Server Actions [docs/frameworks/nextjs.md:10-12]().

### 1. Installation

Install the Vercel OpenTelemetry package and the core `logfire` API for manual instrumentation:

```bash
npm install @vercel/otel logfire
```
Sources: [docs/frameworks/nextjs.md:15-15]()

### 2. Registration

Create an `instrumentation.ts` file in your project root (or `src/` directory) and export a `register` function that calls `registerOTel` [docs/frameworks/nextjs.md:18-28]().

```ts
// instrumentation.ts
import { registerOTel } from '@vercel/otel'

export function register() {
  registerOTel({
    serviceName: 'nextjs-app',
  })
}
```
Sources: [docs/frameworks/nextjs.md:20-28](), [examples/nextjs-client-side-instrumentation/instrumentation.ts:1-5]()

### 3. Environment Configuration

Configure the OTLP exporter to point to Logfire using standard OpenTelemetry environment variables in `.env.local` [docs/frameworks/nextjs.md:30-35]().

```bash
OTEL_EXPORTER_OTLP_ENDPOINT=https://logfire-api.pydantic.dev
OTEL_EXPORTER_OTLP_HEADERS='Authorization=your-write-token'
```
Sources: [docs/frameworks/nextjs.md:32-35](), [examples/nextjs-client-side-instrumentation/README.md:10-17]()

### 4. Manual Server Spans

You can use the core `logfire` package to wrap server-side logic in spans [docs/frameworks/nextjs.md:37-50]().

```tsx
import * as logfire from 'logfire'

export default async function Page() {
  return logfire.span('render home page', {
    callback: async () => {
      logfire.info('loading homepage data')
      return <main>Hello</main>
    },
  })
}
```
Sources: [docs/frameworks/nextjs.md:40-50](), [examples/nextjs-client-side-instrumentation/app/api/hello/route.ts:1-7]()

## Client-Side Instrumentation

Browser-side traces use `@pydantic/logfire-browser`. To keep the `Authorization` token secure, traces are sent to a same-origin proxy route which appends the token before forwarding to Logfire [docs/frameworks/nextjs.md:54-62]().

### Proxy Implementation

The proxy handles OTLP requests from the browser and injects the server-side `LOGFIRE_TOKEN` [docs/frameworks/nextjs.md:68-89]().

```ts
// proxy.ts (Next.js Middleware or Route)
import { NextRequest, NextResponse } from 'next/server'

export default function proxy(request: NextRequest) {
  const url = request.nextUrl.clone()

  if (url.pathname === '/logfire-proxy/v1/traces') {
    const requestHeaders = new Headers(request.headers)
    requestHeaders.set('Authorization', process.env.LOGFIRE_TOKEN!)

    return NextResponse.rewrite(new URL('https://logfire-api.pydantic.dev/v1/traces'), {
      request: { headers: requestHeaders },
    })
  }
}
```
Sources: [docs/frameworks/nextjs.md:68-89](), [examples/nextjs-client-side-instrumentation/README.md:7-8]()

### Client Instrumentation Provider

Use a client component to initialize the browser SDK. It is recommended to load this component with `ssr: false` to ensure it only runs in the browser [docs/frameworks/nextjs.md:91-117]().

```tsx
'use client'
import { getWebAutoInstrumentations } from '@opentelemetry/auto-instrumentations-web'
import * as logfire from '@pydantic/logfire-browser'
import { useEffect } from 'react'

export function ClientInstrumentation() {
  useEffect(() => {
    const shutdown = logfire.configure({
      traceUrl: '/logfire-proxy/v1/traces',
      serviceName: 'nextjs-browser',
      instrumentations: [getWebAutoInstrumentations()],
    })
    return () => { void shutdown() }
  }, [])
  return null
}
```
Sources: [docs/frameworks/nextjs.md:93-115](), [examples/nextjs-client-side-instrumentation/app/components/ClientInstrumentationProvider.tsx:9-28]()

## Next.js Data Flow Architecture

The following diagram illustrates how traces flow from both the client and server to the Logfire backend.

```mermaid
graph TD
    subgraph Browser["Browser (Client-Side)"]
        UI["React Components"]
        B_SDK["@pydantic/logfire-browser"]
        B_Inst["Web Auto-Instrumentations"]
    end

    subgraph NextServer["Next.js Server"]
        Proxy["Proxy Route (/logfire-proxy)"]
        RSC["React Server Components"]
        API["Route Handlers"]
        V_OTel["@vercel/otel"]
        L_Core["logfire (Core API)"]
    end

    subgraph Logfire["Logfire Cloud"]
        Backend["Logfire API"]
    end

    UI --> B_SDK
    B_Inst --> B_SDK
    B_SDK -- "OTLP (No Token)" --> Proxy
    Proxy -- "OTLP + LOGFIRE_TOKEN" --> Backend

    RSC --> V_OTel
    API --> V_OTel
    RSC --> L_Core
    L_Core --> V_OTel
    V_OTel -- "OTLP + OTEL_EXPORTER_OTLP_HEADERS" --> Backend
```
Sources: [docs/frameworks/nextjs.md:7-120](), [examples/nextjs-client-side-instrumentation/README.md:1-20]()

## Integration with Vercel AI SDK

In Next.js, the Vercel AI SDK can be configured to emit spans for model calls. These are captured by the server-side `@vercel/otel` setup when `experimental_telemetry` is enabled [docs/frameworks/vercel-ai.md:44-55]().

```ts
import { generateText } from 'ai'

const result = await generateText({
  model,
  prompt: '...',
  experimental_telemetry: { 
    isEnabled: true,
    functionId: 'nextjs-ai-call' 
  },
})
```
Sources: [docs/frameworks/vercel-ai.md:44-62](), [docs/frameworks/vercel-ai.md:117-131]()

## Code Entity Mapping

This diagram maps the high-level Next.js concepts to specific files and functions within the integration pattern.

```mermaid
graph LR
    subgraph Code_Entities["Code Entity Space"]
        direction LR
        F_Inst["instrumentation.ts"]
        F_Proxy["proxy.ts"]
        F_Comp["ClientInstrumentationProvider.tsx"]
        Fn_Reg["registerOTel()"]
        Fn_Conf["logfire.configure()"]
        Fn_Span["logfire.span()"]
    end

    subgraph System_Roles["System Roles"]
        direction LR
        S_Reg["Server Registration"]
        S_Proxy["Token Security"]
        S_Client["Browser Setup"]
        S_Manual["Custom Tracing"]
    end

    F_Inst -- "exports" --> Fn_Reg
    Fn_Reg -- "implements" --> S_Reg
    
    F_Proxy -- "implements" --> S_Proxy
    
    F_Comp -- "calls" --> Fn_Conf
    Fn_Conf -- "implements" --> S_Client
    
    Fn_Span -- "provides" --> S_Manual
```
Sources: [docs/frameworks/nextjs.md:20-115](), [examples/nextjs-client-side-instrumentation/instrumentation.ts:1-5](), [examples/nextjs-client-side-instrumentation/app/components/ClientInstrumentationProvider.tsx:1-28]()

## Troubleshooting

*   **Caching:** Vercel production deployments may cache build/runtime configurations. If spans don't appear after environment variable changes, clear the Vercel data cache and redeploy [docs/frameworks/nextjs.md:52-52]().
*   **SSR Context:** Ensure `@pydantic/logfire-browser` is only initialized in the browser using `useEffect` or `next/dynamic` with `ssr: false` [docs/frameworks/nextjs.md:117-117](), [examples/nextjs-client-side-instrumentation/app/page.tsx:5-5]().
*   **Webpack Fallbacks:** For client-side usage, you may need to disable `fs` in your `next.config.ts` [examples/nextjs-client-side-instrumentation/next.config.ts:5-14]().

Sources: [docs/frameworks/nextjs.md:52-117](), [examples/nextjs-client-side-instrumentation/next.config.ts:1-24]()

---

# Page: Deno Applications

# Deno Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/frameworks/deno.md](docs/frameworks/deno.md)
- [docs/frameworks/nextjs.md](docs/frameworks/nextjs.md)
- [docs/frameworks/vercel-ai.md](docs/frameworks/vercel-ai.md)
- [examples/deno-project/deno.json](examples/deno-project/deno.json)
- [examples/deno-project/main.ts](examples/deno-project/main.ts)
- [examples/deno-project/start.sh](examples/deno-project/start.sh)

</details>



This document explains how to integrate Logfire with Deno applications. Since version 2.2, Deno has built-in OpenTelemetry support, allowing telemetry export to Logfire through environment variable configuration without requiring a platform-specific SDK package [docs/frameworks/deno.md:6-8]().

## Overview of Deno's OpenTelemetry Support

Deno's native OpenTelemetry instrumentation automatically traces HTTP requests, fetch calls, and other runtime operations [docs/frameworks/deno.md:6-8](). Configuration is handled primarily through runtime flags and environment variables. For manual span and log creation, the core `logfire` package can be imported directly via the `npm:` specifier [docs/frameworks/deno.md:21-24]().

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Deno Runtime Space"
        App["Application Code<br/>main.ts"]
        ManualAPI["logfire package<br/>(Manual Spans)"]
        BuiltInOTel["Deno OTel Runtime<br/>--unstable-otel"]
    end
    
    subgraph "Code Entity Space"
        SpanFn["logfire.span()"]
        InfoFn["logfire.info()"]
        DenoServe["Deno.serve()"]
    end
    
    subgraph "Configuration & Export"
        EnvVars["Environment Variables<br/>OTEL_DENO=true<br/>OTEL_EXPORTER_OTLP_HEADERS"]
        OTLPExporter["Built-in OTLP Exporter"]
        LogfireBackend["Logfire Backend<br/>/v1/traces"]
    end
    
    App --> SpanFn
    App --> InfoFn
    App --> DenoServe
    
    SpanFn --> ManualAPI
    InfoFn --> ManualAPI
    DenoServe --> BuiltInOTel
    
    ManualAPI --> BuiltInOTel
    EnvVars --> BuiltInOTel
    BuiltInOTel --> OTLPExporter
    OTLPExporter --> LogfireBackend
```

**Sources:** [docs/frameworks/deno.md:6-31](), [examples/deno-project/main.ts:1-4](), [examples/deno-project/start.sh:1-6]()

## Configuration via Environment Variables

Deno OpenTelemetry configuration uses standard OpenTelemetry environment variables to point the runtime at the Logfire API [docs/frameworks/deno.md:12-17]().

| Environment Variable | Required | Description | Example Value |
|---------------------|----------|-------------|---------------|
| `OTEL_DENO` | Yes | Enables Deno's OpenTelemetry support | `true` |
| `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` | Yes | Logfire traces endpoint URL | `https://logfire-api.pydantic.dev/v1/traces` |
| `OTEL_EXPORTER_OTLP_HEADERS` | Yes | Authorization header with Logfire token | `Authorization=your-write-token` |

**Sources:** [docs/frameworks/deno.md:12-17](), [examples/deno-project/start.sh:1-6]()

## Runtime Execution

To enable tracing, the Deno process must be started with the `--unstable-otel` flag and network permissions [docs/frameworks/deno.md:16-17]().

### Basic Execution Example

The following command configures the runtime to export traces to Logfire:

```bash
OTEL_DENO=true \
OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=https://logfire-api.pydantic.dev/v1/traces \
OTEL_EXPORTER_OTLP_HEADERS='Authorization=your-write-token' \
deno run --unstable-otel --allow-net main.ts
```

**Sources:** [docs/frameworks/deno.md:12-17](), [examples/deno-project/start.sh:1-6]()

## Manual Instrumentation

When OpenTelemetry is configured in the runtime, you can use the core `logfire` package for manual spans and logs [docs/frameworks/deno.md:19-21]().

### Using the logfire Package

Deno can import the `logfire` package directly from npm [docs/frameworks/deno.md:24]().

```ts
import * as logfire from 'npm:logfire'

await logfire.span('deno task', {
  attributes: { runtime: 'deno' },
  callback: async () => {
    logfire.info('running deno task')
  },
})
```

**Sources:** [docs/frameworks/deno.md:24-31]()

### Implementation Flow

```mermaid
sequenceDiagram
    participant App as main.ts
    participant LF as npm:logfire
    participant Deno as Deno Runtime (OTel)
    participant API as Logfire API

    Note over App, Deno: Started with --unstable-otel
    App->>LF: logfire.span(name, context)
    LF->>Deno: Create OTel Span
    App->>LF: logfire.info(message)
    LF->>Deno: Emit OTel Log/Event
    Note over Deno: Batch Spans
    Deno->>API: POST /v1/traces (with Auth Header)
```

**Sources:** [docs/frameworks/deno.md:12-31](), [examples/deno-project/start.sh:1-6]()

## Integration Example

A minimal Deno project typically includes a `main.ts` file and a `deno.json` for task management [examples/deno-project/deno.json:1-9]().

### Application Code (`main.ts`)

[examples/deno-project/main.ts:1-4]()

### Project Configuration (`deno.json`)

[examples/deno-project/deno.json:1-9]()

### Startup Script (`start.sh`)

[examples/deno-project/start.sh:1-6]()

**Sources:** [examples/deno-project/main.ts:1-4](), [examples/deno-project/deno.json:1-9](), [examples/deno-project/start.sh:1-6]()

---

# Page: Vercel AI SDK

# Vercel AI SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/frameworks/deno.md](docs/frameworks/deno.md)
- [docs/frameworks/nextjs.md](docs/frameworks/nextjs.md)
- [docs/frameworks/vercel-ai.md](docs/frameworks/vercel-ai.md)
- [examples/express/package.json](examples/express/package.json)
- [examples/nextjs-client-side-instrumentation/package.json](examples/nextjs-client-side-instrumentation/package.json)
- [examples/node/package.json](examples/node/package.json)

</details>



The Vercel AI SDK provides a unified interface for interacting with Large Language Models (LLMs) and can emit OpenTelemetry spans for model calls, tool executions, token usage, and streaming operations [docs/frameworks/vercel-ai.md:1-8](). Logfire captures these spans to provide deep observability into AI workflows, allowing developers to track prompts, responses, and latency across different providers.

## Implementation Overview

Logfire integrates with the Vercel AI SDK by acting as the OpenTelemetry collector. Depending on the environment, this is achieved through either `@pydantic/logfire-node` for standalone Node.js processes or `@vercel/otel` for Next.js applications [docs/frameworks/vercel-ai.md:8-9]().

### Data Flow Architecture

The following diagram illustrates how telemetry data flows from the AI SDK functions through the instrumentation layer to the Logfire backend.

**AI SDK Telemetry Flow**
```mermaid
graph TD
    subgraph "Application Code"
        [AI_Function] --> |"experimental_telemetry"| [Vercel_AI_SDK]
    end

    subgraph "Instrumentation Layer"
        [Vercel_AI_SDK] --> |"OTel Spans"| [OTel_API]
        [OTel_API] --> [Logfire_SDK]
    end

    subgraph "Logfire Backend"
        [Logfire_SDK] --> |"OTLP/Protobuf"| [Logfire_Ingest]
    end

    [AI_Function] -- "generateText / streamText" --> [Vercel_AI_SDK]
    [Logfire_SDK] -- "@pydantic/logfire-node" --> [Logfire_Ingest]
    [Logfire_SDK] -- "@vercel/otel (Next.js)" --> [Logfire_Ingest]
```
Sources: [docs/frameworks/vercel-ai.md:8-9](), [docs/frameworks/nextjs.md:10-15]()

## Configuration

To capture spans, you must enable telemetry on individual AI SDK calls using the `experimental_telemetry` property [docs/frameworks/vercel-ai.md:52-62]().

### Node.js Scripts
For standalone scripts, initialize Logfire before any AI SDK imports to ensure the instrumentation is correctly patched [docs/frameworks/vercel-ai.md:18-26]().

```ts
// instrumentation.ts
import * as logfire from '@pydantic/logfire-node'

logfire.configure({
  serviceName: 'ai-worker',
})
```
Sources: [docs/frameworks/vercel-ai.md:20-26]()

### Next.js Applications
In Next.js, Logfire leverages `@vercel/otel` for server-side tracing. Configuration must be placed in a root-level `instrumentation.ts` file [docs/frameworks/nextjs.md:18-28]().

```ts
// instrumentation.ts
import { registerOTel } from '@vercel/otel'

export function register() {
  registerOTel({
    serviceName: 'nextjs-app',
  })
}
```
Sources: [docs/frameworks/nextjs.md:20-28](), [docs/frameworks/vercel-ai.md:44-46]()

## Supported AI SDK Functions

Logfire captures telemetry from the core Vercel AI SDK functions that support the `experimental_telemetry` configuration [docs/frameworks/vercel-ai.md:64-69]():

| Function | Description |
| :--- | :--- |
| `generateText` | Generates a complete text response from a model. |
| `streamText` | Streams text chunks as they are generated. |
| `generateObject` | Generates structured data (JSON) based on a schema. |
| `streamObject` | Streams structured data chunks. |
| `embed` | Generates a vector embedding for a single string. |
| `embedMany` | Generates vector embeddings for multiple strings. |

Sources: [docs/frameworks/vercel-ai.md:64-69]()

## Captured Telemetry Data

When `experimental_telemetry.isEnabled` is set to `true`, Logfire captures a rich set of attributes and spans [docs/frameworks/vercel-ai.md:100-112]():

*   **Span Hierarchy**: A parent span (e.g., `ai.generateText`) containing child spans for specific provider model requests.
*   **Tool Usage**: Dedicated spans for tool calls, including input arguments and returned results [docs/frameworks/vercel-ai.md:106-110]().
*   **Metadata**: Token usage (input/output), model identifiers, and provider details.
*   **Content**: Prompts and completions (if enabled by the provider/SDK settings).

### Customizing Spans
You can enhance trace discoverability using `functionId` and `metadata` [docs/frameworks/vercel-ai.md:115-132]().

**Code to Trace Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        [genText] -- "generateText()" --> [telemetryCfg]
        [telemetryCfg] -- "functionId" --> [fIdValue]
        [telemetryCfg] -- "metadata" --> [metaObj]
    end

    subgraph "Logfire UI / Span Entities"
        [fIdValue] ==> [SpanName]
        [metaObj] ==> [SpanAttributes]
    end

    [genText]:::code
    [telemetryCfg]:::code
    [fIdValue]:::code
    [metaObj]:::code

    classDef code font-family:monospace
```
Sources: [docs/frameworks/vercel-ai.md:117-132]()

## Example: Text Generation with Tools

This example demonstrates a complete setup using the OpenAI provider and a weather tool, with telemetry enabled [docs/frameworks/vercel-ai.md:72-96]().

```ts
import { openai } from '@ai-sdk/openai'
import { generateText, tool } from 'ai'
import { z } from 'zod'

const result = await generateText({
  model: openai('gpt-4.1-mini'),
  experimental_telemetry: { 
    isEnabled: true,
    functionId: 'weather-assistant'
  },
  tools: {
    weather: tool({
      description: 'Get the weather in a location',
      inputSchema: z.object({
        location: z.string(),
      }),
      execute: async ({ location }) => ({
        location,
        temperature: 72,
      }),
    }),
  },
  prompt: 'What is the weather in San Francisco?',
})
```
Sources: [docs/frameworks/vercel-ai.md:77-93]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)

</details>



This section covers advanced features and internal mechanisms of the Logfire JavaScript SDK for power users, library authors, and contributors. Topics include message template processing, attribute scrubbing for data security, OpenTelemetry integration architecture, and extensibility patterns.

For basic API usage, see [API Reference](#5). For configuration options, see [Configuration and Setup](#4).

## Overview

The Logfire JavaScript SDK provides several advanced capabilities beyond basic logging:

| Feature | Purpose | Key Components |
|---------|---------|---------------|
| Message Templating | Extract structured attributes from log messages | `ChunksFormatter`, `logfireFormatWithExtras()` |
| Attribute Scrubbing | Redact sensitive data using regex patterns | `LogfireAttributeScrubber`, `NoopAttributeScrubber` |
| OpenTelemetry Wrapping | Simplified API over OpenTelemetry primitives | `tracer.startSpan()`, `tracer.startActiveSpan()` |
| Custom Processing | Extend telemetry pipeline with custom logic | `SpanProcessor`, `SpanExporter` interfaces |
| Cloudflare Workers Export | Asynchronous telemetry export via tail workers | `TailWorkerExporter`, `exportTailEventsToLogfire()` |
| Sampling | Control data volume and costs | `TailSamplingProcessor`, `levelOrDuration` |
| Evaluations | LLM and system performance testing | `logfire/evals` subpath, `Dataset`, `Evaluator` |
| Managed Variables | Runtime configuration management | `logfire/vars`, `defineVar` |

The core processing flow transforms user-facing API calls through multiple layers before reaching the OpenTelemetry SDK:

#### Core Processing Flow

```mermaid
graph TB
    API["API Call<br/>info(), span(), startSpan()"]
    FORMAT["logfireFormatWithExtras()<br/>Template parsing"]
    SCRUB["scrubber.scrubValue()<br/>Pattern matching"]
    SERIALIZE["serializeAttributes()<br/>Type coercion"]
    OTEL["tracer.startSpan()<br/>or startActiveSpan()"]
    
    API --> FORMAT
    FORMAT --> SCRUB
    SCRUB --> SERIALIZE
    SERIALIZE --> OTEL
    
    FORMAT -.produces.-> ATTRS["extraAttributes<br/>formattedMessage<br/>newTemplate"]
    SCRUB -.produces.-> SCRUBBED["logfire.scrubbed<br/>attribute"]
```

The `logfireFormatWithExtras()` function invokes the formatter, which returns structured data that is then scrubbed via `logfireApiConfig.scrubber` and serialized via `serializeAttributes()`.

**Sources:** [packages/logfire-api/src/index.ts:27](), [packages/logfire-api/src/index.ts:30](), [packages/logfire-api/src/index.ts:54]()

## Core Processing Pipeline

### Message Template Processing

The SDK processes message templates using `ChunksFormatter` via the `logfireFormatWithExtras()` function. When you write `logfire.info("User {user_id} logged in", { user_id: 123 })`, the processing flow is:

1. `logfireFormatWithExtras(msgTemplate, attributes, scrubber)` is invoked
2. Template is parsed to extract field references (e.g., `{user_id}`)
3. Scrubber processes both template and attributes
4. Values are substituted from the attributes object
5. Returns `{ formattedMessage, newTemplate, extraAttributes }`

The formatter supports:
- Field references: `{field_name}`
- Format specifications: `{value:.2f}` for numbers
- Debug format: `{value=}` expands to `"value=<actual_value>"`
- Nested fields: `{user.name}` (simplified nested access)
- Escaped braces: `{{` and `}}` for literal braces

For detailed template syntax and formatting rules, see [Message Formatting and Templating](#7.1).

**Sources:** [packages/logfire-api/src/index.ts:27](), [packages/logfire-api/src/index.ts:61-153]()

### Attribute Scrubbing Architecture

The SDK implements a pluggable scrubbing system to redact sensitive data before export. Three scrubber implementations exist:

```mermaid
classDiagram
    class BaseScrubber {
        <<interface>>
        +SAFE_KEYS: string[]
        +scrubValue(path, value) Tuple
    }
    
    class LogfireAttributeScrubber {
        -patterns: RegExp[]
        -callback?: ScrubCallback
        +scrubValue(path, value) Tuple
        +scrubJson(path, obj) Tuple
    }
    
    class NoopAttributeScrubber {
        +scrubValue(path, value) Tuple
        +scrubJson(path, obj) Tuple
    }
    
    BaseScrubber <|-- LogfireAttributeScrubber
    BaseScrubber <|-- NoopAttributeScrubber
```

**Sources:** [packages/logfire-api/src/index.ts:12](), [packages/logfire-api/src/logfireApiConfig.ts:48]()

The `LogfireAttributeScrubber` applies regex patterns to attribute names and values. When a match is found, the value is replaced with `"[Scrubbed due to '<pattern>']"` and a `ScrubbedNote` is added to the `logfire.scrubbed` attribute.

Configuration options:
- `scrubbing: false` - Disables scrubbing entirely (uses `NoopAttributeScrubber`)
- `extraPatterns: string[]` - Additional regex patterns
- `callback: ScrubCallback` - Custom scrubbing logic

For detailed scrubbing patterns and customization, see [Attribute Scrubbing and Data Security](#7.2).

**Sources:** [packages/logfire-api/src/index.ts:48](), [packages/logfire-browser/src/index.ts:130](), [packages/logfire-node/src/logfireConfig.ts:147]()

## OpenTelemetry Integration Layer

### Tracer and Context Management

The SDK maintains a global `logfireApiConfig` object that holds the OpenTelemetry `Tracer` instance:

#### Global Configuration Structure

```mermaid
graph TB
    subgraph "logfireApiConfig"
        CONFIG["LogfireApiConfig<br/>singleton"]
    end
    
    subgraph "OpenTelemetry APIs"
        TRACER["tracer:<br/>TheTraceAPI.getTracer()"]
        CONTEXT["TheContextAPI.active()"]
        SCRUBBER["scrubber:<br/>BaseScrubber"]
    end
    
    subgraph "Public API Methods"
        SPAN["span()<br/>calls startActiveSpan()"]
        START["startSpan()<br/>calls tracer.startSpan()"]
        LOG["log()<br/>calls startSpan().end()"]
    end
    
    CONFIG --> TRACER
    CONFIG --> SCRUBBER
    
    SPAN --> TRACER
    START --> TRACER
    LOG --> START
    
    SPAN -.uses.-> CONTEXT
    START -.uses.-> CONTEXT
```

The `tracer` is obtained from `@opentelemetry/api` via `TheTraceAPI.getTracer()` using the configured `otelScope` (default: `"logfire"`). All span creation flows through the `logfireApiConfig.tracer` instance.

**Sources:** [packages/logfire-api/src/index.ts:1-8](), [packages/logfire-api/src/index.ts:30](), [packages/logfire-node/src/logfireConfig.ts:132]()

### Span Creation Patterns

The SDK provides two span creation patterns:

**1. Manual Span Management** - `startSpan()` returns a `Span` that must be manually ended:

#### Manual Span Flow (startSpan)

```mermaid
sequenceDiagram
    participant User
    participant startSpan
    participant logfireApiConfig
    participant Tracer
    participant Span
    
    User->>startSpan: "startSpan(msgTemplate, attrs, opts)"
    startSpan->>logfireApiConfig: "access tracer"
    logfireApiConfig->>Tracer: "tracer.startSpan(name, options, context)"
    Tracer->>Span: "create Span"
    Span-->>User: "return Span"
    Note over User: "User must call span.end()"
```

**2. Automatic Span Management** - `span()` callback automatically ends the span. It detects Promise returns via duck typing and defers `span.end()` until the promise settles.

For details, see [OpenTelemetry Integration](#7.4).

**Sources:** [packages/logfire-api/src/index.ts:1-153](), [packages/logfire-api/src/index.test.ts:28-30]()

## Advanced Frameworks

### Sampling Strategies

Logfire supports both head and tail sampling to manage telemetry volume:
- **Head Sampling**: Probabilistic sampling at trace creation time using `TraceIdRatioBasedSampler`.
- **Tail Sampling**: Decide whether to keep a trace after spans are collected, using the `TailSamplingProcessor`.

For details, see [Sampling](#7.6).

**Sources:** [packages/logfire-api/src/sampling.ts:33-34](), [packages/logfire-api/src/TailSamplingProcessor.ts:34](), [packages/logfire-node/src/sdk.ts:11]()

### Evaluations Framework

The `logfire/evals` subpath provides tools for systematic testing of LLM outputs and system performance. It includes:
- `Dataset`: Collection of test cases.
- `Evaluator`: Logic to score results (e.g., `LLMJudge`).
- `withOnlineEvaluation`: Integration for running evals in production.

For details, see [Evaluations Framework](#7.7).

**Sources:** [packages/logfire-node/src/sdk.ts:26]()

### Managed Variables

The `logfire/vars` module allows for remote configuration of application parameters without redeployment. It supports composition references and targeting keys for fine-grained control.

For details, see [Managed Variables](#7.8).

**Sources:** [packages/logfire-node/src/logfireConfig.ts:2](), [packages/logfire-node/src/sdk.ts:27]()

## Extensibility Points

The SDK provides several extensibility mechanisms for advanced use cases:

| Extension Point | Interface | Usage |
|----------------|-----------|-------|
| Scrubbing | `BaseScrubber` | Custom data redaction logic |
| Span Processing | `SpanProcessor` | Transform spans before export (e.g., `PendingSpanProcessor`) |
| Export | `SpanExporter` | Send telemetry to custom backends or proxies |
| Metric Reading | `MetricReader` | Collect custom metrics |

For details on implementing custom components, see [Custom Span Processors and Exporters](#7.5).

**Sources:** [packages/logfire-api/src/index.ts:31](), [packages/logfire-api/src/index.ts:34](), [packages/logfire-node/src/logfireConfig.ts:57](), [packages/logfire-node/src/logfireConfig.ts:124]()

## Child Topics

- **[Message Formatting and Templating](#7.1)** - Template syntax, `ChunksFormatter` internals, and field extraction.
- **[Attribute Scrubbing and Data Security](#7.2)** - Default patterns, custom patterns, and callback-based scrubbing.
- **[Cloudflare Tail Worker Export](#7.3)** - Asynchronous export pattern and performance implications for edge runtimes.
- **[OpenTelemetry Integration](#7.4)** - Peer dependency patterns and wrapping architecture.
- **[Custom Span Processors and Exporters](#7.5)** - Extending the pipeline with custom logic.
- **[Sampling](#7.6)** - Head and tail sampling strategies and implementation.
- **[Evaluations Framework](#7.7)** - Offline and online evaluation patterns.
- **[Managed Variables](#7.8)** - Local and remote runtime configuration.

---

# Page: Message Formatting and Templating

# Message Formatting and Templating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/src/constants.ts](packages/logfire-api/src/constants.ts)
- [packages/logfire-api/src/formatter.ts](packages/logfire-api/src/formatter.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-api/src/logfireApiConfig.ts](packages/logfire-api/src/logfireApiConfig.ts)
- [packages/logfire-cf-workers/src/OtlpTransformerTypes.ts](packages/logfire-cf-workers/src/OtlpTransformerTypes.ts)

</details>



## Purpose and Scope

This document explains the message template formatting system in logfire-js, which provides Python-style string interpolation for log messages and span names. The formatter extracts field references from template strings (e.g., `'{user} logged in'`), retrieves values from attribute dictionaries, applies format specifications, and integrates with the attribute scrubbing system.

For information about attribute scrubbing and sensitive data handling, see [Attribute Scrubbing and Data Security](#7.2). For details about the logging API that uses this formatting system, see [Logging Methods](#5.1).

---

## Template Syntax Overview

The formatting system accepts Python-style format strings with curly brace syntax. Templates reference fields from the attributes dictionary passed to logging functions.

| Syntax | Description | Example Template | Attributes | Result |
|--------|-------------|------------------|------------|--------|
| `{field}` | Basic field reference | `'User {id} logged in'` | `{id: 123}` | `'User 123 logged in'` |
| `{field:spec}` | Field with format specification | `'Value: {amount:.2f}'` | `{amount: 3.14159}` | `'Value: 3.14'` |
| `{field=}` | Debug format (shows name) | `'Debug {x=}'` | `{x: 10}` | `'Debug x=10'` |
| `{{` / `}}` | Escaped braces | `'Use {{ and }}'` | `{}` | `'Use { and }'` |
| `{field.nested}` | Nested field access | `'User {user.name}'` | `{user: {name: 'Alice'}}` | `'User Alice'` |

**Sources:** [packages/logfire-api/src/formatter.ts:23-131]()

---

## Processing Pipeline

```mermaid
flowchart TD
    Input["Application Code<br/>logfire.info('User {id} logged in', {id: 123})"]
    Extract["logfireFormatWithExtras()<br/>[formatter.ts:224-256]"]
    Parse["ChunksFormatter.chunks()<br/>[formatter.ts:24-36]"]
    VFormat["vformatChunks()<br/>[formatter.ts:144-215]"]
    
    subgraph "Per Field Processing"
        ParseRegex["Parse template with regex<br/>[formatter.ts:93]"]
        GetField["getField() - Retrieve value<br/>[formatter.ts:58-88]"]
        FormatField["formatField() - Apply format spec<br/>[formatter.ts:39-55]"]
        Scrub["cleanValue() - Scrub & truncate<br/>[formatter.ts:133-142]"]
    end
    
    Output["Output:<br/>• formattedMessage: 'User 123 logged in'<br/>• newTemplate: 'User {id} logged in'<br/>• extraAttributes: {scrubbed: [...]}"]
    
    Input --> Extract
    Extract --> Parse
    Parse --> VFormat
    VFormat --> ParseRegex
    ParseRegex --> GetField
    GetField --> FormatField
    FormatField --> Scrub
    Scrub --> Output
    
    Output --> SpanCreation["Span attributes:<br/>logfire.msg_template<br/>logfire.msg<br/>logfire.scrubbed"]
```

**Diagram: Message Formatting Pipeline**

The pipeline transforms a template string and attributes into structured span attributes. The `logfireFormatWithExtras` function orchestrates the process, delegating to `ChunksFormatter` for parsing and formatting.

**Sources:** [packages/logfire-api/src/formatter.ts:224-256](), [packages/logfire-api/src/index.ts:66-84]()

---

## ChunksFormatter Implementation

### Class Structure

The `ChunksFormatter` class at [packages/logfire-api/src/formatter.ts:23-216]() is the core implementation of the formatting system. It maintains a singleton instance `chunksFormatter` used throughout the codebase.

```mermaid
classDiagram
    class ChunksFormatter {
        +chunks(formatString, record, scrubber)
        +formatField(value, formatSpec)
        +getField(fieldName, record)
        +parse(formatString)
        -cleanValue(fieldName, value, scrubber)
        -vformatChunks(formatString, record, scrubber, recursionDepth)
    }
    
    class LiteralChunk {
        +type: 'lit'
        +value: string
    }
    
    class ArgChunk {
        +type: 'arg'
        +value: string
        +spec?: string
    }
    
    class KnownFormattingError {
        +name: 'KnownFormattingError'
        +message: string
    }
    
    ChunksFormatter --> LiteralChunk : produces
    ChunksFormatter --> ArgChunk : produces
    ChunksFormatter --> KnownFormattingError : throws
```

**Diagram: ChunksFormatter Class Structure**

**Sources:** [packages/logfire-api/src/formatter.ts:5-21]()

### Parse Regex

The core parsing logic uses a regular expression defined locally within the `parse` method to avoid state leakage [packages/logfire-api/src/formatter.ts:93]():

```typescript
const parseRegex = /(\{\{)|(\}\})|(\{([^{}]*)(?::([^{}]*))?\})/gu
```

This regex matches three patterns:
- `(\{\{)` - Escaped left brace `{{`
- `(\}\})` - Escaped right brace `}}`
- `(\{([^{}]*)(?::([^{}]*))?\})` - Field reference with optional format spec `{field:spec}`

The captured groups extract:
1. Field name (group 4)
2. Format specification after `:` (group 5)

**Sources:** [packages/logfire-api/src/formatter.ts:93-101]()

### Chunk Types

The formatter produces two types of chunks:

**LiteralChunk** - Static text between field references:
```typescript
interface LiteralChunk {
  type: 'lit'
  value: string
}
```

**ArgChunk** - Field reference with formatted value:
```typescript
interface ArgChunk {
  spec?: string  // Format specification like '.2f'
  type: 'arg'
  value: string  // Formatted and scrubbed value
}
```

**Sources:** [packages/logfire-api/src/formatter.ts:5-14]()

---

## Field Access and Formatting

### Field Retrieval

The `getField` method at [packages/logfire-api/src/formatter.ts:58-88]() retrieves field values from the attributes dictionary. It supports:

1. **Simple field access**: `{user}` looks up `record['user']`
2. **Nested property access**: `{user.name}` splits on `.` and traverses the object
3. **Error handling**: Throws `KnownFormattingError` for undefined fields

```mermaid
flowchart LR
    FieldName["Field name: 'user.name'"]
    CheckNested{"Contains '.' or '['?"}
    Simple["Simple lookup:<br/>return record[fieldName]"]
    Nested["Split on '.'<br/>Traverse object"]
    
    FieldName --> CheckNested
    CheckNested -->|No| Simple
    CheckNested -->|Yes| Nested
    
    Simple --> Return["Return [value, fieldName]"]
    Nested --> Return
    
    Missing["Field not found"] -.->|Throw| Error["KnownFormattingError"]
```

**Diagram: Field Access Logic**

**Sources:** [packages/logfire-api/src/formatter.ts:58-88]()

### Format Specifications

The `formatField` method at [packages/logfire-api/src/formatter.ts:39-55]() applies format specifications to field values. Current implementation supports:

- **No format spec**: Converts to string with `String(value)`
- **Number precision**: `{value:.2f}` formats numbers with decimal precision using `toFixed()`
- **Default**: Falls back to string conversion

Format specifications appear after the colon in field references: `{fieldName:formatSpec}`.

**Sources:** [packages/logfire-api/src/formatter.ts:39-55]()

### Value Cleaning and Truncation

The `cleanValue` method at [packages/logfire-api/src/formatter.ts:133-142]() performs two operations:

1. **Scrubbing**: Delegates to `BaseScrubber` to remove sensitive data (unless field is in `SAFE_KEYS`)
2. **Truncation**: Limits formatted values to `MESSAGE_FORMATTED_VALUE_LENGTH_LIMIT` (2000 characters)

The truncation function at [packages/logfire-api/src/formatter.ts:265-272]() appends `'...'` to truncated strings.

**Sources:** [packages/logfire-api/src/formatter.ts:133-142](), [packages/logfire-api/src/formatter.ts:265-272](), [packages/logfire-api/src/constants.ts:4]()

---

## Debug Format Syntax

The special `{field=}` syntax at [packages/logfire-api/src/formatter.ts:172-180]() enables debug-style formatting where the field name is included in the output:

```typescript
// Template: 'Processing {count=} items'
// Attributes: {count: 42}
// Result: 'Processing count=42 items'
```

The formatter detects the trailing `=` character, prepends it to the preceding literal chunk, then formats the field without the `=`.

**Sources:** [packages/logfire-api/src/formatter.ts:172-180]()

---

## Integration with Logging API

### Usage in Span Creation

The `logfireFormatWithExtras` function at [packages/logfire-api/src/formatter.ts:224-256]() is called by both `startSpan` and `span` functions:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "logfire.info()"
    participant Format as "logfireFormatWithExtras()"
    participant Chunks as "ChunksFormatter"
    participant Scrubber as "BaseScrubber"
    
    App->>API: info('User {id} logged in', {id: 123})
    API->>Format: msgTemplate, attributes, scrubber
    Format->>Chunks: chunks(formatString, record, scrubber)
    
    loop For each field
        Chunks->>Chunks: getField()
        Chunks->>Chunks: formatField()
        Chunks->>Scrubber: scrubValue()
    end
    
    Chunks-->>Format: [chunks, extraAttrs, newTemplate]
    Format-->>API: {formattedMessage, extraAttributes, newTemplate}
    
    API->>API: Create span with attributes:<br/>logfire.msg_template: newTemplate<br/>logfire.msg: formattedMessage<br/>logfire.scrubbed: extraAttributes
```

**Diagram: Formatting Integration in Logging API**

**Sources:** [packages/logfire-api/src/index.ts:27](), [packages/logfire-api/src/formatter.ts:224-256]()

### Span Attributes

The formatted output populates three span attributes defined in [packages/logfire-api/src/constants.ts:6-13]():

| Attribute Key | Description | Example Value |
|---------------|-------------|---------------|
| `logfire.msg_template` | Original template string | `'User {id} logged in'` |
| `logfire.msg` | Formatted message | `'User 123 logged in'` |
| `logfire.scrubbed` | Scrubbing metadata | `[{path: ['message', 'password'], reason: 'password'}]` |

These attributes are set during the log/span creation process in `packages/logfire-api/src/index.ts`.

**Sources:** [packages/logfire-api/src/constants.ts:6-13]()

---

## Error Handling

### KnownFormattingError

The `KnownFormattingError` class at [packages/logfire-api/src/formatter.ts:16-21]() represents anticipated formatting errors:

- Empty field names: `'{}'` throws "Empty curly brackets `{}` are not allowed" [packages/logfire-api/src/formatter.ts:167-168]()
- Undefined fields: `'{missingField}'` throws "The field missingField is not defined" [packages/logfire-api/src/formatter.ts:86]()
- Nested access errors: `'{obj.invalid}'` throws "The field obj.invalid is not an object" [packages/logfire-api/src/formatter.ts:70]()
- Max recursion: Throws "Max format spec recursion exceeded" at depth > 2 [packages/logfire-api/src/formatter.ts:151]()

**Sources:** [packages/logfire-api/src/formatter.ts:16-21](), [packages/logfire-api/src/formatter.ts:167-168](), [packages/logfire-api/src/formatter.ts:86](), [packages/logfire-api/src/formatter.ts:70](), [packages/logfire-api/src/formatter.ts:151]()

### Graceful Degradation

The `logfireFormatWithExtras` function at [packages/logfire-api/src/formatter.ts:242-255]() catches formatting errors:

```typescript
catch (err) {
  if (err instanceof KnownFormattingError) {
    console.warn(`Formatting error: ${err.message}`)
  } else {
    console.error('Unexpected error during formatting:', err)
  }
  
  // Formatting failed, use the original format string as the message
  return {
    extraAttributes: {},
    formattedMessage: formatString,
    newTemplate: formatString,
  }
}
```

When formatting fails, the original template string is used as both the message and template, ensuring logs are still captured even with malformed templates.

**Sources:** [packages/logfire-api/src/formatter.ts:242-255]()

---

## Code Entity Summary

| Entity | Location | Purpose |
|--------|----------|---------|
| `ChunksFormatter` | [formatter.ts:23-216]() | Core class that parses and formats templates |
| `chunksFormatter` | [formatter.ts:219]() | Singleton instance used throughout codebase |
| `logfireFormatWithExtras()` | [formatter.ts:224-256]() | Public API for formatting with scrubbing integration |
| `LiteralChunk` | [formatter.ts:5-8]() | Interface for literal text chunks |
| `ArgChunk` | [formatter.ts:10-14]() | Interface for field reference chunks |
| `KnownFormattingError` | [formatter.ts:16-21]() | Error class for expected formatting failures |
| `MESSAGE_FORMATTED_VALUE_LENGTH_LIMIT` | [constants.ts:4]() | Maximum length for formatted values (2000) |
| `ATTRIBUTES_MESSAGE_TEMPLATE_KEY` | [constants.ts:9]() | Span attribute key for template string |
| `ATTRIBUTES_MESSAGE_KEY` | [constants.ts:10]() | Span attribute key for formatted message |
| `ATTRIBUTES_SCRUBBED_KEY` | [constants.ts:13]() | Span attribute key for scrubbing metadata |

**Sources:** [packages/logfire-api/src/formatter.ts](), [packages/logfire-api/src/constants.ts]()

---

# Page: Attribute Scrubbing and Data Security

# Attribute Scrubbing and Data Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evals.md](docs/evals.md)
- [docs/managed-variables.md](docs/managed-variables.md)
- [docs/resource-attributes.md](docs/resource-attributes.md)
- [docs/sampling.md](docs/sampling.md)
- [docs/scrubbing.md](docs/scrubbing.md)
- [packages/logfire-api/src/AttributeScrubber.ts](packages/logfire-api/src/AttributeScrubber.ts)
- [packages/logfire-api/src/serializeAttributes.ts](packages/logfire-api/src/serializeAttributes.ts)

</details>



This document describes the attribute scrubbing system in the Logfire JavaScript SDK, which automatically redacts sensitive data (passwords, API keys, tokens, etc.) from span attributes before they are exported to the backend. The scrubbing system prevents accidental exposure of sensitive information in telemetry data.

For information about message formatting and template processing, see [7.1 Message Formatting and Templating](). For general configuration options, see [4 Configuration and Setup]().

## Purpose and Scope

The attribute scrubbing system provides:

- **Automatic redaction** of sensitive data based on regex patterns.
- **Configurable patterns** to match organization-specific sensitive fields.
- **Custom callbacks** for complex scrubbing logic.
- **Metadata tracking** of what was scrubbed and why.
- **Safe key allowlisting** to skip scrubbing for known-safe attributes.
- **Deep object scrubbing** including recursive traversal of arrays and objects.
- **JSON awareness** to scrub sensitive keys inside stringified JSON values.

All scrubbing occurs before data leaves the application, ensuring sensitive information never reaches the Logfire backend or any intermediate systems.

**Sources:** [packages/logfire-api/src/AttributeScrubber.ts:106-133](), [packages/logfire-api/src/serializeAttributes.ts:30-45]()

## Scrubber Architecture

The scrubbing system is built on a class hierarchy with two primary implementations:

```mermaid
classDiagram
    class AttributeScrubber {
        <<interface>>
        +scrubValue(path: JsonPath, value: unknown) [unknown, ScrubbedNote[]]
    }
    
    class BaseScrubber {
        <<interface>>
        +SAFE_KEYS: string[]
    }
    
    class LogfireAttributeScrubber {
        -pattern: RegExp
        -callback?: ScrubCallback
        +SAFE_KEYS: string[]
        +constructor(patterns?: string[], callback?: ScrubCallback)
        +scrubValue(path: JsonPath, value: unknown) [unknown, ScrubbedNote[]]
        -scrub(path, value, notes, seen, depth) unknown
        -redact(path, value, match, notes) unknown
    }
    
    class NoopAttributeScrubber {
        +SAFE_KEYS: string[]
        +scrubValue(path: JsonPath, value: unknown) [unknown, ScrubbedNote[]]
    }
    
    class ScrubbedNote {
        +matched_substring: string
        +path: JsonPath
    }
    
    AttributeScrubber <|-- BaseScrubber
    BaseScrubber <|.. LogfireAttributeScrubber
    BaseScrubber <|.. NoopAttributeScrubber
    LogfireAttributeScrubber ..> ScrubbedNote : creates
```

**Key Components:**

- **`AttributeScrubber`**: Interface defining the recursive `scrubValue` method [packages/logfire-api/src/AttributeScrubber.ts:21-29]().
- **`LogfireAttributeScrubber`**: Production implementation with pattern matching, recursion, and callback support [packages/logfire-api/src/AttributeScrubber.ts:106-121]().
- **`NoopAttributeScrubber`**: No-operation implementation used when scrubbing is disabled [packages/logfire-api/src/logfireApiConfig.ts:103-117]().
- **`ScrubbedNote`**: Records which path was scrubbed and what substring triggered the match [packages/logfire-api/src/AttributeScrubber.ts:4-7]().

**Sources:** [packages/logfire-api/src/AttributeScrubber.ts:1-121](), [packages/logfire-api/src/logfireApiConfig.ts:103-117]()

## Configuration

Scrubbing is configured through the `scrubbing` option in the main configuration:

| Configuration | Type | Description |
|--------------|------|-------------|
| `scrubbing: false` | `boolean` | Disables scrubbing entirely (uses `NoopAttributeScrubber`) [packages/logfire-api/src/logfireApiConfig.ts:80]() |
| `scrubbing.extraPatterns` | `string[]` | Additional regex patterns to match sensitive data [packages/logfire-api/src/logfireApiConfig.ts:19]() |
| `scrubbing.callback` | `ScrubCallback` | Custom function for advanced scrubbing logic [packages/logfire-api/src/AttributeScrubber.ts:15]() |

### Configuration Flow

```mermaid
graph TB
    Configure["configureLogfireApi({<br/>scrubbing: ...})"]
    ResolveScrubber["resolveScrubber()"]
    CheckFalse{"scrubbing === false?"}
    CreateNoop["new NoopAttributeScrubber()"]
    CreateLogfire["new LogfireAttributeScrubber(<br/>extraPatterns, callback)"]
    SetGlobal["logfireApiConfig.scrubber = ..."]
    
    Configure --> ResolveScrubber
    ResolveScrubber --> CheckFalse
    CheckFalse -->|Yes| CreateNoop
    CheckFalse -->|No| CreateLogfire
    CreateNoop --> SetGlobal
    CreateLogfire --> SetGlobal
```

**Sources:** [packages/logfire-api/src/logfireApiConfig.ts:10-21](), [packages/logfire-api/src/logfireApiConfig.ts:68-89]()

## Scrubbing Logic and Data Flow

Attribute scrubbing occurs primarily during attribute serialization before spans are finalized.

### Attribute Serialization Pipeline

The `serializeAttributes` function is the primary entry point for scrubbing all attributes before they are sent to the OpenTelemetry layer [packages/logfire-api/src/serializeAttributes.ts:30-33]().

```mermaid
graph LR
    RawAttrs["Raw Attributes"]
    Scrubber["LogfireAttributeScrubber.scrubValue()"]
    RecursiveScrub["Recursive scrub() traversal"]
    CheckSafe{"Key in SAFE_KEYS?"}
    CheckPattern{"Key/Value matches pattern?"}
    Redact["redact() -> Replacement String"]
    Result["SerializedAttributes"]
    
    RawAttrs --> Scrubber
    Scrubber --> RecursiveScrub
    RecursiveScrub --> CheckSafe
    CheckSafe -->|No| CheckPattern
    CheckPattern -->|Match| Redact
    Redact --> Result
    CheckSafe -->|Yes| Result
```

### Recursive Scrubbing Process
The `scrub` method handles complex data types [packages/logfire-api/src/AttributeScrubber.ts:149-223]():
1. **Strings**: Checks if the string matches the pattern. If it matches and looks like JSON, it attempts to parse and scrub the internal structure [packages/logfire-api/src/AttributeScrubber.ts:150-172]().
2. **Arrays**: Recursively scrubs each element [packages/logfire-api/src/AttributeScrubber.ts:175-187]().
3. **Objects**: Iterates through keys. If a key matches a sensitive pattern, the entire value is redacted [packages/logfire-api/src/AttributeScrubber.ts:206-212]().
4. **Circular References**: Uses a `WeakSet` to detect and handle cycles with `[Scrubbed due to cycle]` [packages/logfire-api/src/AttributeScrubber.ts:180-182]().
5. **Max Depth**: Limits recursion to 100 levels to prevent stack overflows [packages/logfire-api/src/AttributeScrubber.ts:102-103]().

**Sources:** [packages/logfire-api/src/AttributeScrubber.ts:149-223](), [packages/logfire-api/src/serializeAttributes.ts:30-45]()

## Default Scrubbing Patterns

The SDK includes a comprehensive list of default patterns for sensitive data [packages/logfire-api/src/AttributeScrubber.ts:49-66]():

- `password`, `passwd`, `mysql_pwd`
- `secret`, `credential`
- `auth(?!ors?\b)` (matches 'auth' but not 'author')
- `private[._ -]?key`, `api[._ -]?key`
- `session`, `cookie`
- `csrf`, `xsrf`, `jwt`
- `ssn`, `social[._ -]?security`
- `credit[._ -]?card`

## Safe Keys (Scrubbing Bypass)

Attributes in the `SAFE_KEYS` set are never scrubbed, even if they match patterns. This prevents redaction of essential observability metadata [packages/logfire-api/src/AttributeScrubber.ts:69-100]():

- **Code context**: `code.filepath`, `code.function`
- **Database**: `db.statement`, `db.plan`
- **HTTP**: `http.url`, `http.method`, `http.status_code`
- **Logfire internal**: `logfire.msg`, `logfire.level_name`, `logfire.span_type`
- **Exceptions**: `exception.stacktrace`, `exception.type`

**Sources:** [packages/logfire-api/src/AttributeScrubber.ts:69-100](), [packages/logfire-api/src/AttributeScrubber.ts:200-203]()

## Scrubbed Metadata Storage

When scrubbing occurs, metadata is stored in the `logfire.scrubbed` attribute [packages/logfire-api/src/serializeAttributes.ts:39-45]().

| Attribute Key | Purpose |
|---------------|---------|
| `logfire.scrubbed` | An array of `ScrubbedNote` objects detailing the path and the pattern matched [packages/logfire-api/src/constants.ts:13](). |
| `[field_name]` | The value is replaced with a string like `[Scrubbed due to 'pattern']` [packages/logfire-api/src/AttributeScrubber.ts:146](). |

**Sources:** [packages/logfire-api/src/serializeAttributes.ts:39-45](), [packages/logfire-api/src/AttributeScrubber.ts:144-147]()

## Custom Scrubbing Callback

For advanced logic, a `ScrubCallback` can be provided [packages/logfire-api/src/AttributeScrubber.ts:15](). It receives a `ScrubMatch` object containing the path, the regex match, and the original value [packages/logfire-api/src/AttributeScrubber.ts:9-13]().

```typescript
const myScrubber = new LogfireAttributeScrubber([], (match) => {
  if (match.path.includes('user_id')) {
    return `USER_${String(match.value).slice(-4)}`; // Partial masking
  }
  return null; // Fallback to default redaction
});
```

If the callback returns `null` or `undefined`, the default `[Scrubbed due to '...']` string is used [packages/logfire-api/src/AttributeScrubber.ts:137-142]().

**Sources:** [packages/logfire-api/src/AttributeScrubber.ts:9-15](), [packages/logfire-api/src/AttributeScrubber.ts:135-147]()

---

# Page: Cloudflare Tail Worker Export

# Cloudflare Tail Worker Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/logfire-cf-workers/src/TailWorkerExporter.ts](packages/logfire-cf-workers/src/TailWorkerExporter.ts)
- [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts](packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts)

</details>



This document explains the tail worker export mechanism for Cloudflare Workers, which provides asynchronous span export to the Logfire backend. This approach offloads telemetry export from the main worker request path, reducing latency impact on production traffic by utilizing Cloudflare's Tail Workers feature.

For information about configuring Cloudflare Workers in general, see [@pydantic/logfire-cf-workers](#3.4).

## Overview

Cloudflare Workers provide a "tail worker" feature that allows one worker to receive telemetry events (logs, exceptions, and metadata) from another worker asynchronously. The `@pydantic/logfire-cf-workers` package implements this pattern to export OpenTelemetry spans without blocking the main request processing.

### Tail Worker Architecture

```mermaid
graph TB
    subgraph "Main Worker (Producer)"
        [Handler] --> [TailWorkerExporter]
        [TailWorkerExporter] -- "console.log(OTLP_JSON)" --> [Console]
    end
    
    subgraph "Cloudflare Runtime"
        [Console] -- "Automatic Capture" --> [Tail_Events_Queue]
    end
    
    subgraph "Tail Worker (Consumer)"
        [Tail_Events_Queue] -- "Trigger" --> [fetch_handler]
        [fetch_handler] -- "events" --> [exportTailEventsToLogfire]
        [exportTailEventsToLogfire] -- "POST /v1/traces" --> [Logfire_Backend]
    end

    [Handler]:::code
    [TailWorkerExporter]:::code
    [exportTailEventsToLogfire]:::code
    [fetch_handler]:::code

    classDef code font-family:monospace,font-weight:bold;
```
**Sources:** [packages/logfire-cf-workers/src/TailWorkerExporter.ts:8-11](), [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:8-11]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `TailWorkerExporter` | A `SpanExporter` implementation that serializes spans to JSON and outputs them via `console.log()` to be picked up by the tail worker. | [packages/logfire-cf-workers/src/TailWorkerExporter.ts:8-48]() |
| `exportTailEventsToLogfire()` | The primary utility function for the Tail Worker. It parses incoming `TraceItem` events and forwards valid traces to Logfire. | [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:8-36]() |
| `TraceItem` | A simplified interface representing the structure of events delivered by the Cloudflare Tail Worker runtime. | [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:4-6]() |

**Sources:** [packages/logfire-cf-workers/src/TailWorkerExporter.ts:8-48](), [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:4-36]()

## Data Flow and Processing

### 1. Main Worker: Serialization
The `TailWorkerExporter` uses `JsonTraceSerializer` to convert OpenTelemetry `ReadableSpan` objects into OTLP-compatible JSON bytes [packages/logfire-cf-workers/src/TailWorkerExporter.ts:38-39](). 

Before logging, it invokes `cleanNullValues` to remove empty attributes from the resource, scope, and span objects [packages/logfire-cf-workers/src/TailWorkerExporter.ts:18-35](). This optimization reduces the payload size sent through Cloudflare's logging pipeline. The final payload is emitted using `console.log(exportMessage)` [packages/logfire-cf-workers/src/TailWorkerExporter.ts:44]().

### 2. Tail Worker: Extraction
The `exportTailEventsToLogfire` function processes the `TraceItem[]` received by the tail worker. It uses a helper function `findTraceEntry` to scan through all logs and messages within the events [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:18-51]().

```mermaid
flowchart TD
    Start["exportTailEventsToLogfire(events)"] --> CheckToken{"Check LOGFIRE_TOKEN"}
    CheckToken -- "Missing" --> Warn["console.warn & Exit"]
    CheckToken -- "Present" --> FindEntry["findTraceEntry(events)"]
    
    FindEntry --> LoopEvents["For each event in events"]
    LoopEvents --> LoopLogs["For each log in event.logs"]
    LoopLogs --> LoopMsg["For each item in log.message"]
    LoopMsg --> IsTrace{"isTraceEntry?"}
    
    IsTrace -- "Yes (has resourceSpans)" --> Found["Return entry"]
    IsTrace -- "No" --> LoopMsg
    
    Found --> Send["fetch(LOGFIRE_URL/v1/traces)"]
    Send --> End["Return Response"]
```
**Sources:** [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:12-55]()

### 3. Tail Worker: Export
Once a trace entry is found, the worker:
1. Resolves the base URL using `resolveBaseUrl` from the provided environment variables and token [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:17]().
2. Performs a `POST` request to `${url}/v1/traces` [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:24]().
3. Attaches the `LOGFIRE_TOKEN` to the `Authorization` header [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:27]().

## Performance and Reliability

### Benefits
*   **Zero Latency Impact**: The main worker does not perform any network I/O for telemetry. The `TailWorkerExporter.export` call effectively finishes as soon as the local `console.log` is processed [packages/logfire-cf-workers/src/TailWorkerExporter.ts:46]().
*   **Asynchronous Retries**: Since the export happens in a separate worker, failures in the Logfire API or network issues do not affect the response sent to the end-user.
*   **Reduced Main Worker Bundle**: The main worker only needs the exporter logic, while the tail worker handles the complex `fetch` and URL resolution logic.

### Implementation Details
*   **Attribute Cleaning**: The `removeEmptyAttributes` function filters out any attributes where the value object has no keys [packages/logfire-cf-workers/src/TailWorkerExporter.ts:50-58]().
*   **Trace Identification**: The system identifies Logfire trace payloads within the tail logs by checking for the presence of the `resourceSpans` key [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:53-55]().

**Sources:** [packages/logfire-cf-workers/src/TailWorkerExporter.ts:18-58](), [packages/logfire-cf-workers/src/exportTailEventsToLogfire.ts:53-55]()

---

# Page: OpenTelemetry Integration

# OpenTelemetry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/logfire-api/src/constants.ts](packages/logfire-api/src/constants.ts)
- [packages/logfire-api/src/formatter.ts](packages/logfire-api/src/formatter.ts)
- [packages/logfire-api/src/logfireApiConfig.ts](packages/logfire-api/src/logfireApiConfig.ts)
- [packages/logfire-browser/src/index.ts](packages/logfire-browser/src/index.ts)
- [packages/logfire-cf-workers/src/OtlpTransformerTypes.ts](packages/logfire-cf-workers/src/OtlpTransformerTypes.ts)
- [packages/logfire-node/src/logfireConfig.ts](packages/logfire-node/src/logfireConfig.ts)
- [packages/logfire-node/src/sdk.ts](packages/logfire-node/src/sdk.ts)

</details>



This document explains how the Logfire JavaScript SDK integrates with OpenTelemetry, including the use of custom ID generators, span processors, trace exporters, and context management. It covers the technical implementation details of how Logfire leverages OpenTelemetry's instrumentation APIs while adding its own enhancements.

For information about configuring the SDK, see [Configuration and Setup](#4). For details on message formatting and attribute handling before spans reach OpenTelemetry, see [7.1 Message Formatting and Templating]() and [7.2 Attribute Scrubbing and Data Security]().

## OpenTelemetry Foundation

All Logfire SDKs are built on top of OpenTelemetry, using environment-specific SDK implementations that share a common API surface. The core dependency structure demonstrates this layered architecture:

```mermaid
graph TB
    subgraph "Logfire SDK Layer"
        LogfireAPI["logfire<br/>Core API functions"]
        LogfireNode["@pydantic/logfire-node<br/>Node.js SDK"]
        LogfireBrowser["@pydantic/logfire-browser<br/>Browser SDK"]
        LogfireCF["@pydantic/logfire-cf-workers<br/>Cloudflare Workers SDK"]
    end
    
    subgraph "OpenTelemetry API"
        OTelAPI["@opentelemetry/api<br/>Tracer, Span, Context"]
    end
    
    subgraph "OpenTelemetry SDK Implementations"
        NodeSDK["@opentelemetry/sdk-node<br/>NodeSDK"]
        WebTracer["@opentelemetry/sdk-trace-web<br/>WebTracerProvider"]
        CFOTel["@pydantic/otel-cf-workers<br/>WorkersSDK"]
    end
    
    subgraph "OpenTelemetry Exporters"
        OTLPProto["@opentelemetry/exporter-trace-otlp-proto"]
        OTLPHTTP["@opentelemetry/exporter-trace-otlp-http"]
    end
    
    LogfireAPI --> OTelAPI
    LogfireNode --> LogfireAPI
    LogfireBrowser --> LogfireAPI
    LogfireCF --> LogfireAPI
    
    LogfireNode --> NodeSDK
    LogfireBrowser --> WebTracer
    LogfireCF --> CFOTel
    
    NodeSDK --> OTelAPI
    WebTracer --> OTelAPI
    CFOTel --> OTelAPI
    
    LogfireNode --> OTLPProto
    LogfireBrowser --> OTLPHTTP
    LogfireCF --> OTLPHTTP
```

**Sources:** [packages/logfire-api/src/logfireApiConfig.ts:1-2](), [packages/logfire-browser/src/index.ts:1-5](), [packages/logfire-node/src/sdk.ts:10-11]()

The integration follows this pattern:

| Component | Node.js | Browser | Cloudflare Workers |
|-----------|---------|---------|-------------------|
| SDK Class | `NodeSDK` | `WebTracerProvider` | `WorkersSDK` |
| Context Manager | `AsyncLocalStorageContextManager` | `StackContextManager` | `WorkersContextManager` |
| Exporter Format | OTLP/Proto | OTLP/HTTP | OTLP/HTTP |
| Auto-Instrumentation | `getNodeAutoInstrumentations()` | Web instrumentations | Request wrapper |

**Sources:** [packages/logfire-node/src/sdk.ts:5-11](), [packages/logfire-browser/src/index.ts:11-14]()

## Tracer Initialization and Access

The Logfire API accesses the OpenTelemetry tracer through a centralized configuration object. Each environment-specific SDK initializes a `TracerProvider` and registers it globally, making the tracer available through `logfireApiConfig.tracer`.

```mermaid
graph LR
    subgraph "SDK Initialization"
        NodeInit["start()<br/>packages/logfire-node/src/sdk.ts"]
        BrowserInit["configure()<br/>packages/logfire-browser/src/index.ts"]
    end
    
    subgraph "Tracer Access"
        Config["logfireApiConfig.tracer<br/>packages/logfire-api/src/logfireApiConfig.ts"]
    end
    
    subgraph "OpenTelemetry Core"
        TraceAPI["trace.getTracer()<br/>@opentelemetry/api"]
    end
    
    NodeInit --> Config
    BrowserInit --> Config
    
    Config --> TraceAPI
```

**Sources:** [packages/logfire-api/src/logfireApiConfig.ts:98](), [packages/logfire-api/src/logfireApiConfig.ts:128](), [packages/logfire-browser/src/index.ts:178]()

The tracer is obtained from the global OpenTelemetry API but configured with Logfire-specific settings:

**Node.js TracerProvider initialization:**
- Creates `NodeSDK` with custom `idGenerator`, `spanProcessors`, and `instrumentations` [packages/logfire-node/src/sdk.ts:246-261]().
- Registers global tracer provider automatically through `sdk.start()` [packages/logfire-node/src/sdk.ts:263]().

**Browser TracerProvider initialization:**
- Creates `WebTracerProvider` with `ULIDGenerator` and custom resource attributes [packages/logfire-browser/src/index.ts:200-221]().
- Explicitly registers with `tracerProvider.register()` [packages/logfire-browser/src/index.ts:237-240]().

## Context Management and Propagation

Context management ensures that parent-child span relationships are maintained correctly. Each environment uses a context manager suited to its execution model.

**Node.js:**
- Uses `AsyncLocalStorageContextManager` from `@opentelemetry/context-async-hooks` [packages/logfire-node/src/sdk.ts:6]().
- Leverages Node.js's `AsyncLocalStorage` API to track context across async boundaries [packages/logfire-node/src/sdk.ts:249]().

**Browser:**
- Uses `StackContextManager` from `@opentelemetry/sdk-trace-web` [packages/logfire-browser/src/index.ts:11]().
- Allows passing a custom `contextManager` (e.g., `ZoneContextManager`) via `LogfireConfigOptions` [packages/logfire-browser/src/index.ts:80-82]().

**Sources:** [packages/logfire-node/src/sdk.ts:249](), [packages/logfire-browser/src/index.ts:238]()

## ULID-Based Trace and Span ID Generation

Logfire uses a custom `ULIDGenerator` instead of OpenTelemetry's default random ID generator. ULIDs provide time-ordered trace and span IDs.

```mermaid
graph LR
    subgraph "ID Generator Interface"
        OTelInterface["IdGenerator<br/>@opentelemetry/sdk-trace-base"]
    end
    
    subgraph "ULID Implementation"
        ULIDGen["ULIDGenerator<br/>logfire"]
    end
    
    subgraph "SDK Configuration"
        NodeConfig["NodeSDK<br/>packages/logfire-node/src/sdk.ts"]
        BrowserConfig["WebTracerProvider<br/>packages/logfire-browser/src/index.ts"]
    end
    
    ULIDGen -.implements.-> OTelInterface
    NodeConfig --> ULIDGen
    BrowserConfig --> ULIDGen
```

**Sources:** [packages/logfire-node/src/sdk.ts:25](), [packages/logfire-node/src/sdk.ts:254](), [packages/logfire-browser/src/index.ts:54](), [packages/logfire-browser/src/index.ts:222]()

The `ULIDGenerator` implementation provides:
- **Trace IDs**: 128-bit identifiers including a 48-bit timestamp for sorting.
- **Compatibility**: Meets OpenTelemetry's `IdGenerator` interface requirements.

## Span Processing Pipeline

The span processing pipeline controls how spans are exported. Logfire implements custom span processors that wrap OpenTelemetry's standard processors.

```mermaid
graph TB
    subgraph "Span Lifecycle"
        OnStart["span.onStart()"]
        OnEnd["span.onEnd()"]
    end
    
    subgraph "LogfireSpanProcessor"
        LFProc["LogfireSpanProcessor<br/>packages/logfire-node/src/traceExporter.ts"]
    end
    
    subgraph "Internal Processors"
        Console["LogfireConsoleSpanExporter"]
        Batch["BatchSpanProcessor"]
    end
    
    OnStart --> LFProc
    OnEnd --> LFProc
    LFProc --> Console
    LFProc --> Batch
```

**Sources:** [packages/logfire-node/src/traceExporter.ts:32](), [packages/logfire-browser/src/LogfireSpanProcessor.ts:7]()

**Node.js span processor creation:**
The Node.js SDK uses `logfireSpanProcessor` to initialize the pipeline, combining a `BatchSpanProcessor` with an optional console exporter [packages/logfire-node/src/traceExporter.ts:9-14]().

**Browser span processor creation:**
The Browser SDK uses a similar `LogfireSpanProcessor` to handle both console logging and OTLP export [packages/logfire-browser/src/index.ts:223-235]().

## OTLP Trace Export

All Logfire SDKs export trace data using the OpenTelemetry Line Protocol (OTLP).

**Node.js Export:**
- Uses `OTLPTraceExporter` from `@opentelemetry/exporter-trace-otlp-proto` [packages/logfire-node/src/traceExporter.ts:16-30]().
- Supports dynamic `Authorization` headers for token rotation [packages/logfire-node/src/logfireConfig.ts:51]().

**Browser Export:**
- Uses `OTLPTraceExporter` from `@opentelemetry/exporter-trace-otlp-http` [packages/logfire-browser/src/index.ts:3]().
- Includes a custom mechanism for resolving dynamic headers at export time [packages/logfire-browser/src/index.ts:169-176]().

**Sources:** [packages/logfire-node/src/traceExporter.ts:16-30](), [packages/logfire-browser/src/index.ts:224-227]()

## Resource Attributes and Semantic Conventions

Logfire uses OpenTelemetry semantic conventions for metadata like service name, version, and environment.

**Node.js Resource Configuration:**
- Includes `deployment.environment.name` [packages/logfire-node/src/sdk.ts:21]().
- Includes VCS information like `vcs.repository.url.full` and `vcs.repository.ref.revision` [packages/logfire-node/src/sdk.ts:22-23]().
- Merges with standard `envDetector` for automatic environment variable pickup [packages/logfire-node/src/sdk.ts:50]().

**Browser Resource Configuration:**
- Includes browser-specific attributes like `browser.language` [packages/logfire-browser/src/index.ts:202]().
- Includes SDK metadata `telemetry.sdk.name` and `telemetry.sdk.language` [packages/logfire-browser/src/index.ts:205-206]().

**Sources:** [packages/logfire-node/src/sdk.ts:36-50](), [packages/logfire-browser/src/index.ts:200-221]()

## Metrics Support (Node.js)

The Node.js SDK includes support for OpenTelemetry metrics, allowing the capture of system and application metrics alongside traces.

```mermaid
graph TB
    subgraph "Metrics Configuration"
        MetricsOpt["metrics: false | MetricsOptions"]
    end
    
    subgraph "Metric Export"
        PeriodicReader["PeriodicMetricReader"]
        OTLPMetricExporter["OTLPMetricExporter"]
    end
    
    MetricsOpt --> PeriodicReader
    PeriodicReader --> OTLPMetricExporter
```

**Sources:** [packages/logfire-node/src/sdk.ts:31](), [packages/logfire-node/src/sdk.ts:251](), [packages/logfire-node/src/logfireConfig.ts:123-124]()

- **Periodic Reader**: Configured via `periodicMetricReader()` [packages/logfire-node/src/metricExporter.ts:31]().
- **Disabling Metrics**: Users can pass `metrics: false` in `LogfireConfigOptions` to suppress metric collection [packages/logfire-node/src/logfireConfig.ts:124]().

---

# Page: Custom Span Processors and Exporters

# Custom Span Processors and Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cf-producer-worker/src/index.ts](examples/cf-producer-worker/src/index.ts)
- [examples/cf-worker/README.md](examples/cf-worker/README.md)
- [examples/cf-worker/src/index.ts](examples/cf-worker/src/index.ts)
- [examples/nextjs/app/page.tsx](examples/nextjs/app/page.tsx)
- [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts](packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts)
- [packages/logfire-cf-workers/src/index.ts](packages/logfire-cf-workers/src/index.ts)
- [packages/logfire-cf-workers/vite.config.ts](packages/logfire-cf-workers/vite.config.ts)
- [packages/logfire-node/src/LogfireConsoleSpanExporter.ts](packages/logfire-node/src/LogfireConsoleSpanExporter.ts)
- [vite.config.ts](vite.config.ts)

</details>



This document explains how to implement and configure custom span processors and exporters in the logfire-js SDK. Span processors and exporters are OpenTelemetry primitives that allow customization of how telemetry data is processed and exported before it reaches the backend.

For general information about OpenTelemetry integration, see [OpenTelemetry Integration](#7.4). For platform-specific configuration patterns, see [Configuration and Setup](#4).

## Overview

The logfire-js SDK uses OpenTelemetry's span processing pipeline, which consists of two key components:

- **Span Processors**: Control when and how spans are processed (e.g., batching, filtering, transformation).
- **Span Exporters**: Define the destination and format for span data (e.g., OTLP endpoint, console, custom backend).

All logfire SDKs accept custom span processors through configuration, allowing developers to add custom telemetry handling without modifying the core SDK.

### Span Processing Pipeline

```mermaid
graph LR
    Tracer["Tracer<br/>(creates spans)"]
    SP1["SpanProcessor 1<br/>(BatchSpanProcessor)"]
    SP2["SpanProcessor 2<br/>(SimpleSpanProcessor)"]
    Custom["Custom Processor<br/>(additionalSpanProcessors)"]
    Exp1["OTLP Exporter"]
    Exp2["Console Exporter"]
    ExpCustom["Custom Exporter"]
    
    Tracer --> SP1
    Tracer --> SP2
    Tracer --> Custom
    
    SP1 --> Exp1
    SP2 --> Exp2
    Custom --> ExpCustom
```

**Sources:** [packages/logfire-cf-workers/src/index.ts:1-34]()

## Span Processor Interface

Span processors implement the OpenTelemetry `SpanProcessor` interface from `@opentelemetry/sdk-trace-base` [packages/logfire-cf-workers/src/index.ts:1-2](). The interface requires these methods:

| Method | Description | When Called |
|--------|-------------|-------------|
| `onStart(span, parentContext)` | Called when a span is started | Immediately upon span creation |
| `onEnd(span)` | Called when a span ends | When span is completed or closed |
| `shutdown()` | Clean shutdown of the processor | During SDK shutdown |
| `forceFlush()` | Force export of pending spans | On-demand or during graceful shutdown |

Processors can modify spans, filter them, batch them, or forward them to exporters. Common processor implementations include:

- **`SimpleSpanProcessor`**: Exports spans immediately as they end. It is used by logfire-js for console/debug exporters [packages/logfire-cf-workers/src/index.ts:91]().
- **`BatchSpanProcessor`**: Batches spans and exports periodically (used for production OTLP exporters).

**Sources:** [packages/logfire-cf-workers/src/index.ts:1-2](), [packages/logfire-cf-workers/src/index.ts:91]()

## Span Exporter Interface

Span exporters implement the `SpanExporter` interface from `@opentelemetry/sdk-trace-base` [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:3](). The interface requires:

| Method | Required | Description |
|--------|----------|-------------|
| `export(spans, resultCallback)` | Yes | Export a batch of spans and invoke callback with result |
| `shutdown()` | Yes | Clean shutdown, return Promise |
| `forceFlush()` | Optional | Force pending exports to complete |

The `export` method receives `ReadableSpan[]` objects containing all span data:

```mermaid
graph TB
    RS["ReadableSpan"]
    Attrs["attributes: Attributes"]
    Events["events: TimedEvent[]"]
    Links["links: Link[]"]
    Context["spanContext()<br/>spanId, traceId"]
    Parent["parentSpanContext"]
    Resource["resource: Resource"]
    Scope["instrumentationScope"]
    Status["status: SpanStatus"]
    Duration["duration: HrTime"]
    
    RS --> Attrs
    RS --> Events
    RS --> Links
    RS --> Context
    RS --> Parent
    RS --> Resource
    RS --> Scope
    RS --> Status
    RS --> Duration
```

**Sources:** [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:1-3](), [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:35-54]()

## Example: LogfireCloudflareConsoleSpanExporter

The `LogfireCloudflareConsoleSpanExporter` class demonstrates a complete custom exporter implementation for the Cloudflare environment. It formats spans for console output with structured logging [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:18-74]().

### Class Structure

```mermaid
classDiagram
    class SpanExporter {
        <<interface>>
        +export(spans, callback)
        +shutdown() Promise~void~
        +forceFlush() Promise~void~
    }
    
    class LogfireCloudflareConsoleSpanExporter {
        +export(spans, callback)
        +shutdown() Promise~void~
        +forceFlush() Promise~void~
        -sendSpans(spans, done)
        -exportInfo(span)
    }
    
    SpanExporter <|.. LogfireCloudflareConsoleSpanExporter
```

**Sources:** [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:18-74]()

### Implementation Details

The exporter implements required methods:

1. **`export(spans, resultCallback)`** ([packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:19-21]()):
   - Delegates to `sendSpans` with the result callback.
2. **`forceFlush()`** ([packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:23-25]()):
   - Returns a resolved Promise as console output is synchronous.
3. **`shutdown()`** ([packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:26-29]()):
   - Sends empty spans array and calls `forceFlush()`.

### Span Formatting

The exporter extracts logfire-specific level information from span attributes using a `LevelLabels` map [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:5-13]():

```mermaid
graph LR
    Span["span.attributes<br/>['logfire.level_num']"]
    Map["LevelLabels mapping"]
    Type["Console log type"]
    
    Span --> Map
    Map --> Type
    
    Map1["1 → 'trace'"]
    Map2["5 → 'debug'"]
    Map3["9 → 'info'"]
    Map4["10 → 'notice'"]
    Map5["13 → 'warning'"]
    Map6["17 → 'error'"]
    Map7["21 → 'fatal'"]
```

The `exportInfo` method [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:35-54]() transforms `ReadableSpan` objects into a serializable format by converting `hrTime` to microseconds and extracting identifiers from `spanContext()`.

**Output format** [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:62-68]():
```
Logfire: {type} >> {name}
Attributes:
{JSON.stringify(attributes, null, 2)}
---
Span details:
{JSON.stringify(rest, null, 2)}
---
```

**Sources:** [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:5-74]()

## Adding Custom Processors to Configuration

### Cloudflare Workers

The `@pydantic/logfire-cf-workers` package accepts custom span processors via the `additionalSpanProcessors` configuration option in `InProcessConfigOptions` [packages/logfire-cf-workers/src/index.ts:47-51]().

```mermaid
graph TB
    Config["InProcessConfigOptions"]
    Processors["additionalSpanProcessors:<br/>SpanProcessor[]"]
    Built["Built-in processors"]
    Custom["Custom processors"]
    TP["TracerConfig"]
    
    Config --> Processors
    Config --> Built
    Processors --> Custom
    
    Built --> TP
    Custom --> TP
```

**Configuration flow** [packages/logfire-cf-workers/src/index.ts:80-106]():

1. `getInProcessConfig` initializes the `additionalSpanProcessors` array [packages/logfire-cf-workers/src/index.ts:88]().
2. If `config.console === true`, it pushes a `SimpleSpanProcessor` wrapping `LogfireCloudflareConsoleSpanExporter` [packages/logfire-cf-workers/src/index.ts:90-92]().
3. The resulting array is passed into the `TraceConfig` returned to the underlying instrumentation [packages/logfire-cf-workers/src/index.ts:94-104]().

**Example usage pattern** [examples/cf-worker/src/index.ts:23-30]():

```typescript
export default instrument(handler, {
  service: { name: 'cloudflare-worker' },
  console: true, // Automatically adds LogfireCloudflareConsoleSpanExporter
});
```

**Sources:** [packages/logfire-cf-workers/src/index.ts:47-106](), [examples/cf-worker/src/index.ts:23-30]()

### Node.js and Browser SDKs

While the Cloudflare SDK has a specific `additionalSpanProcessors` option, the Node.js SDK uses a similar `LogfireConsoleSpanExporter` [packages/logfire-node/src/LogfireConsoleSpanExporter.ts:39]() to provide colored terminal output [packages/logfire-node/src/LogfireConsoleSpanExporter.ts:91]().

**Sources:** [packages/logfire-node/src/LogfireConsoleSpanExporter.ts:39-91]()

## Processor Lifecycle and Post-Processing

The `instrumentInProcess` function integrates a `postProcessor` that acts on spans before they are finalized [packages/logfire-cf-workers/src/index.ts:102]().

```mermaid
sequenceDiagram
    participant Tracer
    participant Processor as "SpanProcessor"
    participant Post as "postProcessAttributes"
    participant Exporter
    
    Tracer->>Processor: onEnd(span)
    Processor->>Post: postProcessAttributes(spans)
    Note over Post: • Remove null/undefined<br/>• serializeAttributes()
    Post->>Exporter: export(spans)
```

The `postProcessAttributes` function [packages/logfire-cf-workers/src/index.ts:137-149]() performs two critical transformations:
1. **Cleanup**: Deletes attributes with `undefined` or `null` values [packages/logfire-cf-workers/src/index.ts:141-144]().
2. **Serialization**: Applies `serializeAttributes` to ensure complex objects are compatible with the Logfire API [packages/logfire-cf-workers/src/index.ts:146]().

**Sources:** [packages/logfire-cf-workers/src/index.ts:102-149]()

## Common Use Cases

| Use Case | Implementation | Processor Type |
|----------|----------------|----------------|
| Debug logging (Edge) | `LogfireCloudflareConsoleSpanExporter` | `SimpleSpanProcessor` |
| Debug logging (Node) | `LogfireConsoleSpanExporter` | `SimpleSpanProcessor` |
| Custom backend | Implement `SpanExporter` with HTTP client | `BatchSpanProcessor` |
| Span enrichment | Modify `span.attributes` in `onEnd` | Custom |

**Sources:** [packages/logfire-cf-workers/src/LogfireCloudflareConsoleSpanExporter.ts:18-74](), [packages/logfire-node/src/LogfireConsoleSpanExporter.ts:39-134]()

---

# Page: Sampling

# Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evals.md](docs/evals.md)
- [docs/managed-variables.md](docs/managed-variables.md)
- [docs/resource-attributes.md](docs/resource-attributes.md)
- [docs/sampling.md](docs/sampling.md)
- [docs/scrubbing.md](docs/scrubbing.md)
- [examples/node/sampling.ts](examples/node/sampling.ts)
- [packages/logfire-api/src/TailSamplingProcessor.ts](packages/logfire-api/src/TailSamplingProcessor.ts)
- [packages/logfire-api/src/sampling.test.ts](packages/logfire-api/src/sampling.test.ts)
- [packages/logfire-api/src/sampling.ts](packages/logfire-api/src/sampling.ts)

</details>



Sampling controls which traces are exported to Logfire, allowing for a balance between observability depth and data volume. The Logfire SDK supports two primary strategies: **Head Sampling**, which makes decisions at the start of a trace, and **Tail Sampling**, which makes decisions based on the content or performance of a trace as it progresses.

## Sampling Strategies

The SDK provides a flexible configuration interface for sampling via the `SamplingOptions` interface.

| Strategy | Decision Point | Criteria | Use Case |
| :--- | :--- | :--- | :--- |
| **Head Sampling** | Trace Start | Probabilistic (Trace ID ratio) | High-traffic services where a representative percentage of traffic is sufficient. |
| **Tail Sampling** | Trace Span Events | Level, Duration, or custom logic | Ensuring all errors or slow requests are captured, even if total volume is high. |

Sources: `[packages/logfire-api/src/sampling.ts:52-57]()`, `[docs/sampling.md:8-9]()`

## Head Sampling

Head sampling uses a deterministic algorithm to decide if a trace should be recorded when the root span is created.

### Implementation: `checkTraceIdRatio`
The SDK implements a `checkTraceIdRatio` function that matches the OpenTelemetry JS `TraceIdRatioBasedSampler`. It XOR-accumulates 8-character hex chunks of the `traceId` and compares the result against a threshold derived from the sample rate.

- **Rate 1.0**: Always returns `true`.
- **Rate 0.0**: Always returns `false`.
- **Environment Variable**: In Node.js, the `LOGFIRE_TRACE_SAMPLE_RATE` environment variable can be used to set this rate.

Sources: `[packages/logfire-api/src/sampling.ts:64-81]()`, `[docs/sampling.md:23-23]()`

## Tail Sampling

Tail sampling buffers spans and evaluates them against specific criteria before deciding to export the entire trace. This is handled by the `TailSamplingProcessor`.

### Tail Sampling Logic Flow
The following diagram illustrates how the `TailSamplingProcessor` intercepts spans and manages the `TraceBuffer`.

**Tail Sampling Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TSP["TailSamplingProcessor"]
        TB["TraceBuffer"]
        SC["checkSpan()"]
        FB["flushBuffer()"]
        WSP["wrapped: SpanProcessor"]
    end

    subgraph "Natural Language Space"
        SpanStart["Span Start Event"]
        SpanEnd["Span End Event"]
        Decision["Sampling Decision"]
    end

    SpanStart -->|onStart| TSP
    SpanEnd -->|onEnd| TSP
    TSP -->|store in| TB
    TSP --> SC
    SC -->|meets criteria| Decision
    Decision -->|keep| FB
    FB -->|export buffered| WSP
    Decision -->|ignore| TSP
```
Sources: `[packages/logfire-api/src/TailSamplingProcessor.ts:43-172]()`

### levelOrDuration Helper
The `levelOrDuration` function is a convenience factory for common tail sampling patterns. It keeps traces that contain spans exceeding a severity level or a time duration.

- **Default Level**: `notice` (traces with `notice`, `warning`, `error`, or `fatal` are kept).
- **Default Duration**: 5.0 seconds.
- **Background Rate**: An optional probabilistic rate to keep traces that don't meet the thresholds (defaults to 0.0).

Sources: `[packages/logfire-api/src/sampling.ts:87-112]()`, `[docs/sampling.md:30-37]()`

### SpanLevel Utility
The `SpanLevel` class wraps the numeric `logfire.level_num` attribute to provide comparison methods (`gte`, `gt`, `lte`, `lt`) against standard `LevelName` strings.

Sources: `[packages/logfire-api/src/sampling.ts:12-42]()`, `[packages/logfire-api/src/sampling.test.ts:14-46]()`

## TailSamplingProcessor Implementation

The `TailSamplingProcessor` implements the OpenTelemetry `SpanProcessor` interface. It maintains a `Map` of `traceId` to `TraceBuffer`.

### Buffer Lifecycle
1.  **On Start**: When a root span starts, a new `TraceBuffer` is created. All subsequent spans for that `traceId` are pushed into the `events` array of the buffer.
2.  **On Every Event**: The processor calls `checkSpan()`. This calculates the current duration (relative to the trace start) and extracts the `SpanLevel`.
3.  **The Decision**: If the `tail` callback returns a rate that passes the `checkTraceIdRatio`, the buffer is "flushed".
4.  **Flushing**: Once flushed, the trace ID is marked with a `FLUSHED` sentinel. All buffered spans are sent to the `wrapped` processor (usually the exporter), and any future spans for this trace are sent immediately without buffering.
5.  **Cleanup**: When a root span ends, the buffer for that `traceId` is deleted to prevent memory leaks.

Sources: `[packages/logfire-api/src/TailSamplingProcessor.ts:43-119]()`, `[packages/logfire-api/src/TailSamplingProcessor.ts:150-171]()`

### Interaction with Pending Spans
In Node.js, Logfire can emit "pending spans" for long-running operations that haven't finished yet. The `TailSamplingProcessor` specifically ignores spans with the `ATTRIBUTES_SPAN_TYPE_KEY` set to `pending_span` when making a sampling decision. However, once a trace is accepted by a tail sampling decision, any associated pending placeholders are exported normally.

Sources: `[packages/logfire-api/src/TailSamplingProcessor.ts:132-134]()`, `[docs/sampling.md:56-58]()`

## Configuration Examples

### Combining Head and Tail Sampling
You can combine both strategies in the `configure` block.

```ts
import * as logfire from '@pydantic/logfire-node'

logfire.configure({
  sampling: {
    head: 0.5, // Only look at 50% of traces initially
    tail: (spanInfo) => {
      if (spanInfo.level.gte('error')) return 1.0 // Keep 100% of errors in that 50%
      return 0.1 // Keep 10% of non-errors in that 50%
    }
  }
})
```
Sources: `[packages/logfire-api/src/sampling.ts:52-57]()`, `[examples/node/sampling.ts:23-35]()`

### Resource and Scrubbing Interaction
Sampling occurs before data is scrubbed or exported, but the decision-making criteria (like span levels) are derived from the attributes before they reach the final exporter.

Sources: `[docs/resource-attributes.md:15-22]()`, `[docs/scrubbing.md:8-9]()`

---

# Page: Evaluations Framework

# Evaluations Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/evals.md](docs/evals.md)
- [docs/managed-variables.md](docs/managed-variables.md)
- [docs/resource-attributes.md](docs/resource-attributes.md)
- [docs/sampling.md](docs/sampling.md)
- [docs/scrubbing.md](docs/scrubbing.md)
- [packages/logfire-api/README.md](packages/logfire-api/README.md)
- [packages/logfire-api/src/datasets.evaluation.test.ts](packages/logfire-api/src/datasets.evaluation.test.ts)
- [packages/logfire-api/src/datasets.test.ts](packages/logfire-api/src/datasets.test.ts)
- [packages/logfire-api/src/datasets/evaluation.ts](packages/logfire-api/src/datasets/evaluation.ts)
- [packages/logfire-api/src/datasets/index.ts](packages/logfire-api/src/datasets/index.ts)
- [packages/logfire-api/src/datasets/json.ts](packages/logfire-api/src/datasets/json.ts)
- [packages/logfire-api/src/evals/Dataset.ts](packages/logfire-api/src/evals/Dataset.ts)
- [packages/logfire-api/src/evals/__test__/offline.test.ts](packages/logfire-api/src/evals/__test__/offline.test.ts)
- [packages/logfire-api/src/evals/__test__/serialization.test.ts](packages/logfire-api/src/evals/__test__/serialization.test.ts)
- [packages/logfire-api/src/evals/online.ts](packages/logfire-api/src/evals/online.ts)
- [packages/logfire-api/src/evals/otelEmit.ts](packages/logfire-api/src/evals/otelEmit.ts)
- [packages/logfire-api/src/evals/render.ts](packages/logfire-api/src/evals/render.ts)
- [packages/logfire-api/src/evals/spanTree/SpanTree.ts](packages/logfire-api/src/evals/spanTree/SpanTree.ts)
- [packages/logfire-node/README.md](packages/logfire-node/README.md)

</details>



The Evaluations Framework, accessible via the `logfire/evals` subpath, provides a suite of tools for offline experimentation and online monitoring of application logic, particularly for AI/LLM tasks. It implements the same core model as the Python `pydantic-evals` library, allowing for cross-language consistency in how datasets are defined and results are reported.

Sources: [docs/evals.md:8-12](), [packages/logfire-api/src/evals/Dataset.ts:9-16]()

## Core Model Entities

The framework is built around four primary classes that manage the lifecycle of an evaluation:

| Class | Role | Definition |
| :--- | :--- | :--- |
| `Case` | Represents a single test example including inputs, expected output, and metadata. | [packages/logfire-api/src/evals/Case.ts:1-20]() |
| `Dataset` | A collection of cases and dataset-level evaluators grouped for a specific task. | [packages/logfire-api/src/evals/Dataset.ts:71-83]() |
| `Evaluator` | Logic that inspects task results to produce assertions, scores, or labels. | [packages/logfire-api/src/evals/Evaluator.ts:1-10]() |
| `EvaluationReport` | The structured result of a dataset evaluation, containing averages and failure records. | [packages/logfire-api/src/evals/reporting.ts:1-20]() |

### Data Flow: Offline Evaluation

The diagram below illustrates the flow from a defined `Dataset` to a generated `EvaluationReport` through the `evaluate` method.

**Dataset Evaluation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Test Inputs (e.g. 'Hello world')"]
        Expected["Expected Output (e.g. 'POSITIVE')"]
    end

    subgraph "Code Entity Space"
        D["Dataset Class"] --> C["Case Instance"]
        C --> Task["Task Function (User Code)"]
        Task --> Out["Output"]
        
        Out --> Eval["Evaluator.evaluate()"]
        Eval --> Res["EvaluationResult"]
        
        Res --> Rep["EvaluationReport"]
        Rep --> Logfire["Logfire Backend (OTel Spans)"]
    end

    Input -.-> C
    Expected -.-> C
```
Sources: [docs/evals.md:38-47](), [packages/logfire-api/src/evals/Dataset.ts:125-157]()

## Offline Evaluations

Offline evaluations are used to test logic against curated datasets before deployment. They support concurrency control, retries, and progress tracking.

### Implementation Details
- **Concurrency**: Managed via a `Semaphore` to limit simultaneous task execution. [packages/logfire-api/src/evals/Dataset.ts:162-162]()
- **Persistence**: Datasets can be loaded from `.json` or `.yaml` files using `Dataset.fromFile`. [packages/logfire-api/src/evals/Dataset.ts:85-94]()
- **Reporting**: `renderReport` produces a TTY-friendly table of results. [packages/logfire-api/src/evals/render.ts:15-42]()

### Built-in Evaluators
The framework includes several pre-defined evaluators:
- `EqualsExpected`: Direct comparison with `Case.expectedOutput`. [docs/evals.md:147-147]()
- `Contains`: Membership checks for strings, arrays, or objects. [docs/evals.md:149-149]()
- `MaxDuration`: Asserts the task finishes within a time limit. [docs/evals.md:151-151]()
- `HasMatchingSpan`: Inspects the OpenTelemetry span tree produced by the task for specific attributes. [docs/evals.md:152-152]()

Sources: [docs/evals.md:48-105](), [packages/logfire-api/src/evals/Dataset.ts:85-111]()

## Online Evaluations

Online evaluation allows sampling real production calls. It wraps functions using `withOnlineEvaluation` to run evaluators in the background without blocking the main execution path.

### Execution Pattern
1. **Call Span**: A span is opened on the `pydantic-evals` scope. [packages/logfire-api/src/evals/online.ts:2-4]()
2. **Sampling**: Execution is gated by `sampleRate` and `samplingMode` ('correlated' or 'independent'). [packages/logfire-api/src/evals/online.ts:29-34]()
3. **Background Dispatch**: After the main function returns, evaluators run asynchronously. [packages/logfire-api/src/evals/online.ts:5-6]()
4. **OTel Emission**: Results are emitted as `gen_ai.evaluation.result` log events. [packages/logfire-api/src/evals/otelEmit.ts:2-8]()

**Online Evaluation Component Bridge**
```mermaid
graph LR
    subgraph "Application Runtime"
        Wrapper["withOnlineEvaluation()"]
        TaskFunc["Wrapped Task Function"]
    end

    subgraph "Evaluation Pipeline"
        Sampler["Sampling Logic"]
        Queue["Background Evaluation Queue"]
        Logger["OTel Logger (gen_ai.evaluation.result)"]
    end

    Wrapper --> Sampler
    Sampler -- "If Sampled" --> TaskFunc
    TaskFunc -- "On Complete" --> Queue
    Queue --> Logger
```
Sources: [packages/logfire-api/src/evals/online.ts:175-190](), [packages/logfire-api/src/evals/otelEmit.ts:51-68]()

## LLM-as-a-Judge

The `LLMJudge` class facilitates subjective evaluations. Since the SDK is model-agnostic, users must provide a `judge` callback that interacts with their LLM provider of choice.

- **Global Configuration**: Use `setDefaultJudge` to set a provider-wide judge. [docs/evals.md:162-172]()
- **Rubrics**: Judges evaluate outputs against a provided `rubric` string. [docs/evals.md:183-189]()
- **Output Mapping**: The judge's response is mapped to `score` (numeric) and `pass` (boolean) attributes in Logfire. [packages/logfire-api/src/evals/otelEmit.ts:89-98]()

Sources: [docs/evals.md:155-193](), [packages/logfire-api/src/evals/otelEmit.ts:89-98]()

## Evaluation Report Structure

The `EvaluationReport` provides a consolidated view of an experiment's performance.

```ts
export interface EvaluationReport<Inputs, Output, Metadata> {
  name: string;                // Name of the experiment
  cases: ReportCase[];         // Successful evaluations
  failures: ReportCaseFailure[]; // Evaluations that threw errors
  averages: Record<string, number>; // Aggregated scores
  analyses: ReportAnalysis[];  // High-level summaries (e.g. Confusion Matrix)
}
```
Sources: [packages/logfire-api/src/evals/reporting.ts:1-20](), [packages/logfire-api/src/evals/Dataset.ts:157-165]()

---

# Page: Managed Variables

# Managed Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evals.md](docs/evals.md)
- [docs/managed-variables.md](docs/managed-variables.md)
- [docs/resource-attributes.md](docs/resource-attributes.md)
- [docs/sampling.md](docs/sampling.md)
- [docs/scrubbing.md](docs/scrubbing.md)
- [examples/node/variables.ts](examples/node/variables.ts)
- [packages/logfire-api/src/vars.test.ts](packages/logfire-api/src/vars.test.ts)
- [packages/logfire-api/src/vars/composition.test.ts](packages/logfire-api/src/vars/composition.test.ts)
- [packages/logfire-api/src/vars/composition.ts](packages/logfire-api/src/vars/composition.ts)
- [packages/logfire-api/src/vars/errors.ts](packages/logfire-api/src/vars/errors.ts)
- [packages/logfire-api/src/vars/index.ts](packages/logfire-api/src/vars/index.ts)
- [packages/logfire-api/src/vars/instrumentation.test.ts](packages/logfire-api/src/vars/instrumentation.test.ts)
- [packages/logfire-api/vite.config.ts](packages/logfire-api/vite.config.ts)
- [packages/logfire-node/src/vars.ts](packages/logfire-node/src/vars.ts)
- [packages/logfire-node/vite.config.ts](packages/logfire-node/vite.config.ts)

</details>



Managed Variables allow applications to resolve runtime configuration from either local configuration objects or the remote Logfire Variables API. This system supports dynamic rollouts, targeting based on user attributes, and variable composition using a reference syntax.

The functionality is exposed via the `logfire/vars` subpath in the core API and re-exported by `@pydantic/logfire-node/vars` for Node.js environments [packages/logfire-node/src/vars.ts:1-2]().

## Overview and Configuration

Managed variables are integrated into the Logfire SDK configuration. You can provide a static local configuration or enable remote polling from the Logfire backend.

### Local vs. Remote Providers
*   **Local Provider**: Uses a `VariablesConfig` object passed during SDK initialization. Useful for testing, local development, or static configuration [docs/managed-variables.md:12-34]().
*   **Remote Provider**: Requires a `LOGFIRE_API_KEY`. It can be configured to block the application until the first configuration is fetched (`blockBeforeFirstResolve`) and can use polling or Server-Sent Events (SSE) for updates [docs/managed-variables.md:45-58]().

### Variable Resolution Logic
The system resolves variables based on the following precedence and logic:
1.  **Context Overrides**: Manual overrides set via `variable.override()` [packages/logfire-api/src/vars.test.ts:194-197]().
2.  **Targeting Rules**: Matches against `attributes` or `targetingKey` using conditions like `value-equals`, `value-is-in`, or `value-matches-regex` [packages/logfire-api/src/vars/index.ts:150-205]().
3.  **Rollout**: Probabilistic distribution defined in the configuration [packages/logfire-api/src/vars/index.ts:146-148]().
4.  **Code Default**: The fallback value provided in the `defineVar` call [packages/logfire-api/src/vars.test.ts:74-78]().

### Data Flow: Variable Resolution
The following diagram illustrates how a variable request flows through the provider system to return a `ResolvedVariable`.

**Variable Resolution Flow**
```mermaid
graph TD
    subgraph "Application Space"
        A["defineVar('key')"] --> B["variable.get(options)"]
    end

    subgraph "Code Entity Space (logfire/vars)"
        B --> C["getVariableProvider()"]
        C --> D{"Provider Type?"}
        D -- "Local" --> E["LocalVariableProvider"]
        D -- "Remote" --> F["LogfireRemoteVariableProvider"]
        
        E --> G["resolveVariable()"]
        F --> G
        
        G --> H["Apply Targeting Rules"]
        H --> I["Handle Composition (@{ref}@)"]
        I --> J["Apply Codec .parse()"]
        J --> K["new ResolvedVariable<T>()"]
    end

    K --> L["Return to App"]
```
Sources: [packages/logfire-api/src/vars.test.ts:3-19](), [packages/logfire-api/src/vars/index.ts:83-119](), [packages/logfire-api/src/vars/index.ts:225-228]()

## Defining Variables

Variables are defined using `defineVar` for standard values and `defineTemplateVar` for values containing Handlebars-style placeholders.

### `defineVar`
Used for values that are parsed once by a codec. It supports complex types via the `VariableCodec` interface, which includes a `jsonSchema` for validation and a `parse` function [packages/logfire-api/src/vars/index.ts:23-28]().

### `defineTemplateVar`
Specifically for strings that require runtime rendering with inputs (e.g., `Hello {{name}}`). It requires a `templateInputsSchema` to validate that the provided inputs match the placeholders in the resolved string [docs/managed-variables.md:67-79]().

### Variable Options
| Option | Type | Description |
| :--- | :--- | :--- |
| `default` | `T \| ResolveFunction<T>` | The fallback value or a function to compute it [packages/logfire-api/src/vars/index.ts:32](). |
| `codec` | `VariableCodec<T>` | Logic to parse/serialize the value (e.g., JSON parsing) [packages/logfire-api/src/vars/index.ts:31](). |
| `templateInputsSchema` | `JsonSchema` | JSON Schema for `{{mustache}}` variables in templates [packages/logfire-api/src/vars/index.ts:34](). |

Sources: [packages/logfire-api/src/vars/index.ts:30-35](), [docs/managed-variables.md:36-38]()

## Composition and Reference Syntax

Logfire Variables support **Composition**, where one variable's value can reference another using the `@{variable_name}@` syntax [docs/managed-variables.md:62-66]().

*   **Recursive Expansion**: References are expanded recursively before the final value is passed to the codec's `parse` method [docs/managed-variables.md:64-65]().
*   **Safety Limits**: The system detects circular dependencies (`VariableCompositionCycleError`) and limits nesting depth (`VariableCompositionDepthError`) [packages/logfire-api/src/vars/errors.ts:5-11]().
*   **Literal Escaping**: Use `\@{name}@` to treat the sequence as literal text [docs/managed-variables.md:87]().

**Composition and Rendering Sequence**
```mermaid
sequenceDiagram
    participant App as Application
    participant Var as ResolvedVariable
    participant Comp as Composition Engine
    participant Codec as VariableCodec

    App->>Var: get({ attributes })
    Var->>Comp: expandReferences(serializedValue)
    Note over Comp: Resolves @{other_var}@
    Comp-->>Var: Fully Expanded String
    Var->>Codec: parse(expandedString)
    Codec-->>Var: Typed Value (T)
    Var-->>App: ResolvedVariable<T>
    
    rect rgb(240, 240, 240)
    Note over App, Var: For Template Variables
    App->>Var: render({ user: 'Ada' })
    Var->>Var: renderSerializedTemplate(inputs)
    Note over Var: Replaces {{user}}
    Var-->>App: Final String
    end
```
Sources: [packages/logfire-api/src/vars/index.ts:106-111](), [packages/logfire-api/src/vars/composition.ts:7-9](), [docs/managed-variables.md:81-85]()

## Targeting and Context

Variables can be resolved with specific context to influence which "label" (version of the value) is selected.

### Targeting Keys and Attributes
When calling `.get()`, you can provide:
*   `targetingKey`: A unique identifier (e.g., `userId`) used for stable hash-based rollouts [packages/logfire-api/src/vars/index.ts:59]().
*   `attributes`: Key-value pairs used to match `overrides` in the configuration (e.g., `plan: 'enterprise'`) [packages/logfire-api/src/vars/index.ts:56]().

### Targeting Context
The `targetingContext` function allows setting a `targetingKey` for all variable resolutions within an asynchronous scope using OpenTelemetry Context API [packages/logfire-api/src/vars.test.ts:198-204]().

### Baggage Integration
Resolved variables can propagate their selected labels to downstream services via OpenTelemetry Baggage using `resolved.withContext(callback)`. This attaches `logfire.variables.<name>=<label>` to the active context [packages/logfire-api/src/vars/index.ts:113-118]().

Sources: [packages/logfire-api/src/vars/index.ts:55-59](), [examples/node/variables.ts:132-139](), [docs/managed-variables.md:111-120]()

## Validation and Management API

The SDK provides utilities for validating and syncing variable definitions with the Logfire platform.

*   **`variablesValidate()`**: Checks local definitions against the server or a config object. It identifies `referenceErrors`, `referenceCycles`, and `templateFieldIssues` [packages/logfire-api/src/vars/index.ts:248-252]().
*   **`variablesPushConfig()`**: Uploads local variable configurations to the Logfire Variables API. It supports a `strict` mode to block updates if validation issues (like cycles) are found [docs/managed-variables.md:109-110]().
*   **`variablesPushTypes()`**: Synchronizes the JSON schemas and type names defined in code to the Logfire UI, enabling better schema validation in the remote dashboard [packages/logfire-api/src/vars.test.ts:17]().

Sources: [packages/logfire-api/src/vars.test.ts:207-210](), [packages/logfire-api/src/vars/index.ts:43-49]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [examples/browser/package.json](examples/browser/package.json)
- [examples/nextjs-bun/package.json](examples/nextjs-bun/package.json)
- [examples/nextjs/package.json](examples/nextjs/package.json)
- [examples/node/index.ts](examples/node/index.ts)
- [package.json](package.json)
- [packages/logfire-browser/src/index.test.ts](packages/logfire-browser/src/index.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/create-npm-token.sh](scripts/create-npm-token.sh)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the Logfire JavaScript SDK monorepo. It covers the development workflow, tooling setup (based on Vite+), CI/CD pipeline, and best practices for making contributions.

For detailed information about specific aspects of development:
- Repository organization and package structure: see [Monorepo Structure](#8.1)
- Build system, toolchain, and release process: see [Build and Release Process](#8.2)
- Test setup, running tests, and testing patterns: see [Testing](#8.3)

## Getting Started

### Prerequisites

The repository requires specific development tools and runtimes:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | >=24.14.1 <25 | Primary runtime environment [package.json:25-34]() |
| pnpm | 11.5.2 | Package manager [package.json:35]() |
| Vite+ (`vp`) | 0.2.1 | Unified toolchain entrypoint [package.json:21-23]() |

The SDK uses `pnpm` catalogs to manage shared dependencies like OpenTelemetry and TypeScript across the monorepo [pnpm-workspace.yaml:30-62]().

### Initial Setup

Clone the repository and install dependencies using the Vite+ wrapper:

```bash
git clone https://github.com/pydantic/logfire-js
cd logfire-js
vp install
```

The `vp install` command (aliased in [CLAUDE.md:31]()) ensures a consistent environment by installing dependencies for all packages defined in [pnpm-workspace.yaml:1-3]().

## Development Workflow

### Key Scripts and Commands

The root [package.json:6-17]() and [CLAUDE.md:26-83]() define the standard development lifecycle:

| Command | Script | Purpose |
|---------|--------|---------|
| `pnpm run build` | `vp run --filter "./packages/*" build` | Build all SDK packages |
| `pnpm run dev` | `vp run --filter "./packages/*" --parallel dev` | Start watch mode for all packages |
| `pnpm run test` | `vp run --filter "./packages/*" test` | Run Vitest suites across packages |
| `pnpm run check` | `pnpm run build && vp check && ...` | Comprehensive pre-flight check |
| `pnpm run format` | `vp fmt . --write` | Format code using `oxfmt` |
| `pnpm run changeset-add`| `pnpm changeset add` | Create a versioning changeset |

### Local CI Checks

Before pushing changes, it is recommended to run the full check suite:

```bash
pnpm run check
```

This script [package.json:15]() builds the project, runs static analysis via `vp check`, performs TypeScript type checking, and executes all tests.

## CI/CD Pipeline

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main<br/>.github/workflows/main.yml:3-5"]
        PR["Pull Request<br/>.github/workflows/main.yml:6"]
    end
    
    subgraph "Build Job (CI)"
        CHECKOUT["Checkout Code<br/>actions/checkout@v4"]
        VP_SETUP["Setup Vite+ & Node 24<br/>voidzero-dev/setup-vp@v1"]
        INSTALL["vp install<br/>.github/workflows/main.yml:24"]
        BUILD["vp build<br/>.github/workflows/main.yml:27"]
        STATIC["vp check<br/>.github/workflows/main.yml:30"]
        TYPECHECK["vp typecheck<br/>.github/workflows/main.yml:33"]
        TEST["vp test<br/>.github/workflows/main.yml:36"]
    end
    
    subgraph "Release Job"
        REL_VP["Setup Vite+"]
        CHANGESETS["changesets/action@v1<br/>publish: pnpm run release<br/>.github/workflows/main.yml:68"]
        NPM_PUBLISH["pnpm publish -r<br/>package.json:16"]
        GH_RELEASE["Create GitHub Releases<br/>.github/workflows/main.yml:73-89"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    CHECKOUT --> VP_SETUP
    VP_SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> STATIC
    STATIC --> TYPECHECK
    TYPECHECK --> TEST
    
    TEST -->|"success &&<br/>ref == main"| REL_VP
    REL_VP --> CHANGESETS
    CHANGESETS --> NPM_PUBLISH
    NPM_PUBLISH --> GH_RELEASE
```

**Sources:** [.github/workflows/main.yml:1-90](), [package.json:6-18]()

The GitHub Actions workflow implements a strict pipeline. The `release` job only triggers on the `main` branch after a successful build [.github/workflows/main.yml:41](). It uses a granular NPM token created for the `@pydantic` scope [scripts/create-npm-token.sh:24]().

## Version Management with Changesets

The monorepo uses Changesets for automated versioning and changelog generation [package.json:20]().

1. **Add Changeset**: Run `pnpm run changeset-add` [package.json:17]().
2. **Commit**: Include the generated `.changeset/*.md` file in your PR.
3. **Automated PR**: Upon merging to `main`, a "Version Packages" PR is automatically created by the `changesets/action` [.github/workflows/main.yml:66]().
4. **Publish**: Merging the version PR triggers the `release` script which publishes all packages to NPM [package.json:16]().

## Tooling Integration

### Unified Toolchain (Vite+)

The project has migrated to Vite+ (`vp`) to unify the developer experience [CLAUDE.md:23](). 

- **Static Analysis**: `vp check` replaces multiple disparate linting tools [CLAUDE.md:55]().
- **Formatting**: `vp fmt` provides extremely fast formatting [package.json:13]().
- **Testing**: `vp run <pkg>#test` targets Vitest within specific packages [CLAUDE.md:61-69]().

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        CORE["Core API"]
        NODE_SDK["Node.js SDK"]
        CF_SDK["Cloudflare SDK"]
        BROWSER_SDK["Browser SDK"]
    end

    subgraph "Code Entity Space"
        CORE_PKG["packages/logfire-api"]
        NODE_PKG["packages/logfire-node"]
        CF_PKG["packages/logfire-cf-workers"]
        BROWSER_PKG["packages/logfire-browser"]
        
        CORE_ENTRY["logfire/index.ts"]
        NODE_ENTRY["logfire-node/src/index.ts"]
        
        CORE_PKG --- CORE_ENTRY
        NODE_PKG --- NODE_ENTRY
    end

    CORE --> CORE_PKG
    NODE_SDK --> NODE_PKG
    CF_SDK --> CF_PKG
    BROWSER_SDK --> BROWSER_PKG
```

**Sources:** [CLAUDE.md:9-17](), [pnpm-workspace.yaml:1-3]()

## Contributing Guidelines

### Development Conventions
- **Runtime Safety**: Browser code must avoid Node-only APIs; Cloudflare code must respect `workerd` constraints [CLAUDE.md:120-121]().
- **Dependency Management**: Use the `catalog:` protocol in `package.json` to reference shared versions defined in the workspace root [pnpm-workspace.yaml:30-62]().
- **Testing**: Tests live alongside source files as `*.test.ts` and use Vitest [CLAUDE.md:104-105](). See [packages/logfire-browser/src/index.test.ts]() for a comprehensive example of mocking OpenTelemetry providers.

**Sources:** [package.json:1-36](), [.github/workflows/main.yml:1-90](), [CLAUDE.md:1-141](), [pnpm-workspace.yaml:1-82]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [examples/browser/package.json](examples/browser/package.json)
- [examples/nextjs-bun/package.json](examples/nextjs-bun/package.json)
- [examples/nextjs/package.json](examples/nextjs/package.json)
- [examples/node/index.ts](examples/node/index.ts)
- [package.json](package.json)
- [packages/logfire-browser/src/index.test.ts](packages/logfire-browser/src/index.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [tsconfig.base.json](tsconfig.base.json)

</details>



## Purpose and Scope

This document describes the physical organization of the Logfire JavaScript SDK monorepo, including workspace configuration, directory layout, package relationships, and build orchestration. 

**Related Documentation:**
- Build and release process: See page 8.2
- Testing infrastructure: See page 8.3
- Core API package internals: See page 3.1
- Node.js SDK specifics: See page 3.2

## Workspace Configuration

The repository is configured as a **pnpm workspaces monorepo**, with workspace definitions in `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-3](). The monorepo name is `@pydantic/logfire-monorepo` [package.json:2]().

### Workspace Globs

Three workspace patterns are defined in `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-3]():

| Pattern | Purpose | Matches |
|---------|---------|---------|
| `packages/*` | Core SDK packages for distribution | `logfire-api`, `logfire-node`, `logfire-browser`, `logfire-cf-workers`, `otel-cf-workers`, `tooling-config` |
| `examples/*` | Integration examples and demos | `node`, `express`, `browser`, `nextjs`, `cf-worker`, `cf-tail-worker`, `deno` |

### Build Orchestration

The monorepo uses **Vite+** (`vp`) for task orchestration and as the primary JavaScript toolchain entrypoint [CLAUDE.md:23](). Vite+ manages builds, testing, and linting across the workspaces [package.json:6-17]().

**Key Tooling Features:**
- **Vite+ (`vp`)**: Handles `build`, `dev`, `test`, and `typecheck` tasks [package.json:8-11]().
- **Shared Catalogs**: Dependency versions are managed centrally in `pnpm-workspace.yaml` using the `catalog:` feature [pnpm-workspace.yaml:30-62]().
- **Changesets**: Used for version management and automated release notes [package.json:20]().

**Sources:** [package.json:1-36](), [pnpm-workspace.yaml:1-82](), [CLAUDE.md:21-25]()

## Directory Structure

The monorepo follows a standard workspace layout with separation between publishable packages and development resources:

**Directory Structure Diagram**

```mermaid
graph TD
    Root["Repository Root (/)"]
    
    Root --> PackagesDir["packages/"]
    Root --> ExamplesDir["examples/"]
    Root --> RootPkgJson["package.json"]
    Root --> WorkspaceYaml["pnpm-workspace.yaml"]
    Root --> Git[" .gitignore "]
    Root --> Claude["CLAUDE.md"]
    
    PackagesDir --> API["logfire-api/"]
    PackagesDir --> Node["logfire-node/"]
    PackagesDir --> Browser["logfire-browser/"]
    PackagesDir --> CF["logfire-cf-workers/"]
    PackagesDir --> OTelCF["otel-cf-workers/"]
    PackagesDir --> Tooling["tooling-config/"]
    
    API --> APIPkg["package.json (name: logfire)"]
    Node --> NodePkg["package.json (name: @pydantic/logfire-node)"]
    Browser --> BrowserPkg["package.json (name: @pydantic/logfire-browser)"]
    CF --> CFPkg["package.json (name: @pydantic/logfire-cf-workers)"]
    OTelCF --> OTelCFPkg["package.json (name: @pydantic/otel-cf-workers)"]
    
    ExamplesDir --> ExNode["node/"]
    ExamplesDir --> ExExpress["express/"]
    ExamplesDir --> ExBrowser["browser/"]
    ExamplesDir --> ExNextJS["nextjs/"]
    ExamplesDir --> ExCFDir["cf-worker/"]
```

**Sources:** [pnpm-workspace.yaml:1-3](), [CLAUDE.md:9-18](), [.gitignore:1-11]()

## Package Organization

### Core Packages

The `packages/` directory contains publishable NPM packages, each with its own build configuration and dependencies:

#### logfire (Core API)

The **foundational package** providing shared functionality across all environments. Located at `packages/logfire-api/`, published as `logfire` on NPM [CLAUDE.md:11](). This package:
- Contains no environment-specific code [CLAUDE.md:119]().
- Exports core logging methods such as `span`, `startSpan`, `info`, `debug`, and `error` [CLAUDE.md:87]().
- Implements `AttributeScrubber` for sensitive data redaction [CLAUDE.md:90]().
- Implements message template formatting via `logfireFormatWithExtras()` [CLAUDE.md:89]().

**Sources:** [CLAUDE.md:11-12](), [CLAUDE.md:87-93](), [CLAUDE.md:119]()

#### @pydantic/logfire-node

The **Node.js-specific SDK** that extends `logfire`. Located at `packages/logfire-node/` [CLAUDE.md:12](). It:
- Provides Node SDK setup and automatic instrumentation [CLAUDE.md:12]().
- Owns Node SDK configuration and environment variable handling via `logfireConfig.ts` [CLAUDE.md:117]().
- Supports variables like `LOGFIRE_TOKEN`, `LOGFIRE_SERVICE_NAME`, and `LOGFIRE_CONSOLE` [CLAUDE.md:118]().

**Sources:** [CLAUDE.md:12](), [CLAUDE.md:117-118]()

#### @pydantic/logfire-browser

The **browser-specific SDK** for client-side instrumentation. Located at `packages/logfire-browser/` [CLAUDE.md:15](). It:
- Adapts Logfire to browser tracing [CLAUDE.md:15]().
- Avoids Node-only APIs to ensure compatibility with web environments [CLAUDE.md:121]().
- Includes tests for resource attributes such as `browser.language` and `telemetry.sdk.name` [packages/logfire-browser/src/index.test.ts:206-211]().

**Sources:** [CLAUDE.md:15](), [CLAUDE.md:121](), [packages/logfire-browser/src/index.test.ts:206-211]()

#### @pydantic/logfire-cf-workers & @pydantic/otel-cf-workers

- **@pydantic/logfire-cf-workers**: Adapts Logfire to Cloudflare Workers [CLAUDE.md:13]().
- **@pydantic/otel-cf-workers**: Low-level Cloudflare Workers OpenTelemetry implementation used by the Logfire wrapper [CLAUDE.md:14]().
- Both packages must stay compatible with Worker runtime constraints [CLAUDE.md:120]().

**Sources:** [CLAUDE.md:13-14](), [CLAUDE.md:120]()

### Examples Directory

The `examples/` directory contains sample applications demonstrating SDK usage across platforms [CLAUDE.md:17](). These serve as integration testing environments and reference implementations [CLAUDE.md:124-125]().

Examples include:
- `examples/node`: Basic Node.js script usage [examples/node/index.ts:1-64]().
- `examples/browser`: Web-specific instrumentation [examples/browser/package.json:1-26]().
- `examples/cf-worker`: Cloudflare Workers integration [pnpm-lock.yaml:206]().
- `examples/nextjs`: Next.js integration [examples/nextjs/package.json:1-22]().

**Sources:** [CLAUDE.md:17-18](), [examples/node/index.ts:1-64](), [examples/nextjs/package.json:1-22]()

## Package Dependency Graph

The packages follow a hierarchy where runtime-specific SDKs depend on the core API:

**Package Dependency Diagram**

```mermaid
graph TB
    API["logfire<br/>(packages/logfire-api/)"]
    Node["@pydantic/logfire-node<br/>(packages/logfire-node/)"]
    Browser["@pydantic/logfire-browser<br/>(packages/logfire-browser/)"]
    CF["@pydantic/logfire-cf-workers<br/>(packages/logfire-cf-workers/)"]
    OTelCF["@pydantic/otel-cf-workers<br/>(packages/otel-cf-workers/)"]
    
    Node -->|"depends on"| API
    Browser -->|"depends on"| API
    CF -->|"depends on"| API
    CF -->|"depends on"| OTelCF
    
    subgraph "External"
        OTelAPI["@opentelemetry/api"]
    end
    
    API -.->|"wraps"| OTelAPI
```

### Dependency Rules

| Rule | Description | Rationale |
|------|-------------|-----------|
| **Core Isolation** | `packages/logfire-api` should not depend on runtime-specific packages [CLAUDE.md:119](). | Ensures core remains runtime-agnostic. |
| **Runtime Extension** | Runtime packages depend on `logfire` and add environment-specific configuration [CLAUDE.md:88](). | Consistent API across platforms. |
| **Workspace Linking** | Examples use `workspace:*` to depend on local packages [examples/browser/package.json:18](). | Enables testing local changes without publishing. |

**Sources:** [CLAUDE.md:87-88](), [CLAUDE.md:119](), [examples/browser/package.json:18-21]()

## Build Orchestration with Vite+

Vite+ (`vp`) coordinates tasks across the monorepo. Key scripts are defined in the root `package.json`:

### Workspace Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `vp run --filter "./packages/*" build` | Build all packages [package.json:8](). |
| `test` | `vp run --filter "./packages/*" test` | Run tests across all packages [package.json:10](). |
| `typecheck` | `vp run --filter "./packages/*" typecheck` | Run TypeScript compiler checks [package.json:11](). |
| `check` | `pnpm run build && vp check && ...` | Comprehensive pre-release verification [package.json:15](). |

**Sources:** [package.json:6-17]()

## Development Environment Requirements

The monorepo enforces specific runtime and tool versions:

- **Node.js**: Version 24 required via `engines` [package.json:26]() and `devEngines` [package.json:31]().
- **Package Manager**: pnpm 11.5.2 [package.json:35]().
- **TypeScript**: Shared configuration in `tsconfig.base.json` [tsconfig.base.json:1-36]().

**Sources:** [package.json:25-36](), [tsconfig.base.json:1-36]()

## Ignored Files and Artifacts

The `.gitignore` configuration excludes build artifacts and sensitive data:

| Pattern | Purpose |
|---------|---------|
| `node_modules` | Dependency storage [ .gitignore:1 ](). |
| `packages/*/*.tgz` | Local package tarballs [ .gitignore:3 ](). |
| `.env` | Environment secrets [ .gitignore:6 ](). |
| `**/.turbo` | Legacy build cache [ .gitignore:8 ](). |

**Sources:** [.gitignore:1-11]()

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [examples/browser/package.json](examples/browser/package.json)
- [examples/nextjs-bun/package.json](examples/nextjs-bun/package.json)
- [examples/nextjs/package.json](examples/nextjs/package.json)
- [package.json](package.json)
- [packages/logfire-browser/src/index.test.ts](packages/logfire-browser/src/index.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/create-npm-token.sh](scripts/create-npm-token.sh)

</details>



This document describes the build system, module output formats, versioning workflow, and continuous integration/deployment pipeline used in the Logfire JavaScript SDK monorepo. This covers the technical aspects of transforming source TypeScript code into distributable npm packages and automating quality checks and releases.

For information about the monorepo's organizational structure and package relationships, see [8.1 Monorepo Structure](). For testing strategies and running tests, see [8.3 Testing]().

## Overview

The Logfire JavaScript SDK uses a modern build pipeline centered on **Vite+** (a specialized Vite wrapper) for compilation, **Changesets** for versioning, and **GitHub Actions** for continuous integration and automated releases. All packages in the monorepo produce optimized outputs to maximize compatibility across different JavaScript runtime environments.

**Sources:** [.github/workflows/main.yml:1-63](), [package.json:1-36]()

## Build System Architecture

The build system operates at two levels: workspace-level orchestration using `vp` (Vite+ CLI) and package-level compilation.

```mermaid
graph TB
    subgraph "Workspace Root"
        RootPkg["package.json<br/>Workspace Scripts"]
        PnpmWorkspace["pnpm-workspace.yaml"]
    end
    
    subgraph "Package-Level Build (Each Package)"
        PkgJson["packages/*/package.json<br/>Build Scripts"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Build Tools"
        VP["vp (Vite+)<br/>Monorepo Task Runner"]
        Vite["Vite<br/>JavaScript Bundler"]
        TSC["tsc<br/>TypeScript Compiler"]
    end
    
    subgraph "Source Files"
        TS["src/**/*.ts<br/>TypeScript Source"]
    end
    
    subgraph "Build Outputs"
        Dist["dist/<br/>Bundled Assets"]
    end
    
    RootPkg --> VP
    VP --> PkgJson
    PkgJson --> Vite
    PkgJson --> TSC
    
    TS --> Vite
    TS --> TSC
    
    Vite --> Dist
    TSC --> Dist
```

**Sources:** [package.json:6-18](), [pnpm-workspace.yaml:1-3]()

### Workspace Orchestration

The workspace root uses `vp` to coordinate builds across multiple packages. The `package.json` defines scripts that filter and execute commands across the monorepo.

| Script | Command | Purpose |
|--------|---------|---------|
| `npm run build` | `vp run --filter "./packages/*" build` | Build all packages in dependency order [package.json:8]() |
| `npm run dev` | `vp run --filter "./packages/*" --parallel dev` | Parallel watch mode for development [package.json:9]() |
| `npm run test` | `vp run --filter "./packages/*" test` | Run tests across all packages [package.json:10]() |
| `npm run check` | `pnpm run build && vp check && ...` | Full validation suite including static checks [package.json:15]() |

**Sources:** [package.json:6-18]()

### Package-Level Build Configuration

Each package leverages `vp` for its specific build needs. For example, in the browser example, the build process combines TypeScript compilation for type safety with Vite for bundling.

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsc && vp build` | Compile types and bundle assets [examples/browser/package.json:8]() |
| `dev` | `vp dev` | Start development server [examples/browser/package.json:7]() |

**Sources:** [examples/browser/package.json:6-11]()

## Quality Assurance Pipeline

Before release, all code must pass four quality gates defined in the `check` script and CI workflow.

```mermaid
graph TD
    subgraph "Quality Gates"
        BuildGate["Build Verification<br/>vp run build"]
        StaticCheck["Static Checks<br/>vp check"]
        TypeCheck["Type Checking<br/>vp run typecheck"]
        TestGate["Unit Tests<br/>vp run test"]
    end
    
    subgraph "CI Pipeline"
        CI["GitHub Actions Workflow"]
    end
    
    subgraph "Result"
        Pass["All Gates Pass<br/>✓ Proceed to Release"]
        Fail["Any Gate Fails<br/>✗ Block Release"]
    end
    
    CI --> BuildGate
    BuildGate --> StaticCheck
    StaticCheck --> TypeCheck
    TypeCheck --> TestGate
    
    TestGate --> |Success| Pass
    BuildGate --> |Fail| Fail
    StaticCheck --> |Fail| Fail
    TypeCheck --> |Fail| Fail
    TestGate --> |Fail| Fail
```

**Sources:** [package.json:15](), [.github/workflows/main.yml:26-36]()

### Static Checks and Type Checking

The pipeline uses `vp check` for linting and static analysis [package.json:12](). Type checking is performed using `vp run typecheck`, which typically invokes `tsc` across the filtered packages [package.json:11]().

### Testing with Vitest

Tests are executed via `vp run test` [package.json:10](). The test environment uses `vite-plus/test`, which provides a Vitest-compatible API including `describe`, `it`, `expect`, and `vi` for mocking [packages/logfire-browser/src/index.test.ts:2]().

**Sources:** [packages/logfire-browser/src/index.test.ts:2-4]()

## Versioning with Changesets

The monorepo uses **Changesets** to manage semantic versioning and changelogs.

### Developer Workflow

Developers add a changeset when contributing code that requires a version bump:
```bash
pnpm changeset-add
```
This script maps to `pnpm changeset add`, which creates a new markdown file in the `.changeset` directory documenting the change level (patch, minor, or major) and description.

**Sources:** [package.json:17](), [package.json:20]()

## CI/CD Workflow

The automation is handled by GitHub Actions in `.github/workflows/main.yml`.

### The `build` Job
This job runs on every push and pull request to ensure code integrity.
1. **Setup**: Uses `voidzero-dev/setup-vp@v1` with Node 24 [.github/workflows/main.yml:17-21]().
2. **Installation**: Runs `vp install --frozen-lockfile` [.github/workflows/main.yml:24]().
3. **Validation**: Executes build, static checks, typecheck, and tests in sequence [.github/workflows/main.yml:26-36]().

### The `release` Job
This job runs only on successful builds on the `main` branch [.github/workflows/main.yml:41]().
1. **Authentication**: Requires `NPM_TOKEN` and `GITHUB_TOKEN` [.github/workflows/main.yml:70-71]().
2. **Publishing**: Uses `changesets/action@v1` to execute `pnpm run release` [.github/workflows/main.yml:64-68]().
3. **GitHub Release**: Automatically creates GitHub tags and releases for each published package using `jq` to parse the `publishedPackages` output [.github/workflows/main.yml:73-89]().

**Sources:** [.github/workflows/main.yml:38-90]()

## Publishing Process

The publishing process is triggered by the `release` script in the root `package.json`:
```bash
pnpm run build && pnpm publish -r --access public
```
This ensures that all packages are freshly built before being published to the npm registry with public access.

**Sources:** [package.json:16]()

### Token Management
For CI publishing, a granular npm token is required. The repository includes a helper script `scripts/create-npm-token.sh` to create tokens with:
- Scopes for `@pydantic` [scripts/create-npm-token.sh:24]()
- Access to the `logfire` package [scripts/create-npm-token.sh:25]()
- 2FA bypass for CI environments [scripts/create-npm-token.sh:27]()

**Sources:** [scripts/create-npm-token.sh:1-45]()

## Dependency Management

The monorepo uses **pnpm catalogs** to maintain consistent versions of core dependencies like OpenTelemetry and TypeScript across all packages and examples.

```yaml
catalog:
  '@opentelemetry/api': ^1.9.1
  '@opentelemetry/sdk-node': '>=0.219.0 <0.300.0'
  typescript: ^6.0.3
```

Packages reference these versions using the `catalog:` protocol, ensuring that an update in the workspace root catalog propagates to all packages simultaneously.

**Sources:** [pnpm-workspace.yaml:30-63](), [pnpm-lock.yaml:7-102]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-cf-workers/src/index.test.ts](packages/logfire-cf-workers/src/index.test.ts)
- [packages/logfire-cf-workers/src/vite-env.d.ts](packages/logfire-cf-workers/src/vite-env.d.ts)
- [packages/logfire-node/src/__test__/sdk.test.ts](packages/logfire-node/src/__test__/sdk.test.ts)
- [packages/otel-cf-workers/.gitignore](packages/otel-cf-workers/.gitignore)
- [plans/001-resource-attributes-node-browser.md](plans/001-resource-attributes-node-browser.md)

</details>



This document describes the testing infrastructure and best practices for the Logfire JavaScript SDK monorepo. It covers the test framework configuration, test organization, execution workflows, and common testing patterns used throughout the codebase.

For information about the build and release process, see [Build and Release Process](#8.2). For information about the overall monorepo structure, see [Monorepo Structure](#8.1).

## Test Framework and Configuration

The monorepo uses **Vitest** as its test framework across all packages. Vitest was selected for its fast execution speed, native ESM support, and compatibility with Vite's build infrastructure already used in the monorepo [AGENTS.md:21-23]().

Test execution is orchestrated through **pnpm** and **Vite+** (`vp`), which enables efficient parallel test execution across multiple packages. The root `package.json` and `AGENTS.md` define the primary test commands:

```bash
# Run all package tests
pnpm run test

# Run focused checks for one package
vp run logfire#test

# Run a single test by name
vp run logfire#test -- -t "test name pattern"
```

**Sources:** [AGENTS.md:21-23](), [AGENTS.md:47-70]()

## Test Organization Structure

Tests follow a **co-location pattern**, where test files are placed alongside the source code they test within the `src/` directory of each package. Test files use the `.test.ts` naming convention [AGENTS.md:104-105]().

```mermaid
graph TB
    subgraph "Monorepo Root"
        ROOT_PKG["package.json<br/>test: pnpm run test"]
        AGENTS["AGENTS.md<br/>Test guidance"]
    end
    
    subgraph "Package: logfire-api"
        API_SRC["src/index.ts<br/>API implementation"]
        API_TEST["src/index.test.ts<br/>API tests"]
        API_SCRUB_SRC["src/AttributeScrubber.ts"]
        API_SCRUB_TEST["src/AttributeScrubber.test.ts"]
    end
    
    subgraph "Package: logfire-node"
        NODE_SRC["src/sdk.ts"]
        NODE_TEST["src/__test__/sdk.test.ts"]
    end
    
    subgraph "Package: logfire-cf-workers"
        CF_SRC["src/index.ts"]
        CF_TEST["src/index.test.ts"]
    end
    
    ROOT_PKG --> API_TEST
    ROOT_PKG --> NODE_TEST
    ROOT_PKG --> CF_TEST
    
    API_TEST -."tests"-.-> API_SRC
    API_SCRUB_TEST -."tests"-.-> API_SCRUB_SRC
    NODE_TEST -."tests"-.-> NODE_SRC
    CF_TEST -."tests"-.-> CF_SRC
```

While most packages use co-location, some packages like `logfire-node` use a dedicated `__test__` directory within `src` for complex SDK integration tests [packages/logfire-node/src/__test__/sdk.test.ts:1-2]().

**Sources:** [AGENTS.md:104-105](), [packages/logfire-api/src/index.test.ts:1-34](), [packages/logfire-node/src/__test__/sdk.test.ts:1-2]()

## Running Tests

### Running All Tests
Execute tests across all packages from the monorepo root:
```bash
pnpm run test
```

### CI/CD Integration
The CI pipeline runs tests as part of the build verification process. The `check` script in the root `package.json` executes type checking, linting, and tests sequentially [AGENTS.md:52-56]().

### Examples as Integration Tests
Examples in the `examples/` directory serve as validation for integration behavior when package-level unit tests do not cover the full runtime path (e.g., Express middleware or Cloudflare Worker bindings) [AGENTS.md:124-127]().

**Sources:** [AGENTS.md:47-56](), [AGENTS.md:124-127]()

## Testing Patterns and Best Practices

### Mocking OpenTelemetry APIs
Since the Logfire SDK wraps OpenTelemetry, tests must mock the OpenTelemetry API to verify that spans are created correctly. The codebase uses a sophisticated mocking pattern in `packages/logfire-api/src/index.test.ts` to simulate the OTel tracer and context [packages/logfire-api/src/index.test.ts:42-161]().

```mermaid
graph TB
    subgraph "Code Entity Space (Mocks)"
        MS["makeSpan()"]
        MC["makeContext()"]
        TM["tracerMock"]
        SM["spanMock"]
    end

    subgraph "Natural Language Space (System Roles)"
        ROLE_TRACER["OTel Tracer Simulator"]
        ROLE_SPAN["Span Recorder"]
        ROLE_CTX["Context Manager"]
    end

    MS -.-> ROLE_SPAN
    MC -.-> ROLE_CTX
    TM -.-> ROLE_TRACER
    
    TM --"returns"--> SM
    ROLE_TRACER --"manages"--> ROLE_SPAN
```

The `mocks` object in `index.test.ts` provides helpers like `makeSpan` to track calls to `setAttribute`, `setStatus`, and `end` [packages/logfire-api/src/index.test.ts:88-103]().

### Testing SDK Configuration (Node.js)
In `logfire-node`, tests verify the interaction between environment variables and code configuration. The `MockNodeSDK` class is used to intercept the options passed to the OpenTelemetry `NodeSDK` [packages/logfire-node/src/__test__/sdk.test.ts:83-112]().

```mermaid
graph LR
    subgraph "logfire-node Test Logic"
        CFG["configure()"]
        SDK_START["SDK.start()"]
    end

    subgraph "Mock Entities"
        M_SDK["MockNodeSDK"]
        M_PROC["traceProcessor"]
    end

    CFG --> SDK_START
    SDK_START --"instantiates"--> M_SDK
    M_SDK --"verifies"--> M_PROC
```

**Sources:** [packages/logfire-api/src/index.test.ts:42-187](), [packages/logfire-node/src/__test__/sdk.test.ts:83-162]()

### Key Attribute Assertions
Tests verify that Logfire correctly maps its high-level API to OTel semantic conventions and Logfire-specific attributes [packages/logfire-api/src/index.test.ts:6-17]().

| Attribute Key | Source Constant | Purpose |
|--------------|----------------|---------|
| `logfire.msg_template` | `ATTRIBUTES_MESSAGE_TEMPLATE_KEY` | The un-interpolated message string [packages/logfire-api/src/constants.ts:17]() |
| `logfire.msg` | `ATTRIBUTES_MESSAGE_KEY` | The formatted message with values [packages/logfire-api/src/constants.ts:16]() |
| `logfire.level` | `ATTRIBUTES_LEVEL_KEY` | The numeric log level [packages/logfire-api/src/constants.ts:15]() |
| `logfire.span_type` | `ATTRIBUTES_SPAN_TYPE_KEY` | Distinguishes between `log` and `span` [packages/logfire-api/src/constants.ts:20]() |

**Sources:** [packages/logfire-api/src/index.test.ts:6-17](), [packages/logfire-api/src/index.ts:12-25]()

## Specialized Testing Scenarios

### Cloudflare Workers Validation
Tests for `@pydantic/logfire-cf-workers` verify that the package correctly re-exports core API functions while providing specialized `instrument` wrappers for the Worker runtime [packages/logfire-cf-workers/src/index.test.ts:9-24]().

### Error Fingerprinting
Tests in `packages/logfire-api/src/index.test.ts` specifically verify that `reportError` captures stack traces and generates fingerprints using `canonicalizeError` [packages/logfire-api/src/index.test.ts:26-27](), [packages/logfire-api/src/index.test.ts:202-206]().

### Deterministic Testing
As per the `AGENTS.md` guidance, tests should prefer exact assertions over fuzzy matching. When testing formatted errors or stack traces, stack strings should be mocked to ensure assertions remain deterministic across different environments [AGENTS.md:106-107]().

**Sources:** [packages/logfire-cf-workers/src/index.test.ts:1-39](), [packages/logfire-api/src/index.test.ts:202-206](), [AGENTS.md:106-107]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/express/.env.example](examples/express/.env.example)
- [examples/express/app.ts](examples/express/app.ts)
- [packages/logfire-api/CHANGELOG.md](packages/logfire-api/CHANGELOG.md)
- [packages/logfire-api/README.md](packages/logfire-api/README.md)
- [packages/logfire-api/package.json](packages/logfire-api/package.json)
- [packages/logfire-api/src/index.test.ts](packages/logfire-api/src/index.test.ts)
- [packages/logfire-api/src/index.ts](packages/logfire-api/src/index.ts)
- [packages/logfire-browser/CHANGELOG.md](packages/logfire-browser/CHANGELOG.md)
- [packages/logfire-browser/package.json](packages/logfire-browser/package.json)
- [packages/logfire-cf-workers/CHANGELOG.md](packages/logfire-cf-workers/CHANGELOG.md)
- [packages/logfire-cf-workers/package.json](packages/logfire-cf-workers/package.json)
- [packages/logfire-node/CHANGELOG.md](packages/logfire-node/CHANGELOG.md)
- [packages/logfire-node/README.md](packages/logfire-node/README.md)
- [packages/logfire-node/package.json](packages/logfire-node/package.json)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the `logfire-js` monorepo. It serves as a technical reference for implementation details and data flow logic.

## Core Concepts

### Span
The fundamental unit of observability in Logfire. While based on OpenTelemetry Spans, Logfire distinguishes between "logs" (zero-duration events) and "spans" (events with duration).
*   **Implementation**: Spans are created via `logfire.span()`, `logfire.startSpan()`, or level-specific helpers like `logfire.info()`.
*   **Data Flow**: When a span is created, it is assigned a `logfire.msg_template` and level. If a callback is provided to `logfire.span()`, the span automatically closes when the callback finishes [packages/logfire-api/src/index.ts:1248-1262]().
*   **Sources**: [packages/logfire-api/src/index.ts:58-85](), [packages/logfire-api/src/index.ts:1225-1264]()

### Pending Span
A placeholder span emitted to the backend immediately when a long-running operation starts. This allows the Logfire UI to show "in-progress" spans before they have finished.
*   **Processor**: Managed by the `PendingSpanProcessor` [packages/logfire-api/src/PendingSpanProcessor.ts:11-15]().
*   **Behavior**: When a span starts, a "pending" version is exported. When the real span ends, the backend correlates the two using the Span ID.
*   **Sources**: [packages/logfire-api/src/index.ts:31-31](), [packages/logfire-api/CHANGELOG.md:52-53]()

### Attribute Scrubbing
The process of removing sensitive information (like passwords or API keys) from span attributes before they are exported.
*   **Implementation**: Controlled by `LogfireAttributeScrubber` [packages/logfire-api/src/index.ts:12-12]().
*   **Configuration**: Can be customized or disabled via `ScrubbingOptions` in `configure()` [packages/logfire-api/src/index.ts:48-48]().
*   **Sources**: [packages/logfire-api/src/index.ts:12-12](), [packages/logfire-cf-workers/CHANGELOG.md:209-209]()

## System Architecture Mapping

The following diagram maps natural language concepts to the specific code entities that implement them within the SDK.

### Telemetry Lifecycle
"I want to record an event" $\rightarrow$ `logfire.info()` $\rightarrow$ `Tracer.startSpan()` $\rightarrow$ `SpanProcessor` $\rightarrow$ `Exporter`.

```mermaid
graph TD
    subgraph "Public API (logfire package)"
        A["logfire.info() / .span()"] --> B["resolveLogOptions()"]
        B --> C["TheTraceAPI.getTracer()"]
    end

    subgraph "Internal Processing (logfire-api)"
        C --> D["PendingSpanProcessor"]
        D --> E["TailSamplingProcessor"]
        E --> F["AttributeScrubber"]
    end

    subgraph "Platform SDKs"
        F --> G["@pydantic/logfire-node"]
        F --> H["@pydantic/logfire-browser"]
        F --> I["@pydantic/logfire-cf-workers"]
    end

    G --> J["OTLPTraceExporter (Proto)"]
    H --> K["OTLPTraceExporter (HTTP)"]
    I --> L["@pydantic/otel-cf-workers"]
```
**Sources**: [packages/logfire-api/src/index.ts:185-200](), [packages/logfire-node/package.json:85-87](), [packages/logfire-browser/package.json:58-58]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Baggage** | Contextual information passed between services. Logfire can project baggage into span attributes. | [packages/logfire-api/src/index.ts:166-167]() |
| **Fingerprinting** | A mechanism to group similar errors together in the UI based on stack trace analysis. | [packages/logfire-api/src/fingerprint.ts:1-10]() |
| **Head Sampling** | Sampling decisions made at the start of a trace (probabilistic). | [packages/logfire-api/src/sampling.ts:33-33]() |
| **Tail Sampling** | Decisions made after a span finishes, often based on duration or error status. | [packages/logfire-api/src/TailSamplingProcessor.ts:15-20]() |
| **Message Template** | A string with placeholders (e.g., `User {id} logged in`) used to generate consistent span names. | [packages/logfire-api/src/constants.ts:17-17]() |
| **Managed Variable** | Remote configuration values that can be updated without redeploying code. | [packages/logfire-api/src/index.ts:75-75]() |

## Data Flow: Cloudflare Workers Tail Export

Cloudflare Workers use a unique "Tail Worker" pattern where logs are processed out-of-band to avoid adding latency to the main request.

```mermaid
graph LR
    subgraph "Main Worker"
        A["Request"] --> B["instrument() wrapper"]
        B --> C["Execute Handler"]
    end

    subgraph "Cloudflare Infrastructure"
        C --> D["Trace Events Buffer"]
    end

    subgraph "Tail Worker"
        D --> E["exportTailEventsToLogfire()"]
        E --> F["Logfire API"]
    end
```
**Sources**: [packages/logfire-cf-workers/CHANGELOG.md:257-258](), [packages/logfire-cf-workers/package.json:51-51]()

## Abbreviations

*   **OTel**: OpenTelemetry.
*   **OTLP**: OpenTelemetry Protocol (the format used to send data to Logfire).
*   **CF**: Cloudflare.
*   **ULID**: Universally Unique Lexicographically Sortable Identifier (used for some internal ID generation) [packages/logfire-api/src/ULIDGenerator.ts:1-10]().

## Evaluation Framework (Evals)

Terms specific to the `logfire/evals` subpath used for testing LLM outputs and system performance.

*   **Dataset**: A collection of `Case` objects [packages/logfire-api/CHANGELOG.md:81-85]().
*   **Evaluator**: A class or function that scores a result (e.g., `LLMJudge`, `Equals`) [packages/logfire-api/CHANGELOG.md:83-83]().
*   **Online Evaluation**: Running evaluators against live production traffic using `withOnlineEvaluation` [packages/logfire-api/CHANGELOG.md:83-84]().

**Sources**: [packages/logfire-api/CHANGELOG.md:81-88](), [packages/logfire-api/package.json:51-60]()