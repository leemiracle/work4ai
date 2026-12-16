<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 11 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fern/docs/pages/api-reference/api-reference.mdx](fern/docs/pages/api-reference/api-reference.mdx)
- [fern/docs/pages/api-reference/sdks.mdx](fern/docs/pages/api-reference/sdks.mdx)
- [private_gpt/components/chat/models/chat_config_models.py](private_gpt/components/chat/models/chat_config_models.py)
- [private_gpt/components/embedding/embedding_component.py](private_gpt/components/embedding/embedding_component.py)
- [private_gpt/components/engines/chat/async_chat_engine.py](private_gpt/components/engines/chat/async_chat_engine.py)
- [private_gpt/components/engines/chat/chat_engine.py](private_gpt/components/engines/chat/chat_engine.py)
- [private_gpt/components/llm/llm_component.py](private_gpt/components/llm/llm_component.py)
- [private_gpt/components/node_store/node_store_component.py](private_gpt/components/node_store/node_store_component.py)
- [private_gpt/events/models/_content_blocks.py](private_gpt/events/models/_content_blocks.py)
- [private_gpt/server/embeddings/embeddings_router.py](private_gpt/server/embeddings/embeddings_router.py)
- [private_gpt/server/health/health_router.py](private_gpt/server/health/health_router.py)
- [private_gpt/server/ingest/ingest_router.py](private_gpt/server/ingest/ingest_router.py)
- [private_gpt/server/ingest/ingest_service.py](private_gpt/server/ingest/ingest_service.py)
- [private_gpt/settings/settings.py](private_gpt/settings/settings.py)
- [settings.yaml](settings.yaml)
- [tests/engines/test_async_chat_engine.py](tests/engines/test_async_chat_engine.py)
- [tests/models/anthropic/openapi_drift_whitelist.json](tests/models/anthropic/openapi_drift_whitelist.json)
- [tests/models/anthropic/registry.py](tests/models/anthropic/registry.py)
- [tests/server/ingest/test_ingest_routes.py](tests/server/ingest/test_ingest_routes.py)

</details>



## Purpose and Scope
This wiki page establishes precise definitions for codebase-specific terms, domain concepts, architectural abstractions, and internal jargon used throughout the PrivateGPT repository. Each entry details the technical role, data structures, and underlying implementation components referenced across the API layer, chat engine, ingestion pipelines, and tool runtimes.

---

## 1. Data, Storage & Ingestion Terms

### Artifact
An **Artifact** represents a distinct logical document, unit of content, or file slice ingested into the system under a specific collection [private_gpt/server/ingest/ingest_router.py:85-94](). Managed by `IngestService` [private_gpt/server/ingest/ingest_service.py:31-60]() and indexed via `VectorArtifactIndex`, artifacts allow fine-grained tracking, deletion, and vector index population per source file or raw text snippet.

### Collection
A **Collection** is a namespace grouping multiple related artifacts together for isolation, vector search scoping, and node storage management [private_gpt/server/ingest/ingest_router.py:95-101]() [private_gpt/settings/settings.py:143-144](). Collections provide the top-level partitioning key in vector databases like Qdrant.

### Multitenancy
**Multitenancy** defines how data separation is enforced across multiple users or tenants within the vector store and document stores [private_gpt/settings/settings.py:137-145](). PrivateGPT supports logical multitenancy (`logical`), where tenancy separation is maintained via collection naming and metadata filters.

### Docling
**Docling** is an advanced document conversion and parsing backend used for parsing complex layouts, tables, and hybrid PDFs [private_gpt/settings/settings.py:157-163](). Configured via `docling` settings blocks, it interacts either via local bindings or a remote Docling API service (`api_base`) to convert raw binaries into clean markdown or text nodes.

```mermaid
graph TD
    Client["ClientRequest"] -->|"/v1/artifacts"| IngestRouter["private_gpt/server/ingest/ingest_router.py"]
    IngestRouter -->|Validate IngestBody| IngestService["private_gpt/server/ingest/ingest_service.py"]
    IngestService -->|Make Index| VectorIndex["VectorArtifactIndex"]
    VectorIndex -->|Store Nodes| VectorStore["VectorStoreComponent"]
    VectorIndex -->|Store Metadata| NodeStore["NodeStoreComponent"]

    subgraph "Data Storage Space"
        VectorStore
        NodeStore
    end
```
*Diagram 1: Artifact & Collection Processing Flow from API to Storage*

Sources:
- `private_gpt/server/ingest/ingest_router.py`
- `private_gpt/server/ingest/ingest_service.py`
- `private_gpt/settings/settings.py`

---

## 2. Chat Engine & Execution Terms

### Interceptor Phase
An **Interceptor Phase** defines a specific execution hook in the chat loop lifecycle where request or response payloads are intercepted, inspected, or mutated (e.g., system prompt injection, document preprocessing, tool schema coercion) [private_gpt/components/engines/chat/models/chat_phase.py]() [private_gpt/components/engines/chat/async_chat_engine.py:48-72]().

