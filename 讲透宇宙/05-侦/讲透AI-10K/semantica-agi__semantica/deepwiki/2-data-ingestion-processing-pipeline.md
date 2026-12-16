<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 2 Data Ingestion & Processing Pipeline · fetched 2026-11-19 -->

# Data Ingestion & Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/conflicts/config.py](semantica/conflicts/config.py)
- [semantica/deduplication/config.py](semantica/deduplication/config.py)
- [semantica/embeddings/config.py](semantica/embeddings/config.py)
- [semantica/export/config.py](semantica/export/config.py)
- [semantica/ingest/config.py](semantica/ingest/config.py)
- [semantica/ingest/public_api_ingestor.py](semantica/ingest/public_api_ingestor.py)
- [semantica/kg/config.py](semantica/kg/config.py)
- [semantica/normalize/config.py](semantica/normalize/config.py)
- [semantica/ontology/config.py](semantica/ontology/config.py)
- [semantica/parse/config.py](semantica/parse/config.py)
- [semantica/semantic_extract/config.py](semantica/semantic_extract/config.py)
- [tests/context/test_soft_floor_node_embeddings.py](tests/context/test_soft_floor_node_embeddings.py)
- [tests/explorer/test_rdf_parser.py](tests/explorer/test_rdf_parser.py)
- [tests/ingest/test_public_api_ingestor.py](tests/ingest/test_public_api_ingestor.py)
- [tests/test_security_regression_pr2.py](tests/test_security_regression_pr2.py)

</details>



The **Data Ingestion & Processing Pipeline** is the foundational entry point of the Semantica framework [docs/reference/ingest.md:7-14](). Its primary role is to transform heterogeneous raw data—ranging from local files and web APIs to databases and real-time streams—into a structured, normalized, and semantically rich Knowledge Graph representation [docs/reference/ingest.md:7-14](). This pipeline unlocks advanced semantic search, reasoning, auditing, and enterprise data integration [docs/reference/ingest.md:7-14]().

The pipeline consists of five sequential stages, each mapped to specific code modules and classes:
1. **Ingest** (`semantica.ingest`) — Load raw data from multiple external sources into typed internal objects [docs/reference/ingest.md:7-14]().
2. **Parse** (`semantica.parse`) — Convert raw inputs into plain text with structural metadata [docs/reference/ingest.md:20-37]().
3. **Normalize** (`semantica.normalize`) — Clean, standardize, and canonicalize textual and metadata contents [docs/reference/normalize.md:7-14]().
4. **Split** (`semantica.split`) — Segment large texts into semantically coherent chunks using entity- and relation-aware strategies [docs/reference/split.md:7-13]().
5. **Extract** (`semantica.semantic_extract`) — Identify entities, relations, events, and other semantic structures [docs/reference/pipeline.md:50-71]().

Sources: [docs/reference/ingest.md:7-14](), [docs/reference/normalize.md:7-14](), [docs/reference/split.md:7-13](), [docs/reference/pipeline.md:50-71]()

---

### Pipeline Data Ingestion and Processing Architecture

