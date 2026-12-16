<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Memory Subsystem · fetched 2026-11-19 -->

# Memory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/en/modules/memory.md](docs/user_guide/en/modules/memory.md)
- [docs/user_guide/zh/modules/memory.md](docs/user_guide/zh/modules/memory.md)
- [entity/configs/__init__.py](entity/configs/__init__.py)
- [entity/configs/node/memory.py](entity/configs/node/memory.py)
- [runtime/node/agent/memory/builtin_stores.py](runtime/node/agent/memory/builtin_stores.py)
- [runtime/node/agent/memory/embedding.py](runtime/node/agent/memory/embedding.py)
- [runtime/node/agent/memory/file_memory.py](runtime/node/agent/memory/file_memory.py)
- [runtime/node/agent/memory/mem0_memory.py](runtime/node/agent/memory/mem0_memory.py)
- [runtime/node/agent/memory/simple_memory.py](runtime/node/agent/memory/simple_memory.py)
- [tests/test_mem0_memory.py](tests/test_mem0_memory.py)
- [tests/test_memory_embedding_consistency.py](tests/test_memory_embedding_consistency.py)
- [yaml_instance/demo_mem0_memory.yaml](yaml_instance/demo_mem0_memory.yaml)

</details>



The Memory Subsystem in ChatDev 2.0 is responsible for managing how agents store, retrieve, and utilize information across interactions and workflow executions. It provides a flexible architecture that allows for various memory backends, from simple in-memory caches to cloud-managed services like Mem0. This page details the core components, built-in memory stores, their configurations, and how agents interact with them.

## 1. Architecture Overview

The memory system is structured around `MemoryBase` and `MemoryStoreConfig` [entity/configs/node/memory.py:15-17](), enabling a pluggable design for different memory implementations.

### 1.1 Core Components

*   **Memory Store**: Defined in the workflow YAML under the `memory[]` section [docs/user_guide/en/modules/memory.md:13-33](). Each store has a `name`, `type`, and `config`. Types are registered via `register_memory_store()` [docs/user_guide/en/modules/memory.md:6-7]() and map to concrete implementations of `MemoryBase`.
*   **Memory Attachment**: Agents reference memory stores using `AgentConfig.memories` [docs/user_guide/en/modules/memory.md:7-8](). A `MemoryAttachmentConfig` [entity/configs/node/memory.py:15-17]() specifies read/write permissions, retrieval stages, and other parameters.
*   **MemoryManager**: At runtime, this component builds memory store instances based on attachments and orchestrates operations like `load()`, `retrieve()`, `update()`, and `save()` [docs/user_guide/en/modules/memory.md:8-9]().
*   **Embedding**: `SimpleMemoryConfig` and `FileMemoryConfig` can embed an `EmbeddingConfig` [entity/configs/node/memory.py:29-35](). The `EmbeddingFactory` [runtime/node/agent/memory/embedding.py:70-72]() instantiates embedding models (e.g., OpenAI or local models).

### 1.2 Memory Item Structure

All memory stores persist a unified `MemoryItem` structure [docs/user_guide/en/modules/memory.md:90-94](). This dataclass holds:
*   `content_summary`: Trimmed text used for embedding search.
*   `input_snapshot` / `output_snapshot`: Serialized message blocks, including base64 attachments, preserving multimodal context.
*   `metadata`: Store-specific telemetry such as agent role, previews, and attachment IDs.

