<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 19 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/audit-logs-api.md](docs/audit-logs-api.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/faq.md](docs/faq.md)
- [docs/how-to-guides/codex-logfire-exporter.md](docs/how-to-guides/codex-logfire-exporter.md)
- [docs/how-to-guides/mcp-access.md](docs/how-to-guides/mcp-access.md)
- [docs/how-to-guides/mcp-server.md](docs/how-to-guides/mcp-server.md)
- [docs/how-to-guides/skills.md](docs/how-to-guides/skills.md)
- [docs/images/concepts/spans.png](docs/images/concepts/spans.png)
- [docs/images/concepts/trace.png](docs/images/concepts/trace.png)
- [docs/images/guide/mcp-access.png](docs/images/guide/mcp-access.png)
- [docs/integrations/codex.md](docs/integrations/codex.md)
- [docs/reference/advanced/managed-variables/ab-testing.md](docs/reference/advanced/managed-variables/ab-testing.md)
- [docs/reference/advanced/managed-variables/configuration-reference.md](docs/reference/advanced/managed-variables/configuration-reference.md)
- [docs/reference/advanced/managed-variables/index.md](docs/reference/advanced/managed-variables/index.md)
- [docs/reference/advanced/managed-variables/remote.md](docs/reference/advanced/managed-variables/remote.md)
- [docs/reference/advanced/managed-variables/templates-and-composition.md](docs/reference/advanced/managed-variables/templates-and-composition.md)
- [docs/why.md](docs/why.md)
- [logfire-api/logfire_api/_internal/config.pyi](logfire-api/logfire_api/_internal/config.pyi)
- [logfire-api/logfire_api/_internal/config_params.pyi](logfire-api/logfire_api/_internal/config_params.pyi)
- [logfire-api/logfire_api/_internal/constants.pyi](logfire-api/logfire_api/_internal/constants.pyi)
- [logfire-api/logfire_api/_internal/integrations/httpx.pyi](logfire-api/logfire_api/_internal/integrations/httpx.pyi)
- [logfire-api/logfire_api/_internal/main.pyi](logfire-api/logfire_api/_internal/main.pyi)
- [logfire-api/logfire_api/_internal/metrics.pyi](logfire-api/logfire_api/_internal/metrics.pyi)
- [logfire-api/logfire_api/_internal/tracer.pyi](logfire-api/logfire_api/_internal/tracer.pyi)
- [logfire-api/logfire_api/variables/abstract.pyi](logfire-api/logfire_api/variables/abstract.pyi)
- [logfire-api/pyproject.toml](logfire-api/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_push_variables.py](tests/test_push_variables.py)
- [tests/test_variables.py](tests/test_variables.py)
- [uv.lock](uv.lock)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the Logfire project. It aims to provide a clear understanding of these terms, often including their implementation details, data flow, key functions, classes, and relevant code pointers.

## Span

In Logfire, a "span" represents a single operation within a trace. It encapsulates the execution of a specific task, such as an HTTP request, a database query, or a function call. Spans have a name, a start time, an end time, and a set of attributes (key-value pairs) that provide context about the operation. Spans can be nested, forming a hierarchical structure that represents the flow of execution in a distributed system. Logfire leverages OpenTelemetry's span concept.

The core implementation of a Logfire span is `_LogfireWrappedSpan` [logfire-api/logfire_api/_internal/tracer.pyi:47-73](), which wraps an OpenTelemetry `Span` object. This wrapper allows Logfire to add custom behaviors, such as in-span metrics, custom exception recording, and lifecycle tracking.

### Span Lifecycle

```mermaid
graph TD
    A[Start Span] --> B{Is it a root span?};
    B -- Yes --> C[Create new Trace ID];
    B -- No --> D[Inherit Trace ID from parent];
    C --> E[Generate Span ID];
    D --> E;
    E --> F[Record Start Time];
    F --> G[Add Attributes];
    G --> H[Execute Operation];
    H -- Success --> I[Record End Time];
    H -- Failure --> J[Record Exception];
    J --> I;
    I --> K[Process Span (e.g., by SpanProcessors)];
    K --> L[Export Span];
```
Sources:
- [logfire-api/logfire_api/_internal/tracer.pyi:47-73]()
- [docs/images/concepts/spans.png]()
- [docs/images/concepts/trace.png]()

