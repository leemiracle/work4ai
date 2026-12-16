<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 4 Knowledge Base and RAG System · fetched 2026-11-19 -->

# Knowledge Base and RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/datasets/data_source.py](api/controllers/console/datasets/data_source.py)
- [api/controllers/console/datasets/datasets.py](api/controllers/console/datasets/datasets.py)
- [api/controllers/console/datasets/datasets_document.py](api/controllers/console/datasets/datasets_document.py)
- [api/controllers/console/datasets/datasets_segments.py](api/controllers/console/datasets/datasets_segments.py)
- [api/controllers/console/datasets/external.py](api/controllers/console/datasets/external.py)
- [api/controllers/console/datasets/metadata.py](api/controllers/console/datasets/metadata.py)
- [api/controllers/console/tag/tags.py](api/controllers/console/tag/tags.py)
- [api/controllers/inner_api/plugin/agent_config.py](api/controllers/inner_api/plugin/agent_config.py)
- [api/controllers/service_api/dataset/dataset.py](api/controllers/service_api/dataset/dataset.py)
- [api/controllers/service_api/dataset/document.py](api/controllers/service_api/dataset/document.py)
- [api/controllers/service_api/dataset/metadata.py](api/controllers/service_api/dataset/metadata.py)
- [api/controllers/service_api/dataset/segment.py](api/controllers/service_api/dataset/segment.py)
- [api/core/app/apps/agent_chat/app_runner.py](api/core/app/apps/agent_chat/app_runner.py)
- [api/core/app/apps/base_app_runner.py](api/core/app/apps/base_app_runner.py)
- [api/core/app/apps/chat/app_runner.py](api/core/app/apps/chat/app_runner.py)
- [api/core/app/apps/completion/app_runner.py](api/core/app/apps/completion/app_runner.py)
- [api/core/callback_handler/index_tool_callback_handler.py](api/core/callback_handler/index_tool_callback_handler.py)
- [api/core/plugin/backwards_invocation/app.py](api/core/plugin/backwards_invocation/app.py)
- [api/core/rag/datasource/retrieval_service.py](api/core/rag/datasource/retrieval_service.py)
- [api/core/rag/retrieval/dataset_retrieval.py](api/core/rag/retrieval/dataset_retrieval.py)
- [api/core/tools/utils/dataset_retriever/dataset_multi_retriever_tool.py](api/core/tools/utils/dataset_retriever/dataset_multi_retriever_tool.py)
- [api/core/tools/utils/dataset_retriever/dataset_retriever_tool.py](api/core/tools/utils/dataset_retriever/dataset_retriever_tool.py)
- [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py](api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py)
- [api/migrations/versions/2025_03_29_2227-6a9f914f656c_change_documentsegment_and_childchunk_.py](api/migrations/versions/2025_03_29_2227-6a9f914f656c_change_documentsegment_and_childchunk_.py)
- [api/services/hit_testing_service.py](api/services/hit_testing_service.py)
- [api/services/tag_service.py](api/services/tag_service.py)
- [api/tests/unit_tests/controllers/console/app/test_workflow_run.py](api/tests/unit_tests/controllers/console/app/test_workflow_run.py)
- [api/tests/unit_tests/controllers/console/datasets/rag_pipeline/test_rag_pipeline_draft_variable.py](api/tests/unit_tests/controllers/console/datasets/rag_pipeline/test_rag_pipeline_draft_variable.py)
- [api/tests/unit_tests/controllers/console/datasets/test_data_source.py](api/tests/unit_tests/controllers/console/datasets/test_data_source.py)
- [api/tests/unit_tests/controllers/console/datasets/test_datasets.py](api/tests/unit_tests/controllers/console/datasets/test_datasets.py)
- [api/tests/unit_tests/controllers/console/datasets/test_datasets_document.py](api/tests/unit_tests/controllers/console/datasets/test_datasets_document.py)
- [api/tests/unit_tests/controllers/console/datasets/test_datasets_segments.py](api/tests/unit_tests/controllers/console/datasets/test_datasets_segments.py)
- [api/tests/unit_tests/controllers/console/datasets/test_external.py](api/tests/unit_tests/controllers/console/datasets/test_external.py)
- [api/tests/unit_tests/controllers/console/datasets/test_metadata.py](api/tests/unit_tests/controllers/console/datasets/test_metadata.py)
- [api/tests/unit_tests/controllers/console/datasets/test_wraps.py](api/tests/unit_tests/controllers/console/datasets/test_wraps.py)
- [api/tests/unit_tests/controllers/console/tag/test_tags.py](api/tests/unit_tests/controllers/console/tag/test_tags.py)
- [api/tests/unit_tests/controllers/inner_api/plugin/test_agent_config.py](api/tests/unit_tests/controllers/inner_api/plugin/test_agent_config.py)
- [api/tests/unit_tests/controllers/service_api/dataset/test_document.py](api/tests/unit_tests/controllers/service_api/dataset/test_document.py)
- [api/tests/unit_tests/core/app/apps/completion/test_app_runner.py](api/tests/unit_tests/core/app/apps/completion/test_app_runner.py)
- [api/tests/unit_tests/core/callback_handler/test_index_tool_callback_handler.py](api/tests/unit_tests/core/callback_handler/test_index_tool_callback_handler.py)
- [api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py](api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py)
- [api/tests/unit_tests/services/test_agent_service.py](api/tests/unit_tests/services/test_agent_service.py)
- [api/tests/unit_tests/services/test_hit_testing_service.py](api/tests/unit_tests/services/test_hit_testing_service.py)
- [dify-agent/src/dify_agent/agent_stub/server/agent_stub_config.py](dify-agent/src/dify_agent/agent_stub/server/agent_stub_config.py)

