<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · page 7 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/bisheng/api/services/knowledge_imp.py](src/backend/bisheng/api/services/knowledge_imp.py)
- [src/backend/bisheng/api/services/patch_130.py](src/backend/bisheng/api/services/patch_130.py)
- [src/backend/bisheng/worker/knowledge/file_worker.py](src/backend/bisheng/worker/knowledge/file_worker.py)
- [src/backend/bisheng/worker/knowledge/qa.py](src/backend/bisheng/worker/knowledge/qa.py)
- [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py](src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py)
- [src/backend/scripts/converge_knowledge_rebuild_failed_state.py](src/backend/scripts/converge_knowledge_rebuild_failed_state.py)
- [src/backend/test/knowledge/test_rebuild_keeps_container_usable.py](src/backend/test/knowledge/test_rebuild_keeps_container_usable.py)

</details>



## Purpose and scope

This page surveys specialized platform concerns that connect document ingestion, background execution, retrieval, and the user-facing application. It stays at the subsystem level; use the child pages for implementation details. The supplied code shows knowledge-file processing and maintenance paths, including MinIO storage, Milvus and Elasticsearch operations, Celery workers, and Markdown conversion. [src/backend/bisheng/api/services/knowledge_imp.py:29-47]() [src/backend/bisheng/worker/knowledge/file_worker.py:7-27]() [src/backend/bisheng/api/services/patch_130.py:7-13]()

Sources: [src/backend/bisheng/api/services/knowledge_imp.py:29-47]() [src/backend/bisheng/worker/knowledge/file_worker.py:7-27]() [src/backend/bisheng/api/services/patch_130.py:7-13]()

## Document Processing Pipeline

Knowledge-file processing connects uploaded content to parsing, storage, and retrieval indexing. `process_file_task` delegates to `addEmbedding`; the worker module imports this processing entry point alongside file and vector deletion helpers. Markdown conversion is a related path for supported document types: `convert_file_to_md` dispatches DOCX, PPT, spreadsheet, HTML, and PDF inputs to format-specific handlers, then applies image URL replacement and post-processing. For details, see [Document Processing Pipeline](#7.1). [src/backend/bisheng/api/services/knowledge_imp.py:82-108]() [src/backend/bisheng/worker/knowledge/file_worker.py:7-12]() [src/backend/bisheng/api/services/patch_130.py:42-97]()

### Processing and indexing at a glance

This diagram maps the user-facing concepts to names present in the code. It is a high-level relationship map, not a complete call graph.

**Diagram: Knowledge-file processing concepts and code entities**

```mermaid
flowchart LR
    Upload["Uploaded knowledge file"] --> Worker["process_file_task"]
    Worker --> Embedding["addEmbedding"]
    Embedding --> Pipeline["KnowledgeFilePipeline"]
    Pipeline --> Chunks["KnowledgeChunksPipeline"]
    Chunks --> Milvus["KnowledgeRag.init_knowledge_milvus_vectorstore_sync"]
    Chunks --> Elasticsearch["KnowledgeRag.init_knowledge_es_vectorstore_sync"]
    Images["Parsed document images"] --> MinIO["async_images_to_minio"]
    Markdown["DOCX, PPT, spreadsheet, HTML, or PDF"] --> Convert["convert_file_to_md"]
    Convert --> Handlers["docx_handler / pptx_handler / excel_handler / html_handler / pdf_handler"]
    Handlers --> Post["post_processing"]
```

Sources: [src/backend/bisheng/api/services/knowledge_imp.py:29-47]() [src/backend/bisheng/api/services/knowledge_imp.py:66-108]() [src/backend/bisheng/api/services/knowledge_imp.py:111-132]() [src/backend/bisheng/api/services/patch_130.py:7-13]() [src/backend/bisheng/api/services/patch_130.py:42-97]()

### Storage and format conversion

The visible file-management code removes source, bounding-box, converted, and preview objects from MinIO when deleting a knowledge file. The Markdown conversion helper handles several document families and can replace local image references with MinIO paths. Details of loaders, chunking, previews, and conversion are in [Document Processing Pipeline](#7.1). [src/backend/bisheng/api/services/knowledge_imp.py:137-161]() [src/backend/bisheng/api/services/patch_130.py:42-97]() [src/backend/bisheng/api/services/patch_130.py:100-136]()

Sources: [src/backend/bisheng/api/services/knowledge_imp.py:137-161]() [src/backend/bisheng/api/services/patch_130.py:42-97]() [src/backend/bisheng/api/services/patch_130.py:100-136]()

## Asynchronous Task Processing

Celery workers handle knowledge-file copying, rebuilding, and QA insertion; the worker functions are decorated as Celery tasks. These paths update persisted file or knowledge state and coordinate changes to vector data. Rebuilds use Elasticsearch content and a selected embedding model to repopulate Milvus; failures are recorded at file level while the knowledge container is restored to `PUBLISHED`. For details on the task systems, including other workers and scheduling, see [Asynchronous Task Processing](#7.2). [src/backend/bisheng/worker/knowledge/file_worker.py:26-36]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:16-17]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:38-85]()

### Worker responsibilities

| Concern | Code entity | Role |
|---|---|---|
| File-copy task | `file_copy_celery` | Copies knowledge-file records and associated objects; the worker also coordinates vector-copy work. |
| Knowledge rebuild | `rebuild_knowledge_celery` | Rebuilds embeddings and updates file and knowledge state. |
| QA insertion | `insert_qa_celery` | Loads a QA record and its knowledge record, then calls `QA_save_knowledge`. |
| File processing entry point | `process_file_task` | Delegates processing to `addEmbedding`; the worker imports this helper. |

[src/backend/bisheng/worker/knowledge/file_worker.py:7-12]() [src/backend/bisheng/worker/knowledge/file_worker.py:30-36]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:16-17]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:38-85]() [src/backend/bisheng/worker/knowledge/qa.py:20-34]()

Sources: [src/backend/bisheng/worker/knowledge/file_worker.py:7-12]() [src/backend/bisheng/worker/knowledge/file_worker.py:30-36]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:16-17]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:38-85]() [src/backend/bisheng/worker/knowledge/qa.py:20-34]()

