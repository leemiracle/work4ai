<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · extra page Vector Query Services · fetched 2026-11-16 -->

# Vector Query Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_query/conftest.py](tests/unit/test_query/conftest.py)
- [tests/unit/test_query/test_doc_embeddings_milvus_query.py](tests/unit/test_query/test_doc_embeddings_milvus_query.py)
- [tests/unit/test_query/test_doc_embeddings_pinecone_query.py](tests/unit/test_query/test_doc_embeddings_pinecone_query.py)
- [tests/unit/test_query/test_graph_embeddings_milvus_query.py](tests/unit/test_query/test_graph_embeddings_milvus_query.py)
- [tests/unit/test_query/test_graph_embeddings_pinecone_query.py](tests/unit/test_query/test_graph_embeddings_pinecone_query.py)
- [tests/unit/test_reliability/test_null_embedding_protection.py](tests/unit/test_reliability/test_null_embedding_protection.py)
- [tests/unit/test_storage/conftest.py](tests/unit/test_storage/conftest.py)
- [tests/unit/test_storage/test_doc_embeddings_milvus_storage.py](tests/unit/test_storage/test_doc_embeddings_milvus_storage.py)
- [tests/unit/test_storage/test_doc_embeddings_pinecone_storage.py](tests/unit/test_storage/test_doc_embeddings_pinecone_storage.py)
- [tests/unit/test_storage/test_graph_embeddings_milvus_storage.py](tests/unit/test_storage/test_graph_embeddings_milvus_storage.py)
- [tests/unit/test_storage/test_graph_embeddings_pinecone_storage.py](tests/unit/test_storage/test_graph_embeddings_pinecone_storage.py)
- [trustgraph-flow/trustgraph/query/doc_embeddings/milvus/service.py](trustgraph-flow/trustgraph/query/doc_embeddings/milvus/service.py)
- [trustgraph-flow/trustgraph/query/doc_embeddings/pinecone/service.py](trustgraph-flow/trustgraph/query/doc_embeddings/pinecone/service.py)
- [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py](trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py)
- [trustgraph-flow/trustgraph/query/graph_embeddings/milvus/service.py](trustgraph-flow/trustgraph/query/graph_embeddings/milvus/service.py)
- [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py](trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py)
- [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py](trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py)
- [trustgraph-flow/trustgraph/query/row_embeddings/qdrant/service.py](trustgraph-flow/trustgraph/query/row_embeddings/qdrant/service.py)
- [trustgraph-flow/trustgraph/storage/doc_embeddings/qdrant/write.py](trustgraph-flow/trustgraph/storage/doc_embeddings/qdrant/write.py)
- [trustgraph-flow/trustgraph/storage/graph_embeddings/qdrant/write.py](trustgraph-flow/trustgraph/storage/graph_embeddings/qdrant/write.py)
- [trustgraph-flow/trustgraph/storage/row_embeddings/qdrant/write.py](trustgraph-flow/trustgraph/storage/row_embeddings/qdrant/write.py)

</details>



## Purpose and Scope

Vector Query Services in TrustGraph manage similarity search and retrieval operations on vector embeddings stored in diverse vector database backends. These services primarily support:

- **GraphEmbeddingsQueryService**: Processes queries with vector inputs and returns a list of matched graph entities encapsulated as `EntityMatch` objects.
- **DocumentEmbeddingsQueryService**: Accepts vector queries and yields arrays of matching document chunk identifiers wrapped in `ChunkMatch` objects.

Implementations exist for the major vector stores supported by TrustGraph:

- **Qdrant**: Asynchronous queries using the `QdrantClient`, employing off-thread execution (`asyncio.to_thread`) for non-blocking collection existence checks and point queries.
- **Pinecone**: Queries use either the standard Pinecone HTTP client or the gRPC client (`PineconeGRPC`), with API features to verify index presence.
- **Milvus**: Direct use of wrapper APIs `EntityVectors` and `DocVectors` provide nearest neighbor search capabilities.

This enables a backend-agnostic interface layer for retrieval of both graph and document embeddings, facilitating smooth integration with TrustGraph’s RAG (Retrieval Augmented Generation) pipelines.

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py:1-42](), [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py:1-42](), [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py:24-44](), [trustgraph-flow/trustgraph/query/doc_embeddings/milvus/service.py:20-33]()

---

## Architecture and Code Entity Mapping

