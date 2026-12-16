<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 6 Vector Database System · fetched 2026-11-19 -->

# Vector Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/__tests__/utils/TextSplitter/index.test.js](server/__tests__/utils/TextSplitter/index.test.js)
- [server/utils/TextSplitter/index.js](server/utils/TextSplitter/index.js)
- [server/utils/vectorDbProviders/astra/index.js](server/utils/vectorDbProviders/astra/index.js)
- [server/utils/vectorDbProviders/chroma/index.js](server/utils/vectorDbProviders/chroma/index.js)
- [server/utils/vectorDbProviders/lance/index.js](server/utils/vectorDbProviders/lance/index.js)
- [server/utils/vectorDbProviders/milvus/index.js](server/utils/vectorDbProviders/milvus/index.js)
- [server/utils/vectorDbProviders/pinecone/index.js](server/utils/vectorDbProviders/pinecone/index.js)
- [server/utils/vectorDbProviders/qdrant/index.js](server/utils/vectorDbProviders/qdrant/index.js)
- [server/utils/vectorDbProviders/weaviate/index.js](server/utils/vectorDbProviders/weaviate/index.js)
- [server/utils/vectorDbProviders/zilliz/index.js](server/utils/vectorDbProviders/zilliz/index.js)

</details>



The Vector Database System provides an abstraction layer for storing and retrieving document embeddings (vectors) that enable semantic search in AnythingLLM's RAG (Retrieval-Augmented Generation) implementation. This parent section covers vector database integrations, document vectorization, text splitting, and similarity search.

