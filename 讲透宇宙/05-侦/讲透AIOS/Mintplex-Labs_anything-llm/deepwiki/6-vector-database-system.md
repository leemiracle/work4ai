<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 6 Vector Database System · fetched 2026-11-16 -->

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



The Vector Database System provides an abstraction layer for storing and retrieving document embeddings (vectors) that enable semantic search in AnythingLLM's RAG (Retrieval-Augmented Generation) implementation. This system supports 10+ vector database providers through a common interface, manages workspace-isolated namespaces, implements vector caching for performance optimization, and handles document-to-vector relationships.

For information about how vectors are used during chat execution, see [Chat System](#7). For details on embedding engines that generate the vectors, see [Embedding Engines](#13). For text splitting and chunking strategies, see [Text Splitting and Chunking](#6.3).

---

## Architecture Overview

The vector database system follows a provider abstraction pattern where all database implementations extend the `VectorDatabase` base class [server/utils/vectorDbProviders/base/index.js]() and implement a common interface. Each workspace has an isolated namespace in the vector database, and the system maintains bidirectional mappings between documents and their embedded vectors. For details, see [Vector Database Architecture](#6.1).

### System Component Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        WorkspaceService["Workspace Service"]
        ChatEngine["Chat Engine<br/>streamChatWithWorkspace"]
        DocManager["Document Manager<br/>addDocumentToNamespace"]
    end
    
    subgraph "Vector DB Abstraction"
        VectorDBBase["VectorDatabase Base Class<br/>server/utils/vectorDbProviders/base"]
        ProviderFactory["getVectorDbClass()<br/>server/utils/helpers/index.js"]
    end
    
    subgraph "Provider Implementations"
        LanceDB["LanceDb<br/>server/utils/vectorDbProviders/lance"]
        Chroma["Chroma<br/>server/utils/vectorDbProviders/chroma"]
        Pinecone["PineconeDB<br/>server/utils/vectorDbProviders/pinecone"]
        Qdrant["QDrant<br/>server/utils/vectorDbProviders/qdrant"]
        Milvus["Milvus<br/>server/utils/vectorDbProviders/milvus"]
        Zilliz["Zilliz<br/>server/utils/vectorDbProviders/zilliz"]
        Weaviate["Weaviate<br/>server/utils/vectorDbProviders/weaviate"]
        AstraDB["AstraDB<br/>server/utils/vectorDbProviders/astra"]
        PGVector["PGVector<br/>server/utils/vectorDbProviders/pgvector"]
    end
    
    subgraph "Supporting Systems"
        TextSplitter["TextSplitter<br/>server/utils/TextSplitter"]
        VectorCache["Vector Cache<br/>cachedVectorInformation"]
        DocVectors["DocumentVectors Model<br/>server/models/vectors.js"]
        EmbedEngine["Embedding Engine<br/>getEmbeddingEngineSelection"]
    end
    
    subgraph "Storage"
        VectorDB[("Vector Database<br/>Namespaced by Workspace")]
        FileCache[/"vector-cache/<br/>Cached Embeddings"/]
        RelationalDB[("PostgreSQL/SQLite<br/>document_vectors table")]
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
    VectorDBBase --> Zilliz
    VectorDBBase --> Weaviate
    VectorDBBase --> AstraDB
    VectorDBBase --> PGVector
    
    DocManager --> TextSplitter
    DocManager --> VectorCache
    DocManager --> EmbedEngine
    
    LanceDB --> VectorDB
    Chroma --> VectorDB
    Pinecone --> VectorDB
    Qdrant --> VectorDB
    Milvus --> VectorDB
    Zilliz --> VectorDB
    Weaviate --> VectorDB
    AstraDB --> VectorDB
    PGVector --> VectorDB
    
    VectorCache --> FileCache
    DocManager --> DocVectors
    DocVectors --> RelationalDB
```

**Sources:** 
- [server/utils/helpers/index.js:87-127]()
- [server/utils/vectorDbProviders/lance/index.js:17-41]()
- [server/utils/vectorDbProviders/chroma/index.js:14-91]()
- [server/utils/vectorDbProviders/pinecone/index.js:10-32]()
- [server/utils/vectorDbProviders/qdrant/index.js:10-36]()
- [server/utils/vectorDbProviders/milvus/index.js:15-50]()
- [server/utils/vectorDbProviders/zilliz/index.js:8-34]()
- [server/utils/vectorDbProviders/weaviate/index.js:11-39]()
- [server/utils/vectorDbProviders/astra/index.js:31-48]()

---

## Provider Abstraction Layer

All vector database providers extend the `VectorDatabase` base class and implement a standardized interface. This abstraction allows the application to switch between providers without changing business logic. The `getVectorDbClass` factory function resolves the active provider from the `VECTOR_DB` environment variable [server/utils/helpers/index.js:87-88]().

### Common Interface Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `connect()` | Establish connection to vector database | None |
| `heartbeat()` | Check database availability | None |
| `addDocumentToNamespace()` | Embed and store document chunks | `namespace`, `documentData`, `fullFilePath`, `skipCache` |
| `deleteDocumentFromNamespace()` | Remove document vectors | `namespace`, `docId` |
| `performSimilaritySearch()` | Query vectors and retrieve context | `namespace`, `input`, `LLMConnector`, `similarityThreshold`, `topN`, `filterIdentifiers` |
| `hasNamespace()` | Check if namespace exists | `namespace` |
| `namespaceCount()` | Count vectors in namespace | `namespace` |
| `deleteVectorsInNamespace()` | Delete entire namespace | `client`, `namespace` |

### Provider Implementation Pattern

```mermaid
graph LR
    subgraph "Base Class Contract"
        BaseClass["VectorDatabase<br/>server/utils/vectorDbProviders/base"]
        Connect["connect()"]
        AddDoc["addDocumentToNamespace()"]
        Search["performSimilaritySearch()"]
        Delete["deleteDocumentFromNamespace()"]
    end
    
    subgraph "LanceDB Implementation"
        LanceClass["LanceDb extends VectorDatabase"]
        LanceConnect["connect()<br/>lancedb.connect(uri)"]
        LanceAdd["addDocumentToNamespace()"]
        LanceSearch["performSimilaritySearch()"]
        LanceDelete["deleteDocumentFromNamespace()"]
    end
    
    subgraph "Chroma Implementation"
        ChromaClass["Chroma extends VectorDatabase"]
        ChromaConnect["connect()<br/>ChromaClient()"]
        ChromaAdd["addDocumentToNamespace()"]
        ChromaSearch["performSimilaritySearch()"]
        ChromaDelete["deleteDocumentFromNamespace()"]
    end
    
    BaseClass --> Connect
    BaseClass --> AddDoc
    BaseClass --> Search
    BaseClass --> Delete
    
    LanceClass -.implements.-> BaseClass
    ChromaClass -.implements.-> BaseClass
    
    LanceConnect -.overrides.-> Connect
    LanceAdd -.overrides.-> AddDoc
    LanceSearch -.overrides.-> Search
    LanceDelete -.overrides.-> Delete
    
    ChromaConnect -.overrides.-> Connect
    ChromaAdd -.overrides.-> AddDoc
    ChromaSearch -.overrides.-> Search
    ChromaDelete -.overrides.-> Delete
```

**Sources:**
- [server/utils/vectorDbProviders/lance/index.js:17-41]()
- [server/utils/vectorDbProviders/chroma/index.js:14-91]()
- [server/utils/helpers/index.js:57-71]()

---

## Document Vectorization Pipeline

The `addDocumentToNamespace` method implements a multi-stage pipeline that transforms document text into searchable vectors. The pipeline includes caching via `cachedVectorInformation`, text splitting via `TextSplitter`, embedding generation, and batch insertion into the provider. For details, see [Document Vectorization](#6.2).

### Vectorization Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant VDB as VectorDatabase
    participant Cache as cachedVectorInformation
    participant Splitter as TextSplitter
    participant Embedder as EmbeddingEngine
    participant DB as Vector Database
    participant DocVec as DocumentVectors

    App->>VDB: addDocumentToNamespace(namespace, documentData)
    
    alt Cache Check (skipCache=false)
        VDB->>Cache: cachedVectorInformation(fullFilePath)
        Cache-->>VDB: { exists: true, chunks }
        VDB->>DB: Insert cached vectors
        VDB->>DocVec: bulkInsert(documentVectors)
        VDB-->>App: { vectorized: true }
    else No Cache / skipCache=true
        VDB->>Splitter: new TextSplitter(config)
        Note over Splitter: chunkSize, chunkOverlap
        VDB->>Splitter: splitText(pageContent)
        Splitter-->>VDB: textChunks[]
        
        VDB->>Embedder: embedChunks(textChunks)
        Embedder-->>VDB: vectorValues[]
        
        Note over VDB: Create vectorRecords<br/>with UUIDs
        
        VDB->>DB: Batch insert vectors
        VDB->>DocVec: bulkInsert(documentVectors)
        VDB-->>App: { vectorized: true }
    end
```

### Key Configuration Parameters

| Parameter | Source | Default | Purpose |
|-----------|--------|---------|---------|
| `chunkSize` | `SystemSettings.text_splitter_chunk_size` | 1000 | Maximum characters per chunk [server/models/systemSettings.js:120-133]() |
| `chunkOverlap` | `SystemSettings.text_splitter_chunk_overlap` | 20 | Character overlap between chunks [server/models/systemSettings.js:135-148]() |
| `chunkHeaderMeta` | `TextSplitter.buildHeaderMeta()` | null | XML metadata header [server/utils/TextSplitter/index.js:64]() |

**Sources:**
- [server/utils/vectorDbProviders/chroma/index.js:203-240]()
- [server/models/systemSettings.js:75-76]()
- [server/utils/TextSplitter/index.js:21-30]()
- [server/utils/vectorDbProviders/lance/index.js:154-170]()
- [server/utils/vectorDbProviders/pinecone/index.js:155-171]()
- [server/utils/vectorDbProviders/qdrant/index.js:161-177]()
- [server/utils/vectorDbProviders/milvus/index.js:154-170]()
- [server/utils/vectorDbProviders/weaviate/index.js:211-227]()
- [server/utils/vectorDbProviders/astra/index.js:157-173]()

---

## Similarity Search and Retrieval

The `performSimilaritySearch` method executes semantic search queries against the vector database. It embeds the input query, searches for similar vectors, filters results by similarity threshold, and excludes pinned documents. For details, see [Similarity Search and Reranking](#6.4).

### Search Execution Flow

```mermaid
graph TD
    Start["performSimilaritySearch()"] --> Validate["Validate Parameters"]
    Validate --> CheckNS["Check Namespace Exists<br/>namespaceExists(client, namespace)"]
    
    CheckNS -->|Found| EmbedQuery["Embed Query Text<br/>LLMConnector.embedTextInput(input)"]
    
    EmbedQuery --> CheckRerank{Rerank Enabled?<br/>LanceDB Only}
    
    CheckRerank -->|Yes| RerankedSearch["rerankedSimilarityResponse()<br/>- NativeEmbeddingReranker.rerank()"]
    
    CheckRerank -->|No| StandardSearch["similarityResponse()<br/>- vectorSearch(queryVector)"]
    
    RerankedSearch --> Filter["Filter Results"]
    StandardSearch --> Filter
    
    Filter --> CheckThreshold["Check similarityThreshold<br/>distanceToSimilarity()"]
    CheckThreshold --> BuildResult["Build Result<br/>{contextTexts, sourceDocuments, scores}"]
    
    BuildResult --> Return["Return results"]
```

### Reranking (LanceDB Only)

LanceDB supports reranking to improve result quality using the `NativeEmbeddingReranker` [server/utils/vectorDbProviders/lance/index.js:108](). The reranking process retrieves a larger set (10-50 results) and reorders them.

**Reranking Logic** ([server/utils/vectorDbProviders/lance/index.js:130-133]()):
```javascript
const searchLimit = Math.max(
  10,
  Math.min(50, Math.ceil(totalEmbeddings * 0.1))
);
```

**Sources:**
- [server/utils/vectorDbProviders/lance/index.js:92-163]()
- [server/utils/vectorDbProviders/chroma/index.js:125-166]()
- [server/utils/vectorDbProviders/pinecone/index.js:50-89]()
- [server/utils/vectorDbProviders/qdrant/index.js:62-101]()
- [server/utils/vectorDbProviders/milvus/index.js:200-241]()
- [server/utils/vectorDbProviders/weaviate/index.js:107-152]()
- [server/utils/vectorDbProviders/astra/index.js:196-237]()

---

## Namespace Management

Namespaces provide workspace-level isolation. Each workspace has exactly one namespace, typically derived from the workspace slug.

### Provider-Specific Namespace Normalization

Different providers have different naming requirements:

**Chroma Normalization** ([server/utils/vectorDbProviders/chroma/index.js:31-64]()):
- Must contain 3-63 characters.
- Must start/end with alphanumeric.
- Cannot be valid IPv4 address.

**LanceDB Namespaces** ([server/utils/vectorDbProviders/lance/index.js:71-78]()):
- Maps namespaces directly to LanceDB table names.

**Milvus Normalization** ([server/utils/vectorDbProviders/milvus/index.js:29-30]()):
- Only allows letters, numbers, and underscores.
- Prefixes with `anythingllm_` to ensure valid start character.

**AstraDB Normalization** ([server/utils/vectorDbProviders/astra/index.js:10-15]()):
- Prefixes with `ns_` and replaces invalid characters with underscores.

**Weaviate Namespaces** ([server/utils/vectorDbProviders/weaviate/index.js:7]()):
- Uses `camelCase` for class names.

**Sources:**
- [server/utils/vectorDbProviders/chroma/index.js:23-65]()
- [server/utils/vectorDbProviders/lance/index.js:25-30]()
- [server/utils/vectorDbProviders/milvus/index.js:24-31]()
- [server/utils/vectorDbProviders/astra/index.js:10-15]()
- [server/utils/vectorDbProviders/weaviate/index.js:7]()

---

## Supported Vector Database Providers

AnythingLLM supports 10+ vector database providers. Selection is managed via the `VECTOR_DB` environment variable [server/utils/helpers/index.js:88]().

| Provider | Class | Primary ENV |
|----------|-------|----------------|
| **LanceDB** | `LanceDb` | `STORAGE_DIR` [server/utils/vectorDbProviders/lance/index.js:26]() |
| **Chroma** | `Chroma` | `CHROMA_ENDPOINT` [server/utils/vectorDbProviders/chroma/index.js:72]() |
| **Pinecone** | `PineconeDB` | `PINECONE_API_KEY` [server/utils/pinecone/index.js:24]() |
| **Qdrant** | `QDrant` | `QDRANT_ENDPOINT` [server/utils/vectorDbProviders/qdrant/index.js:24]() |
| **Milvus** | `Milvus` | `MILVUS_ADDRESS` [server/utils/vectorDbProviders/milvus/index.js:38]() |
| **Zilliz** | `Zilliz` | `ZILLIZ_ENDPOINT` [server/utils/vectorDbProviders/zilliz/index.js:21]() |
| **Weaviate** | `Weaviate` | `WEAVIATE_ENDPOINT` [server/utils/vectorDbProviders/weaviate/index.js:24]() |
| **AstraDB** | `AstraDB` | `ASTRA_DB_APPLICATION_TOKEN` [server/utils/vectorDbProviders/astra/index.js:45]() |
| **PGVector** | `PGVector` | `PGVECTOR_CONNECTION_STRING` [server/utils/vectorDbProviders/pgvector/index.js:24]() |

**Sources:**
- [server/utils/vectorDbProviders/lance/index.js:17-41]()
- [server/utils/vectorDbProviders/chroma/index.js:14-91]()
- [server/utils/vectorDbProviders/pinecone/index.js:10-32]()
- [server/utils/vectorDbProviders/qdrant/index.js:10-36]()
- [server/utils/vectorDbProviders/milvus/index.js:15-50]()
- [server/utils/vectorDbProviders/zilliz/index.js:8-34]()
- [server/utils/vectorDbProviders/weaviate/index.js:11-39]()
- [server/utils/vectorDbProviders/astra/index.js:31-48]()

---

## Text Splitting and Chunking

Text splitting breaks documents into manageable chunks before embedding. For detailed documentation on text splitting strategies, see [Text Splitting and Chunking](#6.3).

### Metadata Header Injection

The system can prepend XML-formatted metadata to each chunk, providing context to the LLM during retrieval. This is handled by `stringifyHeader` in `TextSplitter` [server/utils/TextSplitter/index.js:135-147]().

**Sources:**
- [server/utils/TextSplitter/index.js:21-170]()
- [server/models/systemSettings.js:120-149]()
- [server/__tests__/utils/TextSplitter/index.test.js:90-103]()

---