## Pending Span

A "pending span" is a special type of span used by Logfire to provide real-time visibility into operations that are still in progress. When a span starts, a corresponding "pending span" is immediately emitted to the Logfire backend. This allows the UI to display ongoing operations even before they complete. Once the actual span finishes, it replaces the pending span in the backend.

The `PendingSpanProcessor` [logfire-api/logfire_api/_internal/tracer.pyi:95-106]() is responsible for creating and emitting these pending spans. It intercepts spans at their start (`on_start` method) and generates a "pending" representation that is sent to the exporter. The `ATTRIBUTES_PENDING_SPAN_REAL_PARENT_KEY` [logfire-api/logfire_api/_internal/constants.pyi:15]() attribute is used to link the pending span to its eventual completed counterpart.

Sources:
- [logfire-api/logfire_api/_internal/tracer.pyi:95-106]()
- [logfire-api/logfire_api/_internal/constants.pyi:15]()

## Write Token

A "write token" is an authentication credential used to send telemetry data (spans, logs, metrics) to the Logfire platform. It grants permission to write data to a specific Logfire project. Write tokens are typically generated within the Logfire UI and should be kept secure.

Logfire uses `LogfireCredentials` [logfire-api/logfire_api/_internal/config.pyi:7]() to manage authentication. The `LOGFIRE_TOKEN_REGION_PATTERN` [logfire-api/logfire_api/_internal/config.pyi:31]() is used to validate the region associated with a token.

Sources:
- [logfire-api/logfire_api/_internal/config.pyi:7]()
- [logfire-api/logfire_api/_internal/config.pyi:31]()

## Read Token

A "read token" is an authentication credential used to query data from the Logfire platform. It grants permission to read telemetry data from a specific Logfire project, typically for programmatic access via the Query Client or DB API. Read tokens have more restricted permissions than write tokens.

The `logfire auth` CLI command [CHANGELOG.md:82]() is used to manage authentication, including the storage of read tokens. The `logfire projects status` command [CHANGELOG.md:85]() can work with a saved read token alone.

Sources:
- [CHANGELOG.md:82]()
- [CHANGELOG.md:85]()

## Scrubbing

"Scrubbing" is the process of redacting sensitive information from telemetry data before it is sent to the Logfire platform. This is crucial for data privacy and security. Logfire allows users to define patterns (e.g., regular expressions) to identify and replace sensitive values in span attributes, log messages, and other telemetry fields.

The `Scrubber` [logfire-api/logfire_api/_internal/config.pyi:23]() class and `ScrubbingOptions` [logfire-api/logfire_api/_internal/config.pyi:23]() dataclass are central to this functionality. The `NOOP_SCRUBBER` [logfire-api/logfire_api/_internal/config.pyi:23]() is a placeholder for when no scrubbing is configured. The `ATTRIBUTES_SCRUBBED_KEY` [logfire-api/logfire_api/_internal/constants.pyi:24]() attribute might be used to indicate that a field has been scrubbed. The `speed up default scrubbing pattern matching` [CHANGELOG.md:72]() entry in the changelog indicates ongoing optimization efforts for this feature.

Sources:
- [logfire-api/logfire_api/_internal/config.pyi:23]()
- [logfire-api/logfire_api/_internal/constants.pyi:24]()
- [CHANGELOG.md:72]()

## Tail Sampling

"Tail sampling" is a sampling strategy where the decision to sample a trace is made after the entire trace has been collected. This allows for more intelligent sampling decisions based on the characteristics of the complete trace, such as whether it contains errors or specific attributes. Logfire's tail sampling ensures that important traces are not dropped prematurely.

The `TailSamplingProcessor` [logfire-api/logfire_api/_internal/config.pyi:37]() is the OpenTelemetry `SpanProcessor` responsible for implementing tail sampling. The changelog mentions that `tail-sampling buffers` [CHANGELOG.md:43]() are kept until every span in the trace has ended, highlighting the "tail" aspect of this sampling method. The `should_sample` function [logfire-api/logfire_api/_internal/tracer.pyi:107-111]() determines if a span should be sampled, potentially using the `ATTRIBUTES_SAMPLE_RATE_KEY` [logfire-api/logfire_api/_internal/constants.pyi:34]() attribute.

