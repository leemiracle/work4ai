<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 6 LLM and Embeddings · fetched 2026-11-19 -->

# LLM and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/infrastructure/llm/LLMGateway.py](cognee/infrastructure/llm/LLMGateway.py)
- [cognee/infrastructure/llm/config.py](cognee/infrastructure/llm/config.py)
- [cognee/infrastructure/llm/exceptions.py](cognee/infrastructure/llm/exceptions.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/anthropic/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/anthropic/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/azure_openai/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/azure_openai/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/bedrock/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/bedrock/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/gemini/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/gemini/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/generic_llm_api/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/generic_llm_api/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/llama_cpp/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/llama_cpp/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/mistral/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/mistral/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/ollama/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/ollama/adapter.py)
- [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py](cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py)

</details>



## Purpose and Scope

This document covers Cognee's LLM integration layer, which provides a unified interface to multiple LLM providers (OpenAI, Anthropic, Gemini, Mistral, Ollama, Bedrock, LlamaCpp, Azure) for structured output generation, text embeddings, and multimodal processing. The system uses an adapter pattern with provider-specific implementations, enforces Pydantic schemas through `litellm_native`, `instructor`, or `BAML` frameworks, and includes comprehensive error handling with retries, fallback models, and rate limiting [cognee/infrastructure/llm/config.py:74-174](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py:46-105]().