Diagram: Pipeline Data Ingestion and Processing Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space Sources"]
        LocalFiles["Local Files"]
        WebAPIs["Web APIs"]
        Databases["Databases"]
        Streams["Streams"]
        CodeRepos["Code Repositories"]
        Email["Email"]
        Parquet["Parquet Files"]
        Arrow["Arrow/Feather Files"]
        XML["XML Files"]
        PublicAPI["Public APIs"]
        Feeds["RSS/Atom Feeds"]
    end

    subgraph CodeEntitySpace["Code Entity Space Execution"]
        UnifiedIngest["semantica.ingest.ingest()"]
        FileIngestor["semantica.ingest.FileIngestor"]
        WebIngestor["semantica.ingest.WebIngestor"]
        DBIngestor["semantica.ingest.DBIngestor"]
        EmailIngestor["semantica.ingest.EmailIngestor"]
        ParquetIngestor["semantica.ingest.ParquetIngestor"]
        ArrowIngestor["semantica.ingest.ArrowIngestor"]
        XMLIngestor["semantica.ingest.XMLIngestor"]
        PublicAPIIngestor["semantica.ingest.PublicAPIIngestor"]
        FeedIngestor["semantica.ingest.FeedIngestor"]
        StreamIngestor["semantica.ingest.StreamIngestor"]
        RepoIngestor["semantica.ingest.RepoIngestor"]

        DocumentParser["semantica.parse.DocumentParser"]
        DoclingParser["semantica.parse.DoclingParser"]

        EncodingHandler["semantica.normalize.EncodingHandler"]
        TextNormalizer["semantica.normalize.TextNormalizer"]
        EntityNormalizer["semantica.normalize.EntityNormalizer"]
        DateNormalizer["semantica.normalize.DateNormalizer"]
        NumberNormalizer["semantica.normalize.NumberNormalizer"]

        TextSplitter["semantica.split.TextSplitter"]
        SemanticChunker["semantica.split.SemanticChunker"]
        EntityAwareChunker["semantica.split.EntityAwareChunker"]
        RelationAwareChunker["semantica.split.RelationAwareChunker"]

        NERExtractor["semantica.semantic_extract.NERExtractor"]
        RelationExtractor["semantica.semantic_extract.RelationExtractor"]
        TripletExtractor["semantica.semantic_extract.TripletExtractor"]
        EventExtractor["semantica.semantic_extract.EventExtractor"]
        CoreferenceResolver["semantica.semantic_extract.CoreferenceResolver"]

        GraphBuilder["semantica.kg.GraphBuilder"]
    end

    LocalFiles --> UnifiedIngest
    WebAPIs --> UnifiedIngest
    Databases --> UnifiedIngest
    Streams --> UnifiedIngest
    CodeRepos --> UnifiedIngest
    Email --> UnifiedIngest
    Parquet --> UnifiedIngest
    Arrow --> UnifiedIngest
    XML --> UnifiedIngest
    PublicAPI --> UnifiedIngest
    Feeds --> UnifiedIngest

    UnifiedIngest --> FileIngestor
    UnifiedIngest --> WebIngestor
    UnifiedIngest --> DBIngestor
    UnifiedIngest --> EmailIngestor
    UnifiedIngest --> ParquetIngestor
    UnifiedIngest --> ArrowIngestor
    UnifiedIngest --> XMLIngestor
    UnifiedIngest --> PublicAPIIngestor
    UnifiedIngest --> FeedIngestor
    UnifiedIngest --> StreamIngestor
    UnifiedIngest --> RepoIngestor

    FileIngestor --> DocumentParser
    WebIngestor --> DocumentParser
    DBIngestor --> DocumentParser
    EmailIngestor --> DocumentParser
    ParquetIngestor --> DocumentParser
    ArrowIngestor --> DocumentParser
    XMLIngestor --> DocumentParser
    PublicAPIIngestor --> DocumentParser
    FeedIngestor --> DocumentParser
    StreamIngestor --> DocumentParser
    RepoIngestor --> DocumentParser

    DocumentParser --> DoclingParser
    DoclingParser --> EncodingHandler
    EncodingHandler --> TextNormalizer
    TextNormalizer --> EntityNormalizer
    EntityNormalizer --> DateNormalizer
    DateNormalizer --> NumberNormalizer
    NumberNormalizer --> TextSplitter

    TextSplitter --> SemanticChunker
    TextSplitter --> EntityAwareChunker
    TextSplitter --> RelationAwareChunker

    SemanticChunker --> NERExtractor
    EntityAwareChunker --> NERExtractor
    RelationAwareChunker --> NERExtractor

    NERExtractor --> RelationExtractor
    RelationExtractor --> TripletExtractor
    TripletExtractor --> EventExtractor
    EventExtractor --> CoreferenceResolver
    CoreferenceResolver --> GraphBuilder
