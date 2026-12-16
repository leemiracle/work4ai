<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 5 Framework and Library Integrations · fetched 2026-11-25 -->

# Framework and Library Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/onboarding-checklist/index.md](docs/guides/onboarding-checklist/index.md)
- [docs/instrument/index.md](docs/instrument/index.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [docs/integrations/llms/index.md](docs/integrations/llms/index.md)
- [docs/integrations/llms/openrouter.md](docs/integrations/llms/openrouter.md)
- [docs/integrations/no-code/goose.md](docs/integrations/no-code/goose.md)
- [docs/integrations/no-code/langflow.md](docs/integrations/no-code/langflow.md)
- [docs/integrations/no-code/n8n.md](docs/integrations/no-code/n8n.md)
- [docs/languages/php.md](docs/languages/php.md)
- [docs/languages/ruby.md](docs/languages/ruby.md)
- [docs/navigation.yml](docs/navigation.yml)
- [logfire-api/logfire_api/__init__.py](logfire-api/logfire_api/__init__.py)
- [logfire-api/logfire_api/__init__.pyi](logfire-api/logfire_api/__init__.pyi)
- [tests/test_logfire_api.py](tests/test_logfire_api.py)

</details>



This page provides an overview of Logfire's instrumentation ecosystem, which enables automatic observability for popular Python frameworks and libraries. It covers the common patterns, architecture, and design principles shared across all integrations.

For detailed information about specific integrations, see:
- [Web Framework Integrations](#5.1) — Document integrations for FastAPI, Django, Flask, Starlette, Litestar, ASGI, WSGI and gunicorn including header capture and exception handling
- [Database Integrations](#5.2) — Document integrations for SQLAlchemy, Psycopg, MySQL, SQLite, MongoDB, Redis, Snowflake, BigQuery including SQL commenter and query capturing
- [HTTP Client Integrations](#5.3) — Document integrations for httpx, httpx2, aiohttp and requests including header/body capture, context propagation, and configuration
- [LLM Provider Integrations](#5.4) — Document the generic LLM provider instrumentation framework and specific integrations for OpenAI, Anthropic, Bedrock and Google GenAI including streaming, cost tracking, and gen_ai semantic conventions
- [OpenAI Agents Integration](#5.5) — Document the OpenAI Agents SDK integration including trace wrapping, span data types, response API handling, and guardrails
- [Pydantic AI and MCP Integration](#5.6) — Document Pydantic AI instrumentation and Model Context Protocol (MCP) instrumentation for tool servers and client sessions
- [LangChain and Other AI Integrations](#5.7) — Document integrations for LangChain, LiteLLM, DSPy, Claude Agent SDK and agent frameworks including span transformation and support matrix
- [Other Integrations](#5.8) — Document remaining integrations including Celery, Airflow, AWS Lambda, FastStream, system metrics, stdlib logging, structlog, loguru, print instrumentation, and the pytest plugin

## Overview

Logfire provides over 30 built-in integrations that automatically create spans and logs for popular frameworks and libraries. These integrations are exposed through `instrument_*` methods on the `Logfire` class and can be enabled with minimal code changes. [logfire-api/logfire_api/__init__.py:143-209]()

The integration ecosystem is built on two foundation layers:
1. **OpenTelemetry Instrumentors**: Wraps existing OpenTelemetry instrumentation packages
2. **Custom Instrumentation**: Implements provider-specific logic for libraries without OpenTelemetry support

## Integration Architecture

```mermaid
graph TB
    subgraph "User Code"
        APP["Application Code"]
        CONFIG["logfire.configure()"]
    end
    
    subgraph "Instrumentation API"
        FASTAPI["logfire.instrument_fastapi()"]
        HTTPX["logfire.instrument_httpx()"]
SQLALCHEMY["logfire.instrument_sqlalchemy()"]
        OPENAI["logfire.instrument_openai()"]
        ANTHROPIC["logfire.instrument_anthropic()"]
    end
    
    subgraph "Instrumentation Layer"
        OTEL_WRAPPERS["OpenTelemetry Wrappers<br/>logfire/_internal/integrations/"]
        CUSTOM_IMPL["Custom Implementations<br/>LLM-specific logic"]
    end
    
    subgraph "Core Components"
        PROXY_TRACER["ProxyTracerProvider"]
        WRAPPED_SPAN["_LogfireWrappedSpan"]
        PROCESSORS["Span Processors"]
    end
    
    APP --> CONFIG
    APP --> FASTAPI
    APP --> HTTPX
    APP --> SQLALCHEMY
    APP --> OPENAI
    APP --> ANTHROPIC
    
    FASTAPI --> OTEL_WRAPPERS
    HTTPX --> OTEL_WRAPPERS
    SQLALCHEMY --> OTEL_WRAPPERS
    
    OPENAI --> CUSTOM_IMPL
    ANTHROPIC --> CUSTOM_IMPL
    
    OTEL_WRAPPERS --> PROXY_TRACER
    CUSTOM_IMPL --> PROXY_TRACER
    
    PROXY_TRACER --> WRAPPED_SPAN
    WRAPPED_SPAN --> PROCESSORS
```
Sources: [logfire-api/logfire_api/__init__.py:143-209](), [logfire-api/logfire_api/__init__.pyi:27-59]()

## Integration Categories

Logfire integrations fall into distinct categories based on their implementation approach and the type of library they instrument.

### Category Overview Table

| Category | Implementation | Examples | Package Pattern |
|----------|---------------|----------|-----------------|
| Web Frameworks | OpenTelemetry | FastAPI, Django, Flask, Starlette, Litestar, ASGI, WSGI | `opentelemetry-instrumentation-{framework}` |
| HTTP Clients | OpenTelemetry | httpx, requests, aiohttp | `opentelemetry-instrumentation-{client}` |
| Databases | OpenTelemetry | SQLAlchemy, Psycopg, MongoDB, Redis, MySQL, SQLite, Snowflake, Asyncpg, SurrealDB | `opentelemetry-instrumentation-{database}` |
| LLM Providers | Custom | OpenAI, Anthropic, Google GenAI, LiteLLM, DSPy | Built into logfire |
| AI Frameworks | Mixed | Pydantic AI, OpenAI Agents, LangChain, Claude Agent SDK | OpenInference or custom |
| System Metrics | OpenTelemetry | CPU, memory, disk | `opentelemetry-instrumentation-system-metrics` |
| Task Queues | OpenTelemetry | Celery | `opentelemetry-instrumentation-celery` |
| Special | Custom | Auto-tracing, Pydantic Plugin, MCP, Print, AWS Lambda | Built into logfire |

Sources: [docs/integrations/index.md:33-65](), [logfire-api/logfire_api/__init__.py:143-209](), [logfire-api/logfire_api/__init__.pyi:27-59]()

### OpenTelemetry-Based Integrations

These integrations wrap existing OpenTelemetry instrumentation packages and add Logfire-specific enhancements:

```mermaid
graph LR
    subgraph "Integration Function"
        INSTRUMENT["instrument_fastapi()"]
    end
    
    subgraph "Logfire Wrapper"
        WRAPPER["logfire/_internal/integrations/<br/>fastapi.py"]
        ENHANCE["Add capture options<br/>Apply tweaks<br/>Register hooks"]
    end
    
    subgraph "OpenTelemetry Package"
        OTEL_INST["opentelemetry.instrumentation.<br/>fastapi.FastAPIInstrumentor"]
    end
    
    subgraph "Application"
        FASTAPI_APP["FastAPI()"]
    end
    
    INSTRUMENT --> WRAPPER
    WRAPPER --> ENHANCE
    ENHANCE --> OTEL_INST
    OTEL_INST --> FASTAPI_APP
```
Sources: [logfire-api/logfire_api/__init__.py:149-151]()

**Key characteristics:**
- Optional dependency via `pyproject.toml` extras (e.g., `pip install logfire[fastapi]`)
- Wraps the OpenTelemetry instrumentor's `instrument()` method
- Adds Logfire-specific features like enhanced data capture and span tweaking
- Leverages OpenTelemetry's semantic conventions

### Custom Instrumentation

LLM providers and some specialized integrations use custom instrumentation:

```mermaid
graph LR
    subgraph "Integration Function"
        INSTRUMENT_OPENAI["instrument_openai()"]
    end
    
    subgraph "Custom Implementation"
        WRAPPER["logfire/_internal/integrations/<br/>openai.py"]
        HOOKS["Patch client methods<br/>Capture streaming<br/>Calculate costs<br/>Record messages"]
    end
    
    subgraph "Provider SDK"
        OPENAI_CLIENT["openai.OpenAI<br/>openai.AsyncOpenAI"]
    end
    
    subgraph "Logfire Core"
        TRACER["ProxyTracerProvider"]
        SPAN["_LogfireWrappedSpan"]
    end
    
    INSTRUMENT_OPENAI --> WRAPPER
    WRAPPER --> HOOKS
    HOOKS --> OPENAI_CLIENT
    HOOKS --> TRACER
    TRACER --> SPAN
```
Sources: [logfire-api/logfire_api/__init__.py:189-191]()

**Key characteristics:**
- Provider SDK is typically a required dependency
- Direct method patching or wrapper classes
- Provider-specific logic (e.g., token counting, cost calculation)
- Implements OpenTelemetry Gen AI semantic conventions where applicable

## Common Patterns

All Logfire integrations follow consistent patterns to ensure a uniform developer experience.

### Configuration Pattern

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>LOGFIRE_HTTPX_CAPTURE_ALL"]
        RUNTIME["Runtime Arguments<br/>logfire.instrument_httpx(capture_all=True)"]
        KWARGS["Integration-Specific<br/>**kwargs"]
    end
    
    subgraph "Integration Configuration"
        PARAMS["Parameter Resolution<br/>Runtime > Env > Default"]
        OTEL_CONFIG["OpenTelemetry Config<br/>Passed to instrumentor"]
        LOGFIRE_CONFIG["Logfire Enhancements<br/>Hooks, tweaks, capture"]
    end
    
    subgraph "Instrumentation"
        INST["instrumentor.instrument()"]
    end
    
    ENV --> PARAMS
    RUNTIME --> PARAMS
    KWARGS --> PARAMS
    
    PARAMS --> OTEL_CONFIG
    PARAMS --> LOGFIRE_CONFIG
    
    OTEL_CONFIG --> INST
    LOGFIRE_CONFIG --> INST
```

**Common configuration options:**
- **Capture control**: `capture_headers`, `capture_request_body`, `capture_response_body`
- **Hooks**: Custom request/response hooks for additional logic
- **Filtering**: `excluded_urls`, URL patterns to skip instrumentation
- **Commenter**: SQL commenter options for database integrations

### Span Enhancement Pattern

Logfire adds enhancements to spans created by OpenTelemetry instrumentors through span processors:

```mermaid
graph TB
    subgraph "Span Creation"
        OTEL["OpenTelemetry Instrumentor<br/>Creates base span"]
    end
    
    subgraph "Span Processing Pipeline"
        WRAPPER["MainSpanProcessorWrapper"]
        TWEAKS["Span Tweaks<br/>_tweak_fastapi_span()<br/>_tweak_http_spans()<br/>_transform_langchain_span()"]
        SCRUB["Scrubbing<br/>Redact sensitive data"]
        BATCH["BatchSpanProcessor"]
    end
    
    subgraph "Enhanced Span"
        FINAL["Exported Span<br/>+ Logfire attributes<br/>+ Captured data<br/>+ Formatted message"]
    end
    
    OTEL --> WRAPPER
    WRAPPER --> TWEAKS
    TWEAKS --> SCRUB
    SCRUB --> BATCH
    BATCH --> FINAL
```

**Enhancement types:**
1. **Message formatting**: Convert raw span names to readable messages
2. **Attribute extraction**: Pull important data into top-level attributes
3. **Data capture**: Add request/response bodies, headers
4. **Span type setting**: Set `logfire.span_type` for UI rendering
5. **Metric recording**: In-span metrics for operations like token usage

## Installation and Dependencies

### Optional Dependencies

Integrations are installed via extras in `pyproject.toml`:

```toml
[project.optional-dependencies]
fastapi = ["opentelemetry-instrumentation-fastapi >= 0.42b0"]
httpx = ["opentelemetry-instrumentation-httpx >= 0.42b0"]
sqlalchemy = ["opentelemetry-instrumentation-sqlalchemy >= 0.42b0"]
django = [
    "opentelemetry-instrumentation-django >= 0.42b0",
    "opentelemetry-instrumentation-asgi >= 0.42b0"
]
```

**Installation examples:**
```bash
# Single integration
pip install logfire[fastapi]

# Multiple integrations
pip install logfire[fastapi,sqlalchemy,httpx]

# All integrations (not recommended for production)
pip install logfire[all]
```

### Dependency Detection

The `logfire-api` shim package enables optional dependencies through dynamic import detection: [logfire-api/logfire_api/__init__.py:10-12]()

```mermaid
graph LR
    subgraph "User Code"
        CALL["logfire.instrument_fastapi()"]
    end
    
    subgraph "logfire-api Shim"
        SHIM["logfire_api"]
        CHECK["Import detection"]
    end
    
    subgraph "Full SDK"
        LOGFIRE["logfire package"]
        IMPL["Actual implementation"]
    end
    
    subgraph "No-op"
        NOOP["No-op function<br/>Returns immediately"]
    end
    
    CALL --> SHIM
    SHIM --> CHECK
    CHECK -->|"logfire installed"| LOGFIRE
    CHECK -->|"Not installed"| NOOP
    LOGFIRE --> IMPL
```
Sources: [logfire-api/logfire_api/__init__.py:10-12](), [logfire-api/logfire_api/__init__.py:20-209]()

This allows libraries to depend on `logfire-api` without requiring the full Logfire SDK installation.

## Integration Lifecycle

### Instrumentation Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant Config as LogfireConfig
    participant Inst as instrument_*()
    participant OTel as OpenTelemetry
    participant Provider as TracerProvider
    
    App->>Config: logfire.configure()
    Config->>Provider: Initialize TracerProvider
    
    App->>Inst: logfire.instrument_fastapi(app)
    Inst->>Inst: Validate parameters
    Inst->>Inst: Create hooks
    Inst->>OTel: FastAPIInstrumentor.instrument()
    OTel->>Provider: Get tracer
    OTel->>App: Patch application
    
    Note over App,Provider: Application is now instrumented
    
    App->>App: Handle request
    App->>OTel: Trigger instrumentation
    OTel->>Provider: Create span
    Provider->>Config: Apply processors
```

### Cleanup and Shutdown

Instrumentation can be undone for testing or reconfiguration:

```python
# Uninstrument specific integration
uninstrument_fastapi()
uninstrument_httpx()

# Force flush before shutdown
logfire.force_flush()
```
Sources: [tests/test_logfire_api.py:69-78]()

## Hook System

Many integrations support hooks for custom logic at key points:

| Integration | Request Hook | Response Hook | Purpose |
|-------------|-------------|---------------|---------|
| httpx | `RequestHook` | `ResponseHook` | Modify span before/after request |
| requests | `RequestHook` | `ResponseHook` | Same as httpx |
| FastAPI | `ServerRequestHook` | - | Modify span on incoming request |
| ASGI | `ClientRequestHook` | `ClientResponseHook` | Generic ASGI middleware |
| Flask | `RequestHook` | `ResponseHook` | Modify span in Flask context |

**Example hook signature:**
```python
def request_hook(span: Span, request: RequestInfo) -> None:
    # Custom logic to modify span
    span.set_attribute("custom.key", "value")
```

## Data Capture

### Capture Options

Logfire provides fine-grained control over what data is captured:

```mermaid
graph TB
    subgraph "Configuration"
        CAPTURE_HEADERS["capture_headers=True"]
        CAPTURE_REQ_BODY["capture_request_body=True"]
        CAPTURE_RES_BODY["capture_response_body=True"]
    end
    
    subgraph "HTTP Request/Response"
        REQUEST["HTTP Request<br/>Headers, Body"]
        RESPONSE["HTTP Response<br/>Headers, Body"]
    end
    
    subgraph "Span Attributes"
        REQ_HEADERS["http.request.header.*"]
        REQ_BODY["http.request.body.text<br/>http.request.body.json"]
        RES_HEADERS["http.response.header.*"]
        RES_BODY["http.response.header.*"]
        RES_BODY["http.response.body.text<br/>http.response.body.json"]
    end
    
    CAPTURE_HEADERS --> REQ_HEADERS
    CAPTURE_HEADERS --> RES_HEADERS
    CAPTURE_REQ_BODY --> REQ_BODY
    CAPTURE_RES_BODY --> RES_BODY
    
    REQUEST --> REQ_HEADERS
    REQUEST --> REQ_BODY
    RESPONSE --> RES_HEADERS
    RESPONSE --> RES_BODY
```

**Content type detection:**
- JSON bodies are parsed and stored as structured data
- Text bodies are stored as strings
- Binary bodies are omitted or stored as base64
- Form data is captured as key-value pairs

## OpenTelemetry Semantic Conventions

Logfire integrations follow OpenTelemetry semantic conventions where they exist:

| Integration Type | Convention | Key Attributes |
|-----------------|------------|----------------|
| HTTP | `http.*` | `http.method`, `http.status_code`, `http.url` |
| Database | `db.*` | `db.system`, `db.statement`, `db.operation` |
| RPC | `rpc.*` | `rpc.service`, `rpc.method` |
| Gen AI | `gen_ai.*` | `gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.*` |

For LLM integrations, Logfire implements the [OpenTelemetry Gen AI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/), which standardize attributes like:
- `gen_ai.system`: The AI system (e.g., "openai", "anthropic")
- `gen_ai.request.model`: Model name (e.g., "gpt-4")
- `gen_ai.usage.input_tokens`: Token counts
- `gen_ai.response.finish_reasons`: Why the response ended

## Error Handling

Integrations handle errors gracefully to avoid disrupting application behavior:

```mermaid
graph TB
    subgraph "Integration Code"
        INSTRUMENT["instrument_*() call"]
        TRY["Try to instrument"]
    end
    
    subgraph "Error Conditions"
        IMPORT_ERROR["ImportError<br/>Package not installed"]
        CONFIG_ERROR["ConfigurationError<br/>Invalid parameters"]
        RUNTIME_ERROR["RuntimeError<br/>Instrumentation failed"]
    end
    
    subgraph "Error Handling"
        LOG_WARN["Log warning"]
        SUPPRESS["Suppress exception"]
        CONTINUE["Application continues"]
    end
    
    INSTRUMENT --> TRY
    TRY --> IMPORT_ERROR
    TRY --> CONFIG_ERROR
    TRY --> RUNTIME_ERROR
    
    IMPORT_ERROR --> LOG_WARN
    CONFIG_ERROR --> LOG_WARN
    RUNTIME_ERROR --> LOG_WARN
    
    LOG_WARN --> SUPPRESS
    SUPPRESS --> CONTINUE
```

The `@handle_internal_errors` decorator wraps integration code to catch and log errors without propagating them to user code.

## Testing with Integrations

Logfire provides testing utilities that work seamlessly with integrations:

```python
def test_fastapi_instrumentation(capfire):
    logfire.configure()
    
    app = FastAPI()
    logfire.instrument_fastapi(app)
    
    @app.get("/test")
    def test_route():
        return {"status": "ok"}
    
    client = TestClient(app)
    client.get("/test")
    
    # Verify spans were created
    spans = capfire.exporter.exported_spans
    assert len(spans) == 1
    assert spans[0].name == "GET /test"
```

The `capfire` fixture captures all spans and metrics created during the test, including those from instrumented libraries.

## Performance Considerations

### Overhead

Instrumentation adds minimal overhead:
- **Span creation**: ~1-10 microseconds per span
- **Attribute setting**: ~100 nanoseconds per attribute
- **Body capture**: Linear with body size (disabled by default)
- **Batching**: Spans are batched before export to reduce network calls

### Optimization Strategies

1. **Selective instrumentation**: Only instrument what you need
2. **Sampling**: Use `sample_rate` to reduce data volume
3. **Disable capture**: Skip body/header capture in production if not needed
4. **Exclude URLs**: Filter out health checks and static assets

```python
logfire.instrument_fastapi(
    app,
    excluded_urls="/health,/metrics",
    capture_request_body=False,
    capture_response_body=False,
)
```

## Summary

The Logfire integration ecosystem provides:
- **30+ built-in integrations** for popular frameworks and libraries [docs/integrations/index.md:33-65]()
- **Consistent API** across all integrations
- **Two implementation approaches**: OpenTelemetry wrappers and custom instrumentation
- **Fine-grained control** over data capture and behavior
- **OpenTelemetry standards compliance** for interoperability
- **Zero-overhead when disabled** through the `logfire-api` shim [logfire-api/logfire_api/__init__.py:10-12]()

For specific integration details, refer to the child pages listed at the beginning of this document.

---

