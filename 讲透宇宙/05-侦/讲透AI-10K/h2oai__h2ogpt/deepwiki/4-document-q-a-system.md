<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 4 Document Q&A System · fetched 2026-11-19 -->

# Document Q&A System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/NGSL_1.2_stats.csv.zip](data/NGSL_1.2_stats.csv.zip)
- [docs/FINETUNE.md](docs/FINETUNE.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [finetune.py](finetune.py)
- [src/make_db.py](src/make_db.py)
- [tests/test_langchain_units.py](tests/test_langchain_units.py)

</details>



## Purpose and Scope

The Document Q&A System in h2oGPT enables users to ask questions about their documents and receive accurate, contextually relevant answers. This system integrates document processing, vector storage, and retrieval-augmented generation to provide a powerful, privacy-focused alternative to commercial solutions.

This document covers the technical details of how documents are processed, stored, retrieved, and used to generate answers. For information about LangChain integration specifically, see [LangChain Integration](#4.1). For details on supported document types, see [Supported Document Types](#4.2).

## System Architecture Overview

The Document Q&A System consists of several interconnected components that handle different stages of the document question-answering process:

```mermaid
flowchart TD
    subgraph "Document Ingestion"
        Upload["Document Upload"]
        DocProcess["Document Processing\n(path_to_docs)"]
        Chunking["Text Chunking\n(split_merge_docs)"]
        Embedding["Embedding Generation"]
    end

    subgraph "Vector Storage"
        VectorDB[("Vector Database\n(Chroma/FAISS/Weaviate/Qdrant)")]
        DBDir["Persistence Directory\n(get_persist_directory)"]
    end

    subgraph "Query Processing"
        UserQuery["User Query"]
        Retrieval["Context Retrieval\n(get_sources)"]
        Context["Document Context"]
        Generation["Answer Generation\n(_run_qa_db)"]
    end

    Upload --> DocProcess
    DocProcess --> Chunking
    Chunking --> Embedding
    Embedding --> VectorDB
    VectorDB <--> DBDir
    
    UserQuery --> Retrieval
    Retrieval --> VectorDB
    Retrieval --> Context
    Context --> Generation
    UserQuery --> Generation
```

Sources: 
- [src/make_db.py](src/make_db.py)
- [docs/README_LangChain.md](docs/README_LangChain.md)

## Document Ingestion Process

The document ingestion process converts raw documents into searchable vector embeddings:

```mermaid
flowchart LR
    Files["User Files\n(PDF, TXT, etc)"] --> FileToDoc["file_to_docs\n(path_to_docs)"]
    URLs["URLs"] --> URLToDoc["url_to_docs\n(path_to_docs)"]
    
    FileToDoc --> Documents["LangChain Documents"]
    URLToDoc --> Documents
    
    Documents --> Chunking["Text Chunking\n(split_merge_docs)"]
    
    Chunking --> Chunks["Document Chunks"]
    
    Chunks --> Embedding["Vector Embedding\n(create_or_update_db)"]
    
    EmbeddingModel["Embedding Model\n(HF or OpenAI)"] --> Embedding
    
    Embedding --> VectorDB[("Vector Database\n(db_type)")]
```

Sources:
- [src/make_db.py:118-396](src/make_db.py)
- [tests/test_langchain_units.py:79-176](tests/test_langchain_units.py)

### Database Creation

To create a document database, the system uses the `make_db_main` function, which handles the entire ingestion pipeline:

1. Documents are loaded from specified sources (files or URLs)
2. Text is extracted and processed using appropriate loaders
3. Text is chunked into smaller, manageable pieces
4. Embeddings are generated for each chunk
5. Embeddings are stored in the selected vector database

A database can be created via the command line or programmatically:

```bash
python src/make_db.py --user_path=user_path --collection_name=UserData
```

The function accepts numerous parameters to customize the ingestion process, including chunk size, embedding model, and database type.

Sources:
- [src/make_db.py:119-396](src/make_db.py)
- [docs/README_LangChain.md:176-195](docs/README_LangChain.md)

### Document Processing Details

The `path_to_docs` function processes documents using specialized loaders for each file type:

1. Files are identified by extension
2. Appropriate loaders are selected (e.g., PyMuPDF for PDFs)
3. Text is extracted, with special handling for media files (OCR, captions)
4. Metadata is added to each document for traceability
5. Documents are passed to chunking and embedding stages

Special handling is provided for different document types:
- PDFs can be processed using multiple methods (PyMuPDF, UnstructuredPDF, etc.)
- Image files can use OCR, DocTR, or caption generation
- Audio/video files can use transcription

Sources:
- [src/make_db.py:14-116](src/make_db.py)

## Query Processing Flow

When a user submits a question about their documents, the system follows this process:

```mermaid
flowchart TD
    Query["User Query"] --> RunQaDB["_run_qa_db()"]
    RunQaDB --> GetDB["get_db()"]
    GetDB --> VectorDB[("Vector Database")]
    RunQaDB --> GetSources["get_sources()"]
    GetSources --> VectorDB
    VectorDB --> RelevantDocs["Relevant Documents"]
    RelevantDocs --> BuildContext["Build Context"]
    BuildContext --> GenerateAnswer["LLM Answer Generation"]
    GenerateAnswer --> UserResponse["User Response"]
```

Sources:
- [tests/test_langchain_units.py:95-157](tests/test_langchain_units.py)

### Retrieval Process

The system retrieves relevant document chunks using semantic search:

1. The user query is embedded using the same embedding model used during ingestion
2. Vector similarity search finds the most relevant document chunks
3. A configurable number of chunks (top_k_docs) are retrieved
4. These chunks form the context provided to the LLM

Options for retrieval include:
- Selecting specific documents or subsets
- Filtering by metadata
- Using Hypothetical Document Embeddings (HYDE) to enhance retrieval

Sources:
- [tests/test_langchain_units.py:217-250](tests/test_langchain_units.py)

### Answer Generation

The retrieved document chunks are used to generate a contextually accurate answer:

1. Document chunks are assembled into a prompt context
2. The question and context are sent to the LLM
3. The LLM generates an answer based on the provided context
4. The system returns both the answer and the source references

The exact prompting strategy depends on the LLM and prompt template being used, with instruction-tuned models generally performing better.

Sources:
- [tests/test_langchain_units.py:63-94](tests/test_langchain_units.py)

## Supported Databases

The Document Q&A system supports multiple vector databases:

| Database | Type | Features | Best For |
|----------|------|----------|----------|
| Chroma | Persistent | Metadata filtering, Document storage | Default choice, general use |
| FAISS | In-memory | Fast similarity search | Quick prototyping, no persistence needed |
| Weaviate | Persistent | Hybrid search, Scalable | Large document collections |
| Qdrant | Persistent/In-memory | High performance, Filtering | Billion-scale vectors |

Each database can be selected via the `db_type` parameter when creating or accessing the database.

Sources:
- [docs/README_LangChain.md:373-514](docs/README_LangChain.md)

### Database Configuration

Databases are organized into "collections" (also called "langchain modes") that group related documents:

- **UserData**: Shared collection accessible to all users
- **MyData**: Personal, session-specific collection
- **Custom collections**: Can be created with specific names

Collections can be persistent (stored on disk) or temporary (in-memory only).

Sources:
- [docs/README_LangChain.md:517-597](docs/README_LangChain.md)

## Embedding Models

The system supports various embedding models to convert text into vector representations:

| Model Type | Examples | Features |
|------------|----------|----------|
| Hugging Face | BAAI/bge-large-en-v1.5, sentence-transformers/all-MiniLM-L6-v2 | Open-source, Local processing |
| OpenAI | text-embedding-ada-002 | High quality, API-based |

The embedding model significantly impacts the retrieval quality and can be chosen based on accuracy vs. speed tradeoffs.

Sources:
- [src/make_db.py:264-272](src/make_db.py)
- [docs/README_LangChain.md:364-370](docs/README_LangChain.md)

## Multi-User Support

The Document Q&A system supports both shared and personal document collections:

```mermaid
flowchart TD
    subgraph "Collection Types"
        SharedColl["Shared Collections\n(langchain_type=shared)"]
        PersonalColl["Personal Collections\n(langchain_type=personal)"]
    end
    
    subgraph "User Access"
        User1["User 1"]
        User2["User 2"]
        User3["User 3"]
    end
    
    User1 --> SharedColl
    User2 --> SharedColl
    User3 --> SharedColl
    
    User1 --> PersonalColl1["Personal Collection 1\n(user1/db_dir_Collection)"]
    User2 --> PersonalColl2["Personal Collection 2\n(user2/db_dir_Collection)"]
    User3 --> PersonalColl3["Personal Collection 3\n(user3/db_dir_Collection)"]
```

The directory structure reflects the collection type:
- Shared: `/db_dir_CollectionName/`
- Personal: `/users/username/db_dir_CollectionName/`

Sources:
- [docs/README_LangChain.md:517-597](docs/README_LangChain.md)

## Document Types

The system supports a wide range of document types through specialized loaders:

| Category | Types | Processing Method |
|----------|-------|-------------------|
| Text | TXT, MD, HTML, CSV, PDF, DOCX, PPTX, etc. | Direct text extraction |
| Images | PNG, JPG, TIFF, etc. | OCR, Captioning, DocTR |
| Audio | MP3, WAV, MP4, etc. | Speech-to-text transcription |
| Video | MP4, MPEG | Frame extraction, captioning |
| Meta | ZIP, URL lists | Recursive processing |

Sources:
- [docs/README_LangChain.md:22-127](docs/README_LangChain.md)

## Security and Privacy

The Document Q&A system is designed with privacy in mind:

1. All processing can be done locally without data leaving your environment
2. Document collections can be restricted by user
3. No data is sent to third-party services unless using external APIs (e.g., OpenAI)

For multi-user setups, personal collections ensure document privacy between users.

Sources:
- [docs/README_LangChain.md:517-597](docs/README_LangChain.md)

## Advanced Features

### Hypothetical Document Embeddings (HYDE)

HYDE enhances retrieval by:
1. Generating a hypothetical document that would answer the query
2. Embedding this hypothetical document
3. Using the embedding to find similar actual documents

This technique improves retrieval quality, especially for complex queries.

Sources:
- [README.md:25-28](README.md)

### Semantic Chunking

This feature intelligently breaks documents into semantically meaningful chunks rather than using fixed-size chunking, improving retrieval quality.

Sources:
- [README.md:28](README.md)

### Multiple Embedding Models

The system supports migrating between embedding models:

```python
_run_qa_db(query=query, use_openai_model=False, use_openai_embedding=False,
           hf_embedding_model="sentence-transformers/all-MiniLM-L6-v2",
           migrate_embedding_model=True)
```

This allows updating the embedding model without needing to reprocess all documents.

Sources:
- [tests/test_langchain_units.py:318-362](tests/test_langchain_units.py)

## Troubleshooting

### Common Issues

1. **Missing source links**: Source links require the original documents to still be present on the host system
2. **FAISS filtering limitations**: Subset by document does not function for FAISS databases
3. **Embedding distribution**: Different embedding models have different score distributions, affecting reference quality

Sources:
- [docs/README_LangChain.md:526-530](docs/README_LangChain.md)
- [docs/README_LangChain.md:364-370](docs/README_LangChain.md)

## Integration with h2oGPT

The Document Q&A system integrates with other h2oGPT components:

```mermaid
flowchart TD
    WebUI["Gradio Web UI"] --> LangChainMode["LangChain Mode Selection"]
    LangChainMode --> DocQASystem["Document Q&A System"]
    DocQASystem --> VectorDB[("Vector Database")]
    DocQASystem --> LLMSystem["LLM System"]
    
    Upload["File Upload"] --> DocQASystem
    URL["URL Input"] --> DocQASystem
    Text["Text Input"] --> DocQASystem
    
    VectorDB --> Retrieval["Document Retrieval"]
    Retrieval --> Context["Context Assembly"]
    Context --> LLMSystem
    UserQuery["User Query"] --> LLMSystem
    LLMSystem --> Response["Generated Response"]
```

Sources:
- [README.md:11-77](README.md)

This technical overview provides a comprehensive understanding of the Document Q&A system within h2oGPT, its components, and how they work together to provide an effective document question-answering capability.

---

