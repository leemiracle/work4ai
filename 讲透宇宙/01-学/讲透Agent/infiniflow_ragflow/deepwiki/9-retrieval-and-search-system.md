<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 9 Retrieval and Search System · fetched 2026-11-13 -->

# Retrieval and Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/elasticsearch/chunk.go](internal/engine/elasticsearch/chunk.go)
- [internal/engine/elasticsearch/chunk_helpers_test.go](internal/engine/elasticsearch/chunk_helpers_test.go)
- [internal/engine/elasticsearch/chunk_test.go](internal/engine/elasticsearch/chunk_test.go)
- [internal/engine/elasticsearch/metadata.go](internal/engine/elasticsearch/metadata.go)
- [internal/engine/elasticsearch/metadata_bulk_test.go](internal/engine/elasticsearch/metadata_bulk_test.go)
- [internal/engine/infinity/chunk.go](internal/engine/infinity/chunk.go)
- [internal/engine/infinity/chunk_transform_test.go](internal/engine/infinity/chunk_transform_test.go)
- [internal/engine/infinity/client.go](internal/engine/infinity/client.go)
- [internal/engine/infinity/client_test.go](internal/engine/infinity/client_test.go)
- [internal/engine/infinity/common.go](internal/engine/infinity/common.go)
- [internal/engine/infinity/document.go](internal/engine/infinity/document.go)
- [internal/engine/infinity/integration_test.go](internal/engine/infinity/integration_test.go)
- [internal/engine/infinity/metadata.go](internal/engine/infinity/metadata.go)
- [internal/engine/infinity/sql_test.go](internal/engine/infinity/sql_test.go)
- [internal/ingestion/knowledge_compile/wiki_map_store.go](internal/ingestion/knowledge_compile/wiki_map_store.go)
- [internal/ingestion/knowledge_compile/wiki_map_store_test.go](internal/ingestion/knowledge_compile/wiki_map_store_test.go)
- [internal/service/nlp/reranker.go](internal/service/nlp/reranker.go)
- [internal/service/nlp/retrieval.go](internal/service/nlp/retrieval.go)
- [internal/service/nlp/retrieval_test.go](internal/service/nlp/retrieval_test.go)
- [internal/utility/path.go](internal/utility/path.go)

</details>



## Purpose and Scope

This document provides a high-level overview of RAGFlow's retrieval and search system, which orchestrates hybrid lexical and vector search, query refinement, metadata filtering, reranking, and answer generation with citations. It bridges conversational endpoints, dataset search APIs, and background ingestion with multiple document storage backends using a unified interface.