This standardized schema allows multimodal outputs to flow seamlessly into memory and thinking modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Memory Store Declaration] --> B[Memory Attachment in Agent]
        B --> C[Memory Operations (Load, Retrieve, Update, Save)]
        C --> D[Embedding Generation]
    end

    subgraph "Code Entity Space"
        subgraph "Configuration"
            MemoryStoreConfig[entity/configs/node/memory.py::MemoryStoreConfig]
            AgentConfig[entity/configs/node/agent.py::AgentConfig]
            MemoryAttachmentConfig[entity/configs/node/memory.py::MemoryAttachmentConfig]
            EmbeddingConfig[entity/configs/node/memory.py::EmbeddingConfig]
        end

        subgraph "Runtime"
            MemoryBase[runtime/node/agent/memory/memory_base.py::MemoryBase]
            MemoryManager[runtime/node/agent/memory/memory_manager.py::MemoryManager]
            EmbeddingFactory[runtime/node/agent/memory/embedding.py::EmbeddingFactory]
            MemoryItem[runtime/node/agent/memory/memory_base.py::MemoryItem]
        end

        MemoryStoreConfig -- "Registered via register_memory_store()" --> MemoryBase
        AgentConfig -- "References MemoryAttachmentConfig" --> MemoryAttachmentConfig
        MemoryAttachmentConfig -- "Orchestrates" --> MemoryManager
        MemoryManager -- "Uses" --> MemoryBase
        MemoryBase -- "Generates/Uses" --> MemoryItem
        EmbeddingConfig -- "Instantiated by" --> EmbeddingFactory
        EmbeddingFactory -- "Provides embeddings to" --> MemoryBase
    end

    A -- "YAML `memory[]`" --> MemoryStoreConfig
    B -- "YAML `nodes[].config.memories[]`" --> MemoryAttachmentConfig
    C -- "Runtime Execution" --> MemoryManager
    D -- "Configured in MemoryStoreConfig" --> EmbeddingConfig
```
Title: Memory Subsystem Architecture
Sources:
- [docs/user_guide/en/modules/memory.md:6-9]()
- [docs/user_guide/en/modules/memory.md:13-33]()
- [docs/user_guide/en/modules/memory.md:90-94]()
- [entity/configs/node/memory.py:15-17]()
- [entity/configs/node/memory.py:29-35]()
- [runtime/node/agent/memory/embedding.py:70-72]()

### 1.3 Memory Attachment Configuration

Agents interact with memory stores through `MemoryAttachmentConfig` [entity/configs/node/memory.py:490-533](). This configuration specifies:

*   `name`: The target `Memory Store` name.
*   `retrieve_stage`: An optional list of `AgentExecFlowStage` values (e.g., `pre`, `plan`, `gen`, `critique`) to limit when retrieval occurs. If empty, retrieval happens at all stages [docs/user_guide/en/modules/memory.md:58-59]().
*   `top_k`: The number of items to retrieve per query (default 3) [docs/user_guide/en/modules/memory.md:60]().
*   `similarity_threshold`: A minimum similarity score for filtering results (-1 disables filtering) [docs/user_guide/en/modules/memory.md:61]().
*   `read` / `write`: Boolean flags indicating whether the agent can read from or write to the store [docs/user_guide/en/modules/memory.md:62]().

An example of an agent node using memory attachments:
```yaml
nodes:
  - id: answer
    type: agent
    config:
      provider: openai
      model: gpt-4o-mini
      prompt_template: answer_user
      memories:
        - name: convo_cache
          retrieve_stage: ["gen"]
          top_k: 5
          read: true
          write: true
        - name: project_docs
          read: true
          write: false
