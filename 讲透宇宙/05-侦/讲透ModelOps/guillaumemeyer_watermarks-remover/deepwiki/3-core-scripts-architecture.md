<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 3 Core Scripts Architecture · fetched 2026-11-28 -->

# Core Scripts Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/clean_file.py](service/scripts/clean_file.py)
- [service/scripts/common.py](service/scripts/common.py)
- [service/scripts/format_dispatch.py](service/scripts/format_dispatch.py)
- [service/scripts/inspect_file.py](service/scripts/inspect_file.py)
- [tests/test_audit.py](tests/test_audit.py)
- [tests/test_clean_file_quiet.py](tests/test_clean_file_quiet.py)
- [tests/test_clean_options_normalize_spaces.py](tests/test_clean_options_normalize_spaces.py)
- [tests/test_json_exit_code.py](tests/test_json_exit_code.py)
- [tests/test_latex_meta.py](tests/test_latex_meta.py)
- [tests/test_pdf_attachments.py](tests/test_pdf_attachments.py)
- [tests/test_pdf_deep_images.py](tests/test_pdf_deep_images.py)
- [tests/test_pdf_structural_rewrite.py](tests/test_pdf_structural_rewrite.py)
- [tests/test_source_extension_coverage.py](tests/test_source_extension_coverage.py)

</details>



The `service/scripts/` directory contains the core technical implementation of the `watermarks-remover` tool. The architecture follows a strict **stdlib-first** design philosophy, ensuring that core inspection and cleaning logic remains lightweight and self-contained, while delegating heavy optional workloads (such as LLM-based statistical rewriting or deep image verification) to specialized modules or backends.

The system is organized around two unified entrypoints—`inspect_file.py` and `clean_file.py`—which abstract away the complexity of handling diverse file formats, ranging from plain text and source code files to raster images, audio/video streams, and complex document containers.

For details on individual processing layers, see the child pages linked below:
- [Layer A: Unicode and Homoglyph Cleaning](#3.1)
- [Layer B: Statistical Watermark Rewriting](#3.2)
- [Image and Media Metadata Cleaning](#3.3)
- [Container and Document Metadata Cleaning](#3.4)
- [Detection, Scoring, and Stylometry](#3.5)

---

## Unified Entrypoints and Dispatch Logic

The unified scripts rely on `format_dispatch.py` and `common.py` to classify incoming file paths or byte streams before routing them to the appropriate format-specific modules.

### Pipeline Dispatch Flow
The following diagram illustrates how user requests bridge Natural Language Space intent to Code Entity Space entrypoints and classifiers.

```mermaid
graph TD
    User["UserCLI"] --> Clean["clean_file.py"]
    User --> Inspect["inspect_file.py"]

    subgraph "Code Entity Space"
        Clean --> Dispatch["format_dispatch.classify()"]
        Inspect --> Dispatch
        Dispatch -->|text| TextMod["text_unicode.py"]
        Dispatch -->|image| ImageMod["image_meta.py"]
        Dispatch -->|av| AVMod["av_meta.py"]
        Dispatch -->|container| ContainerMod["container_meta.py"]
    end

    subgraph "Security Guards"
        Clean --> Guard["common.guard_binary()"]
        Inspect --> Guard
    end
```
**Sources:** [service/scripts/clean_file.py:30-108](), [service/scripts/inspect_file.py:27-72](), [service/scripts/format_dispatch.py:160-189]()

### Entrypoint Reference
*   **`inspect_file.py`**: Performs non-destructive analysis across formats, returning structured diagnostic reports (`TextInspectReport`, `ImageInspectReport`, `ContainerInspectReport`) [service/scripts/inspect_file.py:73-134]().
*   **`clean_file.py`**: Executes deterministic cleaning and provenance stripping. Supports in-place modification (`--in-place`), output redirection (`-o`), and JSON structured output (`--json`) [service/scripts/clean_file.py:30-185]().
*   **`format_dispatch.py`**: Provides `classify()` and `classify_bytes()` which inspect file extensions against known registries (`TEXT_EXTS`, `IMAGE_EXTS`, `CONTAINER_EXTS`, `AV_EXTS`) before falling back to 4096-byte header magic sniffing [service/scripts/format_dispatch.py:26-189]().
*   **`common.py`**: Implements input size bounds (`MAX_INPUT_BYTES`), binary safety checks (`looks_binary()`, `guard_binary()`), and strict child-process resource controls [service/scripts/common.py:15-120]().

**Sources:** [service/scripts/clean_file.py:1-185](), [service/scripts/inspect_file.py:1-138](), [service/scripts/format_dispatch.py:1-189](), [service/scripts/common.py:1-155]()

---

## Processing Layers Overview

### 3.1. Layer A: Unicode and Homoglyph Cleaning
Handled primarily by `text_unicode.py`, Layer A provides deterministic detection and removal of invisible characters, zero-width joiners/spaces, bidi control overrides, variation selectors, tag characters, and confusable Latin homoglyphs. 
* For details, see [Layer A: Unicode and Homoglyph Cleaning](#3.1).

**Sources:** [service/scripts/text_unicode.py:1-300]()

### 3.2. Layer B: Statistical Watermark Rewriting
Handled by `rewrite_text.py`, Layer B targets soft-bound, token-sampling statistical watermarks through multi-backend rewriting strategies (paraphrase, humanize, code, backtranslate, structural, and MLM fill-in-the-middle).
* For details, see [Layer B: Statistical Watermark Rewriting](#3.2).

**Sources:** [service/scripts/rewrite_text.py:1-250]()

### 3.3. Image and Media Metadata Cleaning
Handled by `image_meta.py` and `av_meta.py`, this layer sniffs container headers (PNG, JPEG, WebP, AVIF, HEIC, MP4, FLAC, etc.), parses structure chunks and segments, detects C2PA/JUMBF manifests, and strips AI provenance while preserving asset integrity.
* For details, see [Image and Media Metadata Cleaning](#3.3).

**Sources:** [service/scripts/image_meta.py:1-300](), [service/scripts/av_meta.py:1-200]()

### 3.4. Container and Document Metadata Cleaning
Handled by `container_meta.py`, this module traverses structured markup and archive formats (PDF, SVG, HTML, Markdown, LaTeX, OOXML parts in DOCX/XLSX/PPTX, ODT, and EPUB zip structures) to excise provenance metadata and embedded tracking carriers.
* For details, see [Container and Document Metadata Cleaning](#3.4).

#### 3.4.1. PDF Cleaning Pipeline
PDF cleaning combines multi-stage remediation: document-level metadata purging via `exiftool`, structural rebuilding via `qpdf` to eliminate incremental update leaks, deep image XObject re-distillation through Ghostscript, and recursive attachment cleaning.
* For details, see [PDF Cleaning Pipeline](#3.4.1).

**Sources:** [service/scripts/container_meta.py:1-500](), [tests/test_pdf_deep_images.py:1-164](), [tests/test_pdf_attachments.py:1-179]()

### 3.5. Detection, Scoring, and Stylometry
Covers detection-side adapters (`detect_text_watermark.py`, `text_detectors.py`, `detect_gumbel.py`), keyed-Gumbel and MarkLLM verification harnesses, and stylometric cadence evaluation (`score_stylometry.py`).
* For details, see [Detection, Scoring, and Stylometry](#3.5).

**Sources:** [service/scripts/detect_text_watermark.py:1-200](), [service/scripts/score_stylometry.py:1-150]()

---

