<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 2 Core Parsing Architecture · fetched 2026-11-19 -->

# Core Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/middle-json/README.md](docs/next/middle-json/README.md)
- [docs/next/middle-json/envelope.md](docs/next/middle-json/envelope.md)
- [mineru/backend/analysis/contracts.py](mineru/backend/analysis/contracts.py)
- [mineru/backend/analysis/pdf/constants.py](mineru/backend/analysis/pdf/constants.py)
- [mineru/backend/analysis/pdf/formulas.py](mineru/backend/analysis/pdf/formulas.py)
- [mineru/backend/analysis/pdf/normalization.py](mineru/backend/analysis/pdf/normalization.py)
- [mineru/backend/analysis/pdf/pipeline.py](mineru/backend/analysis/pdf/pipeline.py)
- [mineru/backend/analyze.py](mineru/backend/analyze.py)
- [mineru/backend/postprocess/__init__.py](mineru/backend/postprocess/__init__.py)
- [mineru/backend/postprocess/legacy_schema_adapter.py](mineru/backend/postprocess/legacy_schema_adapter.py)
- [mineru/render/structured_content.py](mineru/render/structured_content.py)
- [tests/unittest/test_backend_architecture.py](tests/unittest/test_backend_architecture.py)
- [tests/unittest/test_docvortex_protocol.py](tests/unittest/test_docvortex_protocol.py)
- [tests/unittest/test_legacy_schema_adapter.py](tests/unittest/test_legacy_schema_adapter.py)
- [tests/unittest/test_model_json.py](tests/unittest/test_model_json.py)
- [tests/unittest/test_pdf_analyze_visual_blocks.py](tests/unittest/test_pdf_analyze_visual_blocks.py)
- [tests/unittest/test_pdf_layout_integration.py](tests/unittest/test_pdf_layout_integration.py)
- [tests/unittest/test_pdf_text_block_normalization.py](tests/unittest/test_pdf_text_block_normalization.py)

</details>



The core parsing architecture of MinerU 4.x provides a unified ingestion and transformation pipeline that converts raw document bytes (PDF, HTML, EPUB, Office, CSV, OFD) into structured `ParseResult` instances and rich output formats. The architecture decouples model-specific feature extraction from intermediate schemas and rendering pipelines via the `docvortex` integration boundary [mineru/backend/analyze.py:8-17]().