### Task and state relationships

The diagram connects task names to the state and storage operations visible in the worker code. It does not imply a specific queue configuration.

**Diagram: Knowledge maintenance tasks and code entities**

```mermaid
flowchart TD
    Copy["Knowledge file copy"] --> FileCopy["file_copy_celery"]
    FileCopy --> CopyRecord["KnowledgeFileDao.add_file"]
    FileCopy --> CopyObjects["get_minio_storage_sync / copy_object_sync"]
    FileCopy --> CopyVectors["copy_vector"]
    Rebuild["Embedding-model rebuild"] --> RebuildTask["rebuild_knowledge_celery"]
    RebuildTask --> ReadChunks["KnowledgeRag.init_knowledge_es_vectorstore_sync"]
    RebuildTask --> Embed["LLMService.get_bisheng_knowledge_embedding_sync"]
    RebuildTask --> UpdateMilvus["_rebuild_embeddings"]
    RebuildTask --> FileStatus["KnowledgeFileDao.update_status_bulk"]
    RebuildTask --> ContainerState["KnowledgeDao.update_one"]
    QA["QA insertion"] --> InsertQA["insert_qa_celery"]
    InsertQA --> SaveQA["QA_save_knowledge"]
```

Sources: [src/backend/bisheng/worker/knowledge/file_worker.py:30-36]() [src/backend/bisheng/worker/knowledge/file_worker.py:89-124]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:16-17]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:38-85]() [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:125-152]() [src/backend/bisheng/worker/knowledge/qa.py:20-34]()

### Rebuild state handling

A rebuild records success or failure on individual files and returns the knowledge container to `PUBLISHED`, including after an unexpected exception where the state update succeeds. The accompanying tests assert that a partial failure or rebuild exception must not leave the container `FAILED` or `REBUILDING`. For details on Celery wiring, scheduling, and other asynchronous workers, see [Asynchronous Task Processing](#7.2). [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:61-102]() [src/backend/test/knowledge/test_rebuild_keeps_container_usable.py:58-84]()

Sources: [src/backend/bisheng/worker/knowledge/rebuild_knowledge_worker.py:61-102]() [src/backend/test/knowledge/test_rebuild_keeps_container_usable.py:58-84]()

## Vector Search and Retrieval

Knowledge-file deletion initializes both Milvus and Elasticsearch clients and removes records associated with the specified document IDs. Rebuild logic reads chunk content through the Elasticsearch vector-store helper and writes updated embeddings through the rebuild path. These code paths show the two stores participating in knowledge maintenance; the supplied files do not describe the full query-time retrieval strategy. For details on initialization, hybrid retrieval, filtering, and knowledge-based tools, see [Vector Search and Retrieval](#7.3). [src/backend/bisheng/api/services/knowledge_imp.py:111-134]() [src/backend/worker/knowledge/rebuild_knowledge_worker.py:105-119]() [src/backend/worker/knowledge/rebuild_knowledge_worker.py:125-152]()

Sources: [src/backend/bisheng/api/services/knowledge_imp.py:111-134]() [src/backend/worker/knowledge/rebuild_knowledge_worker.py:105-119]() [src/backend/worker/knowledge/rebuild_knowledge_worker.py:125-152]()

## Internationalization and Theming

Internationalization and theming are part of the broader platform experience, but the supplied files do not expose their implementation. See [Internationalization and Theming](#7.4) for the locale pipeline, translation-key tooling, brand runtime configuration, and theme customization.

Sources: [src/backend/bisheng/api/services/knowledge_imp.py:1-49]()

## Frontend Request and Session Layer

The supplied files focus on backend knowledge processing and do not show frontend request wrappers, authentication tokens, or session handling. See [Frontend Request and Session Layer](#7.5) for request, login, error-boundary, and platform-access details.

Sources: [src/backend/bisheng/api/services/knowledge_imp.py:1-49]()

---

