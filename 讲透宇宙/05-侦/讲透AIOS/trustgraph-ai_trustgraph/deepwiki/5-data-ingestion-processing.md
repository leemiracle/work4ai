<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 5 Data Ingestion & Processing · fetched 2026-11-16 -->

# Data Ingestion & Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/extraction-flows.md](docs/tech-specs/extraction-flows.md)
- [tests/contract/test_rows_cassandra_contracts.py](tests/contract/test_rows_cassandra_contracts.py)
- [tests/unit/test_chunking/__init__.py](tests/unit/test_chunking/__init__.py)
- [tests/unit/test_chunking/conftest.py](tests/unit/test_chunking/conftest.py)
- [tests/unit/test_chunking/test_recursive_chunker.py](tests/unit/test_chunking/test_recursive_chunker.py)
- [tests/unit/test_chunking/test_token_chunker.py](tests/unit/test_chunking/test_token_chunker.py)
- [trustgraph-base/trustgraph/base/chunking_service.py](trustgraph-base/trustgraph/base/chunking_service.py)
- [trustgraph-flow/trustgraph/chunking/recursive/chunker.py](trustgraph-flow/trustgraph/chunking/recursive/chunker.py)
- [trustgraph-flow/trustgraph/chunking/token/chunker.py](trustgraph-flow/trustgraph/chunking/token/chunker.py)
- [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py](trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py)
- [trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/__init__.py](trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/__init__.py)
- [trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/__main__.py](trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/__main__.py)
- [trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/llm.py](trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/llm.py)

</details>



This page covers the pipeline that takes raw document content and transforms it into stored knowledge graph triples and vector embeddings. It spans document loading, decoding, chunking, KG extraction, and embedding generation — up to (but not including) the storage backends themselves.