</details>



## Purpose and scope

This page gives a high-level map of Dify’s knowledge-base and RAG subsystem: its dataset and document APIs, the content structures exposed for management, and the main subsystem boundaries. It is a parent page; detailed implementation walkthroughs belong in the child pages.

Sources: [api/controllers/console/datasets/datasets.py:153-172](), [api/controllers/service_api/dataset/dataset.py:129-174]()

---

## System Overview and Component Interactions

Knowledge bases are managed through console and Service API endpoints. The Service API exposes dataset configuration, including indexing technique, provider, retrieval model, embedding model, and summary-index settings. Document and chunk endpoints expose related operations and configuration such as processing rules and document form. [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/service_api/dataset/document.py:105-151](), [api/controllers/service_api/dataset/segment.py:54-80]()

The API layer delegates knowledge operations to application services, including `application_services().knowledge.datasets` and `application_services().knowledge.external`. Dataset and document access errors are translated into HTTP responses at the controller boundary. [api/controllers/console/datasets/datasets.py:97-110](), [api/controllers/console/datasets/external.py:47-57](), [api/controllers/console/datasets/external.py:151-167]()

### Diagram: Natural Language Knowledge Management to Code Entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        KB["Create or configure knowledge base"]
        DOC["Manage documents"]
        CHUNK["Manage document chunks"]
        EXT["Connect external knowledge"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DAPI["DatasetCreatePayload"]
        DCTRL["application_services().knowledge.datasets"]
        DOCC["DocumentTextCreatePayload"]
        DOCCTRL["DocumentService"]
        SEG["SegmentApi"]
        EXTC["application_services().knowledge.external"]
    end

    KB --> DAPI
    DAPI --> DCTRL
    DOC --> DOCC
    DOCC --> DOCCTRL
    CHUNK --> SEG
    EXT --> EXTC
```

Sources: [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/service_api/dataset/document.py:94-128](), [api/controllers/service_api/dataset/segment.py:54-80](), [api/controllers/console/datasets/external.py:151-167]()

---

## Dataset Service and Document Management

Dataset operations are exposed through console and Service API controllers. The dataset creation payload includes provider and indexing configuration, while the console dataset controller defines validation for indexing technique and document form. Document APIs define payloads for text content, processing rules, retrieval configuration, and document form. [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/console/datasets/datasets.py:137-172](), [api/controllers/service_api/dataset/document.py:105-151]()

Console routes use request context and application services for dataset operations; the dataset controller also maps access and not-found errors to HTTP errors. Document and segment controller modules expose separate management surfaces. For details, see [Dataset Service and Document Management](#4.1). [api/controllers/console/datasets/datasets.py:97-110](), [api/controllers/console/datasets/datasets_document.py:88-109](), [api/controllers/console/datasets/datasets_segments.py:171-189]()

Sources: [api/controllers/console/datasets/datasets.py:97-110](), [api/controllers/console/datasets/datasets.py:137-172](), [api/controllers/console/datasets/datasets_document.py:88-109](), [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/service_api/dataset/document.py:94-151]()

---

## Document Indexing Pipeline

The document API represents processing configuration with `ProcessRule` and `DocForm`. The Service API describes supported forms as standard text chunking (`text_model`), parent-child structure (`hierarchical_model`), and question-answer extraction (`qa_model`). Dataset configuration also distinguishes `high_quality` indexing, which uses embeddings, from `economy` indexing, described as keyword-based. [api/controllers/service_api/dataset/document.py:105-128]()

These controller payloads establish the API-level inputs to document processing; the indexing implementation and source-specific extraction details are covered in the child page. For details, see [Document Indexing Pipeline](#4.2).

Sources: [api/controllers/service_api/dataset/document.py:105-151](), [api/controllers/console/datasets/datasets.py:137-150]()

---

## Retrieval Strategies and Metadata Filtering

Dataset configuration accepts a `RetrievalModel`, and document creation can specify retrieval and embedding model settings. The console external-knowledge hit-testing payload also accepts retrieval-model configuration and metadata-filtering conditions. These interfaces connect knowledge-base configuration with retrieval behavior; retrieval execution details belong in the child page. [api/controllers/service_api/dataset/dataset.py:150-169](), [api/controllers/service_api/dataset/document.py:126-143](), [api/controllers/console/datasets/external.py:65-68]()

The `DatasetRetrieval` class [api/core/rag/retrieval/dataset_retrieval.py:126-127]() is central to the retrieval process, handling various retrieval methods and post-processing steps. It supports different `RetrievalMethod` types, such as `SEMANTIC_SEARCH` and `KEYWORD_SEARCH` [api/core/rag/retrieval/dataset_retrieval.py:104](). The `RetrievalService` class [api/core/rag/datasource/retrieval_service.py:93]() orchestrates the actual retrieval, potentially using multiple threads for efficiency [api/core/rag/datasource/retrieval_service.py:119-161]().

Metadata filtering can be applied during retrieval, either manually or LLM-based, using `MetadataFilteringCondition` [api/core/rag/retrieval/dataset_retrieval.py:22](). The `DatasetRetrieval` class includes methods to determine metadata filter conditions [api/core/rag/retrieval/dataset_retrieval.py:153-154](). The `HitTestingService` also utilizes these filtering capabilities for testing purposes [api/services/hit_testing_service.py:127-143]().

For details, see [Retrieval Strategies and Metadata Filtering](#4.3).

### Diagram: Natural Language Retrieval Configuration to Code Entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CONFIG["Choose retrieval and embedding settings"]
        FILTER["Test a query with metadata filters"]
        INSPECT["Inspect document chunks"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RETMODEL["RetrievalModel"]
        EMBED["embedding_model"]
        HIT["ExternalHitTestingPayload"]
        SEGAPI["SegmentApi"]
        SEGDATA["SegmentCreatePayload"]
        DR["DatasetRetrieval"]
        RS["RetrievalService"]
        MFC["MetadataFilteringCondition"]
        HTS["HitTestingService"]
    end

    CONFIG --> RETMODEL
    CONFIG --> EMBED
    FILTER --> HIT
    INSPECT --> SEGAPI
    SEGAPI --> SEGDATA
    HIT --> DR
    DR --> MFC
    DR --> RS
    HTS --> DR
    HTS --> RS
```

Sources: [api/controllers/service_api/dataset/dataset.py:150-169](), [api/controllers/service_api/dataset/document.py:105-143](), [api/controllers/console/datasets/external.py:60-68](), [api/controllers/service_api/dataset/segment.py:54-80](), [api/core/rag/retrieval/dataset_retrieval.py:22](), [api/core/rag/retrieval/dataset_retrieval.py:104](), [api/core/rag/retrieval/dataset_retrieval.py:126-127](), [api/core/rag/retrieval/dataset_retrieval.py:153-154](), [api/core/rag/datasource/retrieval_service.py:93](), [api/core/rag/datasource/retrieval_service.py:119-161](), [api/services/hit_testing_service.py:127-143]()

---

## Vector Database Integration Architecture

The dataset and document API payloads expose indexing technique and embedding-model configuration, which are relevant to knowledge indexing. This parent page does not describe vector database implementations; their selection and integration are covered by the child page.

For details, see [Vector Database Integration Architecture](#4.4).

Sources: [api/controllers/service_api/dataset/dataset.py:129-169](), [api/controllers/service_api/dataset/document.py:105-143]()

---

## External Knowledge Base Integration

The API distinguishes internal and external knowledge providers: dataset creation accepts a provider and external knowledge identifiers. The console external-knowledge controller exposes template operations and delegates them through `application_services().knowledge.external`; its hit-testing payload supports a query, retrieval-model settings, and metadata-filtering conditions. [api/controllers/service_api/dataset/dataset.py:129-149](), [api/controllers/console/datasets/external.py:60-68](), [api/controllers/console/datasets/external.py:151-167]()

The `ExternalDatasetService` [api/services/knowledge/external/service.py]() is responsible for fetching external knowledge retrieval results [api/core/tools/utils/dataset_retriever/dataset_retriever_tool.py:84-91](). This service interacts with external APIs to retrieve documents based on the provided query and metadata conditions.

For details, see [External Knowledge Base Integration](#4.5).

Sources: [api/controllers/service_api/dataset/dataset.py:129-149](), [api/controllers/console/datasets/external.py:47-68](), [api/controllers/console/datasets/external.py:151-167](), [api/core/tools/utils/dataset_retriever/dataset_retriever_tool.py:84-91]()

---

## Summary Index Generation

Dataset creation accepts a `SummaryIndexSetting`, and document management includes a summary-generation payload. Segment updates can also include summary content. These API surfaces expose summary-index configuration and operations; generation and retrieval mechanics are covered in the child page. [api/controllers/service_api/dataset/dataset.py:150-174](), [api/controllers/service_api/dataset/document.py:172-174](), [api/controllers/console/datasets/datasets_segments.py:102-109]()

For details, see [Summary Index Generation](#4.6).

Sources: [api/controllers/service_api/dataset/dataset.py:150-174](), [api/controllers/service_api/dataset/document.py:172-174](), [api/controllers/console/datasets/datasets_segments.py:102-109]()

---

## RAG Pipeline Workflow

This page places the RAG pipeline within the broader knowledge-base subsystem. The supplied controller references establish dataset, document, and segment API boundaries; pipeline DSL and execution details are covered by the child page.

The `KnowledgeRetrievalNode` [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:68]() is a key component for integrating RAG into workflows. It takes query variables and attachments as input [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:114-137]() and uses `DatasetRetrieval` to fetch relevant documents [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:140-142](). The node handles potential errors like `RateLimitExceededError` and `KnowledgeRetrievalNodeError` [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:156-173]().

For details, see [RAG Pipeline Workflow](#4.7).

Sources: [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/service_api/dataset/document.py:105-151](), [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:68](), [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:114-137](), [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:140-142](), [api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py:156-173]()

---

## KnowledgeFS Frontend (New RAG UI)

The console dataset API includes KnowledgeFS upgrade operations and validates an idempotency key for upgrade requests. The dataset and document controllers provide backend management surfaces; the frontend implementation is covered by the child page. [api/controllers/console/datasets/datasets.py:50-53](), [api/controllers/console/datasets/datasets.py:85-94](), [api/controllers/console/datasets/datasets.py:115-134]()

For details, see [KnowledgeFS Frontend (New RAG UI)](#4.8).

Sources: [api/controllers/console/datasets/datasets.py:50-53](), [api/controllers/console/datasets/datasets.py:85-94](), [api/controllers/console/datasets/datasets.py:115-134]()

---

## KnowledgeFS Backend Services and Upgrade Jobs

The `api/services/knowledge_fs` and `api/knowledge-fs-contract` modules define the KnowledgeFS storage abstraction and related services. This includes mechanisms for binding applications to KnowledgeFS and handling dataset upgrade/discovery jobs.

For details, see [KnowledgeFS Backend Services and Upgrade Jobs](#4.9).

Sources: [api/services/knowledge_fs](), [api/knowledge-fs-contract]()

---

## Summary

The knowledge-base subsystem exposes APIs for dataset configuration, document processing inputs, chunk management, metadata, and external knowledge connections. The child pages provide the implementation-level detail for each area, from indexing and retrieval through vector storage, summaries, RAG pipelines, and the KnowledgeFS frontend. [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/service_api/dataset/document.py:105-151](), [api/controllers/service_api/dataset/segment.py:54-80]()

For deeper technical details, see:

- [Dataset Service and Document Management](#4.1)
- [Document Indexing Pipeline](#4.2)
- [Retrieval Strategies and Metadata Filtering](#4.3)
- [Vector Database Integration Architecture](#4.4)
- [External Knowledge Base Integration](#4.5)
- [Summary Index Generation](#4.6)
- [RAG Pipeline Workflow](#4.7)
- [KnowledgeFS Frontend (New RAG UI)](#4.8)
- [KnowledgeFS Backend Services and Upgrade Jobs](#4.9)

Sources: [api/controllers/service_api/dataset/dataset.py:129-174](), [api/controllers/service_api/dataset/document.py:105-151](), [api/controllers/service_api/dataset/segment.py:54-80](), [api/controllers/console/datasets/external.py:60-68]()

---