Sources:
- [logfire-api/logfire_api/_internal/config.pyi:37]()
- [CHANGELOG.md:43]()
- [logfire-api/logfire_api/_internal/tracer.pyi:107-111]()
- [logfire-api/logfire_api/_internal/constants.pyi:34]()

## Managed Variable

A "managed variable" (also referred to as "variables") is a dynamic configuration parameter that can be managed remotely through the Logfire platform. This includes feature flags, prompt templates, and other configurable values that can be updated without deploying new code. Managed variables support targeting, A/B testing, and rollouts.

The `logfire.variables` module [logfire-api/logfire_api/_internal/main.pyi:17]() provides the SDK for interacting with managed variables. Key classes include `Variable` [logfire-api/logfire_api/_internal/main.pyi:17](), `TemplateVariable` [logfire-api/logfire_api/_internal/main.pyi:17](), and `VariablesConfig` [logfire-api/logfire_api/_internal/main.pyi:17](). The `VariableProvider` [logfire-api/logfire_api/variables/abstract.pyi]() interface defines how variables are resolved, with `LocalVariableProvider` [tests/test_variables.py:41]() and `LogfireRemoteVariableProvider` [tests/test_variables.py:42]() being concrete implementations. The `VariablesConfig` [logfire-api/logfire_api/_internal/config.pyi:38]() dataclass holds the configuration for managed variables. The changelog entry `Make managed variable pushes strict by default` [CHANGELOG.md:53]() indicates a change in behavior for how these variables are updated.

### Managed Variable Resolution Flow

```mermaid
graph TD
    A[Application Code Requests Variable] --> B{Is Variable Cached Locally?};
    B -- Yes --> C[Return Cached Value];
    B -- No --> D[Query VariableProvider];
    D -- LocalProvider --> E[Resolve from Local Config];
    D -- RemoteProvider --> F[Fetch from Logfire Platform];
    F -- Success --> G[Cache Value Locally];
    G --> C;
    F -- Failure --> H[Handle Error/Fallback];
    E --> C;
```
Sources:
- [logfire-api/logfire_api/_internal/main.pyi:17]()
- [logfire-api/logfire_api/_internal/config.pyi:38]()
- [logfire-api/logfire_api/variables/abstract.pyi]()
- [tests/test_variables.py:41]()
- [tests/test_variables.py:42]()
- [CHANGELOG.md:53]()

## Gateway

The "Logfire AI Gateway" is a proxy service that sits between your application and various LLM providers. It provides unified key management, spending limits, provider failover, and enhanced observability for LLM interactions.

The `logfire gateway` CLI subcommand [CHANGELOG.md:62]() is used to manage the gateway. The `LOGFIRE_BASE_URL` [CHANGELOG.md:62]() environment variable can be used to configure the gateway's base URL.

Sources:
- [CHANGELOG.md:62]()

## MCP (Model Context Protocol)

"MCP" stands for "Model Context Protocol." It's a protocol that allows LLMs (Large Language Models) to access external tools and data, including observability data from Logfire. The Logfire MCP Server provides an interface for LLMs to query traces, logs, and metrics.

The `Logfire MCP Server` [docs/how-to-guides/mcp-server.md:5-11]() is a key component. It enables LLMs to query telemetry data and manage dashboards, alerts, and issues. The server can be configured with a `LOGFIRE_MCP_URL` [docs/how-to-guides/mcp-server.md:35]() environment variable. The documentation also details how to configure various MCP clients like Claude Code [docs/how-to-guides/mcp-server.md:120-132]() and Codex [docs/how-to-guides/mcp-server.md:147-152]() to connect to the Logfire MCP server.

### MCP Server Interaction

```mermaid
graph TD
    A[LLM Agent] --> B[MCP Client (e.g., Claude Code)];
    B --> C[Logfire MCP Server];
    C --> D[Logfire Platform API];
    D --> E[Telemetry Data (Traces, Logs, Metrics)];
    E --> D;
    D --> C;
    C --> B;
    B --> A;
```
Sources:
- [docs/how-to-guides/mcp-server.md:5-11]()
- [docs/how-to-guides/mcp-server.md:35]()
- [docs/how-to-guides/mcp-server.md:120-132]()
- [docs/how-to-guides/mcp-server.md:147-152]()

## Skill

