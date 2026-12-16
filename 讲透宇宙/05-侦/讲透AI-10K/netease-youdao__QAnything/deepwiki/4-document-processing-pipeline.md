<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 4 Document Processing Pipeline · fetched 2026-11-19 -->

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qanything_kernel/connector/rerank/rerank_for_online_client.py](qanything_kernel/connector/rerank/rerank_for_online_client.py)
- [qanything_kernel/core/retriever/general_document.py](qanything_kernel/core/retriever/general_document.py)
- [qanything_kernel/core/retriever/parent_retriever.py](qanything_kernel/core/retriever/parent_retriever.py)
- [qanything_kernel/core/tools/web_search_tool.py](qanything_kernel/core/tools/web_search_tool.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_backend.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_onnx_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_onnx_backend.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_server.py](qanything_kernel/dependent_server/embedding_server/embedding_server.py)
- [qanything_kernel/dependent_server/embedding_server/embedding_torch_backend.py](qanything_kernel/dependent_server/embedding_server/embedding_torch_backend.py)
- [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py](qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_backend.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_onnx_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_onnx_backend.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_server.py](qanything_kernel/dependent_server/rerank_server/rerank_server.py)
- [qanything_kernel/dependent_server/rerank_server/rerank_torch_backend.py](qanything_kernel/dependent_server/rerank_server/rerank_torch_backend.py)
- [qanything_kernel/utils/loader/json_loader.py](qanything_kernel/utils/loader/json_loader.py)
- [qanything_kernel/utils/loader/markdown_parser.py](qanything_kernel/utils/loader/markdown_parser.py)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [test/test.json](test/test.json)
- [test/test_result.txt](test/test_result.txt)

</details>



The Document Processing Pipeline in QAnything handles the transformation of raw user-uploaded documents into searchable knowledge bases. This pipeline is responsible for parsing different file types, chunking documents, generating embeddings, and storing them in appropriate databases to enable efficient retrieval during question answering. This document explains the architecture and flow of the document processing system, focusing on how documents are converted from their original format to vector representations.

