<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 3 Core SDK Reference · fetched 2026-11-28 -->

# Core SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



The Core SDK serves as the foundation of OpenLLMetry, providing essential functionality for tracing, instrumenting, and collecting telemetry data from LLM applications. This page documents the core components, initialization options, and key features of the Traceloop SDK. For specific LLM provider instrumentations, see [LLM Provider Instrumentations](#4), and for framework integrations, see [Framework Instrumentations](#5).

## Overview

The Core SDK provides a unified interface for initializing OpenTelemetry instrumentation for LLM applications. It handles trace creation, span management, and automatic instrumentation of LLM providers, frameworks, and vector databases.

```mermaid
flowchart TB
    subgraph "Core SDK Components"
        Traceloop["Traceloop (Main Class)"]
        TracerWrapper["TracerWrapper"]
        MetricsWrapper["MetricsWrapper"]
        LoggerWrapper["LoggerWrapper"]
        Fetcher["Fetcher (Prompt Registry)"]
        Decorators["Decorators (@workflow, @task, @agent, @tool)"]
    end

    subgraph "External Components"
        OTel["OpenTelemetry SDK"]
        Backends["Observability Backends"]
    end

    App["User Application"] --> Traceloop
    Traceloop --> TracerWrapper
    Traceloop --> MetricsWrapper
    Traceloop --> LoggerWrapper
    Traceloop --> Fetcher
    TracerWrapper --> OTel
    MetricsWrapper --> OTel
    LoggerWrapper --> OTel
    Decorators --> TracerWrapper
    App --> Decorators
    OTel --> Backends
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:36-67](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:57-198]()

## Initialization

The SDK is initialized using the `Traceloop.init()` method, which sets up the tracer, metrics, logging, and instrumentations.

### Basic Initialization

```python
from traceloop.sdk import Traceloop

# Initialize with default settings
Traceloop.init(app_name="my_llm_app")

# Initialize with custom endpoint and API key
Traceloop.init(
    app_name="my_llm_app", 
    api_endpoint="https://api.example.com", 
    api_key="your_api_key"
)
```

### Initialization Parameters

The `Traceloop.init()` method accepts numerous parameters to customize the behavior of the SDK:

| Parameter | Type | Description |
|-----------|------|-------------|
| `app_name` | `str` | Name of the application (default: `sys.argv[0]`) |
| `api_endpoint` | `str` | Endpoint for exporting telemetry data (default: "https://api.traceloop.com") |
| `api_key` | `str` | API key for authentication |
| `enabled` | `bool` | Enable/disable the SDK (default: `True`) |
| `headers` | `Dict[str, str]` | Custom headers for API requests |
| `disable_batch` | `bool` | Disable batch processing of spans (default: `False`) |
| `telemetry_enabled` | `bool` | Enable/disable internal SDK telemetry (default: `True`) |
| `exporter` | `SpanExporter` | Custom span exporter |
| `metrics_exporter` | `MetricExporter` | Custom metrics exporter |
| `logging_exporter` | `LogExporter` | Custom logging exporter |
| `processor` | `SpanProcessor` | Custom span processor |
| `propagator` | `TextMapPropagator` | Custom context propagator |
| `traceloop_sync_enabled` | `bool` | Enable syncing of prompts and configs from Traceloop API (default: `False`) |
| `should_enrich_metrics` | `bool` | Enable enriching metrics with additional attributes (default: `True`) |
| `resource_attributes` | `dict` | Additional resource attributes |
| `instruments` | `Set[Instruments]` | Specific instruments to enable |
| `block_instruments` | `Set[Instruments]` | Specific instruments to block |
| `image_uploader` | `ImageUploader` | Custom image uploader for visual content |

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:47-197]()

### Environment Variables

The SDK also respects several environment variables for configuration:

| Environment Variable | Description |
|----------------------|-------------|
| `TRACELOOP_BASE_URL` | Override the API endpoint |
| `TRACELOOP_API_KEY` | Set the API key |
| `TRACELOOP_HEADERS` | Custom headers for API requests |
| `TRACELOOP_METRICS_ENDPOINT` | Custom endpoint for metrics |
| `TRACELOOP_METRICS_HEADERS` | Custom headers for metrics |
| `TRACELOOP_LOGGING_ENDPOINT` | Custom endpoint for logging |
| `TRACELOOP_LOGGING_HEADERS` | Custom headers for logging |
| `TRACELOOP_TELEMETRY` | Enable/disable SDK telemetry |
| `TRACELOOP_SUPPRESS_WARNINGS` | Suppress initialization warnings |

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:86-178]()

## Instrumentations

The Core SDK provides automatic instrumentation for various LLM providers, frameworks, and vector databases. By default, all available instrumentations are enabled, but you can selectively enable or disable specific ones.

```mermaid
flowchart LR
    subgraph "TracerWrapper"
        direction TB
        init["init_instrumentations()"]
        baseInstr["Instrumentor Classes"]
    end

    subgraph "Available Instruments"
        direction TB
        llmProviders["LLM Providers (OpenAI, Anthropic, etc.)"]
        frameworks["Frameworks (LangChain, LlamaIndex, etc.)"]
        vectorDBs["Vector DBs (Pinecone, ChromaDB, etc.)"]
        httpClients["HTTP Clients (requests, urllib3)"]
    end

    init --> |"Initializes"| baseInstr
    baseInstr --> |"Instruments"| llmProviders
    baseInstr --> |"Instruments"| frameworks
    baseInstr --> |"Instruments"| vectorDBs
    baseInstr --> |"Instruments"| httpClients
```

### Selecting Specific Instrumentations

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

# Enable only specific instrumentations
Traceloop.init(
    app_name="my_llm_app",
    instruments={Instruments.OPENAI, Instruments.LANGCHAIN}
)

# Block specific instrumentations
Traceloop.init(
    app_name="my_llm_app",
    block_instruments={Instruments.REQUESTS}
)
```

The `Instruments` enum contains all available instrumentations, including:

- LLM Providers: `OPENAI`, `ANTHROPIC`, `BEDROCK`, `COHERE`, `MISTRAL`, etc.
- Frameworks: `LANGCHAIN`, `LLAMA_INDEX`, `HAYSTACK`, etc.
- Vector DBs: `PINECONE`, `CHROMA`, `WEAVIATE`, etc.
- HTTP Clients: `REQUESTS`, `URLLIB3`

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:349-473]()