```
[docs/user_guide/en/modules/memory.md:66-82]()

During execution:
1.  When an agent node enters a stage (e.g., `gen`), the `MemoryManager` iterates through its attachments.
2.  Attachments matching the current stage and having `read=true` trigger a `retrieve()` call on their respective memory stores.
3.  Retrieved items are formatted and inserted into the agent's context under a "===== Related Memories =====" block.
4.  After the agent completes its task, attachments with `write=true` call `update()` and potentially `save()` on their stores [docs/user_guide/en/modules/memory.md:84-88]().

Sources:
- [docs/user_guide/en/modules/memory.md:56-88]()
- [entity/configs/node/memory.py:490-533]()

## 2. Built-in Memory Stores

ChatDev 2.0 provides several built-in memory store implementations, each suited for different use cases. All stores are registered via `register_memory_store()` [runtime/node/agent/memory/builtin_stores.py:16-48]() and their configurations are defined in `entity/configs/node/memory.py` [entity/configs/node/memory.py:1-533]().

### 2.1 SimpleMemory

*   **Purpose**: Best for small conversation histories and prototypes [docs/user_guide/en/modules/memory.md:48]().
*   **Implementation**: `runtime/node/agent/memory/simple_memory.py` [runtime/node/agent/memory/simple_memory.py:22-294]().
*   **Configuration**: `SimpleMemoryConfig` [entity/configs/node/memory.py:159-189]().
    *   `memory_path`: Optional path to a JSON file for disk persistence. Defaults to in-memory if not specified or `auto` [docs/user_guide/en/modules/memory.md:96]().
    *   `embedding`: Optional `EmbeddingConfig` for vector search.
*   **Retrieval**: Builds a query from the prompt, extracts key content, generates an embedding, and uses FAISS `IndexFlatIP` for similarity search. It then applies semantic reranking (Jaccard/LCS) to refine results [docs/user_guide/en/modules/memory.md:97-99]().
    *   Handles embedding dimension consistency, skipping items with mismatched dimensions [tests/test_memory_embedding_consistency.py:36-62]().
*   **Write**: `update()` creates a `MemoryContentSnapshot` from input/output, deduplicates via a hashed summary, embeds the summary, and stores snapshots/attachment metadata [docs/user_guide/en/modules/memory.md:100]().
*   **Persistence**: `load()` reads from the JSON file, and `save()` writes to it [runtime/node/agent/memory/simple_memory.py:72-91]().

### 2.2 FileMemory

*   **Purpose**: Ideal for knowledge bases and document Q&A [docs/user_guide/en/modules/memory.md:49]().
*   **Implementation**: `runtime/node/agent/memory/file_memory.py` [runtime/node/agent/memory/file_memory.py:27-485]().
*   **Configuration**: `FileMemoryConfig` [entity/configs/node/memory.py:193-223]().
    *   `index_path`: Mandatory path to store the index JSON file [docs/user_guide/en/modules/memory.md:104]().
    *   `file_sources`: A list of `FileSourceConfig` [entity/configs/node/memory.py:94-155]() entries specifying paths, file type filters, and recursion options [docs/user_guide/en/modules/memory.md:104]().
    *   `embedding`: Optional `EmbeddingConfig` for vectorizing file content.
*   **Indexing**: Scans specified files, chunks their content (default 500 chars, 50 overlap), embeds each chunk, and persists the index as JSON with `file_metadata` [docs/user_guide/en/modules/memory.md:105]().
*   **Retrieval**: Uses FAISS cosine similarity to retrieve relevant file chunks based on a query embedding [runtime/node/agent/memory/file_memory.py:147-151]().
*   **Write**: `FileMemory` is read-only; `update()` is a no-op [runtime/node/agent/memory/file_memory.py:164-170]().
*   **Maintenance**: `load()` checks file hashes and rebuilds the index if changes are detected [docs/user_guide/en/modules/memory.md:106]().

### 2.3 BlackboardMemory

*   **Purpose**: Lightweight append-only log, useful for broadcast boards and pipeline debugging [docs/user_guide/en/modules/memory.md:50]().
*   **Implementation**: `runtime/node/agent/memory/blackboard_memory.py`.
*   **Configuration**: `BlackboardMemoryConfig` [entity/configs/node/memory.py:227-257]().
    *   `memory_path`: Optional path for persistence.
    *   `max_items`: Maximum number of items to retain.
*   **Retrieval**: Returns the latest `top_k` entries, ordered by time [docs/user_guide/en/modules/memory.md:109]().
*   **Write**: `update()` appends the latest snapshot (input/output blocks, attachments, previews). No embeddings are generated, so retrieval is purely recency-based [docs/user_guide/en/modules/memory.md:110]().

### 2.4 Mem0Memory (Cloud Memory)

*   **Purpose**: Production-grade memory, cross-session persistence, and multi-agent memory sharing [docs/user_guide/en/modules/memory.md:51]().
*   **Implementation**: `runtime/node/agent/memory/mem0_memory.py` [runtime/node/agent/memory/mem0_memory.py:41-199]().
*   **Configuration**: `Mem0MemoryConfig` [entity/configs/node/memory.py:261-291]().
    *   `api_key`: Required API key from [app.mem0.ai](https://app.mem0.ai) [docs/user_guide/en/modules/memory.md:115]().
    *   `user_id`, `agent_id`, `org_id`, `project_id`: Optional parameters for scoping memories [docs/user_guide/en/modules/memory.md:115]().
*   **Entity Scoping**: `user_id` and `agent_id` are independent dimensions. When both are configured, retrieval uses an OR filter (`{"OR": [{"user_id": ...}, {"agent_id": ...}]}`) to search across both scopes [docs/user_guide/en/modules/memory.md:116](). If neither is configured, it falls back to using the `agent_role` as `agent_id` [tests/test_mem0_memory.py:107-117]().
*   **Retrieval**: Uses Mem0's server-side semantic search. `top_k` and `similarity_threshold` from `MemoryAttachmentConfig` are passed to the Mem0 API [runtime/node/agent/memory/mem0_memory.py:117-123]().
*   **Write**: `update()` sends *only user input* (as `role: "user"` messages) to Mem0 via the SDK. Assistant output is excluded to prevent noise memories from the LLM's responses [docs/user_guide/en/modules/memory.md:118](). It also cleans ChatDev pipeline headers from the text to ensure clean conversational input for Mem0's extraction LLM [runtime/node/agent/memory/mem0_memory.py:191-199]().
*   **Persistence**: Fully cloud-managed. `load()` and `save()` are no-ops [runtime/node/agent/memory/mem0_memory.py:67-73](). Memories persist across runs and sessions automatically [docs/user_guide/en/modules/memory.md:119]().
*   **Dependencies**: Requires the `mem0ai` package (`pip install mem0ai`) [docs/user_guide/en/modules/memory.md:120]().

An example of Mem0 memory configuration in a workflow:
```yaml
memory:
  - name: mem0_store
    type: mem0
    config:
      api_key: ${MEM0_API_KEY}
      user_id: project-user-123
      agent_id: writer-agent
