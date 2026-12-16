<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · extra page Docling Decoder · fetched 2026-11-16 -->

# Docling Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-container.yaml](.github/workflows/build-container.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.gitignore](.gitignore)
- [containers/Containerfile.docling](containers/Containerfile.docling)
- [docs/tech-specs/docling-decoder.md](docs/tech-specs/docling-decoder.md)
- [docs/tech-specs/offline-invocation.md](docs/tech-specs/offline-invocation.md)
- [tests/unit/test_decoding/test_docling_processor.py](tests/unit/test_decoding/test_docling_processor.py)
- [trustgraph-docling/trustgraph/decoding/docling/__init__.py](trustgraph-docling/trustgraph/decoding/docling/__init__.py)
- [trustgraph-docling/trustgraph/decoding/docling/__main__.py](trustgraph-docling/trustgraph/decoding/docling/__main__.py)
- [trustgraph-docling/trustgraph/decoding/docling/processor.py](trustgraph-docling/trustgraph/decoding/docling/processor.py)

</details>



The Docling Decoder is a document decoding component in TrustGraph built on top of the `docling` library (`trustgraph-docling/trustgraph/decoding/docling/processor.py:3-48`), designed to convert various document formats into semantically meaningful and provenance-aware text or chunk representations. It serves as a layout-aware, lightweight alternative to the previously used `unstructured` library, addressing operational fragility and enhancing fidelity in preserving document structure, table markup, and semantic chunking.

This page provides a detailed technical overview of the Docling-based document decoder, focusing on its layout-aware conversion process, supported chunking modes, integration with the TrustGraph librarian for document and image storage, and the generation of provenance triples to trace knowledge origins.

---

## 1. Purpose and Scope

The Docling Decoder takes as input raw document bytes (PDF, DOCX, XLSX, PPTX, HTML, Markdown, CSV, plain text, etc.) and converts them into TrustGraph internal data classes suitable for further processing in the knowledge graph pipeline. It outputs either:

- `TextDocument` objects representing pages or sections grouped by layout (`trustgraph-docling/trustgraph/decoding/docling/processor.py:114-118`),
- Or `Chunk` objects representing semantically coherent text spans derived by Docling's hybrid chunking (`trustgraph-docling/trustgraph/decoding/docling/processor.py:120-126`),

depending on the configured `chunking_mode` parameter (`trustgraph-docling/trustgraph/decoding/docling/processor.py:76`).

Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:70-138`, `docs/tech-specs/docling-decoder.md:7-121`

---

## 2. Implementation & Class Structure

The decoder is implemented via the `Processor` class, inheriting from `FlowProcessor` in `trustgraph-docling/trustgraph/decoding/docling/processor.py`:

- `Processor` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:70`) initializes `DocumentConverter` with custom `PdfPipelineOptions` enabling OCR (`do_ocr = True`), table structure extraction (`do_table_structure = True`), and page image generation (`generate_page_images = True`) (`trustgraph-docling/trustgraph/decoding/docling/processor.py:80-84`).
- It registers `ConsumerSpec` for incoming `Document` messages and `ProducerSpec` for `TextDocument`, `Chunk` (conditional on hybrid mode), and `Triples` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:105-134`).

```mermaid
flowchart TB
  subgraph DoclingDecoder["Docling Decoder Processor"]
    direction TB
    Proc["Processor (trustgraph.decoding.docling.processor.Processor)"]
    Conv["DocumentConverter"]
    Hybrid["HybridChunker"]

    DocIn["ConsumerSpec: Document(bytes, mime)"]
    TextDocOut["ProducerSpec: TextDocument"]
    ChunkOut["ProducerSpec: Chunk"]
    TriplesOut["ProducerSpec: Triples"]
    Librarian["LibrarianSpec"]

    DocIn --> Proc
    Proc --> Conv
    Conv -->|Page mode| TextDocOut
    Conv -->|Hybrid mode| Hybrid --> ChunkOut
    TextDocOut --> TriplesOut
    ChunkOut --> TriplesOut
    TextDocOut --> Librarian
    ChunkOut --> Librarian
  end
```
Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:70-138`

---

## 3. In-Memory Conversion Pipeline

The conversion process avoids writing temporary files to disk, processing streams directly in memory:

