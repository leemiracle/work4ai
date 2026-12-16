<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 3 Architecture Deep Dive · fetched 2026-11-19 -->

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)

</details>



This document provides an in-depth examination of the internal architecture, design patterns, and data flows within the `@zilliz/claude-context-core` package. It focuses on how the core components interact to enable semantic code search, covering the orchestration layer, abstraction interfaces, and processing pipelines.

For specific component implementations, see:
- [Vector Database Layer](#3.1) — Document the VectorDatabase abstraction, Milvus gRPC and REST implementations, hybrid search, and collection management.
- [Embedding Providers](#3.2) — Explain the Embedding abstraction, supported providers (OpenAI, VoyageAI, Gemini, Ollama), dimension detection, and batch processing.
- [Code Splitting and Multi-Language Support](#3.3) — Document the code splitting strategies: AST-based parsing with tree-sitter, LangChain fallback, and supported languages.
- [File Synchronization and Change Detection](#3.4) — Explain the FileSynchronizer, Merkle tree-based change detection, incremental re-indexing, and snapshot files.
- [File Filtering System](#3.5) — Document the ignore pattern system: .gitignore, .contextignore, supported extensions, and pattern matching logic.

---

## Core Design Patterns

The architecture employs several key design patterns to achieve flexibility and maintainability:

**Strategy Pattern**: Swappable implementations for embedding providers, vector databases, and code splitters allow runtime configuration without code changes. The `Context` class accepts these as constructor parameters [packages/core/src/context.ts:126-166]().

**Dependency Injection**: The `Context` class receives pre-configured instances of `Embedding`, `VectorDatabase`, and `Splitter` rather than creating them internally, enabling testing and customization [packages/core/src/context.ts:126-140]().

**Facade Pattern**: The `Context` class presents a simplified API (`indexCodebase()`, `semanticSearch()`, `clearIndex()`) while orchestrating complex multi-step operations internally [packages/core/src/context.ts:249-516]().

**Template Method**: Both indexing and search operations follow well-defined pipelines with distinct phases, visible in methods like `indexCodebase()` and `semanticSearch()` [packages/core/src/context.ts:249-516]().

**Sources**: [packages/core/src/context.ts:126-166]()

---

## The Context Class: Central Orchestrator

### Class Structure and Responsibilities

The `Context` class in [packages/core/src/context.ts:113-175]() serves as the main entry point and orchestrator for all indexing and search operations. It manages four primary responsibilities:

| Responsibility | Implementation | Configuration |
|---------------|----------------|---------------|
| **Code Splitting** | `Splitter` interface | `codeSplitter` property, defaults to `AstCodeSplitter(2500, 300)` [packages/core/src/context.ts:139]() |
| **Embedding Generation** | `Embedding` interface | `embedding` property, defaults to `OpenAIEmbedding` [packages/core/src/context.ts:128-132]() |
| **Vector Storage** | `VectorDatabase` interface | `vectorDatabase` property (required, no default) [packages/core/src/context.ts:134-137]() |
| **Change Tracking** | `FileSynchronizer` instances | `synchronizers` Map, created per collection [packages/core/src/context.ts:124]() |

```mermaid
graph TB
    subgraph "ContextClass[Context Class (context.ts)]"
        Context["Context<br/>━━━━━━━━━━<br/>Main orchestrator"]
        
        subgraph "CoreDependencies[Core Dependencies]"
            Embedding["embedding: Embedding<br/>━━━━━━━━━━<br/>Text → Vector"]
            VectorDB["vectorDatabase: VectorDatabase<br/>━━━━━━━━━━<br/>Storage & Search"]
            Splitter["codeSplitter: Splitter<br/>━━━━━━━━━━<br/>File → Chunks"]
        end
        
        subgraph "ConfigurationState[Configuration State]"
            SupportedExt["supportedExtensions: string[]<br/>━━━━━━━━━━<br/>DEFAULT_SUPPORTED_EXTENSIONS<br/>+ customExtensions"]
            IgnorePatterns["ignorePatterns: string[]<br/>━━━━━━━━━━<br/>DEFAULT_IGNORE_PATTERNS<br/>+ loaded from .gitignore, etc."]
            Synchronizers["synchronizers: Map<string, FileSynchronizer><br/>━━━━━━━━━━<br/>Per-collection change tracking"]
        end
    end
    
    Context --> Embedding
    Context --> VectorDB
    Context --> Splitter
    Context --> SupportedExt
    Context --> IgnorePatterns
    Context --> Synchronizers
    
    subgraph "KeyPublicMethods[Key Public Methods]"
        IndexCodebase["indexCodebase(codebasePath, progressCallback, forceReindex)<br/>━━━━━━━━━━<br/>Main indexing workflow"]
        SemanticSearch["semanticSearch(codebasePath, query, topK, threshold)<br/>━━━━━━━━━━<br/>Search with hybrid/dense mode"]
        ReindexByChange["reindexByChange(codebasePath, progressCallback)<br/>━━━━━━━━━━<br/>Incremental update workflow"]
        ClearIndex["clearIndex(codebasePath, progressCallback)<br/>━━━━━━━━━━<br/>Drop collection + snapshot"]
    end
    
    Context --> IndexCodebase
    Context --> SemanticSearch
    Context --> ReindexByChange
    Context --> ClearIndex
```

**Diagram: Context Class Component Structure**

**Sources**: [packages/core/src/context.ts:113-175](), [packages/core/src/context.ts:38-100]()

### Collection Naming Strategy

The `getCollectionName()` method [packages/core/src/context.ts:234-240]() generates unique collection identifiers based on the codebase path and the search mode.

```
Collection Name Format:
  {prefix}_MD5(codebasePath)[0:8]

Where prefix = 
  - "hybrid_code_chunks" if HYBRID_MODE=true (default)
  - "code_chunks" if HYBRID_MODE=false
```

This ensures isolation between codebases and determinism in mapping paths to storage locations [packages/core/src/context.ts:223-229]().

**Sources**: [packages/core/src/context.ts:234-240](), [packages/core/src/context.ts:223-229]()

---

## Component Abstraction Interfaces

The core defines three key abstraction interfaces that enable pluggable implementations:

```mermaid
graph LR
    subgraph "SplitterInterface[Splitter Interface (splitter/index.ts)]"
        SplitterIface["«interface» Splitter<br/>━━━━━━━━━━<br/>split(content, language, filePath): CodeChunk[]"]
        
        AstImpl["AstCodeSplitter<br/>━━━━━━━━━━<br/>tree-sitter AST parsing<br/>9 languages"]
        LangChainImpl["LangChainCodeSplitter<br/>━━━━━━━━━━<br/>RecursiveCharacterTextSplitter<br/>Language-agnostic fallback"]
    end
    
    subgraph "EmbeddingInterface[Embedding Interface (embedding/index.ts)]"
        EmbedIface["«interface» Embedding<br/>━━━━━━━━━━<br/>embed(text): EmbeddingVector<br/>embedBatch(texts[]): EmbeddingVector[]<br/>detectDimension(): number"]
        
        OpenAIImpl["OpenAIEmbedding<br/>━━━━━━━━━━<br/>text-embedding-3-*"]
        VoyageImpl["VoyageAIEmbedding<br/>━━━━━━━━━━<br/>voyage-*"]
        GeminiImpl["GeminiEmbedding<br/>━━━━━━━━━━<br/>Matryoshka support"]
        OllamaImpl["OllamaEmbedding<br/>━━━━━━━━━━<br/>Local inference"]
    end
    
    subgraph "VectorDatabaseInterface[VectorDatabase Interface (vectordb/index.ts)]"
        VectorDBIface["«interface» VectorDatabase<br/>━━━━━━━━━━<br/>createCollection(name, dimension)<br/>createHybridCollection(name, dimension)<br/>insert(collection, documents[])<br/>insertHybrid(collection, documents[])<br/>search(collection, vector, options)<br/>hybridSearch(collection, requests[], options)"]
        
        MilvusGRPCImpl["MilvusVectorDatabase<br/>━━━━━━━━━━<br/>@zilliz/milvus2-sdk-node<br/>gRPC protocol"]
        MilvusRESTImpl["MilvusRESTVectorDatabase<br/>━━━━━━━━━━<br/>HTTP REST API<br/>Browser-compatible"]
    end
    
    SplitterIface -.implements.-> AstImpl
    SplitterIface -.implements.-> LangChainImpl
    
    EmbedIface -.implements.-> OpenAIImpl
    EmbedIface -.implements.-> VoyageImpl
    EmbedIface -.implements.-> GeminiImpl
    EmbedIface -.implements.-> OllamaImpl
    
    VectorDBIface -.implements.-> MilvusGRPCImpl
    VectorDBIface -.implements.-> MilvusRESTImpl
```

**Diagram: Strategy Pattern Implementation for Core Components**

Each interface defines a contract that implementations must satisfy to allow the `Context` orchestrator to remain agnostic of specific providers [packages/core/src/context.ts:1-24]().

**Sources**: [packages/core/src/context.ts:1-24]()

---

## Indexing Pipeline: End-to-End Data Flow

The `indexCodebase()` method orchestrates a multi-phase pipeline that transforms source code into searchable vectors:

```mermaid
flowchart TD
    Start["indexCodebase(codebasePath, progressCallback, forceReindex)"] --> LoadIgnore["loadIgnorePatterns(codebasePath)<br/>━━━━━━━━━━<br/>Read .gitignore, .contextignore, etc.<br/>Merge with DEFAULT_IGNORE_PATTERNS"]
    
    LoadIgnore --> PrepareCollection["prepareCollection(codebasePath, forceReindex)<br/>━━━━━━━━━━<br/>1. getCollectionName() → collection name<br/>2. Check hasCollection()<br/>3. If forceReindex: dropCollection()<br/>4. detectDimension() from embedding provider<br/>5. createCollection() or createHybridCollection()"]
    
    PrepareCollection --> ScanFiles["getCodeFiles(codebasePath)<br/>━━━━━━━━━━<br/>Recursive directory traversal<br/>Filter by supportedExtensions<br/>Skip matchesIgnorePattern() paths"]
    
    ScanFiles --> ProcessFiles["processFileList(codeFiles, codebasePath, onFileProcessed)<br/>━━━━━━━━━━<br/>For each file:"]
    
    ProcessFiles --> ReadFile["fs.promises.readFile(filePath, 'utf-8')"]
    
    ReadFile --> Split["codeSplitter.split(content, language, filePath)<br/>━━━━━━━━━━<br/>Returns CodeChunk[] with metadata:<br/>- content: string<br/>- metadata: {filePath, startLine, endLine, language}"]
    
    Split --> Buffer["Accumulate to chunkBuffer<br/>━━━━━━━━━━<br/>Batch size: EMBEDDING_BATCH_SIZE (default 100)<br/>Limit: 450,000 chunks per codebase"]
    
    Buffer --> BatchCheck{chunkBuffer.length >= EMBEDDING_BATCH_SIZE?}
    
    BatchCheck -->|Yes| ProcessBatch["processChunkBuffer(chunkBuffer)<br/>━━━━━━━━━━<br/>1. Extract chunk contents<br/>2. embedding.embedBatch(contents)<br/>3. Create VectorDocument[] with:<br/>   - id: generateId(path, lines, content)<br/>   - vector: embedding<br/>   - content, relativePath, startLine, endLine<br/>   - metadata: {language, codebasePath}<br/>4. vectorDatabase.insert() or insertHybrid()"]
    
    ProcessBatch --> Buffer
    
    BatchCheck -->|No| NextFile{More files?}
    
    NextFile -->|Yes| ProcessFiles
    
    NextFile -->|No| FinalBatch["Process remaining chunks in buffer<br/>━━━━━━━━━━<br/>Same processChunkBuffer() logic"]
    
    FinalBatch --> Complete["Return:<br/>{indexedFiles, totalChunks, status}"]
```

**Diagram: Indexing Pipeline Data Flow**

### Key Implementation Details

**Batch Processing Strategy**: Chunks accumulate in `chunkBuffer` until reaching `EMBEDDING_BATCH_SIZE` (default: 100) to optimize API calls [packages/core/src/context.ts:698-806]().

**ID Generation**: IDs are generated deterministically based on file path, lines, and content hash to prevent duplicate entries [packages/core/src/context.ts:919-923]().

**Hybrid Mode Detection**: Reads `HYBRID_MODE` environment variable (defaults to `true`) to decide between dense-only or hybrid (dense + sparse) storage [packages/core/src/context.ts:223-229]().

**Sources**: [packages/core/src/context.ts:249-313](), [packages/core/src/context.ts:698-806](), [packages/core/src/context.ts:811-879]()

---

## Search Pipeline: Query Processing

The `semanticSearch()` method implements different strategies based on whether hybrid mode is enabled [packages/core/src/context.ts:409-516]():

1. **Hybrid Search Path**: Executes dual searches (dense semantic + sparse BM25) and merges results using Reciprocal Rank Fusion (RRF) [packages/core/src/context.ts:424-490]().
2. **Dense Search Path**: Executes a standard cosine similarity search against the dense vector index [packages/core/src/context.ts:492-514]().

For details, see [Vector Database Layer](#3.1).

**Sources**: [packages/core/src/context.ts:409-516]()

---

## Incremental Re-indexing Workflow

The `reindexByChange()` method enables efficient updates without full re-indexing by leveraging the `FileSynchronizer` [packages/core/src/context.ts:315-382]().

```mermaid
flowchart TD
    Start["reindexByChange(codebasePath, progressCallback)"] --> GetSync{synchronizers.has(collectionName)?}
    
    GetSync -->|No| CreateSync["1. loadIgnorePatterns(codebasePath)<br/>2. Create new FileSynchronizer(codebasePath, ignorePatterns)<br/>3. synchronizer.initialize()<br/>4. synchronizers.set(collectionName, synchronizer)"]
    
    GetSync -->|Yes| UseSync["Use existing synchronizer"]
    
    CreateSync --> CheckChanges
    UseSync --> CheckChanges["synchronizer.checkForChanges()<br/>━━━━━━━━━━<br/>Returns {added: string[], removed: string[], modified: string[]}"]
    
    CheckChanges --> HasChanges{totalChunks > 0?}
    
    HasChanges -->|No| NoChange["Return {added: 0, removed: 0, modified: 0}"]
    
    HasChanges -->|Yes| DeleteRemoved["For each removed file:<br/>━━━━━━━━━━<br/>deleteFileChunks(collectionName, relativePath)<br/>  1. vectorDatabase.query(<br/>       collectionName,<br/>       'relativePath == &quot;escapedPath&quot;',<br/>       ['id']<br/>     )<br/>  2. vectorDatabase.delete(collectionName, ids)"]
    
    DeleteRemoved --> DeleteModified["For each modified file:<br/>━━━━━━━━━━<br/>deleteFileChunks(collectionName, relativePath)<br/>(Same deletion logic)"]
    
    DeleteModified --> ReindexNew["processFileList([...added, ...modified], codebasePath)<br/>━━━━━━━━━━<br/>Same indexing pipeline as full index"]
    
    ReindexNew --> UpdateSync["FileSynchronizer automatically updates snapshot"]
    
    UpdateSync --> ReturnStats["Return {added: added.length, removed: removed.length, modified: modified.length}"]
```

**Diagram: Incremental Re-indexing Using FileSynchronizer**

For details, see [File Synchronization and Change Detection](#3.4).

**Sources**: [packages/core/src/context.ts:315-382](), [packages/core/src/context.ts:384-400]()

---

## Configuration and Environment Management

The `Context` class supports multi-level configuration with a specific precedence hierarchy, merging default patterns with user-defined rules from environment variables and local ignore files [packages/core/src/context.ts:127-151]().

The `getEffectiveSupportedExtensions` and `getEffectiveIgnorePatterns` methods ensure that request-specific overrides do not leak into the persistent `Context` state [packages/core/src/context.ignore-patterns.test.ts:98-134]().

For details, see [File Filtering System](#3.5).

**Sources**: [packages/core/src/context.ts:38-100](), [packages/core/src/context.ts:113-175](), [packages/core/src/context.ignore-patterns.test.ts:98-134]()

---

## Performance Optimizations

The architecture incorporates several performance optimizations:

- **Batch Embedding Processing**: Reduces network overhead by grouping chunks (default 100) into single API requests [packages/core/src/context.ts:704-746]().
- **Lazy Synchronizer Initialization**: Merkle trees are only computed for active codebases on-demand [packages/core/src/context.ts:322-330]().
- **Progressive File Scanning**: Processes files one-at-a-time to maintain a low memory profile even for large repositories [packages/core/src/context.ts:713-787]().
- **Chunk Limit Protection**: Hard cap of 450,000 chunks per codebase to prevent resource exhaustion [packages/core/src/context.ts:748-786]().

**Sources**: [packages/core/src/context.ts:698-806]()

---