```
[yaml_instance/demo_mem0_memory.yaml:34-40]()

Sources:
- [docs/user_guide/en/modules/memory.md:46-51]()
- [docs/user_guide/en/modules/memory.md:95-120]()
- [entity/configs/node/memory.py:1-533]()
- [entity/configs/node/memory.py:94-155]()
- [entity/configs/node/memory.py:159-189]()
- [entity/configs/node/memory.py:193-223]()
- [entity/configs/node/memory.py:227-257]()
- [entity/configs/node/memory.py:261-291]()
- [runtime/node/agent/memory/builtin_stores.py:16-48]()
- [runtime/node/agent/memory/file_memory.py:27-485]()
- [runtime/node/agent/memory/file_memory.py:147-151]()
- [runtime/node/agent/memory/file_memory.py:164-170]()
- [runtime/node/agent/memory/mem0_memory.py:41-199]()
- [runtime/node/agent/memory/mem0_memory.py:67-73]()
- [runtime/node/agent/memory/mem0_memory.py:117-123]()
- [runtime/node/agent/memory/mem0_memory.py:191-199]()
- [runtime/node/agent/memory/simple_memory.py:22-294]()
- [runtime/node/agent/memory/simple_memory.py:72-91]()
- [tests/test_mem0_memory.py:107-117]()
- [tests/test_memory_embedding_consistency.py:36-62]()
- [yaml_instance/demo_mem0_memory.yaml:34-40]()

## 3. Embedding Configuration

The `EmbeddingConfig` [entity/configs/node/memory.py:29-35]() defines how text is converted into vector embeddings for similarity search.

*   **Fields**: `provider`, `model`, `api_key`, `base_url`, `params` [docs/user_guide/en/modules/memory.md:121]().
*   **Providers**:
    *   `openai`: Uses the official OpenAI client. `base_url` can be overridden for compatibility layers [docs/user_guide/en/modules/memory.md:123-124]().
    *   `local`: Expects `params.model_path` and depends on the `sentence-transformers` library [docs/user_guide/en/modules/memory.md:125]().
*   **Parameters**: `params` can include `use_chunking`, `chunk_strategy`, `max_length`, etc. [docs/user_guide/en/modules/memory.md:124]().
*   **Dynamic Fallback**: The `OpenAIEmbedding` class dynamically updates its `_fallback_dim` based on the dimension of successful embedding calls. If an API call fails, it returns a zero-vector matching the last known successful dimension [tests/test_memory_embedding_consistency.py:104-157](). This ensures dimension consistency during retrieval even if some embedding calls fail.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Embedding Configuration] --> B[Text Preprocessing]
        B --> C[Embedding Generation]
        C --> D[Vector Storage/Retrieval]
    end

    subgraph "Code Entity Space"
        EmbeddingConfig[entity/configs/node/memory.py::EmbeddingConfig]
        EmbeddingFactory[runtime/node/agent/memory/embedding.py::EmbeddingFactory]
        EmbeddingBase[runtime/node/agent/memory/embedding.py::EmbeddingBase]
        OpenAIEmbedding[runtime/node/agent/memory/embedding.py::OpenAIEmbedding]
        LocalEmbedding[runtime/node/agent/memory/embedding.py::LocalEmbedding]
        MemoryBase[runtime/node/agent/memory/memory_base.py::MemoryBase]

        EmbeddingConfig -- "Instantiated by" --> EmbeddingFactory
        EmbeddingFactory -- "Creates" --> OpenAIEmbedding
        EmbeddingFactory -- "Creates" --> LocalEmbedding
        OpenAIEmbedding -- "Inherits from" --> EmbeddingBase
        LocalEmbedding -- "Inherits from" --> EmbeddingBase
        EmbeddingBase -- "get_embedding(text)" --> MemoryBase

        EmbeddingBase -- "_preprocess_text()" --> Preprocessing
        EmbeddingBase -- "_chunk_text()" --> Chunking
        OpenAIEmbedding -- "client.embeddings.create()" --> OpenAI_API[OpenAI API]
        LocalEmbedding -- "SentenceTransformer.encode()" --> Local_Model[Local Model]
        MemoryBase -- "Uses embeddings for" --> FAISS_Index[FAISS Index]
    end

    A -- "YAML `embedding` section" --> EmbeddingConfig
    C -- "Calls get_embedding()" --> EmbeddingBase
    D -- "Used by SimpleMemory, FileMemory" --> MemoryBase
```
Title: Embedding Subsystem Data Flow
Sources:
- [docs/user_guide/en/modules/memory.md:121-125]()
- [entity/configs/node/memory.py:29-35]()
- [runtime/node/agent/memory/embedding.py:1-194]()
- [tests/test_memory_embedding_consistency.py:104-157]()

