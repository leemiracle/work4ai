<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/opentelemetry-instrumentation-anthropic/poetry.lock](packages/opentelemetry-instrumentation-anthropic/poetry.lock)
- [packages/opentelemetry-instrumentation-chromadb/poetry.lock](packages/opentelemetry-instrumentation-chromadb/poetry.lock)
- [packages/opentelemetry-instrumentation-cohere/poetry.lock](packages/opentelemetry-instrumentation-cohere/poetry.lock)
- [packages/opentelemetry-instrumentation-haystack/poetry.lock](packages/opentelemetry-instrumentation-haystack/poetry.lock)
- [packages/opentelemetry-instrumentation-langchain/poetry.lock](packages/opentelemetry-instrumentation-langchain/poetry.lock)
- [packages/opentelemetry-instrumentation-llamaindex/poetry.lock](packages/opentelemetry-instrumentation-llamaindex/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/poetry.lock](packages/opentelemetry-instrumentation-openai/poetry.lock)
- [packages/opentelemetry-instrumentation-pinecone/poetry.lock](packages/opentelemetry-instrumentation-pinecone/poetry.lock)
- [packages/opentelemetry-instrumentation-weaviate/poetry.lock](packages/opentelemetry-instrumentation-weaviate/poetry.lock)
- [packages/sample-app/poetry.lock](packages/sample-app/poetry.lock)
- [packages/sample-app/pyproject.toml](packages/sample-app/pyproject.toml)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/poetry.lock](packages/traceloop-sdk/poetry.lock)

</details>



This page provides a quick guide to installing and initializing OpenLLMetry in your application. Within minutes, you'll have automatic instrumentation of your LLM calls, vector database operations, and AI framework interactions. For detailed information about the SDK API and configuration parameters, see [Core SDK Reference](#3). For information about specific integrations, see [LLM Provider Instrumentations](#4), [Framework Instrumentations](#5), and [Vector Database Instrumentations](#6).

---

## Installation

OpenLLMetry can be installed in three ways, depending on your needs.

### Install the Complete SDK (Recommended)

The simplest approach is to install the Traceloop SDK, which bundles all 40+ instrumentation packages:

```bash
pip install traceloop-sdk
```

This automatically includes instrumentations for OpenAI, Anthropic, LangChain, LlamaIndex, Pinecone, ChromaDB, and all other supported providers.

**Sources**: [README.md:66-70]()

### Install Individual Instrumentation Packages

If you want fine-grained control over which instrumentations are installed, you can install them individually:

```bash
pip install opentelemetry-instrumentation-openai
pip install opentelemetry-instrumentation-langchain
pip install opentelemetry-instrumentation-pinecone
```

Each instrumentation package can be used independently without the SDK.

**Sources**: [README.md:58-59]()

### Install with Extras

Some instrumentation packages include optional dependencies via extras:

```bash
pip install opentelemetry-instrumentation-anthropic[bedrock]
```

Check individual package documentation for available extras.

---

## Minimal Initialization

The quickest way to start tracing is with a single line of code:

```python
from traceloop.sdk import Traceloop

Traceloop.init()
```

This activates all installed instrumentations and begins automatic tracing of LLM calls, framework operations, and vector database queries. Your application code requires no other modifications.

**Sources**: [README.md:74-78](), [packages/sample-app/sample_app/thread_pool_example.py:8]()

### Initialization with Application Name

For production environments, provide an application name to organize traces:

```python
Traceloop.init(app_name="my-ai-service")
```

**Sources**: [packages/sample-app/sample_app/thread_pool_example.py:8]()

---

## What Happens During Initialization

