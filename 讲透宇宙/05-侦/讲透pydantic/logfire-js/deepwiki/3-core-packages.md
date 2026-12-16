<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 3 Core Packages · fetched 2026-11-25 -->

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

