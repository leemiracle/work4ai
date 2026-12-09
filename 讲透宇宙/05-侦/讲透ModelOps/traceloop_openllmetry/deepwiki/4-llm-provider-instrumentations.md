<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 4 LLM Provider Instrumentations · fetched 2026-11-28 -->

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

