<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 5 Ingestion & Retrieval (RAG) · fetched 2026-11-24 -->

# Ingestion & Retrieval (RAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/ingest/ingest_component.py](private_gpt/components/ingest/ingest_component.py)
- [private_gpt/components/ingest/transformations/vision_docs_transformations.py](private_gpt/components/ingest/transformations/vision_docs_transformations.py)
- [private_gpt/components/node_store/node_store_component.py](private_gpt/components/node_store/node_store_component.py)
- [private_gpt/server/chat/chat_service.py](private_gpt/server/chat/chat_service.py)
- [private_gpt/server/embeddings/embeddings_router.py](private_gpt/server/embeddings/embeddings_router.py)
- [private_gpt/server/health/health_router.py](private_gpt/server/health/health_router.py)
- [private_gpt/server/ingest/ingest_router.py](private_gpt/server/ingest/ingest_router.py)
- [private_gpt/server/ingest/ingest_service.py](private_gpt/server/ingest/ingest_service.py)
- [tests/server/ingest/test_ingest_routes.py](tests/server/ingest/test_ingest_routes.py)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the Retrieval-Augmented Generation (RAG) subsystem within PrivateGPT. This subsystem handles ingestion requests from the HTTP API [private_gpt/server/ingest/ingest_router.py:32-37], converts raw files or URIs into structured text nodes via parsing pipelines [private_gpt/components/ingest/ingest_component.py:46-61], indexes them in vector and node stores [private_gpt/components/node_store/node_store_component.py:80-88], and retrieves relevant context during chat execution [private_gpt/server/chat/chat_service.py:147-182].

For granular technical details, refer to the child pages:
- [Ingestion Pipeline & Scheduler](#5.1)
- [Readers & Document Parsing](#5.2)
- [Vector Store, Node Store & Artifact Index](#5.3)
- [Retrieval, Postprocessing & Citations](#5.4)

---

## 5.1 Ingestion Pipeline & Scheduler

The ingestion pipeline accepts various artifact types—such as base64-encoded files, remote URIs, and raw text—via the artifacts router [private_gpt/server/ingest/ingest_router.py:32-37,85-122]. The `IngestService` acts as the primary service coordinator, managing temporary files, invoking artifact initialization, and triggering vector population [private_gpt/server/ingest/ingest_service.py:30-96]. 

The underlying `IngestComponent` orchestrates hash-based deduplication, node retrieval from the node store, and transformation execution [private_gpt/components/ingest/ingest_component.py:46-90]. Depending on configuration, ingestion tasks can be executed synchronously or offloaded to background workers using configurable scheduling modes.

For details, see [Ingestion Pipeline & Scheduler](#5.1).

Sources:
- `private_gpt/server/ingest/ingest_service.py:30-96`
- `private_gpt/server/ingest/ingest_router.py:32-122`
- `private_gpt/components/ingest/ingest_component.py:46-90`

---

## 5.2 Readers & Document Parsing

PrivateGPT utilizes a flexible parsing subsystem to handle diverse document formats including text, HTML, email, delimited files, and hybrid PDFs. Document readers extract structural blocks, which are subsequently routed through transformation pipelines. 

Advanced processing capabilities include Docling-backed parsing, markdown transforms, and vision-based document extraction via `ExtractDocumentContentFromImage` [private_gpt/components/ingest/transformations/vision_docs_transformations.py:29-37], which leverages multimodal LLMs to transcribe page images when visual context is required [private_gpt/components/ingest/transformations/vision_docs_transformations.py:130-172].

For details, see [Readers & Document Parsing](#5.2).

Sources:
- `private_gpt/components/ingest/transformations/vision_docs_transformations.py:29-172`

---

## 5.3 Vector Store, Node Store & Artifact Index

Storage of ingested data is decoupled into vector stores for similarity search and node stores for rich metadata and structural graph traversal. The `NodeStoreComponent` manages index stores supporting multiple backend providers such as local simple stores and PostgreSQL-backed kv stores (`_postgres_index_store`) [private_gpt/components/node_store/node_store_component.py:41-68,80-88].

The `VectorArtifactIndex` coordinates the lifecycle of collections and artifacts, tying together embedding models, vector databases, and node persistence layers to ensure consistent indexing operations [private_gpt/server/ingest/ingest_service.py:49-64].

For details, see [Vector Store, Node Store & Artifact Index](#5.3).

Sources:
- `private_gpt/components/node_store/node_store_component.py:41-88`
- `private_gpt/server/ingest/ingest_service.py:49-64`

---

## 5.4 Retrieval, Postprocessing & Citations

Retrieval bridges the gap between user queries and stored vector representations. Semantic search primitives query the vector store to fetch candidate nodes, which are then passed through postprocessors to refine context window relevance. 

Synthesisers like tree-summarize aggregate retrieved context before generation. Finally, citation extraction logic parses output blocks to link responses back to original source metadata and document references [private_gpt/server/chat/chat_service.py:82-113].

For details, see [Retrieval, Postprocessing & Citations](#5.4).

Sources:
- `private_gpt/server/chat/chat_service.py:82-113`

---

## RAG Architecture & Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Ingest["User_Ingests_Document"]
        NL_Query["User_Submits_Chat_Query"]
    end

    subgraph "Code_Entity_Space"
        Router["IngestRouter /v1/artifacts/ingest\nprivate_gpt/server/ingest/ingest_router.py"]
        Service["IngestService\nprivate_gpt/server/ingest/ingest_service.py"]
        Component["IngestComponent\nprivate_gpt/components/ingest/ingest_component.py"]
        Vision["ExtractDocumentContentFromImage\nprivate_gpt/components/ingest/transformations/vision_docs_transformations.py"]
        NodeStore["NodeStoreComponent\nprivate_gpt/components/node_store/node_store_component.py"]
        ChatSvc["ChatService\nprivate_gpt/server/chat/chat_service.py"]
    end

    NL_Ingest --> Router
    Router --> Service
    Service --> Component
    Component --> Vision
    Component --> NodeStore
    NL_Query --> ChatSvc
    ChatSvc --> NodeStore
```

Sources:
- `private_gpt/server/ingest/ingest_router.py:32-122`
- `private_gpt/server/ingest/ingest_service.py:30-96`
- `private_gpt/components/ingest/ingest_component.py:46-90`
- `private_gpt/components/ingest/transformations/vision_docs_transformations.py:29-37`
- `private_gpt/components/node_store/node_store_component.py:80-88`
- `private_gpt/server/chat/chat_service.py:82-113`

---

