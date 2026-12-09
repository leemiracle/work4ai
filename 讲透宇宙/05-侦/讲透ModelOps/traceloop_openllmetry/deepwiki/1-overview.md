<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



OpenLLMetry is an open-source observability framework for Large Language Model (LLM) applications, built on the OpenTelemetry standard. The system provides automatic instrumentation for 40+ AI/ML services and frameworks, enabling developers to trace, monitor, and analyze the behavior of their LLM applications without manual instrumentation code. This page introduces the core architecture, components, and data flow of the OpenLLMetry ecosystem.

For information about installing and configuring OpenLLMetry, see [Installation](#2.1) and [Basic Configuration](#2.2). For details on specific instrumentation packages, see [LLM Provider Instrumentations](#4), [Framework Instrumentations](#5), and [Vector Database Instrumentations](#6).

**Sources**: [README.md:1-199](), [packages/traceloop-sdk/pyproject.toml:9-21]()

## System Purpose

OpenLLMetry solves the observability challenge for AI applications by automatically capturing telemetry data from LLM API calls, vector database queries, and AI framework operations. The system records detailed spans (traces), metrics (histograms, counters), and events (structured logs) that include:

- Model parameters (temperature, max_tokens, etc.)
- Prompt and completion content
- Token usage and cost calculations
- Tool/function calls and responses
- Streaming response metadata
- Error conditions and exceptions

All telemetry data conforms to OpenTelemetry semantic conventions, ensuring compatibility with 24+ observability backends including Datadog, Honeycomb, Grafana, and the Traceloop platform.

**Sources**: [README.md:54-59](), [README.md:87-114]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Python Application"]
        Init["Traceloop.init()"]
    end
    
    subgraph "Traceloop SDK Package"
        SDK["traceloop-sdk v0.50.1"]
        Config["Configuration Module"]
        Decorators["@workflow, @task, @entity"]
        Prompts["Prompt Registry"]
        AssocProps["Association Properties"]
    end
    
    subgraph "Instrumentation Layer"
        LLMInstr["LLM Instrumentations<br/>opentelemetry-instrumentation-openai<br/>opentelemetry-instrumentation-anthropic<br/>opentelemetry-instrumentation-bedrock<br/>+13 more"]
        FrameworkInstr["Framework Instrumentations<br/>opentelemetry-instrumentation-langchain<br/>opentelemetry-instrumentation-llamaindex<br/>opentelemetry-instrumentation-haystack<br/>+7 more"]
        VectorDBInstr["Vector DB Instrumentations<br/>opentelemetry-instrumentation-pinecone<br/>opentelemetry-instrumentation-chromadb<br/>opentelemetry-instrumentation-weaviate<br/>+4 more"]
        StdLibInstr["Standard Library Instrumentations<br/>opentelemetry-instrumentation-requests<br/>opentelemetry-instrumentation-sqlalchemy<br/>opentelemetry-instrumentation-redis<br/>+3 more"]
    end
    
    subgraph "OpenTelemetry Core"
        OTelAPI["opentelemetry-api ^1.38.0"]
        OTelSDK["opentelemetry-sdk ^1.38.0"]
        TracerProvider["TracerProvider"]
        MeterProvider["MeterProvider"]
        LoggerProvider["LoggerProvider"]
        SemConv["opentelemetry-semantic-conventions >=0.59b0"]
        SemConvAI["opentelemetry-semantic-conventions-ai ^0.4.13"]
    end
    
    subgraph "Export Layer"
        OTLPExporter["OTLP Exporters<br/>opentelemetry-exporter-otlp-proto-http<br/>opentelemetry-exporter-otlp-proto-grpc"]
        Backends["Observability Backends<br/>Traceloop, Datadog, Honeycomb, etc."]
    end
    
    App --> Init
    Init --> SDK
    SDK --> Config
    SDK --> Decorators
    SDK --> Prompts
    SDK --> AssocProps
    
    SDK --> LLMInstr
    SDK --> FrameworkInstr
    SDK --> VectorDBInstr
    SDK --> StdLibInstr
    
    LLMInstr --> OTelAPI
    FrameworkInstr --> OTelAPI
    VectorDBInstr --> OTelAPI
    StdLibInstr --> OTelAPI
    
    OTelAPI --> OTelSDK
    OTelSDK --> TracerProvider
    OTelSDK --> MeterProvider
    OTelSDK --> LoggerProvider
    
    TracerProvider --> SemConv
    TracerProvider --> SemConvAI
    
    TracerProvider --> OTLPExporter
    MeterProvider --> OTLPExporter
    LoggerProvider --> OTLPExporter
    
    OTLPExporter --> Backends
```

**Diagram: OpenLLMetry Component Architecture**

The system is organized into five layers:

1. **Application Layer**: User code that imports and initializes OpenLLMetry via `Traceloop.init()`
2. **Traceloop SDK**: Central orchestration package that bundles instrumentations and provides high-level APIs
3. **Instrumentation Layer**: 40+ packages that intercept library calls and generate telemetry
4. **OpenTelemetry Core**: Standard API and SDK for telemetry collection, following OpenTelemetry specification
5. **Export Layer**: OTLP protocol exporters that send telemetry to observability backends

**Sources**: [packages/traceloop-sdk/pyproject.toml:26-76](), [README.md:54-59](), [README.md:116-163]()

## Traceloop SDK

The `traceloop-sdk` package (version 0.50.1) serves as the main entry point for OpenLLMetry. It provides a single initialization function that configures all OpenTelemetry providers and activates instrumentation packages.

### Package Structure

| Component | Purpose | Key Modules |
|-----------|---------|-------------|
| `Traceloop.init()` | Primary initialization API | `traceloop.sdk.tracing` |
| Decorators | Manual span creation (`@workflow`, `@task`, `@entity`, `@guardrail`) | `traceloop.sdk.decorators` |
| Prompt Registry | Template management with versioning | `traceloop.sdk.prompts` |
| Association Properties | Metadata attachment to traces | `traceloop.sdk.tracing.tracing` |
| Instruments Enum | Selective instrumentation control | `traceloop.sdk.instruments` |

**Sources**: [packages/traceloop-sdk/pyproject.toml:9-25](), [packages/traceloop-sdk/pyproject.toml:26-38]()

### SDK Dependencies

The SDK declares path dependencies to all instrumentation packages using Poetry's `develop = true` mode for monorepo development. At runtime, it dynamically discovers and loads available instrumentations via Python entry points.

**Core OpenTelemetry Dependencies**:
- `opentelemetry-api ^1.38.0` - Tracer, Meter, and Logger APIs
- `opentelemetry-sdk ^1.38.0` - Provider implementations
- `opentelemetry-exporter-otlp-proto-http ^1.38.0` - HTTP OTLP export
- `opentelemetry-exporter-otlp-proto-grpc ^1.38.0` - gRPC OTLP export
- `opentelemetry-semantic-conventions-ai ^0.4.13` - AI-specific attribute conventions

**Standard Library Instrumentations**:
- `opentelemetry-instrumentation-logging >=0.59b0`
- `opentelemetry-instrumentation-requests >=0.59b0`
- `opentelemetry-instrumentation-sqlalchemy >=0.59b0`
- `opentelemetry-instrumentation-urllib3 >=0.59b0`
- `opentelemetry-instrumentation-threading >=0.59b0`
- `opentelemetry-instrumentation-redis >=0.59b0`

**Sources**: [packages/traceloop-sdk/pyproject.toml:26-76]()

## Instrumentation Packages

OpenLLMetry provides 40+ standalone instrumentation packages, each targeting a specific library or service. These packages can be used independently of the Traceloop SDK by importing them directly and calling their `instrument()` methods.

### Package Categories

```mermaid
graph LR
    subgraph "LLM Providers (16)"
        OpenAI["opentelemetry-instrumentation-openai"]
        Anthropic["opentelemetry-instrumentation-anthropic"]
        Bedrock["opentelemetry-instrumentation-bedrock"]
        Cohere["opentelemetry-instrumentation-cohere"]
        VertexAI["opentelemetry-instrumentation-vertexai"]
        GoogleGenAI["opentelemetry-instrumentation-google-generativeai"]
        Mistral["opentelemetry-instrumentation-mistralai"]
        Ollama["opentelemetry-instrumentation-ollama"]
        Groq["opentelemetry-instrumentation-groq"]
        Replicate["opentelemetry-instrumentation-replicate"]
        Together["opentelemetry-instrumentation-together"]
        WatsonX["opentelemetry-instrumentation-watsonx"]
        SageMaker["opentelemetry-instrumentation-sagemaker"]
        Writer["opentelemetry-instrumentation-writer"]
        AlephAlpha["opentelemetry-instrumentation-alephalpha"]
    end
    
    subgraph "Frameworks (10)"
        LangChain["opentelemetry-instrumentation-langchain"]
        LlamaIndex["opentelemetry-instrumentation-llamaindex"]
        Haystack["opentelemetry-instrumentation-haystack"]
        CrewAI["opentelemetry-instrumentation-crewai"]
        Agno["opentelemetry-instrumentation-agno"]
        OpenAIAgents["opentelemetry-instrumentation-openai-agents"]
        MCP["opentelemetry-instrumentation-mcp"]
    end
    
    subgraph "Vector Databases (7)"
        Pinecone["opentelemetry-instrumentation-pinecone"]
        ChromaDB["opentelemetry-instrumentation-chromadb"]
        Weaviate["opentelemetry-instrumentation-weaviate"]
        Qdrant["opentelemetry-instrumentation-qdrant"]
        Milvus["opentelemetry-instrumentation-milvus"]
        LanceDB["opentelemetry-instrumentation-lancedb"]
        Marqo["opentelemetry-instrumentation-marqo"]
    end
    
    subgraph "Special"
        Transformers["opentelemetry-instrumentation-transformers"]
    end
```

**Diagram: Instrumentation Package Taxonomy**

All instrumentation packages share the same version (0.50.1) and dependency constraints, ensuring synchronized releases and compatibility.

**Sources**: [packages/traceloop-sdk/pyproject.toml:39-68](), [README.md:116-163]()

### Common Package Structure

Each instrumentation package follows this structure:

```
opentelemetry-instrumentation-{library}/
├── pyproject.toml                    # Package metadata and dependencies
├── opentelemetry/instrumentation/{library}/
│   ├── __init__.py                  # Exports {Library}Instrumentor
│   ├── version.py                   # Version constant (__version__ = "0.50.1")
│   └── ...                          # Implementation modules
└── tests/                           # Test suite with pytest and vcrpy
```

**Key Package Metadata** (from `pyproject.toml`):

| Field | Purpose | Example |
|-------|---------|---------|
| `tool.poetry.plugins."opentelemetry_instrumentor"` | Registers entry point for auto-discovery | `openai = "opentelemetry.instrumentation.openai:OpenAIInstrumentor"` |
| `tool.poetry.extras.instruments` | Declares target library as optional dependency | `instruments = ["openai"]` |
| `tool.poetry.dependencies` | Shared OpenTelemetry dependencies | `opentelemetry-api = "^1.38.0"` |

**Sources**: [packages/opentelemetry-instrumentation-openai/pyproject.toml:1-55](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:1-56](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:1-72]()

## Plugin System and Entry Points

OpenLLMetry uses Python's entry point mechanism to enable automatic discovery and loading of instrumentation packages. This allows the OpenTelemetry SDK and the Traceloop SDK to find and activate instrumentations without hardcoding package imports.

### Entry Point Registration

```mermaid
graph TB
    subgraph "Package Definition"
        PyProject["pyproject.toml"]
        EntryPointDef["[tool.poetry.plugins.'opentelemetry_instrumentor']<br/>openai = 'opentelemetry.instrumentation.openai:OpenAIInstrumentor'"]
    end
    
    subgraph "Runtime Discovery"
        EntryPointScan["pkg_resources.iter_entry_points('opentelemetry_instrumentor')"]
        LoadedInstr["Dynamically loaded instrumentor classes"]
    end
    
    subgraph "Activation Methods"
        AutoCLI["opentelemetry-instrument CLI<br/>Auto-activates all discovered instrumentors"]
        ManualAPI["Manual import and call<br/>OpenAIInstrumentor().instrument()"]
        TraceloopSDK["Traceloop.init()<br/>Orchestrates multiple instrumentors"]
    end
    
    subgraph "Instrumentor Behavior"
        LibCheck["Check if target library is installed<br/>importlib.util.find_spec(library_name)"]
        PatchLib["Patch/wrap library functions<br/>wrapt.wrap_function_wrapper()"]
        SkipLib["Skip silently if library not found"]
    end
    
    PyProject --> EntryPointDef
    EntryPointDef --> EntryPointScan
    EntryPointScan --> LoadedInstr
    
    LoadedInstr --> AutoCLI
    LoadedInstr --> ManualAPI
    LoadedInstr --> TraceloopSDK
    
    AutoCLI --> LibCheck
    ManualAPI --> LibCheck
    TraceloopSDK --> LibCheck
    
    LibCheck -->|"Library found"| PatchLib
    LibCheck -->|"Library not found"| SkipLib
```

**Diagram: Entry Point Discovery and Instrumentation Activation**

**Example Entry Point Registrations**:

```toml
# packages/opentelemetry-instrumentation-openai/pyproject.toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
openai = "opentelemetry.instrumentation.openai:OpenAIInstrumentor"

# packages/opentelemetry-instrumentation-anthropic/pyproject.toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
anthropic = "opentelemetry.instrumentation.anthropic:AnthropicInstrumentor"

# packages/opentelemetry-instrumentation-langchain/pyproject.toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
langchain = "opentelemetry.instrumentation.langchain:LangchainInstrumentor"
```

**Sources**: [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71]()

## Initialization and Data Flow

The typical initialization and telemetry capture flow involves several steps from application code to observability backend.

### Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SDK as "Traceloop.init()"
    participant OTelSDK as "OpenTelemetry SDK"
    participant Instr as "Instrumentor Classes"
    
    App->>SDK: from traceloop.sdk import Traceloop<br/>Traceloop.init(app_name="my-app")
    
    SDK->>OTelSDK: Configure TracerProvider with<br/>BatchSpanProcessor + OTLPExporter
    SDK->>OTelSDK: Configure MeterProvider with<br/>PeriodicExportingMetricReader
    SDK->>OTelSDK: Configure LoggerProvider with<br/>BatchLogRecordProcessor
    
    SDK->>SDK: Scan for available instrumentations<br/>via entry points
    
    SDK->>Instr: OpenAIInstrumentor().instrument()
    Instr->>Instr: Check if 'openai' package installed
    Instr->>Instr: Wrap openai.ChatCompletion.create()<br/>and other methods
    
    SDK->>Instr: AnthropicInstrumentor().instrument()
    Instr->>Instr: Check if 'anthropic' package installed
    Instr->>Instr: Wrap anthropic.messages.create()<br/>and other methods
    
    SDK->>Instr: LangchainInstrumentor().instrument()
    Instr->>Instr: Install callback handlers for<br/>LangChain invocations
    
    SDK-->>App: Initialization complete
```

**Diagram: Traceloop.init() Initialization Sequence**

**Sources**: [README.md:61-85](), [packages/traceloop-sdk/pyproject.toml:26-76]()

### Telemetry Capture Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Instr as "Instrumentation Wrapper"
    participant Library as "Target Library<br/>(e.g., openai)"
    participant Tracer as "OpenTelemetry Tracer"
    participant Meter as "OpenTelemetry Meter"
    participant Exporter as "OTLP Exporter"
    participant Backend as "Observability Backend"
    
    App->>Library: openai.chat.completions.create(<br/>model="gpt-4",<br/>messages=[...])
    
    Library->>Instr: Intercepted by wrapper
    
    Instr->>Tracer: Start span "openai.chat"<br/>Set attributes:<br/>gen_ai.system = "openai"<br/>gen_ai.request.model = "gpt-4"<br/>gen_ai.prompt.0.content = "..."<br/>server.address = "api.openai.com"
    
    Instr->>Library: Execute original API call
    
    Library-->>Instr: Return ChatCompletion response
    
    Instr->>Tracer: Set response attributes:<br/>gen_ai.response.model = "gpt-4-0613"<br/>gen_ai.completion.0.content = "..."<br/>gen_ai.usage.input_tokens = 150<br/>gen_ai.usage.output_tokens = 200
    
    Instr->>Meter: Record histogram:<br/>gen_ai.client.operation.duration<br/>value = 1.2 seconds
    
    Instr->>Meter: Record histogram:<br/>gen_ai.client.token.usage<br/>value = 350 tokens
    
    Instr->>Tracer: End span
    
    Instr-->>App: Return response to application
    
    Note over Tracer,Exporter: Batching period expires
    
    Tracer->>Exporter: Export batch of spans
    Meter->>Exporter: Export batch of metrics
    
    Exporter->>Backend: OTLP HTTP/gRPC request<br/>with traces and metrics
    
    Backend-->>Exporter: Acknowledgement
```

**Diagram: Telemetry Capture and Export Flow**

**Sources**: [README.md:54-59](), [packages/traceloop-sdk/pyproject.toml:28-31]()

## Semantic Conventions

OpenLLMetry adheres to OpenTelemetry semantic conventions, with extensions for AI-specific attributes defined in the `opentelemetry-semantic-conventions-ai` package (version 0.4.13).

### Attribute Layers

| Convention Layer | Package | Purpose | Example Attributes |
|------------------|---------|---------|-------------------|
| General OpenTelemetry | `opentelemetry-semantic-conventions >=0.59b0` | Standard HTTP, server, error attributes | `http.method`, `http.status_code`, `server.address`, `error.type` |
| AI-Specific | `opentelemetry-semantic-conventions-ai ^0.4.13` | LLM operations, token usage, prompts/completions | `gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.prompt.0.content` |
| Traceloop Extensions | `opentelemetry-semantic-conventions-ai ^0.4.13` | Workflow organization, associations, prompts | `traceloop.workflow.name`, `traceloop.entity.name`, `traceloop.prompt.key` |

### Key AI Semantic Conventions

**System and Model Attributes**:
- `gen_ai.system`: Provider name (e.g., "openai", "anthropic", "bedrock")
- `gen_ai.request.model`: Model requested by user (e.g., "gpt-4")
- `gen_ai.response.model`: Actual model used (e.g., "gpt-4-0613")
- `gen_ai.operation.name`: Operation type ("chat", "embedding", "completion")

**Content Attributes**:
- `gen_ai.prompt.{N}.content`: Content of Nth prompt message
- `gen_ai.prompt.{N}.role`: Role of Nth prompt message ("user", "system", "assistant")
- `gen_ai.completion.{N}.content`: Content of Nth completion message
- `gen_ai.completion.{N}.finish_reason`: Completion termination reason ("stop", "length", "tool_calls")

**Usage Attributes**:
- `gen_ai.usage.input_tokens`: Number of tokens in prompt
- `gen_ai.usage.output_tokens`: Number of tokens in completion
- `gen_ai.usage.reasoning_tokens`: Number of tokens used for reasoning (OpenAI o1 models)

**Tool Call Attributes**:
- `gen_ai.{message_type}.tool_calls.{N}.name`: Name of Nth tool call
- `gen_ai.{message_type}.tool_calls.{N}.arguments`: Arguments for Nth tool call

**Sources**: [packages/traceloop-sdk/pyproject.toml:38](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:30](), [CHANGELOG.md:96-98]()

## Monorepo Structure

OpenLLMetry is organized as a Poetry monorepo with synchronized versioning across all packages.

### Repository Layout

```
openllmetry/
├── README.md                                      # Main documentation
├── CHANGELOG.md                                   # Consolidated version history
├── packages/
│   ├── traceloop-sdk/                            # Central SDK package
│   │   ├── pyproject.toml                        # Version 0.50.1
│   │   ├── traceloop/sdk/                        # Implementation
│   │   └── tests/                                # Test suite
│   ├── opentelemetry-instrumentation-openai/     # OpenAI instrumentation
│   │   ├── pyproject.toml                        # Version 0.50.1
│   │   ├── opentelemetry/instrumentation/openai/
│   │   └── tests/
│   ├── opentelemetry-instrumentation-anthropic/  # Anthropic instrumentation
│   │   ├── pyproject.toml                        # Version 0.50.1
│   │   └── ...
│   ├── ... (37 more instrumentation packages)
│   └── sample-app/                               # Example usage
│       ├── pyproject.toml
│       └── sample_app/
└── docs/                                          # Additional documentation
```

### Synchronized Versioning

All packages in the monorepo share version `0.50.1` and identical OpenTelemetry dependency constraints. The Traceloop SDK uses path dependencies with `develop = true` during development:

```toml
# packages/traceloop-sdk/pyproject.toml
[tool.poetry.dependencies]
opentelemetry-instrumentation-openai = { path = "../opentelemetry-instrumentation-openai", develop = true }
opentelemetry-instrumentation-anthropic = { path = "../opentelemetry-instrumentation-anthropic", develop = true }
# ... 25 more path dependencies
```

At distribution time, each package is published independently to PyPI, allowing users to install only the instrumentations they need.

**Sources**: [packages/traceloop-sdk/pyproject.toml:11](), [packages/traceloop-sdk/pyproject.toml:39-68](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:11](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:11]()

## Version Information

The current release version across all packages is **0.50.1** (as of 2025-12-16). This version includes:

- Support for OpenTelemetry API v1.38.0
- Support for OpenTelemetry SDK v1.38.0
- AI Semantic Conventions v0.4.13
- 40+ instrumentation packages
- Guardrail decorator feature
- MCP protocol instrumentation
- OpenAI Realtime API support (websockets)

For complete version history and feature additions, see the [CHANGELOG.md](CHANGELOG.md:1-1582)() file.

**Sources**: [packages/traceloop-sdk/pyproject.toml:11](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/version.py:1](), [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py:1](), [CHANGELOG.md:1-13]()

## Distribution and Installation

OpenLLMetry packages are distributed via PyPI. Users can install in three ways:

1. **Complete SDK Bundle** (recommended for most users):
   ```bash
   pip install traceloop-sdk
   ```
   Installs the SDK with all bundled instrumentations.

2. **Individual Instrumentations** (for OpenTelemetry-native applications):
   ```bash
   pip install opentelemetry-instrumentation-openai
   pip install opentelemetry-instrumentation-anthropic
   ```
   Allows selective installation of specific instrumentations.

3. **With Optional Dependencies** (includes target library):
   ```bash
   pip install opentelemetry-instrumentation-openai[instruments]
   ```
   Installs the instrumentation package plus the target library (e.g., `openai`).

**Sources**: [README.md:61-85](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:50-51]()

## Sample Application

The repository includes a sample application demonstrating OpenLLMetry usage patterns, including threading support for maintaining trace context across thread boundaries.

**Example: Thread Pool with Context Propagation**

```python
# packages/sample-app/sample_app/thread_pool_example.py
import contextvars
import functools
from concurrent.futures import ThreadPoolExecutor
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import workflow

Traceloop.init("thread_pool_example")

@workflow("retrieval_flow")
def do_retrieval(index):
    with ThreadPoolExecutor(max_workers=3) as executor:
        for _ in range(3):
            # Copy context to propagate trace information to worker threads
            ctx = contextvars.copy_context()
            executor.submit(
                ctx.run,
                functools.partial(index.query, [1.0, 2.0, 3.0], top_k=10),
            )
```

This example shows how to maintain trace context when using thread pools, which is necessary because OpenTelemetry uses context variables that don't automatically propagate to new threads. The pattern of copying context with `contextvars.copy_context()` and executing work via `ctx.run()` ensures that spans created in worker threads remain connected to the parent trace.

**Sources**: [packages/sample-app/sample_app/thread_pool_example.py:1-38]()

## Supported Observability Backends

OpenLLMetry exports telemetry data using the standard OTLP (OpenTelemetry Protocol) over HTTP or gRPC, making it compatible with any OpenTelemetry-compatible backend. The project has been tested and verified with 24+ observability platforms:

- Traceloop
- Datadog
- Honeycomb
- Grafana
- New Relic
- Dynatrace
- Splunk
- Google Cloud (Cloud Trace)
- Azure Application Insights
- AWS X-Ray (via OpenTelemetry Collector)
- And 14 more platforms

For backend-specific configuration instructions, see [Exporting Data](#7.2).

**Sources**: [README.md:87-114](), [packages/traceloop-sdk/pyproject.toml:30-31]()

---