The following diagram shows the initialization process when `Traceloop.init()` is called:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant TL as "Traceloop.init()"
    participant OTel as "OpenTelemetry Providers"
    participant Inst as "Instrumentation Packages"
    participant Libs as "AI/ML Libraries"
    
    App->>TL: "Traceloop.init(app_name='my-app')"
    TL->>OTel: "Configure TracerProvider"
    TL->>OTel: "Configure MeterProvider"
    TL->>OTel: "Configure LoggerProvider"
    TL->>OTel: "Set up OTLP exporters"
    TL->>Inst: "Discover registered instrumentors via entry points"
    Inst-->>TL: "Return: openai, langchain, pinecone, ..."
    TL->>Inst: "Call .instrument() on each"
    Inst->>Libs: "Patch library methods (e.g., openai.chat.create)"
    Libs-->>Inst: "Return wrapped methods"
    Inst-->>TL: "Instrumentation active"
    TL-->>App: "Return: System ready for tracing"
    
    Note over App,Libs: "All subsequent LLM/framework calls are now traced"
```

**Initialization Steps**:

1. **OpenTelemetry Configuration**: Sets up `TracerProvider`, `MeterProvider`, and `LoggerProvider` with standardized configurations
2. **Exporter Setup**: Configures OTLP HTTP/gRPC exporters to send telemetry data to observability backends
3. **Plugin Discovery**: Scans Python entry points under the `opentelemetry_instrumentor` group to find all registered instrumentation packages
4. **Instrumentation Activation**: Calls `.instrument()` on each discovered instrumentor, which patches target library methods to inject tracing logic
5. **Method Wrapping**: Library functions are wrapped to create spans, capture attributes, and record metrics transparently

After initialization completes, all calls to instrumented libraries (OpenAI, Anthropic, LangChain, vector databases, etc.) automatically generate telemetry data without requiring code changes.

**Sources**: [README.md:74-80](), High-Level System Architecture Diagram 3, Diagram 5

---

## Local Development Configuration

For local development, you may want to see traces immediately without batching delays:

```python
Traceloop.init(
    app_name="local-dev",
    disable_batch=True
)
```

The `disable_batch=True` option sends each span immediately instead of batching them, making it easier to debug during development.

**Sources**: [README.md:81-85]()

---

## Your First Trace

Here's a complete example showing automatic instrumentation of an OpenAI call:

```python
from traceloop.sdk import Traceloop
from openai import OpenAI

# Initialize OpenLLMetry
Traceloop.init(app_name="hello-world", disable_batch=True)

# Make an LLM call - no additional code needed
client = OpenAI()
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello, world!"}]
)

print(response.choices[0].message.content)
```

When this code runs, OpenLLMetry automatically:

1. Creates a span for the `chat.completions.create` call
2. Captures semantic attributes following AI conventions:
   - `gen_ai.system` = "openai"
   - `gen_ai.request.model` = "gpt-4"
   - `gen_ai.prompt.0.content` = "Hello, world!"
   - `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`
   - `gen_ai.completion.0.content` = (response content)
3. Records metrics for token usage and request duration
4. Exports the telemetry data via OTLP to configured backends

**Sources**: [README.md:61-85](), High-Level System Architecture Diagram 3

---

## Telemetry Data Flow

The following diagram shows how telemetry flows from your application to observability backends:

```mermaid
graph LR
    App["Application:<br/>client.chat.completions.create()"]
    OAI["openai library"]
    Inst["OpenAIInstrumentor:<br/>Wrapped method"]
    Span["Create Span:<br/>gen_ai.system='openai'<br/>gen_ai.request.model='gpt-4'"]
    Export["OTLP Exporter:<br/>HTTP/gRPC"]
    Backend["Observability Backend:<br/>Traceloop, Datadog, Honeycomb, etc."]
    
    App-->OAI
    OAI-->Inst
    Inst-->Span
    Span-->Export
    Export-->Backend
```

**Sources**: High-Level System Architecture Diagram 1, Diagram 3

---

## Common Configuration Patterns

### Production Setup with API Key

```python
import os
from traceloop.sdk import Traceloop

