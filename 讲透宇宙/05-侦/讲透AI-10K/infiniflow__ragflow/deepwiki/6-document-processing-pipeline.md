<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 6 Document Processing Pipeline · fetched 2026-11-19 -->

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dao/pipeline_operation_log.go](internal/dao/pipeline_operation_log.go)
- [internal/entity/pipeline.go](internal/entity/pipeline.go)
- [internal/entity/pipeline_process_end_at_removed_test.go](internal/entity/pipeline_process_end_at_removed_test.go)
- [internal/handler/ingestion_messages_test.go](internal/handler/ingestion_messages_test.go)
- [internal/ingestion/service/ingestion_service.go](internal/ingestion/service/ingestion_service.go)
- [internal/ingestion/task/pipeline_executor.go](internal/ingestion/task/pipeline_executor.go)
- [internal/ingestion/task/pipeline_executor_test.go](internal/ingestion/task/pipeline_executor_test.go)
- [internal/observability/ingestion_log.go](internal/observability/ingestion_log.go)
- [internal/observability/ingestion_log_endtime_test.go](internal/observability/ingestion_log_endtime_test.go)
- [internal/observability/ingestion_log_fix_test.go](internal/observability/ingestion_log_fix_test.go)
- [internal/observability/ingestion_log_names_test.go](internal/observability/ingestion_log_names_test.go)
- [internal/observability/ingestion_log_tdd_test.go](internal/observability/ingestion_log_tdd_test.go)
- [internal/observability/ingestion_log_test.go](internal/observability/ingestion_log_test.go)
- [internal/permission/database_source_test.go](internal/permission/database_source_test.go)
- [internal/service/dataset/ingestion.go](internal/service/dataset/ingestion.go)
- [internal/service/dataset/ingestion_messages_test.go](internal/service/dataset/ingestion_messages_test.go)
- [internal/service/ingestion_task_emit_names_test.go](internal/service/ingestion_task_emit_names_test.go)
- [internal/service/ingestion_task_service.go](internal/service/ingestion_task_service.go)
- [internal/service/ingestion_task_service_test.go](internal/service/ingestion_task_service_test.go)

</details>



## Purpose and Scope

The Document Processing Pipeline in RAGFlow orchestrates the end-to-end transformation of user-uploaded documents into indexed, semantically rich, and retrievable content. It covers the lifecycle from document upload, parsing of various file formats via `internal/ingestion/component/parser.go` [internal/ingestion/component/parser.go:1-121](), chunking of textual and table data, semantic content enhancement using LLMs (`internal/ingestion/component/vision_enhancement.go`) [internal/ingestion/component/vision_enhancement.go:17-48](), advanced vision-based OCR and layout recognition (`internal/ingestion/component/pdf_vision_dispatch.go`) [internal/ingestion/component/pdf_vision_dispatch.go:1-110](), all the way to indexing and knowledge compilation.

This page serves as a high-level overview of these processing stages and how they integrate with RAGFlow's system architecture. Detailed discussions and implementation specifics are provided in the child pages:

