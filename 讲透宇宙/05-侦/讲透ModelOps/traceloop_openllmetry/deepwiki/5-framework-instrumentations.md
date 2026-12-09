<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 5 Framework Instrumentations · fetched 2026-11-28 -->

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