The vector querying system connects TrustGraph’s high-level RAG workflows to backend-specific implementations by subclassing abstract base query services. The architecture clearly separates concerns of data source abstraction, backend-specific API usage, and vector search logic.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RAG["DocumentRagAndGraphRagWorkflows"]
    end

    subgraph "CodeEntitySpace"
        DocBase["DocumentEmbeddingsQueryService<br/>trustgraph/base/document_embeddings_query_service.py"]
        GraphBase["GraphEmbeddingsQueryService<br/>trustgraph/base/graph_embeddings_query_service.py"]
        
        QdrantDoc["Processor<br/>trustgraph/query/doc_embeddings/qdrant/service.py"]
        QdrantGraph["Processor<br/>trustgraph/query/graph_embeddings/qdrant/service.py"]
        
        PineconeDoc["Processor<br/>trustgraph/query/doc_embeddings/pinecone/service.py"]
        PineconeGraph["Processor<br/>trustgraph/query/graph_embeddings/pinecone/service.py"]
        
        MilvusDoc["Processor<br/>trustgraph/query/doc_embeddings/milvus/service.py"]
        MilvusGraph["Processor<br/>trustgraph/query/graph_embeddings/milvus/service.py"]
    end

    RAG -->|invokes| DocBase
    RAG -->|invokes| GraphBase

    DocBase -->|subclassedBy| QdrantDoc
    DocBase -->|subclassedBy| PineconeDoc
    DocBase -->|subclassedBy| MilvusDoc

    GraphBase -->|subclassedBy| QdrantGraph
    GraphBase -->|subclassedBy| PineconeGraph
    GraphBase -->|subclassedBy| MilvusGraph
```

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py:22-40](), [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py:22-42](), [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py:24-44](), [trustgraph-flow/trustgraph/query/doc_embeddings/milvus/service.py:20-33]()

---

## Collection Naming Conventions

To maintain multi-tenancy isolation and to facilitate diverse embedding dimensions, collection/index names combine workspace, collection identifiers, and embedding vector dimensionality as suffixes. This consistent pattern is applied across Qdrant and Pinecone backends.

| Service Type       | Backend | Naming Formula                    | Example                                 | Code Reference                           |
|--------------------|---------|---------------------------------|---------------------------------------|----------------------------------------|
| Graph Embeddings   | Qdrant  | `t_{workspace}_{collection}_{dim}` | `t_workspace1_entities_768`           | [graph_embeddings/qdrant/service.py:57]() |
| Document Embeddings| Qdrant  | `d_{workspace}_{collection}_{dim}` | `d_workspace1_chunks_768`              | [doc_embeddings/qdrant/service.py:52]() |
| Graph Embeddings   | Pinecone| `t-{workspace}-{collection}-{dim}` | `t-workspace1-entities-768`           | [graph_embeddings/pinecone/service.py:73]() |
| Document Embeddings| Pinecone| `d-{workspace}-{collection}-{dim}` | `d-workspace1-chunks-768`              | [doc_embeddings/pinecone/service.py:66]() |
| Graph/Document Embeddings | Milvus  | Abstracted internally by `EntityVectors` / `DocVectors` | Managed within vector store wrapper APIs | [graph_embeddings/milvus/service.py:32](), [doc_embeddings/milvus/service.py:32]() |

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py:57](), [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py:52](), [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py:73](), [trustgraph-flow/trustgraph/query/doc_embeddings/pinecone/service.py:66]()

---

## Graph Embeddings De-duplication Strategy

Graph embeddings queries may return multiple vectors linked to the same entity URI or literal because of overlapping representations or update cycles. To ensure the vector query components respond with unique entities, the following strategy is employed:

1. **Over-fetching**: Query twice the requested number of results (`msg.limit * 2`) to compensate for duplicates.
2. **Entity Tracking**: Use a Python `set` to track seen entity strings during result parsing.
3. **Score Preservation**: Since results are similarity-ordered, the first occurrence of an entity is retained with the highest score.
4. **Term Construction**: Strings representing HTTP URIs are converted to RDF `IRI` typed terms; others become `LITERAL` terms, using the `create_value()` method.

This approach ensures clients receive a compact, scored array of distinct entities.

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py:66-95](), [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py:82-108]()

---

## Backend Implementation Details

### Qdrant Implementation

- **Setup**: The `Processor` classes for both graph and document queries resolve configuration parameters including URI and API key through a common `resolve_qdrant_config` helper [graph_embeddings/qdrant/service.py:29-31]().

- **Query Execution**: Both implementations check for the existence of the target collection asynchronously using `asyncio.to_thread(self.qdrant.collection_exists, collection)` to avoid blocking. Vector queries are then issued with payload retrieval enabled.

- **Response Processing**:
  - Graph embeddings interpret returned points’ payload to extract `entity` strings, apply de-duplication, and map to typed `Term`s (`IRI` or `LITERAL`).
  - Document embeddings map returned points’ `chunk_id` payloads directly to `ChunkMatch` objects.

- **Collection Naming**: Collections prepend a single-letter prefix ("t" for graph, "d" for document), followed by workspace, user-defined collection name, and vector dimension to form a unique Qdrant collection name [graph_embeddings/qdrant/service.py:57](), [doc_embeddings/qdrant/service.py:52]().

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py:22-103](), [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py:22-80]()

---

### Pinecone Implementation

- **Setup**: The `Processor` accepts API key and optional URL parameters, with fallback to environment variables, and initializes either the HTTP or gRPC Pinecone client [graph_embeddings/pinecone/service.py:26-43]().

- **Index Validation**: Before querying, the service calls `self.pinecone.has_index(index_name)` to ensure the target index exists, returning an empty result if it does not.

- **Query Execution & Response**:
  - Queries request up to `msg.limit * 2` results for graph embeddings to handle de-duplication, while document embeddings retrieve exactly `msg.limit` results.
  - Metadata fields `entity` (graph) or `chunk_id` (document) are extracted from match responses and assembled into `EntityMatch` or `ChunkMatch` results.

- **Collection Naming**: Uses hyphens as delimiters with "t" or "d" prefixes for graph and document embeddings respectively.

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py:24-111](), [trustgraph-flow/trustgraph/query/doc_embeddings/pinecone/service.py:23-92]()

---

### Milvus Implementation

- **Wrapper Utilization**: Queries delegate to specialized wrapper classes (`EntityVectors` for graph and `DocVectors` for documents) which abstract Milvus API interactions.

- **Similarity Scoring**: Milvus returns distances which are converted into similarity scores by subtracting from 1.0 to maintain consistent scoring semantics.

- **Collection Handling**: Collection namespace management and further metadata extraction are internal to these wrappers; the query processor primarily adapts their results into schema objects.

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/milvus/service.py:20-83](), [trustgraph-flow/trustgraph/query/doc_embeddings/milvus/service.py:20-65]()

---

## Data Flow and Execution Sequence

The sequence below illustrates the interaction when a `DocumentRag` component initiates a document embeddings vector query via the Qdrant backed service.

```mermaid
sequenceDiagram
    participant RagClient as "DocumentRagProcessor<br/>trustgraph/query/doc_embeddings/qdrant/service.py"
    participant QuerySvc as "DocumentEmbeddingsQueryService<br/>trustgraph/base/document_embeddings_query_service.py"
    participant QdrantProc as "Processor<br/>trustgraph/query/doc_embeddings/qdrant/service.py"
    participant QClient as "QdrantClient"

    RagClient->>QuerySvc: query_document_embeddings(workspace, msg)
    QuerySvc->>QdrantProc: query_document_embeddings(workspace, msg)
    QdrantProc->>QdrantProc: Determine dim and collection "d_{workspace}_{collection}_{dim}"
    QdrantProc->>QClient: collection_exists(collection)
    QClient-->>QdrantProc: True
    QdrantProc->>QClient: query_points(collection_name, query=vector, limit=msg.limit)
    QClient-->>QdrantProc: QueryResponse(points)
    QdrantProc->>QdrantProc: Map points to list of ChunkMatch
    QdrantProc-->>QuerySvc: ChunkMatch[]
    QuerySvc-->>RagClient: ChunkMatch[]
