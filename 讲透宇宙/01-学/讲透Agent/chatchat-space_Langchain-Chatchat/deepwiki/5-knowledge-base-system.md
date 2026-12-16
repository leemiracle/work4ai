<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 5 Knowledge Base System · fetched 2026-11-13 -->

# Knowledge Base System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py](libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)

</details>



## Purpose and Scope

The Knowledge Base System manages the complete lifecycle of knowledge bases in Langchain-Chatchat, from document ingestion and vectorization to retrieval and search. This page provides an overview of the KB architecture, core components, and data flows. For specific topics, see:
- [Knowledge Base Architecture](#5.1) - Service abstraction, storage layer, and metadata management
- [Vector Store Backends](#5.2) - FAISS, Milvus, Elasticsearch, and PostgreSQL implementations
- [Document Processing Pipeline](#5.3) - File upload, loading, chunking, and embedding
- [File-Based Chat](#5.4) - Temporary knowledge bases and ephemeral RAG

## System Overview

The Knowledge Base System implements the document ingestion and retrieval components of the RAG (Retrieval-Augmented Generation) pipeline. It handles multiple knowledge bases simultaneously, each containing documents that are processed, chunked, embedded, and stored in vector databases for semantic search. The system supports both persistent knowledge bases (stored in `KB_ROOT_PATH`) and temporary knowledge bases for one-off file-based queries.

**Key Responsibilities:**
- **Document Management**: Upload, store, and track documents in knowledge bases
- **Text Processing**: Load various file formats, split into chunks, enhance metadata
- **Vectorization**: Embed text chunks using configured embedding models
- **Vector Storage**: Store embeddings in pluggable vector database backends
- **Retrieval**: Perform similarity search with configurable scoring thresholds
- **Metadata Tracking**: Maintain database records of files, chunks, and embeddings

Sources: [README.md:48-57](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:1-30]()

## System Architecture

```mermaid
graph TB
    subgraph "API Layer"
        KBAPI["KB API Routes<br/>/knowledge_base/*<br/>create, list, delete, upload"]
    end
    
    subgraph "Service Factory Layer"
        KBServiceFactory["get_kb_service()<br/>Factory function"]
        SupportedVSType["SupportedVSType enum<br/>FAISS, MILVUS, ES, PG, etc."]
    end
    
    subgraph "KB Service Implementations"
        FaissKB["FaissKBService"]
        MilvusKB["MilvusKBService"]
        ESKB["ESKBService"]
        PGKB["PGKBService"]
    end
    
    subgraph "Core Utilities"
        KnowledgeFile["KnowledgeFile class<br/>file2docs(), docs2texts()"]
        PathUtils["Path utilities<br/>get_kb_path()<br/>get_doc_path()<br/>get_vs_path()"]
        LoaderDict["LOADER_DICT<br/>File extension → Loader mapping"]
        TextSplitter["make_text_splitter()<br/>Chunk size, overlap config"]
    end
    
    subgraph "Storage Layer"
        FileSystem["File System<br/>KB_ROOT_PATH/<br/>  kb_name/<br/>    content/<br/>    vector_store/"]
        VectorDB["Vector Databases<br/>Embeddings + metadata"]
        MetadataDB["Metadata DB<br/>knowledge_base_model<br/>knowledge_file_model<br/>file_doc_model"]
    end
    
    subgraph "Document Processing"
        DocLoaders["Document Loaders<br/>RapidOCRPDFLoader<br/>UnstructuredMarkdownLoader<br/>JSONLoader, CSVLoader, etc."]
        TitleEnhance["zh_title_enhance()<br/>Chinese title enhancement"]
    end
    
    KBAPI --> KBServiceFactory
    KBServiceFactory --> SupportedVSType
    SupportedVSType --> FaissKB
    SupportedVSType --> MilvusKB
    SupportedVSType --> ESKB
    SupportedVSType --> PGKB
    
    FaissKB --> KnowledgeFile
    MilvusKB --> KnowledgeFile
    ESKB --> KnowledgeFile
    PGKB --> KnowledgeFile
    
    KnowledgeFile --> PathUtils
    KnowledgeFile --> LoaderDict
    KnowledgeFile --> TextSplitter
    
    LoaderDict --> DocLoaders
    TextSplitter --> TitleEnhance
    
    FaissKB --> FileSystem
    FaissKB --> VectorDB
    FaissKB --> MetadataDB
    
    MilvusKB --> VectorDB
    MilvusKB --> MetadataDB
    
    PathUtils --> FileSystem
```

**Architecture Diagram: Knowledge Base System Components**

The system uses a factory pattern where `get_kb_service()` routes to the appropriate KB service implementation based on `vs_type` (vector store type). Each implementation extends the abstract `KBService` base class and implements operations like `do_create_kb()`, `do_add_doc()`, `do_search()`, etc.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:26-95](), [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-76]()

## Core Components

### KB Service Abstraction

The `KBService` base class defines the interface for all vector store implementations:

| Method | Purpose |
|--------|---------|
| `do_create_kb()` | Initialize knowledge base structure |
| `do_drop_kb()` | Delete knowledge base and all data |
| `do_init()` | Load vector store connection |
| `do_add_doc()` | Add document chunks to vector store |
| `do_delete_doc()` | Remove document from vector store |
| `do_search()` | Perform similarity search |
| `do_clear_vs()` | Clear all vectors while keeping structure |

Each vector store backend (FAISS, Milvus, Elasticsearch, PostgreSQL) implements these methods according to its specific API and capabilities.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:19-123]()

### Storage Organization

Knowledge bases are organized in a hierarchical directory structure:

```
KB_ROOT_PATH/
├── kb_name_1/
│   ├── content/              # Original uploaded documents
│   │   ├── file1.pdf
│   │   ├── file2.md
│   │   └── subfolder/
│   │       └── file3.docx
│   └── vector_store/         # Vector database files
│       ├── bge-large-zh-v1.5/   # Per embedding model
│       │   └── index.faiss
│       └── text-embedding-3-small/
│           └── index.faiss
└── kb_name_2/
    ├── content/
    └── vector_store/
```

**Path Management Functions:**
- `get_kb_path(kb_name)` → `KB_ROOT_PATH/kb_name`
- `get_doc_path(kb_name)` → `KB_ROOT_PATH/kb_name/content`
- `get_vs_path(kb_name, vector_name)` → `KB_ROOT_PATH/kb_name/vector_store/vector_name`
- `get_file_path(kb_name, doc_name)` → Full path with security validation

The system supports symlinks in the content directory, which are automatically resolved when listing files.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:33-94]()

### Document Loaders

The `LOADER_DICT` maps file extensions to appropriate document loader classes:

| Loader Class | Supported Extensions | Use Case |
|--------------|---------------------|----------|
| `RapidOCRPDFLoader` | `.pdf` | PDF with OCR capability |
| `RapidOCRDocLoader` | `.docx` | Word documents with OCR |
| `UnstructuredMarkdownLoader` | `.md` | Markdown files |
| `JSONLoader` | `.json` | JSON documents |
| `CSVLoader` | `.csv` | CSV files with encoding detection |
| `UnstructuredEmailLoader` | `.eml`, `.msg` | Email messages |
| `NotebookLoader` | `.ipynb` | Jupyter notebooks |

The system includes custom loaders in `chatchat.server.file_rag.document_loaders` for enhanced functionality (e.g., RapidOCR integration), falling back to Langchain community loaders when unavailable.

**Automatic Encoding Detection**: For `CSVLoader`, the system uses `chardet` to detect file encoding when not explicitly specified, preventing encoding errors during loading.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:97-217]()

