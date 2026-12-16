<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 9 Glossary · fetched 2026-11-25 -->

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