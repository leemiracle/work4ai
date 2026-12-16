<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 7 Advanced Topics · fetched 2026-11-25 -->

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

