<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 2 Model Integrations · fetched 2026-11-19 -->

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/index.md](docs/features/models/index.md)
- [llm.txt](llm.txt)
- [outlines/models/__init__.py](outlines/models/__init__.py)
- [outlines/models/openai.py](outlines/models/openai.py)
- [outlines/models/tokenizer.py](outlines/models/tokenizer.py)
- [outlines/models/transformers.py](outlines/models/transformers.py)
- [scripts/gen_ref_pages.py](scripts/gen_ref_pages.py)
- [tests/models/test_openai.py](tests/models/test_openai.py)
- [tests/models/test_tokenizer.py](tests/models/test_tokenizer.py)
- [tests/models/test_transformers.py](tests/models/test_transformers.py)

</details>



Outlines provides a unified interface for language models across different providers and inference engines. The integration layer supports two fundamental categories of models: **steerable models** (with direct logits access) and **black box models** (API-based). This design enables seamless switching between providers while preserving structured generation capabilities.

This page provides an overview of the model integration architecture. For specific integrations, see:
- [API-Based Models](#2.1) — Explain the black box model category, how outlines interacts with API-based LLMs, and the limitations/capabilities of this approach
- [Local Model Backends](#2.2) — Explain steerable models, the benefits of local inference, and how outlines provides direct logits control
- [Inference Server Integrations](#2.3) — Document integrations with inference servers that handle structured generation server-side, including vLLM, SGLang, and TGI, explaining the server vs offline distinction
- [Vision and Multimodal Models](#2.4) — Document multimodal capabilities across different integrations, including image inputs, the Vision factory function, and model-specific support

For structured generation capabilities, see [Structured Generation](#3). For deployment, see [Deployment](#7).

## Model Categories

Outlines organizes model integrations into two fundamental categories based on the level of control available during generation. The system differentiates between `SteerableModel` and `BlackBoxModel` (including its asynchronous counterpart `AsyncBlackBoxModel`).

### Category Overview Diagram

```mermaid
graph TB
    subgraph "Steerable Models - Direct Logits Control"
        [Transformers]
        [LlamaCpp]
        [MLXLM]
    end
    
    subgraph "Black Box Models - API-Based"
        [OpenAI]
        [Gemini]
        [Anthropic]
        [Mistral]
        [Dottxt]
        [Ollama]
        [LMStudio]
    end
    
    subgraph "Constraint Enforcement"
        SC["Steerable: OutlinesLogitsProcessor<br/>Backends: OutlinesCore, XGrammar, LLGuidance"]
        BC["Black Box: Native API Features<br/>response_format, json_schema, etc."]
    end
    
    [Transformers] --> SC
    [LlamaCpp] --> SC
    [MLXLM] --> SC
    
    [OpenAI] --> BC
    [Gemini] --> BC
    [Anthropic] --> BC
    [Mistral] --> BC
    [Dottxt] --> BC
    [Ollama] --> BC
    [LMStudio] --> BC
```

Sources: [outlines/models/__init__.py:32-55]()

### Steerable Models

Steerable models provide direct access to token probabilities (logits) during generation, allowing Outlines to enforce constraints by manipulating the probability distribution at each generation step using an `OutlinesLogitsProcessor`. These models support all constraint types (JSON Schema, Regex, CFG) through multiple backend options.

**Supported Integrations:**
- **Transformers**: Integration with the HuggingFace `transformers` library, supporting `PreTrainedModel` and `PreTrainedTokenizer`. [outlines/models/transformers.py:198-214]()
- **LlamaCpp**: Integration for GGUF format models via `llama-cpp-python`. [outlines/models/__init__.py:15]()
- **MLXLM**: Optimized for Apple Silicon using the MLX framework. [outlines/models/__init__.py:18]()

### Black Box Models

Black box models are accessed through APIs where Outlines cannot directly control logits. Instead, these integrations rely on native API features for structured generation, such as OpenAI's `response_format`.

**Supported Integrations:**
- **OpenAI**: Supports `json_schema` and `json_object` modes. Does not support `Regex` or `CFG` types. [outlines/models/openai.py:153-165]()
- **Mistral**: Supports synchronous and asynchronous clients with JSON schema constraints. [outlines/models/__init__.py:17]()
- **Ollama**: Local model serving with vision and structured generation support. [outlines/models/__init__.py:19]()
- **Gemini**, **Anthropic**, **Dottxt**, **LMStudio**: Various levels of support for multimodal inputs and structured outputs. [outlines/models/__init__.py:11-16]()

## Type Adapter Pattern

All model integrations use the `ModelTypeAdapter` pattern to convert between Outlines' unified interface and provider-specific APIs. Each model implementation (e.g., `OpenAI`, `Transformers`) contains a dedicated adapter that handles input formatting and output type conversion.

### Type Adapter Architecture

```mermaid
graph LR
    subgraph "outlines.inputs"
        StrInput["str"]
        ChatInput["Chat"]
        ImgInput["Image"]
    end
    
    subgraph "Type Adapters"
        OA["OpenAITypeAdapter"]
        TA["TransformersTypeAdapter"]
    end
    
    subgraph "Provider Methods"
        O_FI["OpenAITypeAdapter.format_input"]
        O_FO["OpenAITypeAdapter.format_output_type"]
        T_FI["TransformersTypeAdapter.format_input"]
        T_FO["TransformersTypeAdapter.format_output_type"]
    end
    
    StrInput --> OA
    ChatInput --> OA
    ImgInput --> OA
    
    OA --> O_FI
    OA --> O_FO
    
    TA --> T_FI
    TA --> T_FO
```

Sources: [outlines/models/openai.py:33-40](), [outlines/models/transformers.py:133-140]()

### Type Adapter Responsibilities

The `ModelTypeAdapter` defines the protocol for preparing arguments for the underlying inference engine:

1.  **`format_input(model_input)`**: Converts high-level inputs (like `Chat` or `Image`) into the format expected by the provider (e.g., the `messages` array for OpenAI). [outlines/models/openai.py:42-91]()
2.  **`format_output_type(output_type)`**: Converts Outlines constraint types (like `JsonSchema`) into provider-specific arguments (e.g., `response_format` for OpenAI or a `LogitsProcessorList` for Transformers). [outlines/models/openai.py:138-152](), [outlines/models/transformers.py:174-196]()

## Factory Functions

Outlines provides a standardized set of loader functions, typically named `from_[provider]`, to initialize model instances. These functions abstract away the complexity of setting up the underlying clients and adapters.

| Loader Function | Returns | Purpose |
| :--- | :--- | :--- |
| `from_openai` | `OpenAI` or `AsyncOpenAI` | Wraps OpenAI/AzureOpenAI clients. [outlines/models/openai.py:512]() |
| `from_transformers` | `Transformers` | Wraps HuggingFace model/tokenizer. [outlines/models/transformers.py:443]() |
| `from_vllm` | `VLLM` or `AsyncVLLM` | Connects to vLLM inference servers. [outlines/models/vllm.py:176]() |
| `from_llamacpp` | `LlamaCpp` | Loads GGUF models locally. [outlines/models/llamacpp.py:202]() |

Sources: [outlines/models/__init__.py:11-30]()

## Model Capabilities Overview

The following table summarizes high-level capabilities across the major integration categories. For a detailed feature matrix, see the [API-Based Models](#2.1).

| Feature | Steerable (Local) | Black Box (API) | Server (vLLM/TGI) |
| :--- | :--- | :--- | :--- |
| **Constraint Types** | Full (Regex, JSON, CFG) | Limited (Mostly JSON) | Full (Server-side) |
| **Logits Control** | Direct (`OutlinesLogitsProcessor`) | None (Provider Managed) | Indirect (Guided Decoding) |
| **Multimodal** | Supported (`TransformersMultiModal`) | Supported (Vision API) | Supported (Server dependent) |
| **Streaming** | Implementation specific | Widely supported | Supported |

Sources: [docs/features/models/index.md:87-100](), [outlines/models/__init__.py:32-55]()

---

