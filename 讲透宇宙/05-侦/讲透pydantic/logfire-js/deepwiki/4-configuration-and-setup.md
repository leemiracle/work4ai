<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 4 Configuration and Setup · fetched 2026-11-25 -->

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

