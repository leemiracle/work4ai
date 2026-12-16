<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 9 RAG System · fetched 2026-11-19 -->

# RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/rag/mod.rs](src/rag/mod.rs)
- [src/utils/path.rs](src/utils/path.rs)

</details>



## Purpose and Scope

The RAG (Retrieval-Augmented Generation) system provides document-based context retrieval to enhance LLM responses. It processes documents into searchable embeddings, retrieves relevant context for user queries, and injects that context into prompts. This document covers RAG initialization, configuration, document processing, search operations, and integration with the input pipeline.

For information about agent-specific RAG usage, see [Agent System](#8). For general input processing, see [Input Processing System](#7). For RAG configuration within agents, see [Agent Configuration and Variables](#8.1).

---

## System Architecture

The RAG system operates as a self-contained enhancement layer that intercepts user input, searches indexed documents via dual indexing (vector + keyword), and patches the input text with retrieved context before LLM processing.

### Core Data Structures

The RAG system is built around several key structures defined in [src/rag/mod.rs]():

**`Rag` struct** [src/rag/mod.rs:21-30]()
- `config: GlobalConfig` - Reference to global configuration
- `name: String` - RAG instance name
- `path: String` - File path to persisted RAG data
- `embedding_model: Model` - Model used for generating embeddings
- `hnsw: Hnsw<'static, f32, DistCosine>` - Vector similarity index
- `bm25: SearchEngine<DocumentId>` - Keyword search index
- `data: RagData` - Serializable RAG data
- `last_sources: RwLock<Option<String>>` - Tracking for last query sources

**`RagData` struct** [src/rag/mod.rs:692-705]()
- `embedding_model: String` - Embedding model identifier
- `chunk_size: usize` - Maximum characters per chunk
- `chunk_overlap: usize` - Overlap between chunks
- `reranker_model: Option<String>` - Optional reranker model
- `top_k: usize` - Number of results to retrieve
- `batch_size: Option<usize>` - Batch size for embedding generation
- `next_file_id: FileId` - Counter for file identification
- `document_paths: Vec<String>` - Original document path specifications
- `files: IndexMap<FileId, RagFile>` - Indexed file data
- `vectors: IndexMap<DocumentId, Vec<f32>>` - Document embeddings

**`DocumentId` encoding** [src/rag/mod.rs:832-855]()

The `DocumentId` struct provides space-efficient compound indexing:

| Operation | Implementation | Description |
|-----------|----------------|-------------|
| Encoding | `(file_index << (usize::BITS / 2)) \| document_index` | High bits store file ID, low bits store document index |
| Decoding | `split()` returns `(high >> half_bits, low & mask)` | Extract both components |
| Debug Format | `{file_index}-{document_index}` | Human-readable representation |

This allows a single `usize` to reference any document chunk within any file, supporting up to 2^32 files with 2^32 chunks each on 64-bit systems.

**Sources:** [src/rag/mod.rs:21-30](), [src/rag/mod.rs:692-705](), [src/rag/mod.rs:832-855]()

### RAG Data Flow

```mermaid
graph TB
    subgraph "Document Sources"
        LocalFiles["Local Files<br/>pdf, docx, txt, etc."]
        URLs["Remote URLs"]
        ProtocolPaths["Protocol Paths<br/>loader:resource"]
        RecursiveURLs["Recursive URLs<br/>url/**"]
    end
    
    subgraph "Rag::sync_documents"
        ResolvePaths["resolve_paths()<br/>categorize inputs"]
        LoadFile["load_file()<br/>src/utils/mod.rs"]
        LoadURL["load_url()<br/>src/utils/mod.rs"]
        LoadProtocol["load_protocol_path()<br/>src/utils/mod.rs"]
        LoadRecursive["load_recursive_url()<br/>src/utils/mod.rs"]
        LoadedDoc["LoadedDocument<br/>{path, contents, metadata}"]
        Sha256["sha256()<br/>content hash"]
        GetSeparators["get_separators(extension)<br/>src/rag/splitter.rs"]
        Splitter["RecursiveCharacterTextSplitter::new<br/>chunk_size, chunk_overlap"]
        SplitDocs["split_documents()<br/>SplitterChunkHeaderOptions"]
        RagFile["RagFile<br/>{hash, path, documents}"]
    end
    
    subgraph "Rag::create_embeddings"
        BatchChunks["texts.chunks(batch_size)"]
        EmbedClient["embedding_client.embeddings()<br/>Client trait"]
        RetryLoop["retry loop<br/>AICHAT_EMBEDDINGS_RETRY_LIMIT"]
        EmbedOutput["EmbeddingsOutput<br/>Vec<Vec<f32>>"]
    end
    
    subgraph "RagData indexing"
        NextFileId["next_file_id: FileId"]
        FilesMap["files: IndexMap<FileId, RagFile>"]
        VectorsMap["vectors: IndexMap<DocumentId, Vec<f32>>"]
        DocumentIds["document_ids: Vec<DocumentId><br/>DocumentId::new(file_id, doc_index)"]
        AddMethod["RagData::add()<br/>files, document_ids, embeddings"]
    end
    
    subgraph "Index Building"
        BuildHNSW["RagData::build_hnsw()<br/>Hnsw::new(32, len, 16, 200)"]
        ParallelInsert["hnsw.parallel_insert(&list)"]
        BuildBM25["RagData::build_bm25()<br/>SearchEngineBuilder::with_documents"]
        BM25Engine["SearchEngine<DocumentId>"]
    end
    
    subgraph "Persistence"
        SerdeYAML["serde_yaml::to_string(&self.data)"]
        SavePath["~/.config/aichat/rags/{name}.yaml"]
    end
    
    LocalFiles --> ResolvePaths
    URLs --> ResolvePaths
    ProtocolPaths --> ResolvePaths
    RecursiveURLs --> ResolvePaths
    
    ResolvePaths --> LoadFile
    ResolvePaths --> LoadURL
    ResolvePaths --> LoadProtocol
    ResolvePaths --> LoadRecursive
    
    LoadFile --> LoadedDoc
    LoadURL --> LoadedDoc
    LoadProtocol --> LoadedDoc
    LoadRecursive --> LoadedDoc
    
    LoadedDoc --> Sha256
    Sha256 --> GetSeparators
    GetSeparators --> Splitter
    Splitter --> SplitDocs
    SplitDocs --> RagFile
    
    RagFile --> BatchChunks
    BatchChunks --> EmbedClient
    EmbedClient --> RetryLoop
    RetryLoop --> EmbedOutput
    
    RagFile --> NextFileId
    NextFileId --> DocumentIds
    EmbedOutput --> DocumentIds
    DocumentIds --> AddMethod
    AddMethod --> FilesMap
    AddMethod --> VectorsMap
    
    FilesMap --> BuildHNSW
    VectorsMap --> BuildHNSW
    BuildHNSW --> ParallelInsert
    
    FilesMap --> BuildBM25
    BuildBM25 --> BM25Engine
    
    FilesMap --> SerdeYAML
    VectorsMap --> SerdeYAML
    SerdeYAML --> SavePath
```

**Sources:** [src/rag/mod.rs:313-507](), [src/rag/mod.rs:632-689](), [src/rag/mod.rs:777-796](), [src/rag/mod.rs:764-775]()

---

## RAG Configuration

RAG behavior is controlled through configuration parameters that define embedding models, retrieval parameters, chunking strategy, and prompt templates.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rag_embedding_model` | String | null | Model for generating document embeddings (e.g., `openai:text-embedding-3-small`) |
| `rag_reranker_model` | String | null | Model for reranking retrieved documents (e.g., `cohere:rerank-english-v3.0`) |
| `rag_top_k` | usize | 5 | Number of documents to retrieve for each query |
| `rag_chunk_size` | usize | null | Size of text chunks in characters (provider-specific defaults) |
| `rag_chunk_overlap` | usize | null | Overlap between consecutive chunks in characters |
| `rag_template` | String | RAG_TEMPLATE | Template for injecting context into queries |
| `document_loaders` | HashMap | pdf, docx | Commands for loading specific file formats |

The configuration is stored in [src/config/mod.rs:129-137]() and can be set via `config.yaml` or environment variables with the `AICHAT_RAG_*` prefix [src/config/mod.rs:2318-2335]().

**Sources:** [src/config/mod.rs:129-137](), [src/config/mod.rs:2318-2335](), [config.example.yaml:36-70]()

### Default RAG Template

The default template structures context and user queries with XML tags and explicit rules:

```
Answer the query based on the context while respecting the rules.

<context>
__CONTEXT__
</context>

<rules>
- If you don't know, just say so.
- If you are not sure, ask for clarification.
- Answer in the same language as the user query.
- If the context appears unreadable or of poor quality, tell the user then answer as best as you can.
- If the answer is not in the context but you think you know the answer, explain that to the user then answer with your own knowledge.
- Answer directly and without using xml tags.
</rules>

<user_query>
__INPUT__
</user_query>
```

The template uses two placeholders: `__CONTEXT__` for retrieved documents and `__INPUT__` for the user's query. This is defined in [src/config/mod.rs:75-92]() and applied via `Config::rag_template()` [src/config/mod.rs:1477-1486]().

**Sources:** [src/config/mod.rs:75-92](), [src/config/mod.rs:1477-1486]()

---

## RAG Lifecycle

### Initialization and Storage

RAGs are persisted as YAML files containing serialized `RagData`. The YAML format stores document metadata, embeddings, and configuration in a human-readable format.

**Storage Locations:**

| RAG Type | Directory | Path Function |
|----------|-----------|---------------|
| Global RAGs | `~/.config/aichat/rags/` | `Config::rags_dir()` |
| Agent RAGs | `~/.config/aichat/agents/{name}/` | `Config::agent_data_dir(name)` |
| Temporary RAG | `~/.config/aichat/rags/temp.yaml` | `TEMP_RAG_NAME` constant |

**Serialization:** [src/rag/mod.rs:243-257]()
- Format: YAML via `serde_yaml`
- Special handling: `vectors` field uses custom serialization [src/rag/serde_vectors.rs]() to efficiently encode float arrays
- Atomic write: Ensures parent directory exists before writing

**Sources:** [src/rag/mod.rs:243-257](), [src/config/mod.rs:360-394](), [src/config/mod.rs:45]()

### Creating and Loading RAGs

RAGs are managed through three primary functions:

**`Rag::init()`** [src/rag/mod.rs:59-100]() - Create new RAG
1. Interactive setup (requires terminal):
   - Select embedding model via `create_config()`
   - Configure chunk_size and chunk_overlap
   - Configure reranker_model and top_k
   - Prompt for document paths if none provided
2. Initialize `RagData` structure
3. Call `sync_documents()` to load and embed documents
4. Save to disk

**`Rag::load()`** [src/rag/mod.rs:102-107]() - Load existing RAG
1. Read YAML file from disk
2. Deserialize into `RagData`
3. Call `Rag::create()` to build runtime structures

**`Rag::create()`** [src/rag/mod.rs:109-125]() - Construct runtime instance
1. Retrieve embedding model from catalog
2. Build HNSW index via `data.build_hnsw()`
3. Build BM25 index via `data.build_bm25()`
4. Initialize tracking structures (`last_sources`)

**Integration with Config:** [src/config/mod.rs:1340-1372]()
- `Config::use_rag(name, abort_signal)` orchestrates loading
- Temporary RAGs: Remove existing temp, create new via `Rag::init()`
- Named RAGs: Load if exists, otherwise create new
- Store as `config.rag = Some(Arc::new(rag))`
- Set `StateFlags::RAG` to indicate active state

**Sources:** [src/rag/mod.rs:59-125](), [src/config/mod.rs:1340-1372]()

---

## Document Processing

### Document Synchronization Pipeline

The `Rag::sync_documents()` method [src/rag/mod.rs:313-507]() handles the complete document ingestion pipeline:

```mermaid
graph TB
    subgraph "resolve_paths - src/rag/mod.rs:939-982"
        InputPaths["paths: &[String]"]
        ParseType["Parse path type"]
        RecursiveURLs["recursive_urls: IndexSet<br/>path.strip_suffix('**')"]
        URLs["urls: IndexSet<br/>is_url(path)"]
        ProtocolPaths["protocol_paths: IndexSet<br/>is_loader_protocol()"]
        LocalPaths["local_paths: IndexSet<br/>expand_glob_paths()"]
        DocumentPaths["document_paths: IndexSet"]
    end
    
    subgraph "Document Loading"
        LoadRecursive["load_recursive_url(loaders, url)<br/>crawl website"]
        LoadURL["load_url(loaders, url)<br/>fetch single page"]
        LoadProtocol["load_protocol_path(loaders, path)<br/>custom protocol"]
        LoadFile["load_file(loaders, path)<br/>read local file"]
        LoadedDocs["Vec<LoadedDocument><br/>{path, contents, metadata}"]
    end
    
    subgraph "Deduplication Logic"
        CurrentFiles["self.data.files<br/>IndexMap<FileId, RagFile>"]
        HashCalc["sha256(&contents)"]
        ToDeleted["to_deleted: IndexMap<hash, Vec<FileId>>"]
        HashMatch["Match by<br/>hash + path"]
        KeepExisting["Remove from<br/>to_deleted"]
        DeleteOld["Mark for<br/>deletion"]
    end
    
    subgraph "Text Splitting - src/rag/splitter.rs"
        ExtractExt["metadata.swap_remove<br/>(EXTENSION_METADATA)"]
        GetSep["get_separators(extension)<br/>file-type specific"]
        CreateSplitter["RecursiveCharacterTextSplitter::new<br/>(chunk_size, chunk_overlap, separator)"]
        SplitDoc["splitter.split_documents<br/>(&[document], &options)"]
        RagDocs["Vec<RagDocument><br/>{page_content, metadata}"]
    end
    
    subgraph "Embedding Generation - Rag::create_embeddings"
        CollectTexts["texts: Vec<String><br/>document.page_content"]
        AssignIDs["DocumentId::new<br/>(next_file_id, document_index)"]
        EmbedData["EmbeddingsData::new<br/>(texts, query=false)"]
        BatchLoop["Batch by<br/>batch_size"]
        ClientEmbed["embedding_client.embeddings<br/>(&chunk_data)"]
        Vectors["EmbeddingsOutput<br/>Vec<Vec<f32>>"]
    end
    
    subgraph "Index Rebuild - RagData"
        DelMethod["RagData::del<br/>(to_delete_file_ids)"]
        AddMethod["RagData::add<br/>(next_file_id, files, document_ids, embeddings)"]
        BuildHNSW["self.hnsw = self.data.build_hnsw()"]
        BuildBM25["self.bm25 = self.data.build_bm25()"]
    end
    
    InputPaths --> ParseType
    ParseType --> RecursiveURLs
    ParseType --> URLs
    ParseType --> ProtocolPaths
    ParseType --> LocalPaths
    ParseType --> DocumentPaths
    
    RecursiveURLs --> LoadRecursive
    URLs --> LoadURL
    ProtocolPaths --> LoadProtocol
    LocalPaths --> LoadFile
    
    LoadRecursive --> LoadedDocs
    LoadURL --> LoadedDocs
    LoadProtocol --> LoadedDocs
    LoadFile --> LoadedDocs
    
    LoadedDocs --> HashCalc
    CurrentFiles --> ToDeleted
    HashCalc --> HashMatch
    ToDeleted --> HashMatch
    HashMatch --> KeepExisting
    HashMatch --> DeleteOld
    
    LoadedDocs --> ExtractExt
    ExtractExt --> GetSep
    GetSep --> CreateSplitter
    CreateSplitter --> SplitDoc
    SplitDoc --> RagDocs
    
    RagDocs --> CollectTexts
    RagDocs --> AssignIDs
    CollectTexts --> EmbedData
    AssignIDs --> EmbedData
    EmbedData --> BatchLoop
    BatchLoop --> ClientEmbed
    ClientEmbed --> Vectors
    
    DeleteOld --> DelMethod
    Vectors --> AddMethod
    AddMethod --> BuildHNSW
    AddMethod --> BuildBM25
```

**Sources:** [src/rag/mod.rs:313-507](), [src/rag/mod.rs:939-982](), [src/rag/splitter.rs]()

### Document Loaders

Document loaders convert various file formats into plain text for embedding. The system supports custom loaders defined in the `document_loaders` configuration map.

| Format | Default Loader | Requirement |
|--------|---------------|-------------|
| `.pdf` | `pdftotext $1 -` | pdftotext (poppler-utils) |
| `.docx` | `pandoc --to plain $1` | pandoc |
| Others | Read as UTF-8 text | None |

The loader syntax uses `$1` for the input file and `$2` for the output file (stdout if omitted). Loaders are registered in [src/config/mod.rs:2402-2409]() and can be customized via `config.yaml` or the `AICHAT_DOCUMENT_LOADERS` environment variable [src/config/mod.rs:2337-2341]().

**Sources:** [src/config/mod.rs:2402-2409](), [src/config/mod.rs:2337-2341](), [config.example.yaml:64-70]()

### Text Chunking with RecursiveCharacterTextSplitter

Documents are split using `RecursiveCharacterTextSplitter` [src/rag/splitter.rs]() which attempts to split on natural boundaries:

**File-type specific separators** [src/rag/splitter.rs]()

The `get_separators()` function returns hierarchical separator lists:

| Extension | Separators (highest to lowest priority) |
|-----------|------------------------------------------|
| `.md`, `.mdx` | `\n## `, `\n### `, `\n#### `, `\n\n`, `\n`, `. `, ` ` |
| `.tex` | `\n\\chapter{`, `\n\\section{`, `\n\\subsection{`, `\n\n`, `\n`, `. `, ` ` |
| `.html` | `<body`, `<div`, `<p`, `<br`, `<li`, `<h1`, `\n\n`, `\n`, ` ` |
| `.rs`, `.py`, `.js`, etc. | `\nfn `, `\nclass `, `\ndef `, `\n\n`, `\n`, ` ` |
| Default | `\n\n`, `\n`, `. `, ` ` |

**Chunking Algorithm:**

```mermaid
graph TB
    RCSInit["RecursiveCharacterTextSplitter::new<br/>(chunk_size, chunk_overlap, separators)"]
    SplitDocs["split_documents<br/>(&[RagDocument], &options)"]
    
    subgraph "split_text - Recursive Logic"
        TryFirst["Try first separator<br/>in list"]
        Split["text.split(separator)"]
        CheckSize{"merged_size<br/>< chunk_size?"}
        Merge["Merge splits<br/>add overlap"]
        RecurseNext["Recurse with<br/>next separator"]
        FinalChunk["Create final chunk"]
    end
    
    RCSInit --> SplitDocs
    SplitDocs --> TryFirst
    TryFirst --> Split
    Split --> CheckSize
    CheckSize -->|Yes| Merge
    CheckSize -->|No| RecurseNext
    RecurseNext --> TryFirst
    Merge --> FinalChunk
```

**Chunking parameters:**
- `chunk_size`: Maximum characters per chunk (from `rag_chunk_size` config)
- `chunk_overlap`: Overlap between consecutive chunks (from `rag_chunk_overlap` config)
- Default overlap: `chunk_size / 20` [src/rag/mod.rs:190]()

The splitter recursively tries each separator until chunks fit within the size limit, preserving semantic boundaries where possible.

**Sources:** [src/rag/mod.rs:455-463](), [src/rag/mod.rs:190](), [src/rag/splitter.rs]()

### Embedding Batch Processing

`Rag::create_embeddings()` [src/rag/mod.rs:632-689]() handles batched embedding generation with retry logic:

**Batch Size Calculation:**

```mermaid
graph TB
    Start["EmbeddingsData<br/>{texts, query}"]
    GetModelBS["model.max_batch_size()<br/>or data.batch_size"]
    GetMaxTokens["model.max_input_tokens()"]
    
    CheckMaxTokens{"max_input_tokens<br/>is Some?"}
    CalcTokenBased["token_batch = max_input_tokens / chunk_size"]
    CompareBS["batch_size = min(token_batch, model_batch)"]
    UseModelBS["batch_size = model_batch or 1"]
    
    ChunkTexts["texts.chunks(batch_size.max(1))"]
    
    Start --> GetModelBS
    GetModelBS --> GetMaxTokens
    GetMaxTokens --> CheckMaxTokens
    CheckMaxTokens -->|Yes| CalcTokenBased
    CalcTokenBased --> CompareBS
    CheckMaxTokens -->|No| UseModelBS
    CompareBS --> ChunkTexts
    UseModelBS --> ChunkTexts
```

**Retry Mechanism:**

```rust
// src/rag/mod.rs:656-686
let retry_limit = env::var(get_env_name("embeddings_retry_limit"))
    .ok()
    .and_then(|v| v.parse::<u32>().ok())
    .unwrap_or(2);

for (index, texts) in batch_chunks.enumerate() {
    let chunk_data = EmbeddingsData { texts: texts.to_vec(), query };
    let mut retry = 0;
    let chunk_output = loop {
        retry += 1;
        match embedding_client.embeddings(&chunk_data).await {
            Ok(v) => break v,
            Err(e) if retry < retry_limit => {
                sleep(Duration::from_secs(2u64.pow(retry - 1))).await;
                continue;
            }
            Err(e) => return Err(e).context("Failed to create embedding")
        }
    };
    output.extend(chunk_output);
}
```

**Progress tracking:**
- Updates spinner with batch progress: "Creating embeddings [N/total]"
- Processes chunks sequentially to avoid rate limits

**Sources:** [src/rag/mod.rs:632-689](), [src/rag/mod.rs:656-686]()

---

## Search and Retrieval

The RAG system implements hybrid search combining vector similarity (HNSW) and keyword matching (BM25) with optional reranking.

### Dual Indexing Architecture

The RAG system maintains two independent search indices:

**HNSW (Hierarchical Navigable Small World) Index** [src/rag/mod.rs:777-781]()

```rust
// RagData::build_hnsw()
let hnsw = Hnsw::new(
    32,                  // M: max connections per layer
    self.vectors.len(),  // nb_data: expected data points
    16,                  // ef_construction: search accuracy during build
    200,                 // max_nb_connection: max connections
    DistCosine {}        // distance metric
);
let list: Vec<_> = self.vectors.iter()
    .map(|(k, v)| (v, k.0))  // (embedding, id)
    .collect();
hnsw.parallel_insert(&list);
```

- Fast approximate nearest neighbor search with O(log n) complexity
- Returns `Vec<Neighbour<f32>>` with `{d_id, distance}` pairs
- Used in `self.hnsw.parallel_search(&embeddings, top_k, ef=30)`

**BM25 Keyword Index** [src/rag/mod.rs:784-796]()

```rust
// RagData::build_bm25()
let mut documents = vec![];
for (file_index, file) in self.files.iter() {
    for (document_index, document) in file.documents.iter().enumerate() {
        let id = DocumentId::new(*file_index, document_index);
        documents.push(bm25::Document::new(id, &document.page_content))
    }
}
SearchEngineBuilder::<DocumentId>::with_documents(Language::English, documents)
    .k1(1.5)   // term frequency saturation
    .b(0.75)   // length normalization
    .build()
```

- Full-text search over document content with term frequency weighting
- Returns `Vec<SearchResult<DocumentId>>` with `{document: {id}, score}` tuples
- Used in `self.bm25.search(query, top_k)`

Both indices are rebuilt from `RagData` on load and after document synchronization [src/rag/mod.rs:502-504]().

**Sources:** [src/rag/mod.rs:777-796](), [src/rag/mod.rs:502-504]()

### Hybrid Search Pipeline

The search process uses `Rag::hybird_search()` [src/rag/mod.rs:509-575]() which orchestrates parallel vector and keyword searches:

```mermaid
graph TB
    subgraph "Rag::hybird_search - src/rag/mod.rs:509-575"
        Query["query: &str<br/>top_k: usize<br/>rerank_model: Option<&str>"]
        TokioJoin["tokio::join!<br/>(vector_search, keyword_search)"]
    end
    
    subgraph "Rag::vector_search - src/rag/mod.rs:577-609"
        SplitQuery["RecursiveCharacterTextSplitter<br/>split_text(query)"]
        QueryEmbed["EmbeddingsData::new<br/>(texts, query=true)"]
        CreateEmbed["self.create_embeddings<br/>(embeddings_data, None)"]
        HNSWSearch["self.hnsw.parallel_search<br/>(&embeddings, top_k, ef=30)"]
        VectorResults["Vec<(DocumentId, f32)><br/>score = 1.0 - distance"]
    end
    
    subgraph "Rag::keyword_search - src/rag/mod.rs:611-630"
        BM25Search["self.bm25.search<br/>(query, top_k)"]
        KeywordResults["Vec<(DocumentId, f32)><br/>BM25 score"]
    end
    
    subgraph "Fusion Logic"
        CheckReranker{"rerank_model<br/>is Some?"}
        MergeIDs["IndexSet<DocumentId><br/>deduplicate results"]
        GetDocTexts["documents_ids.iter()<br/>self.data.get(id).page_content"]
        RerankData["RerankData::new<br/>(query, documents, top_k)"]
        ClientRerank["client.rerank(&data)<br/>returns Vec<RerankResult>"]
        MapBack["documents_ids.get(item.index)"]
        RRFCall["reciprocal_rank_fusion<br/>(vec![vector_ids, keyword_ids],<br/>vec![1.125, 1.0], top_k)"]
        FinalIDs["Vec<DocumentId>"]
    end
    
    subgraph "Document Assembly"
        GetDocs["self.data.get(id)<br/>returns Option<&RagDocument>"]
        Output["Vec<(DocumentId, String)><br/>(id, page_content)"]
    end
    
    Query --> TokioJoin
    
    TokioJoin --> SplitQuery
    SplitQuery --> QueryEmbed
    QueryEmbed --> CreateEmbed
    CreateEmbed --> HNSWSearch
    HNSWSearch --> VectorResults
    
    TokioJoin --> BM25Search
    BM25Search --> KeywordResults
    
    VectorResults --> CheckReranker
    KeywordResults --> CheckReranker
    
    CheckReranker -->|Yes| MergeIDs
    MergeIDs --> GetDocTexts
    GetDocTexts --> RerankData
    RerankData --> ClientRerank
    ClientRerank --> MapBack
    MapBack --> FinalIDs
    
    CheckReranker -->|No| RRFCall
    RRFCall --> FinalIDs
    
    FinalIDs --> GetDocs
    GetDocs --> Output
```

**Sources:** [src/rag/mod.rs:509-575](), [src/rag/mod.rs:577-609](), [src/rag/mod.rs:611-630](), [src/rag/mod.rs:990-1013]()

### Reciprocal Rank Fusion (RRF)

When no reranker is configured, `reciprocal_rank_fusion()` [src/rag/mod.rs:990-1013]() combines vector and keyword results:

**Algorithm Implementation:**

```rust
// src/rag/mod.rs:990-1013
fn reciprocal_rank_fusion(
    list_of_document_ids: Vec<Vec<DocumentId>>,
    list_of_weights: Vec<f32>,
    top_k: usize,
) -> Vec<DocumentId> {
    let rrf_k = top_k * 2;
    let mut map: IndexMap<DocumentId, f32> = IndexMap::new();
    
    for (document_ids, weight) in list_of_document_ids.into_iter()
        .zip(list_of_weights.into_iter()) 
    {
        for (index, &item) in document_ids.iter().enumerate() {
            *map.entry(item).or_default() += 
                (1.0 / ((rrf_k + index + 1) as f32)) * weight;
        }
    }
    
    let mut sorted_items: Vec<(DocumentId, f32)> = map.into_iter().collect();
    sorted_items.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    
    sorted_items.into_iter().take(top_k).map(|(v, _)| v).collect()
}
```

**Call site:** [src/rag/mod.rs:558-564]()
```rust
let ids = reciprocal_rank_fusion(
    vec![vector_search_ids, keyword_search_ids],
    vec![1.125, 1.0],  // Vector search weighted higher
    top_k,
);
```

**Weight Distribution:**
- Vector search: 1.125 (12.5% preference for semantic similarity)
- Keyword search: 1.0 (baseline BM25 weight)
- `rrf_k = top_k * 2`: Normalization constant to prevent early ranks from dominating

This approach balances semantic understanding (embeddings) with exact term matching (keywords).

**Sources:** [src/rag/mod.rs:990-1013](), [src/rag/mod.rs:558-564]()

### Reranking Strategy

When `rerank_model` is configured [src/rag/mod.rs:530-556]():

1. Merge vector and keyword results into `IndexSet<DocumentId>` (deduplication)
2. Retrieve full document text for each ID
3. Call `client.rerank(query, documents, top_k)`
4. Reranker returns indices sorted by cross-attention relevance
5. Map indices back to DocumentIds and take top-k

Reranker models provide more accurate relevance scores than pure embedding similarity by analyzing query-document interactions.

**Sources:** [src/rag/mod.rs:530-556]()

### Vector Search Implementation

`Rag::vector_search()` [src/rag/mod.rs:577-609]() performs HNSW-based retrieval:

1. Split query into chunks using `RecursiveCharacterTextSplitter` (handles long queries)
2. Generate embeddings via `create_embeddings(texts, query=true)`
3. Call `hnsw.parallel_search(&embeddings, top_k, ef=30)`
4. Filter results by minimum similarity score (1.0 - distance)
5. Flatten multi-query results into single list

**Sources:** [src/rag/mod.rs:577-609]()

### Keyword Search Implementation

`Rag::keyword_search()` [src/rag/mod.rs:611-630]() performs BM25 retrieval:

1. Call `bm25.search(query, top_k)` - tokenizes query automatically
2. Extract `(DocumentId, score)` tuples
3. Filter by minimum BM25 score threshold
4. Return scored results

**Sources:** [src/rag/mod.rs:611-630]()

---

## Context Injection

### Template Variable Substitution

The `Config::rag_template()` method injects retrieved context into the prompt:

1. If no embeddings are retrieved, return the original query unchanged
2. Retrieve the template string (custom or default `RAG_TEMPLATE`)
3. Replace `__CONTEXT__` with concatenated document text
4. Replace `__INPUT__` with the user's query

Implementation is in [src/config/mod.rs:1477-1486](). The patched text becomes `Input.patched_text`, which overrides `Input.text` during message building.

**Sources:** [src/config/mod.rs:1477-1486]()

### Integration with Input System

RAG integrates into the input pipeline at the `Input::use_embeddings()` stage. This is called during input preparation, after file loading but before message building.

**Integration Flow:**

```mermaid
graph TB
    subgraph "Input Creation"
        FromStr["Input::from_str(text)"]
        FromFiles["Input::from_files(paths)"]
        InputStruct["Input struct<br/>{text, data, patched_text}"]
    end
    
    subgraph "Input::use_embeddings - src/config/input.rs"
        CheckRAG{"config.rag<br/>is Some?"}
        SearchRAG["config.search_rag<br/>(text, abort_signal)"]
        GetTemplate["config.rag_template<br/>(embeddings, text)"]
        PatchText["input.patched_text = Some(patched)"]
    end
    
    subgraph "Config::search_rag - src/config/mod.rs:1445-1458"
        GetRAG["self.rag.clone()"]
        GetConfig["rag.get_config()<br/>-> (reranker_model, top_k)"]
        RagSearch["rag.search<br/>(text, top_k, reranker_model, abort_signal)"]
        SetSources["rag.set_last_sources(source_ids)"]
        ReturnEmbed["return (embeddings, source_ids)"]
    end
    
    subgraph "Config::rag_template - src/config/mod.rs:1477-1486"
        CheckEmpty{"embeddings<br/>is empty?"}
        GetTemplate2["self.read().rag_template.clone()"]
        ReplaceContext["template.replace<br/>('__CONTEXT__', embeddings)"]
        ReplaceInput["template.replace<br/>('__INPUT__', text)"]
        ReturnPatched["return patched_text"]
    end
    
    subgraph "Message Building"
        BuildMessages["Input::build_messages()"]
        UsePatched{"patched_text<br/>is Some?"}
        UseOriginal["Use input.text"]
        UsePatch["Use patched_text"]
    end
    
    FromStr --> InputStruct
    FromFiles --> InputStruct
    InputStruct --> CheckRAG
    
    CheckRAG -->|Yes| SearchRAG
    CheckRAG -->|No| BuildMessages
    
    SearchRAG --> GetRAG
    GetRAG --> GetConfig
    GetConfig --> RagSearch
    RagSearch --> SetSources
    SetSources --> ReturnEmbed
    
    ReturnEmbed --> GetTemplate
    GetTemplate --> CheckEmpty
    CheckEmpty -->|No| GetTemplate2
    CheckEmpty -->|Yes| PatchText
    GetTemplate2 --> ReplaceContext
    ReplaceContext --> ReplaceInput
    ReplaceInput --> ReturnPatched
    ReturnPatched --> PatchText
    
    PatchText --> BuildMessages
    BuildMessages --> UsePatched
    UsePatched -->|Yes| UsePatch
    UsePatched -->|No| UseOriginal
```

**Key Methods:**

| Method | Location | Function |
|--------|----------|----------|
| `Config::search_rag()` | [src/config/mod.rs:1445-1458]() | Performs hybrid search, returns `(embeddings, source_ids)` |
| `Config::rag_template()` | [src/config/mod.rs:1477-1486]() | Applies template with `__CONTEXT__` and `__INPUT__` substitution |
| `Rag::search()` | [src/rag/mod.rs:295-311]() | Core search implementation with spinner |
| `Input::use_embeddings()` | [src/config/input.rs]() | Entry point for RAG integration in input pipeline |

This design ensures RAG context is transparent to downstream systems (Role, Session, Agent), as they only see the final patched text in messages.

**Sources:** [src/config/mod.rs:1445-1458](), [src/config/mod.rs:1477-1486](), [src/rag/mod.rs:295-311]()

---

## RAG Operations

### Editing Documents

The `.rag edit` command allows modifying the document list for an active RAG through `Config::edit_rag_docs()`:

1. Extract current document paths from the RAG
2. Write paths to a temporary file
3. Open the file in the user's editor
4. Parse the modified paths
5. Call `Rag::refresh_document_paths()` to rebuild embeddings

The implementation is in [src/config/mod.rs:1374-1408](). Document paths can include local files, URLs, or command outputs.

**Sources:** [src/config/mod.rs:1374-1408]()

### Rebuilding Embeddings

The `.rag rebuild` command forces re-embedding of all documents via `Config::rebuild_rag()` [src/config/mod.rs:1410-1420]():

**Process:**
1. Clone the active RAG instance
2. Extract current document paths
3. Call `Rag::refresh_document_paths()` with `refresh=true` flag [src/rag/mod.rs:131-150]()
4. Replace the old RAG with the newly rebuilt instance

**When to rebuild:**
- Switching to a different embedding model
- Fixing corrupted or inconsistent embeddings
- Updating documents that have changed content but retain same path
- Resolving index inconsistencies

The `refresh=true` flag in `sync_documents()` causes all existing files to be marked for deletion [src/rag/mod.rs:326-332](), forcing complete re-processing and re-embedding.

**Sources:** [src/config/mod.rs:1410-1420](), [src/rag/mod.rs:131-150](), [src/rag/mod.rs:326-332]()

### Viewing Sources

The `.rag sources` command displays which documents contributed to the last search result:

**Tracking mechanism:** [src/rag/mod.rs:206-229]()
1. After each search, `Rag::set_last_sources(ids)` is called
2. Method converts `DocumentId` to file paths with chunk indices
3. Groups by file path: `path (0-0, 0-1, 1-2)`
4. Stores formatted output in `last_sources: RwLock<Option<String>>`

**Display:** [src/config/mod.rs:1422-1430]()
- `Config::rag_sources()` retrieves stored sources
- Output format: One line per file with contributing chunk IDs
- Example: `docs/api.md (0-5,0-7,0-12)`

This enables users to verify the provenance of RAG-augmented responses and trace which specific document chunks informed the LLM's answer.

**Sources:** [src/rag/mod.rs:206-229](), [src/config/mod.rs:1422-1430]()

### Listing RAGs

`Config::list_rags()` [src/config/mod.rs:1460-1475]() enumerates available RAGs:

**Process:**
1. Scan `Config::rags_dir()` for `.yaml` files
2. Extract RAG names by stripping `.yaml` extension
3. Filter out temporary RAGs (name == `TEMP_RAG_NAME`)
4. Return sorted list of names

The listing excludes:
- Temporary RAGs (`temp.yaml`)
- Agent-specific RAGs (stored in agent directories, not global `rags/`)

Used by REPL tab completion and `.rag` command without arguments.

**Sources:** [src/config/mod.rs:1460-1475]()

---

## State Management

### RAG State in Config

The active RAG is stored as `Config.rag: Option<Arc<Rag>>` [src/config/mod.rs:172](). The `Arc` wrapper enables shared ownership across async operations. The `StateFlags::RAG` bit indicates RAG is active [src/config/mod.rs:450-452]().

State transitions:
- **Activate**: `Config::use_rag()` sets `config.rag = Some(Arc::new(rag))`
- **Query**: `Config.state()` checks `config.rag.is_some()` and sets `StateFlags::RAG`
- **Deactivate**: `Config::exit_rag()` calls `config.rag.take()` [src/config/mod.rs:1440-1443]()

**Sources:** [src/config/mod.rs:172](), [src/config/mod.rs:450-452](), [src/config/mod.rs:1440-1443]()

### Mutual Exclusivity with Agent

RAG can be used standalone or within an agent context. When using `.rag` in the REPL, the system enforces `agent.is_none()` [src/config/mod.rs:1345-1347](). However, agents can have embedded RAG instances, accessed via `Agent::rag()`.

**Sources:** [src/config/mod.rs:1345-1347]()

---

## Configuration Methods

### Setting RAG Parameters

RAG-specific configuration can be modified at runtime:

| Method | Description |
|--------|-------------|
| `Config::set_rag_reranker_model()` | Sets or updates the reranker model [src/config/mod.rs:803-816]() |
| `Config::set_rag_top_k()` | Sets the number of documents to retrieve [src/config/mod.rs:818-828]() |

These methods update either the global configuration or the active RAG instance if one exists. They validate that the specified models exist in the model registry.

**Sources:** [src/config/mod.rs:803-828]()

### Retrieving RAG Configuration

Current RAG settings can be queried through `Config::sysinfo()` [src/config/mod.rs:570-627](), which includes:
- `rag_reranker_model`: Current or configured reranker
- `rag_top_k`: Current or configured top-k value
- `rags_dir`: Path to RAG storage directory

If a RAG is active, `Rag::get_config()` provides instance-specific values [src/config/mod.rs:576-579]().

**Sources:** [src/config/mod.rs:576-579](), [src/config/mod.rs:570-627]()

---

## REPL Commands

The RAG system provides several REPL commands for interactive management. All commands validate state using `AssertState` patterns defined in [src/repl/mod.rs]().

| Command | Description | State Requirements | Function |
|---------|-------------|--------------------|----------|
| `.rag [NAME]` | Activate a RAG (or create temp RAG if no name) | No agent active | `Config::use_rag()` |
| `.rag edit` | Edit document list for active RAG | RAG must be active | `Config::edit_rag_docs()` |
| `.rag rebuild` | Rebuild embeddings from current documents | RAG must be active | `Config::rebuild_rag()` |
| `.rag sources` | Show documents used in last query | RAG must be active | `Config::rag_sources()` |
| `.rag reranker MODEL` | Set reranker model | RAG must be active | `Config::set_rag_reranker_model()` |
| `.rag top_k N` | Set number of results to retrieve | RAG must be active | `Config::set_rag_top_k()` |
| `.info` | Display current RAG configuration | RAG must be active | `Config::sysinfo()` |
| `.exit rag` | Deactivate the current RAG | RAG must be active | `Config::exit_rag()` |

**Command processing:**
- Commands parsed by REPL loop in [src/repl/mod.rs]()
- State validation via `cmd.assert_state(&config.read())?`
- Async execution for operations requiring I/O (init, edit, rebuild)
- Synchronous for configuration changes (reranker, top_k)

**Sources:** [src/config/mod.rs:1340-1443](), [src/config/mod.rs:803-828]()

---

## Integration Examples

### Using RAG in REPL

```
# Activate a RAG
.rag my_docs

# Ask a question (automatically uses RAG context)
How does the authentication system work?

# View which documents were used
.rag sources

# Deactivate RAG
.exit rag
```

### Using RAG with Sessions

RAG can be combined with sessions for persistent, context-aware conversations:

```
# Start a session with RAG
.session code_review
.rag codebase

# Multiple queries maintain session history + RAG context
Review the authentication module
What about the error handling?

# Session saves both conversation and RAG state
```

### RAG in Agent Context

Agents can have embedded RAG instances that activate automatically:

```
# Agent with built-in RAG
.agent code_assistant

# RAG is active within agent context
# Queries automatically retrieve from agent's documents
```

The agent's RAG is loaded from the agent's data directory and stored in `Agent::rag()` [src/config/mod.rs:1508]().

**Sources:** [src/config/mod.rs:1508]()

---