For detailed architecture and provider implementations, see [Vector Database Architecture](#6.1). For document ingestion pipelines, see [Document Vectorization](#6.2). For text splitter configurations, see [Text Splitting and Chunking](#6.3). For search and reranking logic, see [Similarity Search and Reranking](#6.4).

---

## Architecture Overview

The vector database system follows a provider abstraction pattern where all database implementations extend the `VectorDatabase` base class [server/utils/vectorDbProviders/base/index.js]() and implement a common interface. Each workspace has an isolated namespace in the vector database, and the system maintains bidirectional mappings between documents and their embedded vectors via the `DocumentVectors` model [server/models/vectors.js](). For deep architectural details, see [Vector Database Architecture](#6.1).

### System Component Diagram (Natural Language to Code Space)

```mermaid
graph TB
    subgraph "Natural Language Space"
        WorkspaceService["Workspace Service"]
        ChatEngine["Chat Engine"]
        DocManager["Document Manager"]
    end
    
    subgraph "Code Entity Space"
        VectorDBBase["VectorDatabase<br/>server/utils/vectorDbProviders/base"]
        ProviderFactory["getVectorDbClass()<br/>server/utils/helpers/index.js"]
        LanceDB["LanceDb<br/>server/utils/vectorDbProviders/lance"]
        Chroma["Chroma<br/>server/utils/vectorDbProviders/chroma"]
        Pinecone["PineconeDB<br/>server/utils/vectorDbProviders/pinecone"]
        Qdrant["QDrant<br/>server/utils/vectorDbProviders/qdrant"]
        Milvus["Milvus<br/>server/utils/vectorDbProviders/milvus"]
        Weaviate["Weaviate<br/>server/utils/vectorDbProviders/weaviate"]
        AstraDB["AstraDB<br/>server/utils/vectorDbProviders/astra"]
        TextSplitter["TextSplitter<br/>server/utils/TextSplitter"]
        DocVectors["DocumentVectors<br/>server/models/vectors.js"]
    end
    
    WorkspaceService --> ProviderFactory
    ChatEngine --> ProviderFactory
    DocManager --> ProviderFactory
    
    ProviderFactory --> VectorDBBase
    
    VectorDBBase --> LanceDB
    VectorDBBase --> Chroma
    VectorDBBase --> Pinecone
    VectorDBBase --> Qdrant
    VectorDBBase --> Milvus
    VectorDBBase --> Weaviate
    VectorDBBase --> AstraDB
    
    DocManager --> TextSplitter
    DocManager --> DocVectors
```

**Sources:** 
- [server/utils/helpers/index.js:87-127]()
- [server/utils/vectorDbProviders/lance/index.js:17-41]()
- [server/utils/vectorDbProviders/chroma/index.js:14-91]()
- [server/utils/vectorDbProviders/pinecone/index.js:10-32]()
- [server/utils/vectorDbProviders/qdrant/index.js:10-36]()
- [server/utils/vectorDbProviders/milvus/index.js:15-50]()
- [server/utils/vectorDbProviders/weaviate/index.js:11-39]()
- [server/utils/vectorDbProviders/astra/index.js:31-48]()

---

## 6.1 Vector Database Architecture

All vector database providers extend the `VectorDatabase` base class and implement a standardized interface (`connect`, `heartbeat`, `addDocumentToNamespace`, `similarityResponse`, etc.). The `getVectorDbClass` factory function resolves the active provider from the `VECTOR_DB` environment variable [server/utils/helpers/index.js:87-88]().

For detailed provider implementations (LanceDB, Chroma, Pinecone, Qdrant, Milvus, Weaviate, Astra, PGVector) and namespace management normalization rules, see [Vector Database Architecture](#6.1).

### Provider Implementation Diagram (Natural Language to Code Space)

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        BaseContract["Base Interface Contract"]
        LanceImpl["LanceDB Integration"]
        ChromaImpl["Chroma Integration"]
    end
    
    subgraph "Code Entities"
        BaseClass["VectorDatabase<br/>server/utils/vectorDbProviders/base"]
        LanceClass["LanceDb<br/>server/utils/vectorDbProviders/lance/index.js"]
        ChromaClass["Chroma<br/>server/utils/vectorDbProviders/chroma/index.js"]
    end
    
    BaseContract --> BaseClass
    LanceImpl --> LanceClass
    ChromaImpl --> ChromaClass
    
    LanceClass -.implements.-> BaseClass
    ChromaClass -.implements.-> BaseClass
```

**Sources:**
- [server/utils/vectorDbProviders/lance/index.js:17-41]()
- [server/utils/vectorDbProviders/chroma/index.js:14-91]()
- [server/utils/helpers/index.js:57-71]()

---

## 6.2 Document Vectorization

The `addDocumentToNamespace` method implements a multi-stage pipeline that transforms document text into searchable vectors. The pipeline includes caching via `cachedVectorInformation`, text splitting via `TextSplitter`, embedding generation via `getEmbeddingEngineSelection()`, and batch insertion into the provider along with relational tracking in the `DocumentVectors` model.

For detailed pipeline flows, vector caching, and bulk insertion logic, see [Document Vectorization](#6.2).

**Sources:**
- [server/utils/vectorDbProviders/chroma/index.js:203-240]()
- [server/models/systemSettings.js:75-76]()
- [server/utils/TextSplitter/index.js:21-30]()
- [server/utils/vectorDbProviders/lance/index.js:154-170]()

---

## 6.3 Text Splitting and Chunking

Text splitting breaks raw document text into manageable chunks using `TextSplitter` before embedding. Configuration parameters such as `chunkSize` and `chunkOverlap` are validated against embedder limits using `TextSplitter.determineMaxChunkSize()`. Furthermore, metadata headers are injected using `TextSplitter.buildHeaderMeta()`.

For detailed configuration parameters, chunk size calculations, and test assertions, see [Text Splitting and Chunking](#6.3).

**Sources:**
- [server/utils/TextSplitter/index.js:21-170]()
- [server/models/systemSettings.js:120-149]()
- [server/__tests__/utils/TextSplitter/index.test.js:1-155]()

---

## 6.4 Similarity Search and Reranking

The `performSimilaritySearch` method executes semantic search queries against the active vector database namespace. It embeds input queries, calculates cosine distances, converts distances to similarity scores via `distanceToSimilarity()`, applies threshold filtering, and excludes pinned documents. Additionally, LanceDB implements a native reranking pipeline using `NativeEmbeddingReranker`.

For detailed search execution flows, similarity threshold rules, and reranking benchmarks, see [Similarity Search and Reranking](#6.4).

**Sources:**
- [server/utils/vectorDbProviders/lance/index.js:50-176]()
- [server/utils/vectorDbProviders/chroma/index.js:119-173]()
- [server/utils/vectorDbProviders/qdrant/index.js:62-101]()

---