### KnowledgeFile Class

The `KnowledgeFile` class encapsulates a single document in a knowledge base:

```python
# Core workflow
kb_file = KnowledgeFile(filename="document.pdf", knowledge_base_name="my_kb")
docs = kb_file.file2docs()           # Load document → List[Document]
chunks = kb_file.docs2texts(docs)     # Split → List[Document] with chunks
```

**Key Methods:**
- `file2docs(refresh=False)` - Loads raw document using appropriate loader
- `docs2texts(docs, zh_title_enhance, chunk_size, chunk_overlap)` - Splits documents into chunks
- `file2text()` - Combined load and split operation
- `file_exist()`, `get_mtime()`, `get_size()` - File metadata operations

**Text Splitting**: The system uses `make_text_splitter()` to create splitters based on configuration in `kb_settings.yaml`. Supported splitters include:
- `RecursiveCharacterTextSplitter` (default)
- `MarkdownHeaderTextSplitter` - Preserves markdown structure
- `SpacyTextSplitter` - Uses spaCy for language-aware splitting
- Tokenizer-based splitters (from tiktoken or HuggingFace)

**Chinese Title Enhancement**: When `ZH_TITLE_ENHANCE=True`, the system uses `zh_title_enhance()` to extract and prepend Chinese section titles to chunks, improving retrieval accuracy for Chinese documents.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:312-410]()