For details on storage backends (graph databases, vector stores, Cassandra, S3), see [Storage Systems](#6). For the query and retrieval services that read from that stored data, see [Retrieval & Query](#10). For CLI commands used to invoke ingestion, see [Command-Line Tools](#11.1).

---

## Pipeline Overview

The ingestion pipeline is a chain of microservices that communicate exclusively through Apache Pulsar topics. Each stage consumes from one or more topics and publishes to one or more downstream topics. No stage writes directly to a storage backend; writing is handled by dedicated storage writer services at the end of the chain.

**Ingestion Pipeline: Service Flow**

```mermaid
flowchart TD
    A["ApiGateway"]
    B["pdf_decoder_Processor"]
    B2["pdf_ocr_mistral_Processor"]
    B3["pdf_ocr_Processor"]
    B4["universal_decoder_Processor"]
    C["run_processing"]
    D["ChunkingService_Recursive"]
    D2["ChunkingService_Token"]
    E1["kg_extract_definitions"]
    E2["kg_extract_relationships"]
    E5["kg_extract_ontology"]
    E6["kg_extract_agent"]
    E7["kg_extract_rows"]
    F1["document_embeddings"]
    F2["graph_embeddings"]
    G3["triples_write"]
    G4["rows_write_cassandra"]

    A -->|"Document"| B & B2 & B3 & B4
    B -->|"TextDocument"| C
    B2 -->|"TextDocument"| C
    B3 -->|"TextDocument"| C
    B4 -->|"TextDocument"| C
    C -->|"TextDocument"| D & D2
    D & D2 -->|"Chunk"| E1 & E2 & E5 & E6 & E7
    D & D2 -->|"Chunk"| F1
    E1 & E2 & E5 & E6 -->|"Triples"| G3
    E1 & E2 & E5 & E6 -->|"EntityContexts"| F2
    E7 -->|"Rows"| G4
```

Sources: [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py:39-75](), [trustgraph-flow/trustgraph/chunking/recursive/chunker.py:30-89](), [trustgraph-flow/trustgraph/chunking/token/chunker.py:30-78]()

---

## Entry Points

Documents enter the system either through the CLI tools or through the API gateway. The `Librarian` service manages the initial entry point, storing content in S3-compatible blob storage and metadata in Cassandra [docs/tech-specs/extraction-flows.md:27-56]().

| CLI Command | Target Service | Logic |
|---|---|---|
| `tg-load-pdf` | `pdf-decoder` | Accepts PDF documents, outputs pages as `TextDocument` [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py:3-8](). |
| `tg-load-text` | `chunker-recursive` | Consumes `TextDocument`, outputs `Chunk` objects [trustgraph-flow/trustgraph/chunking/recursive/chunker.py:2-5](). |
| `tg-load-turtle` | `kg-store` | Direct ingestion of RDF triples into the graph store. |
| `tg-load-structured-data` | `rows-write-cassandra` | Direct ingestion of tabular data for structured querying. |

Sources: [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py:1-17](), [trustgraph-flow/trustgraph/chunking/recursive/chunker.py:1-12](), [docs/tech-specs/extraction-flows.md:27-56]()

---

## Document Loaders & Decoding

Decoding services transform binary or complex formats into plain text or markdown. The `pdf-decoder` service splits PDFs into individual pages with text extraction, saving each page as a child document in the librarian and emitting detailed provenance triples [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py:39-212]().

For detailed implementation and API usage of each decoder—including `tg-load-pdf`, `tg-load-text`, `tg-load-turtle`, OCR decoders, and the universal decoder powered by the `unstructured` library, as well as the Docling decoder—see [Document Loaders](#5.1).

Sources: [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py:39-212]()

---

## Chunking Strategies

Chunking breaks decoded text documents into smaller, manageable chunks suitable for embedding and knowledge extraction. TrustGraph provides recursive (`Processor` in [trustgraph-flow/trustgraph/chunking/recursive/chunker.py:30-66]()) and token-based (`Processor` in [trustgraph-flow/trustgraph/chunking/token/chunker.py:30-78]()) chunkers inheriting from `ChunkingService` [trustgraph-base/trustgraph/base/chunking_service.py:17-41]() with configurable chunk sizes, overlaps, and parameter overrides.

For in-depth explanations of `chunker-recursive`, `chunker-token`, chunk size configuration, and when to use each strategy, see [Chunking Strategies](#5.2).

Sources: [trustgraph-flow/trustgraph/chunking/recursive/chunker.py:30-66](), [trustgraph-flow/trustgraph/chunking/token/chunker.py:30-78](), [trustgraph-base/trustgraph/base/chunking_service.py:17-41]()

---

## Knowledge Graph Extraction

KG Extraction services consume text chunks and identify structured knowledge encoded as triples or entities. Extraction leverages large language models through the `LlmService` abstraction for semantic understanding [trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/llm.py:37-55]().

For details on `kg-extract-agent`, `kg-extract-definitions`, `kg-extract-relationships`, `kg-extract-topics`, `kg-extract-rows`, `kg-extract-ontology`, and OntoRAG extraction internals, see [Knowledge Graph Extraction](#5.3).

Sources: [trustgraph-vertexai/trustgraph/model/text_completion/googleaistudio/llm.py:37-55]()

---

## Embedding Generation

Embedding services transform textual or graph data into vector representations for similarity search and retrieval acceleration. Supported backends include FastEmbed, Ollama, and HuggingFace models.

For details on the `document-embeddings`, `graph-embeddings`, and `row-embeddings` services, see [Embedding Generation](#5.4).

Sources: [docs/tech-specs/extraction-flows.md:223-227]()

---

## Structured Data Pipeline

TrustGraph incorporates a specialized ingestion path for structured data, such as tabular CSV or JSON content, handled via `tg-load-structured-data`, row extraction, storage in Cassandra, and structured/NLP query services.

For complete pipeline details, see [Structured Data Pipeline](#5.5).

Sources: [docs/tech-specs/extraction-flows.md:1-25]()

---

# Cross-Space Bridges: Natural Language Flow to Code Entities

To clarify how natural language content progresses into programmatic entities in the system, here are two focused diagrams mapping conceptual stages to code symbols.

### Bridge 1: Document Decoding to TextDocument Objects

```mermaid
flowchart LR
    Gateway["ApiGateway"] --> InDoc["Document"]
    InDoc --> PdfProc["pdf_decoder.Processor"]
    InDoc --> OcrProc["pdf_ocr.Processor"]
    InDoc --> UniProc["universal_decoder.Processor"]

    PdfProc --> TextDoc["TextDocument"]
    OcrProc --> TextDoc
    UniProc --> TextDoc

    TextDoc --> Chunker["ChunkingService"]
```

Sources: [trustgraph-flow/trustgraph/decoding/pdf/pdf_decoder.py:39-75]()

### Bridge 2: Embedding Generation Services

```mermaid
flowchart LR
    Chunks["Chunk"] --> EmbedHF["embeddings_hf_Processor"]
    Chunks --> EmbedFast["embeddings_fastembed_Processor"]
    Chunks --> EmbedOllama["embeddings_ollama_Processor"]

    EmbedHF --> Vectors["VectorQueryService"]
    EmbedFast --> Vectors
    EmbedOllama --> Vectors
```

Sources: [docs/tech-specs/extraction-flows.md:223-227]()

---

For detailed information on each stage or service, follow the links to the respective child pages:

- [Document Loaders](#5.1)
- [Chunking Strategies](#5.2)
- [Knowledge Graph Extraction](#5.3)
- [Embedding Generation](#5.4)
- [Structured Data Pipeline](#5.5)

---