In the context of AI agents and MCP, a "skill" refers to a specific capability or tool that an LLM agent can use. Logfire provides a set of coding agent skills that allow LLMs to interact with Logfire's observability features, such as instrumenting code, querying traces, and managing projects.

These skills are typically installed as plugins for MCP clients [docs/how-to-guides/mcp-server.md:21-24](). The `logfire coding agent skills` [docs/how-to-guides/mcp-server.md:24]() include instrumentation and querying capabilities. The changelog mentions `Use canonical URLs between published Logfire skills` [CHANGELOG.md:16](), indicating that skills are published and managed.

Sources:
- [docs/how-to-guides/mcp-server.md:21-24]()
- [docs/how-to-guides/mcp-server.md:24]()
- [CHANGELOG.md:16]()

## OTLP (OpenTelemetry Protocol)

"OTLP" stands for "OpenTelemetry Protocol." It is a general-purpose telemetry data delivery protocol designed for the OpenTelemetry project. Logfire is built on OpenTelemetry, and it uses OTLP to export telemetry data (traces, metrics, and logs) to the Logfire backend.

Logfire provides `OTLP span, log and metric exporters` [docs/10.md](). The `BodySizeCheckingOTLPSpanExporter` [logfire-api/logfire_api/_internal/config.pyi:12]() is an example of an OTLP exporter implementation. The `OTLP_MAX_INT_SIZE` [logfire-api/logfire_api/_internal/constants.pyi:33]() constant might be related to OTLP data serialization limits. The `Telemetry Forwarding Proxy` [docs/10.md]() can be used to proxy browser/client OTLP export requests.

Sources:
- [docs/10.md]()
- [logfire-api/logfire_api/_internal/config.pyi:12]()
- [logfire-api/logfire_api/_internal/constants.pyi:33]()

## ULID (Universally Unique Lexicographically Sortable Identifier)

While not explicitly mentioned in the provided snippets, ULID is a common identifier format used in distributed systems for its unique and sortable properties. In an OpenTelemetry-based system like Logfire, ULIDs (or similar time-based UUIDs) are often used for trace and span IDs to ensure uniqueness and allow for efficient indexing and querying based on time.

Logfire uses an `IdGenerator` [logfire-api/logfire_api/_internal/config.pyi:73]() for generating IDs. The `SeededRandomIdGenerator` [logfire-api/logfire_api/_internal/config.pyi:27]() is a specific implementation, suggesting that IDs are generated deterministically for testing or other purposes.

Sources:
- [logfire-api/logfire_api/_internal/config.pyi:73]()
- [logfire-api/logfire_api/_internal/config.pyi:27]()

## Proxy Provider (Tracer, Meter, Logger)

Logfire uses "proxy providers" for its OpenTelemetry `TracerProvider`, `MeterProvider`, and `LoggerProvider`. These proxy providers wrap an internal, actual provider, allowing Logfire to dynamically reconfigure the underlying OpenTelemetry SDK without requiring users to re-initialize their instrumentation. This is particularly useful for scenarios like changing configuration at runtime or during testing.

The `ProxyTracerProvider` [logfire-api/logfire_api/_internal/tracer.pyi:24-39]() is a key example, allowing the underlying `TracerProvider` to be re-assigned. Similarly, `ProxyMeterProvider` [logfire-api/logfire_api/_internal/main.pyi:35]() and `ProxyLoggerProvider` [logfire-api/logfire_api/_internal/config.pyi:20]() exist for metrics and logs, respectively. The `_ProxyTracer` [logfire-api/logfire_api/_internal/tracer.pyi:78-88]() wraps the actual OpenTelemetry `Tracer`.

### Proxy Provider Architecture

```mermaid
graph TD
    A[Application Code] --> B[Logfire.trace() / Logfire.meter() / Logfire.log()];
    B --> C[ProxyTracerProvider / ProxyMeterProvider / ProxyLoggerProvider];
    C --> D[Internal OpenTelemetry SDK Provider];
    D -- Can be reconfigured --> E[New OpenTelemetry SDK Provider];
    C --> D;
```
Sources:
- [logfire-api/logfire_api/_internal/tracer.pyi:24-39]()
- [logfire-api/logfire_api/_internal/main.pyi:35]()
- [logfire-api/logfire_api/_internal/config.pyi:20]()
- [logfire-api/logfire_api/_internal/tracer.pyi:78-88]()