## Document Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "KB API<br/>/knowledge_base/upload_docs"
    participant Service as "KBService<br/>(FAISS/Milvus/etc)"
    participant KBFile as "KnowledgeFile"
    participant Loader as "Document Loader"
    participant Splitter as "Text Splitter"
    participant Enhance as "zh_title_enhance"
    participant Embed as "Embedding Model"
    participant VS as "Vector Store"
    participant DB as "Metadata DB"
    
    User->>API: Upload files to KB
    API->>Service: add_doc(kb_name, file)
    Service->>KBFile: Create KnowledgeFile instance
    
    Service->>KBFile: file2docs()
    KBFile->>Loader: get_loader(ext)
    Loader->>KBFile: List[Document]
    
    KBFile->>Splitter: make_text_splitter(chunk_size, overlap)
    Splitter->>KBFile: TextSplitter instance
    KBFile->>Splitter: split_documents(docs)
    Splitter->>KBFile: List[Document] chunks
    
    alt ZH_TITLE_ENHANCE enabled
        KBFile->>Enhance: zh_title_enhance(chunks)
        Enhance->>KBFile: Enhanced chunks
    end
    
    Service->>Embed: embed_documents(chunks)
    Embed->>Service: embeddings
    
    Service->>VS: add_documents(chunks, embeddings)
    VS->>Service: doc_ids
    
    Service->>DB: Insert file_doc_model records
    DB->>Service: Success
    
    Service->>API: {doc_count, doc_ids}
    API->>User: Upload complete
```

**Document Processing Sequence Diagram**

The processing pipeline transforms uploaded files through multiple stages:
1. **Loading**: File extension mapped to loader via `LOADER_DICT`
2. **Parsing**: Loader extracts text content and metadata
3. **Splitting**: Text divided into chunks with overlap
4. **Enhancement**: Optional title extraction for Chinese documents
5. **Embedding**: Chunks vectorized using configured embedding model
6. **Storage**: Vectors stored in vector database, metadata in SQL database

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:334-400](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:412-460]()

## Batch Processing

The `files2docs_in_thread()` function enables parallel document processing:

```python
files = [
    ("file1.pdf", "kb_name"),
    ("file2.md", "kb_name"),
    {"filename": "file3.docx", "kb_name": "kb_name", "custom_param": value}
]

for success, (kb_name, filename, result) in files2docs_in_thread(files):
    if success:
        docs = result  # List[Document]
    else:
        error = result  # Error message
```

This generator function uses `run_in_thread_pool()` to process multiple files concurrently, yielding results as they complete. It supports flexible input formats (tuples or dicts) and propagates exceptions as error messages.

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:423-460]()

## Retrieval and Search

### Search Flow

```mermaid
graph LR
    Query["User Query"] --> Service["KBService.search_docs()"]
    Service --> DoSearch["do_search(query, top_k, score_threshold)"]
    DoSearch --> EmbedQuery["Embed query"]
    EmbedQuery --> VSSearch["Vector similarity search"]
    VSSearch --> ScoreFilter["Filter by score_threshold"]
    ScoreFilter --> GetMetadata["Retrieve metadata from DB"]
    GetMetadata --> Format["format_reference()"]
    Format --> Response["List of source documents<br/>with URLs and content"]
