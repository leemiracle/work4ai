<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 5 LLM and RAG Extensions · fetched 2026-11-19 -->

# LLM and RAG Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/2.developers/4.user-guide/90.development/10.troubleshooting.md](docs/2.developers/4.user-guide/90.development/10.troubleshooting.md)
- [integration_tests/xpack/test_parsers.py](integration_tests/xpack/test_parsers.py)
- [pyproject.toml](pyproject.toml)
- [python/pathway/xpacks/llm/_parser_utils.py](python/pathway/xpacks/llm/_parser_utils.py)
- [python/pathway/xpacks/llm/parsers.py](python/pathway/xpacks/llm/parsers.py)
- [python/pathway/xpacks/llm/tests/test_parsers.py](python/pathway/xpacks/llm/tests/test_parsers.py)
- [python/pathway/xpacks/llm/tests/test_vector_store.py](python/pathway/xpacks/llm/tests/test_vector_store.py)
- [python/pathway/xpacks/llm/vector_store.py](python/pathway/xpacks/llm/vector_store.py)

</details>



This document covers Pathway's LLM and RAG (Retrieval-Augmented Generation) extension pack (`pathway.xpacks.llm`), which provides comprehensive AI/ML capabilities for building intelligent document processing pipelines, vector search systems, and question-answering applications. The extension pack includes document parsers, embedding integrations, vector stores, and RAG implementations that work seamlessly with Pathway's streaming data processing framework.

