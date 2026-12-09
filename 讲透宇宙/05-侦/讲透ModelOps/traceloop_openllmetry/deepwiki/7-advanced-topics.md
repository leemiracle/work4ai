<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 7 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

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



This page covers advanced configuration and usage patterns for OpenLLMetry. These topics are intended for users who have already familiarized themselves with the basic setup and want to fine-tune their implementation for specific requirements like privacy controls, custom exporters, selective instrumentation, and more.

For basic setup instructions, see [Getting Started](#2); for core SDK reference, see [Core SDK Reference](#3).

## Privacy Controls

OpenLLMetry provides granular privacy controls to ensure sensitive data can be excluded from telemetry collection.

### Content Tracing Controls

By default, OpenLLMetry captures the full content of LLM requests and responses to provide comprehensive observability. However, you can disable content tracing globally when initializing the SDK:

```python
from traceloop.sdk import Traceloop

Traceloop.init(
    app_name="my-app",
    # Disable content tracing entirely
    enable_content_tracing=False
)
```

When content tracing is disabled, OpenLLMetry will still capture metadata about LLM calls (like model name, token count, latency) but will exclude the actual prompts and responses.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:93-94](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:170-174]()

### Content Allow List

For more fine-grained control, OpenLLMetry provides a content allow list mechanism. This lets you selectively enable content tracing only for specific workflows or requests based on their association properties.

The content allow list is synchronized with Traceloop's backend when using the Traceloop service, letting you manage these rules centrally without code changes:

```mermaid
sequenceDiagram
    participant "Application" as app
    participant "TracerWrapper" as tracer
    participant "ContentAllowList" as allowList
    participant "Fetcher" as fetcher
    participant "Traceloop API" as api

    app->>tracer: Create span with association properties
    tracer->>allowList: is_allowed(association_properties)
    alt Association properties in allow list
        allowList-->>tracer: true
        tracer->>tracer: Enable content tracing for span
    else Not in allow list
        allowList-->>tracer: false
        tracer->>tracer: Disable content tracing for span
    end
    
    fetcher->>api: Fetch allow list updates
    api-->>fetcher: Updated allow list
    fetcher->>allowList: Update rules
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:170-174](), [packages/traceloop-sdk/traceloop/sdk/fetcher.py:153-159]()

### Association Properties for Privacy Control

Use association properties to identify requests that should include content, even when global content tracing is disabled:

```python
from traceloop.sdk import Traceloop

# Set properties that might match your allow list rules
Traceloop.set_association_properties({
    "environment": "development", 
    "user_type": "internal"
})
```

When these properties match your content allow list rules, content will be included in traces even if global content tracing is disabled.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:199-200](), [packages/sample-app/sample_app/methods_decorated_app.py:64-66]()

## Exporting Data

OpenLLMetry provides flexible options for exporting telemetry data to various backends.

### Custom Exporters

You can configure OpenLLMetry to use custom exporters for traces, metrics, and logs:

```python
from traceloop.sdk import Traceloop
from opentelemetry.sdk.trace.export import ConsoleSpanExporter
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter
from opentelemetry.sdk._logs.export import ConsoleLogExporter

Traceloop.init(
    app_name="my-app",
    exporter=ConsoleSpanExporter(),
    metrics_exporter=ConsoleMetricExporter(),
    logging_exporter=ConsoleLogExporter()
)
```

### Custom Processors

For more control over how spans are processed, you can provide a custom span processor:

```python
from traceloop.sdk import Traceloop
from opentelemetry.sdk.trace import SimpleSpanProcessor
from opentelemetry.sdk.trace.export import ConsoleSpanExporter

processor = SimpleSpanProcessor(ConsoleSpanExporter())
Traceloop.init(app_name="my-app", processor=processor)
```

### Batch Processing vs. Immediate Sending

By default, OpenLLMetry uses batch processing to efficiently send telemetry data. For development environments, you can disable batch processing to see data immediately:

```python
Traceloop.init(app_name="my-app", disable_batch=True)
```

This is particularly useful for local development and debugging. OpenLLMetry automatically disables batch processing in notebook environments to provide immediate feedback.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:56-60](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:105-122]()

## Selective Instrumentation

OpenLLMetry allows you to selectively enable or disable specific instrumentations to tailor the telemetry to your application's needs.

### Including Specific Instrumentations

You can specify which integrations should be instrumented:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

Traceloop.init(
    app_name="my-app",
    instruments={
        Instruments.OPENAI,
        Instruments.LANGCHAIN,
        Instruments.PINECONE
    }
)
```

### Blocking Specific Instrumentations

Alternatively, you can enable all instrumentations except specific ones:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

Traceloop.init(
    app_name="my-app",
    block_instruments={
        Instruments.REQUESTS,
        Instruments.URLLIB3
    }
)
```

This is particularly useful when you want to avoid double instrumentation with existing OpenTelemetry setups.

```mermaid
flowchart TD
    subgraph "Instrumentation Selection"
        Init["Traceloop.init()"]
        InstrSet["instruments parameter"]
        BlockSet["block_instruments parameter"]
        
        Init -->|"Configures"| InstrConfig["Instrumentation Configuration"]
        InstrSet -->|"Includes"| InstrConfig
        BlockSet -->|"Excludes"| InstrConfig
        
        InstrConfig -->|"Filtered"| FinalSet["Final Instrumentation Set"]
    end
    
    subgraph "Instrumentation Initialization"
        FinalSet --> CheckOpenAI["OpenAI installed?"]
        FinalSet --> CheckLangchain["LangChain installed?"]
        FinalSet --> CheckOther["Other frameworks..."]
        
        CheckOpenAI -->|"Yes"| InitOpenAI["Initialize OpenAI instrumentation"]
        CheckLangchain -->|"Yes"| InitLangchain["Initialize LangChain instrumentation"]
        CheckOther -->|"Yes"| InitOther["Initialize other instrumentations"]
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:66-67](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:349-474]()

