<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 6 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/max-lines-ignore](.github/max-lines-ignore)
- [docling/.agents/skills/docling/references/cli.md](docling/.agents/skills/docling/references/cli.md)
- [docling/cli/export_utils.py](docling/cli/export_utils.py)
- [docling/cli/main.py](docling/cli/main.py)
- [docling/cli/remote.py](docling/cli/remote.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



## Purpose and Scope

This page documents the `docling` command-line interface (CLI), which provides a convenient, scriptable way to convert documents from a wide variety of supported input formats (e.g., PDF, DOCX, HTML, images, audio, and video) into structured, unified output representations. The CLI acts as a high-level front end to Docling’s document conversion pipelines and model management systems.

This is a parent page providing a high-level overview of the CLI entry points, architectures, and output formats. For detailed command documentation and parameters, refer to the child pages:
- [Document Conversion CLI](#6.1)
- [Model Management CLI](#6.2)

For programmatic document conversion through the Python API, refer to the [Python SDK](#7). For detailed pipeline configuration, see [Configuration and Pipeline Options](#2.3). For foundational conversion engine architecture, consult [Core Architecture](#2).

**Sources:** [docling/cli/main.py:1-166](), [docling/cli/main.py:432-628]()

## Overview

Docling’s command line tooling is organized into multiple primary entry points:

- `docling` — The main document conversion interface, implemented in `docling.cli.main` [docling/cli/main.py:71]().
- `docling convert-remote` — Enables converting documents using a remote Docling service (`docling-serve`) [docling/cli/remote.py:4-130]().
- `docling-tools` — A utility command group focused on managing model artifacts and diagnostics [docling/cli/tools.py:1-38]().

The core command for local conversions is `docling convert`, which wraps the `DocumentConverter` API and supports extensive customization of input formats, output formats, pipelines, and model backends.

**Sources:** [docling/cli/main.py:71](), [docling/document_converter.py:132-145](), [packages/docling/pyproject.toml:67-69]()

## CLI Architecture

### Component Structure

Docling’s CLI is built with the Python `typer` library, which facilitates declarative CLI construction via decorators and type annotations. The CLI acts as a binding layer between shell commands and the document conversion engine in Python.

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["docling CLI"]
    end

    subgraph "CLI Layer (docling/cli/main.py)"
        TyperApp["Typer Application<br/>`app = typer.Typer()`"]
        ConvertCmd["`convert` command<br/>`@app.command()`"]
        RemoteCmd["`convert-remote` command<br/>`@app.command()`"]
        ModelCmd["`docling-tools models` group"]
    end

    subgraph "Conversion Orchestration"
        DocConverter["`DocumentConverter`<br/>(document_converter.py)"]
        FormatOptions["`PdfFormatOption`, other format options"]
        PipelineOptions["`PdfPipelineOptions`, `VlmPipelineOptions`"]
    end

    subgraph "Export Layer"
        ExportDocs["`export_documents()`<br/>handling all output formats"]
        SupportedFormats["Markdown, JSON, HTML, Doctags, DocLang, Text, LaTeX, VTT, Chunks"]
    end

    CLI --> TyperApp
    TyperApp --> ConvertCmd
    TyperApp --> RemoteCmd
    TyperApp --> ModelCmd
    ConvertCmd --> DocConverter
    ConvertCmd --> FormatOptions
    FormatOptions --> PipelineOptions
    DocConverter --> ExportDocs
    ExportDocs --> SupportedFormats
```

**Sources:** [docling/cli/main.py:183-188](), [docling/cli/main.py:432-628](), [docling/document_converter.py:132-145]()

### Conversion Flow

The CLI follows a structured conversion workflow:

1. **Parse CLI arguments:** Input sources, input and output formats, pipeline choices, OCR options, etc.
2. **Build format and pipeline options:** Compose a per-format configuration dictionary for the `DocumentConverter`.
3. **Initialize DocumentConverter:** Instantiate with format and pipeline options and any relevant model presets.
4. **Execute conversion:** Call `convert_all()` for batch processing of inputs, yielding `ConversionResult` objects.
5. **Export results:** Emit one or more output formats to disk using dedicated export methods.

```mermaid
graph LR
    Args["CLI Arguments: source, --from, --to, --pipeline, --ocr, etc."] -->|
        Parse| Parse["Argument Parsing via Typer decorators"]

    Parse --> BuildOpts["Build `format_options` dict"]

    BuildOpts --> InitConv["Initialize `DocumentConverter`"]

    InitConv --> Convert["Call `convert_all()`"]

    Convert --> Results["Iterable of `ConversionResult`s"]

    Results --> Export["Call `export_documents()`"]

    Export --> Write["Write output files to disk"]
```

**Sources:** [docling/cli/main.py:432-842](), [docling/document_converter.py:132-145]()

## Document Conversion CLI (`docling convert`)

The `docling convert` command is the primary tool for document parsing and conversion. It supports extensive options to tailor the processing:

- **Input format filtering:** Use `--from` to restrict input formats (`pdf`, `docx`, `xlsx`, `odf`, etc.), avoiding ambiguous format detection [docling/cli/main.py:441]().
- **Output format selection:** Specify one or more output types via `--to` (e.g., `md`, `json`, `html`, `doctags`, `doclang`, `latex`) [docling/cli/main.py:442]().
- **Pipeline choice:** Select from various pipelines like `standard` (default), `vlm` (GPU-accelerated Vision Language Models), or `native` (raw PDF content dumping) with the `--pipeline` option [docling/cli/main.py:470]().
- **OCR configuration:** Control OCR engines (`rapidocr`, `tesseract`, `easyocr`, `ocrmac`) and modes using `--ocr-engine`, `--ocr`, `--force-ocr`, `--ocr-mode` flags [docling/cli/main.py:494-513]().
- **Table extraction:** Enable or disable table structure detection with `--tables` flag [docling/cli/main.py:565]().
- **Model presets:** Pick preset VLM models with `--vlm-model` (e.g., `granite_docling`, `smoldocling`) [docling/cli/main.py:125-126]().

Additional features cater to audio, video, and image inputs — mapping to ASR and video pipelines with flags like `--asr-model`, `--video-sampling-mode`, and `--video-diarization`.

For detailed command usage, full parameter listings, and pipeline specifications, see [Document Conversion CLI](#6.1).

**Sources:** [docling/cli/main.py:432-628](), [docling/datamodel/pipeline_options.py](), [docling/datamodel/base_models.py]()

## Remote Conversion CLI (`docling convert-remote`)

The `convert-remote` command allows users to offload document conversion to a remote `docling-serve` service. It reuses the same output export logic as the local `convert` command, ensuring identical output formatting.

Features:
- Accepts local files/directories or HTTP URLs as sources.
- Filters input formats with `--from`.
- Supports output format selection via `--to`.
- Provides authentication options (`--service-url`, `--api-key`) configurable via environment variables or `.env` files.
- Omits local execution flags (device selection, thread limits, backend internals) which do not apply remotely.

For comprehensive instructions on remote service invocation, see [Document Conversion CLI](#6.1) and [docling/cli/remote.py:4-186]().

**Sources:** [docling/cli/remote.py:4-186](), [docling/cli/main.py:432-628]()

## Model Management CLI (`docling-tools models`)

Docling relies on external AI model artifacts for layout analysis, OCR, table detection, VLM, and enrichment. Model management is handled by the `docling-tools` utility, specifically under the `models` subcommand group, which includes:

- `docling-tools models download`: Downloads an official set of models for offline or air-gapped use. Supports layout, table structure, OCR, and language packs [docs/usage/advanced_options.md:7-27]().
- `docling-tools models download-hf-repo`: Enables downloading arbitrary model repositories from HuggingFace by repo ID.

```mermaid
graph TD
    Tools["docling-tools"] --> ModelsCmd["models command"]
    ModelsCmd --> Download["download"]
    ModelsCmd --> DownloadHF["download-hf-repo"]

    Download --> Cache["Stores models in local cache directory"]
    DownloadHF --> Cache
    Cache --> Util["Utilized by `DocumentConverter` pipelines"]
```

Users can configure model artifact paths (`--artifacts-path` CLI flag or `DOCLING_ARTIFACTS_PATH` env var) to point Docling to the locally downloaded model cache.

For comprehensive details on model management, see [Model Management CLI](#6.2).

**Sources:** [docling/cli/main.py:125, 150](), [docs/usage/advanced_options.md:7-28](), [docling/datamodel/settings.py]()

## Output Formats and Export

Docling’s CLI supports exporting DoclingDocuments to multiple output formats, controlled via the `--to` option. Exporting is handled centrally by the `export_documents()` function.

| Output Format | CLI Flag              | Export Method                       | Notes                                      |
|---------------|-----------------------|-----------------------------------|--------------------------------------------|
| Markdown      | `--to md`             | `doc.save_as_markdown()`          | Human-readable formatted text               |
| JSON          | `--to json`           | `doc.save_as_json()`              | Lossless serialization of DoclingDocument  |
| HTML          | `--to html`           | `doc.save_as_html()`              | Includes optional embedded styles/images   |
| Text          | `--to text`           | `doc.save_as_markdown(strict_text=True)` | Plain text extraction, minimal formatting   |
| DocTags       | `--to doctags`        | `doc.save_as_doctags()`           | Lightweight markup tags                      |
| DocLang       | `--to doclang`        | `doc.save_as_doclang()`            | XML representation of semantic structure    |
| DCLX Archive  | `--to dclx`           | ZIP archive of DocLang documents   | Compact, multipage container                 |
| LaTeX         | `--to latex`          | `doc.save_as_latex()`             | LaTeX source with document structure        |
| WebVTT        | `--to vtt`            | (WebVTT subtitle format)          | Useful for audio/video transcript alignment |
| Chunks        | `--to chunks`         | (Document chunking output)         | For downstream LLM applications              |

Images in export formats can be embedded, referenced, or replaced with placeholders, configured via `--image-export-mode`.

**Sources:** [docling/cli/main.py:233-337](), [docling/cli/export_utils.py:1-101]()

## System Diagnostics and Utility Flags

Docling CLI provides several commands and flags to inspect environment and assist diagnostics:

- `--version`: Prints version information for Docling and key components [docling/cli/main.py:197-213]().
- `--show-external-plugins`: Lists OCR, layout, and table structure plugins loaded by the system, sourced from model factories [docling/cli/main.py:215-230]().
- `--print-timings`: Enables verbose profiling and timing output for pipeline stages.

**Sources:** [docling/cli/main.py:197-230]()

---

## Linking to Child Pages

For detailed execution parameters, subcommand flags, and advanced usage guides, consult the child pages:

- [Document Conversion CLI](#6.1) — Detailed documentation for `docling convert` and `docling-remote`.
- [Model Management CLI](#6.2) — Detailed documentation for `docling-tools models download`.

---

## Code Entity Mapping

The following diagram bridges natural language interface features to code entities within the repository.

```mermaid
graph LR
    NL_Convert["Convert Documents (CLI)"]
    NL_Models["Manage Models (CLI)"]
    NL_Export["Export Outputs (Formats)"]

    CE_Main["`docling.cli.main:app` (Typer app)"]
    CE_ConvertCmd["`convert` command handler (main.py:432-628)"]
    CE_ConvertFunc["`DocumentConverter` (document_converter.py)"]
    CE_FormatOpts["`PdfFormatOption` / others (document_converter.py)"]
    CE_PipelineOpts["`PdfPipelineOptions`, `VlmPipelineOptions` (pipeline_options.py)"]
    CE_ExportFunc["`export_documents()` (main.py:233)"]

    CE_ToolsCmd["`docling-tools` CLI (tools.py)"]
    CE_ModelsCmd["`models` subcommand group"]
    CE_ModelDownload["`models download` command"]

    NL_Convert --> CE_Main
    NL_Convert --> CE_ConvertCmd
    CE_ConvertCmd --> CE_ConvertFunc
    CE_ConvertCmd --> CE_FormatOpts
    CE_FormatOpts --> CE_PipelineOpts
    CE_ConvertFunc --> CE_ExportFunc
    CE_ExportFunc --> NL_Export

    NL_Models --> CE_ToolsCmd
    CE_ToolsCmd --> CE_ModelsCmd
    CE_ModelsCmd --> CE_ModelDownload
```

**Sources:** [docling/cli/main.py:432-628](), [docling/document_converter.py:132-145](), [docling/cli/tools.py:1-38](), [docling/cli/main.py:233]()

---