### Content Block
A **Content Block** represents a granular typed segment of a message or event stream (such as `TextBlock`, `ToolUseBlock`, `ToolResultBlock`, `ThinkingBlock`) [private_gpt/events/models/_content_blocks.py:51-60](). Content blocks standardize how text deltas, citations, and tool interactions are serialized over Server-Sent Events (SSE).

### Checkpoint
A **Checkpoint** (`_IterationCheckpoint` / `AsyncChatCheckpoint`) is an immutable snapshot of chat execution state (`ChatInputState`, `ChatRuntimeState`, iteration counts, and pending async tool execution payloads) used to pause, persist, and resume long-running or asynchronous chat loops [private_gpt/components/engines/chat/async_chat_engine.py:161-191]().

### ChatStatus
**ChatStatus** tracks the active phase of a chat execution task (e.g., running, waiting for tools, completed, or failed), enabling asynchronous workers and event orchestrators to manage job lifecycles [private_gpt/components/engines/chat/models/chat_state.py:79]() [private_gpt/components/engines/chat/async_chat_engine.py:78-80]().

```mermaid
graph TD
    Start["RunStart"] --> CheckpointStart["AsyncChatCheckpoint:START"]
    CheckpointStart --> Iteration["RunIteration"]
    Iteration --> InterceptorPhase["InterceptorPhase: Request/Response"]
    InterceptorPhase --> LLMCall["LLM Inference Call"]
    LLMCall --> CheckpointTools["AsyncChatCheckpoint:TOOLS"]
    CheckpointTools -->|Pending Tools| Waiting["Status: WAITING"]
    Waiting -->|Tools Resolved| Resume["Resume Execution"]
    Resume --> Iteration

    subgraph "Execution Space"
        AsyncEngine["private_gpt/components/engines/chat/async_chat_engine.py"]
        ChatState["private_gpt/components/engines/chat/models/chat_state.py"]
    end
```
*Diagram 2: Chat Execution Engine Interceptor Pipeline and Checkpoint Flow*

Sources:
- `private_gpt/components/engines/chat/async_chat_engine.py`
- `private_gpt/components/engines/chat/models/chat_state.py`
- `private_gpt/events/models/_content_blocks.py`

---

## 3. Models & Discovery Terms

### Auto-Discovery
**Auto-Discovery** is the automated runtime inspection of an OpenAI-compatible inference server's `/v1/models` endpoint to discover available LLM and embedding models without manual static configuration [private_gpt/components/llm/llm_component.py:46-58]() [private_gpt/components/embedding/embedding_component.py:32-47](). Handled by `LLMComponent` and `EmbeddingComponent`, it dynamically populates registries during bootstrap.

### Warm Profile
A **Warm Profile** refers to pre-initialized model instances, tokenizer functions, and factory bindings held in memory (`LLMRegistry` / `EmbeddingRegistry`) to eliminate cold-start latency during inference requests [private_gpt/components/llm/llm_component.py:70-93]().

Sources:
- `private_gpt/components/llm/llm_component.py`
- `private_gpt/components/embedding/embedding_component.py`

---

## 4. Tools, Skills & Interoperability Terms

### Primitive
A **Primitive** refers to core capability endpoints (such as vector search, raw text extraction, or chunk retrieval) exposed under `/v1/primitives/*` routers that provide foundational building blocks for higher-level agentic workflows.

### Skill
A **Skill** represents a modular capability package consisting of parsing instructions, validation rules, and schema definitions that can be dynamically loaded or injected into chat execution loops to guide assistant behavior.

### MCP (Model Context Protocol)
**MCP** is an open protocol standard integrated into PrivateGPT (`private_gpt/server/mcp/`) allowing the connection of local or remote MCP servers to expose tools, resources, and prompts directly to the chat engine [private_gpt/components/chat/models/chat_config_models.py:31]().

### Tool Runtime & Execution
The **Tool Runtime** manages the sandbox environment, argument serialization, and secure execution of tools (such as bash execution, code interpreters, or database queries). `ToolExecutionMetadata` serializes function arguments and rebuild callables across task boundaries [private_gpt/components/chat/models/chat_config_models.py:123-176]().

### Stateful vs. Stateless Task
- **Stateful Task**: Background tasks (Celery/Arq) that maintain persistent execution state, leased resources, and checkpoint records across worker restarts.
- **Stateless Task**: Ephemeral execution tasks that process inputs synchronously or within a single transaction without persisting intermediate checkpoints.

### Drift Whitelist
The **Drift Whitelist** (`tests/models/anthropic/openapi_drift_whitelist.json`) is a validation exception file used during CI test suites to permit intentional schema differences or extensions between PrivateGPT's generated OpenAPI specification and the strict Anthropic API reference specification.

Sources:
- `private_gpt/components/chat/models/chat_config_models.py`
- `tests/models/anthropic/openapi_drift_whitelist.json`