For general data processing capabilities, see [Advanced Data Processing](#4). For specific indexing and search functionality beyond vector search, see [Indexing and Search](#4.4).

## Extension Pack Overview

The LLM extension pack is distributed as an optional dependency group that extends Pathway's core functionality with AI/ML capabilities. The extension provides three main areas of functionality: document processing and parsing, vector storage and search, and complete RAG question-answering systems.

### LLM Extension Architecture

```mermaid
graph TB
    subgraph "Document Processing Layer"
        Utf8Parser["Utf8Parser"]
        UnstructuredParser["UnstructuredParser"] 
        DoclingParser["DoclingParser"]
        ImageParser["ImageParser"]
        SlideParser["SlideParser"]
    end
    
    subgraph "LLM Integration Layer"
        OpenAIChat["llms.OpenAIChat"]
        LiteLLMChat["llms.LiteLLMChat"]
        CohereChat["llms.CohereChat"]
        OpenAIEmbedder["OpenAIEmbedder"]
        SentenceTransformer["SentenceTransformer"]
    end
    
    subgraph "Vector Storage & Search"
        VectorStoreServer["VectorStoreServer"]
        DocumentStore["DocumentStore"]
        DocumentStoreClient["DocumentStoreClient"] 
        DefaultKnnFactory["DefaultKnnFactory"]
    end
    
    subgraph "RAG Systems"
        BaseRAGQuestionAnswerer["BaseRAGQuestionAnswerer"]
        AdaptiveRAGQuestionAnswerer["AdaptiveRAGQuestionAnswerer"]
        QASummaryRestServer["QASummaryRestServer"]
        RAGClient["RAGClient"]
    end
    
    subgraph "External Framework Integration"
        LangChainComponents["langchain_core.embeddings.Embeddings<br/>langchain_core.documents.BaseDocumentTransformer"]
        LlamaIndexComponents["llama_index.core.schema.TransformComponent<br/>llama_index.core.base.embeddings.BaseEmbedding"]
    end
    
    Utf8Parser --> VectorStoreServer
    UnstructuredParser --> VectorStoreServer
    DoclingParser --> VectorStoreServer
    ImageParser --> VectorStoreServer
    
    VectorStoreServer --> DocumentStore
    DocumentStore --> DefaultKnnFactory
    DefaultKnnFactory --> OpenAIEmbedder
    
    VectorStoreServer --> BaseRAGQuestionAnswerer
    BaseRAGQuestionAnswerer --> AdaptiveRAGQuestionAnswerer
    BaseRAGQuestionAnswerer --> QASummaryRestServer
    
    OpenAIChat --> DoclingParser
    LiteLLMChat --> ImageParser
    
    LangChainComponents --> VectorStoreServer
    LlamaIndexComponents --> VectorStoreServer
    
    VectorStoreServer --> DocumentStoreClient
    QASummaryRestServer --> RAGClient
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-376](), [python/pathway/xpacks/llm/parsers.py:48-1001](), [pyproject.toml:56-71]()

## Document Processing Pipeline

The document processing pipeline transforms raw documents into structured, searchable content through a series of parsing and transformation steps. The system supports multiple document formats and provides both synchronous and asynchronous processing capabilities.

### Document Parser Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        RawBytes["bytes"]
        TextContent["str"]
        PDFFiles["PDF files"]
        ImageFiles["Image files"]
        PPTXFiles["PPTX files"]
    end
    
    subgraph "Parser Layer"
        Utf8Parser["Utf8Parser<br/>__wrapped__(contents: bytes|str)"]
        UnstructuredParser["UnstructuredParser<br/>partition_kwargs<br/>chunking_mode: ChunkingMode"]
        DoclingParser["DoclingParser<br/>image_parsing_strategy<br/>table_parsing_strategy<br/>multimodal_llm"]
        ImageParser["ImageParser<br/>parse_prompt<br/>detail_parse_schema"]
        SlideParser["SlideParser<br/>_convert_pptx_to_pdf"]
    end
    
    subgraph "Processing Utilities"
        HybridChunker["_HybridChunker<br/>merge_peers: bool"]
        HierarchicalChunker["_HierarchicalChunker<br/>chunk(dl_doc: DoclingDocument)"]
        ParserUtils["parse_images<br/>parse_image<br/>maybe_downscale"]
    end
    
    subgraph "Vision LLM Processing"
        VisionLLM["multimodal_llm<br/>DEFAULT_VISION_MODEL"]
        ImageDescriptions["parse_visual_data<br/>DEFAULT_IMAGE_PARSE_PROMPT"]
        TableDescriptions["DEFAULT_TABLE_PARSE_PROMPT"]
    end
    
    subgraph "Output Format"
        ParsedDocs["list[tuple[str, dict]]<br/>text + metadata"]
    end
    
    RawBytes --> Utf8Parser
    TextContent --> Utf8Parser
    RawBytes --> UnstructuredParser
    PDFFiles --> DoclingParser
    ImageFiles --> ImageParser
    PPTXFiles --> SlideParser
    
    DoclingParser --> HybridChunker
    HybridChunker --> HierarchicalChunker
    DoclingParser --> VisionLLM
    ImageParser --> ParserUtils
    ParserUtils --> VisionLLM
    VisionLLM --> ImageDescriptions
    VisionLLM --> TableDescriptions
    
    Utf8Parser --> ParsedDocs
    UnstructuredParser --> ParsedDocs
    DoclingParser --> ParsedDocs
    ImageParser --> ParsedDocs
    SlideParser --> ParsedDocs
```

Sources: [python/pathway/xpacks/llm/parsers.py:48-1001](), [python/pathway/xpacks/llm/_parser_utils.py:302-440]()

### Parser Implementation Details

The document parsing system provides several specialized parsers, each optimized for different content types:

| Parser Class | Input Format | Key Features | Configuration |
|--------------|--------------|--------------|---------------|
| `Utf8Parser` | `bytes`, `str` | Simple UTF-8 decoding | None |
| `UnstructuredParser` | Various formats | Uses unstructured.io library | `chunking_mode`, `partition_kwargs` |
| `DoclingParser` | PDF | Advanced PDF parsing with vision LLM | `image_parsing_strategy`, `table_parsing_strategy` |
| `ImageParser` | Image files | Vision LLM analysis | `parse_prompt`, `detail_parse_schema` |
| `SlideParser` | PPTX, PDF slides | Presentation parsing | Requires LibreOffice |

The `UnstructuredParser` supports multiple chunking modes defined in the `ChunkingMode` type alias: `"single"`, `"elements"`, `"paged"`, `"basic"`, `"by_title"`.

Sources: [python/pathway/xpacks/llm/parsers.py:81-82](), [python/pathway/xpacks/llm/parsers.py:334-484]()

## Vector Store and Search System

The vector store system provides real-time document indexing and similarity search capabilities. The `VectorStoreServer` builds a complete document processing pipeline and exposes REST API endpoints for querying the indexed content.

### Vector Store Server Architecture

```mermaid
graph TB
    subgraph "VectorStoreServer Pipeline"
        InputDocs["*docs: pw.Table"]
        ParserStage["parser: Callable | pw.UDF"]
        SplitterStage["splitter: Callable | pw.UDF"]
        PostProcessors["doc_post_processors: list[Callable]"]
        EmbedderStage["embedder: pw.UDF"]
        IndexStage["DefaultKnnFactory"]
    end
    
    subgraph "REST API Endpoints"
        RetrieveEndpoint["/v1/retrieve<br/>RetrieveQuerySchema"]
        StatisticsEndpoint["/v1/statistics<br/>StatisticsQuerySchema"] 
        InputsEndpoint["/v1/inputs<br/>InputsQuerySchema"]
    end
    
    subgraph "Query Processing"
        RetrieveQuery["retrieve_query<br/>query: str<br/>k: int<br/>metadata_filter: str<br/>filepath_globpattern: str"]
        StatisticsQuery["statistics_query<br/>file_count, last_updated"]
        InputsQuery["inputs_query<br/>metadata filtering"]
    end
    
    subgraph "Web Server Infrastructure"
        PathwayWebserver["pw.io.http.PathwayWebserver<br/>host, port, with_cors"]
        RestConnector["pw.io.http.rest_connector<br/>autocommit_duration_ms: 50"]
        EndpointDocumentation["pw.io.http.EndpointDocumentation"]
    end
    
    subgraph "Caching & Persistence"
        CacheBackend["cache_backend: pw.persistence.Backend"]
        PersistenceConfig["pw.persistence.Config<br/>UDF_CACHING mode"]
        FilesystemBackend["Backend.filesystem('./Cache')"]
    end
    
    InputDocs --> ParserStage
    ParserStage --> SplitterStage
    SplitterStage --> PostProcessors
    PostProcessors --> EmbedderStage
    EmbedderStage --> IndexStage
    
    IndexStage --> RetrieveQuery
    IndexStage --> StatisticsQuery
    IndexStage --> InputsQuery
    
    RetrieveQuery --> RetrieveEndpoint
    StatisticsQuery --> StatisticsEndpoint
    InputsQuery --> InputsEndpoint
    
    RetrieveEndpoint --> PathwayWebserver
    StatisticsEndpoint --> PathwayWebserver
    InputsEndpoint --> PathwayWebserver
    
    PathwayWebserver --> RestConnector
    RestConnector --> EndpointDocumentation
    
    EmbedderStage --> CacheBackend
    CacheBackend --> PersistenceConfig
    PersistenceConfig --> FilesystemBackend
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-169](), [python/pathway/xpacks/llm/vector_store.py:94-168]()

### Framework Integration Methods

The `VectorStoreServer` provides factory methods for integration with popular ML frameworks:

```mermaid
graph LR
    subgraph "LangChain Integration"
        LCEmbeddings["langchain_core.embeddings.Embeddings"]
        LCSplitter["langchain_core.documents.BaseDocumentTransformer"]
        LCFactory["from_langchain_components"]
    end
    
    subgraph "LlamaIndex Integration" 
        LITransformations["llama_index.core.schema.TransformComponent"]
        LIEmbedding["llama_index.core.base.embeddings.BaseEmbedding"]
        LIFactory["from_llamaindex_components"]
    end
    
    subgraph "Pathway Native"
        PWEmbedder["embedder: pw.UDF"]
        PWParser["parser: Callable | pw.UDF"]
        PWConstructor["VectorStoreServer.__init__"]
    end
    
    LCEmbeddings --> LCFactory
    LCSplitter --> LCFactory
    LCFactory --> PWConstructor
    
    LITransformations --> LIFactory
    LIEmbedding --> LIFactory
    LIFactory --> PWConstructor
    
    PWEmbedder --> PWConstructor
    PWParser --> PWConstructor
```

Sources: [python/pathway/xpacks/llm/vector_store.py:174-216](), [python/pathway/xpacks/llm/vector_store.py:218-290]()

## Client and Query Interface

The system provides client interfaces for querying vector stores and managing document collections. The `DocumentStoreClient` (which replaces the deprecated `VectorStoreClient`) handles HTTP communication with the server endpoints.

### Query Schema Definitions

The vector store server defines several schema classes for different types of queries:

- `RetrieveQuerySchema`: For similarity search queries with parameters `query`, `k`, `metadata_filter`, and `filepath_globpattern`
- `StatisticsQuerySchema`: For server statistics requests  
- `InputsQuerySchema`: For listing indexed documents with filtering options

The server uses `pw.io.http.rest_connector` to handle HTTP requests and automatically converts between query schemas and internal table representations.

Sources: [python/pathway/xpacks/llm/vector_store.py:109-142](), [python/pathway/xpacks/llm/vector_store.py:356-375]()

## Configuration and Dependencies

The LLM extension pack requires additional dependencies that are organized into several optional dependency groups in the project configuration:

### Dependency Groups

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `xpack-llm` | Core LLM integrations | `openai`, `litellm`, `cohere`, `langchain`, `llama-index-core` |
| `xpack-llm-local` | Local ML inference | `sentence_transformers`, `transformers` |
| `xpack-llm-docs` | Document processing | `docling`, `unstructured`, `python-docx` |

The extension pack integrates with Pathway's caching and persistence systems, supporting multiple cache strategies including `InMemoryCache`, `DiskCache`, and `DefaultCache` for UDF operations.

Sources: [pyproject.toml:56-84](), [python/pathway/xpacks/llm/vector_store.py:144-161]()

---