Traceloop.init(
    app_name="production-app",
    api_key=os.environ["TRACELOOP_API_KEY"]
)
```

The `api_key` parameter authenticates your application with the Traceloop platform or other backends that require authentication.

### Using with Existing OpenTelemetry Setup

If your application already has OpenTelemetry configured, you can use individual instrumentation packages without the SDK:

```python
from opentelemetry.instrumentation.openai import OpenAIInstrumentor
from opentelemetry.instrumentation.langchain import LangchainInstrumentor

OpenAIInstrumentor().instrument()
LangchainInstrumentor().instrument()
```

This approach integrates with your existing `TracerProvider` and exporters.

**Sources**: [README.md:58-59]()

### Selective Instrumentation

By default, `Traceloop.init()` activates all installed instrumentations. To enable only specific ones, use the `instruments` parameter:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

Traceloop.init(
    instruments={Instruments.OPENAI, Instruments.PINECONE}
)
```

See [Instrumentation System](#3.2) for details on selective instrumentation.

---

## Supported Observability Backends

OpenLLMetry outputs standard OpenTelemetry data (OTLP format), making it compatible with 24+ observability platforms including:

| Backend | Configuration |
|---------|--------------|
| Traceloop | Default endpoint (requires API key) |
| Datadog | Set OTLP endpoint via environment variables |
| Honeycomb | Configure exporter with Honeycomb endpoint |
| Grafana | Use Grafana Tempo/Loki OTLP endpoints |
| Custom OTLP Collector | Point to any OTLP-compatible endpoint |

For backend-specific configuration instructions, see [Exporting Data](#7.2).

**Sources**: [README.md:87-114]()

---

## Thread Pool and Async Considerations

When using thread pools or async code, OpenTelemetry context propagation requires special handling. Here's an example with `ThreadPoolExecutor`:

```python
from concurrent.futures import ThreadPoolExecutor
import contextvars
import functools

def do_retrieval(index):
    with ThreadPoolExecutor(max_workers=3) as executor:
        for _ in range(3):
            # Copy context to propagate traces to worker threads
            ctx = contextvars.copy_context()
            executor.submit(
                ctx.run,
                functools.partial(index.query, [1.0, 2.0, 3.0], top_k=10)
            )
```

The `contextvars.copy_context()` call ensures trace context propagates to worker threads. Without this, spans in worker threads won't be linked to the parent trace.

For detailed information on context propagation, see [Context Propagation](#7.5).

**Sources**: [packages/sample-app/sample_app/thread_pool_example.py:13-21]()

---

## Verification and Troubleshooting

### Verify Installation

After installing, verify that instrumentations are registered:

```bash
python -c "from opentelemetry.instrumentation.openai import OpenAIInstrumentor; print('OpenAI instrumentation available')"
```

### Check Active Instrumentations

The SDK logs which instrumentations are activated during initialization. Enable debug logging to see this:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from traceloop.sdk import Traceloop
Traceloop.init()
```

### Common Issues

| Issue | Solution |
|-------|----------|
| No traces appearing | Check `disable_batch=True` for local testing; verify exporter configuration |
| Import errors | Ensure target library is installed (e.g., `openai`, `langchain`) |
| Thread pool traces missing | Use `contextvars.copy_context()` as shown above |

---

## Next Steps

Now that OpenLLMetry is initialized, explore these topics:

- **[Traceloop.init() Reference](#3.1)**: Comprehensive guide to all initialization parameters and configuration options
- **[Decorators](#3.3)**: Learn to use `@workflow`, `@task`, and `@entity` to manually organize traces
- **[Prompt Management](#3.5)**: Track and version prompts with the prompt registry
- **[Privacy Controls](#7.1)**: Configure content filtering and sensitive data handling
- **[LLM Provider Instrumentations](#4)**: Detailed documentation for OpenAI, Anthropic, and other providers
- **[Framework Instrumentations](#5)**: Integration guides for LangChain, LlamaIndex, and more
- **[Sample Application](#2.3)**: Explore complete examples demonstrating advanced patterns

**Sources**: [README.md:61-114](), Table of Contents structure

---

