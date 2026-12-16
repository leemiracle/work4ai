<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zcodeignore](.zcodeignore)
- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/quick_start/index.md](docs/en/quick_start/index.md)
- [docs/en/usage/index.md](docs/en/usage/index.md)
- [docs/next/architecture.md](docs/next/architecture.md)
- [docs/next/cli/mineru-kit-parse.md](docs/next/cli/mineru-kit-parse.md)
- [docs/next/cli/mineru-parse.md](docs/next/cli/mineru-parse.md)
- [docs/next/decisions/0016-mineru-kit-parse-command.md](docs/next/decisions/0016-mineru-kit-parse-command.md)
- [docs/next/glossary.md](docs/next/glossary.md)
- [docs/next/middle-json/current-medium.md](docs/next/middle-json/current-medium.md)
- [docs/next/sdk/parser.md](docs/next/sdk/parser.md)
- [docs/next/sdk/tiers-errors.md](docs/next/sdk/tiers-errors.md)
- [docs/next/workflows.md](docs/next/workflows.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/quick_start/index.md](docs/zh/quick_start/index.md)
- [docs/zh/usage/index.md](docs/zh/usage/index.md)
- [mineru/types.py](mineru/types.py)
- [mkdocs.yml](mkdocs.yml)
- [skills/mineru/SKILL.md](skills/mineru/SKILL.md)
- [tests/unittest/test_docvortex_import_boundary.py](tests/unittest/test_docvortex_import_boundary.py)
- [tests/unittest/test_pdf_tight_spacing.py](tests/unittest/test_pdf_tight_spacing.py)

</details>



## Purpose and Scope
This section defines MinerU-specific technical terms, data structures, and architectural concepts across the codebase. It bridges natural language descriptions with exact code entities, classes, and file pointers for developers, system integrators, and maintainers.

Sources: [docs/next/glossary.md:1-20]()

---

## Core Product & Architecture Concepts

### Tier
User-visible quality and speed grade for document parsing. Valid values are `"flash"`, `"basic"`, `"standard"`, and `"advanced"`.
*   **Implementation**: Defined in `Tier` [mineru/types.py:87-92]() and validated via `validate_tier()` [mineru/types.py:155-160](). Default selections are managed by tier selection logic [mineru/types.py:169-199]().

### Effort
Internal execution strength derived from the selected `tier` to control model inference budgets and iteration counts.
*   **Implementation**: Encapsulated in runtime option specifications to configure analyzer backends across different document types.

### Doclib
The local document library subsystem responsible for file ingestion, SHA256 deduplication, caching, search indices, and background watch loops.
*   **Implementation**: Coordinated under `mineru/doclib/` services and daemon components [docs/next/architecture.md:21-36](). The main application entry point is `mineru/doclib/app.py`.

### Docvortex
The external shared document schema and type definitions library imported across MinerU for native format parsing and structural representation.
*   **Implementation**: Imported from `docvortex.schema` in `mineru/types.py:6-85](). This includes core schema definitions like `MiddleJson` and `ModelJson`.

### Source Type
Metadata classification indicating the origin, file format, and ingestion channel of a document source.
*   **Implementation**: Handled across upload and ingestion pipelines within doclib and ingestion services [docs/next/architecture.md:32]().

### Owner Scope
The isolation boundary and access control context governing which processes, tokens, or sessions can access specific files, parse results, or asynchronous tasks.
*   **Implementation**: Enforced across API servers, session management, and local daemon state using execution stores and file references [docs/next/architecture.md:46-47]().

### Result Lease
A time-bound claim or reference held by a consumer on a generated parse artifact or temporary download file to prevent premature garbage collection.
*   **Implementation**: Managed via execution stores and reference counters to guarantee artifact persistence during active API requests [docs/next/architecture.md:46-47]().

Sources: [mineru/types.py:6-199](), [docs/next/architecture.md:21-47]()

---

## Data Structures & Representation

### Middle JSON
The standardized intermediate document representation produced by all backends before rendering into Markdown or other output formats (Schema version 2.0).
*   **Implementation**: Represented by `MiddleJson` [mineru/types.py:84]() and stored in the doclib cache [docs/next/architecture.md:39](). Defined strictly by Pydantic v2 models in `docvortex.schema` and re-exported in `mineru/types.py:6-85]().