## Decorators

The Core SDK provides decorators to trace workflows, tasks, agents, and tools in your application code.

```mermaid
flowchart TB
    subgraph "Application Code"
        workflowDec["@workflow decorator"]
        taskDec["@task decorator"]
        agentDec["@agent decorator"]
        toolDec["@tool decorator"]
        workflowFunc["Workflow function"]
        taskFunc["Task function"]
        agentFunc["Agent function"]
        toolFunc["Tool function"]
    end

    subgraph "Tracing System"
        tracer["TracerWrapper"]
        spans["OpenTelemetry Spans"]
    end

    workflowDec --> |"Wraps"| workflowFunc
    taskDec --> |"Wraps"| taskFunc
    agentDec --> |"Wraps"| agentFunc
    toolDec --> |"Wraps"| toolFunc
    
    workflowFunc --> |"Creates"| spans
    taskFunc --> |"Creates"| spans
    agentFunc --> |"Creates"| spans
    toolFunc --> |"Creates"| spans
    
    spans --> tracer
```

### Usage Examples

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import workflow, task, agent, tool

Traceloop.init(app_name="joke_generation_service")

@workflow(name="pirate_joke_generator")
def joke_workflow():
    eng_joke = create_joke()
    pirate_joke = translate_joke_to_pirate(eng_joke)
    signature = generate_signature(pirate_joke)
    return pirate_joke + "\n\n" + signature

@task(name="joke_creation", version=1)
def create_joke():
    # LLM call to create a joke
    # ...
    return joke

@agent(name="joke_translation")
def translate_joke_to_pirate(joke: str):
    # LLM call to translate the joke
    # ...
    return pirate_joke

@tool(name="signature_generation")
def generate_signature(joke: str):
    # LLM call to generate a signature
    # ...
    return signature
```

Sources: [packages/sample-app/sample_app/methods_decorated_app.py:11-81]()

### Decorator Options

| Decorator | Parameters | Description |
|-----------|------------|-------------|
| `@workflow` | `name`, `version` | Marks a function as a workflow (high-level operation) |
| `@task` | `name`, `version` | Marks a function as a task (unit of work) |
| `@agent` | `name`, `version` | Marks a function as an agent (autonomous actor) |
| `@tool` | `name`, `version` | Marks a function as a tool (utility function) |

Each decorator creates an OpenTelemetry span with the appropriate attributes and context propagation.

## Association Properties

Association properties allow you to attach metadata to your traces, making it easier to filter and search for specific traces.

### Setting Association Properties

```python
from traceloop.sdk import Traceloop

