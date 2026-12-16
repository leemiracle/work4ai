<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 1 Overview · fetched 2026-11-25 -->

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