### ModelJson
The raw or structured output format produced directly by model inference stages prior to middle JSON conversion and clean-up.
*   **Implementation**: Represented by `ModelJson` [mineru/types.py:82]() and defined in `docvortex.schema` [mineru/types.py:6-85](). Used for internal analysis before conversion to `MiddleJson` [docs/next/architecture.md:14]().

### Structured Content
Hierarchical representation of parsed document elements, blocks, and text spans used for advanced navigation, layout fidelity, and content rendering.
*   **Implementation**: Embodied by `Block` and `InlineSpan` types within `docvortex.schema` [mineru/types.py:16-77]().

### Locator
A precise addressing mechanism for locating pages, blocks, or characters within parsed documents (e.g., `doc:{short_id}/tier:{tier}/page:{page_no}/block:{block_no}`).
*   **Implementation**: Used for progressive reading and citation resolution [skills/mineru/SKILL.md:27](). The `ContentReadService` uses locators to retrieve targeted content [docs/next/architecture.md:34]().

### Short ID
A short hash or identifier used to uniquely reference documents and files within the local document library.
*   **Implementation**: Initialized from SHA256 prefixes across doclib services and routing locators [skills/mineru/SKILL.md:27]().

### Envelope
The standardized JSON response structure encapsulating API payloads, metadata, and error codes in compliance with API specifications.
*   **Implementation**: Implemented across REST endpoints to ensure consistent response formatting and status wrapping.

### DataWriter
The internal writer component responsible for serializing parsed pages and sidecar assets into batch storage.
*   **Implementation**: Handled by parse service logic and batch writers within the doclib's execution services [docs/next/architecture.md:33]().

### ParseResult
The standardized container object returned by parsing operations containing rendered outputs, pages, and accessors.
*   **Implementation**: Produced by document analyzer pipelines to encapsulate the parsed document structure and render methods.

Sources: [mineru/types.py:6-85](), [skills/mineru/SKILL.md:27](), [docs/next/architecture.md:14](), [docs/next/architecture.md:33-39]()

---

## Parsing Execution & Backends

### Flash Mode
A fast, CPU-only parsing path used primarily for rapid discovery, previewing, and low-cost indexing without heavy model weights.
*   **Implementation**: Associated with the `"flash"` tier in `mineru/types.py:88` and utilized for native text or non-PDF format extractions [docs/en/quick_start/index.md:46-49]().

### Parse Mode
The operational mode for text extraction and OCR handling during parsing (`"auto"`, `"txt"`, or `"ocr"`).
*   **Implementation**: Passed as parameters like `ocr_mode` to govern whether text layers are read directly or routed through OCR models [docs/en/quick_start/index.md:48-51]().

### Small Backend
The execution engine selection for lightweight local models, choosing between `onnx` and `torch` variants.
*   **Implementation**: Managed via model runtimes supporting ONNX runtimes out of the box with Torch extensions available [docs/en/quick_start/index.md:33]().

### VLM Engine
The inference engine selection for Vision-Language Models, supporting backends such as `vLLM`, `LMDeploy`, `llama.cpp`, and `MLX`.
*   **Implementation**: Configured in model inference runtimes with `llama.cpp` bundled in base installations and high-throughput engines available via extras [docs/en/quick_start/index.md:33-34]().

Sources: [mineru/types.py:88](), [docs/en/quick_start/index.md:33-51]()

---

## Storage, Caching & Library Management