For deep dives into specific subsystems, refer to the child pages:
- [Parser Contracts: DocumentParser & ParseResult](#2.1) — Abstractions in `mineru/parser/base.py`, page-range handling, and file-type detection.
- [middle_json Schema 2.0](#2.2) — Schema contract, envelope, namespaces, and migration adapters.
- [Rendering & Output Formats](#2.3) — The `mineru/render` package and artifact materialization (`ParseResult.save`).
- [PDF Analysis Pipeline](#2.4) — The `mineru/backend/analysis/pdf` pipeline, batching, and analysis entrypoints.
- [Non-PDF & Flash Format Support](#2.5) — HTML, EPUB, ODF, RTF, OFD, Office, and CSV flash parsing.
- [Post-Processing & LLM-Aided Refinement](#2.6) — Post-processing, title leveling, and LLM-aided table cell continuation.

---

## 1. End-to-End Parsing Flow

When a client initiates document parsing through the CLI, API, or Python SDK, raw bytes flow through a deterministic sequence managed by `MinerUParser`: type detection, file-specific analysis, model-to-middle standardization, optional LLM post-processing, and multi-format rendering.

Title: "End-to-End Document Parsing Flow bridging Natural Language Requests to Code Entities"
```mermaid
graph TD
    NLInput["Raw Document Bytes"] --> ParserClass["mineru.parser.mineru_parser.MinerUParser.parse()"]
    ParserClass --> AnalysisFacade["mineru.backend.analyze.doc_analyze()"]
    AnalysisFacade --> RawModel["docvortex.schema.ModelJson"]
    RawModel --> PostProc["mineru.backend.postprocess.document.model_json_to_middle_json()"]
    PostProc --> SchemaObj["docvortex.schema.MiddleJson"]
    SchemaObj --> ResultClass["mineru.parser.base.ParseResult"]
    ResultClass --> RenderMethod["ParseResult.markdown() / ParseResult.save()"]
```
Sources: [mineru/backend/analyze.py:32-92]()

---

## 2. Dispatch and Backend Execution

The core dispatch logic routes incoming documents based on their detected file suffix to specialized analyzer pipelines, returning standardized intermediate representations.

Title: "File Type Dispatch and Execution Architecture"
```mermaid
graph TD
    Entry["mineru.backend.analyze.doc_analyze()"] --> Check{"file_suffix"}
    Check -->|"pdf"| PDF["mineru.backend.analysis.pdf.pipeline.analyze_pdf"]
    Check -->|"csv / tsv"| CSV["mineru.backend.analysis.csv.analyze_csv"]
    Check -->|"epub"| EPUB["mineru.backend.analysis.epub.analyze_epub"]
    Check -->|"html"| HTML["mineru.backend.analysis.html.analyze_html"]
    Check -->|"mhtml"| MHTML["mineru.backend.analysis.mhtml.analyze_mhtml"]
    Check -->|"ofd"| OFD["mineru.backend.analysis.ofd.analyze_ofd"]
    Check -->|"office/rtf"| Office["mineru.backend.analysis.office.analyze_office"]
    PDF --> ModelJson["docvortex.schema.ModelJson"]
    CSV --> ModelJson
    EPUB --> ModelJson
    HTML --> ModelJson
    MHTML --> ModelJson
    OFD --> ModelJson
    Office --> ModelJson
    ModelJson --> PostProc["mineru.backend.postprocess.document.model_json_to_middle_json()"]
    PostProc --> ReturnResult["ParseResult & MiddleJson"]
```
Sources: [mineru/backend/analyze.py:32-92]()

---

## 3. Subsystem Overviews and Child Page Links

### 2.1 Parser Contracts: DocumentParser & ParseResult
The abstract base class `DocumentParser` defines synchronous and asynchronous parse interfaces (`parse`, `parse_async`, `parse_batch`, `parse_batch_async`). `ParseResult` encapsulates the `MiddleJson` payload, providing lazy rendering methods (`markdown()`, `structured_content()`) and asset persistence via `save(writer)`. The `MinerUParser` class implements these contracts, handling input preparation, file type detection, and page range processing.
- **For details, see [Parser Contracts: DocumentParser & ParseResult](#2.1).**

Sources: [mineru/backend/analyze.py:8-17]()

### 2.2 middle_json Schema 2.0
MinerU uses Middle JSON Schema 2.0 (`schema_version` field), which strictly structures pages, blocks, and inline spans while isolating backend metadata and product extensions under `extensions["mineru"]`. The `ParseResult.from_dict` and `ParseResult.to_dict` methods handle serialization and deserialization of this schema.
- **For details, see [middle_json Schema 2.0](#2.2).**

Sources: [docs/next/middle-json/envelope.md:7-19]()

### 2.3 Rendering & Output Formats
The `mineru/render` package supports various target formats, including Markdown, HTML, LaTeX, DOCX, EPUB, and PDF. `ParseResult` provides methods like `markdown()` and `structured_content()` for direct output. The `ParseResult.save()` method materializes the `MiddleJson`, text artifacts, and image assets into a target `DataWriter`.
- **For details, see [Rendering & Output Formats](#2.3).**

Sources: [mineru/render/structured_content.py:12-24]()

### 2.4 PDF Analysis Pipeline
Located under `mineru/backend/analysis/pdf`, the PDF pipeline manages window/page batching, native text extraction, script detection, text styles, table region handling, formula extraction, and geometry normalization. Normalization steps include title splitting and cleaning PDF metadata. The pipeline also handles visual block rotation and image cropping.
- **For details, see [PDF Analysis Pipeline](#2.4).**

Sources: [mineru/backend/analysis/pdf/pipeline.py:86-114](), [mineru/backend/analysis/pdf/normalization.py:44-65]()

### 2.5 Non-PDF & Flash Format Support
Non-PDF formats such as HTML, EPUB, ODF, RTF, OFD, legacy office formats, and CSV are parsed in flash mode through specialized analyzer submodules under `mineru/backend/analysis/`. These utilize fast paths for text-heavy extensions and incorporate strict resource limits.
- **For details, see [Non-PDF & Flash Format Support](#2.5).**

Sources: [mineru/backend/analyze.py:60-84]()

### 2.6 Post-Processing & LLM-Aided Refinement
The `mineru/backend/postprocess` package handles legacy schema migration, title leveling, and asynchronous LLM-aided refinement. Features such as title leveling and table cell continuation execute over standardized `MiddleJson` instances.
- **For details, see [Post-Processing & LLM-Aided Refinement](#2.6).**

Sources: [mineru/backend/analyze.py:86-92](), [mineru/backend/postprocess/legacy_schema_adapter.py:98-123]()

---