## Configuration Synchronization

When using Traceloop's managed service, OpenLLMetry can synchronize configuration from the central service to ensure consistent settings across your application.

### Enabling Configuration Sync

Enable configuration synchronization when initializing the SDK:

```python
from traceloop.sdk import Traceloop

Traceloop.init(
    app_name="my-app",
    api_key="your-traceloop-api-key",
    traceloop_sync_enabled=True
)
```

### Synchronized Components

When enabled, the following components are synchronized:

1. **Prompt Registry**: Centrally managed prompt templates
2. **Content Allow List**: Rules for selective content tracing

```mermaid
flowchart LR
    subgraph "Application"
        Init["Traceloop.init()"]
        Fetcher["Fetcher"]
        PromptReg["PromptRegistry"]
        AllowList["ContentAllowList"]
    end
    
    subgraph "Traceloop API"
        PromptAPI["Prompts API"]
        AllowListAPI["Allow List API"]
    end
    
    Init -->|"Creates if\ntraceloop_sync_enabled=True"| Fetcher
    Fetcher -->|"Initial fetch"| PromptAPI
    Fetcher -->|"Initial fetch"| AllowListAPI
    Fetcher -->|"Periodic polling"| PromptAPI
    Fetcher -->|"Periodic polling"| AllowListAPI
    PromptAPI -->|"Updates"| PromptReg
    AllowListAPI -->|"Updates"| AllowList
```

The Fetcher component runs in a background thread and periodically polls the Traceloop API for updates to both the prompt registry and content allow list.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:63](), [packages/traceloop-sdk/traceloop/sdk/fetcher.py:23-166]()

## Advanced Metrics and Associations

OpenLLMetry provides extensive capabilities for associating metadata with traces and enriching metrics.

### Association Properties

Association properties are key-value pairs that can be attached to spans to provide additional context:

```python
from traceloop.sdk import Traceloop

Traceloop.set_association_properties({
    "user_id": "user_12345",
    "session_id": "session_6789",
    "customer_tier": "premium"
})
```

These properties are automatically propagated to child spans and metrics, providing consistent context throughout your observability data.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:264-270](), [packages/sample-app/sample_app/methods_decorated_app.py:64-66]()

### Metrics Enrichment

OpenLLMetry can automatically enrich metrics with token usage and other LLM-specific data:

```python
from traceloop.sdk import Traceloop

Traceloop.init(
    app_name="my-app",
    should_enrich_metrics=True  # Default is True
)
```

When enabled, metrics will include additional dimensions like token counts, model details, and association properties.

```mermaid
flowchart LR
    subgraph "Metrics Flow"
        LLMCall["LLM API Call"]
        Instrumentation["OpenLLMetry Instrumentation"]
        MetricsEnrichment["Metrics Enrichment"]
        MetricsExporter["Metrics Exporter"]
        
        LLMCall -->|"Intercept"| Instrumentation
        Instrumentation -->|"Extract data"| MetricsEnrichment
        MetricsEnrichment -->|"Add token counts,\nassociation properties"| MetricsExporter
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:64](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:1020-1037]()

## Custom Prompt Management

OpenLLMetry allows you to track prompt versions and template variables throughout your trace data.

### External Prompt Tracking

You can track custom prompts that aren't managed by Traceloop's prompt registry:

```python
from traceloop.sdk import Traceloop

Traceloop.set_prompt(
    template="Tell me a joke about {subject}",
    variables={"subject": "opentelemetry"},
    version=1
)
```

This information is attached to LLM spans, allowing you to track which prompt templates and variables were used.

### Managed Prompts

When using Traceloop's managed prompt service with configuration syncing enabled, prompts from the central registry are automatically tracked in your traces.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:202-203](), [packages/sample-app/sample_app/methods_decorated_app.py:15-16]()

## Image Handling

OpenLLMetry supports tracing LLM calls that include images, such as with multimodal models.

### Image Uploading

For privacy reasons, images aren't included directly in traces. Instead, they can be uploaded to a secure location and referenced in traces:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.images.image_uploader import ImageUploader

# Custom image uploader
image_uploader = ImageUploader(
    api_endpoint="https://your-api.example.com",
    api_key="your-api-key"
)

Traceloop.init(
    app_name="my-app",
    image_uploader=image_uploader
)
```

The image uploader is used by instrumentation for multimodal LLM providers like OpenAI (with DALL-E) and Anthropic (with Claude 3).

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:68](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:477-499]()

## Putting It All Together

Here's an example that combines multiple advanced features:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments
from opentelemetry.sdk.trace.export import ConsoleSpanExporter

# Initialize with advanced options
Traceloop.init(
    app_name="advanced-llm-app",
    api_key="your-traceloop-api-key",
    traceloop_sync_enabled=True,
    instruments={Instruments.OPENAI, Instruments.LANGCHAIN, Instruments.PINECONE},
    disable_batch=True,  # For development
    resource_attributes={"deployment.environment": "staging"},
    should_enrich_metrics=True
)

# Set association properties for the current context
Traceloop.set_association_properties({
    "user_id": "user_12345",
    "request_id": "req_6789",
    "feature": "chat_completion"
})

# Track custom prompt
Traceloop.set_prompt(
    template="Answer the following question: {question}",
    variables={"question": "What is OpenTelemetry?"},
    version=2
)
```

This setup configures OpenLLMetry with configuration syncing, selective instrumentation, immediate trace export, custom resource attributes, and metrics enrichment. It also sets association properties and tracks a custom prompt for the current context.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-196](), [packages/sample-app/sample_app/methods_decorated_app.py:10-81]()

---

