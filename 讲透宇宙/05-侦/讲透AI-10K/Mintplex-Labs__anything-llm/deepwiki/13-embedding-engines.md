<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 13 Embedding Engines · fetched 2026-11-19 -->

# Embedding Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/utils/EmbeddingEngines/azureOpenAi/index.js](server/utils/EmbeddingEngines/azureOpenAi/index.js)
- [server/utils/EmbeddingEngines/localAi/index.js](server/utils/EmbeddingEngines/localAi/index.js)
- [server/utils/EmbeddingEngines/native/index.js](server/utils/EmbeddingEngines/native/index.js)
- [server/utils/EmbeddingEngines/openAi/index.js](server/utils/EmbeddingEngines/openAi/index.js)

</details>



Embedding engines are a critical component of the AnythingLLM RAG (Retrieval-Augmented Generation) pipeline. They are responsible for transforming text into high-dimensional numerical vectors that represent semantic meaning, allowing the system to perform similarity searches within vector databases. AnythingLLM supports a wide variety of embedding providers, ranging from zero-setup native models to high-performance cloud APIs.

## Architecture Overview

AnythingLLM abstracts embedding logic through a provider-based pattern. Each engine implementation resides in `server/utils/EmbeddingEngines/` and typically exposes two primary methods: `embedTextInput` for single strings (queries) and `embedChunks` for batch processing (document ingestion) [server/utils/EmbeddingEngines/openAi/index.js:24-31]().

The system manages different constraints per provider, such as `maxConcurrentChunks` to respect API rate limits and `embeddingMaxChunkLength` to ensure text fits within the model's context window [server/utils/EmbeddingEngines/native/index.js:52-53](). Providers like `OllamaEmbedder` also utilize `num_ctx` options to prevent truncation of content during the embedding process [server/utils/EmbeddingEngines/ollama/index.js:106-111]().

### Embedding Data Flow

The following diagram illustrates how text moves from the system into the "Code Entity Space" of various embedder classes.

**Text Vectorization Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RawTextDocument"]
        B["UserSearchQuery"]
    end

    subgraph "Code Entity Space (server/utils/EmbeddingEngines/)"
        direction TB
        C["NativeEmbedder"]
        D["OpenAiEmbedder"]
        E["LocalAiEmbedder"]
        F["AzureOpenAiEmbedder"]
        O["OllamaEmbedder"]
        G["GenericOpenAiEmbedder"]
        
        H["embedChunks()"]
        I["embedTextInput()"]
    end

    A --> H
    B --> I
    H --> C
    H --> D
    H --> O
    I --> E
    I --> F
    I --> G
    
    C -- "XenovaTransformers" --> J["VectorOutput"]
    D -- "OpenAiApi" --> J
    E -- "LocalAiApi" --> J
    F -- "AzureApi" --> J
    O -- "OllamaApi" --> J
    G -- "GenericOpenAiApi" --> J
