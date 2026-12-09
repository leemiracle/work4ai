# Page: Overview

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

# Page: Package Ecosystem

# Package Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/poetry.lock](packages/opentelemetry-instrumentation-anthropic/poetry.lock)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-chromadb/poetry.lock](packages/opentelemetry-instrumentation-chromadb/poetry.lock)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-cohere/poetry.lock](packages/opentelemetry-instrumentation-cohere/poetry.lock)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-haystack/poetry.lock](packages/opentelemetry-instrumentation-haystack/poetry.lock)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/poetry.lock](packages/opentelemetry-instrumentation-langchain/poetry.lock)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-llamaindex/poetry.lock](packages/opentelemetry-instrumentation-llamaindex/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/poetry.lock](packages/opentelemetry-instrumentation-openai/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/poetry.lock](packages/opentelemetry-instrumentation-pinecone/poetry.lock)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/poetry.lock](packages/opentelemetry-instrumentation-weaviate/poetry.lock)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/sample-app/poetry.lock](packages/sample-app/poetry.lock)
- [packages/sample-app/pyproject.toml](packages/sample-app/pyproject.toml)
- [packages/traceloop-sdk/poetry.lock](packages/traceloop-sdk/poetry.lock)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document describes the monorepo structure, package organization, and distribution model of OpenLLMetry. It covers the 40+ instrumentation packages, their categorization by functionality, dependency relationships, and how they are distributed via PyPI. For details on the plugin architecture and how instrumentations are discovered and loaded, see [Architecture](#1.2). For installation instructions, see [Installation](#2.1).

## Monorepo Organization

The OpenLLMetry repository is structured as a Poetry-based monorepo containing 42 independently publishable packages that share synchronized versioning and common dependencies.

```mermaid
graph TB
    subgraph "Repository Root"
        Root["openllmetry/"]
    end
    
    subgraph "packages/"
        SDK["traceloop-sdk/"]
        SampleApp["sample-app/"]
        
        subgraph "Instrumentation Packages"
            OpenAI["opentelemetry-instrumentation-openai/"]
            Anthropic["opentelemetry-instrumentation-anthropic/"]
            LangChain["opentelemetry-instrumentation-langchain/"]
            Pinecone["opentelemetry-instrumentation-pinecone/"]
            Others["... 36 more packages ..."]
        end
    end
    
    subgraph "Package Structure (each package)"
        Structure["pyproject.toml
poetry.lock
opentelemetry/instrumentation/X/
    __init__.py
    version.py
tests/"]
    end
    
    Root --> SDK
    Root --> SampleApp
    Root --> OpenAI
    Root --> Anthropic
    Root --> LangChain
    Root --> Pinecone
    Root --> Others
    
    OpenAI -.-> Structure
    Anthropic -.-> Structure
```

**Sources:** [packages/traceloop-sdk/pyproject.toml:1-144](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:1-55](), [packages/sample-app/pyproject.toml:1-119]()

### Package Categories

OpenLLMetry's 40+ instrumentation packages are organized into five functional categories:

| Category | Count | Representative Packages | Primary Purpose |
|----------|-------|------------------------|-----------------|
| **LLM Provider APIs** | 16 | `openai`, `anthropic`, `cohere`, `bedrock`, `vertexai`, `groq`, `mistralai`, `ollama`, `replicate`, `together`, `watsonx`, `writer`, `alephalpha`, `google-generativeai`, `sagemaker`, `openai-agents` | Instrument direct API calls to language model providers |
| **AI Orchestration Frameworks** | 10 | `langchain`, `llamaindex`, `haystack`, `crewai`, `agno`, `mcp` | Instrument high-level AI application frameworks and agent systems |
| **Vector Databases** | 7 | `pinecone`, `chromadb`, `weaviate`, `qdrant`, `milvus`, `lancedb`, `marqo` | Instrument vector storage and retrieval operations |
| **ML Infrastructure** | 1 | `transformers` | Instrument direct model inference with HuggingFace |
| **Core SDK** | 1 | `traceloop-sdk` | Central orchestrator that bundles all instrumentations |

**Sources:** [packages/traceloop-sdk/pyproject.toml:39-68](), [CHANGELOG.md:1-300]()

## Package Dependency Architecture

```mermaid
graph TB
    subgraph "Traceloop SDK Package"
        SDK["traceloop-sdk
v0.50.1"]
    end
    
    subgraph "Individual Instrumentation Packages"
        OpenAI["opentelemetry-instrumentation-openai
v0.50.1"]
        Anthropic["opentelemetry-instrumentation-anthropic
v0.50.1"]
        LangChain["opentelemetry-instrumentation-langchain
v0.50.1"]
        Pinecone["opentelemetry-instrumentation-pinecone
v0.50.1"]
        ChromaDB["opentelemetry-instrumentation-chromadb
v0.50.1"]
    end
    
    subgraph "OpenTelemetry Dependencies"
        OTelAPI["opentelemetry-api
^1.38.0"]
        OTelInst["opentelemetry-instrumentation
>=0.59b0"]
        OTelSemConv["opentelemetry-semantic-conventions
>=0.59b0"]
        OTelSemConvAI["opentelemetry-semantic-conventions-ai
^0.4.13"]
    end
    
    subgraph "Target Libraries"
        OpenAILib["openai"]
        AnthropicLib["anthropic"]
        LangChainLib["langchain"]
        PineconeLib["pinecone-client"]
    end
    
    SDK -->|"path dependency
develop=true"| OpenAI
    SDK -->|"path dependency
develop=true"| Anthropic
    SDK -->|"path dependency
develop=true"| LangChain
    SDK -->|"path dependency
develop=true"| Pinecone
    SDK -->|"path dependency
develop=true"| ChromaDB
    
    OpenAI --> OTelAPI
    OpenAI --> OTelInst
    OpenAI --> OTelSemConv
    OpenAI --> OTelSemConvAI
    
    Anthropic --> OTelAPI
    Anthropic --> OTelInst
    Anthropic --> OTelSemConv
    Anthropic --> OTelSemConvAI
    
    LangChain --> OTelAPI
    LangChain --> OTelInst
    LangChain --> OTelSemConv
    LangChain --> OTelSemConvAI
    
    Pinecone --> OTelAPI
    Pinecone --> OTelInst
    Pinecone --> OTelSemConv
    Pinecone --> OTelSemConvAI
    
    OpenAI -.->|"instruments"| OpenAILib
    Anthropic -.->|"instruments"| AnthropicLib
    LangChain -.->|"instruments"| LangChainLib
    Pinecone -.->|"instruments"| PineconeLib
```

**Sources:** [packages/traceloop-sdk/pyproject.toml:26-68](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:25-30]()

### Synchronized Version Constraint

All packages in the monorepo share identical version numbers and OpenTelemetry dependency constraints:

| Dependency | Version Constraint | Defined In |
|------------|-------------------|------------|
| Package Version | `0.50.1` | All `pyproject.toml` files |
| `opentelemetry-api` | `^1.38.0` | All instrumentation packages |
| `opentelemetry-instrumentation` | `>=0.59b0` | All instrumentation packages |
| `opentelemetry-semantic-conventions` | `>=0.59b0` | All instrumentation packages |
| `opentelemetry-semantic-conventions-ai` | `^0.4.13` | All instrumentation packages |

**Sources:** [packages/traceloop-sdk/pyproject.toml:11,28-38](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:11,27-30](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:11,27-30]()

## Development Dependencies

### Path Dependencies in traceloop-sdk

The `traceloop-sdk` package uses Poetry's path dependencies with `develop=true` to link to instrumentation packages during development:

```toml
opentelemetry-instrumentation-openai = { path = "../opentelemetry-instrumentation-openai", develop = true }
opentelemetry-instrumentation-anthropic = { path = "../opentelemetry-instrumentation-anthropic", develop = true }
opentelemetry-instrumentation-cohere = { path = "../opentelemetry-instrumentation-cohere", develop = true }
```

This enables:
- Atomic commits across multiple packages
- Cross-package integration testing
- Single-command dependency updates across all packages

**Sources:** [packages/traceloop-sdk/pyproject.toml:39-68]()

### Sample Application

The `sample-app` package demonstrates usage patterns and serves as an integration test environment:

```mermaid
graph LR
    SampleApp["sample-app/"]
    
    subgraph "Path Dependencies"
        SDKDep["traceloop-sdk"]
        OpenAIDep["opentelemetry-instrumentation-openai"]
        HaystackDep["opentelemetry-instrumentation-haystack"]
        PineconeDep["opentelemetry-instrumentation-pinecone"]
        Others["... additional instrumentations ..."]
    end
    
    subgraph "Target Libraries"
        OpenAI["openai ^1.52.2"]
        Anthropic["anthropic ^0.37.1"]
        LangChain["langchain ^0.3.24"]
        LlamaIndex["llama-index ^0.12.52"]
    end
    
    SampleApp -->|"path develop=true"| SDKDep
    SampleApp -->|"path develop=true"| OpenAIDep
    SampleApp -->|"path develop=true"| HaystackDep
    SampleApp -->|"path develop=true"| PineconeDep
    SampleApp -->|"path develop=true"| Others
    
    SampleApp --> OpenAI
    SampleApp --> Anthropic
    SampleApp --> LangChain
    SampleApp --> LlamaIndex
```

**Sources:** [packages/sample-app/pyproject.toml:24-106]()

## Plugin Registration

Each instrumentation package registers itself via Python entry points under the `opentelemetry_instrumentor` group:

### Entry Point Definitions

```mermaid
graph TB
    subgraph "pyproject.toml"
        EntryPoint["[tool.poetry.plugins.'opentelemetry_instrumentor']"]
    end
    
    subgraph "Registered Instrumentors"
        OpenAI["openai →
opentelemetry.instrumentation.openai:OpenAIInstrumentor"]
        Anthropic["anthropic →
opentelemetry.instrumentation.anthropic:AnthropicInstrumentor"]
        LangChain["langchain →
opentelemetry.instrumentation.langchain:LangchainInstrumentor"]
        Pinecone["pinecone_client →
opentelemetry.instrumentation.pinecone:PineconeInstrumentor"]
        ChromaDB["chromadb →
opentelemetry.instrumentation.chromadb:ChromaInstrumentor"]
    end
    
    EntryPoint --> OpenAI
    EntryPoint --> Anthropic
    EntryPoint --> LangChain
    EntryPoint --> Pinecone
    EntryPoint --> ChromaDB
```

**Entry Point Examples:**

| Package | Entry Point Name | Instrumentor Class |
|---------|-----------------|-------------------|
| `opentelemetry-instrumentation-openai` | `openai` | `OpenAIInstrumentor` |
| `opentelemetry-instrumentation-anthropic` | `anthropic` | `AnthropicInstrumentor` |
| `opentelemetry-instrumentation-langchain` | `langchain` | `LangchainInstrumentor` |
| `opentelemetry-instrumentation-pinecone` | `pinecone_client` | `PineconeInstrumentor` |
| `opentelemetry-instrumentation-weaviate` | `weaviate_client` | `WeaviateInstrumentor` |

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71](), [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:55-56]()

## Distribution Model

### Independent PyPI Packages

Each instrumentation package is independently published to PyPI, allowing users to install only what they need:

```bash
# Install only OpenAI instrumentation
pip install opentelemetry-instrumentation-openai

# Install with target library using extras
pip install opentelemetry-instrumentation-openai[instruments]
```

The `[instruments]` extra automatically includes the target library:

```toml
[tool.poetry.extras]
instruments = ["openai"]
```

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:50-51](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:51-52]()

### Bundled SDK Distribution

The `traceloop-sdk` package bundles all instrumentations for simplified installation:

```bash
# Install SDK with all instrumentations
pip install traceloop-sdk
```

This single package includes path dependencies to all 28 instrumentation packages during development, but resolves to proper PyPI dependencies in the published wheel.

**Sources:** [packages/traceloop-sdk/pyproject.toml:39-68]()

## Version Synchronization

```mermaid
graph TD
    subgraph "Version Files"
        SDKVersion["traceloop-sdk/pyproject.toml
version = '0.50.1'"]
        OpenAIVersion["opentelemetry-instrumentation-openai/version.py
__version__ = '0.50.1'"]
        AnthropicVersion["opentelemetry-instrumentation-anthropic/version.py
__version__ = '0.50.1'"]
        LangChainVersion["opentelemetry-instrumentation-langchain/version.py
__version__ = '0.50.1'"]
    end
    
    subgraph "Release Process"
        CHANGELOG["CHANGELOG.md
Consolidated changes"]
        GitTag["Git Tag v0.50.1"]
        PyPIPublish["PyPI Publication"]
    end
    
    SDKVersion --> CHANGELOG
    OpenAIVersion --> CHANGELOG
    AnthropicVersion --> CHANGELOG
    LangChainVersion --> CHANGELOG
    
    CHANGELOG --> GitTag
    GitTag --> PyPIPublish
```

All packages are released simultaneously with the same version number. The consolidated changelog documents features across all packages:

```markdown
## v0.50.1 (2025-12-16)
### Fix
- **sample-app**: lint fix (#3522)

## v0.50.0 (2025-12-15)
### Feat
- **guardrail**: Add guardrail decorator (#3521)
```

**Sources:** [CHANGELOG.md:1-100](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:11](), [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py:1]()

## Testing Infrastructure

### Shared Testing Dependencies

All instrumentation packages use consistent testing infrastructure:

| Tool | Purpose | Version Constraint |
|------|---------|-------------------|
| `pytest` | Test framework | `^8.2.2` |
| `pytest-sugar` | Enhanced test output | `1.0.0` |
| `vcrpy` | HTTP interaction recording | `^6.0.1` |
| `pytest-recording` | Pytest integration for vcrpy | `^0.13.1` |
| `pytest-asyncio` | Async test support | `^0.23.7` |
| `opentelemetry-sdk` | Required for exporters | `^1.38.0` |

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:37-44](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:38-45](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:39-61]()

### Coverage Configuration

Each package maintains identical coverage configuration:

```toml
[tool.coverage.run]
branch = true
source = ["opentelemetry/instrumentation/X"]

[tool.coverage.report]
exclude_lines = ["if TYPE_CHECKING:"]
show_missing = true
```

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:1-7](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:1-7]()

## Complete Package List

### LLM Provider Instrumentations (16 packages)

```mermaid
graph LR
    subgraph "Commercial Cloud"
        OpenAI["opentelemetry-instrumentation-openai"]
        Anthropic["opentelemetry-instrumentation-anthropic"]
        Cohere["opentelemetry-instrumentation-cohere"]
    end
    
    subgraph "Cloud Platforms"
        Bedrock["opentelemetry-instrumentation-bedrock"]
        VertexAI["opentelemetry-instrumentation-vertexai"]
        Sagemaker["opentelemetry-instrumentation-sagemaker"]
        WatsonX["opentelemetry-instrumentation-watsonx"]
        GoogleGenAI["opentelemetry-instrumentation-google-generativeai"]
    end
    
    subgraph "Specialized/Local"
        Groq["opentelemetry-instrumentation-groq"]
        Mistral["opentelemetry-instrumentation-mistralai"]
        Ollama["opentelemetry-instrumentation-ollama"]
        Replicate["opentelemetry-instrumentation-replicate"]
        Together["opentelemetry-instrumentation-together"]
        Writer["opentelemetry-instrumentation-writer"]
        Aleph["opentelemetry-instrumentation-alephalpha"]
        OpenAIAgents["opentelemetry-instrumentation-openai-agents"]
    end
```

**Sources:** [packages/traceloop-sdk/pyproject.toml:40-68]()

### Framework Instrumentations (10 packages)

| Package | Target Framework | Primary Use Case |
|---------|-----------------|------------------|
| `opentelemetry-instrumentation-langchain` | LangChain | Chain builders, agents |
| `opentelemetry-instrumentation-llamaindex` | LlamaIndex | Data frameworks |
| `opentelemetry-instrumentation-haystack` | Haystack | NLP pipelines |
| `opentelemetry-instrumentation-crewai` | CrewAI | Multi-agent systems |
| `opentelemetry-instrumentation-agno` | Agno | Lightweight agent library |
| `opentelemetry-instrumentation-mcp` | MCP | Model Context Protocol |
| `opentelemetry-instrumentation-openai-agents` | OpenAI Agents | Native OpenAI agents |

**Sources:** [packages/traceloop-sdk/pyproject.toml:39-68](), [CHANGELOG.md:74-76]()

### Vector Database Instrumentations (7 packages)

| Package | Target Database | Database Type |
|---------|----------------|---------------|
| `opentelemetry-instrumentation-pinecone` | Pinecone | Cloud-native |
| `opentelemetry-instrumentation-chromadb` | ChromaDB | Open source |
| `opentelemetry-instrumentation-weaviate` | Weaviate | Open source |
| `opentelemetry-instrumentation-qdrant` | Qdrant | Open source |
| `opentelemetry-instrumentation-milvus` | Milvus | Open source |
| `opentelemetry-instrumentation-lancedb` | LanceDB | Open source |
| `opentelemetry-instrumentation-marqo` | Marqo | Open source |

**Sources:** [packages/traceloop-sdk/pyproject.toml:48-68]()

### Additional Instrumentations

- `opentelemetry-instrumentation-transformers`: HuggingFace Transformers library instrumentation

**Sources:** [packages/traceloop-sdk/pyproject.toml:53](), [packages/opentelemetry-instrumentation-transformers/pyproject.toml:10-11]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



This page describes the core architectural patterns and components of OpenLLMetry, focusing on how the system integrates with OpenTelemetry, implements its plugin-based instrumentation system, and processes telemetry data. For information about the specific packages and their organization, see [Package Ecosystem](#1.1). For basic setup and configuration, see [Getting Started](#2).

## OpenTelemetry Integration

OpenLLMetry is built as a set of extensions on top of the OpenTelemetry specification and SDK. It does not replace or fork OpenTelemetry; rather, it leverages OpenTelemetry's standard APIs and adds domain-specific instrumentation for LLM and AI/ML operations.

### Core Provider Architecture

The `TracerWrapper` class in [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:63-228]() serves as the central coordinator for OpenTelemetry providers. It implements a singleton pattern to ensure consistent tracing across the application lifecycle.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        Init["Traceloop.init()"]
    end
    
    subgraph "Traceloop SDK Layer"
        TW["TracerWrapper<br/>(Singleton)"]
        MW["MetricsWrapper"]
        LW["LoggerWrapper"]
    end
    
    subgraph "OpenTelemetry Providers"
        TP["TracerProvider"]
        MP["MeterProvider"]
        LP["LoggerProvider"]
    end
    
    subgraph "Resource Configuration"
        Resource["Resource<br/>(SERVICE_NAME, etc.)"]
    end
    
    subgraph "Processors"
        SP["SpanProcessor<br/>(Batch or Simple)"]
        MetricReader["MetricReader"]
        LogProcessor["LogRecordProcessor"]
    end
    
    subgraph "Exporters"
        SpanExp["OTLP Span Exporter<br/>(HTTP or gRPC)"]
        MetricExp["OTLP Metric Exporter"]
        LogExp["OTLP Log Exporter"]
    end
    
    App --> Init
    Init --> TW
    Init --> MW
    Init --> LW
    
    TW --> Resource
    TW --> TP
    MW --> MP
    LW --> LP
    
    Resource --> TP
    Resource --> MP
    Resource --> LP
    
    TP --> SP
    MP --> MetricReader
    LP --> LogProcessor
    
    SP --> SpanExp
    MetricReader --> MetricExp
    LogProcessor --> LogExp
    
    SpanExp --> Backend["Observability Backend"]
    MetricExp --> Backend
    LogExp --> Backend
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:72-167](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:49-199]()

### TracerProvider Initialization

The system initializes the `TracerProvider` by either setting a new global provider or augmenting an existing one:

```mermaid
graph LR
    Start["init_tracer_provider()"] --> CheckDefault["Check get_tracer_provider()"]
    CheckDefault --> IsProxy{"Is ProxyTracerProvider?"}
    IsProxy -->|Yes| CreateNew["Create new TracerProvider<br/>with Resource and Sampler"]
    IsProxy -->|No| UseExisting["Use existing provider"]
    CreateNew --> SetGlobal["trace.set_tracer_provider()"]
    SetGlobal --> Return["Return provider"]
    UseExisting --> Return
```

This design allows OpenLLMetry to coexist with existing OpenTelemetry instrumentation in an application. If a `TracerProvider` is already configured, OpenLLMetry adds its span processors to it rather than replacing it.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:435-455]()

### Span Processor Chain

The `TracerWrapper` supports multiple span processor configurations:

1. **Single Processor Mode**: A single `SpanProcessor` instance is configured with chained `on_start` hooks
2. **Multiple Processors Mode**: A list of processors, each with their own chained hooks
3. **Default Processor Mode**: Automatically creates either `BatchSpanProcessor` or `SimpleSpanProcessor` based on the `disable_batch` flag

```mermaid
graph TB
    subgraph "Processor Configuration"
        Config{"Processor Parameter"}
        Config -->|List| Multi["Multiple Processors"]
        Config -->|Single| Single["Single Processor"]
        Config -->|None| Default["Default Processor"]
    end
    
    subgraph "Hook Chaining"
        OnStart["on_start(span, parent_context)"]
        OnStart --> Custom["Custom Hook<br/>(if provided)"]
        Custom --> System["System Hook:<br/>default_span_processor_on_start()"]
        System --> Context["Attach Context Attributes"]
    end
    
    subgraph "System Hook Operations"
        Context --> WF["traceloop.workflow.name"]
        Context --> Agent["gen_ai.agent.name"]
        Context --> Entity["traceloop.entity.path"]
        Context --> Assoc["traceloop.association.properties.*"]
        Context --> Prompt["Prompt attributes<br/>(for LLM spans only)"]
    end
    
    Multi --> OnStart
    Single --> OnStart
    Default --> OnStart
```

The `default_span_processor_on_start` function [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]() enriches spans with context propagated through OpenTelemetry's context mechanism.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:96-147](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]()

## Exporter Selection

OpenLLMetry supports multiple exporter protocols with automatic selection based on the endpoint URL scheme:

| Scheme | Exporter Type | Security | Default Endpoint Path |
|--------|--------------|----------|----------------------|
| `http://` or `https://` | `OTLPSpanExporter` (HTTP) | TLS for HTTPS | `/v1/traces` |
| `grpc://` | `OTLPSpanExporter` (gRPC) | Insecure | N/A |
| `grpcs://` | `OTLPSpanExporter` (gRPC) | TLS enabled | N/A |
| No scheme | `OTLPSpanExporter` (gRPC) | Insecure (legacy) | N/A |

The `init_spans_exporter` function [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:294-333]() uses Python's `urlparse` to determine the appropriate exporter type.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:294-333]()

## Plugin-Based Instrumentation System

OpenLLMetry uses Python's entry point system to implement a plugin architecture. This allows instrumentation packages to be discovered and loaded dynamically without requiring changes to the SDK core.

### Entry Point Registration

Each instrumentation package registers itself through the `[tool.poetry.plugins."opentelemetry_instrumentor"]` section in its `pyproject.toml`:

**Example from OpenAI instrumentation:**
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
openai = "opentelemetry.instrumentation.openai:OpenAIInstrumentor"
```

**Example from LangChain instrumentation:**
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
langchain = "opentelemetry.instrumentation.langchain:LangchainInstrumentor"
```

**Example from Anthropic instrumentation:**
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
anthropic = "opentelemetry.instrumentation.anthropic:AnthropicInstrumentor"
```

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55]()

### Instrumentation Activation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "Traceloop.init()"
    participant TW as "TracerWrapper"
    participant InitInstr as "init_instrumentations()"
    participant SpecInit as "init_*_instrumentor()"
    participant PkgCheck as "is_package_installed()"
    participant Instr as "XxxInstrumentor"
    participant TargetLib as "Target Library"
    
    App->>Init: Call with instruments parameter
    Init->>TW: Create TracerWrapper
    TW->>InitInstr: Pass instruments Set
    
    loop For each Instrument enum
        InitInstr->>SpecInit: Call specific init function
        SpecInit->>PkgCheck: Check if library installed
        
        alt Package installed
            PkgCheck-->>SpecInit: True
            SpecInit->>Instr: Import instrumentor class
            SpecInit->>Instr: Create instrumentor instance
            SpecInit->>Instr: Check is_instrumented_by_opentelemetry
            
            alt Not already instrumented
                Instr->>TargetLib: Patch/wrap library methods
                Instr-->>SpecInit: Success
            end
        else Package not installed
            PkgCheck-->>SpecInit: False
            SpecInit-->>InitInstr: Skip silently
        end
    end
```

The `init_instrumentations` function [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597]() orchestrates the activation process, iterating through the `Instruments` enum and calling specialized initialization functions for each.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597]()

### Instruments Enum

The `Instruments` enum [packages/traceloop-sdk/traceloop/sdk/instruments.py:1-40]() defines all available instrumentations:

```python
class Instruments(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LANGCHAIN = "langchain"
    LLAMA_INDEX = "llama_index"
    PINECONE = "pinecone"
    CHROMA = "chroma"
    # ... 34 more instruments
```

Users can control which instrumentations to activate:

- **All instrumentations** (default): `Traceloop.init()`
- **Selective activation**: `Traceloop.init(instruments={Instruments.OPENAI, Instruments.LANGCHAIN})`
- **Blocking specific instruments**: `Traceloop.init(block_instruments={Instruments.REQUESTS})`

**Sources:** [packages/traceloop-sdk/traceloop/sdk/instruments.py:1-40]()

### Initialization Pattern

Each instrumentation follows a consistent initialization pattern:

```mermaid
graph TB
    CheckPkg["is_package_installed('library_name')"] --> Installed{"Installed?"}
    Installed -->|No| Return["Return False"]
    Installed -->|Yes| Import["Import XxxInstrumentor"]
    Import --> Create["Create instrumentor instance<br/>(with optional config)"]
    Create --> CheckInstr["Check is_instrumented_by_opentelemetry"]
    CheckInstr --> AlreadyInstr{"Already instrumented?"}
    AlreadyInstr -->|Yes| ReturnTrue["Return True"]
    AlreadyInstr -->|No| Instrument["Call instrumentor.instrument()"]
    Instrument --> ReturnTrue
```

**Example: OpenAI initialization** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619]()
```python
def init_openai_instrumentor(
    should_enrich_metrics: bool,
    base64_image_uploader: Callable[[str, str, str, str], str],
):
    try:
        if is_package_installed("openai"):
            from opentelemetry.instrumentation.openai import OpenAIInstrumentor

            instrumentor = OpenAIInstrumentor(
                enrich_assistant=should_enrich_metrics,
                get_common_metrics_attributes=metrics_common_attributes,
                upload_base64_image=base64_image_uploader,
            )
            if not instrumentor.is_instrumented_by_opentelemetry:
                instrumentor.instrument()
            return True
    except Exception as e:
        logging.error(f"Error initializing OpenAI instrumentor: {e}")
    return False
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:622-640](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:738-749]()

## Semantic Conventions Architecture

OpenLLMetry uses a layered approach to semantic conventions, building on OpenTelemetry's standard conventions and adding AI-specific attributes.

### Convention Layers

```mermaid
graph TB
    subgraph "Standard OpenTelemetry Conventions"
        StdConv["opentelemetry-semantic-conventions<br/>>=0.59b0"]
        HTTP["http.method<br/>http.status_code<br/>http.url"]
        Server["server.address<br/>server.port"]
        Error["error.type<br/>exception.message<br/>exception.stacktrace"]
    end
    
    subgraph "AI Semantic Conventions"
        AIConv["opentelemetry-semantic-conventions-ai<br/>^0.4.13"]
        
        subgraph "System Attributes"
            System["gen_ai.system<br/>gen_ai.request.model<br/>gen_ai.response.model<br/>gen_ai.operation.name"]
        end
        
        subgraph "Token Usage"
            Tokens["gen_ai.usage.input_tokens<br/>gen_ai.usage.output_tokens<br/>gen_ai.usage.reasoning_tokens"]
        end
        
        subgraph "Content Attributes"
            Content["gen_ai.prompt.{N}.content<br/>gen_ai.prompt.{N}.role<br/>gen_ai.completion.{N}.content<br/>gen_ai.completion.{N}.role"]
        end
        
        subgraph "Tool Calls"
            Tools["gen_ai.{X}.tool_calls.{Y}.name<br/>gen_ai.{X}.tool_calls.{Y}.arguments"]
        end
        
        subgraph "Agent Attributes"
            Agent["gen_ai.agent.name"]
        end
    end
    
    subgraph "Traceloop Extensions"
        TLConv["Traceloop-specific attributes"]
        Workflow["traceloop.workflow.name"]
        Entity["traceloop.entity.name<br/>traceloop.entity.path"]
        Assoc["traceloop.association.properties.*"]
        Prompt["traceloop.prompt.key<br/>traceloop.prompt.version<br/>traceloop.prompt.version_name<br/>traceloop.prompt.version_hash<br/>traceloop.prompt.managed<br/>traceloop.prompt.template<br/>traceloop.prompt.template_variables.*"]
    end
    
    StdConv --> HTTP
    StdConv --> Server
    StdConv --> Error
    
    AIConv --> System
    AIConv --> Tokens
    AIConv --> Content
    AIConv --> Tools
    AIConv --> Agent
```

All instrumentation packages declare these dependencies in their `pyproject.toml`:

```toml
[tool.poetry.dependencies]
python = ">=3.9,<4"
opentelemetry-api = "^1.38.0"
opentelemetry-instrumentation = ">=0.59b0"
opentelemetry-semantic-conventions = ">=0.59b0"
opentelemetry-semantic-conventions-ai = "^0.4.13"
```

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:25-30]()

### Context Propagation for Attributes

OpenLLMetry uses OpenTelemetry's context API to propagate attributes across asynchronous boundaries:

```mermaid
graph TB
    subgraph "User Code"
        Decorator["@workflow('my_workflow')"]
        SetAssoc["Traceloop.set_association_properties()"]
        PromptRender["get_prompt(key='template')"]
    end
    
    subgraph "Context Mechanism"
        Attach["attach(set_value(key, value))"]
        GetValue["get_value(key)"]
    end
    
    subgraph "Context Keys"
        WFName["workflow_name"]
        AgentName["agent_name"]
        EntityPath["entity_path"]
        AssocProps["association_properties"]
        PromptKey["prompt_key"]
        PromptVer["prompt_version"]
        PromptHash["prompt_version_hash"]
    end
    
    subgraph "Span Processor"
        OnStart["default_span_processor_on_start()"]
        SetAttr["span.set_attribute()"]
    end
    
    Decorator --> Attach
    SetAssoc --> Attach
    PromptRender --> Attach
    
    Attach --> WFName
    Attach --> AgentName
    Attach --> EntityPath
    Attach --> AssocProps
    Attach --> PromptKey
    Attach --> PromptVer
    Attach --> PromptHash
    
    OnStart --> GetValue
    GetValue --> WFName
    GetValue --> AgentName
    GetValue --> EntityPath
    GetValue --> AssocProps
    GetValue --> PromptKey
    
    WFName --> SetAttr
    AgentName --> SetAttr
    EntityPath --> SetAttr
    AssocProps --> SetAttr
    PromptKey --> SetAttr
    
    SetAttr --> Span["Span with attributes"]
```

Functions like `set_workflow_name`, `set_agent_name`, `set_association_properties`, and `set_managed_prompt_tracing_context` [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:230-288]() use `attach(set_value(key, value))` to store data in the OpenTelemetry context. The `default_span_processor_on_start` function retrieves these values and applies them as span attributes.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:230-288](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]()

## Telemetry Data Flow

The complete data flow from application code to observability backend:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDK as "Traceloop SDK"
    participant Decorator as "@workflow/@task"
    participant Instr as "Instrumentation"
    participant Lib as "LLM Library"
    participant OTel as "OpenTelemetry SDK"
    participant Proc as "SpanProcessor"
    participant Export as "Exporter"
    participant Backend as "Backend"
    
    App->>SDK: Traceloop.init()
    SDK->>OTel: Configure TracerProvider
    SDK->>OTel: Configure MeterProvider
    SDK->>OTel: Add SpanProcessor
    SDK->>Instr: Activate instrumentations
    Instr->>Lib: Patch library methods
    
    Note over App,Backend: Execution Phase
    
    App->>Decorator: Call decorated function
    Decorator->>OTel: Start span (workflow/task)
    Decorator->>OTel: Set context (workflow_name, entity_path)
    Decorator->>App: Execute function
    
    App->>Lib: Call LLM API
    Lib->>Instr: Intercepted by wrapper
    Instr->>OTel: Start span (gen_ai.operation)
    Instr->>Proc: on_start(span, context)
    Proc->>Proc: Retrieve context values
    Proc->>OTel: Set attributes (workflow, agent, prompt)
    
    Instr->>Lib: Execute original call
    Lib-->>Instr: Return response
    
    Instr->>OTel: Set response attributes (tokens, content)
    Instr->>OTel: Record metrics (duration, token usage)
    Instr->>OTel: End span
    Instr-->>App: Return response
    
    Decorator->>OTel: End span (workflow/task)
    
    OTel->>Proc: on_end(span)
    Proc->>Export: Batch spans
    Export->>Backend: OTLP HTTP/gRPC
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:63-228](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]()

## Content Filtering and Privacy

OpenLLMetry implements a content filtering system that controls whether prompts and completions are included in telemetry:

```mermaid
graph TB
    subgraph "Configuration"
        EnvVar["TRACELOOP_TRACE_CONTENT<br/>env variable"]
        InitFlag["enable_content_tracing<br/>parameter"]
    end
    
    subgraph "Content Allow List"
        CAL["ContentAllowList"]
        AllowList["Configured patterns"]
    end
    
    subgraph "Runtime Decision"
        GetAssoc["get_value('association_properties')"]
        CheckEnabled{"enable_content_tracing?"}
        CheckList{"In allow list?"}
        Override["Set override_enable_content_tracing"]
    end
    
    subgraph "Instrumentation"
        CheckOverride["Check override flag"]
        Include{"Include content?"}
        SetContentAttr["Set prompt/completion attributes"]
        SkipContent["Skip content attributes"]
    end
    
    EnvVar --> InitFlag
    InitFlag --> CheckEnabled
    
    GetAssoc --> CheckEnabled
    CheckEnabled -->|False| CheckList
    CheckEnabled -->|True| Include
    
    CheckList -->|Yes| Override
    CheckList -->|No| Override
    Override --> Include
    
    CheckOverride --> Include
    Include -->|Yes| SetContentAttr
    Include -->|No| SkipContent
```

The `_span_processor_on_start` method [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:172-183]() checks association properties against the allow list to determine whether to override the global content tracing setting.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:172-183]()

## Prompt Registry Integration

The prompt registry system integrates with the tracing pipeline through context propagation:

```mermaid
graph TB
    subgraph "Prompt Registry"
        Registry["PromptRegistry"]
        Client["PromptRegistryClient"]
        Prompt["Prompt with versions"]
    end
    
    subgraph "Rendering"
        GetPrompt["get_prompt(key, variables)"]
        SelectVersion["Select version:<br/>- by version number<br/>- by version name<br/>- by hash<br/>- effective (target)"]
        RenderJinja["Render with Jinja2"]
    end
    
    subgraph "Context Setting"
        SetContext["set_managed_prompt_tracing_context()"]
        ContextKeys["prompt_key<br/>prompt_version<br/>prompt_version_name<br/>prompt_version_hash<br/>prompt_template_variables"]
    end
    
    subgraph "LLM Call"
        CallLLM["client.chat.completions.create(**params)"]
        LLMSpan["LLM span created"]
    end
    
    subgraph "Span Enrichment"
        ProcessorStart["default_span_processor_on_start()"]
        CheckLLM["is_llm_span()?"]
        GetContext["get_value(prompt_*)"]
        SetAttributes["Set traceloop.prompt.* attributes"]
    end
    
    Registry --> Client
    Client --> Prompt
    GetPrompt --> SelectVersion
    SelectVersion --> RenderJinja
    RenderJinja --> SetContext
    SetContext --> ContextKeys
    
    RenderJinja --> CallLLM
    CallLLM --> LLMSpan
    
    LLMSpan --> ProcessorStart
    ProcessorStart --> CheckLLM
    CheckLLM -->|Yes| GetContext
    GetContext --> ContextKeys
    ContextKeys --> SetAttributes
```

The `render_prompt` method [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:48-97]() calls `set_managed_prompt_tracing_context` before returning the rendered parameters, ensuring that subsequent LLM spans include prompt metadata.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:48-97](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:266-279](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:356-399]()

## Threading and Async Support

OpenLLMetry ensures context propagation across thread and async boundaries:

```mermaid
graph TB
    subgraph "Main Thread"
        Init["Traceloop.init()"]
        ThreadInstr["ThreadingInstrumentor.instrument()"]
        MainContext["OpenTelemetry Context"]
    end
    
    subgraph "Thread Pool Execution"
        Submit["ThreadPoolExecutor.submit()"]
        CopyCtx["contextvars.copy_context()"]
        CtxRun["context.run(callable)"]
        ChildContext["Context in child thread"]
    end
    
    subgraph "Async Execution"
        AsyncFunc["async def function()"]
        AsyncContext["Context preserved automatically"]
    end
    
    Init --> ThreadInstr
    ThreadInstr --> MainContext
    
    MainContext --> Submit
    Submit --> CopyCtx
    CopyCtx --> CtxRun
    CtxRun --> ChildContext
    
    MainContext --> AsyncFunc
    AsyncFunc --> AsyncContext
```

The `ThreadingInstrumentor` is automatically activated during initialization [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:152-153](). For thread pools, users must explicitly copy context as shown in [packages/sample-app/sample_app/thread_pool_example.py:17-21]():

```python
ctx = contextvars.copy_context()
executor.submit(
    ctx.run,
    functools.partial(index.query, [1.0, 2.0, 3.0], top_k=10),
)
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:152-153](), [packages/sample-app/sample_app/thread_pool_example.py:1-38]()

## Multiple Observability Signals

OpenLLMetry supports the three pillars of observability through separate wrapper classes:

| Signal | Wrapper Class | Configuration Method | Exporter Type |
|--------|--------------|---------------------|---------------|
| Traces | `TracerWrapper` | `TracerWrapper.set_static_params()` | OTLP Span Exporter |
| Metrics | `MetricsWrapper` | `MetricsWrapper.set_static_params()` | OTLP Metric Exporter |
| Logs | `LoggerWrapper` | `LoggerWrapper.set_static_params()` | OTLP Log Exporter |

Each signal can be configured with separate endpoints and headers:

```python
# From Traceloop.init()
metrics_endpoint = os.getenv("TRACELOOP_METRICS_ENDPOINT") or api_endpoint
metrics_headers = os.getenv("TRACELOOP_METRICS_HEADERS") or metrics_headers or headers

logging_endpoint = os.getenv("TRACELOOP_LOGGING_ENDPOINT") or api_endpoint
logging_headers = os.getenv("TRACELOOP_LOGGING_HEADERS") or logging_headers or headers
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:150-180]()

## Custom Span Processors

Users can provide custom span processors to `Traceloop.init()` in three ways:

1. **Single processor**: Replaces the default processor entirely
2. **Multiple processors**: List of processors, all configured with chained hooks
3. **Combined with default**: Use `Traceloop.get_default_span_processor()` to include the default alongside custom processors

```python
# Example: Custom + Default processors
default_processor = Traceloop.get_default_span_processor()
custom_processor = MyCustomSpanProcessor()

Traceloop.init(
    processor=[default_processor, custom_processor]
)
```

The `get_default_span_processor` method [packages/traceloop-sdk/traceloop/sdk/__init__.py:208-249]() provides access to the Traceloop-configured processor for composition scenarios.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:208-249](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:96-147]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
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



This page explains how to install OpenLLMetry components in your Python environment. OpenLLMetry provides two installation approaches: (1) the unified Traceloop SDK that bundles all instrumentation packages, or (2) individual instrumentation packages for targeted use cases. For information about initializing and configuring the SDK after installation, see [Basic Configuration](#2.2).

## Installation Approaches

OpenLLMetry supports multiple installation strategies depending on your requirements:

```mermaid
graph TB
    subgraph "Installation Methods"
        Method1["Full SDK Installation<br/>pip install traceloop-sdk"]
        Method2["Individual Package<br/>pip install opentelemetry-instrumentation-X"]
        Method3["With Extras<br/>pip install pkg[instruments]"]
    end
    
    subgraph "What Gets Installed"
        SDK["traceloop-sdk 0.50.1"]
        Core["OpenTelemetry Core<br/>API, SDK, Exporters"]
        Instr["40+ Instrumentation Packages"]
        Target["Target Library<br/>(OpenAI, LangChain, etc.)"]
    end
    
    subgraph "Use Cases"
        UseCase1["I want observability<br/>for all AI operations"]
        UseCase2["I only use specific<br/>AI providers/frameworks"]
        UseCase3["I want automatic<br/>target library installation"]
    end
    
    UseCase1 --> Method1
    UseCase2 --> Method2
    UseCase3 --> Method3
    
    Method1 --> SDK
    SDK --> Core
    SDK --> Instr
    
    Method2 --> Core
    Method2 --> Instr
    
    Method3 --> Core
    Method3 --> Instr
    Method3 --> Target
    
    style Method1 fill:#f9f9f9
    style Method2 fill:#f9f9f9
    style Method3 fill:#f9f9f9
```

**Sources:** [packages/traceloop-sdk/pyproject.toml:1-144](), [README.md:66-78]()

## Installing the Traceloop SDK

The Traceloop SDK is the recommended installation method for most users. It provides a single package that includes the SDK core and all 40+ instrumentation packages.

### Basic Installation

```bash
pip install traceloop-sdk
```

This command installs version 0.50.1 of the SDK along with:
- OpenTelemetry API (^1.38.0)
- OpenTelemetry SDK (^1.38.0)
- OTLP HTTP and gRPC exporters (^1.38.0)
- OpenTelemetry semantic conventions for AI (^0.4.13)
- All instrumentation packages as path dependencies
- Standard library instrumentations (logging, requests, SQLAlchemy, urllib3, threading, redis)

After installation, you can initialize instrumentation with a single line:

```python
from traceloop.sdk import Traceloop

Traceloop.init()
```

The SDK automatically discovers and activates all installed instrumentations via the OpenTelemetry entry point system (see [Architecture](#1.2) for details on the plugin mechanism).

**Sources:** [packages/traceloop-sdk/pyproject.toml:26-68](), [README.md:66-78]()

### Optional Extras

The SDK provides optional dependencies for specific features:

| Extra | Installation Command | Purpose |
|-------|---------------------|---------|
| `datasets` | `pip install traceloop-sdk[datasets]` | Adds pandas for dataset handling |

The `datasets` extra enables functionality for working with pandas DataFrames in prompt management and experimentation features.

**Sources:** [packages/traceloop-sdk/pyproject.toml:99-100]()

## Installing Individual Instrumentation Packages

For users who want fine-grained control over dependencies or only need specific instrumentations, each package can be installed independently.

### Package Naming Convention

All instrumentation packages follow the naming pattern:

```
opentelemetry-instrumentation-{provider}
```

Where `{provider}` is the lowercase name of the target library or service.

### Installation Examples

```bash
# LLM Providers
pip install opentelemetry-instrumentation-openai
pip install opentelemetry-instrumentation-anthropic
pip install opentelemetry-instrumentation-bedrock

# AI Frameworks
pip install opentelemetry-instrumentation-langchain
pip install opentelemetry-instrumentation-llamaindex
pip install opentelemetry-instrumentation-haystack

# Vector Databases
pip install opentelemetry-instrumentation-pinecone
pip install opentelemetry-instrumentation-chromadb
pip install opentelemetry-instrumentation-weaviate

# ML Infrastructure
pip install opentelemetry-instrumentation-transformers
```

### Manual Instrumentation Activation

When installing individual packages, you must manually activate each instrumentor:

```python
from opentelemetry.instrumentation.openai import OpenAIInstrumentor
from opentelemetry.instrumentation.langchain import LangchainInstrumentor

OpenAIInstrumentor().instrument()
LangchainInstrumentor().instrument()
```

Alternatively, use the automatic discovery mechanism via the `opentelemetry-instrument` CLI:

```bash
opentelemetry-instrument --service-name my-app python app.py
```

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71]()

## Installing with Extras

Many instrumentation packages provide an `instruments` extra that automatically installs the target library alongside the instrumentation package.

```mermaid
graph LR
    Install["pip install<br/>opentelemetry-instrumentation-openai[instruments]"]
    
    subgraph "Installed Packages"
        Instr["opentelemetry-instrumentation-openai"]
        Target["openai"]
        OTEL["OpenTelemetry Dependencies"]
    end
    
    Install --> Instr
    Install --> Target
    Instr --> OTEL
    
    style Install fill:#f9f9f9
```

### Available Extras by Package

| Package | Extras Command | Target Library Installed |
|---------|---------------|-------------------------|
| opentelemetry-instrumentation-openai | `pip install opentelemetry-instrumentation-openai[instruments]` | openai |
| opentelemetry-instrumentation-anthropic | `pip install opentelemetry-instrumentation-anthropic[instruments]` | anthropic |
| opentelemetry-instrumentation-langchain | `pip install opentelemetry-instrumentation-langchain[instruments]` | langchain |
| opentelemetry-instrumentation-cohere | `pip install opentelemetry-instrumentation-cohere[instruments]` | cohere |
| opentelemetry-instrumentation-pinecone | `pip install opentelemetry-instrumentation-pinecone[instruments]` | pinecone-client |
| opentelemetry-instrumentation-chromadb | `pip install opentelemetry-instrumentation-chromadb[instruments]` | chromadb |
| opentelemetry-instrumentation-weaviate | `pip install opentelemetry-instrumentation-weaviate[instruments]` | weaviate-client |
| opentelemetry-instrumentation-vertexai | `pip install opentelemetry-instrumentation-vertexai[instruments]` | google-cloud-aiplatform |
| opentelemetry-instrumentation-haystack | `pip install opentelemetry-instrumentation-haystack[instruments]` | haystack-ai |

This approach is useful when setting up a new environment and you want both the instrumentation and the target library installed together.

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:50-51](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:67-68](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:51-52]()

## Python Version Requirements

OpenLLMetry has different Python version requirements depending on which components you install:

```mermaid
graph TB
    subgraph "Python Version Requirements"
        SDK["traceloop-sdk<br/>Requires: Python >=3.10,<4"]
        Instr["Instrumentation Packages<br/>Requires: Python >=3.9,<4"]
    end
    
    subgraph "Python Versions"
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
    end
    
    Py39 -.->|"Not Supported"| SDK
    Py310 --> SDK
    Py311 --> SDK
    Py312 --> SDK
    
    Py39 --> Instr
    Py310 --> Instr
    Py311 --> Instr
    Py312 --> Instr
    
    style SDK fill:#f9f9f9
    style Instr fill:#f9f9f9
```

| Component | Minimum Python Version | Maximum Python Version |
|-----------|----------------------|----------------------|
| traceloop-sdk | 3.10 | 3.13 (exclusive) |
| Individual instrumentation packages | 3.9 | 4.0 (exclusive) |

**Important:** If you need Python 3.9 support, install individual instrumentation packages directly rather than the full SDK. The SDK requires Python 3.10+ due to type hinting and feature dependencies in [packages/traceloop-sdk/pyproject.toml:27]().

**Sources:** [packages/traceloop-sdk/pyproject.toml:27](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:26](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:26]()

## Core Dependencies

All OpenLLMetry packages depend on the OpenTelemetry ecosystem:

```mermaid
graph TB
    subgraph "OpenLLMetry Packages"
        SDK["traceloop-sdk"]
        Instr["Instrumentation Packages"]
    end
    
    subgraph "OpenTelemetry Core Dependencies"
        API["opentelemetry-api<br/>^1.38.0"]
        OTELSDK["opentelemetry-sdk<br/>^1.38.0"]
        InstrBase["opentelemetry-instrumentation<br/>>=0.59b0"]
        SemConv["opentelemetry-semantic-conventions<br/>>=0.59b0"]
        SemConvAI["opentelemetry-semantic-conventions-ai<br/>^0.4.13"]
    end
    
    subgraph "Exporters (SDK Only)"
        HTTP["opentelemetry-exporter-otlp-proto-http<br/>^1.38.0"]
        GRPC["opentelemetry-exporter-otlp-proto-grpc<br/>^1.38.0"]
    end
    
    subgraph "Standard Library Instrumentations (SDK Only)"
        Logging["opentelemetry-instrumentation-logging"]
        Requests["opentelemetry-instrumentation-requests"]
        SQLAlchemy["opentelemetry-instrumentation-sqlalchemy"]
        URLLib3["opentelemetry-instrumentation-urllib3"]
        Threading["opentelemetry-instrumentation-threading"]
        Redis["opentelemetry-instrumentation-redis"]
    end
    
    SDK --> API
    SDK --> OTELSDK
    SDK --> InstrBase
    SDK --> SemConv
    SDK --> SemConvAI
    SDK --> HTTP
    SDK --> GRPC
    SDK --> Logging
    SDK --> Requests
    SDK --> SQLAlchemy
    SDK --> URLLib3
    SDK --> Threading
    SDK --> Redis
    
    Instr --> API
    Instr --> InstrBase
    Instr --> SemConv
    Instr --> SemConvAI
    
    style SDK fill:#f9f9f9
    style Instr fill:#f9f9f9
```

**Key Dependencies Explained:**

- **opentelemetry-api**: Provides the core tracing, metrics, and logging APIs
- **opentelemetry-sdk**: Implements the API with configurable providers and processors
- **opentelemetry-instrumentation**: Base classes for all instrumentors
- **opentelemetry-semantic-conventions**: Standard attribute naming conventions
- **opentelemetry-semantic-conventions-ai**: AI-specific attribute conventions (token usage, model names, prompts)
- **Exporters**: Send telemetry data to backends via OTLP protocol (HTTP or gRPC)

All packages use compatible version constraints to ensure the ecosystem works together. The SDK uses `^` (caret) constraints while individual packages use `>=` constraints for broader compatibility.

**Sources:** [packages/traceloop-sdk/pyproject.toml:28-38](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:27-30](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:27-30]()

## Entry Point Registration

Each instrumentation package registers itself with the OpenTelemetry plugin system via Poetry's plugin configuration:

```mermaid
graph LR
    subgraph "Package Configuration"
        PyProject["pyproject.toml<br/>[tool.poetry.plugins]"]
    end
    
    subgraph "Entry Point Registration"
        Group["opentelemetry_instrumentor"]
        Entry1["openai → OpenAIInstrumentor"]
        Entry2["anthropic → AnthropicInstrumentor"]
        Entry3["langchain → LangchainInstrumentor"]
        Entry4["pinecone_client → PineconeInstrumentor"]
    end
    
    subgraph "Discovery Mechanism"
        OTelSDK["OpenTelemetry SDK"]
        Scanner["Plugin Scanner"]
        AutoInstr["opentelemetry-instrument CLI"]
    end
    
    PyProject --> Group
    Group --> Entry1
    Group --> Entry2
    Group --> Entry3
    Group --> Entry4
    
    OTelSDK --> Scanner
    Scanner --> Group
    AutoInstr --> Scanner
    
    style PyProject fill:#f9f9f9
    style OTelSDK fill:#f9f9f9
```

### Example Entry Point Definitions

From [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54]():
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
openai = "opentelemetry.instrumentation.openai:OpenAIInstrumentor"
```

From [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71]():
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
langchain = "opentelemetry.instrumentation.langchain:LangchainInstrumentor"
```

From [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:55-56]():
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
pinecone_client = "opentelemetry.instrumentation.pinecone:PineconeInstrumentor"
```

This registration allows the `opentelemetry-instrument` CLI and the Traceloop SDK to automatically discover and activate instrumentations without manual imports.

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55](), [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:55-56]()

## Verification

After installation, verify that packages are correctly installed:

### Verify SDK Installation

```python
import traceloop.sdk
print(traceloop.sdk.__version__)  # Should print: 0.50.1
```

### Verify Individual Package Installation

```python
from opentelemetry.instrumentation.openai import OpenAIInstrumentor
print(OpenAIInstrumentor().instrumentation_dependencies())
```

### List All Installed Instrumentors

```bash
pip list | grep opentelemetry-instrumentation
```

Expected output includes packages like:
- opentelemetry-instrumentation-openai
- opentelemetry-instrumentation-langchain
- opentelemetry-instrumentation-anthropic
- (and others depending on what you installed)

### Test Basic Functionality

Create a minimal test file to verify instrumentation is working:

```python
from traceloop.sdk import Traceloop

Traceloop.init(app_name="installation-test", disable_batch=True)

# If initialization succeeds without errors, installation is correct
print("OpenLLMetry initialized successfully!")
```

The `disable_batch=True` parameter is useful for local testing to see traces immediately rather than waiting for batch processing.

**Sources:** [README.md:74-85](), [packages/sample-app/sample_app/thread_pool_example.py:8]()

## Development Installation

For contributors or developers working with the monorepo, packages use path dependencies with `develop=true`:

From [packages/traceloop-sdk/pyproject.toml:39-68](), the SDK links to instrumentation packages using:
```toml
opentelemetry-instrumentation-openai = { path = "../opentelemetry-instrumentation-openai", develop = true }
opentelemetry-instrumentation-anthropic = { path = "../opentelemetry-instrumentation-anthropic", develop = true }
```

This configuration enables:
1. Editable installs for development
2. Cross-package testing within the monorepo
3. Atomic commits across multiple packages

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/traceloop/openllmetry
cd openllmetry

# Install Poetry if not already installed
pip install poetry

# Install SDK and all dependencies in development mode
cd packages/traceloop-sdk
poetry install

# Run tests
poetry run pytest
```

For more information on contributing, see [Contributing](#8).

**Sources:** [packages/traceloop-sdk/pyproject.toml:39-68](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:49-50]()

---

# Page: Basic Configuration

# Basic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



This document explains how to configure the OpenLLMetry SDK with different options and exporters. It covers the core configuration parameters, environment variables, and how to connect to various observability backends. For installation instructions, see [Installation](#2.1) and for more advanced SDK usage, see [Core SDK Reference](#3).

## Initialization Overview

To use OpenLLMetry, you need to initialize the SDK at the start of your application. The simplest way to do this is with a single line of code:

```python
from traceloop.sdk import Traceloop

Traceloop.init()
```

This minimal initialization will set up the SDK with default settings. For production use, you'll typically need to provide more configuration parameters as discussed below.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:46-70](). [packages/sample-app/sample_app/methods_decorated_app.py:10]()

## Configuration Diagram

Here's a visual representation of the OpenLLMetry configuration components:

```mermaid
flowchart TB
    subgraph "Configuration Entry Point"
        Init["Traceloop.init()"]
    end

    subgraph "Configuration Parameters"
        AppName["app_name"]
        APIEndpoint["api_endpoint"]
        APIKey["api_key"]
        Headers["headers"]
        DisableBatch["disable_batch"]
        Instruments["instruments"]
        BlockInstruments["block_instruments"]
        ResourceAttrs["resource_attributes"]
        EnableContent["enable_content_tracing"]
    end

    subgraph "OpenTelemetry Configuration"
        CustomExport["Custom Exporters"]
        CustomProcess["Custom Processors"]
        Propagators["Propagators"]
    end

    subgraph "Wrapper Classes"
        TracerWrapper["TracerWrapper"]
        MetricsWrapper["MetricsWrapper"]
        LoggerWrapper["LoggerWrapper"]
    end

    subgraph "Environment Variables"
        EnvAPI["TRACELOOP_API_KEY"]
        EnvBase["TRACELOOP_BASE_URL"]
        EnvHeaders["TRACELOOP_HEADERS"]
        EnvMetrics["TRACELOOP_METRICS_ENDPOINT"]
        EnvLogging["TRACELOOP_LOGGING_ENDPOINT"]
        EnvContent["TRACELOOP_ENABLE_CONTENT_TRACING"]
    end

    Init --> AppName & APIEndpoint & APIKey & Headers & DisableBatch & Instruments & BlockInstruments & ResourceAttrs
    EnvAPI & EnvBase & EnvHeaders & EnvMetrics & EnvLogging & EnvContent --> Init
    Init --> TracerWrapper & MetricsWrapper & LoggerWrapper
    CustomExport & CustomProcess & Propagators --> Init
    TracerWrapper --> EnableContent
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:46-197](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:58-65]()

## Core Configuration Parameters

### App Name and Service Identification

The `app_name` parameter identifies your service in observability backends. If not provided, it defaults to the name of your script:

```python
Traceloop.init(app_name="my-llm-application")
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-49](). [packages/sample-app/sample_app/methods_decorated_app.py:10]()

### Connecting to Observability Backends

#### Traceloop Cloud

To send telemetry data to Traceloop Cloud:

```python
Traceloop.init(
    api_endpoint="https://api.traceloop.com",
    api_key="your-api-key-here"
)
```

The API key can also be set via the `TRACELOOP_API_KEY` environment variable.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:50-51](). [packages/traceloop-sdk/traceloop/sdk/__init__.py:86-87]()

#### Custom Exporters

OpenLLMetry supports custom exporters for traces, metrics, and logs:

```python
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

Traceloop.init(
    exporter=OTLPSpanExporter(endpoint="https://my-otel-collector/v1/traces"),
    metrics_exporter=my_metrics_exporter,
    logging_exporter=my_logging_exporter
)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:56-60](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:325-328]()

#### Headers and Authentication

For authentication with custom headers:

```python
Traceloop.init(
    api_endpoint="https://my-observability-backend.com",
    headers={"Authorization": "Bearer token", "X-Custom-Header": "value"}
)
```

Headers can also be provided through the `TRACELOOP_HEADERS` environment variable as a comma-separated list.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:53](). [packages/traceloop-sdk/traceloop/sdk/__init__.py:98-102]()

### Instrumentation Configuration

OpenLLMetry automatically instruments various LLM providers, frameworks, and vector databases. You can control which instrumentations are enabled:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

# Only use specific instrumentations
Traceloop.init(instruments={Instruments.OPENAI, Instruments.LANGCHAIN})

# Use all instrumentations except specific ones
Traceloop.init(block_instruments={Instruments.PINECONE})
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:66-67](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:349-471]()

## Integration with Observability Backends

OpenLLMetry can export telemetry data to various observability backends:

```mermaid
flowchart TB
    subgraph "OpenLLMetry SDK Configuration"
        TraceloopInit["Traceloop.init()"]
    end

    subgraph "Exporter Options"
        CustomExporters["Custom Exporters"]
        OTLPExporter["OTLP Exporters"]
        DefaultTraceloop["Traceloop Cloud"]
    end

    subgraph "Supported Backends"
        Traceloop["Traceloop"]
        Datadog["Datadog"]
        Honeycomb["Honeycomb"]
        NewRelic["New Relic"]
        Dynatrace["Dynatrace"]
        GoogleCloud["Google Cloud"]
        AzureMonitor["Azure Monitor"]
        OTel["OpenTelemetry Collector"]
        Others["20+ Other Backends"]
    end

    TraceloopInit --> CustomExporters & OTLPExporter & DefaultTraceloop
    CustomExporters & OTLPExporter --> Datadog & Honeycomb & NewRelic & Dynatrace & GoogleCloud & AzureMonitor & OTel & Others
    DefaultTraceloop --> Traceloop
```

Sources: [README.md:87-111](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:325-328]()

## Environment Variables

Configuration can also be provided through environment variables:

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `TRACELOOP_API_KEY` | API key for Traceloop Cloud | None |
| `TRACELOOP_BASE_URL` | Base URL for the API endpoint | https://api.traceloop.com |
| `TRACELOOP_HEADERS` | Custom headers for authentication | None |
| `TRACELOOP_METRICS_ENDPOINT` | Endpoint for metrics | Same as base URL |
| `TRACELOOP_METRICS_HEADERS` | Headers for metrics | Same as base headers |
| `TRACELOOP_LOGGING_ENDPOINT` | Endpoint for logs | Same as base URL |
| `TRACELOOP_LOGGING_HEADERS` | Headers for logs | Same as base headers |
| `TRACELOOP_ENABLE_CONTENT_TRACING` | Enable/disable content tracing | true |
| `TRACELOOP_TELEMETRY` | Enable/disable SDK telemetry | true |
| `TRACELOOP_SUPPRESS_WARNINGS` | Suppress initialization warnings | false |

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:86-87](). [packages/traceloop-sdk/traceloop/sdk/__init__.py:98-102](). [packages/traceloop-sdk/traceloop/sdk/__init__.py:155-159](). [packages/traceloop-sdk/traceloop/sdk/__init__.py:168-171]()

## Advanced Configuration Options

### Disabling Batch Processing

For development environments or Jupyter notebooks, you can disable batch processing of spans to see traces immediately:

```python
Traceloop.init(disable_batch=True)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:54](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:114-121]()

### Custom Processors

For advanced OpenTelemetry configuration, you can provide custom span processors:

```python
from opentelemetry.sdk.trace.export import SimpleSpanProcessor

Traceloop.init(processor=SimpleSpanProcessor(my_custom_exporter))
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:61](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:86-89]()

### Resource Attributes

You can add custom attributes to all telemetry data:

```python
Traceloop.init(resource_attributes={
    "environment": "production",
    "service.version": "1.2.3"
})
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:65](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:83]()

### Content Tracing

By default, OpenLLMetry will trace all content (prompts, completions, etc.). You can control this behavior:

```python
# Via init (also available via TRACELOOP_ENABLE_CONTENT_TRACING env var)
Traceloop.init(enable_content_tracing=False)
```

For more advanced content privacy controls, see [Privacy Controls](#7.1).

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:94](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:170-174]()

### Configuration Sync with Traceloop

When using Traceloop Cloud, you can enable configuration sync to manage prompts and settings:

```python
Traceloop.init(
    api_key="your-api-key-here",
    traceloop_sync_enabled=True
)
```

This creates a background thread that periodically fetches configuration from Traceloop's API.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:63](). [packages/traceloop-sdk/traceloop/sdk/__init__.py:187-193](). [packages/traceloop-sdk/traceloop/sdk/fetcher.py:27-65]()

## Example Configuration

Here's a complete example of initializing OpenLLMetry with various configuration options:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

Traceloop.init(
    app_name="my-llm-application",
    api_endpoint="https://api.traceloop.com",
    api_key="your-api-key-here",
    disable_batch=False,  # Use batch processing for production
    instruments={Instruments.OPENAI, Instruments.ANTHROPIC, Instruments.LANGCHAIN},
    resource_attributes={
        "environment": "production",
        "service.version": "1.2.3",
        "deployment.region": "us-west-2"
    },
    traceloop_sync_enabled=True  # Enable configuration sync
)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:46-197](). [packages/sample-app/sample_app/methods_decorated_app.py:10]()

## Initialization Process

This diagram shows what happens during SDK initialization:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "Traceloop.init()"
    participant TW as "TracerWrapper"
    participant MW as "MetricsWrapper"
    participant LW as "LoggerWrapper"
    participant Fetcher as "Fetcher (Config Sync)"
    participant Inst as "Instrumentors"
    
    App->>Init: Call with config parameters
    Init->>Init: Process environment variables
    Init->>Init: Configure headers & authentication
    Init->>TW: Initialize tracing
    TW->>Inst: Set up instrumentations
    Init->>MW: Initialize metrics
    Init->>LW: Initialize logging
    
    alt If traceloop_sync_enabled
        Init->>Fetcher: Start background sync
        Fetcher->>Fetcher: Fetch prompts & configs
    end
    
    Init-->>App: Return client if applicable
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:46-197](). [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:66-147](). [packages/traceloop-sdk/traceloop/sdk/fetcher.py:54-65]()

---

# Page: Sample Application

# Sample Application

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
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/poetry.lock](packages/sample-app/poetry.lock)
- [packages/sample-app/pyproject.toml](packages/sample-app/pyproject.toml)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/poetry.lock](packages/traceloop-sdk/poetry.lock)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



## Purpose and Scope

The sample application is a demonstration project located in [packages/sample-app/]() that showcases practical usage patterns of the Traceloop SDK and OpenLLMetry instrumentations. It provides working examples of common AI/LLM application patterns including prompt management, RAG (Retrieval Augmented Generation), threading, and integrations with multiple LLM providers and frameworks.

For basic SDK initialization and configuration, see [Basic Configuration](#2.2). For installation instructions, see [Installation](#2.1).

**Sources:** [packages/sample-app/pyproject.toml:1-119](), [README.md:1-199]()

## Overview

The sample application is a standalone Python project that demonstrates end-to-end usage of OpenLLMetry instrumentation across various AI/ML services. It includes multiple example scripts, each focusing on specific usage patterns and integration scenarios.

### Project Structure

| Component | Description | Location |
|-----------|-------------|----------|
| Example Scripts | Individual demo applications | `sample_app/*.py` |
| Data Files | Sample datasets for RAG examples | `data/` |
| Dependencies | Comprehensive set of AI/ML libraries | `pyproject.toml` |

The sample app uses path dependencies to the local instrumentation packages, enabling it to test and demonstrate the latest SDK features:

```
opentelemetry-instrumentation-openai (develop=true)
opentelemetry-instrumentation-haystack (develop=true)
opentelemetry-instrumentation-pinecone (develop=true)
traceloop-sdk (develop=true)
... and others
```

**Sources:** [packages/sample-app/pyproject.toml:24-106]()

## Dependency Architecture

The following diagram shows the sample app's relationship to the SDK and instrumentation packages:

```mermaid
graph TB
    subgraph "Sample Application"
        PromptApp["prompt_registry_example_app.py"]
        RAGApp["redis_rag_app.py"]
        OtherApps["Other Example Apps"]
    end
    
    subgraph "Traceloop SDK"
        SDK["traceloop-sdk"]
        Decorators["@workflow, @task"]
        PromptClient["get_prompt()"]
        Init["Traceloop.init()"]
    end
    
    subgraph "Instrumentation Packages (Path Dependencies)"
        OpenAIInstr["opentelemetry-instrumentation-openai"]
        LangChainInstr["opentelemetry-instrumentation-langchain"]
        PineconeInstr["opentelemetry-instrumentation-pinecone"]
        HaystackInstr["opentelemetry-instrumentation-haystack"]
        AnthropicInstr["opentelemetry-instrumentation-anthropic"]
        OtherInstr["12+ other instrumentations"]
    end
    
    subgraph "AI/ML Libraries"
        OpenAI["openai ^1.52.2"]
        LangChain["langchain ^0.3.24"]
        LlamaIndex["llama-index ^0.12.52"]
        Anthropic["anthropic ^0.37.1"]
        Others["chromadb, boto3, cohere, etc."]
    end
    
    PromptApp --> SDK
    RAGApp --> SDK
    OtherApps --> SDK
    
    PromptApp --> Decorators
    PromptApp --> PromptClient
    RAGApp --> Decorators
    
    SDK --> Init
    SDK --> OpenAIInstr
    SDK --> LangChainInstr
    SDK --> PineconeInstr
    
    OpenAIInstr --> OpenAI
    LangChainInstr --> LangChain
    PineconeInstr --> Others
    
    PromptApp --> OpenAI
    RAGApp --> OpenAI
```

**Sources:** [packages/sample-app/pyproject.toml:24-61](), [packages/sample-app/pyproject.toml:64-106]()

## Example Applications

### Prompt Registry Example

The prompt registry example demonstrates the SDK's prompt management features, showing how to use versioned, templated prompts with automatic tracing integration.

#### Application Flow

```mermaid
sequenceDiagram
    participant App as prompt_registry_example_app.py
    participant SDK as Traceloop.init()
    participant PromptClient as get_prompt()
    participant OpenAI as OpenAI Client
    participant Tracer as TracerWrapper
    
    App->>SDK: Traceloop.init(app_name)
    SDK->>Tracer: Initialize tracing
    
    App->>App: @workflow decorator
    App->>App: @task decorator
    
    App->>PromptClient: get_prompt(key="joke_generator", variables={...})
    PromptClient->>PromptClient: Fetch prompt template
    PromptClient->>PromptClient: Render with variables
    PromptClient->>Tracer: set_managed_prompt_tracing_context()
    PromptClient-->>App: Return rendered prompt args
    
    App->>OpenAI: client.chat.completions.create(**prompt_args)
    OpenAI->>Tracer: Instrument LLM call
    Tracer->>Tracer: Attach prompt metadata
    OpenAI-->>App: Return completion
    
    App->>App: Return joke
```

#### Code Structure

The example uses three key SDK features:

1. **Initialization:** [packages/sample-app/sample_app/prompt_registry_example_app.py:11]()
   ```python
   Traceloop.init(app_name="prompt_registry_example_app")
   ```

2. **Workflow and Task Decorators:** [packages/sample-app/sample_app/prompt_registry_example_app.py:14-15]()
   - `@task(name="generate_joke")` - Creates a sub-span for the function
   - `@workflow` - Creates a top-level trace span

3. **Prompt Registry Integration:** [packages/sample-app/sample_app/prompt_registry_example_app.py:16]()
   ```python
   prompt_args = get_prompt(key="joke_generator", variables={"persona": "pirate"})
   ```

The `get_prompt()` function retrieves a versioned prompt template, renders it with provided variables, and automatically attaches prompt metadata to the trace via `set_managed_prompt_tracing_context()`.

**Sources:** [packages/sample-app/sample_app/prompt_registry_example_app.py:1-18](), [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:1-116]()

### Redis RAG Application

The RAG example demonstrates a complete Retrieval Augmented Generation pipeline using Redis as a vector store, with full observability integration.

#### RAG Pipeline Architecture

```mermaid
graph LR
    subgraph "redis_rag_app.py"
        WorkflowFunc["@workflow rag_app()"]
        CreateIndexFunc["create_index()"]
        LoadDataFunc["load_data()"]
        QueryFunc["query()"]
    end
    
    subgraph "Redis Vector Store"
        RedisClient["Redis client"]
        VectorIndex["FT.CREATE index"]
        VectorSearch["FT.SEARCH query"]
    end
    
    subgraph "OpenAI Integration"
        Embeddings["client.embeddings.create()"]
        ChatCompletion["client.chat.completions.create()"]
    end
    
    subgraph "Tracing"
        TraceWorkflow["Workflow span: rag_app"]
        TraceIndex["Sub-spans for operations"]
        TraceQuery["LLM spans with context"]
    end
    
    WorkflowFunc --> CreateIndexFunc
    WorkflowFunc --> LoadDataFunc
    WorkflowFunc --> QueryFunc
    
    CreateIndexFunc --> RedisClient
    CreateIndexFunc --> VectorIndex
    
    LoadDataFunc --> Embeddings
    LoadDataFunc --> RedisClient
    
    QueryFunc --> Embeddings
    QueryFunc --> VectorSearch
    QueryFunc --> ChatCompletion
    
    WorkflowFunc --> TraceWorkflow
    CreateIndexFunc --> TraceIndex
    LoadDataFunc --> TraceIndex
    QueryFunc --> TraceQuery
```

#### Key Components

1. **Index Creation:** [packages/sample-app/sample_app/redis_rag_app.py:18-38]()
   - Creates Redis vector search index with `VectorField` for embeddings
   - Configures HNSW algorithm for approximate nearest neighbor search
   - Dimension: 1536 (OpenAI embedding size)

2. **Data Loading:** [packages/sample-app/sample_app/redis_rag_app.py:41-52]()
   - Reads documents from file system
   - Generates embeddings using `OpenAI().embeddings.create()`
   - Stores vectors in Redis with metadata

3. **Query Pipeline:** [packages/sample-app/sample_app/redis_rag_app.py:55-76]()
   - Converts user query to embedding vector
   - Performs vector similarity search: `FT.SEARCH`
   - Retrieves top-K relevant documents
   - Augments prompt with retrieved context
   - Generates response using `ChatCompletion`

4. **Workflow Orchestration:** [packages/sample-app/sample_app/redis_rag_app.py:79-90]()
   ```python
   @workflow(name="rag_app")
   def rag_app():
       create_index(redis_client)
       load_data(redis_client, openai_client)
       response = query(redis_client, openai_client, "Your question")
   ```

**Sources:** [packages/sample-app/sample_app/redis_rag_app.py:1-90]()

## Instrumentation Coverage

The sample app demonstrates instrumentation across multiple categories:

### LLM Providers (16)

| Provider | Package Version | Example Usage |
|----------|----------------|---------------|
| OpenAI | `^1.52.2` | Prompt registry, RAG examples |
| Anthropic | `^0.37.1` | Direct API calls |
| Google AI | `^0.8.3` | Gemini integrations |
| Cohere | `^5.11.1` | Embeddings and completions |
| AWS Bedrock | via `boto3 ^1.35.49` | Multi-model access |
| Groq | `^0.11.0` | Fast inference |
| Ollama | `^0.4.7` | Local model deployment |
| Replicate | `^0.22.0` | Model serving |

### Frameworks (10)

| Framework | Package Version | Purpose |
|-----------|----------------|---------|
| LangChain | `^0.3.24` | Chain orchestration |
| LangGraph | `^0.2.39` | Graph-based workflows |
| LlamaIndex | `^0.12.52` | Data framework |
| Haystack | `~2.6.1` | NLP pipelines |
| OpenAI Agents | `^0.2.7` | Agent framework |
| Agno | `>=2.2.2` | Multi-agent systems |
| MCP | `^1.7.1` | Model Context Protocol |
| FastMCP | `^2.12.3` | MCP server |

### Vector Databases (3)

- ChromaDB `^0.5.15`
- Pinecone `^3.2.2`
- Redis (via vector search capabilities)

### ML Infrastructure

- Transformers `^4.46.0` - HuggingFace models
- LiteLLM `^1.51.0` - Unified LLM interface

**Sources:** [packages/sample-app/pyproject.toml:24-61]()

## Running the Sample Application

### Prerequisites

```bash
# Python 3.10 to 3.12 required
python --version  # Should be >=3.10,<3.13

# Environment variables needed
export OPENAI_API_KEY="your-key"
export TRACELOOP_API_KEY="your-key"  # Optional if using custom exporter
```

### Installation

```bash
cd packages/sample-app
poetry install
```

This installs all dependencies including the local instrumentation packages in development mode (`develop=true`).

### Running Examples

```bash
# Run prompt registry example
poetry run python sample_app/prompt_registry_example_app.py

# Run Redis RAG example (requires Redis server)
redis-server &
poetry run python sample_app/redis_rag_app.py
```

**Sources:** [packages/sample-app/pyproject.toml:24-25](), [packages/sample-app/pyproject.toml:64-106]()

## Threading Considerations

The sample app demonstrates proper context propagation in multi-threaded environments. The SDK automatically instruments threading via `ThreadingInstrumentor` [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:153](), ensuring trace context is propagated across thread boundaries.

Key points for threading:

1. **Automatic Propagation:** OpenTelemetry context propagates automatically to child threads
2. **Association Properties:** Use `set_association_properties()` to attach metadata that follows the trace
3. **Decorators Work Across Threads:** `@workflow` and `@task` decorators maintain proper parent-child relationships

```mermaid
graph TB
    MainThread["Main Thread"]
    WorkerThread1["Worker Thread 1"]
    WorkerThread2["Worker Thread 2"]
    
    MainThread -->|"spawn"| WorkerThread1
    MainThread -->|"spawn"| WorkerThread2
    
    MainSpan["Workflow Span (Main)"]
    TaskSpan1["Task Span (Worker 1)"]
    TaskSpan2["Task Span (Worker 2)"]
    
    MainSpan -->|"parent_id"| TaskSpan1
    MainSpan -->|"parent_id"| TaskSpan2
    
    Context["OpenTelemetry Context"]
    Context -->|"propagates to"| WorkerThread1
    Context -->|"propagates to"| WorkerThread2
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:153](), [README.md:49-50]()

## Development and Testing

The sample app serves as both a demonstration and integration test suite for the instrumentation packages. It uses path dependencies with `develop=true`, enabling:

1. **Live Development:** Changes to instrumentation packages are immediately reflected
2. **Integration Testing:** Validates instrumentations work together correctly
3. **Example Code:** Provides copy-paste ready code for users

### Development Dependencies

```
autopep8 ^2.3.1
flake8 7.1.1
pytest ^8.3.3
pytest-sugar 1.0.0
pytest-cov 4.1.0
pytest-html 4.1.1
```

**Sources:** [packages/sample-app/pyproject.toml:108-114]()

## Data Files

The sample app includes data files for RAG examples:

- [packages/sample-app/data/sherlock/firstchapter.txt:1-45]() - First chapter of a Sherlock Holmes story, used to demonstrate document loading and semantic search in RAG pipelines

**Sources:** [packages/sample-app/data/sherlock/firstchapter.txt:1-45]()

---

# Page: Core SDK Reference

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

# Page: Traceloop.init()

# Traceloop.init()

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



This document provides a detailed reference for the `Traceloop.init()` method, which is the primary entry point for initializing the OpenLLMetry SDK in your application. This method configures OpenTelemetry for your LLM application, setting up tracing, metrics, and instrumentations for various LLM providers, vector databases, and frameworks.

For information about decorators provided by the SDK, see [Decorators](#3.2).

## Overview

The `Traceloop.init()` method initializes the SDK, sets up instrumentation for the appropriate LLM providers and frameworks, and configures the reporting of telemetry data to your chosen observability backend.

```mermaid
flowchart TB
    subgraph "Initialization Process"
        A["Application Code"] -->|"Calls"| B["Traceloop.init()"]
        B --> C{"Check Configuration"}
        C -->|"Valid"| D["Setup TracerWrapper"]
        C -->|"Invalid"| E["Error/Early Return"]
        D --> F["Initialize Instrumentations"]
        D --> G["Set up Metrics (optional)"]
        D --> H["Set up Logging (optional)"]
        F --> I["Create Client (if Traceloop backend)"]
        F --> J["Start Fetcher (if sync enabled)"]
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-197]()

## Basic Usage

To initialize OpenLLMetry in your application, you need to import the SDK and call the `init()` method:

```python
from traceloop.sdk import Traceloop

Traceloop.init()
```

For most production scenarios, you'll want to provide at least an application name and API endpoint:

```python
Traceloop.init(
    app_name="my-llm-application",
    api_endpoint="https://api.traceloop.com",
    api_key="your-api-key"
)
```

Sources: [packages/sample-app/sample_app/methods_decorated_app.py:10](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-69]()

## Configuration Parameters

The `Traceloop.init()` method accepts numerous parameters to customize its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `app_name` | str | `sys.argv[0]` | Name of your application |
| `api_endpoint` | str | `"https://api.traceloop.com"` | Endpoint to send telemetry data |
| `api_key` | str | `None` | API key for authentication |
| `enabled` | bool | `True` | Whether to enable the SDK |
| `headers` | Dict[str, str] | `{}` | Custom headers for API requests |
| `disable_batch` | bool | `False` | Whether to disable batch processing of spans |
| `telemetry_enabled` | bool | `True` | Whether to enable anonymous telemetry |
| `exporter` | SpanExporter | `None` | Custom span exporter |
| `metrics_exporter` | MetricExporter | `None` | Custom metrics exporter |
| `processor` | SpanProcessor | `None` | Custom span processor |
| `propagator` | TextMapPropagator | `None` | Custom propagator for distributed tracing |
| `traceloop_sync_enabled` | bool | `False` | Whether to enable syncing with Traceloop's prompt registry |
| `should_enrich_metrics` | bool | `True` | Whether to enhance metrics with additional information |
| `resource_attributes` | dict | `{}` | Additional resource attributes to include in telemetry |
| `instruments` | Set[Instruments] | All instruments | Set of instruments to enable |
| `block_instruments` | Set[Instruments] | `None` | Set of instruments to block |
| `image_uploader` | ImageUploader | Default uploader | Custom image uploader for handling image content |

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-69]()

## Initialization Process

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Init as "Traceloop.init()"
    participant TW as "TracerWrapper"
    participant MW as "MetricsWrapper"
    participant F as "Fetcher"
    participant Instr as "Instrumentations"
    participant OTel as "OpenTelemetry"
    participant Backend as "Observability Backend"
    
    App->>Init: Call with configuration
    Init->>Init: Process environment variables
    Init->>Init: Validate configuration
    Init->>TW: Configure static parameters
    Init->>TW: Initialize with settings
    TW->>OTel: Set up tracer provider
    TW->>OTel: Configure span exporter
    TW->>Instr: Initialize instrumentation modules
    Init->>MW: Initialize metrics (if enabled)
    MW->>OTel: Set up metrics
    Init->>F: Start fetcher (if sync enabled)
    F-->>Backend: Sync prompts and configurations
    Init-->>App: Return client (if applicable)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-197](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:56-157]()

## Instrumentation Configuration

A key feature of `Traceloop.init()` is the automatic instrumentation of various LLM providers, frameworks, and vector databases. By default, all available instrumentations are enabled if their corresponding packages are installed.

### Specifying Instruments

You can specify which instrumentations to use with the `instruments` parameter:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.instruments import Instruments

Traceloop.init(
    app_name="my-app",
    api_key="your-api-key",
    instruments={Instruments.OPENAI, Instruments.LANGCHAIN}
)
```

### Available Instruments

```mermaid
graph LR
    subgraph "Traceloop.init() Instrumentations"
        Init["Traceloop.init()"]
        
        subgraph "LLM Provider Instruments"
            LLM_PROVIDERS["LLM Provider Instrumentations"]
            OPENAI["Instruments.OPENAI"]
            ANTHROPIC["Instruments.ANTHROPIC"]
            BEDROCK["Instruments.BEDROCK"]
            COHERE["Instruments.COHERE"]
            MISTRAL["Instruments.MISTRAL"]
            OLLAMA["Instruments.OLLAMA"]
            VERTEXAI["Instruments.VERTEXAI"]
            GOOGLE_GENERATIVEAI["Instruments.GOOGLE_GENERATIVEAI"]
            WATSONX["Instruments.WATSONX"]
            GROQ["Instruments.GROQ"]
            ALEPHALPHA["Instruments.ALEPHALPHA"]
            TOGETHER["Instruments.TOGETHER"]
            REPLICATE["Instruments.REPLICATE"]
            SAGEMAKER["Instruments.SAGEMAKER"]
        end
        
        subgraph "Vector DB Instruments"
            VECTOR_DBS["Vector DB Instrumentations"]
            PINECONE["Instruments.PINECONE"]
            CHROMA["Instruments.CHROMA"]
            QDRANT["Instruments.QDRANT"]
            WEAVIATE["Instruments.WEAVIATE"]
            MILVUS["Instruments.MILVUS"]
            MARQO["Instruments.MARQO"]
            LANCEDB["Instruments.LANCEDB"]
        end
        
        subgraph "Framework Instruments"
            FRAMEWORKS["Framework Instrumentations"]
            LANGCHAIN["Instruments.LANGCHAIN"]
            LLAMA_INDEX["Instruments.LLAMA_INDEX"]
            HAYSTACK["Instruments.HAYSTACK"]
            CREW["Instruments.CREW"]
        end
        
        subgraph "General Instruments"
            GENERAL["General Instrumentations"]
            REQUESTS["Instruments.REQUESTS"]
            URLLIB3["Instruments.URLLIB3"]
            PYMYSQL["Instruments.PYMYSQL"]
            REDIS["Instruments.REDIS"]
            TRANSFORMERS["Instruments.TRANSFORMERS"]
        end
        
        Init --> LLM_PROVIDERS
        Init --> VECTOR_DBS
        Init --> FRAMEWORKS
        Init --> GENERAL
        
        LLM_PROVIDERS --> OPENAI & ANTHROPIC & BEDROCK & COHERE & MISTRAL & OLLAMA & VERTEXAI & GOOGLE_GENERATIVEAI & WATSONX & GROQ & ALEPHALPHA & TOGETHER & REPLICATE & SAGEMAKER
        VECTOR_DBS --> PINECONE & CHROMA & QDRANT & WEAVIATE & MILVUS & MARQO & LANCEDB
        FRAMEWORKS --> LANGCHAIN & LLAMA_INDEX & HAYSTACK & CREW
        GENERAL --> REQUESTS & URLLIB3 & PYMYSQL & REDIS & TRANSFORMERS
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:349-473]()

## Exporter Configuration

OpenLLMetry supports sending telemetry data to various observability backends. By default, if you provide an API key, it will send data to Traceloop's backend.

### Custom Exporter Configuration

You can configure a custom exporter:

```python
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from traceloop.sdk import Traceloop

exporter = OTLPSpanExporter(
    endpoint="your-otel-collector-endpoint",
    headers={"your-custom-header": "value"}
)

Traceloop.init(exporter=exporter)
```

### Supported Backends

OpenLLMetry supports sending telemetry data to various observability backends, including:

- Traceloop
- OpenTelemetry Collector
- Datadog
- Honeycomb
- New Relic
- Dynatrace
- Google Cloud Operations
- Azure Application Insights
- And many others listed in the [README.md]()

Sources: [README.md:87-111]()

## Internal Architecture

When `Traceloop.init()` is called, it initializes several key components:

```mermaid
graph TD
    subgraph "Traceloop SDK Components"
        Init["Traceloop.init()"] --> TracerWrapper["TracerWrapper"]
        Init --> MetricsWrapper["MetricsWrapper"]
        Init --> LoggerWrapper["LoggerWrapper"]
        Init --> Fetcher["Fetcher (if sync enabled)"]
        Init --> Client["Client (if Traceloop backend)"]
        
        TracerWrapper --> OTelAPI["OpenTelemetry API"]
        TracerWrapper --> Instrumentors["Instrumentors"]
        
        Instrumentors --> LLMInstr["LLM Provider Instrumentors"]
        Instrumentors --> VectorDBInstr["Vector DB Instrumentors"]
        Instrumentors --> FrameworkInstr["Framework Instrumentors"]
        
        OTelAPI --> Exporters["OTel Exporters"]
        
        Fetcher --> PromptRegistry["PromptRegistry"]
        Fetcher --> ContentAllowList["ContentAllowList"]
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:36-222](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:57-262]()

## Content Tracing Controls

By default, OpenLLMetry traces content (prompts and responses) from LLM interactions. You can control this behavior:

1. Disable content tracing globally:
   ```python
   Traceloop.init(
       # ... other parameters
       # Controlled via environment variables TRACELOOP_TRACE_CONTENT=FALSE
   )
   ```

2. Allow specific content to be traced using the allow list mechanism (configured via the Traceloop API).

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:170-174]()

## Fetcher for Configuration Synchronization

When `traceloop_sync_enabled` is set to `True`, a background thread is started to fetch and synchronize:

1. Prompt templates from the Traceloop Registry
2. Content tracing allow list configurations

```mermaid
sequenceDiagram
    participant Init as "Traceloop.init()"
    participant F as "Fetcher"
    participant PR as "PromptRegistry"
    participant CAL as "ContentAllowList"
    participant API as "Traceloop API"
    
    Init->>F: Create with API credentials
    Init->>F: Call run()
    F->>API: Fetch prompts
    API-->>F: Return prompt templates
    F->>PR: Load prompts
    F->>API: Fetch content allow list
    API-->>F: Return allow list configuration
    F->>CAL: Load allow list config
    F->>F: Start polling thread
    loop Every POLLING_INTERVAL seconds
        F->>API: Fetch updates
        API-->>F: Return updates
        F->>PR: Update prompts
        F->>CAL: Update allow list
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/fetcher.py:27-165]()

## Telemetry

The SDK includes an anonymous telemetry system that helps the maintainers identify issues with instrumentations. This is enabled by default but can be disabled:

```python
Traceloop.init(telemetry_enabled=False)
```

You can also disable telemetry by setting the `TRACELOOP_TELEMETRY` environment variable to `FALSE`.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:79-84](), [README.md:151-162]()

## Common Issues and Troubleshooting

### Missing API Key

If you're using Traceloop's backend without specifying an API key, you'll see an error message:

```
Error: Missing Traceloop API key, go to https://app.traceloop.com/settings/api-keys to create one
Set the TRACELOOP_API_KEY environment variable to the key
```

### No Valid Instruments

If the SDK can't find any valid instruments to initialize, you'll see a warning:

```
Warning: No valid instruments set. Remove 'instrument' argument to use all instruments, or set a valid instrument.
```

This usually happens if none of the packages you've specified in the `instruments` parameter are installed.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:110-117](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:141-145](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:466-472]()

## Return Value

The `Traceloop.init()` method returns a `Client` instance when configured to use Traceloop's backend. This client can be used to interact with Traceloop's API:

```python
client = Traceloop.init(
    app_name="my-app",
    api_key="your-api-key"
)

# Later in the code:
client.user_feedback.create(...)
```

Alternatively, you can get the client later with:

```python
from traceloop.sdk import Traceloop

# ...

client = Traceloop.get()
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:194-222](), [packages/sample-app/sample_app/methods_decorated_app.py:72-77]()

## Environment Variables

The behavior of `Traceloop.init()` can be influenced by several environment variables:

| Environment Variable | Description |
|----------------------|-------------|
| `TRACELOOP_BASE_URL` | Override the API endpoint |
| `TRACELOOP_API_KEY` | Set the API key |
| `TRACELOOP_HEADERS` | Set custom headers for API requests |
| `TRACELOOP_TELEMETRY` | Enable/disable telemetry (`TRUE`/`FALSE`) |
| `TRACELOOP_TRACE_CONTENT` | Enable/disable content tracing (`TRUE`/`FALSE`) |
| `TRACELOOP_METRICS_ENDPOINT` | Override metrics endpoint |
| `TRACELOOP_METRICS_HEADERS` | Set custom headers for metrics |
| `TRACELOOP_LOGGING_ENDPOINT` | Override logging endpoint |
| `TRACELOOP_LOGGING_HEADERS` | Set custom headers for logging |
| `TRACELOOP_SUPPRESS_WARNINGS` | Suppress initialization warnings |

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:86-107]()

---

# Page: Instrumentation System

# Instrumentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



## Purpose and Scope

This document describes the instrumentation system in the Traceloop SDK, which manages the activation and configuration of 40+ OpenTelemetry instrumentations for AI/ML libraries. It covers the `Instruments` enum, selective instrumentation controls, the plugin registration system, and how instrumentations are dynamically loaded and activated at runtime.

For information about the main initialization function that uses this system, see [Traceloop.init()](#3.1). For details about individual instrumentation packages (OpenAI, LangChain, etc.), see sections [4](#4), [5](#5), and [6](#6).

**Sources:** [packages/traceloop-sdk/traceloop/sdk/instruments.py](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597]()

---

## The Instruments Enum

The `Instruments` enum defines all available instrumentations that can be selectively enabled or disabled. Each enum value corresponds to a specific instrumentation package.

```python
class Instruments(Enum):
    AGNO = "agno"
    ALEPHALPHA = "alephalpha"
    ANTHROPIC = "anthropic"
    BEDROCK = "bedrock"
    CHROMA = "chroma"
    COHERE = "cohere"
    CREWAI = "crewai"
    GOOGLE_GENERATIVEAI = "google_generativeai"
    GROQ = "groq"
    HAYSTACK = "haystack"
    LANCEDB = "lancedb"
    LANGCHAIN = "langchain"
    LLAMA_INDEX = "llama_index"
    MARQO = "marqo"
    MCP = "mcp"
    MILVUS = "milvus"
    MISTRAL = "mistral"
    OLLAMA = "ollama"
    OPENAI = "openai"
    OPENAI_AGENTS = "openai_agents"
    PINECONE = "pinecone"
    PYMYSQL = "pymysql"
    QDRANT = "qdrant"
    REDIS = "redis"
    REPLICATE = "replicate"
    REQUESTS = "requests"
    SAGEMAKER = "sagemaker"
    TOGETHER = "together"
    TRANSFORMERS = "transformers"
    URLLIB3 = "urllib3"
    VERTEXAI = "vertexai"
    WATSONX = "watsonx"
    WEAVIATE = "weaviate"
    WRITER = "writer"
```

The enum is located in [packages/traceloop-sdk/traceloop/sdk/instruments.py:1-40]() and is used to provide type-safe references to instrumentations.

### Instrumentation Categories

The instrumentations can be categorized by their target technology:

| Category | Instruments | Description |
|----------|-------------|-------------|
| **LLM Providers** | `OPENAI`, `ANTHROPIC`, `COHERE`, `BEDROCK`, `VERTEXAI`, `GOOGLE_GENERATIVEAI`, `MISTRAL`, `OLLAMA`, `GROQ`, `REPLICATE`, `SAGEMAKER`, `WATSONX`, `WRITER`, `ALEPHALPHA`, `TOGETHER` | Direct instrumentation of LLM API clients |
| **Frameworks** | `LANGCHAIN`, `LLAMA_INDEX`, `HAYSTACK`, `CREWAI`, `AGNO`, `OPENAI_AGENTS`, `MCP` | AI orchestration and agent frameworks |
| **Vector DBs** | `PINECONE`, `CHROMA`, `QDRANT`, `WEAVIATE`, `MILVUS`, `LANCEDB`, `MARQO` | Vector database clients |
| **ML Infrastructure** | `TRANSFORMERS` | Model inference libraries |
| **Standard Libraries** | `REQUESTS`, `URLLIB3`, `REDIS`, `PYMYSQL` | General-purpose libraries commonly used in AI applications |

**Sources:** [packages/traceloop-sdk/traceloop/sdk/instruments.py:1-40]()

---

## Instrumentation Activation Flow

The instrumentation system is activated during `Traceloop.init()` through a multi-step process:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Init as "Traceloop.init()"
    participant TW as "TracerWrapper.__new__()"
    participant InitInst as "init_instrumentations()"
    participant InitFn as "init_*_instrumentor()"
    participant Check as "is_package_installed()"
    participant Inst as "XXXInstrumentor"
    participant Lib as "Target Library"
    
    App->>Init: "Traceloop.init(instruments=...)"
    Init->>TW: "TracerWrapper(instruments=...)"
    TW->>InitInst: "init_instrumentations(instruments, block_instruments)"
    
    loop "For each instrument in set"
        InitInst->>InitFn: "init_openai_instrumentor()"
        InitFn->>Check: "is_package_installed('openai')"
        
        alt "Package installed"
            Check-->>InitFn: "True"
            InitFn->>Inst: "OpenAIInstrumentor()"
            InitFn->>Inst: "instrumentor.is_instrumented_by_opentelemetry"
            
            alt "Not already instrumented"
                InitFn->>Inst: "instrumentor.instrument()"
                Inst->>Lib: "Patch/wrap library methods"
                Lib-->>Inst: "Methods patched"
                Inst-->>InitFn: "Instrumentation active"
                InitFn-->>InitInst: "True (success)"
            else "Already instrumented"
                InitFn-->>InitInst: "True (success)"
            end
        else "Package not installed"
            Check-->>InitFn: "False"
            InitFn-->>InitInst: "False (skipped)"
        end
    end
    
    InitInst-->>TW: "instrument_set boolean"
    TW-->>Init: "TracerWrapper instance"
    Init-->>App: "Client or None"
```

### Key Components

The activation flow involves several key components:

**`TracerWrapper.__new__()`** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:72-167]()
- Singleton pattern ensures single initialization
- Calls `init_instrumentations()` after setting up tracer provider

**`init_instrumentations()`** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597]()
- Processes `instruments` and `block_instruments` parameters
- Iterates through each instrument in the resulting set
- Calls specific initialization functions for each instrument type
- Returns boolean indicating if at least one instrument was successfully activated

**Individual `init_*_instrumentor()` functions** (e.g., [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619]())
- Check if target package is installed using `is_package_installed()`
- Import instrumentor class from instrumentation package
- Create instrumentor instance with configuration parameters
- Check `is_instrumented_by_opentelemetry` flag to avoid double-instrumentation
- Call `.instrument()` to activate patching
- Return `True` on success, `False` on failure

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:72-167](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619]()

---

## Selective Instrumentation

The SDK supports fine-grained control over which instrumentations are activated through the `instruments` and `block_instruments` parameters of `Traceloop.init()`.

### Default Behavior

By default, all instrumentations are attempted:

```python
# Default: Try to activate all instrumentations
Traceloop.init(app_name="my_app")
```

The code at [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:464-466]() implements this:

```python
# explicitly test for None since empty set is a False value
instruments = instruments if instruments is not None else set(Instruments)
```

When `instruments` is `None` (the default), it's replaced with `set(Instruments)`, which creates a set containing all enum values.

### Selective Activation

You can activate only specific instrumentations:

```python
from traceloop.sdk.instruments import Instruments

# Only instrument OpenAI and LangChain
Traceloop.init(
    app_name="my_app",
    instruments={Instruments.OPENAI, Instruments.LANGCHAIN}
)
```

### Blocking Specific Instrumentations

You can activate all instrumentations except specific ones:

```python
from traceloop.sdk.instruments import Instruments

# Activate all except requests/urllib3
Traceloop.init(
    app_name="my_app",
    block_instruments={Instruments.REQUESTS, Instruments.URLLIB3}
)
```

The blocking logic at [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:468-469]():

```python
# Remove any instruments that were explicitly blocked
instruments = instruments - block_instruments
```

### Combining Both Parameters

You can combine both for precise control:

```python
# Start with specific set, then block some
Traceloop.init(
    app_name="my_app",
    instruments={Instruments.OPENAI, Instruments.ANTHROPIC, Instruments.LANGCHAIN},
    block_instruments={Instruments.LANGCHAIN}  # Only OpenAI and Anthropic will activate
)
```

### Silent Skipping

If a package is not installed, its instrumentation is silently skipped. The code at [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:604-619]() shows this pattern:

```python
def init_openai_instrumentor(...):
    try:
        if is_package_installed("openai"):
            from opentelemetry.instrumentation.openai import OpenAIInstrumentor
            instrumentor = OpenAIInstrumentor(...)
            if not instrumentor.is_instrumented_by_opentelemetry:
                instrumentor.instrument()
            return True
    except Exception as e:
        logging.error(f"Error initializing OpenAI instrumentor: {e}")
    return False
```

This ensures the application doesn't crash if an instrumentation's target library is missing.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:49-148](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619]()

---

## Plugin Registration System

Each instrumentation package registers itself as a plugin using Python's entry point mechanism, enabling auto-discovery by OpenTelemetry's instrumentation tools.

### Entry Point Registration

Instrumentation packages declare their entry points in `pyproject.toml`:

**Example: OpenAI Instrumentation** [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54]()
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
openai = "opentelemetry.instrumentation.openai:OpenAIInstrumentor"
```

**Example: LangChain Instrumentation** [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71]()
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
langchain = "opentelemetry.instrumentation.langchain:LangchainInstrumentor"
```

**Example: Anthropic Instrumentation** [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55]()
```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
anthropic = "opentelemetry.instrumentation.anthropic:AnthropicInstrumentor"
```

### Entry Point Structure

```mermaid
graph TB
    subgraph "opentelemetry_instrumentor Entry Point Group"
        EP1["openai<br/>→ opentelemetry.instrumentation.openai:OpenAIInstrumentor"]
        EP2["anthropic<br/>→ opentelemetry.instrumentation.anthropic:AnthropicInstrumentor"]
        EP3["langchain<br/>→ opentelemetry.instrumentation.langchain:LangchainInstrumentor"]
        EP4["pinecone_client<br/>→ opentelemetry.instrumentation.pinecone:PineconeInstrumentor"]
        EP5["chromadb<br/>→ opentelemetry.instrumentation.chromadb:ChromaInstrumentor"]
        EPMore["... 35 more entries ..."]
    end
    
    subgraph "Discovery Methods"
        CLI["opentelemetry-instrument CLI<br/>(automatic discovery)"]
        Manual["Direct import<br/>(manual usage)"]
        SDK["Traceloop SDK<br/>(orchestrated activation)"]
    end
    
    subgraph "Instrumentor Classes"
        OAI["OpenAIInstrumentor"]
        ANT["AnthropicInstrumentor"]
        LC["LangchainInstrumentor"]
        PC["PineconeInstrumentor"]
    end
    
    CLI-->EP1
    CLI-->EP2
    CLI-->EP3
    
    EP1-->OAI
    EP2-->ANT
    EP3-->LC
    EP4-->PC
    
    Manual-->OAI
    SDK-->OAI
    SDK-->ANT
    SDK-->LC
```

### Three Activation Methods

**1. Automatic via CLI** (uses entry points for discovery)
```bash
opentelemetry-instrument --service-name my-app python app.py
```
The OpenTelemetry CLI discovers all registered instrumentors and activates them automatically.

**2. Manual Activation** (direct import)
```python
from opentelemetry.instrumentation.openai import OpenAIInstrumentor

OpenAIInstrumentor().instrument()
```

**3. Via Traceloop SDK** (orchestrated)
```python
from traceloop.sdk import Traceloop

Traceloop.init(app_name="my_app")  # Activates all instrumentations
```

The SDK method is implemented in [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597](), which directly imports and activates instrumentors without relying on entry point discovery.

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55](), [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:55-56]()

---

## Individual Instrumentor Initialization

Each instrumentation type has a dedicated initialization function that follows a consistent pattern.

### Initialization Pattern

```mermaid
flowchart TD
    Start["init_*_instrumentor() called"]
    
    Check["is_package_installed(package_name)"]
    
    Import["Import instrumentor class:<br/>from opentelemetry.instrumentation.X<br/>import XXXInstrumentor"]
    
    Create["Create instrumentor instance:<br/>instrumentor = XXXInstrumentor(config...)"]
    
    CheckFlag["Check: instrumentor.is_instrumented_by_opentelemetry"]
    
    Instrument["Call: instrumentor.instrument()"]
    
    Patch["Patch/wrap target library methods"]
    
    Success["Return True"]
    
    Skip["Return False"]
    
    Start-->Check
    Check-->|"False"| Skip
    Check-->|"True"| Import
    Import-->Create
    Create-->CheckFlag
    CheckFlag-->|"Already instrumented"| Success
    CheckFlag-->|"Not instrumented"| Instrument
    Instrument-->Patch
    Patch-->Success
```

### Example: OpenAI Instrumentor

The OpenAI instrumentor initialization at [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619]():

```python
def init_openai_instrumentor(
    should_enrich_metrics: bool,
    base64_image_uploader: Callable[[str, str, str, str], str],
):
    try:
        if is_package_installed("openai"):
            from opentelemetry.instrumentation.openai import OpenAIInstrumentor

            instrumentor = OpenAIInstrumentor(
                enrich_assistant=should_enrich_metrics,
                get_common_metrics_attributes=metrics_common_attributes,
                upload_base64_image=base64_image_uploader,
            )
            if not instrumentor.is_instrumented_by_opentelemetry:
                instrumentor.instrument()
            return True

    except Exception as e:
        logging.error(f"Error initializing OpenAI instrumentor: {e}")
    return False
```

### Configuration Parameters

Different instrumentors accept different configuration parameters:

| Instrumentor | Configuration Parameters | Purpose |
|--------------|-------------------------|---------|
| `OpenAIInstrumentor` | `enrich_assistant`, `get_common_metrics_attributes`, `upload_base64_image` | Control metrics enrichment and image handling |
| `AnthropicInstrumentor` | `enrich_token_usage`, `get_common_metrics_attributes`, `upload_base64_image` | Control token usage metrics and images |
| `BedrockInstrumentor` | `enrich_token_usage` | Control token usage metrics |
| `LangchainInstrumentor` | None | No special configuration |
| `PineconeInstrumentor` | None | No special configuration |

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:622-640](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:880-890]()

---

## Runtime Checks and Behavior

The instrumentation system includes several runtime checks to ensure safe and correct operation.

### Package Installation Check

The `is_package_installed()` function verifies that a target library is present before attempting instrumentation. This check is performed in every `init_*_instrumentor()` function:

```python
if is_package_installed("openai"):
    # Safe to import and instrument
```

If the package is not installed, the function returns `False` and the instrumentation is silently skipped.

### Double-Instrumentation Prevention

Each instrumentor implements the `is_instrumented_by_opentelemetry` property to prevent double-instrumentation:

```python
if not instrumentor.is_instrumented_by_opentelemetry:
    instrumentor.instrument()
```

This check ensures that if an instrumentation is already active (e.g., from a previous `Traceloop.init()` call or manual activation), it won't be re-applied.

### Error Handling

All initialization functions wrap their logic in try-except blocks:

```python
try:
    if is_package_installed("openai"):
        # ... initialization logic ...
        return True
except Exception as e:
    logging.error(f"Error initializing OpenAI instrumentor: {e}")
return False
```

This ensures that if one instrumentation fails, others can still be activated.

### Activation Success Tracking

The `init_instrumentations()` function tracks whether at least one instrumentation was successfully activated:

```python
instrument_set = False
for instrument in instruments:
    if instrument == Instruments.OPENAI:
        if init_openai_instrumentor(...):
            instrument_set = True
    # ... more instruments ...

if not instrument_set:
    print(Fore.RED + "Warning: No valid instruments set. ...")
```

If no instrumentations activate successfully, a warning is printed at [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:588-595]().

### Invalid Instrument Handling

If an invalid instrument is specified (not in the `Instruments` enum), a warning is printed:

```python
else:
    print(Fore.RED + f"Warning: {instrument} instrumentation does not exist.")
    print(
        "Usage:\n"
        "from traceloop.sdk.instruments import Instruments\n"
        "Traceloop.init(app_name='...', instruments=set([Instruments.OPENAI]))"
    )
```

This is shown at [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:579-586]().

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:458-597](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-619]()

---

## Complete Instrumentation Mapping

The following table maps each `Instruments` enum value to its initialization function, package check, and entry point:

| Enum Value | Init Function | Package Check | Entry Point Key |
|------------|---------------|---------------|-----------------|
| `OPENAI` | `init_openai_instrumentor()` | `is_package_installed("openai")` | `openai` |
| `ANTHROPIC` | `init_anthropic_instrumentor()` | `is_package_installed("anthropic")` | `anthropic` |
| `LANGCHAIN` | `init_langchain_instrumentor()` | `is_package_installed("langchain")` or `is_package_installed("langgraph")` | `langchain` |
| `PINECONE` | `init_pinecone_instrumentor()` | `is_package_installed("pinecone")` | `pinecone_client` |
| `BEDROCK` | `init_bedrock_instrumentor()` | `is_package_installed("boto3")` | N/A |
| `CHROMA` | `init_chroma_instrumentor()` | `is_package_installed("chromadb")` | `chromadb` |
| `COHERE` | `init_cohere_instrumentor()` | `is_package_installed("cohere")` | `cohere` |
| `QDRANT` | `init_qdrant_instrumentor()` | `is_package_installed("qdrant_client")` or `is_package_installed("qdrant-client")` | N/A |
| `VERTEXAI` | `init_vertexai_instrumentor()` | `is_package_installed("google-cloud-aiplatform")` | `google_cloud_aiplatform` |
| `GOOGLE_GENERATIVEAI` | `init_google_generativeai_instrumentor()` | `is_package_installed("google-generativeai")` or `is_package_installed("google-genai")` | N/A |
| `HAYSTACK` | `init_haystack_instrumentor()` | `is_package_installed("haystack")` | `haystack-ai` |
| `LLAMA_INDEX` | `init_llama_index_instrumentor()` | `is_package_installed("llama-index")` or `is_package_installed("llama_index")` | N/A |
| `TRANSFORMERS` | `init_transformers_instrumentor()` | `is_package_installed("transformers")` | N/A |
| `WEAVIATE` | `init_weaviate_instrumentor()` | `is_package_installed("weaviate")` | `weaviate_client` |
| `REPLICATE` | `init_replicate_instrumentor()` | `is_package_installed("replicate")` | N/A |

*Note: N/A indicates the entry point registration was not found in the provided files, though it may exist in the actual package.*

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-967](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:70-71](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:54-55]()

---

## Integration with TracerWrapper

The instrumentation system is tightly integrated with the `TracerWrapper` singleton, which manages the overall tracing infrastructure:

```mermaid
graph TB
    subgraph "Traceloop.init() Call Stack"
        Init["Traceloop.init(instruments=...)"]
        SetStatic["TracerWrapper.set_static_params()"]
        NewWrapper["TracerWrapper.__new__()"]
        InitTracer["init_tracer_provider()"]
        AddProcessor["add_span_processor()"]
        ThreadInst["ThreadingInstrumentor().instrument()"]
        InitInsts["init_instrumentations(instruments, block_instruments)"]
    end
    
    subgraph "Instrumentation Activation"
        InitFn1["init_openai_instrumentor()"]
        InitFn2["init_anthropic_instrumentor()"]
        InitFn3["init_langchain_instrumentor()"]
        InitFnN["... 37 more init_*_instrumentor() ..."]
    end
    
    subgraph "Result"
        Patched["40+ libraries patched and ready<br/>to emit telemetry"]
    end
    
    Init-->SetStatic
    SetStatic-->NewWrapper
    NewWrapper-->InitTracer
    InitTracer-->AddProcessor
    AddProcessor-->ThreadInst
    ThreadInst-->InitInsts
    
    InitInsts-->InitFn1
    InitInsts-->InitFn2
    InitInsts-->InitFn3
    InitInsts-->InitFnN
    
    InitFn1-->Patched
    InitFn2-->Patched
    InitFn3-->Patched
    InitFnN-->Patched
```

The key integration points:

1. **Static Configuration**: [packages/traceloop-sdk/traceloop/sdk/__init__.py:134-136]() - `TracerWrapper.set_static_params()` stores configuration that instrumentations may need
2. **Tracer Provider Setup**: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:92-94]() - Tracer provider is initialized before instrumentations
3. **Threading Instrumentation**: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:153]() - `ThreadingInstrumentor` is always activated to ensure context propagation
4. **Instrumentation Activation**: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:155-160]() - All instrumentations are activated after the tracer provider is ready

This sequencing ensures that instrumentations have a properly configured OpenTelemetry environment when they activate.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:49-148](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:72-167]()

---

# Page: Decorators

# Decorators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



Decorators in OpenLLMetry provide a way to mark and trace different components of your LLM application, enabling automatic instrumentation and telemetry collection. This page documents the core set of decorators available in the SDK and how to use them to instrument your code.

For information about initializing the SDK, see [Traceloop.init()](#3.1).

## Overview of Decorators

OpenLLMetry provides four primary decorators that allow you to organize and trace different logical components of your LLM applications:

| Decorator | Purpose | Span Kind |
|-----------|---------|-----------|
| `@workflow` | Traces high-level workflows in your application | `workflow` |
| `@task` | Traces individual tasks within workflows | `task` |
| `@agent` | Traces agent operations (specialized workflow) | `agent` |
| `@tool` | Traces tool operations (specialized task) | `tool` |

These decorators create OpenTelemetry spans that capture the execution flow, inputs, outputs, and any errors in your code, enabling comprehensive monitoring and debugging of your LLM applications.

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/__init__.py:12-69]()

## Decorator Architecture

```mermaid
graph TD
    subgraph "User Application"
        UserCode["Application Code"]
    end

    subgraph "OpenLLMetry Decorators"
        Workflow["@workflow"]
        Task["@task"]
        Agent["@agent"]
        Tool["@tool"]
        EntityMethod["entity_method()"]
        EntityClass["entity_class()"]
    end

    subgraph "OpenTelemetry Implementation"
        Spans["OpenTelemetry Spans"]
        Context["Context Management"]
        SpanAttrs["Span Attributes"]
    end

    UserCode -->|"Uses"| Workflow & Task & Agent & Tool
    Workflow & Task & Agent & Tool -->|"Call"| EntityMethod
    Workflow & Task & Agent & Tool -->|"For class methods"| EntityClass
    EntityMethod & EntityClass -->|"Create"| Spans
    EntityMethod & EntityClass -->|"Manage"| Context
    EntityMethod & EntityClass -->|"Set"| SpanAttrs
```

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/__init__.py:12-69](), [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:181-272]()

## Basic Usage

### Function Decorators

```python
from traceloop.sdk.decorators import workflow, task

@task(name="data_processor", version=1)
def process_data(data):
    # Process data
    return processed_data

@workflow(name="main_workflow", version=1)
def run_workflow(input_data):
    return process_data(input_data)
```

### Parameters for All Decorators

All decorators accept the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `name` | `Optional[str]` | Custom name for the entity | Function name |
| `version` | `Optional[int]` | Version of the entity | None |
| `method_name` | `Optional[str]` | Used when decorating class methods | None |

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/__init__.py:12-69]()

## Synchronous and Asynchronous Support

OpenLLMetry decorators automatically handle both synchronous and asynchronous functions, including generator functions used for streaming responses. The same decorator can be used for both types of functions.

### Asynchronous Function Example

```python
@task(name="async_processor")
async def process_data_async(data):
    # Process data asynchronously
    return processed_data

@workflow(name="async_workflow") 
async def run_async_workflow(input_data):
    return await process_data_async(input_data)
```

### Generator Function Example (Streaming)

```python
@task(name="streaming_task")
def streaming_task():
    for i in range(5):
        yield i

@workflow(name="streaming_workflow")
def streaming_workflow():
    for item in streaming_task():
        # Process each item
        pass
```

The decorators ensure that spans are properly created, managed, and ended for these different function types.

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:111-249](), [packages/traceloop-sdk/tests/test_workflows.py:115-157]()

## Function Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Dec as "Decorator"
    participant OTel as "OpenTelemetry SDK"
    participant Exp as "Telemetry Exporter"

    App->>Dec: Call decorated function
    Note over Dec: Verify SDK initialized
    Dec->>OTel: Start span
    Dec->>OTel: Set span attributes (entity name, version)
    Dec->>OTel: Record function inputs as JSON
    Dec->>App: Execute original function
    
    alt Function succeeds
        App-->>Dec: Return result
        Dec->>OTel: Record function outputs as JSON
    else Function raises exception
        App--xDec: Throw exception
        Dec->>OTel: Set span status to ERROR
        Dec->>OTel: Record exception details
    end
    
    Dec->>OTel: End span
    OTel->>Exp: Export span data
    
    alt Success case
        Dec-->>App: Return original result
    else Error case
        Dec-->>App: Re-throw exception
    end
```

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:181-249]()

## Nested Decorators

Decorators can be nested to create a hierarchy of spans, which helps visualize the execution flow of your application:

```python
@workflow(name="parent_workflow")
def parent_workflow():
    return outer_task()

@task(name="outer_task")
def outer_task():
    return inner_task()

@task(name="inner_task")
def inner_task():
    return "result"
```

When nested, the spans form a parent-child relationship, with tasks being children of their parent workflows or tasks. This enables tracing the full execution path of complex operations.

```mermaid
graph TD
    subgraph "Trace Hierarchy"
        W["parent_workflow.workflow"]
        T1["outer_task.task"]
        T2["inner_task.task"]
    end

    W -->|"parent of"| T1
    T1 -->|"parent of"| T2

    subgraph "OpenLLMetry Entity Path"
        EP1["outer_task (ENTITY_PATH)"]
        EP2["outer_task.inner_task (ENTITY_PATH)"]
    end

    T1 -.->|"has"| EP1
    T2 -.->|"has"| EP2
```

When tasks are nested, OpenLLMetry tracks their relationship using the `TRACELOOP_ENTITY_PATH` attribute, which helps create a hierarchical view of your application's execution.

Sources: [packages/traceloop-sdk/tests/test_nested_tasks.py:1-47]()

## Class Method Decorators

You can also apply decorators to class methods:

```python
from traceloop.sdk.decorators import workflow, task

class DataProcessor:
    @task(name="processor_task", method_name="process")
    def process(self, data):
        # Process data
        return processed_data

class WorkflowManager:
    @workflow(name="manager_workflow", method_name="run")
    def run(self, input_data):
        processor = DataProcessor()
        return processor.process(input_data)
```

Alternatively, you can use the decorator to wrap an entire class:

```python
@task(name="processor_task", method_name="process")
class DataProcessor:
    def process(self, data):
        # Process data
        return processed_data
```

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:254-272]()

## Error Handling

Decorators automatically capture and report errors while preserving the original exception flow:

```python
@task(name="error_task")
def error_task():
    raise ValueError("Task error")

@workflow(name="error_workflow")
def error_workflow():
    try:
        error_task()
    except ValueError as e:
        # Handle error
```

When an exception occurs in a decorated function:

1. The span status is set to ERROR
2. The exception details are recorded in the span
3. The exception is re-raised to maintain normal program flow

This ensures that errors are properly traced while allowing your application to handle them normally.

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:217-222](), [packages/traceloop-sdk/tests/test_workflows.py:235-422]()

## Serialization of Inputs and Outputs

The decorators automatically serialize function inputs and outputs to JSON and record them as span attributes. This includes support for:

- Basic data types (strings, numbers, booleans)
- Lists and dictionaries
- Dataclasses and other serializable objects

For unserializable objects, the serialization is skipped but the span is still created.

```python
@dataclasses.dataclass
class InputData:
    field1: str
    field2: int

@task(name="dataclass_task")
def process_dataclass(data: InputData):
    return data

# Inputs and outputs will be properly serialized
result = process_dataclass(InputData(field1="value", field2=123))
```

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:147-172](), [packages/traceloop-sdk/tests/test_workflows.py:461-496]()

## Deprecated Decorators

Previous versions of OpenLLMetry had separate decorators for asynchronous functions (`@aworkflow`, `@atask`, `@aagent`, `@atool`). These are now deprecated, as the standard decorators support both synchronous and asynchronous functions.

```python
# Deprecated - Don't use
@atask(name="async_task")
async def old_style_async_task():
    pass

# Recommended - Use for both sync and async
@task(name="async_task")
async def new_style_async_task():
    pass
```

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/__init__.py:73-149](), [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:32-69]()

## Implementation Details

The decorators are built on top of the OpenTelemetry Python SDK and follow these steps:

1. Verify that the Traceloop SDK is initialized
2. Set up a span with the appropriate name and kind
3. Capture function inputs as JSON and store them as span attributes
4. Execute the original function
5. Capture function outputs as JSON and store them as span attributes
6. Handle any errors by recording them in the span
7. End the span and clean up the context
8. Return the original result or re-throw the exception

The implementation supports different function types (sync, async, generators) and handles context propagation to maintain proper parent-child relationships between spans.

Sources: [packages/traceloop-sdk/traceloop/sdk/decorators/base.py:110-249]()

---

# Page: Association Properties

# Association Properties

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



Association Properties in OpenLLMetry enable you to attach custom metadata to traces for enhanced context and filtering capabilities. This feature allows you to associate business-specific information with your LLM operation traces, making it easier to correlate telemetry data with application-specific data like user IDs, session IDs, or any other custom attributes.

## Overview

Association Properties are key-value pairs that you can attach to the current OpenTelemetry context. These properties are automatically propagated to child spans and can be used for filtering and grouping traces in observability backends.

```mermaid
graph TD
    subgraph "User Application"
        AppCode["Application Code"]
        Workflow["@workflow Decorated Function"]
        Task["@task Decorated Function"]
    end
    
    subgraph "OpenLLMetry SDK"
        SetProps["Traceloop.set_association_properties()"]
        Context["OpenTelemetry Context"]
        SpanProc["Span Processor"]
    end
    
    subgraph "OpenTelemetry"
        Spans["Spans with Attributes"]
        Metrics["Metrics with Labels"]
    end
    
    AppCode -->|"Calls"| Workflow
    Workflow -->|"Sets"| SetProps
    SetProps -->|"Attaches to"| Context
    Context -->|"Used by"| SpanProc
    SpanProc -->|"Adds to"| Spans
    Context -->|"Used for"| Metrics
    Task -->|"Inherits from"| Context
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:264-270](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:157-168]()

## How Association Properties Work

When you set association properties using `Traceloop.set_association_properties()`, they're attached to the current OpenTelemetry context. The SDK's span processor then adds these properties as attributes to each span, using a specific naming convention: `traceloop.association_properties.<key>`.

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant TracingAPI as "Traceloop.set_association_properties()"
    participant OTelContext as "OpenTelemetry Context"
    participant SpanProcessor as "Span Processor"
    participant Span as "Current/Future Spans"
    
    UserCode->>TracingAPI: set_association_properties({"user_id": "123"})
    TracingAPI->>OTelContext: attach(set_value("association_properties", {...}))
    
    Note over OTelContext,SpanProcessor: When a new span is created
    
    SpanProcessor->>OTelContext: get_value("association_properties")
    OTelContext-->>SpanProcessor: {"user_id": "123"}
    SpanProcessor->>Span: set_attribute("traceloop.association_properties.user_id", "123")
    
    Note over UserCode,Span: Properties are available throughout the trace context
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:264-270](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:273-277]()

## Setting Association Properties

You can set association properties at any point in your application using the `Traceloop.set_association_properties()` method. Properties set this way will be applied to the current span (if it's a workflow or task) and all subsequent spans in the current context.

```python
# Set association properties at the start of a workflow
Traceloop.set_association_properties({
    "user_id": "user_12345",
    "session_id": "session_6789",
    "feature_flags": "beta_enabled"
})
```

The most common place to set these properties is at the beginning of a workflow, which ensures they're available throughout the entire trace.

Sources: [packages/sample-app/sample_app/methods_decorated_app.py:64-66]()

## Association Properties in Context Propagation

Association properties are automatically propagated to child spans within the same trace. This propagation works across asynchronous boundaries as well, thanks to OpenTelemetry's context management.

```mermaid
graph TD
    subgraph "Workflow Function"
        W["@workflow"]
        SetProps["Traceloop.set_association_properties()"]
        T1["@task 1"]
        T2["@task 2"]
    end
    
    subgraph "Internal Processing"
        SpanProc["Span Processor"]
        Context["OpenTelemetry Context"]
    end
    
    subgraph "Resulting Spans"
        WSpan["Workflow Span"]
        T1Span["Task 1 Span"]
        T2Span["Task 2 Span"]
        LLMSpan["LLM API Call Span"]
    end
    
    W -->|"Executes"| SetProps
    SetProps -->|"Updates"| Context
    Context -->|"Used by"| SpanProc
    SpanProc -->|"Attaches properties to"| WSpan
    
    W -->|"Calls"| T1
    T1 -->|"Creates"| T1Span
    SpanProc -->|"Attaches same properties to"| T1Span
    
    W -->|"Calls"| T2
    T2 -->|"Creates"| T2Span
    T2 -->|"Makes LLM call"| LLMSpan
    SpanProc -->|"Attaches same properties to"| T2Span
    SpanProc -->|"Attaches same properties to"| LLMSpan
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:157-168]()

## Usage in Metrics

Association properties are also automatically added to metrics reported by the OpenLLMetry SDK. This allows you to correlate metrics with traces and filter metrics by the same properties.

```mermaid
graph LR
    subgraph "Context"
        AssocProps["Association Properties"]
    end
    
    subgraph "Telemetry Output"
        Traces["Traces/Spans"]
        Metrics["Metrics"]
    end
    
    AssocProps -->|"Added as attributes to"| Traces
    AssocProps -->|"Added as labels to"| Metrics
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:1020-1037]()

## Example Usage

Here's an example from the sample app showing how association properties are used in a workflow:

```python
@workflow(name="pirate_joke_generator")
def joke_workflow():
    # Set association properties at the beginning of the workflow
    Traceloop.set_association_properties({
        "user_id": "user_12345", 
        "chat_id": "chat_1234"
    })
    
    # The rest of the workflow will have these properties attached
    eng_joke = create_joke()
    pirate_joke = translate_joke_to_pirate(eng_joke)
    signature = generate_signature(pirate_joke)
    
    # ...
```

Sources: [packages/sample-app/sample_app/methods_decorated_app.py:62-70]()

## Content Tracing Control

Association properties can also be used to control the content tracing behavior of the SDK. The SDK maintains an allow list for content tracing, and association properties can be used to determine whether content should be traced for a particular operation.

```mermaid
graph TD
    subgraph "Context Setup"
        SetProps["set_association_properties()"]
        Context["OpenTelemetry Context"]
    end
    
    subgraph "Span Creation"
        SpanProc["Span Processor"]
        AllowList["Content Allow List"]
        Decision["Content Tracing Decision"]
    end
    
    subgraph "Resulting Span"
        Span["Span"]
        ContentAttrs["Content Attributes\n(present or absent)"]
    end
    
    SetProps -->|"Updates"| Context
    Context -->|"Provides properties to"| SpanProc
    SpanProc -->|"Checks properties against"| AllowList
    AllowList -->|"Determines"| Decision
    Decision -->|"Controls presence of"| ContentAttrs
    SpanProc -->|"Creates"| Span
    ContentAttrs -->|"Part of"| Span
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:170-174](), [packages/traceloop-sdk/traceloop/sdk/fetcher.py:152-159]()

## Internal Implementation 

When you call `Traceloop.set_association_properties()`, it delegates to the internal `set_association_properties()` function in the tracing module, which:

1. Attaches the properties to the current OpenTelemetry context
2. If the current span is a workflow or task, it also immediately sets the properties as attributes on the current span

Then, when new spans are created, the `_span_processor_on_start` method:
1. Retrieves the association properties from the context
2. Sets them as attributes on the newly created span using the prefix `traceloop.association_properties.`

This ensures that all spans in the trace have the same association properties, even if they were set after the parent span was created.

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:199-200](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:264-270](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:157-168]()

## Common Use Cases

Association properties are commonly used for:

| Use Case | Example Properties |
|----------|-------------------|
| User context | `user_id`, `user_type`, `subscription_tier` |
| Session context | `session_id`, `conversation_id`, `chat_id` |
| Business context | `organization_id`, `project_id`, `tenant_id` |
| Technical context | `environment`, `deployment_id`, `version` |
| Feature flags | `experimental_features`, `beta_tester` |

These properties enable you to:

1. Filter traces by specific users, sessions, or other business entities
2. Group and aggregate metrics by business dimensions
3. Correlate LLM operations with your application's business logic
4. Control content tracing based on specific contexts

## Conclusion

Association Properties provide a powerful way to enrich your observability data with application-specific context. By properly using these properties, you can gain deeper insights into how your LLM applications are performing in relation to your business metrics and user activities.

---

# Page: Prompt Management

# Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



This document describes the prompt management system in the Traceloop SDK, which provides structured storage, versioning, and rendering of LLM prompts with automatic tracing integration. The system supports both managed prompts (stored in a central registry) and external prompts (defined in application code).

For information about decorators and workflow organization, see [Decorators](#3.3). For association properties that can be attached to traces, see [Association Properties](#3.4).

## Overview

The prompt management system consists of two primary approaches:

1. **Managed Prompts**: Prompts stored in a `PromptRegistry` with versioning, retrieved via `get_prompt()`
2. **External Prompts**: Ad-hoc prompts defined in code, registered via `Traceloop.set_prompt()`

Both approaches automatically integrate with OpenTelemetry tracing, attaching prompt metadata as span attributes on LLM operations.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:266-288](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:29-31]()

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Application Code"
        UserCode["User Application"]
    end
    
    subgraph "Prompt Management API"
        GetPrompt["get_prompt()<br/>User-facing function"]
        SetPrompt["Traceloop.set_prompt()<br/>External prompts"]
    end
    
    subgraph "Registry System"
        PromptRegistryClient["PromptRegistryClient<br/>Singleton"]
        PromptRegistry["PromptRegistry<br/>Storage"]
        RenderPrompt["render_prompt()"]
        RenderMessages["render_messages()"]
    end
    
    subgraph "Context Management"
        SetManagedContext["set_managed_prompt_tracing_context()"]
        SetExternalContext["set_external_prompt_tracing_context()"]
        OTelContext["OpenTelemetry Context"]
    end
    
    subgraph "Templating Engine"
        Jinja2["Jinja2 Environment"]
        TemplateVars["Template Variables<br/>Extraction & Validation"]
    end
    
    subgraph "Tracing Integration"
        SpanProcessor["default_span_processor_on_start()"]
        SpanAttrs["Span Attributes<br/>traceloop.prompt.*"]
    end
    
    subgraph "LLM Provider"
        OpenAI["openai.chat.completions.create()"]
    end
    
    UserCode --> GetPrompt
    UserCode --> SetPrompt
    
    GetPrompt --> PromptRegistryClient
    PromptRegistryClient --> RenderPrompt
    RenderPrompt --> PromptRegistry
    RenderPrompt --> RenderMessages
    RenderMessages --> Jinja2
    RenderMessages --> TemplateVars
    RenderPrompt --> SetManagedContext
    
    SetPrompt --> SetExternalContext
    
    SetManagedContext --> OTelContext
    SetExternalContext --> OTelContext
    
    OTelContext --> SpanProcessor
    SpanProcessor --> SpanAttrs
    
    GetPrompt --> OpenAI
    SpanAttrs --> OpenAI
```

**System Architecture**: The prompt management system uses a registry-based approach for managed prompts and a direct context API for external prompts. Both paths converge at OpenTelemetry context propagation.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:1-149](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:266-400]()

### Data Model

```mermaid
classDiagram
    class Prompt {
        +str key
        +List~PromptVersion~ versions
        +Target target
    }
    
    class Target {
        +int version
    }
    
    class PromptVersion {
        +int id
        +int version
        +str name
        +str hash
        +List~Message~ messages
        +LLMConfig llm_config
        +TemplateEngine templating_engine
    }
    
    class Message {
        +str role
        +Union~str,List~Content~~ template
    }
    
    class Content {
        +str type
        +str text
        +dict image_url
    }
    
    class LLMConfig {
        +List~Tool~ tools
        +str tool_choice
        +str mode
        +dict other_params
    }
    
    class TemplateEngine {
        <<enumeration>>
        JINJA2
    }
    
    Prompt "1" --> "*" PromptVersion
    Prompt "1" --> "1" Target
    PromptVersion "1" --> "*" Message
    PromptVersion "1" --> "1" LLMConfig
    PromptVersion "1" --> "1" TemplateEngine
    Message "1" --> "*" Content
```

**Prompt Data Model**: Prompts contain multiple versions, each with messages, LLM configuration, and templating engine specification.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:1-34]()

## Using Managed Prompts

Managed prompts are stored in a `PromptRegistry` and retrieved using the `get_prompt()` function. This is the recommended approach for production applications.

### Basic Usage

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GetPrompt as "get_prompt()"
    participant Client as "PromptRegistryClient"
    participant Registry as "PromptRegistry"
    participant Context as "set_managed_prompt_tracing_context()"
    participant OpenAI as "OpenAI Client"
    
    App->>GetPrompt: get_prompt(key, variables)
    GetPrompt->>Client: render_prompt()
    Client->>Registry: get_prompt_by_key()
    Registry-->>Client: Prompt object
    Client->>Client: Select version
    Client->>Client: render_messages()
    Client->>Context: Set tracing context
    Context-->>Client: Context attached
    Client-->>GetPrompt: params_dict
    GetPrompt-->>App: prompt_args
    App->>OpenAI: create(**prompt_args)
```

**Managed Prompt Workflow**: The `get_prompt()` function orchestrates prompt retrieval, version selection, template rendering, and context propagation.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:48-97](), [packages/sample-app/sample_app/prompt_registry_example_app.py:1-28]()

### Example

The sample application demonstrates managed prompt usage:

```python
from traceloop.sdk.prompts import get_prompt

@task(name="generate_joke")
def generate_pirate_joke():
    prompt_args = get_prompt(key="joke_generator", variables={"persona": "pirate"})
    completion = client.chat.completions.create(**prompt_args)
    return completion.choices[0].message.content
```

Sources: [packages/sample-app/sample_app/prompt_registry_example_app.py:14-19]()

### Function Signature

The `get_prompt()` function accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `key` | `str` | Yes | Unique identifier for the prompt |
| `version` | `int` | No | Specific version number to use |
| `version_name` | `str` | No | Named version to use (e.g., "production") |
| `version_hash` | `str` | No | Content hash of a specific version |
| `variables` | `dict` | No | Template variables for Jinja2 rendering |

**Version Selection Priority**: If multiple version selectors are provided, they are evaluated in order: `version` → `version_name` → `version_hash` → target version (default).

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:48-74]()

### Return Value

The function returns a dictionary ready to pass to LLM APIs:

```python
{
    "messages": [
        {"role": "system", "content": "..."},
        {"role": "user", "content": "..."}
    ],
    "temperature": 0.7,
    "max_tokens": 100,
    "tools": [...],
    "tool_choice": "auto"
}
```

All `None` and empty list values from `LLMConfig` are filtered out. The `mode` field is always removed.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:75-87]()

## Using External Prompts

External prompts allow you to define templates directly in code without a registry. This is useful for simple use cases or dynamic prompt construction.

### API

```python
Traceloop.set_prompt(template: str, variables: dict, version: int)
```

This function sets prompt metadata in the OpenTelemetry context for the next LLM call:

```python
from traceloop.sdk import Traceloop

Traceloop.set_prompt(
    template="You are a {role}. Answer: {question}",
    variables={"role": "helpful assistant", "question": "What is AI?"},
    version=1
)

# Next LLM call will include prompt metadata
response = openai.chat.completions.create(...)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:205-206](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:281-288]()

### Context Attributes Set

The following attributes are attached to the OpenTelemetry context:

| Context Key | Description |
|-------------|-------------|
| `managed_prompt` | Set to `False` for external prompts |
| `prompt_version` | Version number provided |
| `prompt_template` | Raw template string |
| `prompt_template_variables` | Dictionary of variables |

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:281-288]()

## Prompt Versioning

### Version Selection

The `PromptRegistryClient` supports multiple version selection strategies:

```mermaid
graph TD
    RenderPrompt["render_prompt()"]
    CheckVersion{"version<br/>specified?"}
    CheckName{"version_name<br/>specified?"}
    CheckHash{"version_hash<br/>specified?"}
    UseDefault["Use target version"]
    
    GetSpecific["get_specific_version()"]
    GetByName["get_version_by_name()"]
    GetByHash["get_version_by_hash()"]
    GetEffective["get_effective_version()"]
    
    RenderResult["Return rendered prompt"]
    
    RenderPrompt --> CheckVersion
    CheckVersion -->|Yes| GetSpecific
    CheckVersion -->|No| CheckName
    CheckName -->|Yes| GetByName
    CheckName -->|No| CheckHash
    CheckHash -->|Yes| GetByHash
    CheckHash -->|No| UseDefault
    UseDefault --> GetEffective
    
    GetSpecific --> RenderResult
    GetByName --> RenderResult
    GetByHash --> RenderResult
    GetEffective --> RenderResult
```

**Version Selection Logic**: The system checks for explicit version selectors in priority order before falling back to the target version.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:60-73]()

### Version Retrieval Functions

Each version selection strategy has a dedicated function:

```python
def get_effective_version(prompt: Prompt) -> PromptVersion:
    """Returns the version specified in prompt.target.version"""
    return next(v for v in prompt.versions if v.id == prompt.target.version)

def get_version_by_name(prompt: Prompt, name: str) -> PromptVersion:
    """Returns version matching the given name"""
    return next(v for v in prompt.versions if v.name == name)

def get_version_by_hash(prompt: Prompt, hash: str) -> PromptVersion:
    """Returns version matching the content hash"""
    return next(v for v in prompt.versions if v.hash == hash)

def get_specific_version(prompt: Prompt, version: int) -> PromptVersion:
    """Returns version matching the version number"""
    return next(v for v in prompt.versions if v.version == version)
```

All functions raise `StopIteration` if no matching version exists, which is caught and converted to a descriptive exception.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:8-34]()

## Template Rendering

### Jinja2 Integration

The system uses Jinja2 as the templating engine for message content rendering:

```mermaid
graph TB
    RenderMessages["render_messages()"]
    CheckEngine{"templating_engine<br/>== JINJA2?"}
    IterMessages["Iterate messages"]
    CheckType{"Message template<br/>is string?"}
    
    subgraph "String Template Path"
        ParseString["Parse template"]
        ExtractVars["Extract undeclared variables"]
        ValidateVars{"All variables<br/>provided?"}
        RenderString["Render template"]
    end
    
    subgraph "Content Array Path"
        IterContent["Iterate content items"]
        CheckContentType{"Content type<br/>== text?"}
        ParseContent["Parse text template"]
        ValidateContent{"All variables<br/>provided?"}
        RenderContent["Render text"]
        CopyImage["Copy image_url"]
    end
    
    RenderMessages --> CheckEngine
    CheckEngine -->|Yes| IterMessages
    CheckEngine -->|No| ThrowError["Throw unsupported engine error"]
    
    IterMessages --> CheckType
    CheckType -->|Yes| ParseString
    ParseString --> ExtractVars
    ExtractVars --> ValidateVars
    ValidateVars -->|Yes| RenderString
    ValidateVars -->|No| ThrowMissingVars["Throw missing variables error"]
    
    CheckType -->|No| IterContent
    IterContent --> CheckContentType
    CheckContentType -->|text| ParseContent
    ParseContent --> ValidateContent
    ValidateContent -->|Yes| RenderContent
    ValidateContent -->|No| ThrowMissingVars
    CheckContentType -->|image_url| CopyImage
```

**Template Rendering Flow**: Jinja2 templates are parsed, validated for missing variables, and rendered with provided values.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:99-148]()

### Message Types

The system supports two message template formats:

**1. String Template** (simple text messages):
```python
Message(
    role="user",
    template="Hello {{name}}, your question is: {{question}}"
)
```

**2. Content Array** (multimodal messages):
```python
Message(
    role="user",
    template=[
        Content(type="text", text="Analyze this image: {{description}}"),
        Content(type="image_url", image_url={"url": "https://..."})
    ]
)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:99-148]()

### Variable Validation

The rendering process validates template variables using Jinja2's AST parsing:

```python
# Extract all undeclared variables from template
template_variables = meta.find_undeclared_variables(
    self._jinja_env.parse(msg.template)
)

# Check for missing variables
missing_variables = template_variables.difference(set(args.keys()))
if missing_variables:
    raise Exception(
        f"Input variables: {','.join(str(var) for var in missing_variables)} are missing"
    )
```

This prevents runtime errors from undefined template variables.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:105-114]()

## Tracing Integration

### Span Attribute Mapping

When prompts are used, metadata is automatically attached to LLM spans as OpenTelemetry attributes:

| Span Attribute | Context Source | Description |
|----------------|----------------|-------------|
| `traceloop.prompt.managed` | `managed_prompt` | Boolean indicating managed vs external prompt |
| `traceloop.prompt.key` | `prompt_key` | Prompt key (managed only) |
| `traceloop.prompt.version` | `prompt_version` | Version number |
| `traceloop.prompt.version_name` | `prompt_version_name` | Version name (managed only) |
| `traceloop.prompt.version_hash` | `prompt_version_hash` | Content hash (managed only) |
| `traceloop.prompt.template` | `prompt_template` | Raw template (external only) |
| `traceloop.prompt.template_variables.*` | `prompt_template_variables` | Each variable as separate attribute |

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:356-400]()

### Span Processor Integration

```mermaid
sequenceDiagram
    participant Instrumentation
    participant SpanProcessor as "default_span_processor_on_start()"
    participant Context as "OpenTelemetry Context"
    participant Span as "LLM Span"
    
    Instrumentation->>SpanProcessor: on_start(span, parent_context)
    SpanProcessor->>Context: get_value("managed_prompt")
    Context-->>SpanProcessor: managed_prompt value
    
    alt managed_prompt is not None
        SpanProcessor->>Span: set_attribute("traceloop.prompt.managed")
        SpanProcessor->>Context: get_value("prompt_key")
        Context-->>SpanProcessor: prompt_key
        SpanProcessor->>Span: set_attribute("traceloop.prompt.key")
        SpanProcessor->>Context: get_value("prompt_version")
        Context-->>SpanProcessor: prompt_version
        SpanProcessor->>Span: set_attribute("traceloop.prompt.version")
        SpanProcessor->>Context: get_value("prompt_version_name")
        Context-->>SpanProcessor: prompt_version_name
        SpanProcessor->>Span: set_attribute("traceloop.prompt.version_name")
        SpanProcessor->>Context: get_value("prompt_version_hash")
        Context-->>SpanProcessor: prompt_version_hash
        SpanProcessor->>Span: set_attribute("traceloop.prompt.version_hash")
    else external prompt
        SpanProcessor->>Context: get_value("prompt_template")
        Context-->>SpanProcessor: prompt_template
        SpanProcessor->>Span: set_attribute("traceloop.prompt.template")
    end
    
    SpanProcessor->>Context: get_value("prompt_template_variables")
    Context-->>SpanProcessor: variables dict
    
    loop for each variable
        SpanProcessor->>Span: set_attribute("traceloop.prompt.template_variables.{key}")
    end
```

**Span Attribute Propagation**: The span processor reads prompt metadata from context and attaches it as attributes during span creation.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]()

### LLM Span Detection

Prompt metadata is only attached to spans identified as LLM operations:

```python
def is_llm_span(span) -> bool:
    return span.attributes.get(SpanAttributes.LLM_REQUEST_TYPE) is not None
```

The processor checks this condition before reading prompt context:

```python
if is_llm_span(span):
    managed_prompt = get_value("managed_prompt")
    if managed_prompt is not None:
        # Attach prompt attributes
```

This ensures prompt metadata only appears on relevant spans.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:290-292](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:356-400]()

## Tool Function Support

As of version 0.43.0, the prompt system supports OpenAI tool calling:

```python
prompt_version.llm_config.tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather for a location",
            "parameters": {...}
        }
    }
]
prompt_version.llm_config.tool_choice = "auto"
```

The `render_prompt()` function automatically handles tool configuration:

```python
# Remove tool_choice if no tools are provided
if (not prompt_version.llm_config.tools or len(prompt_version.llm_config.tools) == 0) \
   and prompt_version.llm_config.tool_choice is not None:
    prompt_version.llm_config.tool_choice = None
```

This prevents OpenAI API errors when `tool_choice` is set without tools.

Sources: [packages/traceloop-sdk/traceloop/sdk/prompts/client.py:75-82](), [CHANGELOG.md:289]()

## Context Propagation Lifecycle

### Context Scope

Prompt context is attached using OpenTelemetry's context API, which follows thread-local semantics:

```python
def set_managed_prompt_tracing_context(...):
    attach(set_value("managed_prompt", True))
    attach(set_value("prompt_key", key))
    attach(set_value("prompt_version", version))
    # ... additional attributes
```

The context automatically propagates to child spans within the same execution thread but does not persist beyond the current trace.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:266-279]()

### Context Clearing

Unlike workflow and entity context (which is explicitly cleared by decorators), prompt context persists until the trace completes. This is intentional, as prompts are typically associated with a single LLM call rather than a span hierarchy.

For workflows with multiple LLM calls using different prompts, call `set_managed_prompt_tracing_context()` or `set_external_prompt_tracing_context()` before each LLM invocation to update the context.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:266-288]()

---

# Page: Metrics and Events

# Metrics and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



This page documents the metrics collection and event-based logging systems in OpenLLMetry. It covers how telemetry data is captured, the types of metrics recorded, and how events are emitted as alternatives to span attributes. For information about span attributes and semantic conventions, see [Semantic Conventions](#7.6). For custom exporters and backends, see [Exporting Data](#7.2).

---

## Overview

OpenLLMetry provides two complementary mechanisms for capturing telemetry data:

1. **Metrics**: Quantitative measurements recorded using OpenTelemetry Counters and Histograms
2. **Events**: Structured log records that capture discrete occurrences with detailed payloads

The system supports both a legacy mode (where all data is stored as span attributes) and a modern event-based mode (where prompts and completions are emitted as log records). This dual approach enables rich observability while maintaining backward compatibility.

**Sources**: [packages/traceloop-sdk/traceloop/sdk/__init__.py:1-269](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:1-191]()

---

## Metrics System Architecture

```mermaid
graph TB
    subgraph "Instrumentation Layer"
        ChatWrapper["chat_wrapper()<br/>chat_wrappers.py"]
        EmbedWrapper["embeddings_wrapper()<br/>embeddings_wrappers.py"]
        CompWrapper["completion_wrapper()<br/>completion_wrappers.py"]
        ImageWrapper["image_gen_metrics_wrapper()<br/>image_gen_wrappers.py"]
    end
    
    subgraph "Metric Instruments"
        TokenCounter["Counter<br/>gen_ai.client.token.usage"]
        ChoiceCounter["Counter<br/>gen_ai.client.response.choices"]
        DurationHist["Histogram<br/>gen_ai.client.operation.duration"]
        ExceptionCounter["Counter<br/>gen_ai.client.operation.error"]
        VectorCounter["Counter<br/>gen_ai.client.vector.size"]
        StreamTTFT["Histogram<br/>gen_ai.client.streaming.time_to_first_token"]
        StreamTTG["Histogram<br/>gen_ai.client.streaming.time_to_generate"]
    end
    
    subgraph "Metric Attributes"
        SharedAttrs["metric_shared_attributes()<br/>gen_ai.system<br/>gen_ai.response.model<br/>gen_ai.operation.name<br/>server.address<br/>stream"]
        TokenType["gen_ai.token.type<br/>input | output"]
        FinishReason["llm.response.finish_reason"]
    end
    
    subgraph "MetricsWrapper"
        MeterProvider["MeterProvider"]
        MetricExporter["MetricExporter<br/>OTLP HTTP/gRPC"]
    end
    
    ChatWrapper --> TokenCounter
    ChatWrapper --> ChoiceCounter
    ChatWrapper --> DurationHist
    ChatWrapper --> ExceptionCounter
    ChatWrapper --> StreamTTFT
    ChatWrapper --> StreamTTG
    
    EmbedWrapper --> TokenCounter
    EmbedWrapper --> VectorCounter
    EmbedWrapper --> DurationHist
    EmbedWrapper --> ExceptionCounter
    
    CompWrapper --> DurationHist
    CompWrapper --> ExceptionCounter
    
    ImageWrapper --> DurationHist
    ImageWrapper --> ExceptionCounter
    
    TokenCounter --> SharedAttrs
    TokenCounter --> TokenType
    ChoiceCounter --> SharedAttrs
    ChoiceCounter --> FinishReason
    DurationHist --> SharedAttrs
    VectorCounter --> SharedAttrs
    
    SharedAttrs --> MeterProvider
    MeterProvider --> MetricExporter
```

**Metrics Collection Flow**: Wrapper functions in each instrumentation package record measurements using OpenTelemetry metric instruments, which are aggregated by the MeterProvider and exported via OTLP.

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:1-1549](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:373-386]()

---

## Metric Types and Instruments

### Token Usage Metrics

Token counters track input and output token consumption across all LLM operations.

| Metric Name | Type | Attributes | Purpose |
|------------|------|-----------|---------|
| `gen_ai.client.token.usage` | Counter | `gen_ai.token.type`: `input` or `output` | Records token counts from API responses |
| `llm.usage.total_tokens` | Span Attribute | N/A | Total tokens stored on span for correlation |

Token metrics are recorded in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:405-413]():

```python
def _set_token_counter_metrics(token_counter, usage, shared_attributes):
    for name, val in usage.items():
        if name in OPENAI_LLM_USAGE_TOKEN_TYPES:
            attributes_with_token_type = {
                **shared_attributes,
                GenAIAttributes.GEN_AI_TOKEN_TYPE: _token_type(name),
            }
            token_counter.record(val, attributes=attributes_with_token_type)
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:363-413](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:364-371]()

### Duration Metrics

Duration histograms capture the time taken for LLM operations, including both successful and failed requests.

| Metric Name | Type | Bucket Boundaries | Purpose |
|------------|------|------------------|---------|
| `gen_ai.client.operation.duration` | Histogram | Configurable via SDK | Measures operation latency in seconds |

Duration is calculated using `time.time()` before and after the wrapped call in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:97-99]():

```python
start_time = time.time()
response = wrapped(*args, **kwargs)
end_time = time.time()
```

On exceptions, duration is still recorded with an `error.type` attribute [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:100-116]().

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:86-163](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:78-115]()

### Choice Metrics

Choice counters track the number of completion choices returned by the API.

| Metric Name | Type | Attributes | Purpose |
|------------|------|-----------|---------|
| `gen_ai.client.response.choices` | Counter | `llm.response.finish_reason` | Counts completion choices, grouped by finish reason |

Implementation in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:394-402]():

```python
def _set_choice_counter_metrics(choice_counter, choices, shared_attributes):
    choice_counter.add(len(choices), attributes=shared_attributes)
    for choice in choices:
        attributes_with_reason = {**shared_attributes}
        if choice.get("finish_reason"):
            attributes_with_reason[SpanAttributes.LLM_RESPONSE_FINISH_REASON] = (
                choice.get("finish_reason")
            )
        choice_counter.add(1, attributes=attributes_with_reason)
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:394-402]()

### Streaming Metrics

For streaming responses, additional metrics capture time-to-first-token (TTFT) and time-to-generate (TTG).

| Metric Name | Type | Purpose |
|------------|------|---------|
| `gen_ai.client.streaming.time_to_first_token` | Histogram | Time from request to first token |
| `gen_ai.client.streaming.time_to_generate` | Histogram | Time from first token to completion |

Streaming metrics are recorded in the `ChatStream` class [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:719-770]():

```python
if self._first_token and self._streaming_time_to_first_token:
    self._time_of_first_token = time.time()
    self._streaming_time_to_first_token.record(
        self._time_of_first_token - self._start_time,
        attributes=self._shared_attributes(),
    )
    self._first_token = False
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:601-855]()

### Vector Size Metrics

For embeddings operations, the vector size counter tracks embedding dimensions.

| Metric Name | Type | Purpose |
|------------|------|---------|
| `gen_ai.client.vector.size` | Counter | Records embedding vector dimensions |

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:230-268]()

### Exception Metrics

Exception counters track operation failures.

| Metric Name | Type | Attributes | Purpose |
|------------|------|-----------|---------|
| `gen_ai.client.operation.error` | Counter | `error.type` | Counts exceptions by type |

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:100-112]()

---

## Shared Metric Attributes

All metrics include a common set of attributes for filtering and grouping, implemented in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:373-386]():

```python
def metric_shared_attributes(
    response_model: str, operation: str, server_address: str, is_streaming: bool = False
):
    attributes = Config.get_common_metrics_attributes()
    vendor = _get_vendor_from_url(server_address)

    return {
        **attributes,
        GenAIAttributes.GEN_AI_SYSTEM: vendor,
        GenAIAttributes.GEN_AI_RESPONSE_MODEL: response_model,
        "gen_ai.operation.name": operation,
        "server.address": server_address,
        "stream": is_streaming,
    }
```

| Attribute | Description |
|-----------|-------------|
| `gen_ai.system` | Vendor (openai, Azure, AWS, Google, etc.) |
| `gen_ai.response.model` | Model name from response |
| `gen_ai.operation.name` | Operation type (chat, embeddings, completion, image_gen) |
| `server.address` | Base URL of API endpoint |
| `stream` | Boolean indicating streaming mode |

Additional custom attributes can be injected via `Config.get_common_metrics_attributes()`.

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:373-386](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:363-392]()

---

## Event-Based Logging System

```mermaid
graph TB
    subgraph "Configuration"
        UseLegacy["Config.use_legacy_attributes"]
        EventLogger["Config.event_logger<br/>OpenTelemetry Logger"]
        SendPrompts["should_send_prompts()"]
    end
    
    subgraph "Event Emission Decision"
        ShouldEmit["should_emit_events()<br/>Returns: bool"]
    end
    
    subgraph "Event Models"
        MessageEvent["MessageEvent<br/>content: str<br/>role: str<br/>tool_calls: List"]
        ChoiceEvent["ChoiceEvent<br/>index: int<br/>finish_reason: str<br/>message: dict"]
        ToolCall["ToolCall<br/>id: str<br/>type: str<br/>function: dict"]
    end
    
    subgraph "Emission Function"
        EmitEvent["emit_event()<br/>event_emitter.py"]
        LogRecord["LogData<br/>severity_text<br/>body<br/>trace_id<br/>span_id"]
    end
    
    subgraph "Alternative: Legacy Mode"
        SpanAttrs["Span Attributes<br/>gen_ai.prompt.N.content<br/>gen_ai.completion.N.content"]
    end
    
    UseLegacy --> ShouldEmit
    EventLogger --> ShouldEmit
    
    ShouldEmit -->|"True"| MessageEvent
    ShouldEmit -->|"True"| ChoiceEvent
    ShouldEmit -->|"False"| SpanAttrs
    
    MessageEvent --> EmitEvent
    ChoiceEvent --> EmitEvent
    
    EmitEvent --> LogRecord
    
    SendPrompts --> MessageEvent
    SendPrompts --> ChoiceEvent
```

**Event Flow**: The system checks `should_emit_events()` to determine whether to emit structured log records or fall back to storing data as span attributes. Events preserve trace context via `trace_id` and `span_id`.

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:183-190](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:267-290]()

---

## Event Types and Models

### MessageEvent

Represents user, assistant, tool, or system messages. Used for both prompts and completions.

**Structure** (from event_models.py):
- `content`: String content or structured content list
- `role`: Message role (user, assistant, tool, system)
- `tool_calls`: Optional list of ToolCall objects

**Emission** in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:271-280]():

```python
if should_emit_events():
    for message in kwargs.get("messages", []):
        emit_event(
            MessageEvent(
                content=message.get("content"),
                role=message.get("role"),
                tool_calls=_parse_tool_calls(message.get("tool_calls", None)),
            )
        )
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:271-290]()

### ChoiceEvent

Represents completion choices returned by the API.

**Structure**:
- `index`: Choice index in response
- `finish_reason`: Completion finish reason (stop, length, tool_calls, etc.)
- `message`: Dictionary containing content, role, and optional tool_calls

**Emission** in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:352-358]():

```python
if should_emit_events():
    if response.choices is not None:
        for choice in response.choices:
            emit_event(_parse_choice_event(choice))
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:352-360]()

### ToolCall Event Attributes

ToolCall objects are embedded within MessageEvent and ChoiceEvent:

**Structure**:
- `id`: Unique tool call identifier
- `type`: Type of tool (function)
- `function`: Dictionary with `name` and `arguments`

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/event_models.py:1-50]() (file content not shown but referenced in imports)

---

## Legacy vs. Event Mode Comparison

| Aspect | Legacy Mode | Event Mode |
|--------|-------------|------------|
| Data Storage | Span attributes | Log records |
| Content Filtering | Via `should_send_prompts()` | Via `should_send_prompts()` |
| Activation | `Config.use_legacy_attributes = True` | `Config.use_legacy_attributes = False` |
| Trace Context | Implicit (on span) | Explicit (trace_id, span_id) |
| Payload Size | Limited by span attribute limits | Limited by log record limits |
| Querying | Via span attribute queries | Via log queries |
| Backward Compatibility | Default for existing users | Requires OTel 1.37.0+ |

**Mode Detection** in [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:183-190]():

```python
def should_emit_events() -> bool:
    """
    Checks if the instrumentation isn't using the legacy attributes
    and if the event logger is not None.
    """
    return not Config.use_legacy_attributes and isinstance(
        Config.event_logger, Logger
    )
```

**Migration Note**: As of v0.48.2 (2025-11-23), the system migrated from the events API to log records for compatibility with OpenTelemetry 1.37.0+. See [CHANGELOG.md:84]().

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:183-190](), [CHANGELOG.md:81-85]()

---

## Configuration

### Enabling/Disabling Metrics

Metrics are controlled by environment variables and initialization parameters.

**Environment Variable**:
```bash
export TRACELOOP_METRICS_ENABLED=false  # Disables metrics collection
```

**Programmatic Configuration** in [packages/traceloop-sdk/traceloop/sdk/__init__.py:150-167]():

```python
Traceloop.init(
    app_name="my_app",
    # Metrics disabled if custom trace pipeline without metrics_exporter
    processor=my_custom_processor,  
    # Or explicitly provide metrics exporter
    metrics_exporter=my_metrics_exporter,
    # Control metric enrichment
    should_enrich_metrics=True
)
```

**Conditions for Metrics Disabling**:
1. `TRACELOOP_METRICS_ENABLED=false` environment variable
2. Custom trace processor/exporter provided without `metrics_exporter`
3. Metrics endpoints not configured

**Sources**: [packages/traceloop-sdk/traceloop/sdk/__init__.py:150-167](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:39-40]()

### Custom Metrics Exporters

Custom metrics exporters can be provided during initialization:

```python
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter

Traceloop.init(
    app_name="my_app",
    metrics_exporter=ConsoleMetricExporter(),
    metrics_headers={"Authorization": "Bearer token"}
)
```

**Sources**: [packages/traceloop-sdk/traceloop/sdk/__init__.py:58-67]()

### Histogram Bucket Boundaries

Histogram bucket boundaries were redefined in v0.42.0 for better distribution analysis. The default boundaries are configurable via the OpenTelemetry SDK.

**Relevant CHANGELOG entry** [CHANGELOG.md:307-309]():
```
- **traceloop-sdk**: redefine histogram bucket boundaries (#3129)
```

**Sources**: [CHANGELOG.md:307-309](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:1-1432]()

### Event Logger Configuration

Event logging requires an OpenTelemetry Logger instance:

```python
from opentelemetry.sdk._logs import LoggerProvider
from traceloop.sdk import Traceloop

# Logger configured automatically by Traceloop.init()
Traceloop.init(
    app_name="my_app",
    logging_exporter=my_log_exporter  # Optional custom log exporter
)
```

**Configuration in SDK** [packages/traceloop-sdk/traceloop/sdk/__init__.py:169-180]():

```python
if is_logging_enabled() and (logging_exporter or not exporter):
    logging_endpoint = os.getenv("TRACELOOP_LOGGING_ENDPOINT") or api_endpoint
    logging_headers = (
        os.getenv("TRACELOOP_LOGGING_HEADERS") or logging_headers or headers
    )
    if logging_exporter or processor:
        print(Fore.GREEN + "Traceloop exporting logs to a custom exporter")

    LoggerWrapper.set_static_params(
        resource_attributes, logging_endpoint, logging_headers
    )
    Traceloop.__logger_wrapper = LoggerWrapper(exporter=logging_exporter)
```

**Sources**: [packages/traceloop-sdk/traceloop/sdk/__init__.py:169-180]()

---

## Metric Enrichment

```mermaid
graph LR
    subgraph "Initialization"
        InitParam["should_enrich_metrics: bool"]
    end
    
    subgraph "Instrumentation-Specific Enrichment"
        OpenAIEnrich["OpenAIInstrumentor<br/>enrich_assistant=should_enrich_metrics"]
        AnthropicEnrich["AnthropicInstrumentor<br/>enrich_token_usage=should_enrich_metrics"]
        BedrockEnrich["BedrockInstrumentor<br/>enrich_token_usage=should_enrich_metrics"]
    end
    
    subgraph "Enrichment Behaviors"
        AssistantMetrics["Assistant API Metrics<br/>Additional context for assistants"]
        TokenCalc["Token Calculation<br/>Fallback to tiktoken if API doesn't provide"]
        CacheMetrics["Cache Metrics<br/>Prompt cache hit tracking"]
    end
    
    InitParam --> OpenAIEnrich
    InitParam --> AnthropicEnrich
    InitParam --> BedrockEnrich
    
    OpenAIEnrich --> AssistantMetrics
    AnthropicEnrich --> TokenCalc
    BedrockEnrich --> CacheMetrics
```

**Metric Enrichment**: The `should_enrich_metrics` parameter enables additional context collection that may incur computational overhead or additional API calls.

**Implementation** in [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-641]():

```python
instrumentor = OpenAIInstrumentor(
    enrich_assistant=should_enrich_metrics,
    get_common_metrics_attributes=metrics_common_attributes,
    upload_base64_image=base64_image_uploader,
)
```

**Sources**: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-641]()

---

## Implementation Details

### Token Type Mapping

Token types are normalized from API-specific names to standardized values [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:364-371]():

```python
def _token_type(token_type: str):
    if token_type == "prompt_tokens":
        return "input"
    elif token_type == "completion_tokens":
        return "output"

    return None
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:364-371]()

### Streaming Token Metrics

For streaming responses, token usage is extracted from the final chunk or calculated from accumulated content [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:563-599]():

```python
def _set_streaming_token_metrics(
    request_kwargs, complete_response, span, token_counter, shared_attributes
):
    prompt_usage = -1
    completion_usage = -1

    # Use token usage from API response only
    if complete_response.get("usage"):
        usage = complete_response["usage"]
        if usage.get("prompt_tokens"):
            prompt_usage = usage["prompt_tokens"]
        if usage.get("completion_tokens"):
            completion_usage = usage["completion_tokens"]

    # span record
    _set_span_stream_usage(span, prompt_usage, completion_usage)

    # metrics record
    if token_counter:
        if isinstance(prompt_usage, int) and prompt_usage >= 0:
            attributes_with_token_type = {
                **shared_attributes,
                GenAIAttributes.GEN_AI_TOKEN_TYPE: "input",
            }
            token_counter.record(prompt_usage, attributes=attributes_with_token_type)

        if isinstance(completion_usage, int) and completion_usage >= 0:
            attributes_with_token_type = {
                **shared_attributes,
                GenAIAttributes.GEN_AI_TOKEN_TYPE: "output",
            }
            token_counter.record(completion_usage, attributes=attributes_with_token_type)
```

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:563-599]()

### ChatStream Cleanup and Metrics

The `ChatStream` class handles streaming responses and ensures metrics are recorded even on premature termination [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:786-854]():

```python
def _ensure_cleanup(self):
    """Thread-safe cleanup method that handles different cleanup scenarios"""
    with self._cleanup_lock:
        if self._cleanup_completed:
            logger.debug("ChatStream cleanup already completed, skipping")
            return

        try:
            logger.debug("Starting ChatStream cleanup")

            # Calculate partial metrics based on available data
            self._record_partial_metrics()

            # Set span status and close it
            if self._span and self._span.is_recording():
                self._span.set_status(Status(StatusCode.OK))
                self._span.end()
                logger.debug("ChatStream span closed successfully")

            self._cleanup_completed = True
```

This ensures that duration and partial token metrics are always recorded, even if the stream is not fully consumed.

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:786-854]()

---

## Testing Metrics and Events

### Verifying Metrics in Tests

Tests verify metric collection by inspecting span exporters [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py:20-61]():

```python
def test_chat(instrument_legacy, span_exporter, log_exporter, openai_client):
    openai_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Tell me a joke about opentelemetry"}],
    )

    spans = span_exporter.get_finished_spans()
    logs = log_exporter.get_finished_logs()
    
    # Verify spans
    assert [span.name for span in spans] == ["openai.chat"]
    
    # Verify logs (events) not emitted in legacy mode
    assert len(logs) == 0
```

### Verifying Events in Tests

Tests verify event emission by checking log exporters [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py:63-117]():

```python
def test_chat_with_events_with_content(
    instrument_with_content, span_exporter, log_exporter, openai_client
):
    response = openai_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Tell me a joke about opentelemetry"}],
    )

    logs = log_exporter.get_finished_logs()
    assert len(logs) == 2

    # Validate user message Event
    assert_message_in_logs(
        logs[0],
        "gen_ai.user.message",
        {"content": "Tell me a joke about opentelemetry"},
    )

    # Validate AI response
    choice_event = {
        "index": 0,
        "finish_reason": "stop",
        "message": {"content": response.choices[0].message.content},
    }
    assert_message_in_logs(logs[1], "gen_ai.choice", choice_event)
```

**Sources**: [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py:1-369]()

---

## Common Metrics Attributes Extension

Custom attributes can be added to all metrics via the `get_common_metrics_attributes` callback [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-612]():

```python
def metrics_common_attributes():
    return {
        "service.name": "my_service",
        "deployment.environment": "production"
    }

instrumentor = OpenAIInstrumentor(
    enrich_assistant=should_enrich_metrics,
    get_common_metrics_attributes=metrics_common_attributes,
    upload_base64_image=base64_image_uploader,
)
```

This allows correlation of metrics with service-level metadata.

**Sources**: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:600-612]()

---

## Reasoning Metrics

As of OpenAI API version 1.58.0, reasoning models (like o1) provide additional token usage details [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:330-350]():

```python
# Reasoning usage attributes
usage = response_dict.get("usage")
reasoning_tokens = None
if usage:
    # Support both dict-style and object-style `usage`
    tokens_details = (
        usage.get("completion_tokens_details") if isinstance(usage, dict)
        else getattr(usage, "completion_tokens_details", None)
    )

    if tokens_details:
        reasoning_tokens = (
            tokens_details.get("reasoning_tokens", None) if isinstance(tokens_details, dict)
            else getattr(tokens_details, "reasoning_tokens", None)
        )

_set_span_attribute(
    span,
    SpanAttributes.LLM_USAGE_REASONING_TOKENS,
    reasoning_tokens or 0,
)
```

Reasoning tokens are stored as span attributes. The `reasoning_effort` request parameter is also captured [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:291-297]().

**Sources**: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:291-350](), [CHANGELOG.md:176-178]()

---

# Page: LLM Provider Instrumentations

# LLM Provider Instrumentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document provides an overview of the instrumentation packages available for various Large Language Model (LLM) providers in OpenLLMetry. These instrumentations capture and report telemetry data from interactions with LLM services, allowing you to observe and analyze your LLM application's behavior in detail.

For information about instrumentations for frameworks like LangChain and LlamaIndex, see [Framework Instrumentations](#5). For vector database instrumentations, see [Vector Database Instrumentations](#6).

## Overview

OpenLLMetry provides instrumentation packages for a wide range of LLM providers, enabling automatic collection of telemetry data when your application interacts with these services. Each instrumentation wraps the corresponding provider's client library to trace requests, responses, and performance metrics without requiring changes to your application code.

```mermaid
graph TD
    subgraph "OpenLLMetry LLM Provider Instrumentations"
        BaseInstr["BaseInstrumentor"]
        
        OpenAIInstr["OpenAIInstrumentor"]
        AnthropicInstr["AnthropicInstrumentor"]
        BedrockInstr["BedrockInstrumentor"]
        CohereInstr["CohereInstrumentor"]
        VertexAIInstr["VertexAIInstrumentor"]
        OllamaInstr["OllamaInstrumentor"]
        MistralInstr["MistralAiInstrumentor"]
        WatsonxInstr["WatsonxInstrumentor"]
        GoogleGenAIInstr["GoogleGenerativeAiInstrumentor"]
        AlephAlphaInstr["AlephAlphaInstrumentor"]
        GroqInstr["GroqInstrumentor"]
        ReplInstr["ReplicateInstrumentor"]
        TogetherInstr["TogetherInstrumentor"]
    end
    
    BaseInstr --> OpenAIInstr & AnthropicInstr & BedrockInstr & CohereInstr & VertexAIInstr & OllamaInstr & MistralInstr & WatsonxInstr & GoogleGenAIInstr & AlephAlphaInstr & GroqInstr & ReplInstr & TogetherInstr
    
    OpenAIInstr -.->|"Instruments"| OpenAI["OpenAI/Azure Client"]
    AnthropicInstr -.->|"Instruments"| Anthropic["Anthropic Client"]
    BedrockInstr -.->|"Instruments"| Bedrock["AWS Bedrock Client"]
    CohereInstr -.->|"Instruments"| Cohere["Cohere Client"]
    VertexAIInstr -.->|"Instruments"| VertexAI["Vertex AI Client"]
    OllamaInstr -.->|"Instruments"| Ollama["Ollama Client"]
    MistralInstr -.->|"Instruments"| Mistral["Mistral AI Client"]
    WatsonxInstr -.->|"Instruments"| Watsonx["IBM WatsonX Client"]
    GoogleGenAIInstr -.->|"Instruments"| GoogleGenAI["Google GenAI Client"]
    AlephAlphaInstr -.->|"Instruments"| AlephAlpha["Aleph Alpha Client"]
    GroqInstr -.->|"Instruments"| Groq["Groq Client"]
    ReplInstr -.->|"Instruments"| Replicate["Replicate Client"]
    TogetherInstr -.->|"Instruments"| Together["Together AI Client"]
```

Sources: [README.md:117-131](), [packages/traceloop-sdk/pyproject.toml:37-63]()

## Supported LLM Providers

OpenLLMetry provides instrumentation for the following LLM providers:

| Provider | Package Name | Instrumented Client |
|----------|--------------|---------------------|
| OpenAI/Azure OpenAI | opentelemetry-instrumentation-openai | `openai` |
| Anthropic | opentelemetry-instrumentation-anthropic | `anthropic` |
| AWS Bedrock | opentelemetry-instrumentation-bedrock | AWS Bedrock SDK |
| Cohere | opentelemetry-instrumentation-cohere | `cohere` |
| Ollama | opentelemetry-instrumentation-ollama | `ollama` |
| Mistral AI | opentelemetry-instrumentation-mistralai | `mistralai` |
| Google Vertex AI | opentelemetry-instrumentation-vertexai | `vertexai` |
| Google Generative AI (Gemini) | opentelemetry-instrumentation-google-generativeai | `google.generativeai` |
| IBM WatsonX | opentelemetry-instrumentation-watsonx | `ibm-watsonx-ai` |
| Aleph Alpha | opentelemetry-instrumentation-alephalpha | `aleph-alpha-client` |
| Groq | opentelemetry-instrumentation-groq | `groq` |
| Replicate | opentelemetry-instrumentation-replicate | `replicate` |
| Together AI | opentelemetry-instrumentation-together | `together` |
| SageMaker | opentelemetry-instrumentation-sagemaker | SageMaker SDK |
| HuggingFace Transformers | opentelemetry-instrumentation-transformers | `transformers` |

Sources: [README.md:117-131](), [packages/traceloop-sdk/pyproject.toml:37-63]()

## Architecture

LLM Provider instrumentations in OpenLLMetry follow a standard pattern based on OpenTelemetry's instrumentation framework. Each provider's instrumentation extends from a common base class and intercepts API calls to collect telemetry data.

```mermaid
graph LR
    subgraph "Application"
        AppCode["Application Code"]
    end

    subgraph "OpenLLMetry"
        Init["Traceloop.init()"]
        Instrumentors["LLM Provider Instrumentors"]
    end

    subgraph "LLM Provider SDK"
        ProviderAPI["LLM Provider Client Library"]
    end

    subgraph "OpenTelemetry"
        OTelAPI["OpenTelemetry API"]
        OTelSDK["OpenTelemetry SDK"]
        OTelExporters["OpenTelemetry Exporters"]
    end

    AppCode -->|"Calls"| ProviderAPI
    Init -->|"Initializes"| Instrumentors
    Instrumentors -->|"Patches"| ProviderAPI
    ProviderAPI -->|"Intercepted by"| Instrumentors
    Instrumentors -->|"Creates spans via"| OTelAPI
    OTelAPI -->|"Processed by"| OTelSDK
    OTelSDK -->|"Exports via"| OTelExporters
    OTelExporters -->|"Sends to"| Backend["Observability Backend"]
```

Sources: [packages/opentelemetry-instrumentation-openai/pyproject.toml:9-54](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:9-55]()

## Common Instrumentation Patterns

All LLM provider instrumentations follow a similar pattern:

1. They hook into the provider's client library by patching its methods
2. They intercept API calls to capture request/response data
3. They create OpenTelemetry spans with standardized attributes
4. They propagate context through the application

### What Gets Instrumented

For most LLM providers, the instrumentations capture:

- Model information (name, parameters)
- Prompt/input data
- Response/completion data
- Token usage (input tokens, output tokens, total tokens)
- Timing information (latency)
- Error information when calls fail

### Data Privacy Considerations

All instrumentations respect privacy controls configured in the Traceloop SDK, allowing you to:

- Redact sensitive information from prompts and completions
- Control the level of detail captured
- Omit certain fields from telemetry data

For more information about privacy controls, see [Privacy Controls](#7.1).

## Usage

### Automatic Instrumentation

The easiest way to use LLM provider instrumentations is through the Traceloop SDK, which automatically loads and configures all available instrumentations:

```python
from traceloop.sdk import Traceloop

Traceloop.init()
```

This will automatically instrument all supported LLM providers that your application uses.

### Manual Instrumentation

You can also use the instrumentations directly without the Traceloop SDK:

```python
from opentelemetry.instrumentation.openai import OpenAIInstrumentor

# Initialize the instrumentor
OpenAIInstrumentor().instrument()

# Use the OpenAI client as normal - it will now be instrumented
import openai
response = openai.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

Sources: [packages/opentelemetry-instrumentation-openai/pyproject.toml:50-54](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:51-55]()

## Instrumentation Implementation Details

Each LLM provider instrumentation is implemented as a standard OpenTelemetry instrumentation package. Below is a diagram showing the typical structure of an instrumentation package:

```mermaid
classDiagram
    class BaseInstrumentor {
        +instrument()
        +uninstrument()
        +_instrument(tracer_provider)
        +_uninstrument()
    }
    
    class ProviderInstrumentor {
        +instrument()
        +uninstrument()
        -_instrument(tracer_provider)
        -_uninstrument()
        -_wrap_method()
    }
    
    class WrappedCallbacks {
        +wrap_result()
        +wrap_error()
        +create_span()
        +end_span()
    }
    
    class SemanticConventions {
        +LLMS_ATTRIBUTES
        +INPUT_VALUE
        +OUTPUT_VALUE
        +MODEL_NAME
        +...
    }
    
    BaseInstrumentor <|-- ProviderInstrumentor
    ProviderInstrumentor --> WrappedCallbacks : uses
    ProviderInstrumentor --> SemanticConventions : follows
```

Sources: [packages/opentelemetry-instrumentation-openai/pyproject.toml:23-54](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:23-55]()

### OpenTelemetry AI Semantic Conventions

All LLM provider instrumentations use standardized attribute names defined in the OpenTelemetry AI Semantic Conventions. These conventions ensure consistent naming and structure of telemetry data across different providers.

Key semantic conventions include:

| Attribute Name | Description |
|----------------|-------------|
| `ai.llms.input.value` | The input prompt to the LLM |
| `ai.llms.output.value` | The generated output from the LLM |
| `ai.llms.model_name` | The name of the LLM model being used |
| `ai.llms.temperature` | The temperature parameter for generation |
| `ai.llms.token_count.prompt` | Number of tokens in the prompt |
| `ai.llms.token_count.completion` | Number of tokens in the completion |
| `ai.llms.token_count.total` | Total number of tokens used |
| `ai.llms.latency` | Time taken for the LLM to generate a response |

Sources: [packages/opentelemetry-instrumentation-openai/pyproject.toml:30](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:30]()

## Trace Data Flow

The following diagram illustrates how trace data flows from your application through the OpenLLMetry instrumentations to your observability backend:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant LLMClient as "LLM Provider Client"
    participant Instr as "OpenLLMetry Instrumentation"
    participant OTel as "OpenTelemetry API/SDK"
    participant Backend as "Observability Backend"
    
    App->>LLMClient: Call LLM API (e.g., create completion)
    LLMClient->>Instr: Intercepted by instrumentation
    Instr->>OTel: Start span with request details
    Instr->>LLMClient: Forward call to original method
    LLMClient->>LLMProvider: Send API request
    LLMProvider-->>LLMClient: Return API response
    LLMClient-->>Instr: Return result
    Instr->>OTel: End span with response details
    Instr-->>App: Return result to application
    OTel->>Backend: Export telemetry data
```

Sources: [packages/opentelemetry-instrumentation-openai/pyproject.toml:9-54](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:9-55]()

## Conclusion

OpenLLMetry's LLM provider instrumentations offer a standardized approach to gaining observability into your LLM application's interactions with various LLM services. By providing consistent telemetry data across different providers, these instrumentations enable comprehensive monitoring, debugging, and analysis of your LLM application's behavior.

For detailed documentation on specific LLM provider instrumentations, see:
- [OpenAI](#4.1)
- [Anthropic](#4.2)
- [AWS Bedrock](#4.3)
- [Google AI](#4.4)
- [Other LLM Providers](#4.5)

---

# Page: OpenAI

# OpenAI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py)

</details>



## Purpose and Scope

This page documents the OpenAI instrumentation package (`opentelemetry-instrumentation-openai`), which provides automatic telemetry collection for applications using the OpenAI Python SDK. This instrumentation captures spans, metrics, and events for OpenAI API calls including chat completions, text completions, embeddings, and image generation.

The instrumentation supports both OpenAI v0.x (legacy) and v1.x+ versions of the OpenAI Python SDK, as well as Azure OpenAI deployments. For information about other LLM provider instrumentations, see [Other LLM Providers](#4.5). For AI orchestration framework instrumentation (e.g., LangChain using OpenAI), see [LangChain](#5.1).

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:1-65](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:20-30]()

## Architecture Overview

The OpenAI instrumentation uses a wrapper-based architecture that intercepts OpenAI SDK method calls to inject telemetry collection. The instrumentation operates at the client method level, wrapping specific API operations before they execute.

```mermaid
graph TB
    App["Application Code<br/>openai_client.chat.completions.create()"]
    
    subgraph "OpenAI Instrumentation"
        Instrumentor["OpenAIInstrumentor"]
        ChatWrapper["chat_wrapper()<br/>chat_wrappers.py:68-163"]
        CompletionWrapper["completion_wrapper()<br/>completion_wrappers.py:48-83"]
        EmbeddingsWrapper["embeddings_wrapper()<br/>embeddings_wrappers.py:54-115"]
        ImageWrapper["image_gen_metrics_wrapper()<br/>image_gen_wrappers.py:18-68"]
        
        subgraph "Telemetry Components"
            Tracer["OpenTelemetry Tracer"]
            Meter["OpenTelemetry Meter"]
            EventLogger["Event Logger"]
        end
        
        subgraph "Helper Utilities"
            HandleRequest["_handle_request()<br/>Sets request attributes"]
            HandleResponse["_handle_response()<br/>Sets response attributes"]
            StreamHandler["ChatStream Proxy<br/>chat_wrappers.py:601-854"]
        end
    end
    
    OpenAISDK["OpenAI Python SDK<br/>openai.chat.completions<br/>openai.completions<br/>openai.embeddings"]
    
    App --> Instrumentor
    Instrumentor --> ChatWrapper
    Instrumentor --> CompletionWrapper
    Instrumentor --> EmbeddingsWrapper
    Instrumentor --> ImageWrapper
    
    ChatWrapper --> HandleRequest
    ChatWrapper --> HandleResponse
    ChatWrapper --> StreamHandler
    
    ChatWrapper --> Tracer
    ChatWrapper --> Meter
    ChatWrapper --> EventLogger
    
    ChatWrapper --> OpenAISDK
    CompletionWrapper --> OpenAISDK
    EmbeddingsWrapper --> OpenAISDK
    ImageWrapper --> OpenAISDK
```

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:67-163](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py:48-83](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:54-115]()

## API Coverage and Span Names

The instrumentation provides telemetry for four primary OpenAI API categories:

| API Type | Span Name | Wrapper Location | Sync/Async Support |
|----------|-----------|------------------|-------------------|
| Chat Completions | `openai.chat` | [chat_wrappers.py:58]() | Both |
| Text Completions (Legacy) | `openai.completion` | [completion_wrappers.py:42]() | Both |
| Embeddings | `openai.embeddings` | [embeddings_wrappers.py:48]() | Both |
| Image Generation | N/A (metrics only) | [image_gen_wrappers.py:18-68]() | Sync |

### Chat Completions

The chat completions API is the primary modern interface for OpenAI models. The instrumentation handles:

- Standard non-streaming requests
- Streaming responses with token-by-token delivery
- Tool/function calling with multiple tool invocations
- Multi-turn conversations with message history
- Reasoning models with extended thinking (o1, o3 series)
- Azure OpenAI deployments with content filtering

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:67-163]()

### Text Completions

The legacy completions API is maintained for backward compatibility. The instrumentation supports:

- Single and multi-prompt completions
- Streaming text generation
- Token usage tracking

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py:48-119]()

### Embeddings

The embeddings API converts text inputs into vector representations. The instrumentation captures:

- Single and batch embedding requests
- Token usage and vector dimensions
- Support for `with_raw_response` wrappers

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:54-181]()

## Telemetry Data Collection

### Span Attributes

The instrumentation follows OpenTelemetry semantic conventions for generative AI, capturing standardized attributes on each span:

```mermaid
graph LR
    subgraph "Request Attributes"
        ReqModel["gen_ai.request.model"]
        ReqTemp["gen_ai.request.temperature"]
        ReqMaxTokens["gen_ai.request.max_tokens"]
        ReqTopP["gen_ai.request.top_p"]
        ReqReasoning["llm.request.reasoning_effort"]
    end
    
    subgraph "Response Attributes"
        RespModel["gen_ai.response.model"]
        RespID["gen_ai.response.id"]
        RespFingerprint["llm.openai.response.system_fingerprint"]
        ServiceTier["openai.response.service_tier"]
    end
    
    subgraph "Usage Attributes"
        InputTokens["gen_ai.usage.input_tokens"]
        OutputTokens["gen_ai.usage.output_tokens"]
        TotalTokens["llm.usage.total_tokens"]
        ReasoningTokens["llm.usage.reasoning_tokens"]
        CacheTokens["llm.usage.cache_read_input_tokens"]
    end
    
    subgraph "Content Attributes<br/>(if privacy enabled)"
        Prompts["gen_ai.prompt.N.content<br/>gen_ai.prompt.N.role"]
        Completions["gen_ai.completion.N.content<br/>gen_ai.completion.N.role"]
        ToolCalls["gen_ai.prompt.N.tool_calls.M.name<br/>gen_ai.prompt.N.tool_calls.M.arguments"]
    end
    
    subgraph "System Attributes"
        System["gen_ai.system<br/>(openai, Azure, AWS, etc)"]
        BaseURL["llm.openai.api_base"]
        Streaming["llm.is_streaming"]
    end
```

**Attribute Setting:** Request attributes are set in [shared/__init__.py:105-191](), response attributes in [shared/__init__.py:193-248](), and reasoning attributes in [shared/chat_wrappers.py:291-350]().

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:31-400](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:291-350]()

### Metrics Collection

The instrumentation records several histogram and counter metrics to enable performance analysis and cost tracking:

| Metric Name | Type | Labels | Purpose |
|-------------|------|--------|---------|
| `gen_ai.client.token.usage` | Histogram | `gen_ai.token.type` (input/output) | Token consumption per request |
| `gen_ai.client.operation.duration` | Histogram | `gen_ai.operation.name` | Request latency |
| `gen_ai.client.generative_ai.client.operation.duration` | Histogram | `stream=true/false` | Operation timing by streaming mode |
| Chat: choice counter | Counter | `llm.response.finish_reason` | Number of completion choices |
| Embeddings: vector size | Counter | N/A | Embedding vector dimensions |
| Streaming: time to first token | Histogram | N/A | Latency until first streaming chunk |
| Streaming: time to generate | Histogram | N/A | Time from first token to completion |

**Metrics Implementation:** Token metrics in [shared/chat_wrappers.py:405-413](), duration metrics in [shared/chat_wrappers.py:363-392](), streaming metrics in [shared/chat_wrappers.py:719-770]().

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:363-413](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:230-268]()

### Event Emission (Log Records)

Starting with OpenTelemetry 1.37.0+, the instrumentation can emit events as log records instead of using legacy span attributes. This is controlled by the `use_legacy_attributes` configuration:

```mermaid
graph TB
    Config["Config.use_legacy_attributes"]
    EventLogger["Config.event_logger"]
    
    Decision{"should_emit_events()"}
    
    LegacyPath["Set Span Attributes<br/>gen_ai.prompt.N.content<br/>gen_ai.completion.N.content"]
    EventPath["Emit Log Events<br/>gen_ai.user.message<br/>gen_ai.assistant.message<br/>gen_ai.tool.message<br/>gen_ai.choice"]
    
    Config --> Decision
    EventLogger --> Decision
    
    Decision -->|"use_legacy_attributes=True"| LegacyPath
    Decision -->|"use_legacy_attributes=False<br/>+ event_logger exists"| EventPath
    
    EventPath --> MessageEvent["MessageEvent<br/>content, role, tool_calls"]
    EventPath --> ChoiceEvent["ChoiceEvent<br/>index, finish_reason, message"]
```

**Event Types:** `MessageEvent` and `ChoiceEvent` are defined in [shared/event_models.py](), emitted via [shared/event_emitter.py](), with emission logic in [shared/chat_wrappers.py:271-280, 352-359]().

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:183-190](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:271-280]()

## Streaming Response Handling

Streaming responses require special handling because the response is delivered incrementally rather than all at once. The instrumentation uses a proxy pattern to accumulate streaming chunks while maintaining the original streaming interface.

```mermaid
graph TB
    Request["Chat Request<br/>stream=True"]
    
    Wrapper["chat_wrapper()"]
    OpenAI["OpenAI SDK<br/>Returns Stream/AsyncStream"]
    
    Proxy["ChatStream Proxy<br/>ObjectProxy wrapper<br/>chat_wrappers.py:601-854"]
    
    subgraph "ChatStream State"
        State1["_complete_response = {}"]
        State2["_first_token = True"]
        State3["_time_of_first_token"]
        State4["_cleanup_lock"]
    end
    
    subgraph "Iteration Hooks"
        Next["__next__() / __anext__()<br/>Process each chunk"]
        Accumulate["_accumulate_stream_items()<br/>Build complete response"]
        ProcessItem["_process_item()<br/>Record TTFT metric"]
    end
    
    subgraph "Cleanup"
        Complete["_process_complete_response()<br/>Set final attributes & metrics"]
        Ensure["_ensure_cleanup()<br/>Thread-safe fallback"]
        Del["__del__()<br/>Garbage collection hook"]
    end
    
    Request --> Wrapper
    Wrapper --> OpenAI
    OpenAI --> Proxy
    
    Proxy --> State1
    Proxy --> State2
    Proxy --> State3
    Proxy --> State4
    
    Proxy --> Next
    Next --> ProcessItem
    ProcessItem --> Accumulate
    
    Next -->|"StopIteration"| Complete
    Next -->|"Exception"| Ensure
    Proxy --> Del
    Del --> Ensure
    
    Complete --> Metrics["Record token usage<br/>Duration metrics<br/>Choice counts"]
    Complete --> Attributes["Set span attributes<br/>gen_ai.usage.*"]
```

**Key Implementation Details:**

1. **Proxy Pattern:** [ChatStream:601-854]() extends `ObjectProxy` from `wrapt` to wrap the streaming response while intercepting iteration methods.

2. **Accumulation:** Each chunk is processed by [_accumulate_stream_items() in shared/chat_wrappers.py](), building a complete response dictionary that mirrors the non-streaming response format.

3. **Time to First Token (TTFT):** Recorded on the first chunk in [_process_item():719-725](), measuring latency until streaming begins.

4. **Thread Safety:** The [_cleanup_lock:644]() prevents duplicate metric recording and span closure when cleanup occurs from multiple code paths (normal iteration completion, exception handling, garbage collection).

5. **Context Manager Support:** Implements `__enter__`/`__exit__` and `__aenter__`/`__aexit__` to work with `with` statements while ensuring cleanup.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:601-854]()

## Tool Calling and Function Execution

The instrumentation captures tool/function calling patterns used in agentic workflows:

```mermaid
graph TB
    subgraph "Request Phase"
        ToolDef["Tool Definitions<br/>kwargs.get('tools')<br/>kwargs.get('functions')"]
        SetTools["set_tools_attributes()<br/>shared/__init__.py:88-103"]
        ToolAttrs["Span Attributes:<br/>llm.request.functions.N.name<br/>llm.request.functions.N.parameters"]
    end
    
    subgraph "Assistant Message with Tool Calls"
        AssistantMsg["Message role='assistant'<br/>tool_calls=[...]"]
        ParseTools["_parse_tool_calls()<br/>chat_wrappers.py:1003-1034"]
        ToolCallAttrs["gen_ai.prompt.N.tool_calls.M.id<br/>gen_ai.prompt.N.tool_calls.M.name<br/>gen_ai.prompt.N.tool_calls.M.arguments"]
    end
    
    subgraph "Tool Result Message"
        ToolMsg["Message role='tool'<br/>tool_call_id='xyz'<br/>content='result'"]
        ToolMsgAttrs["gen_ai.prompt.N.content<br/>gen_ai.prompt.N.tool_call_id"]
    end
    
    subgraph "Response with Tool Calls"
        RespToolCalls["response.choices[0].message.tool_calls"]
        SetCompletions["_set_completions()<br/>chat_wrappers.py:494-561"]
        CompToolAttrs["gen_ai.completion.N.tool_calls.M.id<br/>gen_ai.completion.N.tool_calls.M.name<br/>gen_ai.completion.N.tool_calls.M.arguments"]
    end
    
    ToolDef --> SetTools --> ToolAttrs
    AssistantMsg --> ParseTools --> ToolCallAttrs
    ToolMsg --> ToolMsgAttrs
    RespToolCalls --> SetCompletions --> CompToolAttrs
```

**Tool Call Types:** The instrumentation handles both modern `tool_calls` (OpenAI v1.x) and legacy `function_call` formats, with backward compatibility logic in [_parse_tool_calls():1003-1034]().

**Pydantic Support:** Tool calls can be Pydantic models or dictionaries, with automatic conversion in [_is_chat_message_function_tool_call():1037-1054]() and [_is_function_call():1057-1062]().

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:88-103](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:470-561, 1003-1062]()

## Reasoning Tokens (o1/o3 Models)

OpenAI's reasoning models (o1-preview, o1-mini, o3-mini) generate additional "reasoning tokens" during extended thinking. The instrumentation captures these separately from standard tokens:

```mermaid
graph TB
    subgraph "Request Attributes"
        ReasoningEffort["kwargs.get('reasoning_effort')<br/>Values: 'low', 'medium', 'high'"]
        SetEffort["_set_span_attribute()<br/>SpanAttributes.LLM_REQUEST_REASONING_EFFORT<br/>chat_wrappers.py:292-297"]
    end
    
    subgraph "Response Token Details"
        Usage["response.usage"]
        CompletionDetails["usage.completion_tokens_details"]
        ReasoningTokens["completion_tokens_details.reasoning_tokens"]
    end
    
    subgraph "Attribute Recording"
        Extract["Extract reasoning_tokens<br/>chat_wrappers.py:331-349"]
        SetTokens["_set_span_attribute()<br/>SpanAttributes.LLM_USAGE_REASONING_TOKENS<br/>chat_wrappers.py:346-350"]
    end
    
    ReasoningEffort --> SetEffort
    Usage --> CompletionDetails --> ReasoningTokens
    ReasoningTokens --> Extract --> SetTokens
    
    Note1["Reasoning tokens are NOT included<br/>in prompt_tokens or completion_tokens<br/>but ARE in total_tokens"]
    
    SetTokens -.-> Note1
```

**Version Support:** Reasoning attributes are only set when [is_reasoning_supported():25-30]() returns `True` (OpenAI SDK >= 1.58.0).

**Token Breakdown:** For reasoning models:
- `prompt_tokens`: Input tokens
- `completion_tokens`: Output text tokens (excluding reasoning)
- `reasoning_tokens`: Tokens used during internal reasoning
- `total_tokens`: Sum of all three

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:291-350](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:25-30]()

## Azure OpenAI Support

The instrumentation automatically detects and handles Azure OpenAI deployments with specific considerations:

```mermaid
graph TB
    subgraph "Detection"
        Client["instance._client"]
        CheckType["isinstance(client,<br/>AzureOpenAI or AsyncAzureOpenAI)"]
        BaseURL["client.base_url<br/>Contains 'openai.azure.com'"]
    end
    
    subgraph "Vendor Attribution"
        GetURL["_get_openai_base_url(instance)"]
        GetVendor["_get_vendor_from_url(base_url)<br/>shared/__init__.py:293-306"]
        SetSystem["gen_ai.system = 'Azure'"]
    end
    
    subgraph "Azure-Specific Attributes"
        APIVersion["llm.openai.api_version"]
        Deployment["Deployment name in URL"]
        BaseAttr["llm.openai.api_base"]
    end
    
    subgraph "Content Filtering"
        PromptFilter["prompt_filter_results<br/>Array of filter results"]
        ContentFilter["content_filter_results<br/>Per-choice filtering"]
        FilterReasons["Filtered: hate, self_harm,<br/>sexual, violence<br/>With severity levels"]
        ErrorFilter["Prompt filter errors<br/>ResponsibleAIPolicyViolation<br/>gen_ai.prompt.prompt_error"]
    end
    
    Client --> CheckType
    BaseURL --> GetVendor
    GetURL --> GetVendor
    GetVendor --> SetSystem
    
    CheckType --> APIVersion
    CheckType --> Deployment
    
    SetSystem --> BaseAttr
    
    PromptFilter --> FilterReasons
    ContentFilter --> FilterReasons
    ErrorFilter --> FilterReasons
```

**Azure Detection:** The vendor is identified in [_get_vendor_from_url():293-306]() by checking for `openai.azure.com` in the base URL.

**Model Name Handling:** Azure deployments use deployment names, not model names. The instrumentation records both the deployment name (request) and underlying model (response).

**Content Filtering:** Azure OpenAI enforces content safety policies. The instrumentation captures:
- **Prompt filters:** Recorded in `gen_ai.prompt.prompt_filter_results` attribute [_log_prompt_filter():250-256]()
- **Completion filters:** Recorded per-choice in `gen_ai.completion.N.content_filter_results` [_set_completions():505-510]()
- **Filter errors:** When prompts violate policies, the error details (including severity) are captured in `gen_ai.prompt.prompt_error` [_set_response_attributes():198-204]()

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:41-72, 284-306](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:505-516]()

## Privacy and Content Filtering

The instrumentation provides privacy controls to prevent sensitive data from being sent to observability backends:

| Configuration | Environment Variable | Default | Effect |
|--------------|---------------------|---------|--------|
| Content tracing | `TRACELOOP_TRACE_CONTENT` | `true` | When `false`, prompts and completions are not captured as span attributes |
| Event emission | `use_legacy_attributes` | `true` | When `false` and logger configured, emits events instead of attributes |
| Context override | `override_enable_content_tracing` (context var) | N/A | Programmatically enables content per-request |

**Implementation:**

```mermaid
graph TB
    Check["should_send_prompts()<br/>utils.py:177-180"]
    
    EnvVar["TRACELOOP_TRACE_CONTENT env var"]
    ContextOverride["context_api.get_value(<br/>'override_enable_content_tracing')"]
    
    Decision{"Content tracing<br/>enabled?"}
    
    SetPrompts["_set_prompts()<br/>Set gen_ai.prompt.N.content"]
    SetCompletions["_set_completions()<br/>Set gen_ai.completion.N.content"]
    
    Skip["Skip content attributes<br/>Only metadata recorded"]
    
    EnvVar --> Check
    ContextOverride --> Check
    Check --> Decision
    
    Decision -->|"Yes"| SetPrompts
    Decision -->|"Yes"| SetCompletions
    Decision -->|"No"| Skip
    
    Note1["Metadata always recorded:<br/>- Token counts<br/>- Model names<br/>- Finish reasons<br/>- Response IDs"]
    
    Skip -.-> Note1
```

**Content Attributes Controlled:**
- `gen_ai.prompt.N.content` (user messages)
- `gen_ai.completion.N.content` (assistant responses)
- `gen_ai.prompt.N.tool_calls.M.arguments` (tool arguments)
- Event emission (when using log records)

**Always Recorded (regardless of privacy setting):**
- Token usage metrics
- Model and system identifiers
- Response IDs and fingerprints
- Finish reasons
- Error types and status codes

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:177-180](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:282-288, 357-359]()

## Trace Context Propagation

The instrumentation can inject trace context into OpenAI API requests, enabling distributed tracing across service boundaries. This is controlled by `Config.enable_trace_context_propagation`:

```mermaid
graph LR
    Config["Config.enable_trace_context_propagation"]
    
    subgraph "Context Injection"
        Span["Current Span"]
        CreateContext["set_span_in_context(span)"]
        Propagator["TraceContextTextMapPropagator"]
        Headers["extra_headers (v1.x)<br/>or headers (v0.x)"]
    end
    
    subgraph "HTTP Headers"
        Traceparent["traceparent:<br/>00-trace_id-span_id-flags"]
        Tracestate["tracestate:<br/>vendor-specific state"]
    end
    
    subgraph "OpenAI API"
        Request["POST /v1/chat/completions"]
        ReceiveHeaders["OpenAI receives trace headers"]
    end
    
    Config -->|"enabled"| Span
    Span --> CreateContext
    CreateContext --> Propagator
    Propagator --> Headers
    
    Headers --> Traceparent
    Headers --> Tracestate
    
    Traceparent --> Request
    Tracestate --> Request
    Request --> ReceiveHeaders
```

**Implementation:** The [propagate_trace_context():389-399]() function injects W3C Trace Context headers into the request, with version-specific handling for OpenAI v0.x vs v1.x SDK differences.

**Use Cases:**
- Correlating OpenAI API latency with application traces
- Debugging specific requests in OpenAI logs
- Building end-to-end distributed traces across services

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:389-399](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:288-289]()

## Error Handling and Exception Recording

The instrumentation captures and records exceptions that occur during API calls:

```mermaid
graph TB
    TryBlock["try:<br/>response = wrapped(*args, **kwargs)"]
    
    subgraph "Exception Handling"
        Catch["except Exception as e"]
        Duration["Calculate duration<br/>(if start_time exists)"]
        ErrorType["error.type = e.__class__.__name__"]
        
        SetAttr["span.set_attribute(ERROR_TYPE, name)"]
        RecordException["span.record_exception(e)"]
        SetStatus["span.set_status(Status(ERROR, str(e)))"]
        EndSpan["span.end()"]
    end
    
    subgraph "Metrics"
        DurationMetric["duration_histogram.record()<br/>with error.type label"]
        ExceptionCounter["exception_counter.add(1)<br/>with error.type label"]
    end
    
    Reraise["raise e"]
    
    TryBlock --> Catch
    Catch --> Duration
    Duration --> ErrorType
    
    ErrorType --> SetAttr
    ErrorType --> RecordException
    ErrorType --> SetStatus
    ErrorType --> EndSpan
    
    ErrorType --> DurationMetric
    ErrorType --> ExceptionCounter
    
    EndSpan --> Reraise
```

**Exception Information Captured:**
- **Span Status:** Set to `ERROR` with exception message
- **Error Type Attribute:** Class name of the exception (e.g., `RateLimitError`, `APIError`)
- **Exception Event:** Full stack trace recorded on the span
- **Metrics:** Duration and exception counters tagged with error type

**Common Error Types:**
- `RateLimitError`: Rate limit exceeded
- `APIConnectionError`: Network/connection failures
- `AuthenticationError`: Invalid API key
- `BadRequestError`: Invalid request parameters
- `APIError`: General API errors

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:100-118](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:83-101]()

## Configuration and Initialization

The instrumentation configuration is managed through a singleton `Config` class:

```python
# Key configuration options
Config.use_legacy_attributes = True  # Use span attributes vs. events
Config.event_logger = None  # Set to Logger instance for event emission
Config.enable_trace_context_propagation = False  # Inject trace headers
Config.exception_logger = None  # Custom exception handler
Config.upload_base64_image = None  # Custom image upload function
```

**Common Configuration Patterns:**

1. **Enable Event Emission:**
```python
from opentelemetry._logs import set_logger_provider
from opentelemetry.instrumentation.openai.shared.config import Config

logger_provider = set_logger_provider(...)
Config.use_legacy_attributes = False
Config.event_logger = logger_provider.get_logger(...)
```

2. **Disable Content Tracing:**
```python
import os
os.environ["TRACELOOP_TRACE_CONTENT"] = "false"
```

3. **Enable Trace Propagation:**
```python
from opentelemetry.instrumentation.openai.shared.config import Config
Config.enable_trace_context_propagation = True
```

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/config.py](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:177-190]()

## Testing and Validation

The instrumentation includes comprehensive test coverage using VCR.py to record and replay HTTP interactions:

| Test Category | Test File | Key Validations |
|--------------|-----------|-----------------|
| Chat completions | [test_chat.py]() | Standard, streaming, tool calls, reasoning |
| Azure OpenAI | [test_azure.py]() | Azure-specific attributes, content filtering |
| Completions | [test_completions.py]() | Legacy API, streaming |
| Embeddings | [test_embeddings.py]() | Single/batch, raw responses |
| Events | All test files | Event emission vs. legacy attributes |

**Test Fixtures:**

```mermaid
graph TB
    subgraph "Instrumentation Modes"
        Legacy["instrument_legacy<br/>use_legacy_attributes=True"]
        WithContent["instrument_with_content<br/>Events + content"]
        NoContent["instrument_with_no_content<br/>Events, no content"]
    end
    
    subgraph "Exporters"
        SpanExporter["InMemorySpanExporter"]
        LogExporter["InMemoryLogExporter"]
    end
    
    subgraph "OpenAI Clients"
        Client["openai_client<br/>OpenAI()"]
        AsyncClient["async_openai_client<br/>AsyncOpenAI()"]
        AzureClient["azure_openai_client<br/>AzureOpenAI()"]
        MockClient["mock_openai_client<br/>Local mock server"]
    end
    
    Legacy --> SpanExporter
    WithContent --> LogExporter
    NoContent --> LogExporter
    
    Client --> VCR["VCR Cassettes<br/>cassettes/*.yaml"]
    AsyncClient --> VCR
    AzureClient --> VCR
    MockClient --> LocalServer["Local test server<br/>:5002"]
```

**Test Data:** Pre-recorded API interactions are stored in [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/](), enabling deterministic tests without real API calls.

**Sources:** [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py](), [packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py]()

---

# Page: Anthropic

# Anthropic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/config.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/config.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/utils.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/utils.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_image_with_history.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_image_with_history.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_streaming_helper_methods_legacy.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_streaming_helper_methods_legacy.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_sync_streaming_helper_methods_legacy.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_sync_streaming_helper_methods_legacy.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_text_stream_helper_method_legacy.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_text_stream_helper_method_legacy.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/conftest.py](packages/opentelemetry-instrumentation-anthropic/tests/conftest.py)
- [packages/opentelemetry-instrumentation-anthropic/tests/test_completion.py](packages/opentelemetry-instrumentation-anthropic/tests/test_completion.py)
- [packages/opentelemetry-instrumentation-anthropic/tests/test_messages.py](packages/opentelemetry-instrumentation-anthropic/tests/test_messages.py)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/sample-app/sample_app/anthropic_vision_base64_example.py](packages/sample-app/sample_app/anthropic_vision_base64_example.py)

</details>



This document provides technical documentation for the Anthropic instrumentation in OpenLLMetry. The instrumentation enables automatic telemetry collection for applications using Anthropic's Claude AI models via their Python client library. It captures detailed observability data including traces, spans, metrics, and context for Anthropic API calls.

## Overview

The Anthropic instrumentation intercepts calls to the Anthropic API and wraps them with OpenTelemetry instrumentation to collect observability data. It supports both synchronous and asynchronous methods, streaming responses, multi-modal content (including images), and tool usage.

```mermaid
flowchart TD
    subgraph "Application Code"
        App["User Application"]
    end
    
    subgraph "Anthropic Client Library"
        CompletionsAPI["Completions API"]
        MessagesAPI["Messages API"]
        AsyncAPI["Async Variants"]
        PromptCachingAPI["Prompt Caching API"]
    end
    
    subgraph "OpenLLMetry Instrumentation"
        AnthropicInstr["AnthropicInstrumentor"]
        Wrappers["API Method Wrappers"]
        MetricsCollectors["Metrics Collectors"]
        StreamingHandlers["Streaming Response Handlers"]
    end
    
    subgraph "OpenTelemetry"
        Spans["OTel Spans"]
        Metrics["OTel Metrics"]
        Exporters["OTel Exporters"]
    end
    
    App -->|"Uses"| CompletionsAPI & MessagesAPI & AsyncAPI & PromptCachingAPI
    
    AnthropicInstr -->|"Wraps"| CompletionsAPI & MessagesAPI & AsyncAPI & PromptCachingAPI
    AnthropicInstr -->|"Initializes"| Wrappers & MetricsCollectors & StreamingHandlers
    
    Wrappers -->|"Create"| Spans
    MetricsCollectors -->|"Record"| Metrics
    StreamingHandlers -->|"Process"| Spans
    
    Spans & Metrics -->|"Exported via"| Exporters
```

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:747-846]()

## Instrumented Methods

The Anthropic instrumentation automatically instruments the following methods:

| API Method | Span Name | Description |
|------------|-----------|-------------|
| `Completions.create` | `anthropic.completion` | Synchronous completions API |
| `AsyncCompletions.create` | `anthropic.completion` | Asynchronous completions API |
| `Messages.create` | `anthropic.chat` | Synchronous chat messages API |
| `AsyncMessages.create` | `anthropic.chat` | Asynchronous chat messages API |
| `Messages.stream` | `anthropic.chat` | Synchronous streaming chat API |
| `AsyncMessages.stream` | `anthropic.chat` | Asynchronous streaming chat API |
| Prompt caching variants | `anthropic.chat` | Beta prompt caching API methods |

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:46-109]()

## Installation and Setup

### Basic Setup

To use the Anthropic instrumentation:

```python
from opentelemetry.instrumentation.anthropic import AnthropicInstrumentor

# Simple initialization
AnthropicInstrumentor().instrument()

# Then use Anthropic client as normal
from anthropic import Anthropic
client = Anthropic()
response = client.messages.create(
    model="claude-3-opus-20240229",
    messages=[{"role": "user", "content": "Hello, Claude!"}]
)
```

### Advanced Configuration

The `AnthropicInstrumentor` class accepts several configuration options:

```python
AnthropicInstrumentor(
    # Calculate and enrich token usage information
    enrich_token_usage=True,
    
    # Custom exception logger function
    exception_logger=my_exception_logger,
    
    # Function that returns common attributes for metrics
    get_common_metrics_attributes=lambda: {"environment": "production"},
    
    # Async function to handle base64 image uploads for tracing
    upload_base64_image=my_image_upload_function
).instrument()
```

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:747-764]()

## Captured Telemetry Data

### Span Attributes

The instrumentation captures detailed information in span attributes:

#### Request Attributes
- `llm.request.model` - The model used for the request
- `llm.request.max_tokens` - Maximum tokens requested
- `llm.request.temperature` - Temperature setting
- `llm.request.top_p` - Top-p sampling value
- `llm.frequency_penalty` - Frequency penalty setting
- `llm.presence_penalty` - Presence penalty setting
- `llm.is_streaming` - Whether streaming was enabled
- `llm.prompts.*.role` - Role of each message in the prompt
- `llm.prompts.*.content` - Content of each message
- `llm.request.functions.*` - Tool/function definitions

#### Response Attributes
- `llm.response.model` - Model used for completion
- `gen_ai.response.id` - Unique response ID
- `llm.completions.*.finish_reason` - Reason for completion stopping
- `llm.completions.*.role` - Role in the completion
- `llm.completions.*.content` - Content of the completion
- `llm.completions.*.tool_calls.*` - Tool call information if present
- `llm.usage.prompt_tokens` - Number of prompt tokens
- `llm.usage.completion_tokens` - Number of completion tokens
- `llm.usage.total_tokens` - Total tokens used
- `llm.usage.cache_read_input_tokens` - Cache-related token metrics
- `llm.usage.cache_creation_input_tokens` - Cache-related token metrics

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:151-205](), [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:216-276]()

### Metrics

The instrumentation collects the following metrics:

| Metric Name | Type | Description |
|-------------|------|-------------|
| `llm.token_usage` | Histogram | Number of input and output tokens used |
| `llm.generation.choices` | Counter | Number of choices returned by completion |
| `llm.operation.duration` | Histogram | Duration of operation in seconds |
| `llm.anthropic.completion.exceptions` | Counter | Number of exceptions during completion |

Each metric includes attributes like model name, response type, and error information for detailed analysis.

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:513-538]()

## Special Features

### Streaming Response Handling

The instrumentation supports streaming responses by transparently yielding each chunk while collecting the necessary telemetry. For streaming responses, a special handler manages the accumulation of response data and sets span attributes after all chunks are processed.

```mermaid
sequenceDiagram
    participant App as Application
    participant Instr as Anthropic Instrumentation
    participant Client as Anthropic Client
    participant API as Anthropic API
    
    App->>Instr: client.messages.stream(...)
    Instr->>Instr: Start span
    Instr->>Client: Call original stream method
    Client->>API: Request stream
    API-->>Client: Stream response chunks
    
    loop For each chunk
        Client-->>Instr: Yield chunk
        Instr-->>App: Yield chunk
        Instr->>Instr: Process and accumulate chunk data
    end
    
    Instr->>Instr: Calculate final metrics
    Instr->>Instr: Set span attributes
    Instr->>Instr: End span
```

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:128-202]()

### Multi-modal Content Support

The instrumentation supports multi-modal content including images. When configured with an `upload_base64_image` function, it can automatically process base64-encoded images in messages:

```python
async def upload_base64_image(trace_id, span_id, image_name, base64_string):
    """Upload image to storage and return URL"""
    # Implementation to store image and return URL
    return f"https://storage.example.com/{image_name}"

# Configure instrumentation with image upload capability
AnthropicInstrumentor(
    upload_base64_image=upload_base64_image
).instrument()
```

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:116-125](), [packages/sample-app/sample_app/anthropic_vision_base64_example.py:1-65]()

### Thinking Content Support

The Anthropic instrumentation can capture special "thinking" content blocks that Claude may generate. These are tracked as separate completions with a special role attribute:

```python
# When Claude uses thinking content blocks
response = client.messages.create(
    model="claude-3-opus-20240229",
    messages=[{"role": "user", "content": "Solve this step by step: 15 × 32"}]
)

# The thinking step will appear in traces with:
# llm.completions.0.role = "thinking"
# llm.completions.0.content = "To solve 15 × 32, I'll multiply..."
# llm.completions.1.role = "assistant"
# llm.completions.1.content = "15 × 32 = 480"
```

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:231-255]()

## Implementation Architecture

The Anthropic instrumentation uses a wrapper-based approach to instrument the client library:

```mermaid
classDiagram
    class AnthropicInstrumentor {
        -enrich_token_usage: bool
        -exception_logger: Callable
        -get_common_metrics_attributes: Callable
        -upload_base64_image: Callable
        +instrument()
        +uninstrument()
    }
    
    class BaseInstrumentor {
        +instrument()
        +uninstrument()
    }
    
    class WrappedMethods {
        +_wrap()
        +_awrap()
    }
    
    class StreamingHandlers {
        +build_from_streaming_response()
        +abuild_from_streaming_response()
    }
    
    class MetricsCollectors {
        +_create_metrics()
        +_set_token_usage()
    }
    
    class AttributeHelpers {
        +_set_input_attributes()
        +_set_response_attributes()
    }
    
    BaseInstrumentor <|-- AnthropicInstrumentor
    AnthropicInstrumentor --> WrappedMethods : uses
    AnthropicInstrumentor --> StreamingHandlers : uses
    AnthropicInstrumentor --> MetricsCollectors : uses
    WrappedMethods --> AttributeHelpers : calls
    StreamingHandlers --> AttributeHelpers : calls
```

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:747-846]()

## Configuration Options

The `AnthropicInstrumentor` class accepts the following configuration options:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `enrich_token_usage` | bool | `False` | When True, calculates and enriches token usage data |
| `exception_logger` | Callable | `None` | Optional function to handle exceptions |
| `get_common_metrics_attributes` | Callable | `lambda: {}` | Function that provides common attributes for metrics |
| `upload_base64_image` | Callable | `None` | Async function to upload base64 images, allowing image URL tracing |

Sources: [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/config.py:1-12]()

## Example Usage

### Basic Chat Completion

```python
from anthropic import Anthropic
from opentelemetry.instrumentation.anthropic import AnthropicInstrumentor

# Initialize instrumentation
AnthropicInstrumentor().instrument()

# Use client normally
client = Anthropic()
response = client.messages.create(
    model="claude-3-haiku-20240307",
    max_tokens=1000,
    messages=[
        {"role": "user", "content": "What is OpenTelemetry?"}
    ]
)
```

### Asynchronous Streaming

```python
import asyncio
from anthropic import AsyncAnthropic

# Instrumentation is already applied

async def stream_example():
    client = AsyncAnthropic()
    
    # Streaming is automatically instrumented
    async for chunk in await client.messages.stream(
        model="claude-3-sonnet-20240229",
        max_tokens=1000,
        messages=[
            {"role": "user", "content": "Write a short poem about observability"}
        ]
    ):
        if chunk.type == "content_block_delta":
            if chunk.delta.type == "text_delta":
                print(chunk.delta.text, end="")
    print()

asyncio.run(stream_example())
```

### Vision (Multi-modal) Example

```python
import base64
from anthropic import Anthropic
from opentelemetry.instrumentation.anthropic import AnthropicInstrumentor

# Define image upload function
async def upload_image(trace_id, span_id, image_name, base64_data):
    # Implementation to store image and return URL
    return f"https://example.com/storage/{trace_id}/{image_name}"

# Initialize with image upload capability
AnthropicInstrumentor(
    upload_base64_image=upload_image
).instrument()

# Read image
with open("image.jpg", "rb") as f:
    base64_image = base64.b64encode(f.read()).decode("utf-8")

# Use vision capability
client = Anthropic()
response = client.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=1000,
    messages=[{
        "role": "user", 
        "content": [
            {"type": "text", "text": "Describe this image"},
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": base64_image
                }
            }
        ]
    }]
)
```

Sources: [packages/sample-app/sample_app/anthropic_vision_base64_example.py:1-65]()

## Compatibility and Requirements

The Anthropic instrumentation requires:
- anthropic >= 0.3.11
- opentelemetry-api
- opentelemetry-sdk
- opentelemetry-semantic-conventions-ai

---

# Page: AWS Bedrock

# AWS Bedrock

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document describes the `opentelemetry-instrumentation-bedrock` package, which provides OpenTelemetry instrumentation for AWS Bedrock Runtime API calls. The instrumentation captures telemetry data for interactions with various foundation models available through Amazon Bedrock, including models from Anthropic, Meta, AI21 Labs, Cohere, Amazon Titan, and others.

For general LLM provider instrumentation concepts, see [LLM Provider Instrumentations](#4). For framework-specific integration patterns with Bedrock (e.g., LangChain), see [LangChain](#5.1).

**Sources:** [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](), [CHANGELOG.md:102-488]()

## Package Overview

The Bedrock instrumentation package is part of the OpenLLMetry ecosystem and provides automatic telemetry collection for AWS Bedrock API calls. It intercepts calls made through the `boto3` library to the Bedrock Runtime service and generates OpenTelemetry spans with AI-specific semantic conventions.

### Package Information

| Property | Value |
|----------|-------|
| Package Name | `opentelemetry-instrumentation-bedrock` |
| Version | 0.50.1 |
| Repository | https://github.com/traceloop/openllmetry/tree/main/packages/opentelemetry-instrumentation-bedrock |
| License | Apache-2.0 |
| Python Support | >=3.9,<4 |

**Sources:** [packages/opentelemetry-instrumentation-bedrock/pyproject.toml:9-20](), [packages/opentelemetry-instrumentation-bedrock/version.py:1]()

### Dependencies

The package has the following key dependencies:

```toml
opentelemetry-api = "^1.38.0"
opentelemetry-instrumentation = ">=0.59b0"
opentelemetry-semantic-conventions = ">=0.59b0"
opentelemetry-semantic-conventions-ai = "^0.4.13"
anthropic = ">=0.17.0"
tokenizers = ">=0.13.0"
```

**Key dependencies:**
- **anthropic**: Used for token counting with Anthropic Claude models
- **tokenizers**: Used for token counting with other model families
- **boto3**: Target library (test dependency only, not installed by package)

**Sources:** [packages/opentelemetry-instrumentation-bedrock/pyproject.toml:25-32]()

## Installation

The Bedrock instrumentation can be installed independently or as part of the Traceloop SDK:

```bash
# Install independently
pip install opentelemetry-instrumentation-bedrock

# Install with Traceloop SDK (includes all instrumentations)
pip install traceloop-sdk
```

When using the Traceloop SDK, the Bedrock instrumentation is automatically initialized via the `Traceloop.init()` call.

**Sources:** [packages/traceloop-sdk/pyproject.toml:58]()

## Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "AWS SDK Layer"
        Boto3["boto3.client('bedrock-runtime')"]
        subgraph "Bedrock Runtime APIs"
            Invoke["invoke_model()"]
            InvokeStream["invoke_model_with_response_stream()"]
            Converse["converse()"]
            ConverseStream["converse_stream()"]
        end
    end
    
    subgraph "Bedrock Instrumentation"
        Instrumentor["BedrockInstrumentor"]
        Wrapper["API Method Wrappers"]
        TokenCounter["Token Counter<br/>(anthropic + tokenizers)"]
    end
    
    subgraph "Model Providers on Bedrock"
        Anthropic["Anthropic Claude"]
        Meta["Meta Llama"]
        AI21["AI21 Jurassic"]
        Cohere["Cohere Command"]
        Titan["Amazon Titan"]
        Others["Mistral, etc."]
    end
    
    subgraph "Telemetry Output"
        Spans["Spans with<br/>gen_ai.* attributes"]
        Metrics["Metrics<br/>duration, tokens"]
        Events["Events<br/>prompts, completions"]
    end
    
    App --> Boto3
    Boto3 --> Invoke
    Boto3 --> InvokeStream
    Boto3 --> Converse
    Boto3 --> ConverseStream
    
    Instrumentor --> Wrapper
    Wrapper -.intercepts.-> Invoke
    Wrapper -.intercepts.-> InvokeStream
    Wrapper -.intercepts.-> Converse
    Wrapper -.intercepts.-> ConverseStream
    
    Wrapper --> TokenCounter
    
    Invoke --> Anthropic
    Invoke --> Meta
    Invoke --> AI21
    Invoke --> Cohere
    Invoke --> Titan
    Invoke --> Others
    
    Wrapper --> Spans
    Wrapper --> Metrics
    Wrapper --> Events
```

**Description:** The instrumentation intercepts boto3 Bedrock Runtime API calls and wraps them to capture telemetry. It handles multiple API types (invoke, streaming, converse) and uses model-specific token counters to calculate usage metrics for different foundation model providers.

**Sources:** [packages/opentelemetry-instrumentation-bedrock/pyproject.toml:31-32](), [CHANGELOG.md:319-488]()

## Supported APIs and Operations

The Bedrock instrumentation supports the following AWS Bedrock Runtime APIs:

### Invoke APIs

| API Method | Description | Streaming Support |
|------------|-------------|-------------------|
| `invoke_model()` | Synchronous model invocation | No |
| `invoke_model_with_response_stream()` | Streaming model invocation | Yes |
| `converse()` | Unified conversation API (all models) | No |
| `converse_stream()` | Streaming conversation API | Yes |

### Supported Model Families

The instrumentation handles request/response parsing for multiple model providers:

- **Anthropic Claude** (claude-v2, claude-3, etc.)
- **Meta Llama** (llama2, llama3)
- **Amazon Titan** (titan-text, titan-embed)
- **AI21 Labs** (jurassic-2)
- **Cohere** (command, command-r)
- **Mistral AI**
- Other Bedrock-compatible models

**Sources:** [CHANGELOG.md:319](), [CHANGELOG.md:488](), [CHANGELOG.md:718](), [CHANGELOG.md:833](), [CHANGELOG.md:1065-1077](), [CHANGELOG.md:1091]()

## Instrumentation Behavior

### Span Creation

```mermaid
sequenceDiagram
    participant App as Application
    participant Boto3 as boto3.client
    participant Instr as BedrockInstrumentor
    participant Bedrock as AWS Bedrock
    participant OTel as OpenTelemetry
    
    App->>Boto3: invoke_model(modelId, body)
    Boto3->>Instr: Intercepted call
    Instr->>OTel: Start span "bedrock.invoke_model"
    Note over Instr: Set request attributes:<br/>- gen_ai.request.model<br/>- gen_ai.prompt.N.content<br/>- gen_ai.request.temperature
    Instr->>Bedrock: Execute original call
    Bedrock-->>Instr: Response
    Note over Instr: Set response attributes:<br/>- gen_ai.response.model<br/>- gen_ai.completion.N.content<br/>- gen_ai.usage.input_tokens<br/>- gen_ai.usage.output_tokens
    Instr->>OTel: End span
    Instr->>OTel: Record metrics
    Instr-->>App: Return response
```

**Description:** The instrumentation creates a span for each Bedrock API call, capturing request parameters as span attributes at the start and response data at the end. Token counting is performed using model-specific logic.

**Sources:** [CHANGELOG.md:319](), [CHANGELOG.md:488]()

### Span Attributes

The instrumentation applies AI semantic conventions to capture model interaction details:

#### Request Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `gen_ai.system` | LLM provider system | `"aws_bedrock"` |
| `gen_ai.request.model` | Model identifier | `"anthropic.claude-3-sonnet-20240229-v1:0"` |
| `gen_ai.request.temperature` | Temperature parameter | `0.7` |
| `gen_ai.request.max_tokens` | Max tokens to generate | `1024` |
| `gen_ai.request.top_p` | Top-p sampling parameter | `0.9` |
| `gen_ai.prompt.N.role` | Role of prompt message N | `"user"` |
| `gen_ai.prompt.N.content` | Content of prompt message N | `"Explain quantum computing"` |
| `server.address` | Bedrock endpoint | `"bedrock-runtime.us-east-1.amazonaws.com"` |

#### Response Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `gen_ai.response.model` | Actual model used | `"anthropic.claude-3-sonnet-20240229-v1:0"` |
| `gen_ai.response.id` | Response identifier | `"msg_abc123"` |
| `gen_ai.completion.N.role` | Role of completion message N | `"assistant"` |
| `gen_ai.completion.N.content` | Content of completion message N | `"Quantum computing uses..."` |
| `gen_ai.usage.input_tokens` | Input token count | `45` |
| `gen_ai.usage.output_tokens` | Output token count | `128` |
| `gen_ai.usage.total_tokens` | Total token count | `173` |

**Sources:** [CHANGELOG.md:186](), [CHANGELOG.md:543-611]()

### Guardrails Support

AWS Bedrock Guardrails allow you to apply safety policies to model interactions. The instrumentation captures guardrail information:

| Attribute | Description |
|-----------|-------------|
| `gen_ai.bedrock.guardrail.id` | Guardrail identifier |
| `gen_ai.bedrock.guardrail.version` | Guardrail version |
| Guardrail metrics | Usage and evaluation metrics |

**Sources:** [CHANGELOG.md:186](), [CHANGELOG.md:488]()

## Token Counting

The instrumentation uses different token counting strategies based on the model family:

```mermaid
graph LR
    Request["API Request"]
    ModelCheck{Model Family?}
    Anthropic["Anthropic Token Counter<br/>(anthropic library)"]
    Tokenizers["HuggingFace Tokenizers<br/>(tokenizers library)"]
    ResponseTokens["Response Tokens<br/>(from API response)"]
    
    Request --> ModelCheck
    ModelCheck -->|"Claude models"| Anthropic
    ModelCheck -->|"Other models"| Tokenizers
    Anthropic --> ResponseTokens
    Tokenizers --> ResponseTokens
    ResponseTokens --> Attributes["Span Attributes<br/>+ Metrics"]
```

**Description:** For Anthropic Claude models, the instrumentation uses the `anthropic` library's token counting functionality. For other models (Meta Llama, Titan, etc.), it uses HuggingFace's `tokenizers` library. Response tokens are extracted from the API response when available.

**Sources:** [packages/opentelemetry-instrumentation-bedrock/pyproject.toml:31-32](), [CHANGELOG.md:895](), [CHANGELOG.md:1014]()

## Metrics

The Bedrock instrumentation records OpenTelemetry metrics for monitoring model usage:

### Token Usage Histogram

```
gen_ai.client.token.usage
```

**Type:** Histogram  
**Unit:** tokens  
**Attributes:**
- `gen_ai.operation.name` - Operation type (e.g., `"chat"`, `"embedding"`)
- `gen_ai.request.model` - Model identifier
- `gen_ai.response.model` - Actual model used
- `gen_ai.token.type` - Token type (`"input"`, `"output"`)

### Operation Duration Histogram

```
gen_ai.client.operation.duration
```

**Type:** Histogram  
**Unit:** seconds  
**Attributes:**
- `gen_ai.operation.name` - Operation type
- `gen_ai.request.model` - Model identifier
- `gen_ai.response.model` - Actual model used
- `server.address` - Bedrock endpoint

### Guardrail Metrics

When using Bedrock Guardrails, additional metrics are recorded for policy evaluations and interventions.

**Sources:** [CHANGELOG.md:488](), [CHANGELOG.md:769]()

## Advanced Features

### Streaming Responses

The instrumentation supports streaming APIs (`invoke_model_with_response_stream` and `converse_stream`):

```mermaid
sequenceDiagram
    participant App
    participant Instr as BedrockInstrumentor
    participant Bedrock as AWS Bedrock
    participant OTel
    
    App->>Instr: invoke_model_with_response_stream()
    Instr->>OTel: Start span
    Instr->>Bedrock: Start streaming
    
    loop Each chunk
        Bedrock-->>Instr: Stream chunk
        Note over Instr: Accumulate tokens
        Instr-->>App: Yield chunk
    end
    
    Bedrock-->>Instr: Stream complete
    Note over Instr: Calculate total usage
    Instr->>OTel: Set final attributes
    Instr->>OTel: End span
```

**Key behaviors:**
- Tokens are accumulated across stream chunks
- Final token counts are set when the stream completes
- Non-text content blocks in streams (e.g., tool use) are handled gracefully

**Sources:** [CHANGELOG.md:102](), [CHANGELOG.md:1065]()

### Prompt Caching

AWS Bedrock supports prompt caching to reduce costs and latency for repeated prompts. The instrumentation captures caching metrics:

| Attribute/Metric | Description |
|------------------|-------------|
| `gen_ai.usage.cache_read_tokens` | Tokens read from cache |
| `gen_ai.usage.cache_creation_tokens` | Tokens written to cache |
| Cache-specific metrics | Hit rates and savings |

**Sources:** [CHANGELOG.md:486-492]()

### Cross-Region and ARN Support

The instrumentation supports:
- **Cross-region inference**: Calling models in different AWS regions
- **Model ARNs**: Using Amazon Resource Names instead of model IDs
- **Custom endpoints**: Private endpoints and VPC configurations

**Sources:** [CHANGELOG.md:487]()

### Converse API

The Converse API provides a unified interface across all Bedrock models. The instrumentation supports both synchronous and streaming variants:

```python
# Example Converse API call (captured automatically)
response = bedrock_client.converse(
    modelId="anthropic.claude-3-sonnet-20240229-v1:0",
    messages=[{"role": "user", "content": [{"text": "Hello"}]}]
)
```

The instrumentation:
- Normalizes message formats across model types
- Handles multi-turn conversations
- Captures tool use and function calling
- Supports system messages

**Sources:** [CHANGELOG.md:488]()

## Integration with Frameworks

### LangChain Integration

The Bedrock instrumentation integrates with LangChain's Bedrock providers:

```python
from langchain_aws import ChatBedrock
from traceloop.sdk import Traceloop

Traceloop.init()  # Activates Bedrock instrumentation

# LangChain calls are automatically instrumented
llm = ChatBedrock(model_id="anthropic.claude-3-sonnet-20240229-v1:0")
response = llm.invoke("Explain AI")
```

The instrumentation captures:
- LangChain chain executions (via LangChain instrumentation)
- Underlying Bedrock API calls (via Bedrock instrumentation)
- Hierarchical span structure showing the framework → API call flow

**Sources:** [packages/opentelemetry-instrumentation-langchain/pyproject.toml:50](), [CHANGELOG.md:1091]()

## Privacy Controls

The Bedrock instrumentation respects the `should_send_prompts` configuration:

```python
from traceloop.sdk import Traceloop

Traceloop.init(
    should_send_prompts=False  # Disables prompt/completion content capture
)
```

When `should_send_prompts=False`:
- `gen_ai.prompt.N.content` attributes are not set
- `gen_ai.completion.N.content` attributes are not set
- Metadata (model names, token counts, parameters) is still captured
- Events containing prompt/completion content are not emitted

**Sources:** [CHANGELOG.md:3072]()

## Event-Based Telemetry

Starting from version 0.41.0, the Bedrock instrumentation supports emitting telemetry as OpenTelemetry events (log records) in addition to span attributes. This provides:

- **Structured logging**: Prompts and completions as structured log records
- **Separate storage**: Events can be stored separately from trace spans
- **Better querying**: Easier to search and analyze prompt/completion data
- **Size management**: Large prompts don't bloat span attributes

The event system complements (rather than replaces) span attributes, giving users flexibility in how they collect and analyze LLM data.

**Sources:** [CHANGELOG.md:319](), [CHANGELOG.md:3453]()

## Code Organization

The Bedrock instrumentation package structure:

```
packages/opentelemetry-instrumentation-bedrock/
├── opentelemetry/
│   └── instrumentation/
│       └── bedrock/
│           ├── __init__.py           # BedrockInstrumentor entry point
│           ├── version.py            # Package version
│           └── ...                   # API-specific wrappers
├── tests/                            # Test suite
├── pyproject.toml                    # Package configuration
└── README.md                         # Package documentation
```

**Plugin Registration:** The package registers itself via Python entry points as `bedrock` → `BedrockInstrumentor`, enabling auto-discovery by the OpenTelemetry instrumentation system.

**Sources:** [packages/opentelemetry-instrumentation-bedrock/pyproject.toml:22-23](), [packages/opentelemetry-instrumentation-bedrock/version.py:1]()

## Version History

Key feature additions by version:

| Version | Features |
|---------|----------|
| 0.48.0 | Non-text content block handling in streams |
| 0.46.0 | Guardrail attributes on spans |
| 0.41.0 | Event-based telemetry support |
| 0.39.0 | Prompt caching metrics, ARN/cross-region support, Converse API |
| 0.37.0 | Response ID attribute |
| 0.32.0 | Metrics support |
| 0.21.1 | Streaming API support |
| 0.21.0 | Simple string prompt support |
| 0.20.0 | LangChain session integration |

**Sources:** [CHANGELOG.md:102-1091](), [packages/opentelemetry-instrumentation-bedrock/version.py:1]()

---

# Page: Google AI

# Google AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-alephalpha/pyproject.toml](packages/opentelemetry-instrumentation-alephalpha/pyproject.toml)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml](packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This page documents OpenLLMetry's instrumentation for Google's AI services, including Google Generative AI (Gemini) and Google Vertex AI. For information about other LLM providers, see [Other LLM Providers](#4.5).

## Overview

OpenLLMetry provides instrumentation for Google's AI services to collect telemetry data from applications using these services. The instrumentation captures details about model invocations, including input prompts, generated content, model parameters, and performance metrics.

```mermaid
graph TD
    subgraph "Application Code"
        app["User Application"]
    end
    
    subgraph "OpenLLMetry Instrumentation"
        genai_inst["GoogleGenerativeAiInstrumentor"]
        vertex_inst["VertexAIInstrumentor"]
    end
    
    subgraph "Google AI Services"
        genai["Google Generative AI (Gemini)"]
        vertex["Google Vertex AI"]
    end
    
    subgraph "OpenTelemetry"
        otel["OpenTelemetry SDK"]
        conventions["AI Semantic Conventions"]
    end
    
    app -->|"Uses"| genai
    app -->|"Uses"| vertex
    
    genai_inst -->|"Instruments"| genai
    vertex_inst -->|"Instruments"| vertex
    
    genai_inst -->|"Generates spans"| otel
    vertex_inst -->|"Generates spans"| otel
    
    otel -->|"Follows"| conventions
```

**Diagram: Google AI Instrumentation Architecture**

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:1-51]()

## Google Generative AI (Gemini) Instrumentation

Google Generative AI instrumentation captures telemetry data from applications using Google's Gemini models through the `google-generativeai` Python package.

### Installation

To instrument Google Generative AI, you need to install the appropriate instrumentation package:

```bash
pip install opentelemetry-instrumentation-google-generativeai
```

For automatic instrumentation, you'll need to install the dependency:

```bash
pip install "opentelemetry-instrumentation-google-generativeai[instruments]"
```

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:46-47]()

### Configuration and Usage

The instrumentation can be initialized manually or automatically through the Traceloop SDK:

```python
# Manual initialization
from opentelemetry.instrumentation.google_generativeai import GoogleGenerativeAiInstrumentor

# Initialize the instrumentation
GoogleGenerativeAiInstrumentor().instrument()

# Use the Google Generative AI client as normal
import google.generativeai as genai
genai.configure(api_key="YOUR_API_KEY")
model = genai.GenerativeModel("gemini-pro")
response = model.generate_content("Tell me about OpenTelemetry")
```

When using the Traceloop SDK, the instrumentation is automatically applied:

```python
from traceloop.sdk import Traceloop

# Initialize Traceloop with Google Generative AI instrumentation
Traceloop.init(
    app_name="my-app",
    instrumentations=["google_generativeai"]
)
```

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:49-50]()

### Captured Telemetry Data

The instrumentation captures the following data for Google Generative AI operations:

```mermaid
flowchart TD
    subgraph "Google Generative AI Span"
        prompt["Input Prompt"]
        model["Model Name (e.g., gemini-pro)"]
        params["Generation Parameters"]
        completion["Generated Completion"]
        usage["Token Usage"]
        timing["Response Time"]
    end
    
    api["Google Generative AI API Call"] --> prompt
    api --> model
    api --> params
    api --> completion
    api --> usage
    api --> timing
```

**Diagram: Telemetry Data Captured by Google Generative AI Instrumentation**

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:22-27]()

## Google Vertex AI Instrumentation

Google Vertex AI instrumentation captures telemetry data from applications using Google's Vertex AI platform, which provides access to both Google's proprietary models and managed third-party models.

### Installation and Usage

Similar to other instrumentations, Vertex AI instrumentation can be set up as follows:

```python
# Using Traceloop SDK for automatic instrumentation
from traceloop.sdk import Traceloop

Traceloop.init(
    app_name="my-vertex-ai-app",
    instrumentations=["vertexai"]
)

# Manual instrumentation
from opentelemetry.instrumentation.vertexai import VertexAIInstrumentor
VertexAIInstrumentor().instrument()
```

### Instrumentation Architecture

The Vertex AI instrumentation works by intercepting calls to the Vertex AI client libraries and creating OpenTelemetry spans for each operation.

```mermaid
flowchart TD
    subgraph "Code Flow"
        app["User Application"]
        client["Vertex AI Client"]
        api["Google Cloud API"]
        
        app -->|"Makes request"| client
        client -->|"Sends request"| api
        api -->|"Returns response"| client
        client -->|"Returns response"| app
    end
    
    subgraph "Instrumentation Flow"
        instrumentor["VertexAIInstrumentor"]
        wrapper["API Method Wrapper"]
        span_creation["Create Span"]
        span_attributes["Add Span Attributes"]
        
        instrumentor -->|"Patches"| wrapper
        wrapper -->|"Before API call"| span_creation
        span_creation -->|"During API call"| span_attributes
    end
    
    client -.->|"Intercepted by"| wrapper
```

**Diagram: Vertex AI Instrumentation Process Flow**

## Implementation Details

Both Google AI instrumentations follow the standard OpenLLMetry instrumentation pattern:

1. Extend the `BaseInstrumentor` class
2. Use monkey patching to intercept method calls on the target client libraries
3. Create OpenTelemetry spans with appropriate attributes following AI semantic conventions
4. Propagate context through the call chain

```mermaid
classDiagram
    class BaseInstrumentor {
        +instrument()
        +uninstrument()
        #_instrument(tracer_provider)
        #_uninstrument(tracer_provider)
    }
    
    class GoogleGenerativeAiInstrumentor {
        -_original_methods
        -_tracer_provider
        -_tracer
        +__init__()
        #_instrument(tracer_provider)
        #_uninstrument(tracer_provider)
    }
    
    class VertexAIInstrumentor {
        -_original_methods
        -_tracer_provider
        -_tracer
        +__init__()
        #_instrument(tracer_provider)
        #_uninstrument(tracer_provider)
    }
    
    BaseInstrumentor <|-- GoogleGenerativeAiInstrumentor
    BaseInstrumentor <|-- VertexAIInstrumentor
```

**Diagram: Google AI Instrumentor Class Hierarchy**

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:22-27]()

## Semantic Conventions

The Google AI instrumentations follow the OpenTelemetry AI semantic conventions to ensure consistent and interoperable telemetry data across different LLM providers.

| Attribute | Description | Example |
|-----------|-------------|---------|
| `ai.model.name` | Name of the model | `gemini-pro` |
| `ai.message.role` | Role in the conversation | `user`, `assistant` |
| `ai.message.content` | Content of the message | `"Tell me about OpenTelemetry"` |
| `ai.token.count.prompt` | Number of tokens in the prompt | `12` |
| `ai.token.count.completion` | Number of tokens in the completion | `243` |
| `ai.token.count.total` | Total number of tokens | `255` |

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:26]()

## Comparison with Other Provider Instrumentations

Google AI instrumentation follows similar patterns to other LLM provider instrumentations in OpenLLMetry, making it easy to switch between providers while maintaining consistent telemetry collection.

For information about instrumenting other LLM providers, such as OpenAI or Anthropic, see:
- [OpenAI](#4.1)
- [Anthropic](#4.2)
- [AWS Bedrock](#4.3)
- [Other LLM Providers](#4.5)

## Troubleshooting

Common issues when using Google AI instrumentation include:

1. **Missing dependencies**: Ensure both the instrumentation package and the Google AI client libraries are installed.
2. **API configuration**: Ensure proper API keys and configuration for Google AI services.
3. **Version incompatibilities**: Verify that the versions of the instrumentation and Google AI client libraries are compatible.

For version compatibility information, refer to the package requirements which specify support for the `google-generativeai` library version 0.8.3 and above for testing.

Sources: [packages/opentelemetry-instrumentation-google-generativeai/pyproject.toml:35-40]()

---

# Page: Other LLM Providers

# Other LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/opentelemetry-instrumentation-replicate/pyproject.toml](packages/opentelemetry-instrumentation-replicate/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-watsonx/pyproject.toml](packages/opentelemetry-instrumentation-watsonx/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This page documents the instrumentation for various LLM providers in OpenLLMetry beyond the main providers that have their own dedicated documentation pages. These instrumentations allow you to trace and monitor interactions with Ollama, Mistral AI, IBM WatsonX, Cohere, and other LLM providers using the OpenTelemetry standard.

For information about the main LLM providers, see:
- [OpenAI](#4.1)
- [Anthropic](#4.2)
- [AWS Bedrock](#4.3)
- [Google AI](#4.4)

## Architecture Overview

The instrumentation for these additional LLM providers follows the same pattern as the primary providers, extending the `BaseInstrumentor` class from OpenTelemetry. Each instrumentation package intercepts API calls to its respective LLM provider and creates spans with standardized attributes conforming to OpenTelemetry semantic conventions for AI.

### LLM Provider Instrumentation Architecture

```mermaid
graph TD
    subgraph "OpenLLMetry Core"
        BaseInstr["BaseInstrumentor"]
    end

    subgraph "Other LLM Provider Instrumentations"
        OllamaInstr["OllamaInstrumentor"]
        MistralInstr["MistralAiInstrumentor"]
        WatsonxInstr["WatsonxInstrumentor"]
        CohereInstr["CohereInstrumentor"]
        AlephAlphaInstr["AlephAlphaInstrumentor"]
    end

    subgraph "Client Libraries"
        OllamaClient["Ollama Python Client"]
        MistralClient["Mistral AI Python Client"]
        WatsonxClient["IBM Watsonx Libraries"]
        CohereClient["Cohere Python Client"]
        AlephAlphaClient["AlephAlpha Python Client"]
    end

    BaseInstr --> OllamaInstr & MistralInstr & WatsonxInstr & CohereInstr & AlephAlphaInstr
    
    OllamaInstr -->|"Instruments"| OllamaClient
    MistralInstr -->|"Instruments"| MistralClient
    WatsonxInstr -->|"Instruments"| WatsonxClient
    CohereInstr -->|"Instruments"| CohereClient
    AlephAlphaInstr -->|"Instruments"| AlephAlphaClient

    OllamaClient & MistralClient & WatsonxClient & CohereClient & AlephAlphaClient -->|"Make API Calls"| LLMAPIs["LLM Provider APIs"]
```

Sources: [packages/opentelemetry-instrumentation-ollama/pyproject.toml](packages/opentelemetry-instrumentation-ollama/pyproject.toml), [packages/opentelemetry-instrumentation-mistralai/pyproject.toml](packages/opentelemetry-instrumentation-mistralai/pyproject.toml), [packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py](packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py)

## Ollama Instrumentation

Ollama is an open-source platform for running LLMs locally. The OpenLLMetry instrumentation for Ollama traces all interactions with the Ollama API, providing visibility into prompts, completions, and performance metrics.

### Installation

```bash
pip install opentelemetry-instrumentation-ollama
```

### Configuration

The Ollama instrumentation follows the standard OpenLLMetry configuration pattern:

```python
from opentelemetry.instrumentation.ollama import OllamaInstrumentor

OllamaInstrumentor().instrument()
```

Sources: [packages/opentelemetry-instrumentation-ollama/pyproject.toml:9-51](packages/opentelemetry-instrumentation-ollama/pyproject.toml)

## Mistral AI Instrumentation

Mistral AI is a provider of state-of-the-art language models. The OpenLLMetry instrumentation for Mistral AI traces all interactions with the Mistral AI API.

### Installation

```bash
pip install opentelemetry-instrumentation-mistralai
```

### Configuration

The Mistral AI instrumentation follows the standard OpenLLMetry configuration pattern:

```python
from opentelemetry.instrumentation.mistralai import MistralAiInstrumentor

MistralAiInstrumentor().instrument()
```

Sources: [packages/opentelemetry-instrumentation-mistralai/pyproject.toml:9-51](packages/opentelemetry-instrumentation-mistralai/pyproject.toml)

## IBM WatsonX Instrumentation

IBM WatsonX is IBM's enterprise AI platform. The OpenLLMetry instrumentation for WatsonX traces interactions with both the IBM Watson Machine Learning library and the IBM watsonx.ai library.

### Installation

```bash
pip install opentelemetry-instrumentation-watsonx
```

### Configuration

```python
from opentelemetry.instrumentation.watsonx import WatsonxInstrumentor

WatsonxInstrumentor().instrument()
```

### Instrumented Operations

The WatsonX instrumentation intercepts the following operations in both IBM Watson Machine Learning and IBM watsonx.ai libraries:

```mermaid
graph TD
    subgraph "WatsonxInstrumentor"
        Instrumentor["WatsonxInstrumentor"]
    end

    subgraph "IBM Watson Machine Learning"
        WML_ModelInit["ModelInference.__init__"]
        WML_Generate["ModelInference.generate"]
        WML_GenerateStream["ModelInference.generate_text_stream"]
        WML_GetDetails["ModelInference.get_details"]
    end

    subgraph "IBM watsonx.ai"
        WAI_ModelInit["ModelInference.__init__"]
        WAI_Generate["ModelInference.generate"]
        WAI_GenerateStream["ModelInference.generate_text_stream"] 
        WAI_GetDetails["ModelInference.get_details"]
    end

    Instrumentor -->|"Wraps"| WML_ModelInit & WML_Generate & WML_GenerateStream & WML_GetDetails
    Instrumentor -->|"Wraps"| WAI_ModelInit & WAI_Generate & WAI_GenerateStream & WAI_GetDetails
```

Sources: [packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py:36-93](packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py)

### Span Attributes

The WatsonX instrumentation captures the following attributes in spans:

| Attribute Category | Attributes |
|--------------------|------------|
| API Information | `watsonx.api_base`, `watsonx.api_type`, `watsonx.api_version` |
| Model Information | `llm.request.model`, `llm.response.model` |
| Prompt & Completion | `llm.prompts.0.user`, `llm.completions.0.content` (when content tracing enabled) |
| Token Usage | `llm.usage.prompt_tokens`, `llm.usage.completion_tokens`, `llm.usage.total_tokens` |
| Model Parameters | `llm.decoding_method`, `llm.random_seed`, `llm.max_new_tokens`, `llm.min_new_tokens`, `llm.top_k`, `llm.repetition_penalty`, `llm.request.temperature`, `llm.request.top_p` |

Sources: [packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py:96-182](packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py), [packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py:215-236](packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py)

### Metrics

When metrics collection is enabled, the WatsonX instrumentation provides:

| Metric Name | Type | Description |
|-------------|------|-------------|
| `llm.token.usage` | Histogram | Measures input and output token counts |
| `llm.watsonx.completions.responses` | Counter | Number of responses from completions calls |
| `llm.operation.duration` | Histogram | Duration of operations in seconds |
| `llm.watsonx.completions.exceptions` | Counter | Number of exceptions during completions |

Sources: [packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py:533-571](packages/opentelemetry-instrumentation-watsonx/opentelemetry/instrumentation/watsonx/__init__.py)

### Usage Example

```python
from opentelemetry.instrumentation.watsonx import WatsonxInstrumentor
from ibm_watsonx_ai.foundation_models import ModelInference
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import workflow

# Initialize Traceloop and instrument WatsonX
Traceloop.init(app_name="watsonx-ai-flow")
WatsonxInstrumentor().instrument()

# Create a workflow function
@workflow(name="simple_watson_ai_question")
def watson_ai_generate(question):
    watsonx_ai_model = ModelInference(
        model_id="google/flan-ul2",
        project_id="your-project-id",
        credentials={
            "apikey": "your-api-key",
            "url": "https://us-south.ml.cloud.ibm.com"
        }
    )
    return watsonx_ai_model.generate(prompt=question)

# Call the workflow
response = watson_ai_generate("What is 1 + 1?")
```

Sources: [packages/sample-app/sample_app/watsonx_flow.py:1-59](packages/sample-app/sample_app/watsonx_flow.py)

## Other LLM Provider Instrumentations

While detailed documentation isn't available for all providers, OpenLLMetry also supports instrumentations for:

- **Cohere**: Instrumentation for the Cohere API, following similar patterns to the providers documented above
- **AlephAlpha**: Instrumentation for the AlephAlpha API

These instrumentations follow the same general patterns as the ones documented above, capturing prompts, completions, token usage, and timing information.

## Privacy Controls

By default, all LLM provider instrumentations log prompts, completions, and embeddings to span attributes. This provides visibility into how your LLM application is working, making it easy to debug and evaluate outputs.

You may want to disable this logging for privacy reasons if they contain sensitive user data, or to reduce the size of your traces.

To disable content logging, set the `TRACELOOP_TRACE_CONTENT` environment variable:

```bash
TRACELOOP_TRACE_CONTENT=false
```

For the IBM WatsonX instrumentation, you can enable or disable metrics collection via:

```bash
# Default is true
TRACELOOP_METRICS_ENABLED=false  # Disable metrics
```

If you encounter SSL issues with the WatsonX instrumentation, you can use:

```bash
OTEL_EXPORTER_OTLP_INSECURE=true
```

Sources: [packages/opentelemetry-instrumentation-watsonx/README.md:19-29](packages/opentelemetry-instrumentation-watsonx/README.md)

---

# Page: Framework Instrumentations

# Framework Instrumentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This page documents the OpenLLMetry instrumentations for Large Language Model (LLM) frameworks. Framework instrumentations enable automatic collection of telemetry data from popular LLM application frameworks without requiring manual changes to your application code. For information about LLM provider instrumentations, see [LLM Provider Instrumentations](#4), and for vector database instrumentations, see [Vector Database Instrumentations](#6).

## Overview

OpenLLMetry provides instrumentations for several LLM application frameworks that automatically capture telemetry data from framework operations. These instrumentations work by patching key methods in the framework code to inject telemetry collection at important execution points. This allows developers to gain visibility into framework-specific operations such as chain executions, agent runs, retrieval operations, and more.

```mermaid
graph TD
    subgraph "Framework Instrumentations"
        LangChain["LangChain"]
        LlamaIndex["LlamaIndex"]
        Haystack["Haystack"]
        CrewAI["CrewAI"]
    end
    
    subgraph "Instrumentation Architecture"
        BaseInstr["BaseInstrumentor"]
        LangchainInstr["LangchainInstrumentor"]
        LlamaIndexInstr["LlamaIndexInstrumentor"]
        HaystackInstr["HaystackInstrumentor"]
        CrewAIInstr["CrewAIInstrumentor"]
    end
    
    subgraph "OpenTelemetry"
        OTelAPI["OpenTelemetry API"]
        AIConventions["OpenTelemetry AI Conventions"]
    end
    
    BaseInstr --> LangchainInstr & LlamaIndexInstr & HaystackInstr & CrewAIInstr
    LangchainInstr -.->|"Instruments"| LangChain
    LlamaIndexInstr -.->|"Instruments"| LlamaIndex
    HaystackInstr -.->|"Instruments"| Haystack
    CrewAIInstr -.->|"Instruments"| CrewAI
    
    LangchainInstr & LlamaIndexInstr & HaystackInstr & CrewAIInstr --> OTelAPI
    OTelAPI --> AIConventions
```

Sources: [packages/traceloop-sdk/pyproject.toml:37-54](), [README.md:144-150]()

## Supported Frameworks

OpenLLMetry currently supports the following LLM application frameworks:

| Framework | Description | OpenLLMetry Instrumentation |
|-----------|-------------|----------------------------|
| [LangChain](https://python.langchain.com/) | A framework for building LLM-powered applications | `opentelemetry-instrumentation-langchain` |
| [LlamaIndex](https://docs.llamaindex.ai/) | A data framework for LLM applications | `opentelemetry-instrumentation-llamaindex` |
| [Haystack](https://haystack.deepset.ai/) | Framework for building search systems with LLMs | `opentelemetry-instrumentation-haystack` |
| [CrewAI](https://docs.crewai.com/) | Framework for orchestrating role-playing autonomous agents | `opentelemetry-instrumentation-crewai` |

Sources: [README.md:144-150](), [packages/traceloop-sdk/pyproject.toml:47-54]()

## Framework Instrumentation Architecture

The framework instrumentations follow a consistent pattern across the different supported frameworks. Each framework instrumentation extends the base instrumentor functionality and implements framework-specific instrumentation logic.

```mermaid
graph TD
    subgraph "Framework Instrumentation Lifecycle"
        Init["1. Initialize Instrumentor"]
        Install["2. Install Instrumentation"]
        MonkeyPatch["3. Apply Monkey Patching"]
        Callbacks["4. Register Callbacks"]
        Collect["5. Collect Telemetry Data"]
        Export["6. Export Traces"]
    end
    
    subgraph "Implementation Components"
        Instrumentor["XXXInstrumentor Class"]
        PatchMethods["_patch_methods()"]
        InstrumentMethods["instrument_XXX_methods()"]
        WrapMethods["_wrap_XXX()"]
        CreateSpans["create_span()"]
        AddAttributes["add_span_attributes()"]
    end
    
    subgraph "Generated Telemetry Data"
        TraceData["OpenTelemetry Traces"]
        AIAttributes["AI Semantic Conventions"]
        CustomAttribs["Framework-specific Attributes"]
    end
    
    Init --> Install
    Install --> MonkeyPatch
    Install --> Callbacks
    MonkeyPatch --> Collect
    Callbacks --> Collect
    Collect --> Export
    
    Instrumentor --> PatchMethods
    PatchMethods --> InstrumentMethods
    InstrumentMethods --> WrapMethods
    WrapMethods --> CreateSpans
    CreateSpans --> AddAttributes
    
    AddAttributes --> TraceData
    TraceData --> AIAttributes
    TraceData --> CustomAttribs
```

Sources: [packages/opentelemetry-instrumentation-langchain/pyproject.toml:69-70](), [packages/opentelemetry-instrumentation-haystack/pyproject.toml:53-54]()

## LangChain Instrumentation

The LangChain instrumentation (`opentelemetry-instrumentation-langchain`) captures telemetry data from LangChain components and operations.

### Components Instrumented

- Chains (Sequential, LLM, Router, etc.)
- Agents (Zero-shot, ReAct, etc.)
- Tools and Retrievers
- Memory components
- Prompt templates
- LLM calls made through LangChain

### Installation and Usage

```python
# With the Traceloop SDK (automatic instrumentation)
from traceloop.sdk import Traceloop
Traceloop.init()

# Manual instrumentation
from opentelemetry.instrumentation.langchain import LangchainInstrumentor
LangchainInstrumentor().instrument()
```

Sources: [packages/opentelemetry-instrumentation-langchain/pyproject.toml:10-70]()

## LlamaIndex Instrumentation

The LlamaIndex instrumentation (`opentelemetry-instrumentation-llamaindex`) provides visibility into LlamaIndex operations.

### Components Instrumented

- Query engines
- Retrievers
- Indices (Vector, Summary, etc.)
- Node parsers
- Response synthesizers

### Installation and Usage

```python
# With the Traceloop SDK (automatic instrumentation)
from traceloop.sdk import Traceloop
Traceloop.init()

# Manual instrumentation
from opentelemetry.instrumentation.llamaindex import LlamaIndexInstrumentor
LlamaIndexInstrumentor().instrument()
```

Sources: [packages/traceloop-sdk/pyproject.toml:52]()

## Haystack Instrumentation

The Haystack instrumentation (`opentelemetry-instrumentation-haystack`) captures telemetry from Haystack components and operations.

### Components Instrumented

- Pipelines
- Nodes
- Agents
- Retrievers and Generators

### Installation and Usage

```python
# With the Traceloop SDK (automatic instrumentation)
from traceloop.sdk import Traceloop
Traceloop.init()

# Manual instrumentation
from opentelemetry.instrumentation.haystack import HaystackInstrumentor
HaystackInstrumentor().instrument()
```

Sources: [packages/opentelemetry-instrumentation-haystack/pyproject.toml:10-54]()

## CrewAI Instrumentation

The CrewAI instrumentation (`opentelemetry-instrumentation-crewai`) captures telemetry from CrewAI agents and tasks.

### Components Instrumented

- Agents
- Tasks
- Processes
- Agent interactions

### Installation and Usage

```python
# With the Traceloop SDK (automatic instrumentation)
from traceloop.sdk import Traceloop
Traceloop.init()

# Manual instrumentation
from opentelemetry.instrumentation.crewai import CrewAIInstrumentor
CrewAIInstrumentor().instrument()
```

Sources: [packages/traceloop-sdk/pyproject.toml:43]()

## Framework and LLM Provider Integration

Framework instrumentations work together with LLM provider instrumentations to provide end-to-end visibility into your LLM application. The following diagram shows how the different components interact:

```mermaid
graph TD
    subgraph "User Application"
        AppCode["Application Code"]
        AppWorkflow["@workflow decorated function"]
    end
    
    subgraph "Framework Layer"
        LangChain["LangChain Components"]
        LlamaIndex["LlamaIndex Components"]
        Haystack["Haystack Components"]
        CrewAI["CrewAI Agents"]
    end
    
    subgraph "Framework Instrumentations"
        LangchainInstr["LangchainInstrumentor"]
        LlamaIndexInstr["LlamaIndexInstrumentor"]
        HaystackInstr["HaystackInstrumentor"]
        CrewAIInstr["CrewAIInstrumentor"]
    end
    
    subgraph "LLM Provider Layer"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Bedrock["AWS Bedrock API"]
        OtherLLMs["Other LLM APIs"]
    end
    
    subgraph "LLM Provider Instrumentations"
        OpenAIInstr["OpenAIInstrumentor"]
        AnthropicInstr["AnthropicInstrumentor"]
        BedrockInstr["BedrockInstrumentor"]
        OtherLLMInstr["Other LLM Instrumentors"]
    end
    
    subgraph "Telemetry Data Flow"
        Spans["OpenTelemetry Spans"]
        OTelExporter["OpenTelemetry Exporters"]
        ObsBackend["Observability Backend"]
    end
    
    AppCode --> AppWorkflow
    AppWorkflow --> LangChain & LlamaIndex & Haystack & CrewAI
    
    LangChain -.->|"Uses"| OpenAI & Anthropic & Bedrock & OtherLLMs
    LlamaIndex -.->|"Uses"| OpenAI & Anthropic & Bedrock & OtherLLMs
    Haystack -.->|"Uses"| OpenAI & Anthropic & Bedrock & OtherLLMs
    CrewAI -.->|"Uses"| OpenAI & Anthropic & Bedrock & OtherLLMs
    
    LangchainInstr -.->|"Instruments"| LangChain
    LlamaIndexInstr -.->|"Instruments"| LlamaIndex
    HaystackInstr -.->|"Instruments"| Haystack
    CrewAIInstr -.->|"Instruments"| CrewAI
    
    OpenAIInstr -.->|"Instruments"| OpenAI
    AnthropicInstr -.->|"Instruments"| Anthropic
    BedrockInstr -.->|"Instruments"| Bedrock
    OtherLLMInstr -.->|"Instruments"| OtherLLMs
    
    LangchainInstr & LlamaIndexInstr & HaystackInstr & CrewAIInstr --> Spans
    OpenAIInstr & AnthropicInstr & BedrockInstr & OtherLLMInstr --> Spans
    Spans --> OTelExporter
    OTelExporter --> ObsBackend
```

Sources: [README.md:87-113](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:40-56](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:38-55](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:38-54]()

## Framework Instrumentation Dependencies

Each framework instrumentation package has similar dependencies, typically including:

1. `opentelemetry-api`: The OpenTelemetry API
2. `opentelemetry-instrumentation`: The OpenTelemetry instrumentation framework
3. `opentelemetry-semantic-conventions`: Standard OpenTelemetry semantic conventions
4. `opentelemetry-semantic-conventions-ai`: AI-specific semantic conventions

The framework instrumentations are designed to work with the specific versions of their respective frameworks. For example, the LangChain instrumentation works with LangChain versions listed in its test dependencies.

Sources: [packages/opentelemetry-instrumentation-langchain/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-haystack/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:40-60]()

## Integration with Traceloop SDK

While you can use the framework instrumentations directly, the easiest way to use them is through the Traceloop SDK which automatically handles the installation and configuration of all available instrumentations:

```python
from traceloop.sdk import Traceloop

# Initialize the SDK with default settings
Traceloop.init()

# Or with custom configuration
Traceloop.init(
    app_name="my-llm-app",
    disable_batch=True,  # Useful for development
    traces_exporter="console"  # Print traces to console
)
```

The SDK will automatically detect and instrument all supported frameworks that are installed in your environment.

Sources: [README.md:68-85](), [packages/traceloop-sdk/pyproject.toml:37-63]()

## See Also

- [LLM Provider Instrumentations](#4) - Documentation for LLM provider instrumentations
- [Vector Database Instrumentations](#6) - Documentation for vector database instrumentations
- [Traceloop.init()](#3.1) - Detailed documentation on initializing the SDK
- [Decorators](#3.2) - Documentation on using decorators to organize your traces

---

# Page: LangChain

# LangChain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/config.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/config.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/span_utils.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/span_utils.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py)
- [packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml](packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml)
- [packages/opentelemetry-instrumentation-langchain/tests/metrics/test_langchain_metrics.py](packages/opentelemetry-instrumentation-langchain/tests/metrics/test_langchain_metrics.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_chains.py](packages/opentelemetry-instrumentation-langchain/tests/test_chains.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_documents_chains.py](packages/opentelemetry-instrumentation-langchain/tests/test_documents_chains.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_generation_role_extraction.py](packages/opentelemetry-instrumentation-langchain/tests/test_generation_role_extraction.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py](packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_llms.py](packages/opentelemetry-instrumentation-langchain/tests/test_llms.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py](packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py)
- [packages/traceloop-sdk/tests/test_tasks.py](packages/traceloop-sdk/tests/test_tasks.py)

</details>



This page provides technical documentation for OpenLLMetry's LangChain instrumentation. This instrumentation captures telemetry data from applications built with the LangChain framework, enabling detailed observability of LLM operations, chains, workflows, and tools.

## Architecture Overview

The LangChain instrumentation in OpenLLMetry consists of two main components:

```mermaid
graph TD
    subgraph "LangChain Instrumentation"
        Instrumentor["LangchainInstrumentor"]
        CallbackHandler["TraceloopCallbackHandler"]
        Metrics["Duration & Token Metrics"]
    end
    
    subgraph "LangChain Library"
        Callbacks["BaseCallbackManager"]
        LLMs["LLM Models"]
        Chains["Chains"]
        Tools["Tools"]
        LCEL["LCEL Components"]
    end
    
    subgraph "OpenTelemetry"
        Spans["OpenTelemetry Spans"]
        TraceContext["Trace Context Propagation"]
    end
    
    Instrumentor -->|"Instruments"| Callbacks
    Instrumentor -->|"Creates"| CallbackHandler
    Instrumentor -->|"Sets up"| Metrics
    Instrumentor -->|"Enables"| TraceContext
    
    CallbackHandler -->|"Hooks into"| Callbacks
    CallbackHandler -->|"Creates"| Spans
    CallbackHandler -->|"Records"| Metrics
    
    Callbacks -->|"Notifies"| CallbackHandler
    
    LLMs & Chains & Tools & LCEL -->|"Trigger"| Callbacks
    
    LLMs -->|"Sends requests to"| ExternalLLMs["External LLM Providers"]
    TraceContext -->|"Adds trace headers to"| ExternalLLMs
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:32-225]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:283-812]()

## Implementation Details

The LangChain instrumentation works by registering a custom callback handler with LangChain's callback system. This handler creates OpenTelemetry spans for various LangChain operations.

### Key Components

1. **LangchainInstrumentor**: The main instrumentation class that patches LangChain.
   ```python
   class LangchainInstrumentor(BaseInstrumentor):
       """An instrumentor for Langchain SDK."""
   ```

2. **TraceloopCallbackHandler**: A custom LangChain callback handler that creates spans.
   ```python
   class TraceloopCallbackHandler(BaseCallbackHandler):
       """Callback handler for tracing LangChain operations."""
   ```

3. **Metrics Collection**: Records duration and token usage histograms.

Sources:
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:32-42]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:283-292]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:52-63]()

## Span Structure

LangChain instrumentation creates a hierarchical span structure showing the relationships between operations:

```mermaid
graph TD
    subgraph "Span Hierarchy Example"
        Workflow["RunnableSequence.workflow"]
        Prompt["PromptTemplate.task"]
        LLM["ChatOpenAI.chat"]
        Parser["StrOutputParser.task"]
        
        Workflow --> Prompt
        Workflow --> LLM
        Workflow --> Parser
    end
```

Each span type captures different attributes:

| Span Type | Examples | Key Attributes |
|-----------|----------|----------------|
| Workflow | `RunnableSequence.workflow`, `SequentialChain.workflow` | `traceloop.span.kind`, `traceloop.entity.input`, `traceloop.entity.output` |
| Task | `PromptTemplate.task`, `LLMChain.task` | `traceloop.span.kind`, `traceloop.entity.name`, `traceloop.entity.input`, `traceloop.entity.output` |
| LLM | `ChatOpenAI.chat`, `OpenAI.completion` | `llm.request.model`, `llm.request.type`, `llm.prompts.*`, `llm.completions.*`, `llm.usage.*` |
| Tool | `SomeTool.tool` | `traceloop.span.kind`, `traceloop.entity.name`, `traceloop.entity.input`, `traceloop.entity.output` |

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py:37-63]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:396-401]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:425-426]()

## Instrumented Operations

### LLM Operations

For LLM calls (both chat and completion), the instrumentation captures:

- Model information
- Prompts and completions (if not disabled with privacy controls)
- Token usage (prompt, completion, total)
- Operation duration
- Request parameters (temperature, max_tokens, etc.)

Example attributes for a chat operation:
```
llm.request.model: gpt-3.5-turbo
llm.request.type: chat
llm.prompts.0.role: system
llm.prompts.0.content: You are a helpful assistant
llm.prompts.1.role: user
llm.prompts.1.content: Tell me a joke
llm.completions.0.role: assistant
llm.completions.0.content: Why did the chicken cross the road?...
llm.usage.prompt_tokens: 24
llm.usage.completion_tokens: 26
llm.usage.total_tokens: 50
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_llms.py:85-106]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:100-161]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:165-268]()

### Chains and Workflows

For chains and workflows, the instrumentation captures:
- Chain or workflow name
- Input data
- Output data
- Child operations (sub-chains, LLM calls, etc.)

Example:
```
traceloop.span.kind: workflow
traceloop.entity.name: SequentialChain
traceloop.entity.input: {"inputs": {"title": "...", "era": "..."}}
traceloop.entity.output: {"outputs": {"synopsis": "...", "review": "..."}}
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_chains.py:107-115]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:428-484]()

### Tools

For tools, the instrumentation captures:
- Tool name
- Input data
- Output data

Example:
```
traceloop.span.kind: tool
traceloop.entity.name: SomeTool
traceloop.entity.input: {"input_str": "...", "inputs": {...}}
traceloop.entity.output: {"output": "..."}
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:653-719]()

## Supported LangChain Patterns

### Chains

The instrumentation supports different types of chains like `SequentialChain`, `LLMChain`, etc.

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_chains.py:12-115]()

### LCEL (LangChain Expression Language)

The LCEL pipe syntax (`|`) for combining components is fully supported:

```python
prompt | model | output_parser
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py:16-177]()
- [packages/sample-app/sample_app/langchain_lcel.py:11-38]()

### Synchronous and Asynchronous Operations

Both synchronous (`invoke()`, `run()`) and asynchronous (`ainvoke()`, `arun()`) operations are supported.

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py:127-177]()

### Streaming

Streaming responses with both `stream()` and `astream()` methods are supported.

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py:180-254]()
- [packages/opentelemetry-instrumentation-langchain/tests/test_chains.py:208-252]()

### Structured Outputs and Tool Calling

The instrumentation captures telemetry for structured output parsing and tool calling.

Sources:
- [packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py:10-36]()
- [packages/opentelemetry-instrumentation-langchain/tests/test_tool_calls.py:8-36]()

## Metrics

The instrumentation tracks:

1. **Token usage**: A histogram of token usage with attributes:
   - `llm.system`: "Langchain"
   - `llm.token_type`: "input" or "output"
   - `llm.response_model`: Model name

2. **Operation duration**: A histogram of LLM operation duration

Sources:
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:52-63]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:618-650]()

## Trace Context Propagation

The instrumentation propagates trace context to external LLM providers, allowing end-to-end tracing:

```mermaid
sequenceDiagram
    participant App as Application
    participant LC as LangChain
    participant CBH as TraceloopCallbackHandler
    participant LLM as LLM Provider
    
    App->>LC: chain.invoke()
    LC->>CBH: on_chain_start()
    Note over CBH: Create workflow span
    
    LC->>CBH: on_llm_start()
    Note over CBH: Create LLM span
    
    LC->>LLM: API Request with traceparent header
    Note over LLM: LLM provider can continue the trace
    
    LLM->>LC: API Response
    LC->>CBH: on_llm_end()
    Note over CBH: Complete LLM span
    
    LC->>CBH: on_chain_end()
    Note over CBH: Complete workflow span
    LC->>App: Return result
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:74-179]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:198-224]()
- [packages/opentelemetry-instrumentation-langchain/tests/test_llms.py:353-471]()

## Additional Features

### Association Properties

Add custom metadata to spans for tracking users, sessions, etc.:

```python
from traceloop.sdk import Traceloop

# Set globally
Traceloop.set_association_properties({"user_id": "1234"})

# Or per invocation
chain.invoke(
    {"input": "Tell me a joke"},
    {"metadata": {"user_id": "1234", "session_id": "5678"}}
)
```

Sources:
- [packages/traceloop-sdk/tests/test_association_properties.py:9-229]()
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:333-348]()

### Privacy Controls

Control what data is captured in traces:

```bash
# Disable prompt and completion content capture
export TRACELOOP_TRACE_CONTENT=false
```

Sources:
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py:39-42]()

## Usage Example

```python
from traceloop.sdk import Traceloop
from opentelemetry.instrumentation.langchain import LangchainInstrumentor
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.schema import StrOutputParser

# Initialize OpenLLMetry
Traceloop.init(app_name="my-langchain-app")

# Register the LangChain instrumentation
LangchainInstrumentor().instrument()

# Create a chain with LCEL
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant"),
    ("user", "{input}")
])
model = ChatOpenAI()
chain = prompt | model | StrOutputParser()

# Run the chain
result = chain.invoke({"input": "Tell me a joke"})
```

Sources:
- [packages/sample-app/sample_app/langchain_lcel.py:11-38]()
- [packages/traceloop-sdk/tests/test_tasks.py:13-31]()

## Conclusion

OpenLLMetry's LangChain instrumentation provides comprehensive observability for LangChain applications. It automatically captures detailed telemetry data about LLM calls, chains, tools, and other components, enabling developers to trace, monitor, and optimize their LLM applications built with LangChain.

---

# Page: LlamaIndex

# LlamaIndex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml](packages/opentelemetry-instrumentation-llamaindex/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



## Purpose and Scope

This document covers the LlamaIndex instrumentation package (`opentelemetry-instrumentation-llamaindex`), which provides OpenTelemetry-based observability for applications built with the LlamaIndex framework. For instrumentation of other AI orchestration frameworks, see [LangChain](#5.1) and [Other Frameworks](#5.3).

## Overview

LlamaIndex is a data framework for building context-augmented LLM applications, including RAG (Retrieval-Augmented Generation) systems, agents, and workflows. The LlamaIndex instrumentation captures telemetry data from LlamaIndex operations including queries, agent executions, workflows, and interactions with various LLM and vector store backends.

The instrumentation uses a callback-based mechanism to integrate with LlamaIndex's internal event system, capturing spans, metrics, and events throughout the execution lifecycle.

**Key Features:**
- Callback-based instrumentation integrated with LlamaIndex's event system
- Support for workflows, agents, and query engines
- Automatic tracing of LLM calls through backend instrumentations
- LlamaParse document processing instrumentation
- Token usage and performance metrics
- Entity name and path tracking for hierarchical operations

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml](), CHANGELOG.md

## Installation

The LlamaIndex instrumentation can be installed standalone or as part of the Traceloop SDK.

### Standalone Installation

```bash
# Basic installation
pip install opentelemetry-instrumentation-llamaindex

# With automatic LlamaIndex installation
pip install opentelemetry-instrumentation-llamaindex[instruments]

# With LlamaParse support
pip install opentelemetry-instrumentation-llamaindex[llamaparse]
```

### As Part of Traceloop SDK

```python
from traceloop.sdk import Traceloop

Traceloop.init(app_name="my-app")
# LlamaIndex instrumentation is automatically activated
```

The SDK includes the LlamaIndex instrumentation as a path dependency with `develop=true` for coordinated development.

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:62-64](), [packages/traceloop-sdk/pyproject.toml:55]()

## Architecture and Instrumentation Mechanism

### Entry Point Registration

The instrumentation registers itself via Python's entry point system for automatic discovery:

```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
llama-index = "opentelemetry.instrumentation.llamaindex:LlamaIndexInstrumentor"
```

This allows the instrumentation to be:
1. Automatically discovered by OpenTelemetry's plugin scanner
2. Activated via `opentelemetry-instrument` CLI
3. Manually imported and initialized via `LlamaIndexInstrumentor().instrument()`

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:66-67]()

### Callback-Based Instrumentation

```mermaid
graph TB
    subgraph "LlamaIndex Application"
        Query["Query Engine<br/>or Agent"]
        LLM["LLM Backend<br/>(OpenAI, Cohere, etc.)"]
        VectorDB["Vector Store<br/>(ChromaDB, etc.)"]
    end
    
    subgraph "LlamaIndex Framework"
        EventSystem["LlamaIndex<br/>Event System"]
        Callbacks["Global Callbacks<br/>Handler"]
    end
    
    subgraph "LlamaIndexInstrumentor"
        Instrumentor["LlamaIndexInstrumentor"]
        CallbackHandler["OpenTelemetry<br/>Callback Handler"]
        SpanCreator["Span Creator"]
        EventEmitter["Event Emitter"]
    end
    
    subgraph "OpenTelemetry"
        Tracer["Tracer"]
        Meter["Meter"]
        Logger["Logger"]
        Spans["Spans"]
        Metrics["Metrics"]
        Events["Events"]
    end
    
    Query --> EventSystem
    EventSystem --> Callbacks
    
    Instrumentor --> CallbackHandler
    CallbackHandler --> Callbacks
    
    Callbacks --> SpanCreator
    SpanCreator --> Tracer
    Tracer --> Spans
    
    Callbacks --> EventEmitter
    EventEmitter --> Logger
    Logger --> Events
    
    Callbacks --> Meter
    Meter --> Metrics
    
    Query --> LLM
    Query --> VectorDB
    
    LLM -.->|instrumented by| OAIInst["OpenAI<br/>Instrumentor"]
    VectorDB -.->|instrumented by| ChromaInst["ChromaDB<br/>Instrumentor"]
    
    OAIInst --> Tracer
    ChromaInst --> Tracer
    
    style Instrumentor fill:#f9f9f9
    style Tracer fill:#f9f9f9
```

The instrumentation operates by:
1. Registering a global callback handler with LlamaIndex's event system
2. Intercepting LlamaIndex operations (queries, agent steps, workflow events)
3. Creating OpenTelemetry spans with appropriate attributes
4. Emitting events for prompts and completions (v0.41.0+)
5. Recording metrics for token usage and durations

This approach is non-invasive and works with LlamaIndex's modular architecture, allowing backend operations (LLM calls, vector searches) to be captured by their respective instrumentations.

**Sources:** CHANGELOG.md (v0.27.0, v0.41.0), [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml]()

## Instrumented Components

### Query Engines

The instrumentation captures spans for various LlamaIndex query engine operations:

- **Query Execution**: Root spans for query operations
- **Retrieval Steps**: Document retrieval from vector stores
- **Synthesis**: Response generation from retrieved context
- **Post-processing**: Reranking and filtering operations

**Span Attributes:**
- `traceloop.entity.name`: Entity name from decorators or query type
- `traceloop.entity.path`: Hierarchical path for nested operations
- Input/output content (respecting privacy controls)

### Agents

Agent executions are traced with hierarchical spans:

- **Agent Execution**: Top-level agent run
- **Planning Steps**: Agent reasoning and planning
- **Tool Calls**: Individual tool invocations
- **Response Generation**: Final response synthesis

The instrumentation integrates with LlamaIndex agent frameworks including:
- OpenAI agents (via `llama-index-agent-openai`)
- Custom agent implementations

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:50](), CHANGELOG.md (v0.27.0)

### Workflows

LlamaIndex workflows are instrumented with context-aware span creation:

- **Workflow Execution**: Root workflow span
- **Step Events**: Individual workflow steps
- **Context Propagation**: Trace context maintained across async steps

The instrumentation handles workflow context detachment issues that were fixed in v0.34.1.

**Sources:** CHANGELOG.md (v0.34.1)

### LlamaParse Document Processing

LlamaParse integration for document parsing is instrumented when the `llamaparse` extra is installed:

```bash
pip install opentelemetry-instrumentation-llamaindex[llamaparse]
```

This captures:
- Document parsing operations
- File uploads and processing
- Parsing results and metadata

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:64](), CHANGELOG.md (v0.42.0)

## Semantic Conventions

### Standard OpenTelemetry AI Conventions

The LlamaIndex instrumentation uses the OpenTelemetry semantic conventions for AI:

| Convention Package | Version | Purpose |
|-------------------|---------|---------|
| `opentelemetry-semantic-conventions` | >=0.59b0 | General conventions |
| `opentelemetry-semantic-conventions-ai` | ^0.4.13 | AI-specific conventions |

**Key Attributes:**
- `gen_ai.system`: Backend system (e.g., "openai", "cohere")
- `gen_ai.request.model`: Model name from backend
- `gen_ai.usage.input_tokens`: Token counts from backend
- `gen_ai.usage.output_tokens`: Token counts from backend

### Traceloop-Specific Conventions

The instrumentation adds Traceloop extensions for organizing traces:

- `traceloop.entity.name`: Operation or entity name
- `traceloop.entity.path`: Hierarchical path for nested operations
- `traceloop.workflow.name`: Workflow identifier
- `traceloop.association.properties.*`: Custom metadata

These attributes enable:
- Hierarchical trace organization
- Entity-level filtering and aggregation
- Workflow tracking across components
- Custom metadata attachment

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:29-30](), CHANGELOG.md (v0.25.2, v0.25.1)

## Integration with Backend Instrumentations

### Architecture

```mermaid
graph LR
    subgraph "LlamaIndex Application"
        App["Application Code"]
        LlamaIndexComp["LlamaIndex<br/>Components"]
    end
    
    subgraph "LlamaIndex Instrumentation"
        LIInst["LlamaIndexInstrumentor<br/>Callback Handler"]
    end
    
    subgraph "Backend Instrumentations"
        OAI["OpenAI<br/>Instrumentor"]
        Cohere["Cohere<br/>Instrumentor"]
        Chroma["ChromaDB<br/>Instrumentor"]
    end
    
    subgraph "Backend Services"
        OAIService["OpenAI API"]
        CohereService["Cohere API"]
        ChromaService["ChromaDB"]
    end
    
    App --> LlamaIndexComp
    LlamaIndexComp --> LIInst
    
    LlamaIndexComp --> OAIService
    LlamaIndexComp --> CohereService
    LlamaIndexComp --> ChromaService
    
    OAIService -.->|intercepted by| OAI
    CohereService -.->|intercepted by| Cohere
    ChromaService -.->|intercepted by| Chroma
    
    LIInst --> Spans1["LlamaIndex<br/>Spans"]
    OAI --> Spans2["OpenAI<br/>Spans"]
    Cohere --> Spans3["Cohere<br/>Spans"]
    Chroma --> Spans4["ChromaDB<br/>Spans"]
    
    Spans1 --> Trace["Unified Trace"]
    Spans2 --> Trace
    Spans3 --> Trace
    Spans4 --> Trace
    
    style LIInst fill:#f9f9f9
    style Trace fill:#f9f9f9
```

The LlamaIndex instrumentation works in conjunction with backend instrumentations to create comprehensive traces:

1. **LlamaIndex Layer**: Captures high-level operations (queries, agent steps)
2. **Backend Layer**: Captures low-level API calls (LLM, vector store)
3. **Unified Traces**: Both layers contribute spans to the same trace

### Supported Backends

The instrumentation is tested with multiple backend integrations:

**LLM Backends:**
- OpenAI (`llama-index-llms-openai` v0.4.0+)
- Cohere (`llama-index-llms-cohere` v0.4.0+)
- Additional backends via LlamaIndex's plugin system

**Embedding Backends:**
- OpenAI Embeddings (`llama-index-embeddings-openai` v0.3.1+)
- Other embedding providers via plugins

**Vector Stores:**
- ChromaDB (`llama-index-vector-stores-chroma` v0.4.1+)
- Other vector stores via plugins

**Post-processors:**
- Cohere Rerank (`llama-index-postprocessor-cohere-rerank` v0.3.0+)

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:44-56]()

## Configuration

### Basic Instrumentation

```python
from opentelemetry.instrumentation.llamaindex import LlamaIndexInstrumentor

# Instrument LlamaIndex
LlamaIndexInstrumentor().instrument()

# Use LlamaIndex normally
from llama_index import VectorStoreIndex, SimpleDirectoryReader

documents = SimpleDirectoryReader('data').load_data()
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine()
response = query_engine.query("What is...?")
```

### Via Traceloop SDK

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import workflow, task

Traceloop.init(app_name="my-llamaindex-app")

@workflow(name="rag_query")
def perform_rag(query: str):
    # LlamaIndex operations are automatically traced
    response = query_engine.query(query)
    return response
```

### Dependency Management

The instrumentation requires:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `python` | >=3.9,<4 | Runtime environment |
| `opentelemetry-api` | ^1.38.0 | Core OpenTelemetry API |
| `opentelemetry-instrumentation` | >=0.59b0 | Instrumentation base |
| `opentelemetry-semantic-conventions` | >=0.59b0 | Standard conventions |
| `opentelemetry-semantic-conventions-ai` | ^0.4.13 | AI conventions |
| `inflection` | ^0.5.1 | String transformations |

The `inflection` library is used for converting LlamaIndex class and method names to human-readable span names.

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:25-31]()

## Events vs Attributes

As of v0.41.0, the instrumentation migrated to emit OpenTelemetry events in addition to span attributes:

**Traditional Attributes (still supported):**
- `gen_ai.prompt.{index}.content`: Prompt content as span attributes
- `gen_ai.completion.{index}.content`: Completion content as span attributes

**Event-Based Approach (v0.41.0+):**
- Prompts and completions emitted as log events
- Reduces span attribute bloat
- Enables better filtering and querying
- Compatible with OpenTelemetry 1.37.0+

Both approaches coexist, with attributes preserved for backward compatibility.

**Sources:** CHANGELOG.md (v0.41.0, v0.48.1)

## Testing Infrastructure

The instrumentation includes comprehensive test coverage:

**Test Dependencies:**
- `pytest` and `pytest-sugar`: Test framework
- `pytest-asyncio`: Async test support
- `vcrpy` and `pytest-recording`: HTTP recording for reproducible tests
- `opentelemetry-sdk`: SDK for test assertions

**Test Targets:**
- Query engine operations
- Agent executions
- Workflow tracing
- Backend integrations (OpenAI, Cohere, ChromaDB)
- LlamaParse document processing

**Sources:** [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:37-56]()

## Version History

Key milestones in LlamaIndex instrumentation development:

| Version | Date | Changes |
|---------|------|---------|
| v0.50.1 | 2025-12-16 | Current version |
| v0.42.0 | 2025-07-17 | LlamaParse instrumentation support |
| v0.41.0 | 2025-07-13 | Event emission in addition to attributes |
| v0.34.1 | 2024-12-22 | Workflow context detach fixes |
| v0.27.0 | 2024-08-15 | Callback-based instrumentation |
| v0.25.2 | 2024-07-11 | Entity name reporting |
| v0.25.1 | 2024-07-09 | Input/output reporting on entities |

The instrumentation has evolved from basic span creation to comprehensive callback-based tracing with entity tracking, event emission, and workflow support.

**Sources:** CHANGELOG.md, [packages/opentelemetry-instrumentation-llamaindex/pyproject.toml:11]()

---

# Page: Other Frameworks

# Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document covers OpenLLMetry instrumentations for LLM frameworks beyond LangChain and LlamaIndex, which have their own dedicated documentation pages ([LangChain](#5.1) and [LlamaIndex](#5.2)). The frameworks documented here include Haystack and CrewAI, which are automatically instrumented when using OpenLLMetry.

## Supported Framework Instrumentations

OpenLLMetry provides instrumentation for several LLM frameworks that enable OpenTelemetry tracing for operations performed within these frameworks. The following table summarizes the currently supported frameworks beyond LangChain and LlamaIndex:

| Framework | Description | Package |
|-----------|-------------|---------|
| Haystack | An open-source framework for building end-to-end NLP pipelines | `opentelemetry-instrumentation-haystack` |
| CrewAI | A framework for orchestrating role-playing autonomous AI agents | `opentelemetry-instrumentation-crewai` |
| Transformers | Hugging Face's library for state-of-the-art NLP models | `opentelemetry-instrumentation-transformers` |

Sources: [packages/traceloop-sdk/pyproject.toml:42-54]()

## Architecture Overview

The following diagram illustrates how framework instrumentations fit into the OpenLLMetry architecture:

```mermaid
flowchart TD
    subgraph "Application"
        UserCode["User Application Code"]
    end

    subgraph "OpenLLMetry Core"
        Traceloop["Traceloop SDK"]
        BaseInstr["BaseInstrumentor"]
    end

    subgraph "Framework Instrumentations"
        HaystackInstr["HaystackInstrumentor"]
        CrewAIInstr["CrewAIInstrumentor"]
        TransformersInstr["TransformersInstrumentor"]
    end

    subgraph "Frameworks"
        Haystack["haystack-ai"]
        CrewAI["crewai"]
        Transformers["transformers"]
    end

    subgraph "Telemetry Pipeline"
        OTel["OpenTelemetry SDK"]
        OTelExporters["OTel Exporters"]
        ObsBackends["Observability Backends"]
    end

    UserCode -->|"uses"| Frameworks
    UserCode -->|"initializes"| Traceloop
    Traceloop -->|"auto-instruments"| BaseInstr
    BaseInstr -->|"extends"| HaystackInstr & CrewAIInstr & TransformersInstr
    HaystackInstr -->|"patches"| Haystack
    CrewAIInstr -->|"patches"| CrewAI
    TransformersInstr -->|"patches"| Transformers
    HaystackInstr & CrewAIInstr & TransformersInstr -->|"create spans"| OTel
    OTel -->|"exports"| OTelExporters
    OTelExporters -->|"sends data"| ObsBackends
```

Sources: [packages/opentelemetry-instrumentation-haystack/pyproject.toml:1-55](), [packages/traceloop-sdk/pyproject.toml:42-54]()

## Haystack Instrumentation

Haystack is a framework for building production-ready NLP pipelines that combines LLMs with retrieval, document processing, and more.

### Features and Capabilities

The Haystack instrumentation automatically traces:

- Pipeline execution
- Component operations (Retrievers, Generators, Prompt templates)
- RAG (Retrieval-Augmented Generation) workflows
- Input/output data and parameters

### Implementation Details

```mermaid
classDiagram
    class HaystackInstrumentor {
        +instrumentation_dependencies()
        +instrument()
        +uninstrument()
    }
    
    class BaseInstrumentor {
        +instrumentation_dependencies()
        +instrument()
        +uninstrument()
    }
    
    class HaystackComponents {
        +Pipeline
        +Generator
        +Retriever
        +PromptTemplate
    }
    
    BaseInstrumentor <|-- HaystackInstrumentor
    HaystackInstrumentor ..> HaystackComponents : instruments
```

Sources: [packages/opentelemetry-instrumentation-haystack/pyproject.toml:1-55]()

## CrewAI Instrumentation

CrewAI is a framework for orchestrating autonomous AI agents designed for role-playing and collaborative problem-solving.

### Features and Capabilities

The CrewAI instrumentation automatically traces:

- Agent actions and interactions
- Task executions
- Tool usage by agents
- Process executions and workflows

### Implementation Details

When using CrewAI with OpenLLMetry, the agent interactions, including the tasks assigned and the tools used, are automatically traced and reported to your observability backend.

Sources: [packages/traceloop-sdk/pyproject.toml:43]()

## Transformers Instrumentation

Hugging Face's Transformers library provides thousands of pre-trained models for natural language processing, computer vision, and audio tasks.

### Features and Capabilities

The Transformers instrumentation automatically traces:

- Model loading and initialization
- Tokenization processes
- Inference operations
- Model parameters and configurations

Sources: [packages/opentelemetry-instrumentation-transformers/pyproject.toml:1-41]()

## Integration with OpenLLMetry

These framework instrumentations work seamlessly with other OpenLLMetry components. The following diagram shows how framework instrumentations interact with LLM provider and vector database instrumentations:

```mermaid
flowchart TD
    subgraph "Application Code"
        AppCode["User Application"]
    end
    
    subgraph "Frameworks"
        Haystack["haystack-ai"]
        CrewAI["crewai"]
        Transformers["transformers"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Cohere["Cohere"]
        OtherLLMs["Other LLMs"]
    end
    
    subgraph "Vector Databases"
        Pinecone["Pinecone"]
        ChromaDB["ChromaDB"]
        OtherVDBs["Other Vector DBs"]
    end
    
    subgraph "OpenLLMetry"
        SDKCore["Traceloop SDK Core"]
        
        subgraph "Instrumentations"
            FrameworkInstr["Framework Instrumentations"]
            LLMInstr["LLM Instrumentations"]
            VDBInstr["Vector DB Instrumentations"]
        end
        
        OTelIntegration["OpenTelemetry Integration"]
    end
    
    AppCode -->|"uses"| Frameworks
    AppCode -->|"uses"| LLM Providers
    AppCode -->|"uses"| Vector Databases
    
    Frameworks -->|"call"| LLM Providers
    Frameworks -->|"query"| Vector Databases
    
    SDKCore -->|"initializes"| FrameworkInstr & LLMInstr & VDBInstr
    
    FrameworkInstr -->|"instruments"| Frameworks
    LLMInstr -->|"instruments"| LLM Providers
    VDBInstr -->|"instruments"| Vector Databases
    
    FrameworkInstr & LLMInstr & VDBInstr -->|"send spans"| OTelIntegration
```

Sources: [packages/traceloop-sdk/pyproject.toml:36-63]()

## Using Other Framework Instrumentations

When initializing the Traceloop SDK, all supported framework instrumentations are automatically registered and applied if the corresponding libraries are installed:

```python
import traceloop

# Initialize the SDK
traceloop.init(
    app_name="my-application",
    disable_batch=True
)

# Now any operations with supported frameworks will be automatically traced
```

The framework instrumentations work without requiring any changes to existing code.

## Installation

To use a specific framework instrumentation, you need to install both the framework itself and the corresponding OpenLLMetry instrumentation package:

```bash
# For Haystack
pip install haystack-ai opentelemetry-instrumentation-haystack

# For CrewAI
pip install crewai opentelemetry-instrumentation-crewai

# For Transformers
pip install transformers opentelemetry-instrumentation-transformers
```

Alternatively, you can install the full OpenLLMetry SDK which includes all instrumentations:

```bash
pip install traceloop-sdk
```

Sources: [packages/opentelemetry-instrumentation-haystack/pyproject.toml:38-45](), [packages/traceloop-sdk/pyproject.toml:36-63]()

## How Instrumentations Work

The framework instrumentations work by monkey-patching or wrapping key functions in the target frameworks to capture telemetry data automatically. The process follows these steps:

1. When the Traceloop SDK is initialized, it registers all available instrumentors
2. Each instrumentor patches specific functions in its target framework
3. When those functions are called, the instrumentor creates OpenTelemetry spans
4. These spans capture relevant information like inputs, outputs, and timing
5. The spans are exported to your configured observability backend

All of this happens transparently without requiring code changes in your application.

## Integration with LLM Providers

Framework instrumentations automatically integrate with LLM provider instrumentations. For example, when using Haystack with OpenAI, both the Haystack operations and the OpenAI API calls will be traced:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Haystack as "Haystack"
    participant OpenAI as "OpenAI"
    participant Telemetry as "OpenTelemetry"
    
    App->>Haystack: Create pipeline
    Haystack->>Telemetry: Start pipeline span
    App->>Haystack: Execute pipeline
    Haystack->>OpenAI: Generate text
    OpenAI->>Telemetry: Start LLM span
    OpenAI->>Telemetry: End LLM span
    Haystack->>Telemetry: End pipeline span
```

Sources: [packages/opentelemetry-instrumentation-haystack/pyproject.toml:38-45](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:1-55]()

---

# Page: Vector Database Instrumentations

# Vector Database Instrumentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



## Purpose and Scope

This document provides technical details about the vector database instrumentations included in OpenLLMetry. Vector database instrumentations enable tracing and monitoring of operations between LLM applications and vector databases, providing critical observability into retrieval, storage, and querying of vector embeddings. For information about other types of instrumentations such as LLM provider instrumentations, see [LLM Provider Instrumentations](#4).

## Supported Vector Databases

OpenLLMetry provides instrumentation for the following vector databases:

| Vector Database | Package                                   |
|-----------------|-------------------------------------------|
| Pinecone        | `opentelemetry-instrumentation-pinecone`  |
| ChromaDB        | `opentelemetry-instrumentation-chromadb`  |
| Weaviate        | `opentelemetry-instrumentation-weaviate`  |
| Qdrant          | `opentelemetry-instrumentation-qdrant`    |
| LanceDB         | `opentelemetry-instrumentation-lancedb`   |
| Milvus          | `opentelemetry-instrumentation-milvus`    |
| Marqo           | `opentelemetry-instrumentation-marqo`     |

Sources: [packages/traceloop-sdk/pyproject.toml:45-53](), [packages/traceloop-sdk/pyproject.toml:60-62]()

## Architecture

Vector database instrumentations in OpenLLMetry follow the OpenTelemetry instrumentation pattern. Each instrumentation intercepts client library calls, adds telemetry data, and exports it through the OpenTelemetry pipeline.

### Vector Database Instrumentation Architecture

```mermaid
graph TD
    subgraph "Application Code"
        AppCode["User Application"]
    end
    
    subgraph "Vector DB Client Libraries"
        PineconeClient["Pinecone Client"]
        ChromaClient["ChromaDB Client"]
        WeaviateClient["Weaviate Client"]
        OtherClients["Other VDB Clients"]
    end
    
    subgraph "OpenLLMetry Vector DB Instrumentors"
        PineconeInstr["PineconeInstrumentor"]
        ChromaInstr["ChromaInstrumentor"]
        WeaviateInstr["WeaviateInstrumentor"]
        OtherInstr["Other Instrumentors"]
    end
    
    subgraph "OpenTelemetry Core"
        OTelAPI["OpenTelemetry API"]
        OTelSDK["OpenTelemetry SDK"]
        Exporters["OTLP Exporters"]
    end
    
    AppCode -->|"Uses"| PineconeClient & ChromaClient & WeaviateClient & OtherClients
    
    PineconeClient <-->|"Intercepted by"| PineconeInstr
    ChromaClient <-->|"Intercepted by"| ChromaInstr
    WeaviateClient <-->|"Intercepted by"| WeaviateInstr
    OtherClients <-->|"Intercepted by"| OtherInstr
    
    PineconeInstr & ChromaInstr & WeaviateInstr & OtherInstr -->|"Creates spans via"| OTelAPI
    OTelAPI -->|"Processed by"| OTelSDK
    OTelSDK -->|"Exported through"| Exporters
    Exporters -->|"Sent to"| ObsBackends["Observability Backends"]
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml]()

## Implementation Structure

Vector database instrumentations follow a common implementation pattern in the OpenLLMetry codebase:

### Instrumentation Implementation Pattern

```mermaid
classDiagram
    class BaseInstrumentor {
        +instrument(config)
        +uninstrument()
    }
    
    class VectorDBInstrumentor {
        -_instruments: List
        -_tracer: Tracer
        +_instrument(vector_db_module)
        +instrument(config)
        +uninstrument()
    }
    
    class WrappedClient {
        -_wrapped_client
        -_tracer: Tracer
        +__call__(*args, **kwargs)
        +__getattr__(name)
    }
    
    BaseInstrumentor <|-- VectorDBInstrumentor
    VectorDBInstrumentor ..> WrappedClient : creates
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:9-56](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:9-53]()

## Instrumentation Registration

Each vector database instrumentation registers itself with the OpenTelemetry instrumentation system through entry points defined in its `pyproject.toml` file:

```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
pinecone_client = "opentelemetry.instrumentation.pinecone:PineconeInstrumentor"
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:55-56]()

```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
chromadb = "opentelemetry.instrumentation.chromadb:ChromaInstrumentor"
```

Sources: [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:51-52]()

## Common Telemetry Collection Pattern

When vector database operations are executed, the instrumentations capture key telemetry data:

### Vector Database Operation Telemetry Flow

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant VectorDB as "Vector DB Client"
    participant Instr as "VDB Instrumentor"
    participant OTel as "OpenTelemetry API"
    
    App->>VectorDB: Make API call (query, upsert, etc.)
    VectorDB->>Instr: Intercepted by instrumentor wrapper
    Instr->>OTel: Start span
    
    Note over Instr: Capture operation details
    Note over Instr: Add attributes (DB type, operation, dimensions, etc.)
    
    Instr->>VectorDB: Forward call to original method
    VectorDB-->>Instr: Return results
    
    alt Success
        Instr->>OTel: Add success attributes
    else Error
        Instr->>OTel: Record exception
    end
    
    Instr->>OTel: End span
    Instr-->>App: Return results
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml]()

## Instrumentation Details

### Pinecone Instrumentation

The `PineconeInstrumentor` captures operations on the Pinecone client, including:

- Index initialization
- Vector operations (upsert, update, delete)
- Query operations
- Index management

Typical span attributes include:
- `db.system`: "pinecone"
- `db.operation`: Operation type (e.g., "query", "upsert")
- `db.name`: Index name
- `vector_db.num_dimensions`: Vector dimensionality
- `vector_db.num_vectors`: Number of vectors in operation
- `vector_db.top_k`: Results requested in query

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:10-56]()

### ChromaDB Instrumentation

The `ChromaInstrumentor` captures operations on the ChromaDB client, including:

- Client initialization
- Collection operations
- Embedding operations (add, get, update, delete)
- Query operations

Typical span attributes include:
- `db.system`: "chromadb"
- `db.operation`: Operation type
- `db.collection`: Collection name
- Vector database-specific attributes

Sources: [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:10-53]()

## Usage

### Basic Usage

To use vector database instrumentation, you need to:

1. Install the appropriate instrumentation package:

```bash
pip install opentelemetry-instrumentation-pinecone  # Example for Pinecone
```

2. Initialize the instrumentation in your application:

```python
from opentelemetry.instrumentation.pinecone import PineconeInstrumentor

# Initialize the instrumentation
PineconeInstrumentor().instrument()

# Use the vector database as normal
import pinecone
pinecone.init(api_key="your-api-key", environment="your-environment")
```

### Integration with LLM Applications

Vector database instrumentations are particularly valuable in Retrieval-Augmented Generation (RAG) applications, where they can be combined with LLM instrumentations to trace the complete flow from text input to embedding generation to vector operations and back.

### RAG Workflow with Instrumentation

```mermaid
sequenceDiagram
    participant App as "RAG Application"
    participant LLM as "LLM Service"
    participant VectorDB as "Vector Database"
    
    Note over App,VectorDB: Instrumentation active across all components
    
    App->>LLM: Generate embeddings for query
    LLM-->>App: Return embeddings
    
    App->>VectorDB: Query for similar vectors
    VectorDB-->>App: Return relevant documents
    
    App->>LLM: Generate response with retrieved context
    LLM-->>App: Return generated response
```

Sources: [packages/opentelemetry-instrumentation-langchain/pyproject.toml:48-50]()

## Example: RAG Application with OpenLLMetry

This example demonstrates instrumenting both OpenAI (for LLM operations) and Pinecone (for vector operations) in a RAG application:

```python
# Initialize OpenLLMetry
from traceloop.sdk import Traceloop
Traceloop.init(app_name="rag-app")

# Both OpenAI and Pinecone instrumentation are automatically enabled

# RAG application code
import openai
import pinecone

# Initialize Pinecone
pinecone.init(api_key="your-api-key", environment="your-environment")
index = pinecone.Index("your-index")

# Generate embedding for the query
embedding_response = openai.Embedding.create(
    input="How do vector databases work?",
    model="text-embedding-ada-002"
)
query_embedding = embedding_response.data[0].embedding

# Query Pinecone for similar documents
results = index.query(
    vector=query_embedding,
    top_k=3,
    include_metadata=True
)

# Generate response with retrieved context
context = " ".join([match.metadata.get("text", "") for match in results.matches])
completion = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": f"Context: {context}\n\nQuestion: How do vector databases work?"}
    ]
)
```

In this example, OpenLLMetry will create spans for:
1. The embedding generation operation
2. The vector database query operation
3. The chat completion operation

These operations will be connected in a single trace, providing end-to-end observability of the RAG workflow.

Sources: [packages/traceloop-sdk/pyproject.toml:38-60]()

## Dependencies

Vector database instrumentations depend on:

- `opentelemetry-api`: The core OpenTelemetry API
- `opentelemetry-instrumentation`: Base instrumentation utilities
- `opentelemetry-semantic-conventions`: Standard naming conventions
- `opentelemetry-semantic-conventions-ai`: AI-specific semantic conventions

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:25-30]()

---

# Page: Advanced Topics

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

# Page: Privacy Controls

# Privacy Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/config.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/config.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/span_utils.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/span_utils.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py)
- [packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml](packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml)
- [packages/opentelemetry-instrumentation-langchain/tests/metrics/test_langchain_metrics.py](packages/opentelemetry-instrumentation-langchain/tests/metrics/test_langchain_metrics.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_chains.py](packages/opentelemetry-instrumentation-langchain/tests/test_chains.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_documents_chains.py](packages/opentelemetry-instrumentation-langchain/tests/test_documents_chains.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_generation_role_extraction.py](packages/opentelemetry-instrumentation-langchain/tests/test_generation_role_extraction.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py](packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_llms.py](packages/opentelemetry-instrumentation-langchain/tests/test_llms.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py](packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/traceloop-sdk/tests/test_tasks.py](packages/traceloop-sdk/tests/test_tasks.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



This page documents the privacy control mechanisms available in OpenLLMetry for controlling what data is captured in traces, especially when dealing with sensitive content. These controls allow you to limit the information collected from LLM interactions, helping you maintain compliance with privacy policies, regulations, and security standards.

## Overview

OpenLLMetry provides several mechanisms to control what data is included in traces:

1. **Content Tracing Control** - Enable/disable tracing of prompt and completion content
2. **Instrumentation Suppression** - Selectively disable instrumentation for certain operations
3. **Image Handling** - Special handling for base64-encoded images
4. **Content Filtering Information** - Visibility into content that was filtered by LLM providers

```mermaid
flowchart TD
    subgraph "Privacy Control Mechanisms"
        A["Content Tracing Controls"]
        B["Instrumentation Suppression"]
        C["Image Handling"]
        D["Content Filtering Information"]
    end

    subgraph "Configuration Methods"
        E["Environment Variables"]
        F["Context API"]
        G["SDK Configuration"]
    end

    subgraph "Affected Components"
        H["LLM Provider Instrumentations"]
        I["Framework Instrumentations"]
        J["Vector DB Instrumentations"]
        K["OpenTelemetry Spans"]
    end

    A --> E
    A --> F
    B --> F
    C --> G
    A --> K
    B --> H
    B --> I
    B --> J
    C --> K
    D --> K
```

Sources: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:36-39](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:247-257]()

## Content Tracing Control

The most basic privacy control in OpenLLMetry is the ability to enable or disable tracing of prompt and completion content.

### Environment Variable Control

By default, OpenLLMetry captures the full text of prompts and completions. To disable this behavior, set the `TRACELOOP_TRACE_CONTENT` environment variable to `false`:

```bash
export TRACELOOP_TRACE_CONTENT=false
```

This setting affects all prompts and completions across all instrumentations.

### Context-Based Control

You can also dynamically control content tracing using the OpenTelemetry Context API by setting the `override_enable_content_tracing` value:

```python
from opentelemetry import context

# Temporarily enable content tracing regardless of environment variable
ctx = context.set_value("override_enable_content_tracing", True)
token = context.attach(ctx)

# ... your LLM operations here ...

# Restore previous context
context.detach(token)
```

```mermaid
flowchart LR
    subgraph "Content Tracing Decision"
        A["should_send_prompts()"]
        B{"TRACELOOP_TRACE_CONTENT env var?"}
        C{"override_enable_content_tracing set?"}
        D["Include content in spans"]
        E["Exclude content from spans"]
    end

    A --> B
    B -->|"true or not set"| D
    B -->|"false"| C
    C -->|"true"| D
    C -->|"false"| E
```

Sources: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:36-39]()

When content tracing is disabled, OpenLLMetry will still trace the calls to LLM providers, but the actual content of prompts and completions will be omitted from the spans. Other metadata like token counts, model names, and timing information will still be captured.

## Instrumentation Suppression

Sometimes you might want to completely disable instrumentation for specific operations. OpenLLMetry provides two levels of suppression:

### Global Instrumentation Suppression

To suppress all OpenTelemetry instrumentation (not just LLM-related):

```python
from opentelemetry import context
from opentelemetry.instrumentation.utils import _SUPPRESS_INSTRUMENTATION_KEY

# Disable all instrumentation
ctx = context.set_value(_SUPPRESS_INSTRUMENTATION_KEY, True)
token = context.attach(ctx)

# ... operations with no instrumentation ...

# Restore instrumentation
context.detach(token)
```

### LLM-Specific Instrumentation Suppression

To suppress only LLM-related instrumentation:

```python
from opentelemetry import context
from opentelemetry.semconv_ai import SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY

# Disable only LLM instrumentation
ctx = context.set_value(SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY, True)
token = context.attach(ctx)

# ... LLM operations with no instrumentation ...

# Restore LLM instrumentation
context.detach(token)
```

This is useful when you need to make LLM calls for internal processing that shouldn't be part of your observability data.

```mermaid
flowchart TD
    A["LLM API Call"] --> B{"_SUPPRESS_INSTRUMENTATION_KEY set?"}
    B -->|"Yes"| C["Skip Instrumentation"]
    B -->|"No"| D{"SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY set?"}
    D -->|"Yes"| C
    D -->|"No"| E["Apply Instrumentation"]
```

Sources: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:70-73](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:57-60](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py:43-46]()

## Image Handling

When using vision models with base64-encoded images, OpenLLMetry provides special handling to avoid storing large binary data in traces. 

### Base64 Image Upload Configuration

By default, OpenLLMetry will include the base64-encoded images in the spans. However, you can configure it to upload images to your own storage and replace them with URLs in the spans:

```python
from traceloop.sdk import Traceloop

# Configure an upload handler for base64 images
async def upload_image(trace_id, span_id, image_name, base64_string):
    # Your code to upload the image to your storage
    # ...
    return "https://your-storage.example.com/path/to/image"

# Initialize with the upload handler
Traceloop.init(
    upload_base64_image=upload_image
)
```

```mermaid
flowchart TD
    A["Chat Request with Base64 Images"] --> B["Instrumentation Logic"]
    B --> C{"Is Base64 Image?"}
    C -->|"Yes"| D{"Config.upload_base64_image set?"}
    D -->|"Yes"| E["Upload Image & Replace with URL"]
    D -->|"No"| F["Keep Base64 Data"]
    C -->|"No"| F
    F --> G["Create Span with Content"]
    E --> G
```

Sources: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:340-362]()

## Content Filtering Information

OpenLLMetry captures information about content filtering performed by LLM providers, which can be useful for understanding when and why content is being filtered.

### Completion Filtering

When a completion is filtered by the LLM provider, OpenLLMetry captures the filtering reason and results in the span attributes:

```python
# Example span attributes for filtered completion
{
    "llm.completions.0.finish_reason": "content_filter",
    "llm.completions.0.role": "assistant",
    "llm.completions.0.content": "FILTERED",
    "llm.completions.0.content_filter_results": "{ ... filter details ... }"
}
```

### Prompt Filtering

Similarly, when a prompt is filtered, OpenLLMetry captures the error information:

```python
# Example span attributes for filtered prompt
{
    "llm.prompts.prompt_error": "{ ... error and filter details ... }"
}
```

```mermaid
flowchart TD
    A["LLM Provider Response"] --> B{"Contains content_filter_results?"}
    B -->|"Yes"| C["Add Filter Results to Span"]
    B -->|"No"| D{"finish_reason=='content_filter'?"}
    D -->|"Yes"| E["Mark Content as 'FILTERED'"]
    D -->|"No"| F["Normal Processing"]
    C --> G["Complete Span"]
    E --> G
    F --> G
```

Sources: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:416-438](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:169-197]()

## Trace Context Propagation

OpenLLMetry can propagate trace context to downstream services, allowing you to correlate requests across your entire system. This can be disabled if you want to prevent certain information from being propagated.

### Configuration

You can control trace context propagation through the `Config` class:

```python
from opentelemetry.instrumentation.openai.shared.config import Config

# Disable trace context propagation
Config.enable_trace_context_propagation = False
```

When enabled, trace context is propagated using the W3C Trace Context format.

```mermaid
flowchart TD
    A["LLM API Call"] --> B{"Config.enable_trace_context_propagation?"}
    B -->|"Yes"| C["propagate_trace_context()"]
    B -->|"No"| D["Skip Propagation"]
    C --> E["Set traceparent/tracestate Headers"]
    D --> F["Make API Call"]
    E --> F
```

Sources: [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:306-316](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:256-257]()

## Usage Examples

### Basic Privacy Controls

```python
import os
from traceloop.sdk import Traceloop
from opentelemetry import context
from opentelemetry.semconv_ai import SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY

# Disable content tracing globally
os.environ["TRACELOOP_TRACE_CONTENT"] = "false"

# Initialize Traceloop
Traceloop.init()

# For a specific operation, suppress LLM instrumentation entirely
ctx = context.set_value(SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY, True)
token = context.attach(ctx)

# This call won't be instrumented
client.chat.completions.create(...)

# Restore context
context.detach(token)
```

### Advanced Image Handling

```python
import asyncio
import boto3
from traceloop.sdk import Traceloop

# Create image upload handler
async def upload_to_s3(trace_id, span_id, image_name, base64_string):
    # In a real implementation, you'd upload to S3 here
    s3_path = f"traces/{trace_id}/{span_id}/{image_name}"
    return f"https://your-bucket.s3.amazonaws.com/{s3_path}"

# Initialize with the handler
Traceloop.init(
    upload_base64_image=upload_to_s3
)
```

## Typical Privacy Implementation Table

Here's a summary of typical privacy implementations based on different requirements:

| Privacy Requirement | Implementation |
|--------------------|----------------|
| No content logging | `TRACELOOP_TRACE_CONTENT=false` |
| Exclude sensitive operations | Use `SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY` for specific calls |
| Exclude all traces | Use `_SUPPRESS_INSTRUMENTATION_KEY` for specific calls |
| Handle images securely | Implement `upload_base64_image` handler |
| Isolate trace propagation | Set `Config.enable_trace_context_propagation = False` |
| Monitor content filtering | Look for `content_filter_results` in span attributes |

Sources: [README.md:152-162](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:70-73](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:36-39]()

---

# Page: Exporting Data

# Exporting Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



This document provides detailed instructions for exporting telemetry data from OpenLLMetry to various observability backends. It covers configuration options for traces, metrics, and logs, as well as integration with supported observability platforms.

## Overview of Data Export in OpenLLMetry

OpenLLMetry uses OpenTelemetry's exporting capabilities to send telemetry data to observability backends. The framework supports exporting through:

1. Built-in HTTP and gRPC exporters
2. Custom exporters provided by the user
3. Integration with the OpenTelemetry Collector

```mermaid
graph TD
    subgraph "OpenLLMetry Application"
        App["User Application"]
        Instr["Instrumentations"]
        Tracer["TracerWrapper"]
        Processor["Span Processor"]
        Exporter["Span Exporter"]
    end
    
    subgraph "Backend Options"
        OTelCollector["OpenTelemetry Collector"]
        DirectBackends["Direct Backends"]
    end
    
    subgraph "Observability Systems"
        Traceloop["Traceloop"]
        ObsBackends["Other Observability Platforms"]
    end
    
    App -->|"Uses"| Instr
    Instr -->|"Generates spans"| Tracer
    Tracer -->|"Processes"| Processor
    Processor -->|"Sends data"| Exporter
    Exporter -->|"Option 1"| OTelCollector
    Exporter -->|"Option 2"| DirectBackends
    OTelCollector --> Traceloop
    OTelCollector --> ObsBackends
    DirectBackends --> Traceloop
    DirectBackends --> ObsBackends
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:57-156](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:36-47]()

## Supported Export Destinations

OpenLLMetry supports exporting data to numerous observability backends, including:

| Category | Supported Destinations |
|----------|------------------------|
| Direct Integrations | Traceloop, Axiom, Azure Application Insights, Braintrust, Dash0, Datadog, Dynatrace |
| Cloud Providers | Google Cloud, Oracle Cloud, AWS (via OpenTelemetry) |
| Monitoring Systems | Grafana, Highlight, Honeycomb, HyperDX, IBM Instana, KloudMate, New Relic, Service Now Cloud Observability, SigNoz, Sentry, Splunk |
| Generic | OpenTelemetry Collector (which can forward to any supported backend) |

Sources: [README.md:87-111]()

## Configuring Exporters

### Basic Configuration

The simplest way to configure data export is through the `Traceloop.init()` method:

```python
from traceloop.sdk import Traceloop

Traceloop.init(
    app_name="my-llm-app",
    api_endpoint="https://api.example.com",  # Destination endpoint
    api_key="your-api-key"                   # Authentication
)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:48-197]()

### Exporter Types

OpenLLMetry automatically selects the appropriate exporter type based on the endpoint URL:

```mermaid
flowchart TD
    init["Traceloop.init()"] -->|"Configures"| selectExporter
    selectExporter["Select Exporter Type"] -->|"Contains http/https"| httpExporter["HTTP Exporter"]
    selectExporter -->|"Other protocols"| grpcExporter["gRPC Exporter"]
    httpExporter --> endpoint["endpoint='{api_endpoint}/v1/traces'"]
    grpcExporter --> endpoint2["endpoint='{api_endpoint}'"]
    endpoint --> headers["Add authentication headers"]
    endpoint2 --> headers
    headers --> export["Export telemetry data"]
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:324-328]()

## Processor Types

OpenLLMetry supports two types of span processors that control how data is exported:

| Processor Type | Description | Use Case |
|----------------|-------------|----------|
| Batch Span Processor | Collects spans and exports them in batches | Default; better performance for production environments |
| Simple Span Processor | Exports spans immediately after they end | Debugging, development environments, notebooks |

To disable batch processing (use Simple Span Processor):

```python
Traceloop.init(
    # other parameters
    disable_batch=True
)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:114-121]()

## Authentication Methods

OpenLLMetry supports several authentication methods for connecting to observability backends:

### API Key Authentication

```python
Traceloop.init(
    app_name="my-app",
    api_key="your-api-key"
)
```

This will automatically create an Authorization header with the API key.

### Custom Headers

```python
Traceloop.init(
    app_name="my-app",
    api_endpoint="https://your-endpoint.com",
    headers={"Custom-Auth": "auth-value", "Another-Header": "value"}
)
```

### Environment Variables

Authentication can also be configured via environment variables:
- `TRACELOOP_API_KEY` - API key
- `TRACELOOP_HEADERS` - Custom headers (as a string that will be parsed)
- `TRACELOOP_BASE_URL` - API endpoint

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:86-132]()

## Advanced Export Configuration

### Custom Exporters

You can provide your own custom exporter implementation:

```python
from opentelemetry.sdk.trace.export import ConsoleSpanExporter

Traceloop.init(
    app_name="my-app",
    exporter=ConsoleSpanExporter()  # Custom exporter
)
```

### Custom Processors

Similarly, you can provide your own span processor:

```python
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export import ConsoleSpanExporter

processor = SimpleSpanProcessor(ConsoleSpanExporter())

Traceloop.init(
    app_name="my-app",
    processor=processor
)
```

### Separate Configurations for Metrics and Logs

OpenLLMetry allows configuring separate exporters for metrics and logs:

```python
Traceloop.init(
    app_name="my-app",
    api_key="trace-api-key",
    metrics_exporter=custom_metrics_exporter,
    metrics_headers={"Custom-Auth": "metrics-auth-value"},
    logging_exporter=custom_logging_exporter,
    logging_headers={"Custom-Auth": "logs-auth-value"}
)
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:151-178]()

## Export Data Flow Architecture

The following diagram illustrates the full data flow within OpenLLMetry's export system:

```mermaid
graph TD
    subgraph "Application Code"
        UserCode["User Code"]
        Decorators["@workflow, @task, @agent, @tool"]
    end
    
    subgraph "OpenLLMetry Core"
        Init["Traceloop.init()"]
        TracerWrapper["TracerWrapper"]
        MetricsWrapper["MetricsWrapper"]
        LoggerWrapper["LoggerWrapper"]
    end
    
    subgraph "Instrumentation Layer"
        LLMInstr["LLM Provider Instrumentations"]
        VectorDBInstr["Vector DB Instrumentations"]
        FrameworkInstr["Framework Instrumentations"]
    end
    
    subgraph "Export System"
        SpanProcessor["Span Processor"]
        SpanExporter["Span Exporter"]
        MetricsExporter["Metrics Exporter"]
        LoggingExporter["Logging Exporter"]
    end
    
    subgraph "Observability Backends"
        OTelCollector["OpenTelemetry Collector"]
        DirectBackends["Direct Backend Connections"]
    end
    
    UserCode -->|"Uses"| Decorators
    UserCode -->|"Initializes"| Init
    
    Decorators -->|"Create"| TracerWrapper
    Init -->|"Configures"| TracerWrapper
    Init -->|"Configures"| MetricsWrapper
    Init -->|"Configures"| LoggerWrapper
    
    TracerWrapper -->|"Manages"| LLMInstr
    TracerWrapper -->|"Manages"| VectorDBInstr
    TracerWrapper -->|"Manages"| FrameworkInstr
    
    LLMInstr -->|"Generate spans"| SpanProcessor
    VectorDBInstr -->|"Generate spans"| SpanProcessor
    FrameworkInstr -->|"Generate spans"| SpanProcessor
    
    SpanProcessor -->|"Process spans"| SpanExporter
    MetricsWrapper -->|"Process metrics"| MetricsExporter
    LoggerWrapper -->|"Process logs"| LoggingExporter
    
    SpanExporter -->|"Export traces"| OTelCollector
    SpanExporter -->|"Export traces"| DirectBackends
    MetricsExporter -->|"Export metrics"| OTelCollector
    MetricsExporter -->|"Export metrics"| DirectBackends
    LoggingExporter -->|"Export logs"| OTelCollector
    LoggingExporter -->|"Export logs"| DirectBackends
```

Sources: [packages/traceloop-sdk/traceloop/sdk/__init__.py:36-222](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:57-156]()

## Integration with Specific Backends

Here are configuration examples for common observability backends:

### Traceloop

```python
Traceloop.init(
    app_name="my-app",
    api_endpoint="https://api.traceloop.com",
    api_key="traceloop-api-key"
)
```

### OpenTelemetry Collector

```python
Traceloop.init(
    app_name="my-app",
    api_endpoint="http://localhost:4317",  # gRPC endpoint
    # Or "http://localhost:4318" for HTTP
)
```

### Datadog

```python
Traceloop.init(
    app_name="my-app",
    api_endpoint="https://api.datadoghq.com",
    headers={"DD-API-KEY": "your-datadog-api-key"}
)
```

Sources: [README.md:87-111]()

## Manual Trace Flushing

For cases where you need to ensure traces are sent immediately (such as serverless environments), you can manually flush the exporter:

```python
from traceloop.sdk import Traceloop

# Initialize Traceloop
Traceloop.init(app_name="my-serverless-function")

# Application code here...

# Before the function ends, flush any pending telemetry data
Traceloop.instance.flush()
```

OpenLLMetry automatically registers an `atexit` handler that flushes data when your application exits normally, but manual flushing may be necessary in some environments.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:150-155](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:257-258]()

## Working Example

Here's a complete example of configuring OpenLLMetry with export settings:

```python
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import workflow, task

# Initialize with export configuration
Traceloop.init(
    app_name="joke_generation_service",
    api_endpoint="https://api.traceloop.com",
    api_key="your-api-key",
    disable_batch=True  # For development/debugging
)

@task(name="joke_creation")
def create_joke():
    # Function implementation...
    pass

@workflow(name="joke_workflow")
def joke_workflow():
    # Add association properties for better context
    Traceloop.set_association_properties(
        {"user_id": "user_12345", "chat_id": "chat_1234"}
    )
    
    # Your workflow implementation...
    pass
```

Sources: [packages/sample-app/sample_app/methods_decorated_app.py:1-84]()

## Related Topics

- For information about privacy controls and sensitive content handling, see [Privacy Controls](#7.1)
- For examples of using OpenLLMetry in different scenarios, see [Examples](#8)

---

# Page: Streaming Responses

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/config.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/config.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/utils.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/utils.py)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_image_with_history.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_image_with_history.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_streaming_helper_methods_legacy.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_streaming_helper_methods_legacy.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_sync_streaming_helper_methods_legacy.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_sync_streaming_helper_methods_legacy.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_text_stream_helper_method_legacy.yaml](packages/opentelemetry-instrumentation-anthropic/tests/cassettes/test_messages/test_anthropic_text_stream_helper_method_legacy.yaml)
- [packages/opentelemetry-instrumentation-anthropic/tests/conftest.py](packages/opentelemetry-instrumentation-anthropic/tests/conftest.py)
- [packages/opentelemetry-instrumentation-anthropic/tests/test_completion.py](packages/opentelemetry-instrumentation-anthropic/tests/test_completion.py)
- [packages/opentelemetry-instrumentation-anthropic/tests/test_messages.py](packages/opentelemetry-instrumentation-anthropic/tests/test_messages.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py)
- [packages/sample-app/sample_app/anthropic_vision_base64_example.py](packages/sample-app/sample_app/anthropic_vision_base64_example.py)

</details>



## Purpose and Scope

This document explains how OpenLLMetry instruments streaming responses from LLM providers. When applications request streaming responses (where tokens arrive incrementally rather than all at once), the instrumentation must handle partial responses, accumulate data, and emit telemetry only after the stream completes. This page covers the technical implementation for OpenAI and Anthropic streaming, including response wrapping, token accumulation, metrics collection, and cleanup handling.

For general information about LLM provider instrumentation, see [LLM Provider Instrumentations](#4). For metrics configuration, see [Metrics and Events](#3.6).

---

## Streaming Response Detection

The instrumentation first determines whether a response is streaming before applying special handling.

### OpenAI Streaming Detection

```mermaid
graph TB
    Response["API Response Object"]
    Check["is_streaming_response()"]
    V1Check{"OpenAI v1.x?"}
    TypeCheck1["isinstance(response, openai.Stream)<br/>or openai.AsyncStream"]
    TypeCheck0["isinstance(response, GeneratorType)<br/>or AsyncGeneratorType"]
    IsStreaming["Return True:<br/>Apply streaming wrapper"]
    NotStreaming["Return False:<br/>Handle as regular response"]
    
    Response --> Check
    Check --> V1Check
    V1Check -->|Yes| TypeCheck1
    V1Check -->|No| TypeCheck0
    TypeCheck1 -->|Match| IsStreaming
    TypeCheck1 -->|No Match| NotStreaming
    TypeCheck0 -->|Match| IsStreaming
    TypeCheck0 -->|No Match| NotStreaming
```

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:340-348]()

### Anthropic Streaming Detection

```mermaid
graph TB
    Response["API Response Object"]
    Check["is_streaming_response()"]
    TypeCheck["isinstance(response, Stream)<br/>or isinstance(response, AsyncStream)"]
    ManagerCheck["is_stream_manager()"]
    IsStream["Return True:<br/>Use AnthropicStream wrapper"]
    IsManager["Return True:<br/>Use WrappedMessageStreamManager"]
    NotStreaming["Return False:<br/>Handle as regular response"]
    
    Response --> Check
    Check --> TypeCheck
    TypeCheck -->|Match| IsStream
    TypeCheck -->|No Match| ManagerCheck
    ManagerCheck -->|Match| IsManager
    ManagerCheck -->|No Match| NotStreaming
```

**Sources:** [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/__init__.py:157-176]()

---

## OpenAI Streaming Implementation

OpenAI streaming responses are wrapped in the `ChatStream` class, which intercepts iteration, accumulates chunks, and emits telemetry after completion.

### ChatStream Wrapper Class

The `ChatStream` class uses `wrapt.ObjectProxy` to transparently wrap the streaming response while preserving its interface.

```mermaid
classDiagram
    class ObjectProxy {
        <<external>>
        __wrapped__
    }
    
    class ChatStream {
        -Span _span
        -Counter _token_counter
        -Counter _choice_counter
        -Histogram _duration_histogram
        -Histogram _streaming_time_to_first_token
        -Histogram _streaming_time_to_generate
        -float _start_time
        -bool _first_token
        -dict _complete_response
        -bool _cleanup_completed
        -Lock _cleanup_lock
        +__iter__()
        +__aiter__()
        +__next__()
        +__anext__()
        +__enter__()
        +__exit__()
        +_process_item(chunk)
        +_process_complete_response()
        +_ensure_cleanup()
    }
    
    ObjectProxy <|-- ChatStream
```

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant Wrapper as chat_wrapper()
    participant API as OpenAI API
    participant Stream as ChatStream
    participant Span as OpenTelemetry Span
    
    Wrapper->>Span: start_span("openai.chat")
    Wrapper->>API: wrapped(*args, **kwargs)
    API-->>Wrapper: streaming response
    Wrapper->>Stream: new ChatStream(span, response, metrics)
    Note over Stream: Span remains open
    Wrapper-->>Wrapper: return ChatStream
    Note over Stream: Telemetry recorded<br/>when iteration completes
```

**Sources:** 
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:601-645]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:120-147]()

### Stream Iteration and Accumulation

Each iteration yields a chunk to the caller while accumulating response data internally.

```mermaid
graph TD
    Start["Application iterates stream"]
    Next["__next__() or __anext__()"]
    GetChunk["self.__wrapped__.__next__()"]
    StopCheck{"StopIteration<br/>or StopAsyncIteration?"}
    ProcessChunk["_process_item(chunk)"]
    RecordEvent["span.add_event(LLM_CONTENT_COMPLETION_CHUNK)"]
    FirstTokenCheck{"_first_token?"}
    RecordFirstToken["Record streaming_time_to_first_token<br/>metric"]
    Accumulate["_accumulate_stream_items(chunk, _complete_response)"]
    YieldChunk["yield chunk to caller"]
    ProcessComplete["_process_complete_response()"]
    Cleanup["Set token metrics<br/>Set span attributes<br/>Record duration<br/>span.end()"]
    RaiseStop["Raise StopIteration"]
    
    Start --> Next
    Next --> GetChunk
    GetChunk --> StopCheck
    StopCheck -->|No| ProcessChunk
    ProcessChunk --> RecordEvent
    RecordEvent --> FirstTokenCheck
    FirstTokenCheck -->|Yes| RecordFirstToken
    FirstTokenCheck -->|No| Accumulate
    RecordFirstToken --> Accumulate
    Accumulate --> YieldChunk
    YieldChunk --> Start
    StopCheck -->|Yes| ProcessComplete
    ProcessComplete --> Cleanup
    Cleanup --> RaiseStop
```

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `__next__` / `__anext__` | Intercepts iteration, processes chunks | [chat_wrappers.py:683-713]() |
| `_process_item` | Records event, tracks first token timing | [chat_wrappers.py:715-727]() |
| `_accumulate_stream_items` | Merges chunk data into complete response | Implementation varies by provider |
| `_process_complete_response` | Finalizes metrics and span | [chat_wrappers.py:739-783]() |

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:683-727]()

### Metrics Collection for Streaming

Streaming responses emit additional time-based metrics beyond standard token counts.

```mermaid
graph TB
    subgraph "Timing Metrics"
        Start["Stream start_time"]
        FirstToken["First chunk arrives"]
        LastChunk["Last chunk (StopIteration)"]
        
        TTFT["streaming_time_to_first_token<br/>= first_token_time - start_time"]
        TTG["streaming_time_to_generate<br/>= completion_time - first_token_time"]
        Duration["duration<br/>= completion_time - start_time"]
        
        Start --> FirstToken
        FirstToken --> TTFT
        FirstToken --> LastChunk
        LastChunk --> TTG
        Start --> LastChunk
        LastChunk --> Duration
    end
    
    subgraph "Token Metrics"
        TokenUsage["Usage from response"]
        InputTokens["gen_ai.token_type = 'input'"]
        OutputTokens["gen_ai.token_type = 'output'"]
        
        TokenUsage --> InputTokens
        TokenUsage --> OutputTokens
    end
    
    subgraph "Shared Attributes"
        Model["gen_ai.response.model"]
        Operation["gen_ai.operation.name = 'chat'"]
        Server["server.address"]
        StreamFlag["stream = True"]
    end
```

**Metric Recording:**

```mermaid
sequenceDiagram
    participant Stream as ChatStream
    participant Metrics as Metric Instruments
    
    Note over Stream: First chunk arrives
    Stream->>Metrics: streaming_time_to_first_token.record(<br/>  time_of_first_token - start_time,<br/>  attributes={model, operation, stream=True})
    
    Note over Stream: Stream completes
    Stream->>Metrics: streaming_time_to_generate.record(<br/>  completion_time - time_of_first_token,<br/>  attributes={...})
    Stream->>Metrics: duration_histogram.record(<br/>  completion_time - start_time,<br/>  attributes={...})
    Stream->>Metrics: token_counter.record(<br/>  prompt_tokens,<br/>  attributes={token_type='input', ...})
    Stream->>Metrics: token_counter.record(<br/>  completion_tokens,<br/>  attributes={token_type='output', ...})
    Stream->>Metrics: choice_counter.add(<br/>  num_choices,<br/>  attributes={finish_reason, ...})
```

**Token Usage Sources:**

1. **From API Response**: Modern OpenAI streaming includes `usage` in final chunks
2. **From Span Attributes**: Set on span via `_set_span_stream_usage()`

**Sources:**
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:719-725]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:740-770]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:563-599]()

### Cleanup and Error Handling

The `ChatStream` class ensures proper cleanup even when streams are not fully consumed.

```mermaid
stateDiagram-v2
    [*] --> Streaming: Stream created
    Streaming --> FullyConsumed: All chunks iterated
    Streaming --> PartiallyConsumed: Stream abandoned
    Streaming --> Error: Exception during iteration
    
    FullyConsumed --> CompleteCleanup: _process_complete_response()
    PartiallyConsumed --> EnsureCleanup: __del__() or __exit__()
    Error --> EnsureCleanup: Exception handler
    
    CompleteCleanup --> RecordMetrics: Full metrics
    CompleteCleanup --> SetAttributes: Complete response attributes
    CompleteCleanup --> EndSpan: span.end()
    
    EnsureCleanup --> CheckLock: Acquire _cleanup_lock
    CheckLock --> CheckCompleted: Check _cleanup_completed flag
    CheckCompleted --> PartialMetrics: _record_partial_metrics()
    PartialMetrics --> EndSpan
    
    EndSpan --> [*]
```

**Thread-Safe Cleanup Pattern:**

| Scenario | Trigger | Behavior |
|----------|---------|----------|
| Normal completion | `StopIteration` in `__next__` | `_process_complete_response()` with full metrics |
| Context manager exit | `__exit__()` called | `_ensure_cleanup()` via context manager protocol |
| Garbage collection | `__del__()` invoked | `_ensure_cleanup()` if not already completed |
| Exception during iteration | Any exception in `__next__` | `_ensure_cleanup()` called, span status set to ERROR |

**Partial Metrics Logic:**

When a stream is not fully consumed, partial metrics are still recorded based on available data:
- Duration from start time to cleanup time
- Token metrics from accumulated chunks (may be incomplete)
- Response attributes from partial `_complete_response`

**Sources:**
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:646-669]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:785-854]()

---

## Anthropic Streaming Implementation

Anthropic's streaming format differs from OpenAI's, using structured events rather than delta chunks.

### Stream Event Processing

Anthropic streams emit different event types that must be processed to reconstruct the complete response.

```mermaid
graph TD
    Event["Anthropic Stream Event"]
    TypeCheck{"event.type?"}
    
    MessageStart["message_start"]
    MSProcess["Store model, usage, id"]
    
    BlockStart["content_block_start"]
    BSProcess["Initialize event at index<br/>Store type, id, name"]
    
    BlockDelta["content_block_delta"]
    BDCheck{"delta.type?"}
    ThinkingDelta["thinking_delta"]
    TextDelta["text_delta"]
    InputDelta["input_json_delta"]
    AppendThinking["Append to events[index].text"]
    AppendText["Append to events[index].text"]
    AppendInput["Append to events[index].input"]
    
    MessageDelta["message_delta"]
    MDProcess["Set finish_reason for all events<br/>Update output_tokens in usage"]
    
    Event --> TypeCheck
    TypeCheck --> MessageStart
    MessageStart --> MSProcess
    TypeCheck --> BlockStart
    BlockStart --> BSProcess
    TypeCheck --> BlockDelta
    BlockDelta --> BDCheck
    BDCheck --> ThinkingDelta
    BDCheck --> TextDelta
    BDCheck --> InputDelta
    ThinkingDelta --> AppendThinking
    TextDelta --> AppendText
    InputDelta --> AppendInput
    TypeCheck --> MessageDelta
    MessageDelta --> MDProcess
```

**Event Type Mapping:**

| Event Type | Purpose | Stored Data |
|------------|---------|-------------|
| `message_start` | Initialization | `model`, `usage` (initial), `id` |
| `content_block_start` | New content block | `index`, `type` (text/tool_use), tool `id`/`name` |
| `content_block_delta` | Content increment | Append `text`, `thinking`, or `input` JSON |
| `message_delta` | Stream completion | `stop_reason`, updated `output_tokens` |
| `message_stop` | End marker | No data processing |

**Sources:** [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:32-70]()

### Helper Method Preservation

Anthropic's SDK provides helper methods on streams (`text_stream`, `get_final_message`, `until_done`). The instrumentation wrapper preserves these by intercepting and instrumenting them.

```mermaid
graph LR
    subgraph "Application Code"
        App["app.py"]
    end
    
    subgraph "AnthropicStream Wrapper"
        GetAttr["__getattr__(name)"]
        InstrTextStream["_instrumented_text_stream"]
        InstrFinalMsg["_instrumented_get_final_message"]
        InstrUntilDone["_instrumented_until_done"]
    end
    
    subgraph "Original Stream"
        OrigTextStream["text_stream property"]
        OrigFinalMsg["get_final_message()"]
        OrigUntilDone["until_done()"]
    end
    
    App -->|"stream.text_stream"| GetAttr
    GetAttr -->|name == 'text_stream'| InstrTextStream
    InstrTextStream -->|"Iterate through self<br/>(triggers instrumentation)"| InstrTextStream
    InstrTextStream -->|"Yield delta.text"| App
    
    App -->|"stream.get_final_message()"| GetAttr
    GetAttr -->|name == 'get_final_message'| InstrFinalMsg
    InstrFinalMsg -->|"Consume entire stream"| InstrFinalMsg
    InstrFinalMsg -->|"Call original method"| OrigFinalMsg
    OrigFinalMsg -->|"Return final message"| App
```

**Instrumented Helper Methods:**

```mermaid
sequenceDiagram
    participant App as Application
    participant Wrapper as AnthropicStream
    participant Original as Original Stream
    
    Note over App: Using text_stream
    App->>Wrapper: for text in stream.text_stream
    Wrapper->>Wrapper: _instrumented_text_stream
    loop For each event
        Wrapper->>Wrapper: __next__() (instrumented)
        Wrapper->>Wrapper: _process_response_item()
        Note over Wrapper: Telemetry recorded
        Wrapper->>App: yield event.delta.text
    end
    
    Note over App: Using get_final_message
    App->>Wrapper: await stream.get_final_message()
    Wrapper->>Wrapper: async for _ in self (consume stream)
    Note over Wrapper: All telemetry recorded
    Wrapper->>Original: original.get_final_message()
    Original-->>Wrapper: final message object
    Wrapper-->>App: final message object
```

**Sources:** 
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:172-205]()
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:327-363]()

---

## Streaming-Specific Metrics

The following metrics are recorded specifically for streaming responses:

### OpenAI Streaming Metrics

| Metric Name | Instrument Type | Description | Unit |
|-------------|----------------|-------------|------|
| `gen_ai.client.token.usage` | Histogram | Token counts with `gen_ai.token_type` dimension | `token` |
| `gen_ai.client.generation.choices` | Counter | Number of completion choices | `choice` |
| `gen_ai.client.operation.duration` | Histogram | Total request duration | `s` |
| `gen_ai.client.operation.streaming_time_to_first_token` | Histogram | Time until first token arrives | `s` |
| `gen_ai.client.operation.streaming_time_to_generate` | Histogram | Time from first token to completion | `s` |

**Metric Dimensions:**

All streaming metrics include these attributes:
- `gen_ai.system`: Provider (e.g., `"openai"`, `"Azure"`)
- `gen_ai.response.model`: Model name from response
- `gen_ai.operation.name`: `"chat"` or operation type
- `server.address`: Base URL
- `stream`: `True` for streaming responses

**Sources:**
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:719-725]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:766-770]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:373-386]()

### Anthropic Streaming Metrics

Anthropic streaming uses similar metrics but with provider-specific attributes:

| Metric Name | Additional Notes |
|-------------|------------------|
| `gen_ai.client.token.usage` | Includes cache token dimensions: `gen_ai.usage.cache_read_input_tokens`, `gen_ai.usage.cache_creation_input_tokens` |
| `gen_ai.client.generation.choices` | Includes `llm.response.stop_reason` attribute |
| `gen_ai.client.operation.duration` | From request start to stream completion |

**Sources:** [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:72-130]()

---

## Context Manager Support

Both OpenAI and Anthropic streaming wrappers support context manager protocol for automatic cleanup.

```mermaid
sequenceDiagram
    participant App as Application
    participant Stream as ChatStream/AnthropicStream
    participant Span as Span
    
    App->>Stream: with stream:
    Note over Stream: __enter__() called
    Stream-->>App: return self
    
    loop Stream iteration
        App->>Stream: for chunk in stream
        Stream->>Stream: __next__()
        Stream-->>App: yield chunk
    end
    
    Note over App: Exit with block
    App->>Stream: __exit__(exc_type, exc_val, exc_tb)
    Stream->>Stream: _ensure_cleanup()
    alt Cleanup not completed
        Stream->>Stream: _record_partial_metrics()
        Stream->>Span: span.end()
    else Already completed
        Note over Stream: Skip cleanup
    end
    Stream->>Stream: Delegate to __wrapped__.__exit__()
    Stream-->>App: return False
```

**Usage Pattern:**

```python
# OpenAI example
with client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True
) as stream:
    for chunk in stream:
        print(chunk.choices[0].delta.content, end="")
# Automatic cleanup ensures span is closed
```

**Sources:**
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:651-669]()
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:207-225]()

---

## Span Attributes for Streaming

Streaming responses accumulate the full response data before setting span attributes.

### Accumulated Attributes

| Attribute | Source | Set When |
|-----------|--------|----------|
| `gen_ai.response.model` | From first/accumulated chunks | Stream completion |
| `gen_ai.response.id` | From first chunk | Stream completion |
| `gen_ai.usage.input_tokens` | From API usage or calculation | Stream completion |
| `gen_ai.usage.output_tokens` | From API usage or calculation | Stream completion |
| `llm.usage.total_tokens` | Sum of input + output | Stream completion |
| `gen_ai.prompt.{N}.content` | Request messages | Before streaming starts |
| `gen_ai.completion.{N}.content` | Accumulated chunk content | Stream completion |
| `gen_ai.completion.{N}.finish_reason` | From final chunk | Stream completion |

### Event Recording

Each chunk generates a span event:

```mermaid
graph LR
    Chunk["Stream Chunk Arrives"]
    Event["span.add_event()"]
    Name["Event Name:<br/>'llm.content.completion.chunk'"]
    Timestamp["Automatic Timestamp"]
    
    Chunk --> Event
    Event --> Name
    Event --> Timestamp
```

Event counts can be used to track streaming progress and chunk frequency.

**Sources:**
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:716-717]()
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:772-779]()

---

## Error Handling in Streaming

Errors during streaming are captured and properly reflected in telemetry.

```mermaid
graph TB
    IterStart["Stream Iteration"]
    TryNext["Try: __next__()"]
    Success["Chunk received"]
    Error["Exception raised"]
    StopIter["StopIteration"]
    
    CheckType{"Exception Type?"}
    NetworkErr["Network/API Error"]
    OtherErr["Other Exception"]
    
    SetStatus["span.set_status(ERROR)"]
    RecordException["span.record_exception(e)"]
    RecordMetrics["Record error metrics"]
    Cleanup["_ensure_cleanup()"]
    EndSpan["span.end()"]
    Reraise["Re-raise exception"]
    
    NormalComplete["_process_complete_response()"]
    
    IterStart --> TryNext
    TryNext --> Success
    TryNext --> Error
    TryNext --> StopIter
    
    Success --> IterStart
    StopIter --> NormalComplete
    NormalComplete --> EndSpan
    
    Error --> CheckType
    CheckType --> NetworkErr
    CheckType --> OtherErr
    NetworkErr --> SetStatus
    OtherErr --> SetStatus
    SetStatus --> RecordException
    RecordException --> RecordMetrics
    RecordMetrics --> Cleanup
    Cleanup --> EndSpan
    EndSpan --> Reraise
```

**Exception Counter Attributes:**

When exceptions occur, metrics are recorded with:
- `gen_ai.system`: Provider name
- `error.type`: Exception class name (e.g., `"RateLimitError"`, `"APIConnectionError"`)

**Sources:** 
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:686-694]()
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/streaming.py:218-225]()

---

## Legacy OpenAI Support (v0.x)

For OpenAI SDK versions before 1.0, streaming uses generator functions instead of wrapper classes.

```mermaid
graph TB
    Response["Streaming Response"]
    LegacyCheck{"OpenAI v1.x?"}
    ModernPath["Return ChatStream wrapper"]
    LegacySync["_build_from_streaming_response()"]
    LegacyAsync["_abuild_from_streaming_response()"]
    
    Generator["Generator Function"]
    Loop["for item in response:<br/>  yield item"]
    Accumulate["Accumulate to complete_response"]
    YieldItem["yield item to caller"]
    AfterLoop["After loop completes"]
    SetAttrs["Set span attributes"]
    SetMetrics["Record metrics"]
    EndSpan["span.end()"]
    
    Response --> LegacyCheck
    LegacyCheck -->|Yes| ModernPath
    LegacyCheck -->|No, Sync| LegacySync
    LegacyCheck -->|No, Async| LegacyAsync
    
    LegacySync --> Generator
    Generator --> Loop
    Loop --> Accumulate
    Accumulate --> YieldItem
    YieldItem --> Loop
    Loop --> AfterLoop
    AfterLoop --> SetAttrs
    SetAttrs --> SetMetrics
    SetMetrics --> EndSpan
```

**Key Differences:**

| Aspect | Modern (v1.x) | Legacy (v0.x) |
|--------|---------------|---------------|
| Wrapper Type | `ChatStream` class (ObjectProxy) | Generator function |
| Cleanup | `__del__`, `__exit__`, StopIteration | After generator exhausted |
| Context Manager | Supported | Not supported |
| Partial Consumption | Handles via `_ensure_cleanup()` | No special handling |

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:859-928]()

---

# Page: Custom Span Processors

# Custom Span Processors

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



## Purpose and Scope

This document explains how to configure custom span processors in OpenLLMetry to control how telemetry data is processed and exported. Span processors intercept spans during their lifecycle to perform operations like filtering, modification, batching, and exporting to custom backends.

For general configuration of exporters and observability backends, see [Exporting Data](#7.2). For information about controlling what data is captured in spans, see [Privacy Controls](#7.1). For details on semantic conventions and span attributes, see [Semantic Conventions](#7.6).

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:1-433](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:1-269]()

---

## OpenTelemetry Span Processor Basics

OpenLLMetry is built on OpenTelemetry's standard architecture, which uses span processors to handle span lifecycle events. A span processor implements two key methods:

- `on_start(span, parent_context)` - Called when a span begins
- `on_end(span)` - Called when a span completes

The SDK provides a default processor that exports spans via OTLP HTTP/gRPC, but you can substitute or supplement it with custom processors.

```mermaid
graph TB
    subgraph "Application Code"
        App["Application<br/>Makes LLM calls"]
    end
    
    subgraph "Instrumentation Layer"
        Instr["Instrumentation<br/>Creates spans"]
    end
    
    subgraph "TracerProvider"
        TP["TracerProvider"]
    end
    
    subgraph "Span Processor Pipeline"
        direction LR
        OnStart["on_start()<br/>Span begins"]
        OnEnd["on_end()<br/>Span completes"]
    end
    
    subgraph "Custom Processors"
        CP1["CustomProcessor1<br/>on_start / on_end"]
        CP2["CustomProcessor2<br/>on_start / on_end"]
        Default["DefaultProcessor<br/>BatchSpanProcessor"]
    end
    
    subgraph "Export"
        Exporter["SpanExporter<br/>OTLP HTTP/gRPC"]
        Backend["Observability Backend"]
    end
    
    App --> Instr
    Instr --> TP
    TP --> OnStart
    OnStart --> CP1
    CP1 --> CP2
    CP2 --> Default
    OnStart --> OnEnd
    OnEnd --> Default
    Default --> Exporter
    Exporter --> Backend
```

**Diagram: Span processor pipeline architecture**

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:16-24](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:7-9]()

---

## Configuring a Single Custom Processor

Pass a custom `SpanProcessor` instance to `Traceloop.init()` using the `processor` parameter. When provided, this replaces the default processor entirely.

**Basic Example:**

```python
from opentelemetry.sdk.trace import SpanProcessor
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from traceloop.sdk import Traceloop

# Create a custom processor
console_exporter = ConsoleSpanExporter()
custom_processor = SimpleSpanProcessor(console_exporter)

# Initialize with custom processor
Traceloop.init(
    app_name="my_app",
    processor=custom_processor
)
```

When you provide a custom processor, the SDK automatically chains it with Traceloop's internal `on_start` logic to ensure workflow names, entity paths, association properties, and prompt metadata are still attached to spans.

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:62-71](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:114-126]()

---

## Using Multiple Processors Simultaneously

To export telemetry to multiple backends or apply multiple processing steps, pass a list of processors:

```python
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
    ConsoleSpanExporter
)
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from traceloop.sdk import Traceloop

# Processor 1: Export to custom backend
custom_exporter = OTLPSpanExporter(endpoint="https://my-backend.com/v1/traces")
processor1 = BatchSpanProcessor(custom_exporter)

# Processor 2: Also log to console
console_exporter = ConsoleSpanExporter()
processor2 = SimpleSpanProcessor(console_exporter)

# Initialize with multiple processors
Traceloop.init(
    app_name="my_app",
    processor=[processor1, processor2]
)
```

The SDK chains each processor's `on_start` method with Traceloop's internal logic, ensuring all processors receive properly enriched spans.

```mermaid
graph TB
    subgraph "Traceloop.init()"
        Init["processor=[proc1, proc2]"]
    end
    
    subgraph "TracerWrapper.__new__()"
        TW["TracerWrapper"]
        Check{"isinstance(processor, list)?"}
    end
    
    subgraph "Multiple Processor Handling"
        Loop["for proc in processor:"]
        Wrap1["Wrap proc.on_start<br/>to chain with<br/>_span_processor_on_start"]
        AddToProvider["tracer_provider.add_span_processor(proc)"]
    end
    
    subgraph "Runtime Span Creation"
        SpanStart["Span starts"]
        Chain1["_span_processor_on_start<br/>adds workflow/entity/prompt context"]
        Chain2["proc1.on_start<br/>custom processing"]
        Chain3["proc2.on_start<br/>custom processing"]
    end
    
    Init --> TW
    TW --> Check
    Check -->|Yes| Loop
    Loop --> Wrap1
    Wrap1 --> AddToProvider
    AddToProvider --> Loop
    
    SpanStart --> Chain1
    Chain1 --> Chain2
    Chain2 --> Chain3
```

**Diagram: Multiple processor initialization and chaining**

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:96-112]()

---

## Combining Default Processor with Custom Processors

To preserve Traceloop's default OTLP export while adding custom processing, use `Traceloop.get_default_span_processor()`:

```python
from traceloop.sdk import Traceloop
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter

# Get the default Traceloop processor
default_processor = Traceloop.get_default_span_processor(
    api_key="your-api-key",
    api_endpoint="https://api.traceloop.com"
)

# Create custom processor
console_processor = SimpleSpanProcessor(ConsoleSpanExporter())

# Use both processors
Traceloop.init(
    app_name="my_app",
    processor=[default_processor, console_processor]
)
```

The `get_default_span_processor()` method accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `disable_batch` | `bool` | If `True`, uses `SimpleSpanProcessor` instead of `BatchSpanProcessor` (default: `False`) |
| `api_endpoint` | `Optional[str]` | OTLP endpoint URL (defaults to `TRACELOOP_BASE_URL` env var or `https://api.traceloop.com`) |
| `api_key` | `Optional[str]` | API key for authentication (defaults to `TRACELOOP_API_KEY` env var) |
| `headers` | `Optional[Dict[str, str]]` | Custom headers for the exporter (overrides api_key if provided) |
| `exporter` | `Optional[SpanExporter]` | Custom exporter to use (overrides endpoint/headers if provided) |

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:208-249](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:402-432]()

---

## Span Postprocess Callbacks

For simpler use cases where you only need to inspect or modify spans after they complete, use the `span_postprocess_callback` parameter instead of implementing a full processor:

```python
from opentelemetry.sdk.trace import ReadableSpan
from traceloop.sdk import Traceloop

def my_callback(span: ReadableSpan):
    # Inspect span attributes
    model = span.attributes.get("gen_ai.request.model")
    tokens = span.attributes.get("gen_ai.usage.input_tokens")
    
    # Log or process the span
    print(f"Model: {model}, Tokens: {tokens}")
    
    # Note: Cannot modify span here (it's ReadableSpan)

Traceloop.init(
    app_name="my_app",
    span_postprocess_callback=my_callback
)
```

The callback receives a `ReadableSpan` and is invoked in the default processor's `on_end` method, just before the span is exported.

**Key Differences:**

| Feature | Custom Processor | Span Postprocess Callback |
|---------|-----------------|---------------------------|
| Access to on_start | Yes | No |
| Access to on_end | Yes | Yes (read-only) |
| Can modify spans | Yes (before on_end) | No (ReadableSpan is immutable) |
| Can control export | Yes | No |
| Complexity | Higher | Lower |

**Sources:** [packages/traceloop-sdk/traceloop/sdk/__init__.py:71-148](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:134-144]()

---

## Internal Processor Chain Implementation

When custom processors are provided, the SDK wraps their `on_start` method to ensure Traceloop's context enrichment happens first:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Instr as Instrumentation
    participant TP as TracerProvider
    participant Wrapped as Wrapped on_start
    participant Internal as _span_processor_on_start
    participant Original as Original processor.on_start
    participant Export as on_end / Export
    
    App->>Instr: Make LLM call
    Instr->>TP: Create span
    TP->>Wrapped: on_start(span, context)
    
    Note over Wrapped: Chained wrapper function
    
    Wrapped->>Internal: Call _span_processor_on_start
    Note over Internal: Add workflow_name<br/>Add agent_name<br/>Add entity_path<br/>Add association_properties<br/>Add prompt metadata
    
    Wrapped->>Original: Call original processor.on_start
    Note over Original: Custom processing
    
    Note over Instr: Span execution...
    
    Instr->>Export: Span completes
    Export->>Export: on_end(span)
    Note over Export: span_postprocess_callback<br/>(if configured)
    Export->>Export: Export to backend
```

**Diagram: Processor on_start chaining sequence**

The chaining logic for a single processor:

```python
# From tracing.py:114-126
elif processor is not None:
    obj.__spans_processor: SpanProcessor = processor
    original_on_start = obj.__spans_processor.on_start

    def chained_on_start(span, parent_context=None, orig=original_on_start):
        obj._span_processor_on_start(span, parent_context)
        if orig:
            orig(span, parent_context)

    obj.__spans_processor.on_start = chained_on_start
    obj.__tracer_provider.add_span_processor(obj.__spans_processor)
```

The `_span_processor_on_start` method adds:
- `traceloop.workflow.name` from context
- `gen_ai.agent.name` from context
- `traceloop.entity.path` from context
- `traceloop.association.properties.*` from context
- Prompt metadata for LLM spans (key, version, template variables)

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:114-148](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:172-184](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]()

---

## Default Processor Configuration

When no custom processor is provided, the SDK creates a default processor based on the endpoint scheme:

```mermaid
graph TB
    subgraph "get_default_span_processor()"
        Start["api_endpoint<br/>headers<br/>disable_batch"]
    end
    
    subgraph "init_spans_exporter()"
        Parse["urlparse(api_endpoint)"]
        Scheme{"parsed.scheme?"}
        HTTP["HTTPExporter<br/>endpoint + '/v1/traces'<br/>headers"]
        GRPC["GRPCExporter<br/>endpoint netloc<br/>insecure=True"]
        GRPCS["GRPCExporter<br/>endpoint netloc<br/>insecure=False"]
        Default["GRPCExporter<br/>insecure=True<br/>(backward compat)"]
    end
    
    subgraph "Processor Creation"
        Notebook{"is_notebook()?"}
        Simple["SimpleSpanProcessor"]
        Batch["BatchSpanProcessor"]
    end
    
    subgraph "Enrichment"
        SetAttr["processor.on_start =<br/>default_span_processor_on_start"]
        Return["return processor"]
    end
    
    Start --> Parse
    Parse --> Scheme
    Scheme -->|"http / https"| HTTP
    Scheme -->|"grpc"| GRPC
    Scheme -->|"grpcs"| GRPCS
    Scheme -->|"no scheme"| Default
    
    HTTP --> Notebook
    GRPC --> Notebook
    GRPCS --> Notebook
    Default --> Notebook
    
    Notebook -->|"Yes OR<br/>disable_batch=True"| Simple
    Notebook -->|No| Batch
    
    Simple --> SetAttr
    Batch --> SetAttr
    SetAttr --> Return
```

**Diagram: Default processor creation logic**

**Endpoint Scheme Support:**

| Scheme | Exporter Type | TLS | Notes |
|--------|---------------|-----|-------|
| `http://` | HTTP | No | Endpoint gets `/v1/traces` appended |
| `https://` | HTTP | Yes | Endpoint gets `/v1/traces` appended |
| `grpc://` | gRPC | No | Uses `insecure=True` |
| `grpcs://` | gRPC | Yes | Uses `insecure=False` |
| (no scheme) | gRPC | No | Backward compatibility |

**Processor Type Selection:**

- `SimpleSpanProcessor` - Exports each span immediately (used in notebooks or when `disable_batch=True`)
- `BatchSpanProcessor` - Batches spans for efficient export (default for most environments)

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:294-333](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:402-432]()

---

## Common Use Cases

### Export to Multiple Backends

```python
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from traceloop.sdk import Traceloop

# Export to Traceloop
traceloop_processor = Traceloop.get_default_span_processor(
    api_key="traceloop-key"
)

# Export to Datadog
datadog_exporter = OTLPSpanExporter(
    endpoint="https://trace.agent.datadoghq.com/v1/traces",
    headers={"DD-API-KEY": "datadog-key"}
)
datadog_processor = BatchSpanProcessor(datadog_exporter)

# Use both
Traceloop.init(
    app_name="my_app",
    processor=[traceloop_processor, datadog_processor]
)
```

### Custom Filtering Processor

```python
from opentelemetry.sdk.trace import SpanProcessor, ReadableSpan
from opentelemetry.context import Context
from typing import Optional

class FilteringProcessor(SpanProcessor):
    def __init__(self, wrapped_processor: SpanProcessor):
        self.wrapped = wrapped_processor
    
    def on_start(self, span, parent_context: Optional[Context] = None):
        # Pass through to wrapped processor
        if self.wrapped.on_start:
            self.wrapped.on_start(span, parent_context)
    
    def on_end(self, span: ReadableSpan):
        # Filter out spans based on criteria
        model = span.attributes.get("gen_ai.request.model")
        if model and "gpt-4" in model:
            # Only export GPT-4 spans
            self.wrapped.on_end(span)
        # Otherwise, drop the span
    
    def shutdown(self):
        return self.wrapped.shutdown()
    
    def force_flush(self, timeout_millis: int = 30000):
        return self.wrapped.force_flush(timeout_millis)

# Usage
default_processor = Traceloop.get_default_span_processor()
filtering_processor = FilteringProcessor(default_processor)

Traceloop.init(
    app_name="my_app",
    processor=filtering_processor
)
```

### Attribute Enrichment Processor

```python
from opentelemetry.sdk.trace import SpanProcessor
from opentelemetry.context import Context
from typing import Optional

class EnrichmentProcessor(SpanProcessor):
    def on_start(self, span, parent_context: Optional[Context] = None):
        # Add custom attributes to all spans
        span.set_attribute("custom.environment", "production")
        span.set_attribute("custom.version", "1.2.3")
        span.set_attribute("custom.team", "ml-platform")
    
    def on_end(self, span):
        pass  # No action needed
    
    def shutdown(self):
        return True
    
    def force_flush(self, timeout_millis: int = 30000):
        return True

# Combine with default processor
default_processor = Traceloop.get_default_span_processor()
enrichment_processor = EnrichmentProcessor()

Traceloop.init(
    app_name="my_app",
    processor=[enrichment_processor, default_processor]
)
```

### Cost Tracking with Span Postprocess Callback

```python
from opentelemetry.sdk.trace import ReadableSpan
from traceloop.sdk import Traceloop

class CostTracker:
    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
    
    def track_span(self, span: ReadableSpan):
        input_tokens = span.attributes.get("gen_ai.usage.input_tokens", 0)
        output_tokens = span.attributes.get("gen_ai.usage.output_tokens", 0)
        
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        
        model = span.attributes.get("gen_ai.request.model", "unknown")
        print(f"Span {span.name}: {model} used {input_tokens}+{output_tokens} tokens")
    
    def get_total_cost(self):
        # Example pricing (adjust for actual rates)
        input_cost = self.total_input_tokens * 0.00001
        output_cost = self.total_output_tokens * 0.00003
        return input_cost + output_cost

tracker = CostTracker()

Traceloop.init(
    app_name="my_app",
    span_postprocess_callback=tracker.track_span
)

# ... run your application ...

print(f"Total estimated cost: ${tracker.get_total_cost():.4f}")
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:402-432](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:208-249]()

---

## Best Practices

### Processor Ordering

When using multiple processors, order matters if processors depend on each other:

```python
# Correct: Enrichment before filtering
processors = [
    enrichment_processor,  # Adds attributes
    filtering_processor,   # Filters based on attributes
    export_processor       # Exports filtered spans
]
```

### Error Handling

Processors should not raise exceptions, as this can break the telemetry pipeline:

```python
class SafeProcessor(SpanProcessor):
    def on_end(self, span):
        try:
            # Your processing logic
            custom_processing(span)
        except Exception as e:
            # Log error but don't re-raise
            print(f"Error processing span: {e}")
```

### Performance Considerations

- Use `BatchSpanProcessor` for production (default behavior)
- Use `SimpleSpanProcessor` only for debugging or notebooks
- Avoid expensive operations in `on_start` as it blocks span creation
- Perform heavy processing in `on_end` or use async processors

### Flushing

When using custom processors, ensure proper cleanup:

```python
from traceloop.sdk import Traceloop

# Initialize with custom processors
Traceloop.init(app_name="my_app", processor=custom_processor)

# ... run your application ...

# Flush before exit to ensure all spans are exported
import atexit
def flush_telemetry():
    if hasattr(Traceloop, '_Traceloop__tracer_wrapper'):
        Traceloop._Traceloop__tracer_wrapper.flush()

atexit.register(flush_telemetry)
```

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:169-170](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:219-224]()

---

## Related OpenTelemetry Classes

The SDK uses standard OpenTelemetry classes that you can import and extend:

| Class | Import Path | Purpose |
|-------|-------------|---------|
| `SpanProcessor` | `opentelemetry.sdk.trace` | Base class for span processors |
| `ReadableSpan` | `opentelemetry.sdk.trace` | Immutable span interface for callbacks |
| `SpanExporter` | `opentelemetry.sdk.trace.export` | Base class for span exporters |
| `SimpleSpanProcessor` | `opentelemetry.sdk.trace.export` | Synchronous span processor |
| `BatchSpanProcessor` | `opentelemetry.sdk.trace.export` | Asynchronous batching processor |
| `Context` | `opentelemetry.context` | Execution context for propagation |

**Sources:** [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:15-28](), [packages/traceloop-sdk/traceloop/sdk/__init__.py:7-14]()

---

# Page: Context Propagation

# Context Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/config.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/config.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/span_utils.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/span_utils.py)
- [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py](packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/utils.py)
- [packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml](packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml)
- [packages/opentelemetry-instrumentation-langchain/tests/metrics/test_langchain_metrics.py](packages/opentelemetry-instrumentation-langchain/tests/metrics/test_langchain_metrics.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_chains.py](packages/opentelemetry-instrumentation-langchain/tests/test_chains.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_documents_chains.py](packages/opentelemetry-instrumentation-langchain/tests/test_documents_chains.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_generation_role_extraction.py](packages/opentelemetry-instrumentation-langchain/tests/test_generation_role_extraction.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py](packages/opentelemetry-instrumentation-langchain/tests/test_lcel.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_llms.py](packages/opentelemetry-instrumentation-langchain/tests/test_llms.py)
- [packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py](packages/opentelemetry-instrumentation-langchain/tests/test_structured_output.py)
- [packages/sample-app/data/sherlock/firstchapter.txt](packages/sample-app/data/sherlock/firstchapter.txt)
- [packages/sample-app/sample_app/prompt_registry_example_app.py](packages/sample-app/sample_app/prompt_registry_example_app.py)
- [packages/sample-app/sample_app/redis_rag_app.py](packages/sample-app/sample_app/redis_rag_app.py)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/tests/test_tasks.py](packages/traceloop-sdk/tests/test_tasks.py)
- [packages/traceloop-sdk/traceloop/sdk/__init__.py](packages/traceloop-sdk/traceloop/sdk/__init__.py)
- [packages/traceloop-sdk/traceloop/sdk/instruments.py](packages/traceloop-sdk/traceloop/sdk/instruments.py)
- [packages/traceloop-sdk/traceloop/sdk/prompts/client.py](packages/traceloop-sdk/traceloop/sdk/prompts/client.py)
- [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py](packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py)

</details>



## Purpose and Scope

This document explains how OpenLLMetry propagates trace context across different execution boundaries to maintain trace continuity. It covers context propagation within the application, across threads, to LLM provider APIs, and in asynchronous scenarios. For information about the overall tracing architecture, see [Architecture](#1.2). For details on thread-safe decorators, see [Decorators](#3.3).

## Overview

Context propagation ensures that spans created in different parts of your application are correctly linked together in a single distributed trace. OpenLLMetry implements context propagation at three levels:

1. **Application-level context**: Propagating trace state within a single process using OpenTelemetry's context API
2. **Thread-level context**: Maintaining trace continuity across thread boundaries
3. **Service-level context**: Propagating trace context to external LLM providers via HTTP headers

Without proper context propagation, spans would appear disconnected in your observability backend, making it impossible to understand the complete flow of a request.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:1-456](), [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:1-270]()

## Context Propagation Architecture

```mermaid
graph TB
    subgraph "Application Context"
        MainThread["Main Thread<br/>Span A"]
        WorkerThread1["Worker Thread 1<br/>Span B"]
        WorkerThread2["Worker Thread 2<br/>Span C"]
    end
    
    subgraph "OpenTelemetry Context"
        ContextAPI["context_api<br/>attach/detach/set_value"]
        RuntimeContext["_RUNTIME_CONTEXT<br/>Thread-local storage"]
        ThreadInstr["ThreadingInstrumentor<br/>Auto-propagation"]
    end
    
    subgraph "Context Variables"
        WorkflowName["workflow_name"]
        EntityPath["entity_path"]
        AssocProps["association_properties"]
        PromptContext["prompt_*"]
        SuppressKey["SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY"]
    end
    
    subgraph "LLM Provider"
        OpenAIAPI["OpenAI API"]
        AnthropicAPI["Anthropic API"]
        OtherProviders["Other Providers"]
    end
    
    MainThread -->|"attach(set_span_in_context(span))"| ContextAPI
    ContextAPI --> RuntimeContext
    ThreadInstr -->|"Auto-propagate context"| WorkerThread1
    ThreadInstr -->|"Auto-propagate context"| WorkerThread2
    
    ContextAPI -->|"set_value(key, value)"| WorkflowName
    ContextAPI -->|"set_value(key, value)"| EntityPath
    ContextAPI -->|"set_value(key, value)"| AssocProps
    ContextAPI -->|"set_value(key, value)"| PromptContext
    ContextAPI -->|"set_value(key, value)"| SuppressKey
    
    WorkerThread1 -->|"W3C Trace Context<br/>traceparent header"| OpenAIAPI
    WorkerThread2 -->|"W3C Trace Context<br/>traceparent header"| AnthropicAPI
    MainThread -->|"W3C Trace Context<br/>traceparent header"| OtherProviders
```

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:25-28](), [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:29-30]()

## Automatic Thread Context Propagation

OpenLLMetry automatically enables context propagation across threads using OpenTelemetry's `ThreadingInstrumentor`. This instrumentation is initialized during SDK setup and ensures that when you create new threads, the trace context is automatically propagated.

### Initialization

The `ThreadingInstrumentor` is enabled in the `TracerWrapper` constructor:

```python
# This makes sure otel context is propagated so we always want it
ThreadingInstrumentor().instrument()
```

This single line of code automatically instruments Python's `threading` module to propagate context to child threads.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:152-153]()

### Thread Pool Example

When using thread pools, you need to explicitly copy the context to ensure proper propagation:

```mermaid
sequenceDiagram
    participant App as Application
    participant MainCtx as Main Thread Context
    participant Executor as ThreadPoolExecutor
    participant WorkerCtx as Worker Thread Context
    participant Index as Pinecone Index
    
    App->>MainCtx: Create workflow span
    App->>Executor: submit(task)
    Note over App,Executor: Context NOT automatically copied<br/>for executor.submit()
    
    App->>MainCtx: contextvars.copy_context()
    MainCtx-->>App: ctx
    App->>Executor: submit(ctx.run, partial(task))
    Note over App,Executor: Context explicitly copied
    
    Executor->>WorkerCtx: Execute in worker
    WorkerCtx->>WorkerCtx: Restore parent context
    WorkerCtx->>Index: query(vector)
    Note over WorkerCtx,Index: Span correctly parented
```

Example from the sample application:

```python
with ThreadPoolExecutor(max_workers=3) as executor:
    for _ in range(3):
        # Copy context explicitly for thread pool executors
        ctx = contextvars.copy_context()
        executor.submit(
            ctx.run,
            functools.partial(index.query, [1.0, 2.0, 3.0], top_k=10),
        )
```

**Important**: While `ThreadingInstrumentor` handles context propagation for standard `threading.Thread` creation, when using `ThreadPoolExecutor.submit()`, you must manually copy the context using `contextvars.copy_context()` to ensure trace continuity.

Sources: [packages/sample-app/sample_app/thread_pool_example.py:1-38](), [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:152-153]()

## Trace Context Propagation to LLM Providers

OpenLLMetry propagates trace context to LLM providers using the W3C Trace Context standard. This allows LLM providers that support distributed tracing to link their internal operations to your application traces.

### Mechanism

The LangChain instrumentation implements context propagation through the `_OpenAITracingWrapper` class:

```mermaid
graph LR
    subgraph "LangChain Chain Execution"
        Chain["LangChain Chain"]
        RunManager["run_manager<br/>(contains run_id)"]
    end
    
    subgraph "OpenLLMetry Instrumentation"
        CallbackHandler["TraceloopCallbackHandler"]
        SpanHolder["SpanHolder<br/>(span + context)"]
        Wrapper["_OpenAITracingWrapper"]
    end
    
    subgraph "Context Injection"
        Propagator["TraceContextTextMapPropagator"]
        ExtraHeaders["extra_headers dict"]
    end
    
    subgraph "LLM Provider"
        OpenAI["OpenAI API"]
        HTTPRequest["HTTP Request<br/>with traceparent header"]
    end
    
    Chain -->|"invoke()"| RunManager
    RunManager -->|"run_id"| CallbackHandler
    CallbackHandler -->|"store span"| SpanHolder
    
    Wrapper -->|"get run_id"| RunManager
    Wrapper -->|"lookup span"| SpanHolder
    SpanHolder -->|"span"| Propagator
    Propagator -->|"inject(extra_headers, context)"| ExtraHeaders
    ExtraHeaders -->|"traceparent: 00-trace_id-span_id-01"| HTTPRequest
    HTTPRequest --> OpenAI
```

The wrapper intercepts LangChain's LLM calls and injects trace headers:

| Component | Purpose | Location |
|-----------|---------|----------|
| `_OpenAITracingWrapper.__call__` | Wraps LLM methods to inject headers | [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:231-269]() |
| `TraceContextTextMapPropagator` | Converts span context to W3C format | [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:250]() |
| `extra_headers` | Carries trace context in HTTP headers | [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:248-251]() |

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:224-269]()

### W3C Trace Context Format

The trace context is injected as a `traceparent` HTTP header:

```
traceparent: 00-<trace_id>-<parent_span_id>-<trace_flags>
```

Example from an actual HTTP request:

```
traceparent: 00-d77972e6e3b0d96f4a65edea48fc5e34-92f98f134382afae-01
```

Where:
- `00`: Version
- `d77972e6e3b0d96f4a65edea48fc5e34`: Trace ID (128-bit)
- `92f98f134382afae`: Parent span ID (64-bit)
- `01`: Trace flags (sampled)

Sources: [packages/opentelemetry-instrumentation-langchain/tests/metrics/cassettes/test_langchain_metrics/test_llm_chain_metrics_with_none_llm_output.yaml:19-20]()

### Disabling Context Propagation

You can disable trace context propagation to LLM providers when initializing the LangChain instrumentor:

```python
from opentelemetry.instrumentation.langchain import LangchainInstrumentor

LangchainInstrumentor(
    disable_trace_context_propagation=True
).instrument()
```

When disabled, the instrumentor will not inject trace headers into LLM requests. This might be useful if you don't want to share trace context with external providers or if the provider doesn't support W3C Trace Context.

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:32-100]()

## Context Variables and State Management

OpenLLMetry uses the OpenTelemetry context API to store and propagate application-specific state across span boundaries. These context variables are automatically attached to spans when they are created.

### Core Context Variables

```mermaid
graph TD
    subgraph "Context Storage"
        ContextAPI["context_api.set_value(key, value)"]
    end
    
    subgraph "Workflow Context"
        WorkflowName["workflow_name<br/>Top-level operation name"]
        EntityPath["entity_path<br/>Hierarchical task path"]
        AgentName["agent_name<br/>Agent identifier"]
    end
    
    subgraph "Metadata Context"
        AssocProps["association_properties<br/>User-defined metadata"]
        OverrideContent["override_enable_content_tracing<br/>Content filtering override"]
    end
    
    subgraph "Prompt Context"
        ManagedPrompt["managed_prompt<br/>Boolean flag"]
        PromptKey["prompt_key<br/>Registry key"]
        PromptVersion["prompt_version<br/>Version number"]
        PromptVersionName["prompt_version_name<br/>Named version"]
        PromptVersionHash["prompt_version_hash<br/>Content hash"]
        PromptVars["prompt_template_variables<br/>Template substitutions"]
    end
    
    subgraph "Instrumentation Control"
        SuppressKey["SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY<br/>Prevent double instrumentation"]
    end
    
    ContextAPI --> WorkflowName
    ContextAPI --> EntityPath
    ContextAPI --> AgentName
    ContextAPI --> AssocProps
    ContextAPI --> OverrideContent
    ContextAPI --> ManagedPrompt
    ContextAPI --> PromptKey
    ContextAPI --> PromptVersion
    ContextAPI --> PromptVersionName
    ContextAPI --> PromptVersionHash
    ContextAPI --> PromptVars
    ContextAPI --> SuppressKey
```

### Setting Context Variables

Context variables are set using `context_api.attach(context_api.set_value(key, value))`:

| Function | Context Variable | Purpose |
|----------|------------------|---------|
| `set_workflow_name()` | `workflow_name` | Identify top-level workflow |
| `set_agent_name()` | `agent_name` | Identify agent in multi-agent systems |
| `set_entity_path()` | `entity_path` | Track hierarchical task execution path |
| `set_association_properties()` | `association_properties` | Attach user metadata to traces |
| `set_managed_prompt_tracing_context()` | `managed_prompt`, `prompt_key`, etc. | Track prompt registry usage |

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:230-288]()

### Context Variable Lifecycle

Context variables are retrieved when creating spans and attached as span attributes:

```python
workflow_name = get_value("workflow_name")
if workflow_name is not None:
    span.set_attribute(SpanAttributes.TRACELOOP_WORKFLOW_NAME, str(workflow_name))
```

This happens in the `default_span_processor_on_start()` function, which is called automatically when each span starts.

Sources: [packages/traceloop-sdk/traceloop/sdk/tracing/tracing.py:336-400]()

## Safe Context Handling in Async Scenarios

Context attachment and detachment can fail in complex async/concurrent scenarios. OpenLLMetry implements safe context handling to prevent application crashes.

### Safe Context Attachment

```mermaid
graph TD
    A["_safe_attach_context(span)"] --> B{"Try attach"}
    B -->|"Success"| C["Return token"]
    B -->|"Exception"| D["Return None"]
    C --> E["Store token for later detachment"]
    D --> F["No cleanup needed"]
```

The `_safe_attach_context()` method wraps context attachment in a try-except block:

```python
def _safe_attach_context(self, span: Span):
    """
    Safely attach span to context, handling potential failures in async scenarios.
    
    Returns the context token for later detachment, or None if attachment fails.
    """
    try:
        return context_api.attach(set_span_in_context(span))
    except Exception:
        # Context attachment can fail in some edge cases, particularly in
        # complex async scenarios or when context is corrupted.
        # Return None to indicate no token needs to be detached later.
        return None
```

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:195-207]()

### Safe Context Detachment

Context detachment is even more critical because failures can occur in legitimate scenarios:

```mermaid
graph TD
    A["_safe_detach_context(token)"] --> B{"Token is None?"}
    B -->|"Yes"| C["Return immediately"]
    B -->|"No"| D{"Try detach via _RUNTIME_CONTEXT"}
    D -->|"Success"| E["Context detached"]
    D -->|"ValueError/RuntimeError/etc"| F["Silently ignore<br/>Expected in async scenarios"]
```

The implementation uses OpenTelemetry's runtime context directly to avoid error logging:

```python
def _safe_detach_context(self, token):
    """
    Safely detach context token without causing application crashes.
    
    This method implements a fail-safe approach to context detachment that handles
    all known edge cases in async/concurrent scenarios where context tokens may
    become invalid or be detached in different execution contexts.
    
    We use the runtime context directly to avoid logging errors from context_api.detach()
    """
    if not token:
        return
    
    try:
        # Use the runtime context directly to avoid error logging from context_api.detach()
        from opentelemetry.context import _RUNTIME_CONTEXT
        
        _RUNTIME_CONTEXT.detach(token)
    except Exception:
        # Context detach can fail in async scenarios when tokens are created in different contexts
        # This includes ValueError, RuntimeError, and other context-related exceptions
        # This is expected behavior and doesn't affect the correct span hierarchy
        #
        # Common scenarios where this happens:
        # 1. Token created in one async task/thread, detached in another
        # 2. Context was already detached by another process
        # 3. Token became invalid due to context switching
        # 4. Race conditions in highly concurrent scenarios
        #
        # This is safe to ignore as the span itself was properly ended
        # and the tracing data is correctly captured.
        pass
```

**Key Points**:
- Context detachment failures are **expected** in async scenarios
- The span data is still correctly captured even if detachment fails
- The code silently ignores detachment failures to prevent application crashes
- Common failure scenarios include token/context mismatches across async boundaries

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:209-240]()

## Association Properties Context Propagation

Association properties are user-defined metadata attached to traces. They use a special context propagation pattern that sanitizes values before storage.

### Sanitization Process

```mermaid
graph LR
    A["User calls<br/>set_association_properties(dict)"] --> B["_sanitize_metadata_value()"]
    B --> C{"Value type?"}
    C -->|"None/bool/str/int/float"| D["Return as-is"]
    C -->|"list/tuple"| E["Recursively sanitize elements"]
    C -->|"Other types"| F["Convert to string"]
    D --> G["context_api.attach()"]
    E --> G
    F --> G
    G --> H["Store in context"]
```

Association properties must be OpenTelemetry-compatible (scalars, strings, or lists). The sanitization function ensures this:

```python
def _sanitize_metadata_value(value: Any) -> Any:
    """Convert metadata values to OpenTelemetry-compatible types."""
    if value is None:
        return None
    if isinstance(value, (bool, str, bytes, int, float)):
        return value
    if isinstance(value, (list, tuple)):
        return [str(_sanitize_metadata_value(v)) for v in value]
    # Convert other types to strings
    return str(value)
```

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:93-102]()

### Merging with Existing Properties

When setting association properties in LangChain instrumentation, new properties are merged with existing ones:

```python
current_association_properties = (
    context_api.get_value("association_properties") or {}
)
# Sanitize metadata values to ensure they're compatible with OpenTelemetry
sanitized_metadata = {
    k: _sanitize_metadata_value(v)
    for k, v in metadata.items()
    if v is not None
}
try:
    context_api.attach(
        context_api.set_value(
            "association_properties",
            {**current_association_properties, **sanitized_metadata},
        )
    )
except Exception:
    # If setting association properties fails, continue without them
    # This doesn't affect the core span functionality
    pass
```

This merge strategy ensures that metadata from different sources (e.g., LangChain metadata, user-defined properties) are all captured.

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:253-273]()

## Suppressing Instrumentation

To prevent double instrumentation when multiple instrumentations are active, OpenLLMetry uses a context variable to suppress downstream instrumentation.

### Suppression Pattern

```mermaid
sequenceDiagram
    participant App as Application
    participant LC as LangChain
    participant LCInstr as LangChain Instrumentor
    participant OpenAI as OpenAI Client
    participant OAInstr as OpenAI Instrumentor
    
    App->>LC: chain.invoke()
    LC->>LCInstr: on_chat_model_start()
    LCInstr->>LCInstr: Create LLM span
    LCInstr->>LCInstr: Set SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY = True
    Note over LCInstr: Prevent OpenAI instrumentor<br/>from creating duplicate span
    
    LC->>OpenAI: openai.chat.completions.create()
    OpenAI->>OAInstr: Check if suppressed
    OAInstr->>OAInstr: SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY = True
    OAInstr->>OAInstr: Skip instrumentation
    OpenAI-->>LC: Response
    
    LCInstr->>LCInstr: on_llm_end()
    LCInstr->>LCInstr: Reset SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY = False
```

The suppression key is checked at the start of instrumentation:

```python
if context_api.get_value(_SUPPRESS_INSTRUMENTATION_KEY):
    return

# Also check LLM-specific suppression key
if context_api.get_value(SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY):
    return
```

And set when creating LLM spans:

```python
# we already have an LLM span by this point,
# so skip any downstream instrumentation from here
try:
    token = context_api.attach(
        context_api.set_value(SUPPRESS_LANGUAGE_MODEL_INSTRUMENTATION_KEY, True)
    )
except Exception:
    # If context setting fails, continue without suppression token
    token = None
```

Sources: [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:365-371](), [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/__init__.py:258-267]()

## Best Practices

### Do's

1. **Use the built-in context propagation**: Let `ThreadingInstrumentor` handle thread context automatically for standard thread creation
2. **Explicitly copy context for thread pools**: Use `contextvars.copy_context()` when using `ThreadPoolExecutor`
3. **Sanitize metadata**: Ensure association properties contain only OpenTelemetry-compatible types
4. **Check suppression keys**: When implementing custom instrumentation, respect suppression context variables

### Don'ts

1. **Don't detach context manually in async code**: Let the safe detachment methods handle it
2. **Don't assume context attachment succeeds**: Always check return values and handle None tokens
3. **Don't store complex objects in context**: Context variables should be simple types (strings, numbers, bools)
4. **Don't propagate context to providers without user consent**: Use `disable_trace_context_propagation=True` if needed

### Thread Pool Pattern

```python
from concurrent.futures import ThreadPoolExecutor
import contextvars
import functools

with ThreadPoolExecutor(max_workers=3) as executor:
    ctx = contextvars.copy_context()
    future = executor.submit(
        ctx.run,
        functools.partial(my_traced_function, arg1, arg2)
    )
```

### Async Context Pattern

```python
# Let the instrumentation handle context safely
# Don't manually attach/detach in async code
async def my_async_function():
    # Spans are automatically contextualized
    with tracer.start_as_current_span("my-span"):
        await some_async_operation()
```

Sources: [packages/sample-app/sample_app/thread_pool_example.py:13-21](), [packages/opentelemetry-instrumentation-langchain/opentelemetry/instrumentation/langchain/callback_handler.py:195-240]()

---

# Page: Semantic Conventions

# Semantic Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/completion_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/image_gen_wrappers.py)
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py](packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_azure/test_prompt_content_filtering.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_chat/test_chat_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml](packages/opentelemetry-instrumentation-openai/tests/traces/cassettes/test_responses/test_responses_reasoning.yaml)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_azure.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_chat.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_completions.py)
- [packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py](packages/opentelemetry-instrumentation-openai/tests/traces/test_embeddings.py)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document describes the semantic conventions used throughout the OpenLLMetry instrumentation packages to ensure consistent, standardized telemetry data across all 40+ instrumentation packages. Semantic conventions define the attribute names, values, and structures that instrumentations use when recording spans, metrics, and events.

For information about how to configure privacy controls around what data is captured, see [Privacy Controls](#7.1). For information about the metrics system, see [Metrics and Events](#3.6).

## Purpose and Scope

Semantic conventions provide a standardized vocabulary for describing AI/LLM operations, ensuring that telemetry data is consistent and queryable across different providers, frameworks, and backends. OpenLLMetry leverages three layers of semantic conventions:

1. **General OpenTelemetry Conventions** - Standard attributes for HTTP, server, and error information
2. **AI-Specific Conventions** - Standardized attributes for generative AI operations from the `opentelemetry-semantic-conventions-ai` package (v0.4.13)
3. **Traceloop Extensions** - Additional conventions for workflow organization and prompt management

All instrumentation packages depend on these conventions to maintain consistency across the ecosystem, allowing users to write queries and dashboards that work regardless of which LLM provider or framework they use.

**Sources:** [packages/traceloop-sdk/pyproject.toml:28-38](), [packages/opentelemetry-instrumentation-openai/pyproject.toml:25-30](), [CHANGELOG.md:97-98]()

## Semantic Convention Dependency Structure

```mermaid
graph TB
    subgraph "Instrumentation Packages"
        OpenAI["opentelemetry-instrumentation-openai"]
        Anthropic["opentelemetry-instrumentation-anthropic"]
        LangChain["opentelemetry-instrumentation-langchain"]
        OtherInst["... 37 other packages"]
    end
    
    subgraph "Core Dependencies"
        OTelAPI["opentelemetry-api<br/>^1.38.0"]
        OTelSemConv["opentelemetry-semantic-conventions<br/>>= 0.59b0"]
        AISemConv["opentelemetry-semantic-conventions-ai<br/>^0.4.13"]
    end
    
    subgraph "Semantic Convention Sources"
        GenAI["gen_ai_attributes<br/>GenAIAttributes"]
        OpenAIAttr["openai_attributes<br/>OpenAIAttributes"]
        SpanAttr["SpanAttributes<br/>from semconv_ai"]
        ErrorAttr["error_attributes<br/>ERROR_TYPE"]
    end
    
    OpenAI --> OTelAPI
    OpenAI --> OTelSemConv
    OpenAI --> AISemConv
    
    Anthropic --> OTelAPI
    Anthropic --> OTelSemConv
    Anthropic --> AISemConv
    
    LangChain --> OTelAPI
    LangChain --> OTelSemConv
    LangChain --> AISemConv
    
    OtherInst --> OTelAPI
    OtherInst --> OTelSemConv
    OtherInst --> AISemConv
    
    OTelSemConv --> ErrorAttr
    AISemConv --> GenAI
    AISemConv --> OpenAIAttr
    AISemConv --> SpanAttr
```

**Diagram:** Semantic Convention Dependency Structure - Shows how instrumentation packages depend on standardized semantic convention modules

**Sources:** [packages/opentelemetry-instrumentation-openai/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-langchain/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-anthropic/pyproject.toml:25-30]()

## Core Semantic Convention Namespaces

The instrumentation uses several imported modules to access semantic convention constants:

```mermaid
graph LR
    subgraph "Import Statements"
        Import1["from opentelemetry.semconv._incubating.attributes<br/>import gen_ai_attributes as GenAIAttributes"]
        Import2["from opentelemetry.semconv._incubating.attributes<br/>import openai_attributes as OpenAIAttributes"]
        Import3["from opentelemetry.semconv_ai<br/>import SpanAttributes"]
        Import4["from opentelemetry.semconv.attributes.error_attributes<br/>import ERROR_TYPE"]
    end
    
    subgraph "Usage in Code"
        GenAIUsage["GenAIAttributes.GEN_AI_SYSTEM<br/>GenAIAttributes.GEN_AI_REQUEST_MODEL<br/>GenAIAttributes.GEN_AI_USAGE_INPUT_TOKENS<br/>GenAIAttributes.GEN_AI_PROMPT<br/>GenAIAttributes.GEN_AI_COMPLETION"]
        
        SpanUsage["SpanAttributes.LLM_REQUEST_TYPE<br/>SpanAttributes.LLM_OPENAI_API_BASE<br/>SpanAttributes.LLM_USAGE_TOTAL_TOKENS<br/>SpanAttributes.LLM_IS_STREAMING"]
        
        OpenAIUsage["OpenAIAttributes.OPENAI_REQUEST_SERVICE_TIER<br/>OpenAIAttributes.OPENAI_RESPONSE_SERVICE_TIER"]
        
        ErrorUsage["ERROR_TYPE"]
    end
    
    Import1 --> GenAIUsage
    Import2 --> OpenAIUsage
    Import3 --> SpanUsage
    Import4 --> ErrorUsage
```

**Diagram:** Core Semantic Convention Namespaces - Shows the imported modules and their commonly used attributes

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:44-52](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:13-17]()

## Standard OpenTelemetry Conventions

### General Attributes

All instrumentation packages use standard OpenTelemetry semantic conventions for common attributes:

| Attribute Pattern | Purpose | Example Value |
|------------------|---------|---------------|
| `error.type` | Exception class name | `"OpenAIError"` |
| `http.method` | HTTP method used | `"POST"` |
| `http.status_code` | HTTP response status | `200` |
| `server.address` | Server base URL | `"https://api.openai.com/v1/"` |

These attributes are set via the `ERROR_TYPE` constant and standard HTTP instrumentation.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:113](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/embeddings_wrappers.py:96]()

## AI-Specific Semantic Conventions

The `opentelemetry-semantic-conventions-ai` package (v0.4.13) provides standardized attributes for generative AI operations. These conventions align with the OpenTelemetry community's evolving standards for LLM observability.

### System and Model Attributes

```mermaid
graph TB
    subgraph "Request Attributes"
        ReqModel["gen_ai.request.model<br/>Model requested by user"]
        ReqMaxTokens["gen_ai.request.max_tokens<br/>Maximum tokens to generate"]
        ReqTemp["gen_ai.request.temperature<br/>Sampling temperature"]
        ReqTopP["gen_ai.request.top_p<br/>Nucleus sampling parameter"]
        System["gen_ai.system<br/>Provider/vendor name"]
    end
    
    subgraph "Response Attributes"
        RespModel["gen_ai.response.model<br/>Actual model used"]
        RespID["gen_ai.response.id<br/>Unique response identifier"]
    end
    
    subgraph "Usage Attributes"
        InputTokens["gen_ai.usage.input_tokens<br/>Prompt tokens consumed"]
        OutputTokens["gen_ai.usage.output_tokens<br/>Completion tokens generated"]
        TotalTokens["llm.usage.total_tokens<br/>Total tokens used"]
        CacheTokens["llm.usage.cache_read_input_tokens<br/>Tokens read from cache"]
        ReasoningTokens["llm.usage.reasoning_tokens<br/>Reasoning step tokens"]
    end
    
    System --> ReqModel
    System --> RespModel
    ReqModel --> InputTokens
    RespModel --> OutputTokens
```

**Diagram:** System and Model Attributes - Core attributes describing the AI system, model, and token usage

The `gen_ai.system` attribute is determined by analyzing the base URL and set to values like `"openai"`, `"Azure"`, `"AWS"`, `"Google"`, or `"OpenRouter"`.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:105-147](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:293-307]()

### Prompt and Completion Attributes

Prompts and completions use indexed attribute patterns to support multiple messages:

| Attribute Pattern | Description | Example |
|------------------|-------------|---------|
| `gen_ai.prompt.{N}.role` | Role of message N | `"user"`, `"assistant"`, `"system"` |
| `gen_ai.prompt.{N}.content` | Content of prompt message N | `"Tell me a joke"` |
| `gen_ai.prompt.{N}.tool_call_id` | Tool call identifier for tool messages | `"call_abc123"` |
| `gen_ai.completion.{N}.role` | Role of completion message N | `"assistant"` |
| `gen_ai.completion.{N}.content` | Content of completion message N | `"Here's a joke..."` |
| `gen_ai.completion.{N}.finish_reason` | Why generation stopped | `"stop"`, `"length"`, `"tool_calls"` |
| `gen_ai.completion.{N}.refusal` | Refusal message if model refused | `"I cannot help with that"` |

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:442-491](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:494-560]()

### Tool Call Attributes

Tool calls (function calling) use a nested indexing pattern:

```
gen_ai.prompt.{N}.tool_calls.{M}.id = "call_abc123"
gen_ai.prompt.{N}.tool_calls.{M}.name = "get_weather"
gen_ai.prompt.{N}.tool_calls.{M}.arguments = '{"location": "San Francisco"}'

gen_ai.completion.{N}.tool_calls.{M}.id = "call_def456"
gen_ai.completion.{N}.tool_calls.{M}.name = "search_database"
gen_ai.completion.{N}.tool_calls.{M}.arguments = '{"query": "recent orders"}'
```

Where `{N}` is the message index and `{M}` is the tool call index within that message.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:470-491](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:542-560]()

### Reasoning Attributes (OpenAI o1/o3 Models)

For reasoning-capable models, additional attributes capture reasoning-specific data:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `llm.request.reasoning_effort` | Requested reasoning effort level | `"low"`, `"medium"`, `"high"` |
| `llm.usage.reasoning_tokens` | Tokens used in reasoning steps | `192` |

These attributes were added in v0.46.0 to support OpenAI's reasoning models.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:291-297](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:346-350](), [CHANGELOG.md:176-177]()

### Token Type Metrics

For metrics, tokens are tagged with a `gen_ai.token.type` dimension:

```python
def _token_type(token_type: str):
    if token_type == "prompt_tokens":
        return "input"
    elif token_type == "completion_tokens":
        return "output"
    return None
```

This allows filtering and aggregating metrics by input vs output tokens.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:364-370](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:408-412]()

## Provider-Specific Conventions

### OpenAI-Specific Attributes

The `OpenAIAttributes` namespace provides OpenAI-specific semantic conventions:

| Attribute | Description |
|-----------|-------------|
| `llm.openai.api_base` | OpenAI API base URL |
| `llm.openai.api_version` | API version (Azure only) |
| `llm.openai.response.system_fingerprint` | System configuration fingerprint |
| `openai.request.service_tier` | Requested service tier (`"default"`, `"auto"`) |
| `openai.response.service_tier` | Actual service tier used |

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:41-71](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:146-147](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:217-221]()

### Azure Content Filtering

Azure OpenAI adds content filtering attributes:

```
gen_ai.prompt.prompt_filter_results = '{"hate": {"filtered": false, "severity": "safe"}, ...}'
gen_ai.completion.{N}.content_filter_results = '{"violence": {"filtered": true, "severity": "high"}, ...}'
gen_ai.prompt.prompt_error = '{"error": {...}, "innererror": {"code": "ResponsibleAIPolicyViolation", ...}}'
```

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:250-256](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:505-515]()

## Traceloop-Specific Extensions

OpenLLMetry adds custom attributes in the `traceloop.*` namespace for workflow organization and prompt management:

### Workflow and Entity Attributes

```mermaid
graph TB
    subgraph "Workflow Organization"
        Workflow["traceloop.workflow.name<br/>Top-level workflow name"]
        Entity["traceloop.entity.name<br/>Entity/component name"]
        EntityPath["traceloop.entity.path<br/>Hierarchical path"]
    end
    
    subgraph "Association Properties"
        AssocProp["traceloop.association.properties.*<br/>Custom metadata"]
        UserID["traceloop.association.properties.user_id"]
        SessionID["traceloop.association.properties.session_id"]
        Custom["traceloop.association.properties.custom_key"]
    end
    
    subgraph "Prompt Management"
        PromptKey["traceloop.prompt.key<br/>Prompt template identifier"]
        PromptVersion["traceloop.prompt.version<br/>Template version"]
    end
    
    Workflow --> Entity
    Entity --> EntityPath
    Workflow --> AssocProp
    AssocProp --> UserID
    AssocProp --> SessionID
    AssocProp --> Custom
```

**Diagram:** Traceloop Extension Attributes - Custom attributes for workflow organization and metadata

These attributes are set through the SDK decorators and context functions, not by the instrumentation packages themselves. See [Decorators](#3.3) and [Association Properties](#3.4) for usage details.

**Sources:** Context from high-level diagrams

## Attribute Setting Patterns

### The `_set_span_attribute` Helper

All attribute setting goes through a helper function that handles null/empty values and OpenAI's `NOT_GIVEN` sentinel:

```python
def _set_span_attribute(span, name, value):
    if value is None or value == "":
        return
    
    if hasattr(openai, "NOT_GIVEN") and value == openai.NOT_GIVEN:
        return
    
    span.set_attribute(name, value)
```

This prevents setting attributes with no meaningful value and handles OpenAI SDK's special sentinel values.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:31-38]()

### Request vs Response Attributes

```mermaid
graph LR
    subgraph "Request Phase"
        SetReqAttr["_set_request_attributes"]
        SetClientAttr["_set_client_attributes"]
        SetPrompts["_set_prompts"]
        SetTools["set_tools_attributes"]
    end
    
    subgraph "Response Phase"
        SetRespAttr["_set_response_attributes"]
        SetCompletions["_set_completions"]
        SetUsage["Set usage attributes"]
    end
    
    subgraph "Span Lifecycle"
        Start["span.start"]
        Request["Execute LLM call"]
        Response["Receive response"]
        End["span.end"]
    end
    
    Start --> SetReqAttr
    Start --> SetClientAttr
    Start --> SetPrompts
    Start --> SetTools
    
    SetReqAttr --> Request
    SetClientAttr --> Request
    SetPrompts --> Request
    SetTools --> Request
    
    Request --> Response
    Response --> SetRespAttr
    Response --> SetCompletions
    Response --> SetUsage
    
    SetRespAttr --> End
    SetCompletions --> End
    SetUsage --> End
```

**Diagram:** Attribute Setting Lifecycle - Shows when different attributes are set during span lifecycle

Request attributes are set immediately when the span starts, before the LLM call. Response attributes are set after the response is received, before the span ends.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:268-289](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:300-360]()

## Events vs Legacy Attributes

OpenLLMetry supports two modes for recording prompt/completion content:

### Legacy Attributes Mode

When `Config.use_legacy_attributes = True` (default for backward compatibility):
- Prompts recorded as: `gen_ai.prompt.{N}.role`, `gen_ai.prompt.{N}.content`
- Completions recorded as: `gen_ai.completion.{N}.role`, `gen_ai.completion.{N}.content`
- All data stored as span attributes

### Event-Based Mode

When `Config.use_legacy_attributes = False` and an event logger is configured:
- Messages emitted as log records with event names: `gen_ai.user.message`, `gen_ai.assistant.message`, `gen_ai.tool.message`, `gen_ai.system.message`
- Choices emitted as log records with event name: `gen_ai.choice`
- Reduces span attribute count
- Better for high-cardinality data

```mermaid
graph TB
    subgraph "Configuration Check"
        ShouldEmit["should_emit_events()<br/>Checks use_legacy_attributes<br/>and event_logger"]
    end
    
    subgraph "Legacy Path"
        SetPrompts["_set_prompts(span, messages)<br/>Sets gen_ai.prompt.* attributes"]
        SetCompletions["_set_completions(span, choices)<br/>Sets gen_ai.completion.* attributes"]
    end
    
    subgraph "Event Path"
        EmitMessage["emit_event(MessageEvent)<br/>Emits gen_ai.*.message events"]
        EmitChoice["emit_event(ChoiceEvent)<br/>Emits gen_ai.choice events"]
    end
    
    ShouldEmit -->|False| SetPrompts
    ShouldEmit -->|False| SetCompletions
    ShouldEmit -->|True| EmitMessage
    ShouldEmit -->|True| EmitChoice
```

**Diagram:** Events vs Legacy Attributes - Shows the two modes for recording content data

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:183-190](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:271-289](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:352-358]()

## Metric Attributes

Metrics use a subset of semantic conventions as dimensions:

```python
def metric_shared_attributes(
    response_model: str, 
    operation: str, 
    server_address: str, 
    is_streaming: bool = False
):
    attributes = Config.get_common_metrics_attributes()
    vendor = _get_vendor_from_url(server_address)
    
    return {
        **attributes,
        "gen_ai.system": vendor,
        "gen_ai.response.model": response_model,
        "gen_ai.operation.name": operation,
        "server.address": server_address,
        "stream": is_streaming,
    }
```

These shared attributes ensure consistent metric dimensions across all operations. Additional attributes like `gen_ai.token.type` and `llm.response.finish_reason` are added for specific metrics.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:373-386](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:372-391]()

## Querying Telemetry Data

The standardized semantic conventions enable powerful queries across heterogeneous AI stacks:

### Example Query Patterns

| Query Goal | Attribute Filter | Example |
|------------|-----------------|---------|
| Find all GPT-4 calls | `gen_ai.request.model = "gpt-4"` or `gen_ai.response.model = "gpt-4"` | Analyze GPT-4 usage patterns |
| Calculate token costs | `sum(gen_ai.usage.output_tokens)` by `gen_ai.system`, `gen_ai.response.model` | Cost attribution by provider |
| Trace workflows | `traceloop.workflow.name = "customer_support"` | Debug specific workflow |
| Find slow responses | `span.duration > 5s` where `gen_ai.system = "openai"` | Performance troubleshooting |
| Analyze finish reasons | `count(*) by llm.response.finish_reason` | Understand why generations stopped |
| Cache effectiveness | `llm.usage.cache_read_input_tokens / gen_ai.usage.input_tokens` | Measure cache hit rate |
| Reasoning model usage | `llm.usage.reasoning_tokens > 0` | Find reasoning model invocations |

### Cross-Provider Queries

Because all providers use the same semantic conventions, queries work across providers:

```sql
-- Total tokens by provider (works for OpenAI, Anthropic, Bedrock, etc.)
SELECT 
    gen_ai.system,
    gen_ai.response.model,
    SUM(gen_ai.usage.input_tokens) as input_tokens,
    SUM(gen_ai.usage.output_tokens) as output_tokens
FROM spans
WHERE gen_ai.system IS NOT NULL
GROUP BY gen_ai.system, gen_ai.response.model
```

This cross-provider compatibility is the primary value of standardized semantic conventions.

**Sources:** Context from high-level diagrams

## Structured Output Schema

For structured output requests (JSON schema, Pydantic models), the schema is captured:

```
llm.request.structured_output_schema = '{"type": "object", "properties": {...}}'
```

This attribute records the schema used for structured generation, whether provided as a JSON schema, Pydantic model, or type adapter.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:148-190](), [CHANGELOG.md:330]()

## Privacy and Content Control

The semantic conventions respect privacy configuration:

- When `TRACELOOP_TRACE_CONTENT=false`, prompt and completion content attributes are not set
- The `should_send_prompts()` function checks this configuration
- Basic attributes (model, tokens, finish_reason) are always set regardless of privacy settings

See [Privacy Controls](#7.1) for complete details on controlling what data is captured.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/utils.py:177-180](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/chat_wrappers.py:282-287]()

## Vendor Detection

The `gen_ai.system` attribute is automatically determined from the base URL:

```python
def _get_vendor_from_url(base_url):
    if not base_url:
        return "openai"
    
    if "openai.azure.com" in base_url:
        return "Azure"
    elif "amazonaws.com" in base_url or "bedrock" in base_url:
        return "AWS"
    elif "googleapis.com" in base_url or "vertex" in base_url:
        return "Google"
    elif "openrouter.ai" in base_url:
        return "OpenRouter"
    
    return "openai"
```

This allows automatic provider detection without explicit configuration.

**Sources:** [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:293-307]()

## Summary

OpenLLMetry's semantic conventions provide:

1. **Standardization** - Consistent attribute names across all 40+ instrumentation packages
2. **Interoperability** - Compatible with OpenTelemetry ecosystem and 24+ observability backends
3. **Queryability** - Enables powerful cross-provider analytics and dashboards
4. **Extensibility** - Traceloop-specific extensions for workflow organization
5. **Evolution** - Supports both legacy attributes and modern event-based approaches

The three-layer approach (general OTel → AI-specific → Traceloop extensions) ensures compatibility while enabling advanced features. All instrumentation packages use the same conventions via shared dependencies on `opentelemetry-semantic-conventions` (≥0.59b0) and `opentelemetry-semantic-conventions-ai` (^0.4.13).

**Sources:** [packages/traceloop-sdk/pyproject.toml:28-38](), [CHANGELOG.md:97-98](), [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/shared/__init__.py:1-400]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/poetry.lock](packages/opentelemetry-instrumentation-anthropic/poetry.lock)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-chromadb/poetry.lock](packages/opentelemetry-instrumentation-chromadb/poetry.lock)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-cohere/poetry.lock](packages/opentelemetry-instrumentation-cohere/poetry.lock)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-haystack/poetry.lock](packages/opentelemetry-instrumentation-haystack/poetry.lock)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/poetry.lock](packages/opentelemetry-instrumentation-langchain/poetry.lock)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-llamaindex/poetry.lock](packages/opentelemetry-instrumentation-llamaindex/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/poetry.lock](packages/opentelemetry-instrumentation-openai/poetry.lock)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/poetry.lock](packages/opentelemetry-instrumentation-pinecone/poetry.lock)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/poetry.lock](packages/opentelemetry-instrumentation-weaviate/poetry.lock)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/sample-app/poetry.lock](packages/sample-app/poetry.lock)
- [packages/sample-app/pyproject.toml](packages/sample-app/pyproject.toml)
- [packages/sample-app/sample_app/thread_pool_example.py](packages/sample-app/sample_app/thread_pool_example.py)
- [packages/traceloop-sdk/poetry.lock](packages/traceloop-sdk/poetry.lock)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



This document provides technical guidance for contributing to the OpenLLMetry project, including development environment setup, testing practices, code quality standards, and the process for adding new instrumentation packages. For an overview of the project architecture, see [Architecture](#1.2). For usage examples, see [Getting Started](#2).

---

## Development Environment Setup

OpenLLMetry uses Poetry for dependency management across all packages in the monorepo. The development environment requires Python 3.10+ and Poetry 2.0+.

### Prerequisites and Installation

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Clone repository
git clone https://github.com/traceloop/openllmetry
cd openllmetry

# Install SDK with all development dependencies
cd packages/traceloop-sdk
poetry install --with dev,test
```

Each instrumentation package can be developed independently with its own virtual environment:

```bash
cd packages/opentelemetry-instrumentation-openai
poetry install --with dev,test
```

### Path Dependencies for Development

The monorepo uses path dependencies with `develop=true` to enable cross-package development. This allows changes in one package to be immediately reflected in dependent packages without reinstallation.

Example from [packages/traceloop-sdk/pyproject.toml:39-68]():
```toml
opentelemetry-instrumentation-openai = { path = "../opentelemetry-instrumentation-openai", develop = true }
opentelemetry-instrumentation-anthropic = { path = "../opentelemetry-instrumentation-anthropic", develop = true }
```

When working on an instrumentation package, changes are live-reloaded in the SDK or sample app without requiring `poetry install`.

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/sample-app/pyproject.toml

---

## Monorepo Structure and Package Organization

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        CHANGELOG["CHANGELOG.md"]
        CONTRIBUTING["CONTRIBUTING.md"]
    end
    
    subgraph "packages/ Directory"
        SDK["traceloop-sdk/"]
        SampleApp["sample-app/"]
        
        subgraph "Instrumentation Packages (40+)"
            OpenAI["opentelemetry-instrumentation-openai/"]
            Anthropic["opentelemetry-instrumentation-anthropic/"]
            LangChain["opentelemetry-instrumentation-langchain/"]
            Pinecone["opentelemetry-instrumentation-pinecone/"]
            OtherInst["... 36 more packages"]
        end
    end
    
    subgraph "Standard Package Structure"
        PyProject["pyproject.toml<br/>- dependencies<br/>- dev dependencies<br/>- entry points"]
        PoetryLock["poetry.lock<br/>- locked dependencies"]
        SourceCode["opentelemetry/instrumentation/X/<br/>- __init__.py<br/>- instrumentor.py<br/>- version.py"]
        Tests["tests/<br/>- test_*.py<br/>- cassettes/ (vcrpy)"]
        PackageREADME["README.md"]
    end
    
    SDK --> OpenAI
    SDK --> Anthropic
    SDK --> LangChain
    SampleApp --> SDK
    SampleApp --> OpenAI
    
    OpenAI --> PyProject
    OpenAI --> PoetryLock
    OpenAI --> SourceCode
    OpenAI --> Tests
    OpenAI --> PackageREADME
```

### Package Versioning

All packages in the monorepo share the same version number, synchronized across releases. The current version is `0.50.1` as defined in [packages/traceloop-sdk/pyproject.toml:11]().

Version files are maintained at `opentelemetry/instrumentation/X/version.py` for each package:
- [packages/opentelemetry-instrumentation-openai/opentelemetry/instrumentation/openai/version.py]()
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py]()

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/opentelemetry-instrumentation-*/pyproject.toml, CHANGELOG.md

---

## Testing Infrastructure

### Testing Stack

OpenLLMetry uses a comprehensive testing infrastructure:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **pytest** | Test runner | [packages/traceloop-sdk/pyproject.toml:80]() |
| **pytest-sugar** | Enhanced test output | [packages/traceloop-sdk/pyproject.toml:81]() |
| **pytest-asyncio** | Async test support | [packages/traceloop-sdk/pyproject.toml:93]() |
| **pytest-recording** | HTTP interaction recording | [packages/traceloop-sdk/pyproject.toml:91]() |
| **vcrpy** | HTTP cassette recording | [packages/traceloop-sdk/pyproject.toml:90]() |
| **coverage.py** | Code coverage analysis | [packages/traceloop-sdk/pyproject.toml:1-7]() |

### Coverage Configuration

Branch coverage is required for all packages. Configuration from [packages/traceloop-sdk/pyproject.toml:1-7]():

```toml
[tool.coverage.run]
branch = true
source = ["traceloop/sdk"]

[tool.coverage.report]
exclude_lines = ["if TYPE_CHECKING:"]
show_missing = true
```

Type checking blocks are excluded from coverage as they only run during static analysis.

### HTTP Recording with VCRpy

Tests use VCRpy to record and replay HTTP interactions, avoiding the need for live API keys during CI/CD:

```mermaid
sequenceDiagram
    participant Test as "Test Suite"
    participant VCRpy as "VCRpy"
    participant Cassette as "cassettes/*.yaml"
    participant API as "External API"
    
    Test->>VCRpy: @pytest.mark.vcr()
    
    alt First Run (Recording Mode)
        VCRpy->>API: Make real HTTP request
        API-->>VCRpy: Real response
        VCRpy->>Cassette: Save request/response
        VCRpy-->>Test: Return response
    else Subsequent Runs (Replay Mode)
        VCRpy->>Cassette: Load recorded interaction
        VCRpy-->>Test: Return cached response
        Note over API: No network call made
    end
    
    Test->>Test: Assert on response
```

Cassette files are stored in `tests/cassettes/` directories within each instrumentation package.

### Running Tests

```bash
# Run all tests for a package
cd packages/opentelemetry-instrumentation-openai
poetry run pytest

# Run with coverage
poetry run pytest --cov=opentelemetry/instrumentation/openai --cov-report=html

# Run in recording mode (requires API keys)
poetry run pytest --record-mode=rewrite

# Run async tests
poetry run pytest -v  # pytest-asyncio handles async automatically
```

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/opentelemetry-instrumentation-*/pyproject.toml, packages/opentelemetry-instrumentation-*/tests/

---

## Code Quality Standards

### Formatting and Linting

Code quality is enforced through automated tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **autopep8** | Auto-formatting | [packages/traceloop-sdk/pyproject.toml:78]() |
| **flake8** | Linting | [packages/traceloop-sdk/pyproject.toml:79]() |
| **mypy** | Type checking | [packages/traceloop-sdk/pyproject.toml:102-140]() |

### MyPy Configuration

Type checking is configured with strict settings in [packages/traceloop-sdk/pyproject.toml:102-128]():

```toml
[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
check_untyped_defs = true
strict_equality = true
namespace_packages = true
explicit_package_bases = true
plugins = ["pydantic.mypy"]
```

Certain directories are excluded from type checking as legacy code is gradually migrated to full type coverage.

### Pre-Commit Workflow

```mermaid
graph LR
    Edit["Edit Code"]
    Format["autopep8<br/>Auto-format"]
    Lint["flake8<br/>Check Style"]
    TypeCheck["mypy<br/>Type Check"]
    Test["pytest<br/>Run Tests"]
    Coverage["coverage<br/>Check Coverage"]
    Commit["git commit"]
    
    Edit --> Format
    Format --> Lint
    Lint --> TypeCheck
    TypeCheck --> Test
    Test --> Coverage
    Coverage --> Commit
    
    Lint -->|Errors| Edit
    TypeCheck -->|Errors| Edit
    Test -->|Failures| Edit
    Coverage -->|Insufficient| Edit
```

**Sources:** packages/traceloop-sdk/pyproject.toml, packages/opentelemetry-instrumentation-*/pyproject.toml

---

## Adding New Instrumentation Packages

### Package Structure Template

New instrumentation packages follow a standard structure:

```
packages/opentelemetry-instrumentation-{target}/
├── pyproject.toml
├── poetry.lock
├── README.md
└── opentelemetry/
    └── instrumentation/
        └── {target}/
            ├── __init__.py
            ├── instrumentor.py
            ├── version.py
            └── (implementation files)
└── tests/
    ├── test_*.py
    └── cassettes/
        └── *.yaml
```

### Creating pyproject.toml

Standard configuration for new instrumentations:

```toml
[tool.poetry]
name = "opentelemetry-instrumentation-{target}"
version = "0.50.1"  # Match current version
description = "OpenTelemetry {Target} instrumentation"
authors = [
  "Gal Kleinman <gal@traceloop.com>",
  "Nir Gazit <nir@traceloop.com>",
  "Tomer Friedman <tomer@traceloop.com>",
]
repository = "https://github.com/traceloop/openllmetry/tree/main/packages/opentelemetry-instrumentation-{target}"
license = "Apache-2.0"
readme = "README.md"

[tool.poetry.dependencies]
python = ">=3.9,<4"
opentelemetry-api = "^1.38.0"
opentelemetry-instrumentation = ">=0.59b0"
opentelemetry-semantic-conventions = ">=0.59b0"
opentelemetry-semantic-conventions-ai = "^0.4.13"

[tool.poetry.group.dev.dependencies]
autopep8 = "^2.2.0"
flake8 = "7.0.0"
pytest = "^8.2.2"
pytest-sugar = "1.0.0"

[tool.poetry.group.test.dependencies]
pytest = "^8.2.2"
vcrpy = "^6.0.1"
pytest-recording = "^0.13.1"
opentelemetry-sdk = "^1.38.0"
# Add target library dependency here

[tool.poetry.extras]
instruments = ["{target-library}"]

[tool.poetry.plugins."opentelemetry_instrumentor"]
{target_library} = "opentelemetry.instrumentation.{target}:{Target}Instrumentor"
```

Key elements:
- **Entry point plugin**: Registers instrumentor in `opentelemetry_instrumentor` group [packages/opentelemetry-instrumentation-openai/pyproject.toml:53-54]()
- **Extras group**: Allows `pip install package[instruments]` to install target library
- **Consistent dependencies**: All instrumentations use same OpenTelemetry version constraints

### Implementing the Instrumentor

Create `instrumentor.py` implementing `BaseInstrumentor`:

```mermaid
graph TB
    BaseInstrumentor["opentelemetry.instrumentation.instrumentor.BaseInstrumentor"]
    CustomInstrumentor["{Target}Instrumentor"]
    
    instrument_method["instrumentation_dependencies()<br/>returns target library version"]
    instrument_impl["_instrument(kwargs)<br/>patches target library"]
    uninstrument_impl["_uninstrument(kwargs)<br/>removes patches"]
    
    BaseInstrumentor --> CustomInstrumentor
    CustomInstrumentor --> instrument_method
    CustomInstrumentor --> instrument_impl
    CustomInstrumentor --> uninstrument_impl
    
    instrument_impl --> wrap["wrapt.wrap_function_wrapper()"]
    instrument_impl --> patch["Patch target methods"]
    
    patch --> create_span["Create OpenTelemetry span"]
    patch --> set_attributes["Set semantic convention attributes"]
    patch --> handle_errors["Handle exceptions"]
    patch --> end_span["End span"]
```

Required methods:
- `instrumentation_dependencies()`: Returns target library version requirement
- `_instrument(kwargs)`: Patches target library methods
- `_uninstrument(kwargs)`: Removes patches

### Registering in Traceloop SDK

Add path dependency to [packages/traceloop-sdk/pyproject.toml]():

```toml
opentelemetry-instrumentation-{target} = { path = "../opentelemetry-instrumentation-{target}", develop = true }
```

Add enum entry to SDK's instruments system for selective instrumentation control.

**Sources:** packages/opentelemetry-instrumentation-*/pyproject.toml, packages/traceloop-sdk/pyproject.toml

---

## Release Process

### Version Synchronization

```mermaid
graph LR
    ChangeCode["Code Changes"]
    UpdateVersion["Update version.py<br/>in all packages"]
    UpdateChangelog["Update CHANGELOG.md"]
    Commit["Commit & Tag"]
    Build["poetry build<br/>for each package"]
    Publish["poetry publish<br/>to PyPI"]
    
    ChangeCode --> UpdateVersion
    UpdateVersion --> UpdateChangelog
    UpdateChangelog --> Commit
    Commit --> Build
    Build --> Publish
```

### Changelog Format

The changelog follows conventional commit format, categorized by change type:

- **Feat**: New features
- **Fix**: Bug fixes
- **Breaking**: Breaking changes

Example from [CHANGELOG.md:1-12]():

```markdown
## v0.50.1 (2025-12-16)

### Fix

- **sample-app**: lint fix (#3522)

## v0.50.0 (2025-12-15)

### Feat

- **guardrail**: Add guardrail decorator (#3521)
```

Each entry includes:
- Scope (package name)
- Description
- Pull request number

### Building and Publishing

```bash
# Build all packages
for dir in packages/opentelemetry-instrumentation-*/; do
  cd "$dir"
  poetry build
  cd ../..
done

cd packages/traceloop-sdk
poetry build

# Publish (requires PyPI credentials)
poetry publish
```

All 40+ packages are published to PyPI with synchronized version numbers, allowing users to install:
- Individual instrumentations: `pip install opentelemetry-instrumentation-openai`
- SDK with all instrumentations: `pip install traceloop-sdk`
- With extras: `pip install opentelemetry-instrumentation-openai[instruments]`

**Sources:** CHANGELOG.md, packages/*/pyproject.toml

---

## Development Workflow Diagram

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork"]
    Branch["Create Feature Branch"]
    
    Setup["poetry install<br/>Setup Environment"]
    
    subgraph "Development Loop"
        Code["Write Code"]
        Format["autopep8 format"]
        Lint["flake8 lint"]
        Type["mypy type check"]
        Test["pytest with coverage"]
        Record["pytest --record-mode<br/>Update cassettes if needed"]
    end
    
    Commit["git commit"]
    Push["git push"]
    PR["Create Pull Request"]
    
    subgraph "CI/CD Pipeline"
        CILint["CI: Linting"]
        CIType["CI: Type Checking"]
        CITest["CI: Tests (all Python versions)"]
        CICoverage["CI: Coverage Report"]
    end
    
    Review["Code Review"]
    Merge["Merge to main"]
    Release["Release Process"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Setup
    Setup --> Code
    
    Code --> Format
    Format --> Lint
    Lint --> Type
    Type --> Test
    Test --> Record
    Record --> Commit
    
    Commit --> Code
    Commit --> Push
    
    Push --> PR
    PR --> CILint
    CILint --> CIType
    CIType --> CITest
    CITest --> CICoverage
    CICoverage --> Review
    
    Review -->|Changes Requested| Code
    Review -->|Approved| Merge
    Merge --> Release
```

**Sources:** README.md, packages/*/pyproject.toml, .github/ (implied CI/CD)

---

## Community and Support

For questions and discussions:
- **Slack**: Join the [Traceloop Slack](https://traceloop.com/slack) community
- **GitHub Issues**: Report bugs at [GitHub Issues](https://github.com/traceloop/openllmetry/issues)
- **GitHub Discussions**: Ask questions at [GitHub Discussions](https://github.com/traceloop/openllmetry/discussions)
- **Pairing Sessions**: Book a pairing session via email to learn the codebase

As noted in [README.md:176-181](), the project welcomes contributions of all sizes and offers pairing sessions for new contributors.

**Sources:** README.md