## 4. Memory Retrieval and Update Stages

The interaction between agents and memory stores is managed through distinct retrieval and update stages.

### 4.1 Retrieval

When an agent node is executing, the `MemoryManager` checks the `retrieve_stage` defined in each `MemoryAttachmentConfig` [docs/user_guide/en/modules/memory.md:58-59](). If the current execution stage matches one specified in `retrieve_stage` (or if `retrieve_stage` is empty), and `read` is `true`, the `retrieve()` method of the corresponding `MemoryBase` implementation is called.

The `retrieve()` method typically:
1.  Takes the agent's current query (`MemoryContentSnapshot`) [runtime/node/agent/memory/memory_base.py:101-105]() and parameters like `top_k` and `similarity_threshold`.
2.  Generates an embedding for the query (if the memory store uses vector search).
3.  Searches its internal storage (e.g., FAISS index for `SimpleMemory` and `FileMemory`, or Mem0 API for `Mem0Memory`) for relevant `MemoryItem`s.
4.  Returns a list of `MemoryItem`s that meet the criteria.
These retrieved items are then formatted and injected into the agent's prompt as "===== Related Memories =====" [docs/user_guide/en/modules/memory.md:86]().

### 4.2 Update

After an agent node completes its execution, the `MemoryManager` iterates through its `MemoryAttachmentConfig`s again. For attachments where `write` is `true`, the `update()` method of the `MemoryBase` implementation is called [docs/user_guide/en/modules/memory.md:87-88]().