This is a parent overview page. For specific configuration details, see [LLM Provider Configuration](#6.1). For embedding services, see [Embedding Services](#6.2). For structured output frameworks, see [Structured Output Frameworks](#6.3). For adapter design, see [LLM Adapter Architecture](#6.4). For resilience and error handling, see [Error Handling and Fallbacks](#6.5).

Sources: [cognee/infrastructure/llm/config.py:59-174](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py:46-105]()

## Architecture Overview

Cognee's LLM system consists of three main layers:

1. **Configuration Layer**: `LLMConfig` class loads settings from environment variables via `pydantic-settings` [cognee/infrastructure/llm/config.py:74-174]().
2. **Adapter Layer**: Provider-specific implementations of the `LLMInterface` protocol, providing a unified API for different backends [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/llm_interface.py:8-35]().
3. **Structured Output Layer**: Integration with `litellm_native` (default), `instructor`, or `BAML` frameworks for type-safe responses [cognee/infrastructure/llm/config.py:100-106]().

### High-Level LLM Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        ENV["Environment Variables & .env"]
    end

    subgraph "Code Entity Space"
        CONFIG["LLMConfig<br/>(cognee/infrastructure/llm/config.py)"]
        FACTORY["get_llm_client()<br/>(cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py)"]
        PROVIDER_ENUM["LLMProvider Enum<br/>(OPENAI, ANTHROPIC, GEMINI, etc.)"]
        INTERFACE["LLMInterface Protocol"]
        GENERIC["GenericAPIAdapter"]
        OPENAI["OpenAIAdapter"]
        LITELLM_NATIVE["litellm_native"]
        INSTRUCTOR["instructor library"]
        
        ENV --> CONFIG
        CONFIG --> FACTORY
        FACTORY --> PROVIDER_ENUM
        PROVIDER_ENUM --> OPENAI
        OPENAI -.implements.-> INTERFACE
        OPENAI -.extends.-> GENERIC
        OPENAI --> LITELLM_NATIVE
        OPENAI --> INSTRUCTOR
    end

    subgraph "Storage and Processing"
        PYDANTIC["Pydantic BaseModel"]
        INSTRUCTOR --> PYDANTIC
    end
```

Sources: [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py:71-95](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:48-118](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/generic_llm_api/adapter.py:79-129](), [cognee/infrastructure/llm/config.py:100-106]()

## LLM Configuration

The `LLMConfig` class (accessed via `get_llm_config`) is a Pydantic settings model that loads LLM configuration from environment variables. It handles everything from API keys to rate limit thresholds and per-stage model routing for extraction, summarization, and query tasks [cognee/infrastructure/llm/config.py:98-115]().

For details on configuration fields, provider selection, and API key management, see [LLM Provider Configuration](#6.1).

Sources: [cognee/infrastructure/llm/config.py:59-174](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py:46-105]()

## Provider Factory and Interface

The system uses a factory pattern via `get_llm_client()` to instantiate the correct adapter based on the configuration. This factory is cached to improve performance using `lru_cache` [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py:5-20]().

All adapters must implement the `LLMInterface` protocol, which primarily mandates the `acreate_structured_output` method for generating type-safe responses from LLMs [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/llm_interface.py:8-35]().

For details on adapter protocols, base classes, and multimodal capabilities, see [LLM Adapter Architecture](#6.4).

Sources: [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/get_llm_client.py:160-200](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/generic_llm_api/adapter.py:79-90]()

## Adapter Implementations

Cognee provides specialized adapters for various LLM ecosystems:

* **GenericAPIAdapter**: The base class for LiteLLM-compatible providers, implementing common retry logic and plain-text fallbacks via `acreate_str_output` [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/generic_llm_api/adapter.py:79-153]().
* **OpenAIAdapter**: Specialized for GPT models, including specific handling for `gpt-5` series and `json_schema_mode` [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:48-118]().
* **MistralAdapter**: Integrates with Mistral AI, supporting native audio transcription via the `Mistral` client [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/mistral/adapter.py:42-83]().
* **OllamaAPIAdapter**: Enables local LLM usage via Ollama's OpenAI-compatible endpoint, utilizing `instructor.from_openai` and supporting `num_ctx` configuration [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/ollama/adapter.py:43-93]().

For details, see [LLM Adapter Architecture](#6.4).

Sources: [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:48-118](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/mistral/adapter.py:42-83](), [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/ollama/adapter.py:43-93]()

## Structured Output Frameworks

Cognee ensures that LLM outputs are structured and valid according to Pydantic models using three primary frameworks:

* **LiteLLM Native**: The default framework (`litellm_native`) which uses plain LiteLLM with schema-native `response_format` when supported, or prompted-JSON fallback [cognee/infrastructure/llm/config.py:100-106]().
* **Instructor**: A robust framework that wraps provider clients to handle JSON extraction and validation. It supports various modes such as `json_mode`, `json_schema_mode`, and tool-calling [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:107-116]().
* **BAML**: An alternative framework for high-performance extraction, configured via `STRUCTURED_OUTPUT_FRAMEWORK="baml"` [.env.template:59-62]().

For details, see [Structured Output Frameworks](#6.3).

Sources: [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:107-116](), [.env.template:59-62](), [cognee/infrastructure/llm/config.py:100-106]()

## Error Handling and Fallbacks

Cognee is designed for production reliability with built-in resilience:

* **Retry Logic**: All LLM calls are wrapped in `tenacity` retries with `wait_exponential_jitter` and `llm_retry_condition` [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:121-127]().
* **Rate Limiting**: Integrated `llm_rate_limiter_context_manager` prevents API over-utilization [cognee/shared/rate_limiting.py:60-62]().
* **Fallbacks**: On `ContentPolicyViolationError` or `InstructorRetryException`, adapters can automatically switch to configured fallback models and credentials [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:179-202]().

For details on retries, rate limiting, overload policies, and quota errors, see [Error Handling and Fallbacks](#6.5).

Sources: [cognee/infrastructure/llm/structured_output_framework/litellm_instructor/llm/openai/adapter.py:121-202](), [cognee/shared/rate_limiting.py:60-62]()

## Embedding Services

Embeddings are managed via an `EmbeddingEngine` hierarchy and integrated into the vector database workflow through the `index_data_points` task [cognee/tasks/storage/index_data_points.py:11-28]().

### Embedding Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        TEXT["Text Chunks / DataPoints"]
    end

    subgraph "Code Entity Space"
        ENGINE["EmbeddingEngine<br/>(Base Class)"]
        LITELLM_E["LiteLLMEmbeddingEngine"]
        OLLAMA_E["OllamaEmbeddingEngine"]
        FAST_E["FastembedEmbeddingEngine"]
        TASK["index_data_points Task<br/>(cognee/tasks/storage/index_data_points.py)"]
        VEC_ENG["VectorDBInterface"]

        ENGINE <|-- LITELLM_E
        ENGINE <|-- OLLAMA_E
        ENGINE <|-- FAST_E
        TASK --> VEC_ENG
        VEC_ENG --> ENGINE
    end

    TEXT --> TASK
```

Sources: [cognee/infrastructure/databases/vector/embeddings/LiteLLMEmbeddingEngine.py:76-85](), [cognee/tasks/storage/index_data_points.py:11-74]()

**Key Features**:
* **Context Window Management**: Engines implement recursive splitting and pooling when input text exceeds model context limits [cognee/infrastructure/databases/vector/embeddings/LiteLLMEmbeddingEngine.py:167-171]().
* **Batching and Concurrency**: `index_data_points` bounds concurrent batches based on configured limits [cognee/tasks/storage/index_data_points.py:57-60]().

For details on embedding engines, providers, tokenizers, and vector indexing, see [Embedding Services](#6.2).

Sources: [cognee/infrastructure/databases/vector/embeddings/LiteLLMEmbeddingEngine.py:76-85](), [cognee/tasks/storage/index_data_points.py:11-74]()

---

