<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/_static/langextract_concept.gif](docs/_static/langextract_concept.gif)
- [docs/_static/langextract_concept.html](docs/_static/langextract_concept.html)
- [docs/_static/langextract_concept_still.png](docs/_static/langextract_concept_still.png)
- [langextract/__init__.py](langextract/__init__.py)
- [langextract/inference.py](langextract/inference.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level introduction to LangExtract: its purpose, key features, core concepts, and architectural components. As a parent page, it introduces high-level concepts and links to detailed child pages and subsequent sections. For package organization and architectural contracts, see [Package Layout and Import Contracts](#1.1). For the public namespace and lazy loading behavior, see [Public Package Surface](#1.2). For detailed API documentation, see [lx.extract()]().

Sources: [README.md:33-35](), [pyproject.toml:20-48]()

## Purpose and Scope

LangExtract is a Python library that uses large language models (LLMs) to extract structured information from unstructured text documents. The library processes text inputs based on user-defined instructions and few-shot examples, producing structured `Extraction` objects with precise source location mapping (character intervals) for traceability.

Sources: [README.md:33-35](), [pyproject.toml:20-48]()

## What is LangExtract?

LangExtract transforms unstructured text into structured data by:

1. Accepting a `prompt_description` (task instructions) and `examples` (few-shot demonstrations).
2. Processing input text through configurable LLM providers.
3. Parsing model outputs into `Extraction` objects.
4. Aligning extractions back to source text positions using tokenization.
5. Returning `AnnotatedDocument` objects containing all extractions with source grounding.

The primary entry point is `lx.extract()`, which orchestrates the entire extraction pipeline from text input to structured output [langextract/__init__.py:53-55]().

Sources: [README.md:33-136](), [pyproject.toml:21-23](), [langextract/__init__.py:21-60]()

## Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Source Grounding** | Token-based alignment via `WordAligner` | Maps every `Extraction` to exact `CharInterval` in source text |
| **Structured Outputs** | Schema constraints via `BaseSchema`, `FormatHandler` | Enforces consistent output format based on examples |
| **Long Document Processing** | Multi-pass extraction, chunking, parallel inference | Handles documents exceeding model context windows |
| **Interactive Visualization** | HTML generation via `lx.visualize()` | Creates self-contained HTML with highlighted entities |
| **Flexible Provider System** | Plugin architecture with entry points | Supports Gemini, OpenAI, Ollama, and custom providers |
| **Domain Adaptation** | Few-shot learning via `ExampleData` | Adapts to any domain without model fine-tuning |
| **Batch Processing** | Parallel workers, Vertex AI batch mode | Scales to large document collections |

Sources: [README.md:37-46](), [pyproject.toml:30-48](), [pyproject.toml:94-97]()

## System Overview

The following diagram maps high-level system components in Natural Language Space to their concrete code entities in Code Entity Space:

Title: Component Interaction Overview
```mermaid
graph TB
    USER["User Code"] --> EXTRACT["lx.extract()<br/>langextract.extraction"]
    
    EXTRACT --> VALIDATE["validate_prompt_alignment()<br/>langextract.prompt_validation"]
    EXTRACT --> CREATE_MODEL["create_model()<br/>langextract.providers.factory"]
    EXTRACT --> PROMPT_TEMPLATE["PromptTemplateStructured<br/>langextract.prompting"]
    
    PROMPT_TEMPLATE --> FORMAT_HANDLER["FormatHandler<br/>langextract.core.format_handler"]
    
    CREATE_MODEL --> REGISTRY["registry.resolve()<br/>langextract.providers.router"]
    REGISTRY --> PROVIDER["BaseLanguageModel<br/>langextract.core.base_model"]
    
    PROVIDER --> GEMINI["GeminiLanguageModel<br/>langextract.providers.gemini"]
    PROVIDER --> OPENAI["OpenAILanguageModel<br/>langextract.providers.openai"]
    PROVIDER --> OLLAMA["OllamaLanguageModel<br/>langextract.providers.ollama"]
    
    VALIDATE --> ANNOTATOR["Annotator<br/>langextract.annotation"]
    PROVIDER --> ANNOTATOR
    PROMPT_TEMPLATE --> ANNOTATOR
    
    ANNOTATOR --> CHUNKING["chunk_document()<br/>langextract.chunking"]
    ANNOTATOR --> INFERENCE["batch_infer()<br/>langextract.inference"]
    
    INFERENCE --> PROVIDER
    INFERENCE --> RESOLVER["Resolver<br/>langextract.resolver"]
    
    RESOLVER --> WORD_ALIGNER["WordAligner<br/>langextract.resolver"]
    RESOLVER --> TOKENIZER["Tokenizer<br/>langextract.core.tokenizer"]
    
    RESOLVER --> EXTRACTION["Extraction<br/>langextract.data"]
    EXTRACTION --> ANNOTATED_DOC["AnnotatedDocument<br/>langextract.data"]
    
    ANNOTATED_DOC --> USER
    ANNOTATED_DOC --> SAVE["save_annotated_documents()<br/>langextract.io"]
    ANNOTATED_DOC --> VISUALIZE["lx.visualize()<br/>langextract.visualization"]
```

Sources: [README.md:47-156](), [pyproject.toml:81-87](), [langextract/__init__.py:21-60]()

## Core Concepts and Terminology

### Extraction Data Model

The extraction process operates on core data structures defined across the package:

Title: Data Entity Relationships
```mermaid
classDiagram
    class Extraction {
        +extraction_class: str
        +extraction_text: str
        +attributes: dict
        +char_interval: CharInterval
        +token_interval: TokenInterval
        +alignment_status: AlignmentStatus
    }
    
    class CharInterval {
        +start: int
        +end: int
    }
    
    class TokenInterval {
        +start: int
        +end: int
    }
    
    class AnnotatedDocument {
        +document: Document
        +extractions: list[Extraction]
        +document_id: str
        +metadata: dict
    }
    
    class Document {
        +text: str
        +metadata: dict
    }
    
    class ExampleData {
        +text: str
        +extractions: list[Extraction]
    }
    
    AnnotatedDocument --> Document
    AnnotatedDocument --> Extraction
    Extraction --> CharInterval
    Extraction --> TokenInterval
    ExampleData --> Extraction
```

**Key Terms:**

- **`Extraction`**: Structured entity with `extraction_class`, `extraction_text`, and optional `attributes` dictionary. Contains `char_interval` for source location.
- **`AnnotatedDocument`**: Container for a `Document` and its associated `extractions` list.
- **`ExampleData`**: Few-shot example containing sample `text` and expected `extractions` used to guide model behavior [README.md:68-89]().
- **`CharInterval`/`TokenInterval`**: Defines start and end positions in source text (character-based or token-based).
- **`AlignmentStatus`**: Enumeration indicating alignment quality (`EXACT`, `FUZZY`, `UNALIGNED`).

Sources: [README.md:66-92](), [langextract/__init__.py:36-36]()

### Provider System Architecture

LangExtract uses a plugin-based provider system that decouples model implementations from the extraction pipeline:

Title: Provider Registry and Resolution
```mermaid
graph LR
    subgraph "Provider Discovery"
        BUILTIN["BUILTIN_PROVIDERS<br/>langextract.providers.builtin_registry"] --> REGISTRY["ProviderRegistry<br/>langextract.providers.router"]
        ENTRY_POINTS["Entry Points<br/>pyproject.toml<br/>langextract.providers"] --> REGISTRY
    end
    
    subgraph "Resolution"
        REGISTRY --> RESOLVE["resolve(model_id)<br/>Pattern matching"]
        REGISTRY --> RESOLVE_PROVIDER["resolve_provider(name)<br/>Direct lookup"]
        RESOLVE --> CACHE["LRU Cache<br/>maxsize=128"]
        RESOLVE_PROVIDER --> CACHE
    end
    
    subgraph "Instantiation"
        CACHE --> FACTORY["create_model()<br/>langextract.providers.factory"]
        FACTORY --> MODEL_CONFIG["ModelConfig<br/>model_id, api_key<br/>provider_kwargs"]
        MODEL_CONFIG --> INSTANCE["BaseLanguageModel<br/>instance"]
    end
```

**Pattern-Based Resolution:** The registry matches `model_id` strings against regex patterns with configurable priority values. Higher priority providers win when multiple patterns match.

Sources: [pyproject.toml:94-97](), [langextract/__init__.py:76-76]()

## Package Layout and Public Surface Summary

LangExtract is organized into modular packages (`langextract.core`, `langextract.providers`, `langextract._compat`) with strict architectural boundaries managed by `import-linter` [pyproject.toml:137-162](). 

- For detailed package organization, packaging metadata (`pyproject.toml`), and architectural contracts, see [Package Layout and Import Contracts](#1.1).
- For details on what the top-level `lx` namespace exposes via `__init__.py`, lazy imports, and contract checks, see [Public Package Surface](#1.2).

Sources: [pyproject.toml:80-87](), [langextract/__init__.py:21-102]()

## Wiki Structure

The LangExtract wiki is organized into the following main sections:
- **1. Overview**: High-level introduction and structural navigation (this page).
- **2. Getting Started**: Installation, API key setup, and first extraction walkthrough.
- **3. Core Architecture**: Detailed design of pipelines, providers, data structures, and alignment logic.
- **4. Provider Guide**: Built-in providers, custom plugins, configuration, and batch inference APIs.
- **5. API Reference**: Public interfaces, classes, configuration objects, and I/O helpers.
- **6. Examples and Use Cases**: Long documents, local LLMs via Ollama, domain-specific extractions.
- **7. Development Guide**: Testing, CI/CD workflows, code quality standards, and releases.
- **8. Benchmarking**: Performance and quality benchmarking harnesses.
- **9. Glossary**: Definitions of domain concepts and codebase terminology.

Sources: [README.md:1-46](), [pyproject.toml:1-162]()

---