For information about the question answering process that uses the processed documents, see [Two-Stage Retrieval Architecture](#2.1).

## Pipeline Overview

```mermaid
flowchart TD
    subgraph "Document Upload"
        API[API Endpoint] -->|Upload Document| MySQL[(MySQL DB)]
    end

    MySQL -->|Poll for Files with "gray" Status| InsertFilesServer["Insert Files Server"]

    subgraph "Document Processing"
        InsertFilesServer -->|Process File| LocalFileForInsert["LocalFileForInsert"]
        
        LocalFileForInsert -->|Split by File Type| FileTypeRouter{"File Type?"}
        
        FileTypeRouter -->|PDF| PDFParser["PDF Parser Server"]
        FileTypeRouter -->|Images| OCRServer["OCR Server"]
        FileTypeRouter -->|Text/Markdown| TextParser["Text Parser"]
        FileTypeRouter -->|Excel/Word| OfficeParser["Office Parser"]
        FileTypeRouter -->|URL| URLFetcher["URL Fetcher"]

        PDFParser --> MergeChunks
        OCRServer --> MergeChunks
        TextParser --> MergeChunks
        OfficeParser --> MergeChunks
        URLFetcher --> MergeChunks

        MergeChunks["Merge Short Chunks"] --> EnrichMetadata["Add Metadata"]
    end

    EnrichMetadata -->|Child Documents| ParentRetriever["Parent Retriever"]

    subgraph "Vector Processing"
        ParentRetriever -->|Generate Embeddings| EmbeddingServer["Embedding Server"]
        EmbeddingServer --> StoreEmbeddings["Store Documents and Embeddings"]
    end

    subgraph "Storage Systems"
        StoreEmbeddings -->|Document Vectors| Milvus[(Milvus Vector DB)]
        StoreEmbeddings -->|Full Text Index| ElasticSearch[(Elasticsearch)]
        StoreEmbeddings -->|Parent Documents| MySQL2[(MySQL DB)]
    end

    InsertFilesServer -->|Update Status to "green"/"red"| MySQL
```

Sources: [qanything_kernel/core/retriever/general_document.py:65-518](), [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:56-136](), [qanything_kernel/core/retriever/parent_retriever.py:186-211]()

## Insert Files Server

The Insert Files Server is the orchestrator of the document processing pipeline. It continuously polls the MySQL database for files with a "gray" status (newly uploaded but not yet processed) and processes them asynchronously.

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Server"
    participant MySQL as "MySQL DB"
    participant InsertServer as "Insert Files Server"
    participant Process as "Document Processing"
    
    Client->>API: Upload Document
    API->>MySQL: Store File (status="gray")
    
    loop Continuous Polling
        InsertServer->>MySQL: Query Files (status="gray")
        MySQL-->>InsertServer: File Information
        InsertServer->>MySQL: Update Status to "yellow"
        
        InsertServer->>Process: Process Document
        Process-->>InsertServer: Processing Results
        
        alt Success
            InsertServer->>MySQL: Update Status to "green"
        else Error
            InsertServer->>MySQL: Update Status to "red"
        end
    end
```

The server performs the following steps:

1. Poll MySQL for files with "gray" status
2. Update the file status to "yellow" (in progress)
3. Call the document processing functions
4. Update the status to "green" (success) or "red" (error) based on the outcome
5. Record processing metrics and statistics

The server distributes work among multiple workers to process files in parallel, with a modulo-based assignment to ensure even distribution.

Sources: [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:139-223](), [scripts/entrypoint.sh:68-69]()

## Document Parsing and Type-Specific Processing

The `LocalFileForInsert` class is responsible for processing different file types and converting them into a standard document format.

### Supported File Types and Processing Methods

| File Type | Processing Method | Implementation |
|-----------|-------------------|----------------|
| PDF | PDF Parser Server + Markdown conversion | `get_pdf_result_sync()` |
| Images (JPG/PNG) | OCR Server | `image_ocr_txt()` |
| Markdown | Custom Markdown parser | `convert_markdown_to_langchaindoc()` |
| Text | Text loader with encoding detection | `load_text()` |
| Word (.docx) | UnstructuredWordDocumentLoader | Via LangChain |
| Excel (.xlsx) | Excel to Markdown conversion | `excel_to_markdown()` |
| PowerPoint (.pptx) | UnstructuredPowerPointLoader | Via LangChain |
| CSV | CSVLoader | Via LangChain |
| JSON | JSONLoader | Custom implementation |
| Email (.eml) | UnstructuredEmailLoader | Via LangChain |
| URLs | Web content fetcher | `url_to_documents()` |
| FAQ | Direct conversion | Special handling |

Each file type has a specialized parsing method that extracts text and structural information from the source document.

Sources: [qanything_kernel/core/retriever/general_document.py:367-452](), [qanything_kernel/utils/loader/markdown_parser.py:182-288](), [qanything_kernel/utils/loader/json_loader.py:9-115]()

### Document Splitting Process

```mermaid
flowchart TD
    subgraph "File Type Detection"
        Start["split_file_to_docs()"] --> FileType{"Determine File Type"}
    end
    
    subgraph "Type-Specific Processing"
        FileType -->|PDF| PDF["Call PDF Parser Service"]
        FileType -->|Image| OCR["Call OCR Service"]
        FileType -->|Markdown| MD["Parse Markdown Structure"]
        FileType -->|Excel| XL["Convert to Markdown Tables"]
        FileType -->|Other| Default["Use Appropriate Loader"]
        
        PDF --> ExtractedText["Raw Extracted Text"]
        OCR --> ExtractedText
        MD --> ExtractedText
        XL --> ExtractedText
        Default --> ExtractedText
    end
    
    subgraph "Post-Processing"
        ExtractedText --> Metadata["inject_metadata()"]
        Metadata --> MergeShort["Merge Short Documents"]
        MergeShort --> TableExtraction["Table Processing (if needed)"]
    end
    
    TableExtraction --> FinalDocs["Document Chunks"]
```

After parsing, each document chunk is enriched with metadata including:
- User ID, knowledge base ID, file ID
- File name, location and URL (if applicable)
- Title hierarchy information (for structured documents)
- Table information (if applicable)
- Image references (if present)

Sources: [qanything_kernel/core/retriever/general_document.py:455-518](), [qanything_kernel/utils/loader/markdown_parser.py:30-157]()

## Document Embedding and Storage

Once the documents are parsed and chunked, they are processed by the Parent Retriever, which handles the embedding and storage process.

### Two-Level Chunking Strategy

QAnything uses a two-level chunking strategy:

1. **Parent Documents**: Larger chunks that preserve context (DEFAULT_PARENT_CHUNK_SIZE)
2. **Child Documents**: Smaller, more specific chunks for embedding and retrieval (DEFAULT_CHILD_CHUNK_SIZE)

This approach balances search precision with context preservation, ensuring that retrieved documents contain enough context for the LLM to generate accurate answers.

```mermaid
flowchart TD
    subgraph "Input"
        OriginalDoc["Original Document"]
    end
    
    subgraph "Parent-Child Split"
        OriginalDoc --> ParentSplitter["Parent Splitter"]
        ParentSplitter --> Parent1["Parent Document 1"]
        ParentSplitter --> Parent2["Parent Document 2"]
        
        Parent1 --> ChildSplitter1["Child Splitter"]
        Parent2 --> ChildSplitter2["Child Splitter"]
        
        ChildSplitter1 --> Child1["Child 1.1"]
        ChildSplitter1 --> Child2["Child 1.2"]
        ChildSplitter2 --> Child3["Child 2.1"]
        ChildSplitter2 --> Child4["Child 2.2"]
    end
    
    subgraph "Storage"
        Child1 --> MilvusStore["Milvus Vector DB"]
        Child2 --> MilvusStore
        Child3 --> MilvusStore
        Child4 --> MilvusStore
        
        Child1 --> ESStore["Elasticsearch"]
        Child2 --> ESStore
        Child3 --> ESStore
        Child4 --> ESStore
        
        Parent1 --> MySQLStore["MySQL DocStore"]
        Parent2 --> MySQLStore
    end
```

This design allows for efficient retrieval:
1. Vector search and keyword search are performed on child documents
2. When a child document is identified as relevant, its parent document is retrieved for context

Sources: [qanything_kernel/core/retriever/parent_retriever.py:159-185](), [qanything_kernel/core/retriever/parent_retriever.py:77-156]()

### Embedding Process

The embedding process converts text chunks into vector representations using the Embedding Server. The server uses either PyTorch or ONNX for efficient inference.

```mermaid
sequenceDiagram
    participant ParentRetriever
    participant EmbeddingServer
    participant Milvus
    participant ElasticSearch
    participant MySQL

    ParentRetriever->>ParentRetriever: Split into parent/child documents
    
    ParentRetriever->>EmbeddingServer: Batch document chunks
    EmbeddingServer-->>ParentRetriever: Vector embeddings
    
    ParentRetriever->>Milvus: Store child document vectors
    Milvus-->>ParentRetriever: Success response
    
    ParentRetriever->>ElasticSearch: Index child documents for text search
    ElasticSearch-->>ParentRetriever: Success response
    
    ParentRetriever->>MySQL: Store parent documents
    MySQL-->>ParentRetriever: Success response
```

The embedding server uses an efficient batching strategy to process multiple documents in parallel, with optimized memory usage.

Sources: [qanything_kernel/dependent_server/embedding_server/embedding_server.py:34-47](), [qanything_kernel/dependent_server/embedding_server/embedding_backend.py:22-48](), [qanything_kernel/dependent_server/embedding_server/embedding_onnx_backend.py:139-146]()

## Error Handling and Monitoring

The document processing pipeline includes comprehensive error handling and status tracking:

1. **Status tracking**: Files progress through states (gray → yellow → green/red)
   - Gray: Newly uploaded, not yet processed
   - Yellow: Currently being processed
   - Green: Successfully processed
   - Red: Error occurred during processing

2. **Timeout handling**: Both parsing and embedding processes have configurable timeouts to prevent hanging

3. **Error recovery**: If an error occurs, the system rolls back operations and sets the file status to "red"

4. **Metrics collection**: Processing times and resource usage are recorded for monitoring and optimization

Sources: [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:70-135]()

## Microservices Architecture

The document processing pipeline is implemented as a set of microservices that work together:

```mermaid
flowchart LR
    subgraph "Client"
        User["User"] --> API["API Server"]
    end
    
    subgraph "Processing Services"
        API --> InsertServer["Insert Files Server"]
        InsertServer --> EmbedServer["Embedding Server"]
        InsertServer --> PDFServer["PDF Parser Server"]
        InsertServer --> OCRServer["OCR Server"]
    end
    
    subgraph "Storage"
        EmbedServer --> Milvus[(Milvus Vector DB)]
        EmbedServer --> ES[(Elasticsearch)]
        InsertServer --> MySQL[(MySQL DB)]
    end
```

These services are deployed as separate processes within a Docker container, providing modularity and scalability. The `entrypoint.sh` script starts and manages these services.

Sources: [scripts/entrypoint.sh:60-70]()

## Performance Considerations

Several optimizations enhance the performance of the document processing pipeline:

1. **Batched processing**: Documents are processed in batches to optimize throughput
2. **Parallel workers**: Multiple worker processes handle document processing concurrently
3. **Efficient embedding**: ONNX runtime provides optimized model inference
4. **Short document merging**: Very short document chunks are merged to reduce overhead
5. **Specialized parsers**: Custom parsers for different document types optimize extraction

Key performance metrics:
- Parsing time (affected by document type and size)
- Embedding time (affected by chunk size and embedding model)
- Storage time (affected by database performance)

Sources: [qanything_kernel/core/retriever/general_document.py:487-517](), [qanything_kernel/dependent_server/insert_files_serve/insert_files_server.py:139-151]()

## Integration with the Question Answering System

The document processing pipeline creates the foundation for QAnything's question answering capabilities:

1. Documents are processed and stored in vector databases
2. When a user asks a question, the system retrieves relevant document chunks
3. Retrieved chunks are reranked for relevance using the Rerank Server
4. The most relevant chunks are passed to the LLM for answer generation

This pipeline ensures that documents are properly indexed and can be efficiently retrieved during the QA process.

Sources: [qanything_kernel/core/retriever/parent_retriever.py:212-247](), [qanything_kernel/connector/rerank/rerank_for_online_client.py:35-57]()

---