```

Sources: [docs/reference/ingest.md:20-39](), [docs/reference/pipeline.md:50-71](), [semantica/ingest/__init__.py:88-100](), [semantica/ingest/public_api_ingestor.py:1-60](), [docs/reference/normalize.md:30-40](), [docs/reference/split.md:29-37]()

---

## Pipeline Stages & Child Pages

### 2.1. Data Ingestion ([Data Ingestion (semantica.ingest)](#2.1))

The ingestion stage serves as the primary entry point for external data [docs/reference/ingest.md:7-14](). It provides multiple adapters covering local files, cloud storage, web scraping, public and private REST APIs (e.g. `PublicAPIIngestor`), databases, streaming platforms, Git repositories, and email systems [docs/reference/ingest.md:7-14](), [semantica/ingest/public_api_ingestor.py:1-17](). The unified dispatcher `ingest()` automatically detects source types from paths or URLs and routes execution to the appropriate handler while enforcing SSRF protections and rate-limiting controls [docs/reference/ingest.md:12-13](), [semantica/ingest/public_api_ingestor.py:30-60]().

For detailed information on ingestor classes, the unified dispatcher, registry mechanisms, SSRF guards, and optional-import handling, see [Data Ingestion (semantica.ingest)](#2.1).

Sources: [docs/reference/ingest.md:7-38](), [semantica/ingest/public_api_ingestor.py:1-60]()

---

### 2.2. Document Parsing ([Document Parsing (semantica.parse)](#2.2))

Once ingested, complex documents (such as PDF, DOCX, HTML, emails, and source code) are processed by specialized parsing adapters to extract plain text and structural metadata [docs/reference/ingest.md:20-37](). This stage utilizes parsers like `DocumentParser` and `DoclingParser` to yield standardized `SourceDocument` objects that preserve parse provenance for auditing and downstream tracking [docs/reference/ingest.md:20-37]().

For format-specific parsers, configuration management via `ParseConfig`, and provenance details, see [Document Parsing (semantica.parse)](#2.2).

Sources: [docs/reference/ingest.md:20-37](), [semantica/parse/config.py:1-40]()

---

### 2.3. Normalization & Text Splitting ([Normalization & Text Splitting (semantica.normalize / semantica.split)](#2.3))

Before semantic extraction, raw text is standardized to eliminate noise and inconsistencies. The normalization pipeline handles Unicode formatting, whitespace collapse, entity canonicalization via alias maps, date/number parsing, language detection, and encoding repair [docs/reference/normalize.md:7-14](), [semantica/normalize/config.py:1-45](). Following normalization, documents are segmented into chunks using strategies such as recursive chunking, semantic topic-shift detection, and entity/relation-aware boundary adjustments [docs/reference/split.md:7-13]().

For implementation details on normalizers (`NormalizeConfig`) and chunking strategies, see [Normalization & Text Splitting (semantica.normalize / semantica.split)](#2.3).

Sources: [docs/reference/normalize.md:7-40](), [semantica/normalize/config.py:1-45](), [docs/reference/split.md:7-37]()

---

### 2.4. Semantic Extraction ([Semantic Extraction (semantica.semantic_extract)](#2.4))

Semantic extraction transforms normalized text chunks into structured semantic assertions [docs/reference/pipeline.md:50-71](). It applies named entity recognition (NER), relation extraction, triplet generation, and event detection using ML models, pattern matching, and LLM providers governed by centralized configuration parameters (`Config`) with robust validation and fallback chains [docs/reference/pipeline.md:50-71](), [semantica/semantic_extract/config.py:1-40]().

For details on extractors, coreference resolution, validation, caching, batching, and provider configurations, see [Semantic Extraction (semantica.semantic_extract)](#2.4).

Sources: [docs/reference/pipeline.md:50-71](), [semantica/semantic_extract/config.py:1-40]()

---

### 2.5. Pipeline Orchestration ([Pipeline Orchestration (semantica.pipeline)](#2.5))

The entire data flow is managed declaratively through the orchestration framework [docs/reference/pipeline.md:7-27](). It utilizes a Domain-Specific Language (DSL) via `PipelineBuilder`, structural validation via `PipelineValidator`, and concurrent execution control via `ExecutionEngine` and `ParallelismManager` [docs/reference/pipeline.md:20-25]().

### Pipeline Orchestration Architecture

Diagram: Pipeline Orchestration Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Config Space"]
        PipelineConfig["Pipeline YAML/DSL Definitions"]
    end

    subgraph CodeEntitySpace["Code Entity Space Execution"]
        PipelineBuilder["semantica.pipeline.PipelineBuilder"]
        PipelineValidator["semantica.pipeline.PipelineValidator"]
        ExecutionEngine["semantica.pipeline.ExecutionEngine"]
        ParallelismManager["semantica.pipeline.ParallelismManager"]
        FailureHandler["semantica.pipeline.FailureHandler"]
        ResourceScheduler["semantica.pipeline.ResourceScheduler"]
        PipelineTemplateManager["semantica.pipeline.PipelineTemplateManager"]
    end

    PipelineConfig --> PipelineBuilder
    PipelineBuilder --> PipelineValidator
    PipelineValidator --> ExecutionEngine
    ExecutionEngine --> ParallelismManager
    ExecutionEngine --> FailureHandler
    ExecutionEngine --> ResourceScheduler
    PipelineTemplateManager --> PipelineBuilder
```

Sources: [docs/reference/pipeline.md:16-27]()

For comprehensive documentation on pipeline templates, failure recovery strategies (`FailureHandler`), resource scheduling, and execution provenance, see [Pipeline Orchestration (semantica.pipeline)](#2.5).

Sources: [docs/reference/pipeline.md:16-27]()

---

## Summary

The data ingestion and processing pipeline bridges external data sources to structured knowledge representation [docs/reference/ingest.md:7-14](). Through modular components—ingestors, parsers, normalizers, splitters, extractors, and orchestrators—Semantica provides a scalable framework for Knowledge Graph construction [docs/reference/ingest.md:7-14](), [docs/reference/pipeline.md:7-27]().

For deep dives into individual subsystems, refer to the child pages:
- [Data Ingestion (semantica.ingest)](#2.1)
- [Document Parsing (semantica.parse)](#2.2)
- [Normalization & Text Splitting (semantica.normalize / semantica.split)](#2.3)
- [Semantic Extraction (semantica.semantic_extract)](#2.4)
- [Pipeline Orchestration (semantica.pipeline)](#2.5)

---