The `update()` method typically:
1.  Receives a `MemoryWritePayload` [runtime/node/agent/memory/memory_base.py:107-111]() containing the agent's inputs and outputs.
2.  Processes this payload to extract key information.
3.  Creates new `MemoryItem`s or updates existing ones in its internal storage.
4.  For persistent stores like `SimpleMemory` and `FileMemory`, `save()` is called to write changes to disk. `Mem0Memory` handles persistence automatically on the cloud side.

Sources:
- [docs/user_guide/en/modules/memory.md:58-59]()
- [docs/user_guide/en/modules/memory.md:86-88]()
- [runtime/node/agent/memory/memory_base.py:101-105]()
- [runtime/node/agent/memory/memory_base.py:107-111]()

## 5. Memory Tests

The codebase includes tests to ensure the robustness and consistency of the memory subsystem, particularly concerning embedding dimensions and Mem0 integration.

### 5.1 Embedding Consistency Tests

`tests/test_memory_embedding_consistency.py` [tests/test_memory_embedding_consistency.py:1-157]() verifies that memory stores handle embeddings with varying dimensions gracefully.

*   **Mixed Dimensions**: `test_mixed_dimensions_does_not_crash()` [tests/test_memory_embedding_consistency.py:36-62]() ensures that `SimpleMemory` does not crash when encountering memory items with embedding dimensions different from the query embedding. It filters out invalid items and only processes those with matching dimensions.
*   **Consistent Dimensions**: `test_all_same_dimension_returns_results()` [tests/test_memory_embedding_consistency.py:63-82]() confirms that all items are considered when their embeddings match the expected dimension.
*   **Wrong Dimensions**: `test_all_wrong_dimension_returns_empty()` [tests/test_memory_embedding_consistency.py:83-102]() verifies that if all stored embeddings have incorrect dimensions, retrieval returns an empty list.
*   **Dynamic Fallback**: `TestOpenAIEmbeddingDynamicFallback` [tests/test_memory_embedding_consistency.py:104-157]() checks that `OpenAIEmbedding` correctly updates its fallback dimension after a successful API call and uses this dimension for zero-vector fallbacks during subsequent failures.

### 5.2 Mem0 Memory Tests

`tests/test_mem0_memory.py` [tests/test_mem0_memory.py:1-451]() covers the functionality of `Mem0Memory`.

*   **Scoping**: Tests verify that `retrieve()` correctly passes `agent_id`, `user_id`, or an `OR` filter (when both are present) to the Mem0 client's `search()` method [tests/test_mem0_memory.py:49-106](). It also confirms the fallback to `agent_role` if no IDs are configured [tests/test_mem0_memory.py:107-117]().
*   **Edge Cases**: Checks for empty queries returning empty results without API calls [tests/test_mem0_memory.py:118-127]() and graceful handling of API errors [tests/test_mem0_memory.py:128-137]().
*   **Parameters**: Ensures `top_k` and `similarity_threshold` are correctly forwarded to the Mem0 API [tests/test_mem0_memory.py:138-178]().

Sources:
- [tests/test_mem0_memory.py:1-451]()
- [tests/test_mem0_memory.py:49-106]()
- [tests/test_mem0_memory.py:107-117]()
- [tests/test_mem0_memory.py:118-127]()
- [tests/test_mem0_memory.py:128-137]()
- [tests/test_mem0_memory.py:138-178]()
- [tests/test_memory_embedding_consistency.py:1-157]()
- [tests/test_memory_embedding_consistency.py:36-62]()
- [tests/test_memory_embedding_consistency.py:63-82]()
- [tests/test_memory_embedding_consistency.py:83-102]()
- [tests/test_memory_embedding_consistency.py:104-157]()

---

