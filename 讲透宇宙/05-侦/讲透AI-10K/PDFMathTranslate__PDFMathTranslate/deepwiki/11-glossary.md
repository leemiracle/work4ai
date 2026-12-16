<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf2zh/cache.py](pdf2zh/cache.py)
- [pdf2zh/config.py](pdf2zh/config.py)
- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)
- [pdf2zh/kernel/protocol.py](pdf2zh/kernel/protocol.py)
- [pdf2zh/kernel/registry.py](pdf2zh/kernel/registry.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)
- [test/test_cache.py](test/test_cache.py)
- [test/test_translator.py](test/test_translator.py)

</details>



This glossary defines technical terms, internal components, and domain-specific jargon used within the PDFMathTranslate codebase.

## Core System Components

### pdf2zh
The primary entry point and package name for the tool. It refers to both the CLI utility and the underlying logic for converting English (or other language) PDFs to translated versions (typically Chinese, hence "zh") while preserving mathematical formulas and layout [README.md:25-26]().

### BabelDOC
An experimental translation backend and service integration. It is used as a high-level provider for document translation [README.md:84](). In the codebase, it provides assets such as tiro and noto fonts via `babeldoc.assets.assets` [pdf2zh/high_level.py:32]().

### DocLayout-YOLO
The layout analysis engine used to identify different regions of a PDF page (text, tables, figures, formulas). It uses a YOLO-based ONNX model to predict bounding boxes and classifications [pdf2zh/high_level.py:134-159]().

### OnnxModel
A wrapper class located in `pdf2zh.doclayout` that manages the loading and inference of the DocLayout-YOLO model. It supports different backends like CPU, CUDA, and DirectML [pdf2zh/high_level.py:28]().

### TranslateConverter
The central logic class that inherits from `PDFConverterEx`. It orchestrates the translation process by identifying text blocks, managing formula placeholders, and calling the designated `BaseTranslator` [pdf2zh/converter.py:132-148]().

### PDFConverterEx
An extension of the `pdfminer.six` `PDFConverter`. It overrides methods like `begin_page`, `end_page`, and `render_char` to capture precise character positioning (`cid`, `font`) and layout information during the parsing phase [pdf2zh/converter.py:49-116]().

### PDFPageInterpreterEx
A customized interpreter that works with `TranslateConverter` to process PDF pages. It is responsible for executing the rendering commands and building the `obj_patch` used for document reconstruction [pdf2zh/high_level.py:112-165]().

### BaseTranslator
An abstract base class for all translation service implementations (e.g., Google, OpenAI, Ollama). It handles caching logic via `TranslationCache` and provides the `translate()` method which subclasses implement via `do_translate()` [pdf2zh/translator.py:39-102]().

## Kernel System

The Kernel system provides a unified interface for different translation execution strategies.

### KernelRegistry
A thread-safe singleton that manages available translation kernels. It allows hot-pluggable switching between kernels like `fast` (Legacy) and `precise` (v2.0) [pdf2zh/kernel/registry.py:12-30]().

### KernelProtocol
A `typing.Protocol` defining the required interface for any kernel implementation, including `translate()` and `translate_async()` methods [pdf2zh/kernel/protocol.py:42-66]().

### TranslateRequest & TranslateResult
Data structures used to bridge CLI/API arguments to the kernels. `TranslateRequest` contains all configuration (service, lang, vfont, etc.), while `TranslateResult` holds the resulting PDF bytes or paths [pdf2zh/kernel/protocol.py:11-40]().

### LegacyKernel (fast)
The original translation pipeline using `pdfminer.six` and `PyMuPDF`. It is optimized for speed and is the default kernel [pdf2zh/kernel/registry.py:29]().

### PreciseKernel (precise)
The v2.0 translation kernel that uses an isolated environment for higher fidelity document reconstruction [README.md:65]().

## Translation & Layout Jargon

### vflag
A heuristic function within `TranslateConverter` used to detect if a specific font or character belongs to a mathematical formula. It matches against font name patterns like `(CM[^R]|MS.M|MT|Math)` or specific Unicode categories [pdf2zh/converter.py:191-210]().

### sstk / pstk
Internal stacks used during layout parsing:
*   **sstk (String Stack):** Stores the text content of the current paragraph [pdf2zh/converter.py:172]().
*   **pstk (Paragraph Stack):** Stores `Paragraph` objects containing metadata like coordinates and font size [pdf2zh/converter.py:173]().

