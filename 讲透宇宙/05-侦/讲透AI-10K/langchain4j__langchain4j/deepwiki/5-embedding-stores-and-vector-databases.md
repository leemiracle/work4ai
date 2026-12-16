<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 5 Embedding Stores and Vector Databases · fetched 2026-11-19 -->

# Embedding Stores and Vector Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/integrations/embedding-stores/index.md](docs/docs/integrations/embedding-stores/index.md)
- [docs/docs/integrations/embedding-stores/infinispan.md](docs/docs/integrations/embedding-stores/infinispan.md)
- [docs/docs/integrations/embedding-stores/milvus.md](docs/docs/integrations/embedding-stores/milvus.md)
- [docs/docs/integrations/embedding-stores/mongodb-atlas.md](docs/docs/integrations/embedding-stores/mongodb-atlas.md)
- [docs/docs/integrations/embedding-stores/opensearch.md](docs/docs/integrations/embedding-stores/opensearch.md)
- [docs/docs/integrations/embedding-stores/oracle.md](docs/docs/integrations/embedding-stores/oracle.md)
- [docs/docs/integrations/embedding-stores/pgvector.md](docs/docs/integrations/embedding-stores/pgvector.md)
- [docs/docs/integrations/embedding-stores/pinecone.md](docs/docs/integrations/embedding-stores/pinecone.md)
- [docs/docs/integrations/embedding-stores/qdrant.md](docs/docs/integrations/embedding-stores/qdrant.md)
- [docs/docs/integrations/embedding-stores/tablestore.md](docs/docs/integrations/embedding-stores/tablestore.md)
- [docs/docs/integrations/embedding-stores/vearch.md](docs/docs/integrations/embedding-stores/vearch.md)
- [docs/docs/integrations/embedding-stores/vespa.md](docs/docs/integrations/embedding-stores/vespa.md)
- [docs/docs/integrations/embedding-stores/weaviate.md](docs/docs/integrations/embedding-stores/weaviate.md)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java)
- [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java](langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverRemovalIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverRemovalIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetrieverTest.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java)
- [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreTest.java](langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreTest.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/Exceptions.java](langchain4j-core/src/main/java/dev/langchain4j/internal/Exceptions.java)
- [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java](langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/ExceptionsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/ExceptionsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/internal/RetryUtilsTest.java](langchain4j-core/src/test/java/dev/langchain4j/internal/RetryUtilsTest.java)
- [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java](langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java)
- [langchain4j/src/main/java/dev/langchain4j/service/ToolAwareRepromptExecutor.java](langchain4j/src/main/java/dev/langchain4j/service/ToolAwareRepromptExecutor.java)
- [langchain4j/src/test/java/dev/langchain4j/classification/EmbeddingModelTextClassifierIT.java](langchain4j/src/test/java/dev/langchain4j/classification/EmbeddingModelTextClassifierIT.java)
- [langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithDefaultValuesTest.java](langchain4j/src/test/java/dev/langchain4j/service/AiServicesWithToolsWithDefaultValuesTest.java)
- [langchain4j/src/test/java/dev/langchain4j/service/guardrail/AiServiceGuardrailTests.java](langchain4j/src/test/java/dev/langchain4j/service/guardrail/AiServiceGuardrailTests.java)
- [langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreRemovalIT.java](langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreRemovalIT.java)
- [langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreSerializedIT.java](langchain4j/src/test/java/dev/langchain4j/store/embedding/inmemory/InMemoryEmbeddingStoreSerializedIT.java)

</details>



This page documents the `EmbeddingStore` interface, common test infrastructure, and the various vector database integrations supported by LangChain4j. It covers how to store, search, and manage vector embeddings and their associated metadata.

For details on how embedding stores fit into the RAG pipeline, see [RAG (Retrieval Augmented Generation)](#3.5). For the models used to generate these embeddings, see [Core Abstractions and Interfaces](#2.2).

---

## The `EmbeddingStore` Interface

`EmbeddingStore<Embedded>` is the fundamental abstraction for vector databases in LangChain4j [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24-24](). While the generic type `Embedded` can be any object, it is almost exclusively used with `TextSegment` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:22-22]().

### Core Operations

The interface defines methods for single and batch ingestion, similarity search, and various removal strategies.

| Method | Description |
|---|---|
| `add(Embedding)` | Adds an embedding, returns a generated ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:31-31]() |
| `add(String id, Embedding)` | Adds an embedding with a specific ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:39-39]() |
| `add(Embedding, Embedded)` | Pairs an embedding with its source content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:48-48]() |
| `addAll(List<Embedding>, List<Embedded>)` | Batch ingestion of vectors and content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:65-69]() |
| `search(EmbeddingSearchRequest)` | Executes similarity search with optional filtering [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:143-143]() |
| `remove(String id)` | Deletes a single entry by ID [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:100-103]() |
| `removeAll(Filter)` | Deletes entries matching a metadata filter [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:121-123]() |
| `removeAll()` | Clears the entire store [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:128-130]() |