As a parent page, this overview outlines core concepts and high-level architecture. For deep technical details of each subsystem, refer to the dedicated child pages:
- Document store abstraction: [Document Store Abstraction](#9.1)
- Query processing and hybrid search algorithms: [Query Processing and Hybrid Search](#9.2)
- Model-based reranking and filtering: [Reranking and Filtering](#9.3)
- Context formatting, citation insertion, and frontend search experience: [Answer Generation, Citations and the Search App](#9.4)

---

## System Architecture

The retrieval pipeline centers on `RetrievalService` [internal/service/nlp/retrieval.go:39-48](), which acts as the core coordinator connecting chat and search API handlers to underlying multi-engine document stores through the `DocEngine` interface [internal/engine/types/engine.go](). Metadata filters and query parameters are unified across providers via helper structures and document engines like Elasticsearch [internal/engine/elasticsearch/chunk.go:54-152]() and Infinity [internal/engine/infinity/chunk.go:55-69]().

### Diagram: Retrieval Orchestration Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserQuery["UserConversationalPrompt"]
        DatasetSearchReq["DatasetSearchHTTPRequest"]
        DifyRetrievalReq["DifyRetrievalAPIRequest"]
    end

    subgraph "Code_Entity_Space"
        DatasetService["DatasetService<br/>internal/service/dataset/search.go:20"]
        DifyRetrievalHandler["DifyRetrievalHandler<br/>internal/handler/dify_retrieval_handler.go:134"]
        RetrievalService["RetrievalService<br/>internal/service/nlp/retrieval.go:39"]
        DocEngine["DocEngine<br/>internal/engine/types/engine.go"]
        MetaUtils["MetaFilterInput<br/>internal/common/metadata_utils.go:26"]
    end

    UserQuery --> DatasetService
    DatasetSearchReq --> DatasetService
    DifyRetrievalReq --> DifyRetrievalHandler
    DifyRetrievalHandler --> RetrievalService
    DatasetService --> RetrievalService
    RetrievalService --> DocEngine
    RetrievalService --> MetaUtils
```
*Sources: [internal/service/dataset/search.go:20-25](), [internal/service/nlp/retrieval.go:39-48](), [internal/engine/types/engine.go](), [internal/common/metadata_utils.go:26-45](), [internal/handler/dify_retrieval_handler.go:134]()*

---

## Core Retrieval Components

The retrieval subsystem is composed of several key modules:
- **`RetrievalService`** [internal/service/nlp/retrieval.go:39-48](): Manages the execution of hybrid search queries via `RetrievalRequest` [internal/service/nlp/retrieval.go:51-79](), candidate collection, pagination bounds, and reranking dispatch in `Retrieval` [internal/service/nlp/retrieval.go:101-143]().
- **Reranker Subsystem** [internal/service/nlp/reranker.go:41-53](): Executes model-based cross-encoder reranking and normalizes scores using `NormalizeRerankScores` [internal/service/nlp/reranker.go:148-166]() to ensure calibrated fusion with keyword lexical scores.
- **Engine-Specific Storage Drivers**: Implement schema initialization and bulk chunk insertions without refresh overhead during ingestion (`InsertChunksNoRefresh` [internal/engine/elasticsearch/chunk.go:174-176]()).

### Diagram: Hybrid Search and RetrievalService Execution Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RawInput["QueryTextAndSearchParams"]
    end

    subgraph "Code_Entity_Space"
        RetrievalMethod["RetrievalService.Retrieval<br/>internal/service/nlp/retrieval.go:101"]
        RetrievalRequest["RetrievalRequest<br/>internal/service/nlp/retrieval.go:51"]
        SearchRequest["SearchRequest<br/>internal/engine/types/engine.go"]
        DocEngineSearch["DocEngine.Search<br/>internal/engine/types/engine.go"]
        CreateChunkStore["Engine.CreateChunkStore<br/>internal/engine/elasticsearch/chunk.go:54"]
        InsertChunks["Engine.InsertChunks<br/>internal/engine/elasticsearch/chunk.go:161"]
    end

    RawInput --> RetrievalMethod
    RetrievalMethod --> RetrievalRequest
    RetrievalRequest --> SearchRequest
    SearchRequest --> DocEngineSearch
    DocEngineSearch --> RetrievalMethod
    RetrievalMethod --> CreateChunkStore
    RetrievalMethod --> InsertChunks
```
*Sources: [internal/service/nlp/retrieval.go:51-143](), [internal/engine/types/engine.go](), [internal/engine/elasticsearch/chunk.go:54-74](), [internal/engine/elasticsearch/chunk.go:161-163]()*

---

## Document Store Abstraction

To support multiple storage backends interchangeably, RAGFlow defines the `DocEngine` interface [internal/engine/types/engine.go](). Concrete implementations manage index bootstrap, vector embedding mappings, and chunk ingestion. For example, Elasticsearch handles index creation (`CreateChunkStore` [internal/engine/elasticsearch/chunk.go:54-152]()) and chunk insertion (`InsertChunks` [internal/engine/elasticsearch/chunk.go:161-163]()), while Infinity manages chunk tables and custom column reconciliation (`CreateChunkStore` [internal/engine/infinity/chunk.go:55-69]()).

For index mappings, chunk schemas, metadata filter mappings, and engine selection details, see [Document Store Abstraction](#9.1).

*Sources: [internal/engine/types/engine.go](), [internal/engine/elasticsearch/chunk.go:54-152](), [internal/engine/elasticsearch/chunk.go:161-163](), [internal/engine/infinity/chunk.go:55-69]()*

---

## Query Processing and Hybrid Search

Hybrid search combines lexical full-text matching (BM25) with dense vector similarity scores. The `RetrievalService` [internal/service/nlp/retrieval.go:51-79]() applies query refinement strategies, including weighted blending via `VectorSimilarityWeight`, tokenization adjustments, metadata filtering, and vector-only execution modes (`VectorOnly`). It enforces strict candidate limits such as `maxRerankCandidates` and `maxKNNTopK` to protect shared retrieval resources [internal/service/nlp/retrieval.go:95-99]().

For in-depth details on token handling, keyword weighting, and hybrid index querying, see [Query Processing and Hybrid Search](#9.2).

*Sources: [internal/service/nlp/retrieval.go:51-99](), [internal/service/nlp/retrieval.go:116-136]()*

---

## Reranking and Filtering

After initial candidate retrieval, RAGFlow narrows down and reorders results to ensure highest relevance:
- Model-based rerankers re-score candidates using learned similarity models or feature weights (`RerankByModel` [internal/service/nlp/reranker.go:41-53]()).
- Similarity thresholds (`SimilarityThreshold`) eliminate low-quality matches below defined cutoffs, while score normalization (`NormalizeRerankScores` [internal/service/nlp/reranker.go:148-166]()) prevents unbounded logits from dominating the hybrid blend.

For extended details on reranking models, threshold tuning, and retrieval testing workflows, see [Reranking and Filtering](#9.3).

*Sources: [internal/service/nlp/reranker.go:41-53](), [internal/service/nlp/reranker.go:148-166](), [internal/service/nlp/retrieval.go:123-125]()*

---

## Answer Generation, Citations and the Search App

Retrieved chunks flow into conversational generation loops that:
- Assemble structured prompt contexts from top-scoring chunks.
- Insert, verify, and repair inline source citations.
- Generate related follow-up questions and knowledge mindmap artifacts.

For complete mechanics on prompt assembly, citation workflows, and the frontend search experience, refer to [Answer Generation, Citations and the Search App](#9.4).

---

# Summary

This page summarizes RAGFlow's retrieval and search architecture, which links natural language queries to modular storage engines via hybrid search pipelines, advanced filtering, and reranking. Each tier is cleanly decoupled into Go service modules. For full implementation details, consult the linked child pages.

---