- `convert_document(blob, mime_type, name_hint)` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:143`) wraps raw bytes into an `io.BytesIO` buffer and a `DocumentStream` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:153-154`).
- It invokes `self.converter.convert(stream, raises_on_error=True)` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:156`).
- Errors during parsing are captured gracefully; if partial document trees are returned alongside errors, warnings are logged and layout context is partially recovered (`trustgraph-docling/trustgraph/decoding/docling/processor.py:158-173`).

Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:143-181`

---

## 4. Chunking Modes

The processor supports two operational chunking modes set via `chunking_mode`:

### 4.1 Page Mode (`page`)
- Default mode. Decodes documents into page-level text items.
- `get_page_texts(doc)` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:182`) iterates through document items, aggregating text and HTML table markup by page number.
- Emits `TextDocument` messages for downstream chunking services (`trustgraph-docling/trustgraph/decoding/docling/processor.py:114-118`).

### 4.2 Hybrid Mode (`hybrid`)
- Utilizes Docling's `HybridChunker` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:32`) to perform semantic chunking respecting document hierarchy (headings, sections, lists, tables).
- Emits `Chunk` messages directly, bypassing downstream chunkers (`trustgraph-docling/trustgraph/decoding/docling/processor.py:120-126`).

Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:182-295`, `docs/tech-specs/docling-decoder.md:137-153`

---

## 5. Librarian Integration & Asset Storage

- The processor declares a `LibrarianSpec` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:135-137`).
- Extracted images and figures are stored in the librarian blob store with unique URIs but are excluded from the main text pipeline (`docs/tech-specs/docling-decoder.md:90-93`).
- Text pages or chunks are persisted as child documents in the librarian.

Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:135-137`, `docs/tech-specs/docling-decoder.md:90-93`

---

## 6. Provenance Triples Generation

Provenance tracking ensures traceability from extracted text blocks and chunks back to the original source document:

- Emits RDF triples (`Triples` messages) via `ProducerSpec` (`trustgraph-docling/trustgraph/decoding/docling/processor.py:129-133`).
- Associates page numbers using the `TG_PAGE_NUMBER` predicate (`tests/unit/test_decoding/test_docling_processor.py:18`, `trustgraph-docling/trustgraph/decoding/docling/processor.py:43`).
- Establishes `wasDerivedFrom` links from emitted entities to source document URIs (`docs/tech-specs/docling-decoder.md:61-64`).

Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:38-44`, `docs/tech-specs/docling-decoder.md:56-81`

---

## 7. Natural Language to Code Entity Mapping

The following diagrams bridge natural language system concepts to exact code entities in the codebase.

### Diagram 1: Ingestion to Conversion Flow
```mermaid
flowchart LR
    Ingest["Raw Document Stream"] -->|calls| ConvMethod["Processor.convert_document()"]
    ConvMethod -->|invokes| DocConv["DocumentConverter.convert()"]
    DocConv -->|parses via| PdfBackend["PyPdfiumDocumentBackend"]
    PdfBackend -->|extracts via| PdfOpts["PdfPipelineOptions"]
```
Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:80-97, 143-156`

### Diagram 2: Chunking & Provenance Flow
```mermaid
flowchart TB
    ParsedDoc["DoclingDocument"] --> PageMode{"chunking_mode == hybrid?"}
    PageMode -->|No| PageTexts["Processor.get_page_texts()"]
    PageTexts --> EmitTextDoc["TextDocument Schema"]
    PageMode -->|Yes| HybridChunker["HybridChunker"]
    HybridChunker --> EmitChunk["Chunk Schema"]
    EmitTextDoc --> Provenance["derived_entity_triples()"]
    EmitChunk --> Provenance
    Provenance --> TriplesOut["Triples Schema"]
```
Sources: `trustgraph-docling/trustgraph/decoding/docling/processor.py:32, 114-133, 182-191`, `trustgraph-docling/trustgraph/decoding/docling/processor.py:38-44`

---

# References

- `trustgraph-docling/trustgraph/decoding/docling/processor.py` [1-566]()
- `docs/tech-specs/docling-decoder.md` [1-182]()
- `tests/unit/test_decoding/test_docling_processor.py` [1-205]()

---