- [Document Parsing Strategies](#6.1) — Parser selection, dispatch, and supported formats (`internal/parser`, `internal/ingestion/component/parser.go`).
- [Chunking Methods](#6.2) — Chunker implementations, delimiters, overlap, and PDF position cropping.
- [Content Enhancement and Embedding](#6.3) — LLM-based extractors, tokenizers, and embedding generation.
- [DeepDoc: OCR, Layout and Table Recognition](#6.4) — ONNX .ort models, PDF layout analysis, OCR detect/recognize, and table recognition (`internal/deepdoc`).
- [Advanced RAG: Agentic Retrieval and Knowledge Graphs](#6.5) — Multi-step question decomposition, graph retrieval, mindmaps, and RAPTOR-style summarization (`internal/agentic_rag`).
- [Data Source Connectors](#6.6) — Connector registry with 30+ sources and the syncer service (`internal/syncer`).
- [Knowledge Compilation and Dataset Artifacts](#6.7) — Structure extraction, wiki/mindmap generation, and compilation templates (`internal/ingestion/knowledge_compile`).
- [Ingestion Pipeline Execution](#6.8) — Ingestion service, task consumption from NATS, pipeline params, component graphs, and indexing (`internal/ingestion/task`, `internal/ingestion/service`).

Sources:
- internal/ingestion/component/parser.go:1-121 [()...]()
- internal/ingestion/component/vision_enhancement.go:17-48 [()...]()
- internal/ingestion/component/pdf_vision_dispatch.go:1-110 [()...]()

---

## Pipeline Architecture Overview

The document processing pipeline is implemented as an asynchronous, multi-stage series of components that collectively convert raw documents into enriched knowledge units. When a document is uploaded, an ingestion task is enqueued via `IngestionTaskService.CreateForDocuments` [internal/service/ingestion_task_service.go:204-210](). Background workers consume tasks, apply format-specific parsers (`internal/ingestion/component/parser.go`) [internal/ingestion/component/parser.go:116-121](), chunk extracted content, optionally perform semantic enhancement via large language models [internal/ingestion/component/vision_enhancement.go:177-191](), and index the resulting data through `PipelineExecutor` [internal/ingestion/task/pipeline_executor.go:150-175]().

This flow is augmented by vision components for scanned or image-based documents that perform OCR and layout recognition via `maybeDispatchPDFVision` [internal/ingestion/component/pdf_vision_dispatch.go:69-110]() and `maybeDispatchImage` [internal/ingestion/component/media_dispatch.go:98-116]().

### Diagram: Document Processing Pipeline Architecture & Code Entity Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        userUpload["User uploads document"]
        taskQueue["Task Queue NATS JetStream"]
        worker["Ingestion Worker"]
        parser["Parser Selection and Dispatch"]
        chunker["Chunking Components"]
        enhancer["LLM-based Content Enhancement"]
        vision["Vision Processing OCR Layout Table"]
        advancedRAG["Advanced RAG Agentic Retrieval Graphs"]
        connectors["Data Source Connectors"]
        compiler["Knowledge Compilation Dataset Wiki Mindmaps"]
        indexer["Indexing and Storage"]
    end

    subgraph "CodeEntitySpace"
        apiRouter["cmd/ragflow_server.go --ingestor mode"]
        ingestionSvc["internal/ingestion/service/ingestion_service.go"]
        pipelineExecutor["internal/ingestion/task/pipeline_executor.go"]
        parserComp["internal/ingestion/component/parser.go"]
        chunkingComp["internal/ingestion/component/chunker.go"]
        enhancementComp["internal/ingestion/component/embedding.go"]
        visionComp["internal/ingestion/component/pdf_vision_dispatch.go"]
        visionEnhancementComp["internal/ingestion/component/vision_enhancement.go"]
        ragAgentic["internal/agentic_rag"]
        connectorRegistry["internal/syncer/connector.go"]
        knowledgeCompile["internal/ingestion/knowledge_compile"]
        pipelinePkg["internal/ingestion/pipeline/pipeline.go"]
    end

    userUpload --> taskQueue
    taskQueue --> worker
    worker --> ingestionSvc
    ingestionSvc --> pipelineExecutor
    pipelineExecutor --> parserComp
    parserComp --> chunker
    chunker --> enhancementComp
    parserComp --> visionComp
    enhancementComp --> visionEnhancementComp
    visionEnhancementComp --> advancedRAG
    advancedRAG --> compiler
    compiler --> indexer
    connectors --> ingestionSvc

    apiRouter -.-> userUpload
    pipelineExecutor -.-> pipelinePkg
```

Sources:  
- internal/ingestion/component/parser.go:116-121 [()...]()
- internal/ingestion/component/vision_enhancement.go:177-191 [()...]()
- internal/ingestion/component/pdf_vision_dispatch.go:69-110 [()...]()
- internal/ingestion/component/media_dispatch.go:98-116 [()...]()
- internal/service/ingestion_task_service.go:204-210 [()...]()
- internal/ingestion/task/pipeline_executor.go:150-175 [()...]()

---

## Task Lifecycle and Ingestion Execution

Ingestion tasks are generated upon document upload and managed through a lifecycle governed by `IngestionTaskService` (`internal/service/ingestion_task_service.go`) [internal/service/ingestion_task_service.go:123-135](). Tasks transit through statuses such as `CREATED`, `SCHEDULED`, `RUNNING`, and terminal states like `COMPLETED`, `FAILED`, or `STOPPED`.

The ingestion worker (`Ingestor` in `internal/ingestion/service/ingestion_service.go`) [internal/ingestion/service/ingestion_service.go:54-150]() orchestrates task dispatch, concurrency control via `maxConcurrency` [internal/ingestion/service/ingestion_service.go:64](), heartbeat renewal, and cancellation handling. Workers execute ingestion tasks by invoking `PipelineExecutor` (`internal/ingestion/task/pipeline_executor.go`) [internal/ingestion/task/pipeline_executor.go:75-90](), which coordinates parsing, chunking, and index writing.

For details on the task execution graph, progress sinks, and chunk caching, see [Ingestion Pipeline Execution](#6.8).

### Diagram: Ingestion Execution and Task Lifecycle Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        taskCreate["Create Task for Documents"]
        msgQueue["Message Queue Task Distribution"]
        taskWorker["Worker Task Claim and Heartbeat"]
        execPipeline["Execute Ingestion Canvas Pipeline"]
        sinkProgress["Progress Sink and Document State Update"]
    end

    subgraph "CodeEntitySpace"
        taskSvc["internal/service/ingestion_task_service.go"]
        ingestorSvc["internal/ingestion/service/ingestion_service.go"]
        pipelineExec["internal/ingestion/task/pipeline_executor.go"]
        pipelineLogDao["dao.PipelineOperationLogDAO"]
        docDao["dao.DocumentDAO"]
    end

    taskCreate --> msgQueue
    msgQueue --> taskWorker
    taskWorker --> execPipeline
    execPipeline --> sinkProgress

    taskCreate -.-> taskSvc
    taskWorker -.-> ingestorSvc
    execPipeline -.-> pipelineExec
    sinkProgress -.-> pipelineLogDao
    sinkProgress -.-> docDao
```

Sources:
- internal/service/ingestion_task_service.go:123-135 [()...]()
- internal/ingestion/service/ingestion_service.go:54-150 [()...]()
- internal/ingestion/task/pipeline_executor.go:75-90 [()...]()
- internal/dao/pipeline_operation_log.go:70-75 [()...]()

---

## Document Parsing Strategies (6.1)

RAGFlow selects parsers based on document file suffixes and configured parsing setups via `maybeDispatchPDFVision` [internal/ingestion/component/pdf_vision_dispatch.go:69-110]() and `maybeDispatchImage` [internal/ingestion/component/media_dispatch.go:98-116](). Supported formats include PDF, DOCX, Excel, Markdown, EPUB, HTML, email (EML/MBOX), and images. Parsers emit JSON-formatted items encapsulating document structure and content (`parser.ParseResult`) [internal/ingestion/component/parser.go:93-96]().

For parser selection rules, parameter schemas, and UI integration, see [Document Parsing Strategies](#6.1).

Sources:
- internal/ingestion/component/pdf_vision_dispatch.go:69-110 [()...]()
- internal/ingestion/component/media_dispatch.go:98-116 [()...]()
- internal/ingestion/component/parser.go:93-96 [()...]()

---

## Chunking Methods (6.2)

After parsing, document content is split into chunks suitable for indexing and retrieval. Chunker variants include token-length chunkers, title-based, general text chunking, table chunkers, and domain-specific chunkers tuned for Q&A, spreadsheets, presentations, and academic papers.

For a comprehensive explanation of chunking strategies, schema, and configuration, see [Chunking Methods](#6.2).

Sources:
- internal/ingestion/component/parser.go:116-150 [()...]()

---

## Content Enhancement and Embedding (6.3)

Following chunking, chunks are enhanced semantically by LLM-powered extractors providing keyword extraction, question generation, metadata tags, and other annotations (`internal/ingestion/component/vision_enhancement.go`) [internal/ingestion/component/vision_enhancement.go:17-48](). The tokenizer component enforces token limits suitable for embedding models.

For detailed coverage of extraction models, tokenizer usage, and embedding generation, see [Content Enhancement and Embedding](#6.3).

Sources:
- internal/ingestion/component/vision_enhancement.go:17-48 [()...]()

---

## DeepDoc: OCR, Layout and Table Recognition (6.4)

To support scanned PDFs and images, the DeepDoc backend provides OCR, layout analysis, and table structure recognition through ONNX runtime models via `parser.GetDocAnalyzer()` [internal/ingestion/component/media_dispatch.go:139-143](). It operates either as an embedded local process or via an HTTP remote server (`PDFParser`, `deepdocpdf.MockDocAnalyzer`) [internal/parser/parser/pdf_parser_common.go:57-113]().

For technical details, ONNX model usage, concurrency management, and integration points, see [DeepDoc: OCR, Layout and Table Recognition](#6.4).

Sources:
- internal/ingestion/component/media_dispatch.go:139-143 [()...]()
- internal/parser/parser/pdf_parser_common.go:57-113 [()...]()

---

## Advanced RAG: Agentic Retrieval and Knowledge Graphs (6.5)

RAGFlow extends basic document retrieval with multi-step question decomposition, agentic reasoning modes, retrieval graphs, hierarchical summarization via RAPTOR-style algorithms, and mindmaps (`internal/agentic_rag`).

For agentic retrieval algorithms, knowledge graph support, and summarization techniques, see [Advanced RAG: Agentic Retrieval and Knowledge Graphs](#6.5).

Sources:
- internal/ingestion/component/parser.go:1-50 [()...]()

---

## Data Source Connectors (6.6)

RAGFlow supports direct ingestion from over 30 external data sources such as Confluence, Jira, Google Drive, S3, WebDAV, Outlook, Teams, and Airtable through a modular connector registry. The syncer service manages incremental sync operations and credential refreshes.

For information on supported connectors, API design, and UI, see [Data Source Connectors](#6.6).

Sources:
- internal/ingestion/service/ingestion_service.go:1-30 [()...]()

---

## Knowledge Compilation and Dataset Artifacts (6.7)

Beyond per-document ingestion, RAGFlow supports dataset-level knowledge compilation, aggregating extracted structures into navigable artifacts such as wikis, mindmaps, and clustered document navigation trees using MAP-REDUCE-PLAN-REFINE style merges.

See [Knowledge Compilation and Dataset Artifacts](#6.7) for details on architecture, merge strategies, and artifact types.

Sources:
- internal/ingestion/service/ingestion_service.go:30-45 [()...]()

---

## Ingestion Pipeline Execution (6.8)

The ingestion pipeline executor (`PipelineExecutor` in `internal/ingestion/task/pipeline_executor.go`) [internal/ingestion/task/pipeline_executor.go:75-90]() acts as the runtime engine for executing ingestion tasks. It consumes tasks from NATS JetStream via ingestion workers, loads the configured canvas DSL, and runs the component graph to completion.

For an in-depth technical exploration of the executor lifecycle, state management, and indexing, see [Ingestion Pipeline Execution](#6.8).

Sources:
- internal/ingestion/task/pipeline_executor.go:75-90 [()...]()

---

## Summary

This parent-level overview captures the broad spectrum of document processing functionalities in RAGFlow, from user upload through parsing, chunking, enhancement, vision analysis, advanced retrieval techniques, external data syncing, knowledge compilation, and ingestion pipeline execution. Consult the linked child pages for implementation details.

---

