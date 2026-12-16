<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 3 Conversion System · fetched 2026-11-13 -->

# Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)
- [packages/markitdown/src/markitdown/converters/__init__.py](packages/markitdown/src/markitdown/converters/__init__.py)

</details>



## Purpose and Scope

The Conversion System is the core mechanism by which MarkItDown transforms various document formats into Markdown. This page provides an overview of the converter architecture, the converter registry, the priority system, and the conversion process flow.

For details on specific converter implementations, see the following child pages:
- [DocumentConverter Interface](#3.1) — The abstract base class and method contracts in `_base_converter.py`.
- [Office Document Converters](#3.2) — Handling DOCX, XLSX, XLS, and PPTX.
- [PDF Converter](#3.3) — PDF extraction with table and form support via `pdfplumber`.
- [Web Content Converters](#3.4) — HTML, RSS, Wikipedia, YouTube, and Bing SERP.
- [Media Converters](#3.5) — Image and Audio processing with metadata and transcription.
- [Specialized Converters](#3.6) — Outlook MSG, ZIP, CSV, IPYNB, and Plain Text.
- [Azure Document Intelligence Integration](#3.7) — Advanced OCR-based conversion via `DocumentIntelligenceConverter`.
- [Azure Content Understanding Integration](#3.8) — Multi-modal conversion via `ContentUnderstandingConverter`.
- [LLM Integration for Image Captioning](#3.9) — Using AI to describe visual content in `_llm_caption.py`.
- [External Tool Integration](#3.10) — Integration with `exiftool`, `ffmpeg`, and `pydub`.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:22-43](), [packages/markitdown/src/markitdown/converters/__init__.py:1-54]()

## Converter Architecture Overview

The conversion system is built around the `DocumentConverter` abstract base class, which defines a standardized interface. Each converter is responsible for handling specific file formats or content types.

### DocumentConverter Interface

The `DocumentConverter` class defines two primary methods that form the contract for all conversion logic:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `accepts(file_stream, stream_info, **kwargs)` | Determines if the converter can handle the document based on metadata. | `bool` |
| `convert(file_stream, stream_info, **kwargs)` | Performs the actual transformation into Markdown. | `DocumentConverterResult` |

For a deep dive into the interface and the `StreamInfo` metadata object, see [DocumentConverter Interface](#3.1).

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:44-106]()

### DocumentConverterResult

The `DocumentConverterResult` class encapsulates the output of a conversion operation.

**Code Entity Space: DocumentConverterResult**
```mermaid
classDiagram
    class DocumentConverterResult {
        +str markdown
        +Optional[str] title
        +str text_content
        +__init__(markdown, title=None)
    }
    note for DocumentConverterResult "Defined in _base_converter.py\ntext_content is an alias for markdown"
```

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:5-40]()

## Converter Registry and Priority System

The `MarkItDown` class maintains a registry of converters using the `ConverterRegistration` dataclass. This registry is used to orchestrate which converters are tried and in what order.

### Priority Values and Registration

The priority system ensures that specialized converters are tried before generic ones. **Lower priority values are tried first.**

- `PRIORITY_SPECIFIC_FILE_FORMAT` = 0.0: Used for formats like `.docx`, `.pdf`, `.xlsx`. [packages/markitdown/src/markitdown/_markitdown.py:55-57]()
- `PRIORITY_GENERIC_FILE_FORMAT` = 10.0: Used for catch-all converters like `PlainTextConverter`. [packages/markitdown/src/markitdown/_markitdown.py:58-60]()

**System Mapping: Registry Logic**
```mermaid
graph TD
    subgraph "Code Entities"
        MD["MarkItDown Class"]
        CR["ConverterRegistration Dataclass"]
        DC["DocumentConverter Subclasses"]
    end

    subgraph "Priority Constants"
        P0["PRIORITY_SPECIFIC_FILE_FORMAT (0.0)"]
        P10["PRIORITY_GENERIC_FILE_FORMAT (10.0)"]
    end

    MD -- "stores list of" --> CR
    CR -- "wraps" --> DC
    CR -- "assigns" --> P0
    CR -- "assigns" --> P10

    MD -- "calls register_converter()" --> CR
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:53-60](), [packages/markitdown/src/markitdown/_markitdown.py:85-91]()

### Built-in Converter Registration

The `enable_builtins()` method registers all standard converters. Later registrations are tried first if they share the same priority.

| Converter Class | Priority | Key Formats |
|-----------------|----------|-------------|
| `PlainTextConverter` | 10.0 | `.txt`, `text/*` |
| `ZipConverter` | 10.0 | `.zip` |
| `HtmlConverter` | 10.0 | `.html`, `.htm` |
| `DocxConverter` | 0.0 | `.docx` |
| `PdfConverter` | 0.0 | `.pdf` |
| `CsvConverter` | 0.0 | `.csv` |
| `ContentUnderstandingConverter` | 0.0 | Multi-modal (Images, Video, Audio) |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:141-209]()

## Conversion Process Flow

The core conversion logic resides in the `_convert()` method of the `MarkItDown` class. It uses a double-nested loop to match the best possible converter to the document.

### The Conversion Loop

1. **Sorting**: Converters are sorted by priority (lower first). [packages/markitdown/src/markitdown/_markitdown.py:537-539]()
2. **Outer Loop**: Iterates through `stream_info_guesses` (generated by Magika and other sniffers). [packages/markitdown/src/markitdown/_markitdown.py:544]()
3. **Inner Loop**: Iterates through all registered converters. [packages/markitdown/src/markitdown/_markitdown.py:546]()
4. **Validation**: Calls `converter.accepts()`. If true, calls `converter.convert()`. [packages/markitdown/src/markitdown/_markitdown.py:552-555]()
5. **Cleanup**: Resets the `file_stream` position after every attempt using `file_stream.seek(cur_pos)`. [packages/markitdown/src/markitdown/_markitdown.py:560]()

**Conversion Attempt Flow**
```mermaid
flowchart TD
    A["_convert(file_stream, guesses)"] --> B["Sort _converters by priority"]
    B --> C["Loop through StreamInfo guesses"]
    C --> D["Loop through sorted converters"]
    D --> E{"converter.accepts()?"}
    E -- "Yes" --> F["converter.convert()"]
    E -- "No" --> G["Next Converter"]
    F -- "Success" --> H["Normalize & Return Result"]
    F -- "Failure" --> I["Track FailedConversionAttempt"]
    I --> J["file_stream.seek(original_pos)"]
    J --> G
    G --> D
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:531-624]()

## Exception Handling

The system uses a specific hierarchy to report conversion failures:

- `UnsupportedFormatException`: Raised if no converter claims to accept the file after all guesses are exhausted. [packages/markitdown/src/markitdown/_markitdown.py:613-615]()
- `FileConversionException`: Raised if converters accepted the file but failed during the `convert()` phase. It aggregates `FailedConversionAttempt` objects which contain the original traceback. [packages/markitdown/src/markitdown/_markitdown.py:617-624]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:46-51](), [packages/markitdown/src/markitdown/_markitdown.py:613-624]()

---