```
Sources: [server/utils/EmbeddingEngines/native/index.js:7-58](), [server/utils/EmbeddingEngines/openAi/index.js:3-98](), [server/utils/EmbeddingEngines/localAi/index.js:7-121](), [server/utils/EmbeddingEngines/azureOpenAi/index.js:3-111](), [server/utils/EmbeddingEngines/ollama/index.js:8-35](), [server/utils/EmbeddingEngines/genericOpenAi/index.js:7-30]()

## Native and Local Embedding Engines

AnythingLLM provides a "zero-config" experience through its native embedding engine. This allows users to run RAG entirely on their local machine without external API keys or internet connectivity after the initial model download.

- **Native Embedder**: Uses `@xenova/transformers` to run models like `all-MiniLM-L6-v2` directly in the Node.js environment [server/utils/EmbeddingEngines/native/index.js:141-152](). It includes a fallback mechanism to Mintplex Labs' CDN if HuggingFace is unreachable [server/utils/EmbeddingEngines/native/index.js:37-37]().
- **Ollama**: Supports local embedding with configurable batch sizes and `num_ctx` window management [server/utils/EmbeddingEngines/ollama/index.js:18-21]().
- **LocalAI & LM Studio**: Integrations for locally hosted LLM APIs. `LocalAiEmbedder` supports custom output dimensions and "float" encoding formats for compatibility with older LocalAI versions [server/utils/EmbeddingEngines/localAi/index.js:38-46](), [server/utils/EmbeddingEngines/localAi/index.js:63-69]().

For detailed configuration, local-first strategies, and context window caching, see [Native and Local Embedding Engines](#13.1).

Sources: [server/utils/EmbeddingEngines/native/index.js:7-37](), [server/utils/EmbeddingEngines/localAi/index.js:7-32](), [server/utils/EmbeddingEngines/ollama/index.js:8-35]()

## Cloud Embedding Providers

For production environments or high-accuracy requirements, AnythingLLM supports industry-standard cloud embedding providers. These engines typically offer larger context windows and higher-dimensional vectors.

- **OpenAI**: Supports `text-embedding-3-small`, `text-embedding-3-large`, and `text-embedding-ada-002` with a high `maxConcurrentChunks` limit of 500 [server/utils/EmbeddingEngines/openAi/index.js:11-17]().
- **Azure OpenAI**: Enterprise-grade integration using Azure's deployment-based model system with specific API versioning (e.g., `2024-12-01-preview`) [server/utils/EmbeddingEngines/azureOpenAi/index.js:12-21]().
- **Generic OpenAI**: A flexible implementation for any provider following the OpenAI embedding schema, supporting custom `apiRequestDelay` to handle rate-limited endpoints [server/utils/EmbeddingEngines/genericOpenAi/index.js:44-53]().

For details on API key management, configuration, and dimension requirements, see [Cloud Embedding Providers](#13.2).

Sources: [server/utils/EmbeddingEngines/openAi/index.js:11-17](), [server/utils/EmbeddingEngines/azureOpenAi/index.js:12-21](), [server/utils/EmbeddingEngines/genericOpenAi/index.js:7-30]()

## Provider Selection and Constraints

Each provider is initialized based on environment variables. The system automatically handles chunking logic to ensure that large documents are split into batches that respect provider-specific limits. Some providers, like `GenericOpenAiEmbedder`, allow for asymmetric model support via `embeddingPrefix` and `queryPrefix` [server/utils/EmbeddingEngines/genericOpenAi/index.js:87-107]().

**Provider Implementation Mapping**
| Provider Class | Default Model | Max Concurrent Chunks | Source File |
| :--- | :--- | :--- | :--- |
| `NativeEmbedder` | `Xenova/all-MiniLM-L6-v2` | Model-specific | [server/utils/EmbeddingEngines/native/index.js]() |
| `OpenAiEmbedder` | `text-embedding-ada-002` | 500 | [server/utils/EmbeddingEngines/openAi/index.js]() |
| `AzureOpenAiEmbedder` | Deployment-defined | 16 | [server/utils/EmbeddingEngines/azureOpenAi/index.js]() |
| `LocalAiEmbedder` | User-defined | 50 | [server/utils/EmbeddingEngines/localAi/index.js]() |
| `OllamaEmbedder` | User-defined | User-defined (Default 1) | [server/utils/EmbeddingEngines/ollama/index.js]() |
| `GenericOpenAiEmbedder` | User-defined | 500 | [server/utils/EmbeddingEngines/genericOpenAi/index.js]() |

**System Interaction Diagram**
```mermaid
graph LR
    subgraph "CoreLogic"
        JS["SystemSettings"]
        ENV["process.env"]
    end

    subgraph "EmbeddingImplementationClasses"
        NE["NativeEmbedder"]
        OE["OpenAiEmbedder"]
        LA["LocalAiEmbedder"]
        OL["OllamaEmbedder"]
        GE["GenericOpenAiEmbedder"]
    end

    ENV -- "EMBEDDING_ENGINE" --> JS
    JS -- "Instantiates" --> NE
    JS -- "Instantiates" --> OE
    JS -- "Instantiates" --> LA
    JS -- "Instantiates" --> OL
    JS -- "Instantiates" --> GE
```
Sources: [server/utils/EmbeddingEngines/native/index.js:103-108](), [server/utils/EmbeddingEngines/openAi/index.js:4-18](), [server/utils/EmbeddingEngines/localAi/index.js:8-32](), [server/utils/EmbeddingEngines/ollama/index.js:9-35](), [server/utils/EmbeddingEngines/genericOpenAi/index.js:8-30]()

---

