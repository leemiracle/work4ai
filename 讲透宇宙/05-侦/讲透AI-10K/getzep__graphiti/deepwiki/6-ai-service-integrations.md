<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/graphiti · page 6 AI Service Integrations · fetched 2026-11-19 -->

# AI Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphiti_core/embedder/client.py](graphiti_core/embedder/client.py)
- [graphiti_core/embedder/openai.py](graphiti_core/embedder/openai.py)
- [graphiti_core/embedder/voyage.py](graphiti_core/embedder/voyage.py)
- [graphiti_core/llm_client/client.py](graphiti_core/llm_client/client.py)
- [graphiti_core/llm_client/gemini_client.py](graphiti_core/llm_client/gemini_client.py)
- [graphiti_core/llm_client/openai_base_client.py](graphiti_core/llm_client/openai_base_client.py)
- [graphiti_core/llm_client/openai_generic_client.py](graphiti_core/llm_client/openai_generic_client.py)
- [graphiti_core/llm_client/utils.py](graphiti_core/llm_client/utils.py)

</details>



## Purpose and Scope

This document provides an overview of Graphiti's integration with external AI services. Graphiti depends on three types of AI services that work together to power knowledge graph construction and retrieval:

1.  **Large Language Models (LLMs)** - Extract entities and relationships from text, perform deduplication decisions, and summarize content.
2.  **Embedding Models** - Generate vector representations for semantic search and node/edge resolution.
3.  **Cross-Encoder Rerankers** - Improve search result relevance through re-scoring.

The system uses provider-agnostic abstract interfaces that allow swapping between multiple service providers (OpenAI, Anthropic, Google Gemini, Azure OpenAI, Groq, Voyage AI) without changing application code. Each provider implementation extends abstract base classes: `LLMClient` [graphiti_core/llm_client/client.py:75](), `EmbedderClient` [graphiti_core/embedder/client.py:30](), and `CrossEncoderClient` [graphiti_core/cross_encoder/client.py:20]().