### var / varl / varf
Stacks used for formula preservation:
*   **var:** Stores `LTChar` objects representing formula symbols [pdf2zh/converter.py:180]().
*   **varl:** Stores `LTLine` objects for formula-related lines (e.g., fraction bars) [pdf2zh/converter.py:181]().
*   **varf:** Stores vertical offsets for formula alignment [pdf2zh/converter.py:182]().

### Formula Placeholders
Temporary strings (e.g., `{v1}`, `{v2}`) inserted into text sent to LLMs to protect mathematical notation. The `BaseTranslator` generates these using `get_formular_placeholder()` [pdf2zh/translator.py:160-164]().

### Mono vs. Dual PDF
*   **Mono PDF:** A translated PDF containing only the target language.
*   **Dual PDF:** A bilingual PDF where the original and translated text are presented together (often side-by-side or interlined) [pdf2zh/kernel/protocol.py:36-37]().

### XREF Patching
A technique where the system creates new PDF cross-reference (XREF) entries to store translated content streams without destroying the original document structure [pdf2zh/high_level.py:160-164]().

### LANG_LINEHEIGHT_MAP
A configuration mapping (internal to reconstruction logic) that adjusts line spacing based on the target language's typographic requirements.

## Infrastructure & Configuration

### TranslationCache
A persistence layer using SQLite and the `peewee` ORM. It stores original text, translation, and "impact parameters" (model, language) to avoid redundant API calls [pdf2zh/cache.py:31-91]().

### ConfigManager
A singleton class that manages the `config.json` file located at `~/.config/PDFMathTranslate/config.json`. It handles environment variable overrides and service-specific API keys [pdf2zh/config.py:8-32]().

### WAL Mode
The `journal_mode` used for the SQLite cache (`Write-Ahead Logging`). It improves concurrency by allowing multiple readers and one writer simultaneously [pdf2zh/cache.py:103]().

### vfont / vchar
Regex patterns provided by the user to manually include/exclude specific fonts or characters from the formula detection logic [pdf2zh/converter.py:150-151]().

### CoT Removal
Logic specifically for LLMs (like DeepSeek or Ollama) to strip "Chain of Thought" content (text between `<think>` tags) from the final translation result [test/test_translator.py:185-192]().

### MCP & Celery
*   **MCP:** Model Context Protocol server implementation for integration with AI agents like Claude Desktop.
*   **Celery:** A task queue used by the HTTP API for asynchronous processing of large PDF files.

---

## Architecture Diagrams

### Translation Data Flow
This diagram maps the natural language process of "Translating a PDF" to the internal code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
    PDF["Input PDF Document"]
    UserReq["Translation Request"]
    Result["Translated PDF"]
    end

    subgraph "Code Entity Space"
    TR["TranslateRequest"]
    KC["KernelRegistry"]
    TC["TranslateConverter"]
    BT["BaseTranslator"]
    Cache["TranslationCache (SQLite)"]
    ONNX["OnnxModel (Layout)"]
    
    UserReq --> TR
    TR --> KC
    KC --> TC
    TC --> ONNX
    TC --> BT
    BT --> Cache
    TC --> Result
    end

    style PDF stroke-dasharray: 5 5
    style Result stroke-dasharray: 5 5
```
**Sources:** [pdf2zh/kernel/protocol.py:11-40](), [pdf2zh/kernel/registry.py:12-30](), [pdf2zh/converter.py:132-148](), [pdf2zh/translator.py:39-60]()

### Parser Internal State
This diagram shows how `TranslateConverter` manages internal stacks to differentiate between text and formulas.

```mermaid
graph LR
    subgraph "Parsing Logic (TranslateConverter)"
    RC["render_char()"]
    VF["vflag()"]
    
    subgraph "Text Stacks"
    SSTK["sstk (Strings)"]
    PSTK["pstk (Paragraphs)"]
    end
    
    subgraph "Formula Stacks"
    VAR["var (Symbols)"]
    VARL["varl (Lines)"]
    end
    
    RC --> VF
    VF -- "is_formula=False" --> SSTK
    VF -- "is_formula=False" --> PSTK
    VF -- "is_formula=True" --> VAR
    VF -- "is_formula=True" --> VARL
    end
```
**Sources:** [pdf2zh/converter.py:82-116](), [pdf2zh/converter.py:172-183](), [pdf2zh/converter.py:191-210]()