### Parse Batch
Segmented parse result files cached on disk organized by file hash and tier (`parsed/<sha-prefix>/<sha>/<tier>/...`).
*   **Implementation**: Managed by `ParseExecutionService` to save cached artifacts and update local indexes [docs/next/architecture.md:33]().

### Compaction
The background task process that merges overlapping or fragmented parse batches into unified per-page JSON stores.
*   **Implementation**: Background worker process located in doclib to optimize storage efficiency [docs/next/architecture.md:35]().

### Supersession
The cache management process ensuring that newer parse runs or tier updates correctly supersede outdated cache entries without data corruption.
*   **Implementation**: Handled via cache invalidation and queue control services [docs/next/architecture.md:32]().

### FTS
The SQLite-backed full-text search index used to query document content, metadata, and snippets across the library.
*   **Implementation**: Built on top of SQLite database managers to power search and find services [docs/next/architecture.md:44]().

### FileStore / ExecutionStore
The storage managers responsible for persisting uploaded files, temporary assets, and asynchronous job states in API servers.
*   **Implementation**: Core state management components within V1 API servers and task routers [docs/next/architecture.md:19]().

Sources: [docs/next/architecture.md:19](), [docs/next/architecture.md:32-44]()

---

## Services, Client Infrastructure & Integration

### Managed Parse Server
A local parse-server instance whose lifecycle (startup, supervision, and shutdown) is automatically managed by the doclib daemon.
*   **Implementation**: Spun up automatically by WebUI or client interfaces when an external endpoint is not provided [docs/en/quick_start/index.md:76]().

### Endpoint Discovery
The capability of a parse server to publish its supported execution tiers and capabilities dynamically via health endpoints.
*   **Implementation**: Implemented via endpoint configuration files pointing to UDS or TCP loopback sockets [docs/next/architecture.md:25]().

### Artifact Client
A client abstraction responsible for retrieving remote artifacts, model weights, or parsed results from servers.
*   **Implementation**: Utilized in WebUI and SDK client layers, such as `V1ArtifactClient` [docs/next/workflows.md:29]().

Sources: [docs/en/quick_start/index.md:76](), [docs/next/architecture.md:25](), [docs/next/workflows.md:29]()

---

## System to Code Entity Mappings

### Diagram 1: Parsing & Schema Concepts to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_TIER[""Tier""]
        NL_MIDDLE_JSON[""Middle JSON""]
        NL_MODEL_JSON[""ModelJson""]
        NL_PARSER[""ParseResult""]
    end

    subgraph CodeEntitySpace
        CE_TIER["validate_tier() in mineru/types.py:155"]
        CE_MIDDLE_JSON["MiddleJson in mineru/types.py:84"]
        CE_MODEL_JSON["ModelJson in mineru/types.py:82"]
        CE_PARSER["ParseResult in mineru/parser/base.py"]
    end

    NL_TIER --> CE_TIER
    NL_MIDDLE_JSON --> CE_MIDDLE_JSON
    NL_MODEL_JSON --> CE_MODEL_JSON
    NL_PARSER --> CE_PARSER
```
Sources: [mineru/types.py:82-160]()

### Diagram 2: Storage & Services to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_COMPACT[""Compaction""]
        NL_FTS[""FTS Index""]
        NL_STORE[""FileStore/ExecutionStore""]
        NL_CLIENT[""Artifact Client""]
    end

    subgraph CodeEntitySpace
        CE_COMPACT["background/compaction.py"]
        CE_FTS["doclib/core/fts.py"]
        CE_STORE["mineru/parser/api_server.py"]
        CE_CLIENT["V1ArtifactClient in workflows"]
    end

    NL_COMPACT --> CE_COMPACT
    NL_FTS --> CE_FTS
    NL_STORE --> CE_STORE
    NL_CLIENT --> CE_CLIENT
```
Sources: [docs/next/architecture.md:19](), [docs/next/architecture.md:35](), [docs/next/architecture.md:44]()