```

Sources: [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py:43-80]()

---

## Summary Table of Vector Query Processors

| Service               | Backend | Processor Class | Module Path                                            |
|-----------------------|---------|-----------------|-------------------------------------------------------|
| Graph Embeddings Query | Qdrant  | `Processor`     | `trustgraph.query.graph_embeddings.qdrant.service`    |
| Document Embeddings Query | Qdrant  | `Processor`     | `trustgraph.query.doc_embeddings.qdrant.service`      |
| Graph Embeddings Query | Pinecone| `Processor`     | `trustgraph.query.graph_embeddings.pinecone.service`  |
| Document Embeddings Query | Pinecone| `Processor`     | `trustgraph.query.doc_embeddings.pinecone.service`    |
| Graph Embeddings Query | Milvus  | `Processor`     | `trustgraph.query.graph_embeddings.milvus.service`    |
| Document Embeddings Query | Milvus  | `Processor`     | `trustgraph.query.doc_embeddings.milvus.service`      |

Sources: [trustgraph-flow/trustgraph/query/graph_embeddings/qdrant/service.py:22](), [trustgraph-flow/trustgraph/query/doc_embeddings/qdrant/service.py:22](), [trustgraph-flow/trustgraph/query/graph_embeddings/pinecone/service.py:24](), [trustgraph-flow/trustgraph/query/doc_embeddings/pinecone/service.py:23](), [trustgraph-flow/trustgraph/query/graph_embeddings/milvus/service.py:20](), [trustgraph-flow/trustgraph/query/doc_embeddings/milvus/service.py:20]()

---

# End of 6.3.1 Vector Query Services

---

