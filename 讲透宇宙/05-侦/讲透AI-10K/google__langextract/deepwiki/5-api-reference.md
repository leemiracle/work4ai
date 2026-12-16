<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [langextract/__init__.py](langextract/__init__.py)
- [langextract/extraction.py](langextract/extraction.py)
- [langextract/inference.py](langextract/inference.py)
- [langextract/resolver.py](langextract/resolver.py)

</details>



This page provides comprehensive documentation for all public interfaces, classes, and functions in LangExtract. It serves as the primary reference for developers integrating LangExtract into their applications.

**Scope**: This document covers the public API surface accessible through the `langextract` package (commonly imported as `lx`). Implementation details and internal modules are documented in [Core Architecture](#3).

**Organization**: Detailed API documentation is organized into subsections:
- [lx.extract()](#5.1) — Complete reference for the main extraction function
- [Data Structures API](#5.2) — Core data types (Extraction, AnnotatedDocument, etc.)
- [Configuration Objects](#5.3) — ModelConfig, AlignmentPolicy, and settings
- [I/O Operations](#5.4) — File operations and URL handling
- [Visualization and Progress](#5.5) — HTML visualization generation and progress reporting
- [Tokenizer API](#5.6) — Tokenization interfaces and implementations

## Public API Organization

The LangExtract public API is organized into logical modules that can be accessed through the main package namespace. The library uses lazy loading via `__getattr__` to provide ergonomics while keeping the initial import footprint small [langextract/__init__.py:63-98]().

```mermaid
graph TB
    subgraph "Public API Namespace: import langextract as lx"
        EXTRACT["lx.extract()<br/>[extraction.py:45]"]
        DATA_NS["lx.data.*<br/>[core/data.py]"]
        TOKENIZER_NS["lx.tokenizer.*<br/>[core/tokenizer.py]"]
        VIZ["lx.visualize()<br/>[visualization.py]"]
        FACTORY_NS["lx.factory.*<br/>[factory.py]"]
        IO_NS["lx.io.*<br/>[io.py]"]
    end
    
    subgraph "Data Structures Module"
        EXTRACTION["Extraction<br/>[core/data.py:64]"]
        ANNOTATED_DOC["AnnotatedDocument<br/>[core/data.py:206]"]
        DOCUMENT["Document<br/>[core/data.py:130]"]
        EXAMPLE_DATA["ExampleData<br/>[core/data.py:230]"]
        CHAR_INTERVAL["CharInterval<br/>[core/data.py:51]"]
        ALIGNMENT_STATUS["AlignmentStatus<br/>[core/data.py:43]"]
        FORMAT_TYPE["FormatType<br/>[core/types.py]"]
    end
    
    subgraph "Tokenizer Module"
        TOKENIZER_IFACE["Tokenizer<br/>[core/tokenizer.py]"]
        REGEX_TOKENIZER["RegexTokenizer<br/>[core/tokenizer.py]"]
        UNICODE_TOKENIZER["UnicodeTokenizer<br/>[core/tokenizer.py]"]
        TOKEN_INTERVAL["TokenInterval<br/>[core/tokenizer.py]"]
    end
    
    subgraph "Configuration Module"
        MODEL_CONFIG["ModelConfig<br/>[factory.py]"]
    end
    
    EXTRACT --> DATA_NS
    DATA_NS --> EXTRACTION
    DATA_NS --> ANNOTATED_DOC
    DATA_NS --> DOCUMENT
    DATA_NS --> EXAMPLE_DATA
    
    TOKENIZER_NS --> TOKENIZER_IFACE
    TOKENIZER_NS --> REGEX_TOKENIZER
    
    FACTORY_NS --> MODEL_CONFIG
    
    VIZ --> ANNOTATED_DOC
```

**Sources**: [langextract/__init__.py:30-48](), [langextract/extraction.py:45-75](), [langextract/core/data.py:43-244](), [langextract/resolver.py:42-43]()

## Import Patterns

LangExtract provides a clean public API through namespace organization and compatibility shims:

| Import Pattern | Purpose | Code Location |
|----------------|---------|---------------|
| `import langextract as lx` | Main package import | [langextract/__init__.py:15-48]() |
| `lx.extract()` | Main extraction function | [langextract/extraction.py:45-75]() |
| `lx.data.Extraction` | Data structure access | [langextract/core/data.py:64-128]() |
| `lx.data.ExampleData` | Example data structure | [langextract/core/data.py:230-244]() |
| `lx.tokenizer.Tokenizer` | Tokenizer base class | [langextract/core/tokenizer.py]() |
| `lx.factory.create_model` | Model instantiation | [langextract/factory.py]() |
| `lx.visualize()` | HTML visualization | [langextract/visualization.py]() |

**Compatibility Layer**: The library includes backward compatibility for refactored modules. For example, `langextract.inference` forwards to `langextract.core.base_model` via a compatibility shim [langextract/inference.py:15-32](), and `langextract.exceptions` is exposed lazily through the main package [langextract/__init__.py:70]().

**Sources**: [langextract/inference.py:15-32](), [langextract/__init__.py:64-84](), [langextract/extraction.py:24-36]()

## API Components Mapping

This diagram illustrates how user-facing API parameters in `lx.extract()` bridge to the internal "Code Entity Space":

```mermaid
graph LR
    subgraph "Natural Language Space (API Params)"
        CALL["lx.extract()<br/>model_id<br/>examples<br/>resolver_params<br/>format_type"]
    end
    
    subgraph "Code Entity Space (System Components)"
        FACTORY["factory.create_model()<br/>[extraction.py:25]"]
        PROMPT["PromptTemplateStructured<br/>[extraction.py:28]"]
        RESOLVER["resolver.Resolver<br/>[extraction.py:29]"]
        FORMAT["fh.FormatHandler<br/>[extraction.py:33]"]
        ANNOTATOR["annotation.Annotator<br/>[extraction.py:24]"]
    end
    
    subgraph "Data Entities"
        DOC["data.Document<br/>[core/data.py:130]"]
        ANNOTATED["data.AnnotatedDocument<br/>[core/data.py:206]"]
        EXTRACT_OBJ["data.Extraction<br/>[core/data.py:64]"]
    end
    
    CALL --> FACTORY
    CALL --> PROMPT
    CALL --> RESOLVER
    CALL --> FORMAT
    
    FACTORY --> ANNOTATOR
    PROMPT --> ANNOTATOR
    FORMAT --> ANNOTATOR
    
    ANNOTATOR --> DOC
    DOC --> ANNOTATED
    ANNOTATED --> EXTRACT_OBJ
```

**Sources**: [langextract/extraction.py:24-36](), [langextract/core/data.py:64-220]()

## Parameter Categories

The `lx.extract()` function accepts parameters organized into logical categories [langextract/extraction.py:45-75]():

| Category | Parameters | Description |
|----------|------------|-------------|
| **Input** | `text_or_documents`, `fetch_urls` | Source text or document collection |
| **Prompt Configuration** | `prompt_description`, `examples`, `additional_context` | Extraction instructions and examples |
| **Model Selection** | `model_id`, `api_key`, `model`, `config`, `language_model_type`* | Model and provider configuration |
| **Output Format** | `format_type`, `fence_output`, `use_schema_constraints`, `output_schema` | JSON/YAML format and schema control |
| **Processing** | `max_char_buffer`, `batch_length`, `max_workers`, `extraction_passes` | Performance and chunking settings |
| **Inference** | `temperature`, `language_model_params`, `model_url` | Model generation parameters |
| **Alignment** | `resolver_params`, `tokenizer` | Output parsing and text alignment |
| **Validation** | `prompt_validation_level`, `prompt_validation_strict` | Pre-flight validation controls |

*Note: `language_model_type` is deprecated and will be removed in v2.0.0 [langextract/extraction.py:104-107]().

**Sources**: [langextract/extraction.py:83-146]()

## Parameter Flow and Resolution

This diagram shows how configuration parameters flow through the API and get resolved into component settings:

```mermaid
graph TB
    subgraph "User Parameters"
        API_KEY["api_key"]
        MODEL_ID["model_id"]
        RES_PARAMS["resolver_params"]
        LM_PARAMS["language_model_params"]
    end
    
    subgraph "Logic [extraction.py]"
        RESOLVE_LM["factory.ModelConfig creation<br/>[extraction.py:49-67]"]
        RESOLVE_RES["Resolver configuration<br/>[extraction.py:130-145]"]
    end
    
    subgraph "Core Entities"
        LM_OBJ["BaseLanguageModel<br/>[core/base_model.py]"]
        RES_OBJ["Resolver<br/>[resolver.py]"]
        FH_OBJ["FormatHandler<br/>[core/format_handler.py]"]
    end
    
    API_KEY --> RESOLVE_LM
    MODEL_ID --> RESOLVE_LM
    LM_PARAMS --> RESOLVE_LM
    
    RES_PARAMS --> RESOLVE_RES
    
    RESOLVE_LM --> LM_OBJ
    RESOLVE_RES --> RES_OBJ
    RESOLVE_RES --> FH_OBJ
```

**Sources**: [langextract/extraction.py:45-146](), [langextract/resolver.py:88-115](), [langextract/core/base_model.py:15-32]()

## Resolver Parameters Structure

The `resolver_params` dictionary overrides default parsing and alignment settings [langextract/extraction.py:130-145]():

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `extraction_index_suffix` | `str` | `None` | Suffix for extraction ordering keys [langextract/resolver.py:75]() |
| `suppress_parse_errors` | `bool` | `True` | Prevents one malformed chunk from failing the document |
| `enable_fuzzy_alignment` | `bool` | `True` | Enables fuzzy matching for source grounding |
| `fuzzy_alignment_threshold`| `float`| `0.75` | Minimum similarity for a fuzzy match [langextract/resolver.py:57]() |
| `fuzzy_alignment_algorithm`| `str` | `"lcs"` | Algorithm for alignment ("legacy" is deprecated) [langextract/resolver.py:61]() |
| `exact_alignment_algorithm`| `str` | `"dp"` | Algorithm for exact matches [langextract/resolver.py:68]() |

**Sources**: [langextract/extraction.py:130-145](), [langextract/resolver.py:57-85]()

## Return Types

The `lx.extract()` function returns different types based on the input provided:

- **Single String**: If `text_or_documents` is a string, returns a single `data.AnnotatedDocument` [langextract/extraction.py:75]().
- **Batch Input**: If `text_or_documents` is an iterable of `data.Document`, returns a `list[data.AnnotatedDocument]` [langextract/extraction.py:75]().

**Sources**: [langextract/extraction.py:45-75]()

## Detailed API Sections

For complete documentation of specific API components, see the following pages:

- **[lx.extract()](#5.1)** — Complete parameter reference, usage patterns, and error conditions.
- **[Data Structures API](#5.2)** — Documentation for `Extraction`, `AnnotatedDocument`, `Document`, and core enums.
- **[Configuration Objects](#5.3)** — Details on `ModelConfig`, `AlignmentPolicy`, and provider settings.
- **[I/O Operations](#5.4)** — Utilities for saving/loading documents and URL handling.
- **[Visualization and Progress](#5.5)** — Generating interactive HTML with `lx.visualize()`, and progress reporting.
- **[Tokenizer API](#5.6)** — Reference for the tokenization system and custom implementations.

---