### Search and Results
Search is driven by `EmbeddingSearchRequest`, which encapsulates the query vector, `maxResults`, `minScore` threshold, and an optional `Filter` [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:133-143](). Results are returned as an `EmbeddingSearchResult` containing a list of `EmbeddingMatch` objects. Each match provides the relevance score, ID, vector, and original embedded content [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java:15-35]().

Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24-178](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java:15-70]()

---

## Data Flow and Architecture

The following diagram illustrates the lifecycle of data from initial ingestion to query-time retrieval, mapping natural language concepts to specific code entities.

**Diagram: Embedding Lifecycle and Search Flow**
```mermaid
flowchart LR
  subgraph Ingestion["Ingestion Phase"]
    TS["TextSegment\n(text + Metadata)"] --> EM["EmbeddingModel\n.embed(segment)"]
    EM --> V["Embedding\n(vector)"]
    V --> ES_ADD["EmbeddingStore\n.add(embedding, segment)"]
  end

  subgraph Storage["Vector Database Space"]
    ES_ADD --> VDB[("Vector Database\n(Weaviate, Milvus, PGVector, etc.)")]
  end

  subgraph Retrieval["Retrieval Phase"]
    Query["User Query\n(String)"] --> EM_Q["EmbeddingModel\n.embed(query)"]
    EM_Q --> QV["Embedding\n(query vector)"]
    ESR_BUILD["EmbeddingSearchRequest.builder()"] --> ESR["EmbeddingSearchRequest\n(queryEmbedding, filter)"]
    QV --> ESR
    ESR --> ES_SEARCH["EmbeddingStore\n.search(request)"]
    ES_SEARCH --> VDB
    VDB --> RES["EmbeddingSearchResult\nList of EmbeddingMatch"]
  end
```
Sources: [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingStore.java:24-143](), [langchain4j-core/src/main/java/dev/langchain4j/store/embedding/EmbeddingMatch.java:15-35]()

---

## Supported Implementations

LangChain4j supports over 30 vector database integrations [docs/docs/integrations/embedding-stores/index.md:7-44](). Each implementation handles metadata persistence and configuration uniquely.

| Store | Metadata | Filtering | Removal | Notable Class |
|---|---|---|---|---|
| **Weaviate** | ✅ | ✅ | ✅ | `WeaviateEmbeddingStore` |
| **Milvus** | ✅ | ✅ | ✅ | `MilvusEmbeddingStore` |
| **PGVector** | ✅ | ✅ | ✅ | `PgVectorEmbeddingStore` [docs/docs/integrations/embedding-stores/pgvector.md:28-28]() |
| **Pinecone** | ✅ | ✅ | ✅ | `PineconeEmbeddingStore` |
| **Elasticsearch** | ✅ | ✅ | ✅ | `ElasticsearchEmbeddingStore` |
| **OpenSearch** | ✅ | ✅ | ✅ | `OpenSearchEmbeddingStore` |
| **Chroma** | ✅ | ✅ | ✅ | `ChromaEmbeddingStore` |
| **Cassandra/AstraDB** | ✅ | | | `CassandraEmbeddingStore`, `AstraDbEmbeddingStore` |
| **Infinispan** | ✅ | ✅ | ✅ | `InfinispanEmbeddingStore` [docs/docs/integrations/embedding-stores/infinispan.md:22-22]() |
| **Oracle** | ✅ | ✅ | ✅ | `OracleEmbeddingStore` [docs/docs/integrations/embedding-stores/oracle.md:22-22]() |
| **MariaDB** | ✅ | ✅ | ✅ | `MariaDbEmbeddingStore` [docs/docs/integrations/embedding-stores/mariadb.md:22-22]() |
| **Hibernate** | ✅ | ✅ | ✅ | `HibernateEmbeddingStore` |
| **Qdrant** | ✅ | ✅ | ✅ | `QdrantEmbeddingStore` [docs/docs/integrations/embedding-stores/qdrant.md:22-22]() |
| **Vespa** | | | ✅ | `VespaEmbeddingStore` [docs/docs/integrations/embedding-stores/vespa.md:22-22]() |
| **Couchbase** | ✅ | | ✅ | `CouchbaseEmbeddingStore` |
| **Azure AI Search** | ✅ | ✅ | ✅ | `AzureAiSearchEmbeddingStore` [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java:30-30]() |
| **Azure Cosmos** | ✅ | | | `AzureCosmosDbEmbeddingStore` |
| **Coherence** | ✅ | ✅ | ✅ | `CoherenceEmbeddingStore` |
| **Tablestore** | ✅ | ✅ | ✅ | `TablestoreEmbeddingStore` [docs/docs/integrations/embedding-stores/tablestore.md:22-22]() |
| **MongoDB Atlas** | ✅ | ✅ | ✅ | `MongoDbAtlasEmbeddingStore` [docs/docs/integrations/embedding-stores/mongodb-atlas.md:22-22]() |
| **In-memory** | ✅ | ✅ | ✅ | `InMemoryEmbeddingStore` [docs/docs/integrations/embedding-stores/index.md:9-9]() |