# Add association properties to the current trace
Traceloop.set_association_properties({
    "user_id": "user_12345",
    "chat_id": "chat_1234",
    "session_id": "session_abc"
})
```

Association properties are attached to the current span and all child spans, making it easy to correlate traces across different components of your application.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:264-277](), [packages/sample-app/sample_app/methods_decorated_app.py:64-66]()

## Prompt Templates

The SDK provides functionality for tracking prompt templates and variables used in LLM requests.

### External Prompt Tracing

```python
from traceloop.sdk import Traceloop

# Set prompt template information
Traceloop.set_prompt(
    "Tell me a joke about {subject}",  # Template
    {"subject": "OpenTelemetry"},      # Variables
    1                                  # Version
)
```

This information is attached to the next LLM span, allowing you to track the evolution of your prompts and their impact on model responses.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:311-317](), [packages/sample-app/sample_app/methods_decorated_app.py:15-16]()

## Prompt Registry and Configuration Synchronization

When initialized with `traceloop_sync_enabled=True`, the SDK can sync prompt templates and configuration from the Traceloop API.

```mermaid
flowchart TB
    subgraph "Traceloop SDK"
        init["Traceloop.init()"]
        fetcher["Fetcher"]
        promptRegistry["PromptRegistry"]
        contentAllowList["ContentAllowList"]
    end

    subgraph "Traceloop API"
        promptsAPI["Prompts API"]
        configAPI["Config API"]
    end

    init --> |"Creates"| fetcher
    fetcher --> |"Polling"| promptsAPI
    fetcher --> |"Polling"| configAPI
    promptsAPI --> |"Prompt Templates"| promptRegistry
    configAPI --> |"PII/Content Config"| contentAllowList
```

The `Fetcher` class periodically polls the Traceloop API for updated prompt templates and configuration, such as PII (Personally Identifiable Information) handling rules.

Sources: [packages/traceloop-sdk/traceloop/sdk/fetcher.py:27-165](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:185-196]()

## Privacy Controls

The SDK provides controls for handling sensitive content in traces through the `enable_content_tracing` parameter and content allow lists.

### Content Tracing

By default, the SDK traces all content, including the full text of prompts and responses. This can be controlled through:

1. The `enable_content_tracing` parameter during initialization
2. Environment variables
3. Content allow lists configured via the Traceloop API

When content tracing is disabled, the SDK redacts sensitive information from traces while still capturing relevant metadata.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:94-95](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:170-174]()

## Client

When initialized with a valid Traceloop API key, the SDK provides a client instance for interacting with the Traceloop API.

```python
# Get the Traceloop client
client = Traceloop.get()

# Create user feedback annotation
client.user_feedback.create(
    "sample-annotation-task",
    "user_12345",
    {"sentiment": "positive", "score": 0.95}
)
```

The client provides access to Traceloop-specific features like user feedback annotations, prompt management, and more.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:205-222](), [packages/sample-app/sample_app/methods_decorated_app.py:72-77]()

## Integration with OpenTelemetry

The Core SDK is built on top of OpenTelemetry and uses the OpenTelemetry API and SDK for trace creation, propagation, and export.

```mermaid
flowchart TB
    subgraph "Traceloop SDK"
        TracerWrapper["TracerWrapper"]
        MetricsWrapper["MetricsWrapper"]
        LoggerWrapper["LoggerWrapper"]
    end

    subgraph "OpenTelemetry"
        OTelAPI["OpenTelemetry API"]
        OTelSDK["OpenTelemetry SDK"]
        OTelExport["OpenTelemetry Exporters"]
        OTelSemantics["OpenTelemetry Semantic Conventions"]
        AISemantics["AI Semantic Conventions"]
    end

    subgraph "Backends"
        ObsBackends["Observability Backends"]
    end

    TracerWrapper --> OTelAPI
    MetricsWrapper --> OTelAPI
    LoggerWrapper --> OTelAPI
    
    OTelAPI --> OTelSDK
    OTelSDK --> OTelExport
    OTelSDK --> OTelSemantics
    OTelSDK --> AISemantics
    
    OTelExport --> ObsBackends
```

The SDK uses OpenTelemetry-specific components such as:

- `TracerProvider` for trace creation
- `SpanProcessor` for span processing
- `SpanExporter` for exporting spans to backends
- AI-specific semantic conventions

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:1-32](), [packages/traceloop-sdk/pyproject.toml:27-38]()

---

