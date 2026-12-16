<!-- source: DeepWiki mcp.deepwiki.com · repo raga-ai-hub/RagaAI-Catalyst · page 2 Core Tracing System · fetched 2026-11-19 -->

# Core Tracing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py](ragaai_catalyst/tracers/agentic_tracing/tracers/base.py)
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py](ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py)
- [ragaai_catalyst/tracers/agentic_tracing/upload/upload_local_metric.py](ragaai_catalyst/tracers/agentic_tracing/upload/upload_local_metric.py)
- [ragaai_catalyst/tracers/agentic_tracing/utils/span_attributes.py](ragaai_catalyst/tracers/agentic_tracing/utils/span_attributes.py)
- [ragaai_catalyst/tracers/exporters/dynamic_trace_exporter.py](ragaai_catalyst/tracers/exporters/dynamic_trace_exporter.py)
- [ragaai_catalyst/tracers/exporters/ragaai_trace_exporter.py](ragaai_catalyst/tracers/exporters/ragaai_trace_exporter.py)
- [ragaai_catalyst/tracers/tracer.py](ragaai_catalyst/tracers/tracer.py)
- [ragaai_catalyst/tracers/upload_traces.py](ragaai_catalyst/tracers/upload_traces.py)
- [ragaai_catalyst/tracers/utils/convert_langchain_callbacks_output.py](ragaai_catalyst/tracers/utils/convert_langchain_callbacks_output.py)
- [ragaai_catalyst/tracers/utils/rag_trace_json_converter.py](ragaai_catalyst/tracers/utils/rag_trace_json_converter.py)

</details>



The Core Tracing System is the central monitoring and observability framework within RagaAI Catalyst. It enables comprehensive capture, analysis, and storage of execution details from LLM applications. This system automatically instruments and tracks LLM calls, tool usage, agent behaviors, and custom code execution across different providers and frameworks, with minimal configuration required from developers.

This page focuses on the architecture and core components of the tracing system. For more specific information about agentic tracing, see [Agentic Tracing](#2.1), for details on LLM and tool tracing, see [LLM and Tool Tracing](#2.2), and for trace processing and upload, see [Trace Data Processing](#2.3) and [Trace Upload Pipeline](#2.4).

## Core Architecture

### Class Hierarchy and Component Relationships

```mermaid
classDiagram
    BaseTracer <|-- AgenticTracing
    AgenticTracing <|-- Tracer
    
    AgenticTracing o-- LLMTracerMixin
    AgenticTracing o-- ToolTracerMixin
    AgenticTracing o-- AgentTracerMixin
    AgenticTracing o-- CustomTracerMixin
    
    Tracer o-- RAGATraceExporter
    Tracer o-- DynamicTraceExporter
    
    class BaseTracer {
        +start()
        +stop()
        +add_component()
        +on_upload_completed()
        +wait_for_uploads()
    }
    
    class AgenticTracing {
        +trace_llm()
        +trace_tool()
        +trace_agent()
        +trace_custom()
    }
    
    class LLMTracerMixin {
        +instrument_llm_calls()
        +patch_openai_methods()
        +patch_anthropic_methods()
        +create_llm_component()
    }
    
    class Tracer {
        +project_name
        +dataset_name
        +tracer_type
        +trace()
        +start()
        +stop()
        +set_model_cost()
        +register_masking_function()
    }
    
    class RAGATraceExporter {
        +export()
        +process_complete_trace()
        +upload_trace()
        +prepare_trace()
    }
    
    class DynamicTraceExporter {
        +export()
        +_update_exporter_properties()
    }
```

Sources:
- [ragaai_catalyst/tracers/tracer.py]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py]()
- [ragaai_catalyst/tracers/exporters/ragaai_trace_exporter.py]()

### Key Components

The core tracing system consists of these primary components:

1. **Tracer** (`Tracer` class): The main entry point and public API for all tracing functionality. It:
   - Inherits from `AgenticTracing`
   - Manages project and dataset information
   - Configures different tracer types (langchain, llamaindex, agentic/*)
   - Provides methods for starting, stopping, and contextually managing traces

2. **BaseTracer** (`BaseTracer` class): The foundational class handling the basic trace lifecycle:
   - Manages trace ID generation
   - Orchestrates system resource monitoring (CPU, memory, disk, network usage)
   - Coordinates trace component collection
   - Processes and uploads trace data
   - Handles trace persistence and serialization

3. **LLMTracerMixin** (`LLMTracerMixin` class): Specializes in tracing LLM provider calls:
   - Instruments various LLM provider APIs through method patching
   - Captures inputs/prompts, outputs/responses, token usage, and costs
   - Processes LLM-specific metrics and creates LLM components

4. **RAGATraceExporter** (`RAGATraceExporter` class): Exports trace data to the RagaAI platform:
   - Converts internal trace format to RagaAI platform format
   - Handles source code bundling and hashing
   - Manages the trace upload process
   - Provides retry capabilities for failed uploads

5. **DynamicTraceExporter** (`DynamicTraceExporter` class): A wrapper allowing updates to exporter properties during execution:
   - Provides dynamic property update methods
   - Forwards calls to the underlying exporter
   - Enables mid-execution configuration changes

Sources:
- [ragaai_catalyst/tracers/tracer.py:39-187]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:60-131]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:46-112]()
- [ragaai_catalyst/tracers/exporters/ragaai_trace_exporter.py:28-47]()
- [ragaai_catalyst/tracers/exporters/dynamic_trace_exporter.py:10-46]()

## Tracing Lifecycle

The tracing system follows a specific lifecycle from initialization through trace capture to upload.

```mermaid
sequenceDiagram
    participant User
    participant Tracer as "Tracer"
    participant BaseTracer as "BaseTracer"
    participant LLMTracerMixin as "LLMTracerMixin"
    participant LLM as "LLM Provider"
    participant RAGAExporter as "RAGATraceExporter"
    
    User->>Tracer: __init__(project_name, dataset_name, tracer_type)
    Tracer->>Tracer: validate_project()
    alt auto_instrumentation enabled
        Tracer->>LLMTracerMixin: instrument_llm_calls()
        LLMTracerMixin->>LLMTracerMixin: patch_openai_methods()
        LLMTracerMixin->>LLMTracerMixin: patch_anthropic_methods()
        LLMTracerMixin->>LLMTracerMixin: patch_google_genai_methods()
    end
    
    User->>Tracer: start() or with tracer.trace()
    Tracer->>BaseTracer: start()
    BaseTracer->>BaseTracer: generate trace_id
    par Resource Monitoring
        BaseTracer->>BaseTracer: _track_memory_usage()
        BaseTracer->>BaseTracer: _track_cpu_usage()
        BaseTracer->>BaseTracer: _track_disk_usage()
        BaseTracer->>BaseTracer: _track_network_usage()
    end
    
    LLM->>LLMTracerMixin: trace_llm_call_sync() [intercepted]
    LLMTracerMixin->>LLMTracerMixin: create_llm_component()
    LLMTracerMixin->>BaseTracer: add_component()
    
    User->>Tracer: stop()
    Tracer->>BaseTracer: stop()
    BaseTracer->>BaseTracer: _process_resource_metrics()
    BaseTracer->>BaseTracer: _clean_trace()
    BaseTracer->>RAGAExporter: export()
    RAGAExporter->>RAGAExporter: process_complete_trace()
    RAGAExporter->>RAGAExporter: upload_trace()
    
    User->>Tracer: get_upload_status()
    Tracer-->>User: Status information
```

Sources:
- [ragaai_catalyst/tracers/tracer.py:572-584]()
- [ragaai_catalyst/tracers/tracer.py:585-599]()
- [ragaai_catalyst/tracers/tracer.py:600-639]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:163-206]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:276-372]()

### 1. Initialization

The tracing process begins with creating a `Tracer` instance with required parameters:

```python
tracer = Tracer(
    project_name="my_project",
    dataset_name="my_dataset",
    tracer_type="agentic",
    metadata={"key": "value"},
    auto_instrumentation={
        "llm": True,
        "tool": True,
        "agent": True,
        "user_interaction": False,
        "file_io": False
    }
)
```

During initialization, the tracer:
- Validates the project exists on the RagaAI platform
- Sets up appropriate instrumentation based on the tracer type
- Configures auto-instrumentation based on user preferences
- Prepares trace metadata and system monitoring components

Sources:
- [ragaai_catalyst/tracers/tracer.py:41-152]()

### 2. Start Tracing

Tracing begins either directly or using a context manager:

```python
# Direct method
tracer.start()
# Run operations to trace
tracer.stop()

# Context manager (preferred)
with tracer.trace():
    # Code to trace is automatically captured
```

When tracing starts:
- A unique trace ID is generated
- System resource monitoring threads are started for CPU, memory, disk, and network
- Instrumentation is activated for the specified components
- A trace data structure is initialized to capture components

Sources:
- [ragaai_catalyst/tracers/tracer.py:572-599]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:163-206]()

### 3. Instrumentation and Component Capture

During tracing, the system automatically captures components as they execute through method patching:

```python
# Example of how OpenAI methods are patched
def patch_openai_methods(self, module):
    if hasattr(module, "OpenAI"):
        client_class = getattr(module, "OpenAI")
        self.wrap_openai_client_methods(client_class)
    if hasattr(module, "AsyncOpenAI"):
        async_client_class = getattr(module, "AsyncOpenAI")
        self.wrap_openai_client_methods(async_client_class)
```

When an instrumented method is called, the system:
1. Captures input parameters (prompt, model settings)
2. Executes the original LLM provider method
3. Captures the output, token usage, and timing information
4. Creates a component record with all captured data
5. Adds the component to the trace

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:248-258]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:415-449]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:540-676]()

### 4. Stop Tracing and Export

Tracing ends when `stop()` is called, either directly or when exiting the context manager:

```python
tracer.stop()
```

When tracing stops:
- System monitoring threads are terminated
- Resource usage statistics are aggregated
- Trace spans are processed and organized hierarchically
- Metrics are calculated and added to the trace
- Source code files are bundled with the trace
- The trace is exported and uploaded to the RagaAI platform

Sources:
- [ragaai_catalyst/tracers/tracer.py:600-638]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:276-372]()
- [ragaai_catalyst/tracers/exporters/ragaai_trace_exporter.py:82-206]()

## Instrumentation System

The instrumentation system automatically captures LLM interactions across multiple providers and frameworks without requiring code changes.

```mermaid
graph TD
    A["LLMTracerMixin.instrument_llm_calls()"] --> B["Provider Patching"]
    A --> C["Framework Integration"]
    
    B --> B1["patch_openai_methods()"]
    B --> B2["patch_anthropic_methods()"]
    B --> B3["patch_google_genai_methods()"]
    B --> B4["patch_vertex_ai_methods()"]
    B --> B5["patch_litellm_methods()"]
    
    C --> C1["patch_langchain_methods()"]
    C --> C2["patch_llama_index_methods()"]
    C --> C3["patch_crewai_methods()"]
    
    B1 --> D["wrap_openai_client_methods()"]
    B2 --> E["wrap_anthropic_client_methods()"]
    B3 --> F["wrap_genai_model_methods()"]
    
    D --> G["trace_llm_call_sync()"]
    E --> G
    F --> G
    
    G --> H["create_llm_component()"]
    H --> I["BaseTracer.add_component()"]
```

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:85-112]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:248-379]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:505-538]()

### Provider Support

The system instruments multiple LLM providers through a consistent patching approach:

| Provider | Patching Method | Classes Patched | Methods Captured |
|----------|----------------|-----------------|------------------|
| OpenAI | `patch_openai_methods()` | `OpenAI`, `AsyncOpenAI` | `chat.completions.create` |
| Anthropic | `patch_anthropic_methods()` | `Anthropic` | `messages.create`, `messages.acreate` |
| Google Generative AI | `patch_google_genai_methods()` | `GenerativeModel` | `generate_content`, `generate_content_async` |
| Vertex AI | `patch_vertex_ai_methods()` | `GenerativeModel` | `generate_content`, `generate_content_async` |
| LiteLLM | `patch_litellm_methods()` | Module-level | `completion`, `acompletion` |

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:248-392]()

### Framework Integrations

The system supports multiple LLM frameworks through specialized adapters:

| Framework | Integration Method | Components Captured |
|-----------|-------------------|---------------------|
| LangChain | `LangChainInstrumentor` | `ChatOpenAI`, `ChatAnthropic`, `ChatGoogleGenerativeAI`, chains, agents |
| LlamaIndex | `patch_llama_index_methods()` | LLM interfaces, retrievers, query engines |
| CrewAI | `CrewAIInstrumentor` | Agent operations, crew coordination |
| Haystack | `HaystackInstrumentor` | Pipelines, retrievers |
| AutoGen | `AutogenInstrumentor` | Agent interactions |

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:171-246]()
- [ragaai_catalyst/tracers/tracer.py:184-268]()

## Trace Data Structure

The trace data follows a standardized structure to capture comprehensive information about LLM application execution.

```mermaid
graph TD
    A["Trace"] --> B["metadata"]
    A --> C["data"]
    A --> D["metrics"]
    A --> E["workflow"]
    
    B --> B1["system_info"]
    B --> B2["resources"]
    B --> B3["cost"]
    B --> B4["tokens"]
    
    C --> C1["spans"]
    
    C1 --> C1a["id"]
    C1 --> C1b["hash_id"]
    C1 --> C1c["type: llm/tool/agent/custom"]
    C1 --> C1d["name"]
    C1 --> C1e["start_time/end_time"]
    C1 --> C1f["data"]
    C1 --> C1g["info"]
    
    C1f --> C1f1["input"]
    C1f --> C1f2["output"]
    C1f --> C1f3["context"]
    C1f --> C1f4["gt"]
    C1f --> C1f5["children"]
    
    C1g --> C1g1["model"]
    C1g --> C1g2["version"]
    C1g --> C1g3["cost"]
    C1g --> C1g4["tokens"]
    C1g --> C1g5["tags"]
    
    D --> D1["name"]
    D --> D2["score"]
    D --> D3["reason"]
    
    E --> E1["interactions"]
    E --> E2["flow"]
```

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:196-206]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:637-672]()
- [ragaai_catalyst/tracers/exporters/ragaai_trace_exporter.py:123-190]()

### LLM Component Structure

LLM components capture detailed information about each LLM interaction:

```python
component = {
    "id": component_id,           # Unique identifier
    "hash_id": hash_id,           # Hash for deduplication
    "type": "llm",                # Component type
    "name": name,                 # Component name
    "start_time": start_time,     # Start timestamp
    "end_time": end_time,         # End timestamp
    "parent_id": parent_id,       # Parent component ID
    "info": {
        "model": llm_type,        # LLM model name
        "version": version,       # Model version
        "cost": cost,             # Cost information
        "tokens": usage,          # Token usage
        "tags": tags,             # User-defined tags
        # Additional parameters
    },
    "data": {
        "input": input,           # Prompt/input
        "output": output,         # Response/output
        "context": context,       # Context information
        "gt": ground_truth        # Ground truth (for evaluation)
    },
    "metrics": metrics,           # Performance metrics
}
```

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/tracers/llm_tracer.py:637-672]()

### Span Attributes

Each span (component) in the trace can have additional attributes managed by the `SpanAttributes` class:

```python
class SpanAttributes:
    def __init__(self, name, project_id: Optional[int] = None):
        self.name = name
        self.tags = []
        self.metadata = {}
        self.metrics = []
        self.feedback = None
        self.gt = None         # Ground truth/expected output
        self.context = None    # Context information
```

The system provides methods to add these attributes:

```python
# Add tags to a component
def add_tags(self, tags: str | List[str]):
    if isinstance(tags, str):
        tags = [tags]
    self.tags.extend(tags)

# Add metrics to a component
def add_metrics(self, name: str, score: float | int, reasoning: str = ""):
    self.metrics.append({
        "name": name,
        "score": score,
        "reason": reasoning,
        "source": "user"
    })
```

Sources:
- [ragaai_catalyst/tracers/agentic_tracing/utils/span_attributes.py:13-130]()

## Configuration and Extensions

The tracing system provides several configuration options and extension points.

### Custom Model Cost Configuration

You can configure custom costs for specific models:

```python
tracer.set_model_cost({
    "model_name": "gpt-4",
    "input_cost_per_million_token": 6,
    "output_cost_per_million_token": 2.40
})
```

This allows for accurate cost tracking with custom or proprietary models.

Sources:
- [ragaai_catalyst/tracers/tracer.py:352-380]()

### Data Privacy with Masking

You can register a masking function to protect sensitive data before upload:

```python
def masking_function(value):
    if isinstance(value, str):
        # Mask sensitive data patterns
        value = re.sub(r'\b\d+\.\d+\b', 'x.x', value)  # Mask decimals
        value = re.sub(r'\b\d+\b', 'xxxx', value)      # Mask numbers
    return value

tracer.register_masking_function(masking_function)
```

The masking function is applied to all string values in the trace data before upload.

Sources:
- [ragaai_catalyst/tracers/tracer.py:382-446]()

### Post-Processing

You can register a custom post-processor to modify trace data before upload:

```python
def custom_post_processor(trace_json_path):
    # Modify the trace JSON
    with open(trace_json_path, 'r') as f:
        data = json.load(f)
    
    # Make modifications to data
    
    # Save to a new file
    new_path = f"processed_{os.path.basename(trace_json_path)}"
    with open(new_path, 'w') as f:
        json.dump(data, f)
    
    return new_path

tracer.register_post_processor(custom_post_processor)
```

Sources:
- [ragaai_catalyst/tracers/tracer.py:448-468]()
- [ragaai_catalyst/tracers/agentic_tracing/tracers/base.py:148-162]()

### Dynamic Configuration Updates

The system allows updating trace configuration during execution:

```python
# Change dataset name during tracing
tracer.set_dataset_name("new_dataset_name")

# Update dynamic exporter properties
tracer.update_dynamic_exporter(
    dataset_name="new_dataset",
    custom_model_cost=updated_costs
)
```

This provides flexibility for changing trace parameters mid-execution.

Sources:
- [ragaai_catalyst/tracers/tracer.py:495-537]()
- [ragaai_catalyst/tracers/tracer.py:749-776]()
- [ragaai_catalyst/tracers/exporters/dynamic_trace_exporter.py:104-191]()

## Summary

The Core Tracing System provides a comprehensive framework for tracking and analyzing LLM application execution. Through automatic instrumentation, it captures detailed information about LLM calls, tool usage, and agent behavior. The system processes this data into a structured format, calculates metrics, and uploads the data to the RagaAI platform for analysis. With extensive configuration options and extension points, it balances ease of use with flexibility for advanced use cases.

---