```

**Search Process Diagram**

The search process:
1. Query text embedded using the same model as documents
2. Vector store performs similarity search (cosine/L2 distance)
3. Results filtered by `score_threshold` (configurable in `kb_settings.yaml`)
4. Metadata enriched from SQL database
5. Results formatted with download URLs via `format_reference()`

**Configuration Parameters:**
- `DEFAULT_VS_TYPE` - Which vector store to use (faiss, milvus, es, pg)
- `CHUNK_SIZE` - Size of text chunks (default: 250)
- `OVERLAP_SIZE` - Overlap between chunks (default: 50)
- `VECTOR_SEARCH_TOP_K` - Number of results to return (default: 3)
- `SCORE_THRESHOLD` - Minimum similarity score (default: 1.0)

Sources: [libs/chatchat-server/chatchat/server/knowledge_base/kb_service/milvus_kb_service.py:78-89](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:462-487]()

## CLI Operations

The `chatchat kb` command provides knowledge base management:

| Command | Description |
|---------|-------------|
| `chatchat kb --recreate-vs` | Recreate all knowledge bases from files |
| `chatchat kb -r` | Alias for --recreate-vs |
| `chatchat kb --help` | Show additional options |

**Example initialization workflow:**
```bash
# Initialize with default embedding model
chatchat kb -r

# Use specific embedding model
chatchat kb -r --embed-model=text-embedding-3-small
```

The initialization process:
1. Scans `KB_ROOT_PATH` for knowledge base directories
2. Lists all files in each `content/` directory
3. Processes files using configured `TEXT_SPLITTER_NAME` and `CHUNK_SIZE`
4. Embeds chunks using specified or default embedding model
5. Stores vectors in configured `DEFAULT_VS_TYPE`
6. Updates metadata database with file and chunk records

Sources: [README.md:229-257](), [docs/contributing/README_dev.md:79-88]()

## Configuration

Knowledge base behavior is controlled by `kb_settings.yaml`:

```yaml
DEFAULT_VS_TYPE: faiss                    # Vector store backend
CHUNK_SIZE: 250                           # Text chunk size
OVERLAP_SIZE: 50                          # Chunk overlap
ZH_TITLE_ENHANCE: true                    # Enable Chinese title extraction
TEXT_SPLITTER_NAME: ChineseRecursiveTextSplitter

# Vector store specific configurations
kbs_config:
  milvus:
    host: 127.0.0.1
    port: 19530
    user: ""
    password: ""
  milvus_kwargs:
    index_params:
      metric_type: "L2"
      index_type: "HNSW"
    search_params:
      metric_type: "L2"
      params: {ef: 10}
```

The settings system uses hot-reload: changes to `kb_settings.yaml` are detected and applied automatically without restarting the server.

Sources: [README.md:213-228]()

## Integration with Chat System

The Knowledge Base System integrates with the Chat System (see [Chat and RAG System](#6)) through the `search_local_knowledgebase` tool:

**Tool Registration:**
```python
@regist_tool()
def search_local_knowledgebase(
    query: str,
    knowledge_base_name: str,
    top_k: int = 3,
    score_threshold: float = 1.0
) -> str:
    # Retrieves relevant chunks from specified KB
    # Returns formatted context for LLM prompt
```

When an agent decides to use the knowledge base tool:
1. Agent calls tool with query and KB name
2. Tool performs similarity search via `KBService.search_docs()`
3. Results formatted and returned as observation
4. Agent includes context in next LLM prompt

This enables the RAG pattern where retrieved knowledge augments the LLM's generation capabilities.

Sources: [README.md:88-96]()

## Temporary Knowledge Bases

For ephemeral file-based chat without persistence, the system provides `memo_faiss_pool` - a dictionary of temporary FAISS vector stores. See [File-Based Chat](#5.4) for details on the `upload_temp_docs` and `file_chat` endpoints that enable one-off document queries without creating persistent knowledge bases.

Sources: High-level diagram "Diagram 4: Knowledge Base System Architecture"

---