### Implementation Specifics

Implementations like `AzureAiSearchEmbeddingStore` provide builders for configuration, including endpoint, API key, index name, and dimensions [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:38-43](). The `AbstractAzureAiSearchEmbeddingStore` handles index creation and updates, defining default field names for ID, content, vector, and metadata [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:36-47]().

**Diagram: Implementation Class Hierarchy**
```mermaid
classDiagram
  class EmbeddingStore {
    <<interface>>
    +add(Embedding, E) String
    +search(EmbeddingSearchRequest) EmbeddingSearchResult
    +removeAll(Filter) void
  }

  class AbstractAzureAiSearchEmbeddingStore {
    -searchClient SearchClient
    -indexName String
    -filterMapper AzureAiSearchFilterMapper
    +createOrUpdateIndex(int dimensions) void
  }

  class AzureAiSearchEmbeddingStore {
    +AzureAiSearchEmbeddingStore(...)
  }

  class AzureAiSearchContentRetriever {
    -embeddingModel EmbeddingModel
    -azureAiSearchQueryType AzureAiSearchQueryType
    +retrieve(Query) List~Content~
  }

  EmbeddingStore <|.. AbstractAzureAiSearchEmbeddingStore
  AbstractAzureAiSearchEmbeddingStore <|-- AzureAiSearchEmbeddingStore
  AbstractAzureAiSearchEmbeddingStore <|-- AzureAiSearchContentRetriever
```
Sources: [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:30-65](), [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStore.java:30-30](), [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/rag/content/retriever/azure/search/AzureAiSearchContentRetriever.java:52-65]()

---

## Metadata and Filtering

Metadata allows attaching structured information to embeddings using the `Metadata` class. Backends translate LangChain4j `Filter` objects into native query formats.

### Filter Mapping
Each store implements its own logic for mapping filters to database-specific syntax. For example, `AbstractAzureAiSearchEmbeddingStore` uses an `AzureAiSearchFilterMapper` to convert `Filter` objects into Azure AI Search query syntax [langchain4j-azure-ai-search/src/main/java/dev/langchain4j/store/embedding/azure/search/AbstractAzureAiSearchEmbeddingStore.java:62-62]().

For details on the filtering API and `InMemoryEmbeddingStore`, see [EmbeddingStore Interface and Common Patterns](#5.1).

---

## Testing Infrastructure

LangChain4j provides a suite of Integration Test (IT) base classes to ensure consistent behavior across all implementations.

- **`EmbeddingStoreIT`**: A minimum set of tests for adding embeddings with metadata.
- **`EmbeddingStoreWithFilteringIT`**: Specifically tests the correctness of metadata filtering logic across various types (String, UUID, Integer, Long, Float, Double) [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java:31-35]().
- **`EmbeddingStoreWithRemovalIT`**: Tests removal operations by ID, by a collection of IDs, by filter, and clearing the entire store [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:23-180]().
- **`EmbeddingStoreWithoutMetadataIT`**: Tests basic embedding storage without metadata requirements.

Implementations typically extend these IT classes, such as `AzureAiSearchEmbeddingStoreIT` extending `EmbeddingStoreWithFilteringIT` [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:29-29]() and `AzureAiSearchEmbeddingStoreRemovalIT` extending `EmbeddingStoreWithRemovalIT` [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java:10-10](). Retry mechanisms are often used in ITs to handle transient issues, as seen in `RetryUtils.withRetry` for index deletion [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:63-63]().

Sources: [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreIT.java:1-165](), [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithFilteringIT.java:31-155](), [langchain4j-core/src/test/java/dev/langchain4j/store/embedding/EmbeddingStoreWithRemovalIT.java:23-180](), [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreIT.java:29-67](), [langchain4j-azure-ai-search/src/test/java/dev/langchain4j/store/embedding/azure/search/AzureAiSearchEmbeddingStoreRemovalIT.java:10-55](), [langchain4j-core/src/main/java/dev/langchain4j/internal/RetryUtils.java:194-195]()

For a complete survey of all vector database implementations and their configuration, see [Vector Database Implementations](#5.2).

---