**Related Pages:**
- **[LLM Client Architecture](#6.1)** — Document the `LLMClient` interface, retry logic, error handling, caching, token tracking, and provider-specific implementations (OpenAI, Anthropic, Gemini, Groq, Azure, GLiNER2).
- **[Embedding and Reranking Services](#6.2)** — Explain `EmbedderClient` and `CrossEncoderClient` implementations, including batch processing and provider-specific considerations.
- **[Prompt Library and Templates](#6.3)** — Document the prompt system including all extraction, deduplication, and summarization prompts with their expected inputs and outputs.

## AI Service Types and Roles

Graphiti's knowledge graph pipeline uses three distinct AI service types:

| Service Type | Abstract Interface | Primary Use Cases | Key Operations |
| :--- | :--- | :--- | :--- |
| **LLM** | `LLMClient` | Entity/edge extraction, deduplication decisions, attribute extraction | `_generate_response()` with structured output [graphiti_core/llm_client/client.py:144]() |
| **Embedder** | `EmbedderClient` | Semantic search, similarity matching | `create()` - vector generation [graphiti_core/embedder/client.py:32]() |
| **Cross-Encoder** | `CrossEncoderClient` | Search result reranking | `rank()` - query-document relevance scoring [graphiti_core/cross_encoder/client.py:28]() |

### Large Language Models (LLMs)

LLMs are invoked during episode ingestion and graph maintenance. The `LLMClient` [graphiti_core/llm_client/client.py:75]() manages these calls. Key operations include:
*   **Node Extraction**: Identifying entities from raw text or messages.
*   **Node Resolution**: Determining if extracted nodes match existing entities in the graph.
*   **Edge Extraction**: Identifying temporal and semantic relationships between entities.
*   **Summarization**: Generating summaries for nodes and communities.

### Embedding Models

Embedders generate vector representations stored in the graph database. The `EmbedderClient` [graphiti_core/embedder/client.py:30]() handles these transformations.
*   **Node name embeddings**: Stored in `EntityNode.name_embedding`.
*   **Edge fact embeddings**: Stored in `EntityEdge.fact_embedding`.

### Cross-Encoder Rerankers

Cross-encoders improve search precision through pairwise relevance scoring. The `OpenAIRerankerClient` [graphiti_core/cross_encoder/openai_reranker_client.py:34]() uses log-probabilities from a boolean classifier prompt to rank passages by checking for relevance between a query and a passage [graphiti_core/cross_encoder/openai_reranker_client.py:61-82](). Graphiti also supports local reranking via `BGERerankerClient` [graphiti_core/cross_encoder/bge_reranker_client.py:34]().

Sources: [graphiti_core/llm_client/client.py:75-151](), [graphiti_core/embedder/client.py:30-38](), [graphiti_core/cross_encoder/openai_reranker_client.py:34-118](), [graphiti_core/cross_encoder/bge_reranker_client.py:34-54]()

## Provider Abstraction Architecture

Graphiti uses a multi-provider plugin architecture to support various AI services.

**Natural Language to Code Entity Space: LLM Clients**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Who is Alice?'"]
        RawEpisode["'Alice met Bob at the park.'"]
    end

    subgraph "Code Entity Space: LLMClient Hierarchy"
        LLMClient["LLMClient (ABC)<br/>graphiti_core/llm_client/client.py"]
        BaseOpenAI["BaseOpenAIClient (ABC)<br/>graphiti_core/llm_client/openai_base_client.py"]
        
        OpenAI["OpenAIClient<br/>graphiti_core/llm_client/openai_client.py"]
        Anthropic["AnthropicClient<br/>graphiti_core/llm_client/anthropic_client.py"]
        Gemini["GeminiClient<br/>graphiti_core/llm_client/gemini_client.py"]
        Groq["GroqClient<br/>graphiti_core/llm_client/groq_client.py"]
        Generic["OpenAIGenericClient<br/>graphiti_core/llm_client/openai_generic_client.py"]
    end

    UserQuery --> OpenAI
    RawEpisode --> LLMClient
    LLMClient -.-> OpenAI
    LLMClient -.-> Anthropic
    LLMClient -.-> Gemini
    LLMClient -.-> Groq
    LLMClient -.-> Generic
    BaseOpenAI -- "Inherits" --> OpenAI
```

**Core Abstract Methods**

| Interface | Key Abstract Method | Purpose |
| :--- | :--- | :--- |
| `LLMClient` | `_generate_response()` | Generate structured LLM output [graphiti_core/llm_client/client.py:144]() |
| `EmbedderClient` | `create()` | Generate embeddings for text [graphiti_core/embedder/client.py:32]() |

The `LLMClient` base class provides shared infrastructure:
*   **Retry Logic**: 4 attempts with exponential backoff using `tenacity` for transient errors like rate limits or server hiccups [graphiti_core/llm_client/client.py:120-130]().
*   **Input Cleaning**: Sanitizes strings of invalid Unicode and control characters via `_clean_input` [graphiti_core/llm_client/client.py:98-118]().
*   **Caching**: Optional disk-based cache via `LLMCache` [graphiti_core/llm_client/client.py:91-92]().
*   **Token Tracking**: Monitors usage via `TokenUsageTracker` [graphiti_core/llm_client/client.py:88]().

Sources: [graphiti_core/llm_client/client.py:75-157](), [graphiti_core/llm_client/openai_base_client.py:42-82](), [graphiti_core/embedder/client.py:30-38]()

## Integration Points in Codebase

AI services are integrated deeply into the ingestion and search pipelines.

**Natural Language to Code Entity Space: Pipeline Integration**

```mermaid
graph LR
    subgraph "Ingestion Pipeline"
        EP["add_episode()<br/>graphiti_core/graphiti.py"]
        EN["extract_nodes_and_edges()<br/>graphiti_core/nodes/extraction.py"]
        RN["resolve_nodes()<br/>graphiti_core/nodes/resolution.py"]
    end

    subgraph "AI Services"
        LLM["LLMClient._generate_response()"]
        EMB["EmbedderClient.create()"]
        RERANK["CrossEncoderClient.rank()"]
    end

    EP --> EN
    EN --> LLM
    EN --> RN
    RN --> LLM
    RN --> EMB
    RERANK -.-> EP
```

### Key Service Usage

*   **Multilingual Support**: The `get_extraction_language_instruction` function [graphiti_core/llm_client/client.py:38-56]() ensures that extracted information maintains the original language context by appending instructions to system messages.
*   **Structured Completion**: `BaseOpenAIClient` leverages `_create_structured_completion` [graphiti_core/llm_client/openai_base_client.py:85-96]() for native schema parsing. `GeminiClient` handles structured output via `response_model` using the Google GenAI SDK [graphiti_core/llm_client/gemini_client.py:186](). `OpenAIGenericClient` supports both `json_schema` (constrained decoding) and `json_object` fallback [graphiti_core/llm_client/openai_generic_client.py:102-124]().
*   **Batch Embedding**: `EmbedderClient` supports `create_batch` [graphiti_core/embedder/client.py:37]() for efficient processing during bulk ingestion, implemented by providers like `OpenAIEmbedder` [graphiti_core/embedder/openai.py:62]() and `VoyageAIEmbedder` [graphiti_core/embedder/voyage.py:71]().

Sources: [graphiti_core/llm_client/client.py:38-56](), [graphiti_core/llm_client/openai_base_client.py:85-96](), [graphiti_core/llm_client/gemini_client.py:186](), [graphiti_core/embedder/client.py:30-38](), [graphiti_core/embedder/openai.py:62-67](), [graphiti_core/embedder/voyage.py:71-77](), [graphiti_core/llm_client/openai_generic_client.py:102-124]()

## Provider Support Matrix

### LLM Providers

| Provider | Client Class | Default Model | Max Tokens |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `OpenAIClient` | `gpt-5.5` [graphiti_core/llm_client/openai_base_client.py:34]() | 16384 [graphiti_core/llm_client/config.py:19]() |
| **Anthropic** | `AnthropicClient` | `claude-haiku-4-5-latest` | Up to 64K |
| **Gemini** | `GeminiClient` | `gemini-3-flash-preview` [graphiti_core/llm_client/gemini_client.py:47]() | Up to 64K [graphiti_core/llm_client/gemini_client.py:51-66]() |
| **Groq** | `GroqClient` | `llama-3.1-70b-versatile` | 2048 |
| **Generic** | `OpenAIGenericClient` | `gpt-4.1-mini` [graphiti_core/llm_client/openai_generic_client.py:35]() | 16384 [graphiti_core/llm_client/openai_generic_client.py:65]() |

### Embedder Providers

| Provider | Client Class | Default Model |
| :--- | :--- | :--- |
| **OpenAI** | `OpenAIEmbedder` | `text-embedding-3-small` [graphiti_core/embedder/openai.py:24]() |
| **Voyage AI** | `VoyageAIEmbedder` | `voyage-3` [graphiti_core/embedder/voyage.py:35]() |

Sources: [graphiti_core/llm_client/gemini_client.py:47-66](), [graphiti_core/embedder/openai.py:24-32](), [graphiti_core/embedder/voyage.py:35-43](), [graphiti_core/llm_client/openai_generic_client.py:35-65]()

## Configuration

AI services are configured via `LLMConfig` [graphiti_core/llm_client/config.py:28]() and provider-specific embedder configs like `VoyageAIEmbedderConfig` [graphiti_core/embedder/voyage.py:38]().

```python
# Example LLM Config
llm_config = LLMConfig(
    api_key="your-key",
    model="gpt-4o",
    temperature=0.0, # Default [graphiti_core/llm_client/client.py:34]
    max_tokens=16384
)
```

For detailed implementation and configuration of each service type, refer to the child pages.

Sources: [graphiti_core/llm_client/config.py:28-69](), [graphiti_core/llm_client/client.py:34](), [graphiti_core/embedder/voyage.py:38-41]()

---

