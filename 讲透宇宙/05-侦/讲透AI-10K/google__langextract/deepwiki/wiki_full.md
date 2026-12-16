# Page: Overview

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

# Page: Package Layout and Import Contracts

# Package Layout and Import Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [langextract/_compat/README.md](langextract/_compat/README.md)
- [langextract/_compat/__init__.py](langextract/_compat/__init__.py)
- [langextract/_compat/exceptions.py](langextract/_compat/exceptions.py)
- [langextract/_compat/inference.py](langextract/_compat/inference.py)
- [langextract/_compat/registry.py](langextract/_compat/registry.py)
- [langextract/_compat/schema.py](langextract/_compat/schema.py)
- [langextract/core/__init__.py](langextract/core/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents the physical organization of the LangExtract codebase, including directory layout, package structure, module organization, and architectural contracts enforced by `import-linter`. This guide is intended for developers contributing to LangExtract or extending it with custom providers.

For conceptual architecture and data flow, see [Core Architecture](#3). For information about testing infrastructure, see [CI/CD Workflows](#7.2). For details on code quality enforcement, see [Code Quality Standards](#7.3).

Sources: [pyproject.toml:80-162](), [langextract/core/__init__.py:15-32]()

---

## Repository Layout

The LangExtract repository follows a standard Python package structure with clear separation between source code, tests, examples, and infrastructure:

```mermaid
graph TB
    ROOT["langextract/ (repository root)"]
    
    SRC["langextract/ (source package)"]
    TESTS["tests/"]
    EXAMPLES["examples/"]
    BENCH["benchmarks/"]
    INFRA["Infrastructure Files"]
    
    ROOT --> SRC
    ROOT --> TESTS
    ROOT --> EXAMPLES
    ROOT --> BENCH
    ROOT --> INFRA
    
    SRC --> CORE["core/"]
    SRC --> PROVIDERS["providers/"]
    SRC --> COMPAT["_compat/"]
    SRC --> TOPMODULES["Top-level modules"]
    
    PROVIDERS --> SCHEMAS["schemas/"]
    PROVIDERS --> BUILTIN["gemini.py, openai.py, ollama.py"]
    PROVIDERS --> PROVIDERINIT["__init__.py (plugin loader)"]
    
    CORE --> COREMODULES["data.py, tokenizer.py, schema.py, exceptions.py"]
    
    COMPAT --> COMPATMODULES["Module forwarding"]
    
    TOPMODULES --> EXTRACTION["extraction.py"]
    TOPMODULES --> PROMPTING["prompting.py"]
    TOPMODULES --> IO["io.py"]
    TOPMODULES --> VIZ["visualize.py"]
    TOPMODULES --> TOKENIZER["tokenizer.py"]
    TOPMODULES --> INIT["__init__.py (public API)"]
    
    INFRA --> PYPROJECT["pyproject.toml"]
    INFRA --> GITHUB[".github/workflows/"]
    INFRA --> TOXINI["tox.ini"]
    
    TESTS --> UNITTESTS["Unit tests (*_test.py)"]
    TESTS --> INTEGRATION["Integration tests"]
    TESTS --> LIVETESTS["Live API tests"]
    
    EXAMPLES --> QUICKSTART["quickstart.py"]
    EXAMPLES --> CUSTOMPROVIDER["custom_provider_plugin/"]
    EXAMPLES --> JAPANESE["japanese_extraction.py"]
    
    BENCH --> TOKENIZATION["tokenization_benchmark.py"]
    BENCH --> EXTRACTION_BENCH["extraction_benchmark.py"]
```

Sources: [pyproject.toml:80-106](), [langextract/core/__init__.py:24-32]()

---

## Package Organization

LangExtract is organized into multiple Python packages with clear responsibilities and enforced boundaries. The following table summarizes each package's purpose:

| Package | Path | Purpose | Key Modules |
|---------|------|---------|-------------|
| **Root Package** | `langextract/` | Public API and orchestration | `extraction.py`, `prompting.py`, `io.py`, `visualize.py`, `tokenizer.py` |
| **Core** | `langextract/core/` | Data structures and low-level operations | `data.py`, `tokenizer.py`, `schema.py`, `exceptions.py`, `base_model.py` |
| **Providers** | `langextract/providers/` | LLM provider implementations and plugin system | `gemini.py`, `openai.py`, `ollama.py` |
| **Provider Schemas** | `langextract/providers/schemas/` | Schema definitions for structured output | Provider-specific schema classes |
| **Compatibility** | `langextract/_compat/` | Backward compatibility and module forwarding | Module aliases for deprecated imports |

Sources: [pyproject.toml:80-87](), [langextract/core/__init__.py:24-32]()

---

## Detailed Package Structure

### Root Package: `langextract/`

The root package exposes the public API through `__init__.py` and contains high-level orchestration modules:

```mermaid
graph LR
    INIT["__init__.py<br/>(Public API)"]
    
    EXTRACTION["extraction.py<br/>lx.extract()"]
    PROMPTING["prompting.py<br/>PromptGenerator"]
    IO["io.py<br/>load_dataset()"]
    VIZ["visualize.py<br/>lx.visualize()"]
    TOKENIZER["tokenizer.py<br/>RegexTokenizer"]
    
    INIT --> EXTRACTION
    INIT --> IO
    INIT --> VIZ
    
    EXTRACTION --> PROMPTING
    EXTRACTION --> TOKENIZER
```

Key modules:
- **`extraction.py`**: Implements `lx.extract()`, the main entry point.
- **`prompting.py`**: Contains prompt generation logic.
- **`io.py`**: Functions for loading datasets and saving annotated documents.
- **`visualize.py`**: Generates HTML visualizations via `lx.visualize()`.
- **`tokenizer.py`**: Tokenization infrastructure.

Sources: [pyproject.toml:81-87]()

---

### Core Package: `langextract/core/`

The core package contains fundamental data structures and low-level operations. It is designed for fine-grained dependency management where each module can be imported independently.

```mermaid
graph TB
    DATA["data.py<br/>Document, AnnotatedDocument<br/>Extraction, ExampleData"]
    TOKENIZER_CORE["tokenizer.py<br/>Base Tokenizer types"]
    SCHEMA["schema.py<br/>Base Schema types"]
    EXCEPTIONS["exceptions.py<br/>Custom error types"]
    BASE_MODEL["base_model.py<br/>Pydantic base configs"]
    
    DATA --> BASE_MODEL
    SCHEMA --> BASE_MODEL
```

Key modules:
- **`data.py`**: Core data structures (`Document`, `AnnotatedDocument`, `Extraction`, `ExampleData`).
- **`tokenizer.py`**: Foundational tokenizer abstractions.
- **`schema.py`**: Base classes for LLM output schemas.
- **`exceptions.py`**: Library-specific exception classes.
- **`base_model.py`**: Foundational base models for Pydantic integration.

**Architectural Constraint:** The core package **must not import** from `langextract.providers`, `langextract.annotation`, `langextract.chunking`, `langextract.prompting`, or `langextract.resolver` (enforced by import-linter).

Sources: [langextract/core/__init__.py:15-32](), [pyproject.toml:146-162]()

---

### Providers Package: `langextract/providers/`

The provider package implements the plugin architecture for LLM backends:

```mermaid
graph TB
    GEMINI["gemini.py<br/>GeminiLanguageModel"]
    OPENAI["openai.py<br/>OpenAILanguageModel"]
    OLLAMA["ollama.py<br/>OllamaLanguageModel"]
    
    SCHEMAS["schemas/<br/>Provider-specific schemas"]
    
    GEMINI --> SCHEMAS
    OPENAI --> SCHEMAS
```

Key modules:
- **`gemini.py`**, **`openai.py`**, **`ollama.py`**: Built-in provider implementations registered via entry points.
- **`schemas/`**: Provider-specific schema definitions (e.g., Gemini-specific JSON schemas).

**Architectural Constraint:** The providers package **must not import** from `langextract.inference` (enforced by import-linter).

Sources: [pyproject.toml:85-86](), [pyproject.toml:94-98](), [pyproject.toml:140-145]()

---

## Architectural Constraints

LangExtract enforces architectural boundaries using `import-linter`, which validates import relationships during CI/CD. The following constraints prevent circular dependencies and maintain clear separation of concerns:

```mermaid
graph TB
    PROVIDERS["langextract.providers"]
    CORE["langextract.core"]
    INFERENCE["langextract.inference"]
    HIGH["High-level Modules<br/>(annotation, prompting, etc.)"]
    
    PROVIDERS -.->|"❌ FORBIDDEN"| INFERENCE
    CORE -.->|"❌ FORBIDDEN"| PROVIDERS
    CORE -.->|"❌ FORBIDDEN"| HIGH
```

### Import-Linter Contracts

The three enforced contracts are:

| Contract Name | Source Module | Forbidden Modules | Rationale |
|---------------|---------------|-------------------|-----------|
| **Providers must not import inference** | `langextract.providers` | `langextract.inference` | Prevents circular dependencies in the provider system. |
| **Core must not import providers** | `langextract.core` | `langextract.providers` | Ensures core data structures remain provider-agnostic. |
| **Core must not import high-level modules** | `langextract.core` | `langextract.annotation`, `langextract.chunking`, `langextract.prompting`, `langextract.resolver` | Maintains layered architecture where core is the foundation. |

Sources: [pyproject.toml:136-162]()

---

## Entry Points and Plugin Discovery

LangExtract uses Python's entry point system for provider discovery. Built-in providers are registered in `pyproject.toml`, allowing the library to load them dynamically:

```mermaid
graph TB
    PYPROJECT["pyproject.toml<br/>[project.entry-points]"]
    
    BUILTIN_GEMINI["gemini = langextract.providers.gemini:GeminiLanguageModel"]
    BUILTIN_OPENAI["openai = langextract.providers.openai:OpenAILanguageModel"]
    BUILTIN_OLLAMA["ollama = langextract.providers.ollama:OllamaLanguageModel"]
    
    PYPROJECT --> BUILTIN_GEMINI
    PYPROJECT --> BUILTIN_OPENAI
    PYPROJECT --> BUILTIN_OLLAMA
```

The entry point group is `langextract.providers`. Each entry maps a provider name to a class path:

```toml
[project.entry-points."langextract.providers"]
gemini = "langextract.providers.gemini:GeminiLanguageModel"
ollama = "langextract.providers.ollama:OllamaLanguageModel"
openai = "langextract.providers.openai:OpenAILanguageModel"
```

Sources: [pyproject.toml:93-98]()

---

## Configuration and Tooling

The repository includes several configuration files that define build, test, and quality standards:

### `pyproject.toml`

Central configuration file defining:
- **Package Metadata**: Version 1.7.0, Apache-2.0 license ([pyproject.toml:20-26]()).
- **Dependencies**: Includes `pydantic`, `google-genai`, `regex`, and `ml-collections` ([pyproject.toml:30-48]()).
- **Optional Dependencies**: `openai`, `dev`, `test`, and `notebook` groups ([pyproject.toml:58-78]()).
- **Code Style**: 
    - `pyink`: 80-character line length, 2-space indentation ([pyproject.toml:122-127]()).
    - `isort`: Google profile, forced sort within sections ([pyproject.toml:129-136]()).
- **Testing**: `pytest` configuration with markers like `live_api`, `vertex_ai`, and `integration` ([pyproject.toml:108-120]()).

### Type Checking

LangExtract includes a `py.typed` marker file to indicate that the package supports type checking via PEP 561. Static analysis is performed using `pytype`.

Sources: [pyproject.toml:65](), [pyproject.toml:90-91]()

---

## Summary

The LangExtract project structure follows a modular, layered architecture with clear boundaries enforced by `import-linter`. The three main packages (`langextract`, `langextract.core`, and `langextract.providers`) each have distinct responsibilities, with the core package serving as a provider-agnostic foundation. The entry point system enables a plugin architecture where providers can be registered and discovered dynamically. Configuration is centralized in `pyproject.toml`, which defines not only package metadata but also strict code quality standards and architectural constraints.

Sources: [pyproject.toml:20-162](), [langextract/core/__init__.py:15-32]()

---

# Page: Public Package Surface

# Public Package Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [langextract/__init__.py](langextract/__init__.py)
- [langextract/inference.py](langextract/inference.py)
- [langextract/registry.py](langextract/registry.py)
- [tests/init_test.py](tests/init_test.py)

</details>



## Purpose and Scope

This page documents the public package surface of the `langextract` library as defined in `langextract/__init__.py` [langextract/__init__.py:1-102](). It covers the top-level `lx` namespace exports, the lazy loading mechanism implemented via PEP 562, deprecated compatibility aliases (such as `langextract.registry` and `langextract.inference`), and the contract tests validating the package initialization interface under `tests/init_test.py` [tests/init_test.py:1-205]().

Sources: [langextract/__init__.py:1-102](), [tests/init_test.py:1-205]()

---

## Top-Level Namespace and Core Functions

The top-level package exposes two core convenience functions directly: `extract()` and `visualize()`. All other submodules and components are loaded lazily upon attribute access to minimize import latency and circular dependency issues.

### Function Definitions
* `lx.extract(*args, **kwargs)`: Thin wrapper around `langextract.extraction.extract` [langextract/__init__.py:53-55](). It acts as the primary entry point for unstructured text parsing.
* `lx.visualize(*args, **kwargs)`: Thin wrapper around `langextract.visualization.visualize` [langextract/__init__.py:58-60](). It generates HTML visualizations for annotated documents.

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|  "User calls top-level extract() and visualize() API" |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                   Code Entity Space                   |
|  - langextract/__init__.py: extract()                 |
|  - langextract/__init__.py: visualize()               |
|  - langextract/extraction/__init__.py: extract_func() |
|  - langextract/ visualization.py: visualize()         |
+-------------------------------------------------------+
```

Sources: [langextract/__init__.py:53-60]()

---

## PEP 562 Lazy Module Loading

To maintain a clean public API without paying the performance penalty of eagerly importing heavy submodules (such as providers, tokenizers, or visualization engines), `langextract` leverages PEP 562 module-level `__getattr__` and `__dir__` overrides.

### Data Structures & Resolution Flow
When an attribute or submodule (e.g., `lx.data` or `lx.prompting`) is accessed on the `langextract` package, Python invokes `__getattr__(name)` [langextract/__init__.py:87-98]().

```
+----------------------------------------------------------+
|                 Natural Language Space                   |
|  "Client code requests submodule attribute lx.prompting" |
+----------------------------------------------------------+
                             |
                             v
+----------------------------------------------------------+
|                     Code Entity Space                    |
|  - langextract/__init__.py: __getattr__(name)            |
|  - langextract/__init__.py: _LAZY_MODULES map            |
|  - langextract/__init__.py: _CACHE dictionary            |
+----------------------------------------------------------+
```

The lazy loading workflow functions as follows:
1. Checks if the requested name exists in `_CACHE` [langextract/__init__.py:88-89]().
2. Looks up the module path string in `_LAZY_MODULES` [langextract/__init__.py:90](). Supported keys include `"annotation"`, `"data"`, `"prompting"`, `"providers"`, `"schema"`, `"inference"`, `"factory"`, `"resolver"`, `"io"`, `"visualization"`, `"core"`, and `"plugins"` [langextract/__init__.py:64-84]().
3. Dynamically imports the target module via `importlib.import_module(modpath)` [langextract/__init__.py:93]().
4. Injects the module into `sys.modules` and sets it as an attribute on the parent module to cache the lookup for subsequent calls [langextract/__init__.py:94-97]().

Sources: [langextract/__init__.py:63-102]()

---

## Deprecated Aliases and Compatibility Shims

To preserve backward compatibility across minor and major versions, the package maintains compatibility redirection modules for deprecated import paths.

### `langextract.registry` Shim
Accessing `langextract.registry` is deprecated in favor of `langextract.plugins` and will be removed in version `v2.0.0` [langextract/registry.py:15-19](). Attribute access triggers a `FutureWarning` before forwarding the request to the underlying `plugins` module [langextract/registry.py:28-36]().

### `langextract.inference` Shim
The `langextract.inference` module is preserved as a backward-compatibility layer pointing to `langextract._compat.inference`, forwarding attribute accesses and handling special definitions like `InferenceType` [langextract/inference.py:15-32]().

Sources: [langextract/registry.py:15-36](), [langextract/inference.py:15-32]()

---

## Contract Checks (`tests/init_test.py`)

The integrity of the public package surface is enforced by unit tests defined in `tests/init_test.py` [tests/init_test.py:15-205](). These contract tests verify:
* **Function Routing**: Verifies that calling `lx.extract()` correctly initializes models via `langextract.extraction.factory.create_model` [tests/init_test.py:40-150]() and renders prompts via `prompting.QAPromptGenerator` [tests/init_test.py:136-154]().
* **Parameter Passthrough**: Verifies that resolver arguments (such as `enable_fuzzy_alignment`, `fuzzy_alignment_threshold`, and `accept_match_lesser`) passed through `lx.extract()` properly propagate to `Resolver.align` [tests/init_test.py:158-204]().

Sources: [tests/init_test.py:15-205]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level introduction to setting up LangExtract, configuring your environment, and running your first structured extraction task. LangExtract is a Python library designed to extract structured data from unstructured text using large language models while maintaining strict source grounding [README.md:35-38]().

For detailed installation options, environment variables, and advanced configuration, see [Installation and API Keys](#2.1). For a complete end-to-end tutorial, see [First Extraction Walkthrough](#2.2).

---

## 2.1 Installation and API Keys

LangExtract requires Python 3.10+ and can be installed directly from PyPI or from source [pyproject.toml:25](). Cloud-backed models require an API key, which can be provided via parameters, environment variables (`LANGEXTRACT_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`), or a `.env` file loaded via `python-dotenv` [pyproject.toml:42]().

For complete installation instructions, optional dependency extras (`openai`, `dev`, `test`, `notebook`), Docker configurations, and credential setup hierarchies, see [Installation and API Keys](#2.1).

**Diagram: Natural Language Config to Model Provider Routing**

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N1["User API Keys & Model Choice (Gemini, OpenAI, Ollama)"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        C1["factory.create_model() [langextract/factory.py]"]
        C2["GeminiLanguageModel [langextract/providers/gemini.py]"]
        C3["OpenAILanguageModel [langextract/providers/openai.py]"]
        C4["OllamaLanguageModel [langextract/providers/ollama.py]"]
        C1 --> C2
        C1 --> C3
        C1 --> C4
    end
    N1 --> C1
```

Sources: [pyproject.toml:25](), [pyproject.toml:42](), [pyproject.toml:94-97]()

---

## 2.2 First Extraction Walkthrough

Once installed, structured extraction is performed via the high-level `lx.extract()` entry point [langextract/extraction.py:45-75](). Users define extraction goals using natural language prompts and few-shot examples encapsulated in `ExampleData` [langextract/core/data.py:175-181](), then process inputs to yield grounded `AnnotatedDocument` results.

For a step-by-step walkthrough covering `ExampleData` creation, running extractions, saving results to JSONL, and rendering interactive HTML visualizations, see [First Extraction Walkthrough](#2.2).

**Diagram: Natural Language Input to Grounded Extraction Pipeline**

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N2["Unstructured Source Text & Few-Shot Examples"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        E1["lx.extract() [langextract/extraction.py:45-75]"]
        E2["annotation.Annotator [langextract/annotation.py]"]
        E3["resolver.Resolver [langextract/resolver.py]"]
        E4["AnnotatedDocument [langextract/core/data.py:165-172]"]
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    N2 --> E1
```

Sources: [langextract/extraction.py:45-75](), [langextract/core/data.py:165-181](), [README.md:61-125]()

---

# Page: Installation and API Keys

# Installation and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [langextract/__init__.py](langextract/__init__.py)
- [langextract/factory.py](langextract/factory.py)
- [langextract/inference.py](langextract/inference.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [pyproject.toml](pyproject.toml)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/registry_test.py](tests/registry_test.py)

</details>



## Purpose and Scope
This page documents the installation procedures for LangExtract, pip extras, environment variable configuration, API key precedence rules, and containerized deployment via Docker. It covers the underlying mechanisms of `ModelConfig` and `_kwargs_with_environment_defaults` for configuring model providers.

Sources: `pyproject.toml:20-78`, `langextract/factory.py:40-109`, `Dockerfile:1-12`

---

## Pip Installation and Extras

LangExtract requires Python `>=3.10`. The core library can be installed directly from PyPI along with optional dependency extras for specific backend providers or development tasks.

### Installation Commands

```bash
# Standard installation (Gemini and local providers)
pip install langextract

# Installation with OpenAI support
pip install "langextract[openai]"

# Installation with all provider backends
pip install "langextract[all]"
```

### Available Extras in `pyproject.toml`

| Extra Name | Target Dependencies | Description |
| :--- | :--- | :--- |
| `openai` | `openai>=1.50.0` [pyproject.toml:59]() | Enables the OpenAI language model provider backend |
| `all` | `openai>=1.50.0` [pyproject.toml:60]() | Installs all optional provider backends |
| `dev` | `pyink`, `isort`, `pylint`, `pytype`, `tox`, `import-linter`, `pre-commit` [pyproject.toml:61-70]() | Development, style checking, and type-linting tools |
| `test` | `pytest>=7.4.0`, `tomli>=2.0.0` [pyproject.toml:71-74]() | Unit testing dependencies |
| `notebook` | `ipython`, `notebook` [pyproject.toml:75-78]() | Interactive Jupyter notebook support |

Sources: `pyproject.toml:20-78`

---

## Environment Variables and API Key Resolution

LangExtract utilizes environment variables to securely authenticate with cloud-hosted language model providers without hardcoding credentials. The resolution logic is managed inside `_kwargs_with_environment_defaults` [langextract/factory.py:58-109] during model instantiation.

### Supported Environment Variables

*   `GEMINI_API_KEY`: Authentication key for Google Gemini models. Falls back to `LANGEXTRACT_API_KEY`.
*   `OPENAI_API_KEY`: Authentication key for OpenAI models (GPT-3.5, GPT-4, o1, o3-mini, etc.). Falls back to `LANGEXTRACT_API_KEY`.
*   `LANGEXTRACT_API_KEY`: Global fallback API key used if provider-specific keys are absent.
*   `OLLAMA_BASE_URL`: Base URL for local Ollama instances (defaults to `http://localhost:11434`) [langextract/factory.py:104-107] (see also `skills/langextract-usage/references/providers.md:67-78`()).

### Precedence Architecture

When instantiating models via `ModelConfig`, the library resolves configuration parameters using a strict precedence order:
1. **Explicit Keyword Arguments** passed via `ModelConfig(provider_kwargs={"api_key": "..."})` [langextract/factory.py:40-56]
2. **Provider-Specific Environment Variable** (`GEMINI_API_KEY` or `OPENAI_API_KEY`) [langextract/factory.py:74-81]
3. **Global Fallback Environment Variable** (`LANGEXTRACT_API_KEY`) [langextract/factory.py:74-81]

```mermaid
title "API Key Precedence Resolution Flow"
graph TD
    Start["UserRequestOrConfig"] --> CheckExplicit["Check provider_kwargs['api_key']"]
    CheckExplicit -->|Provided| UseExplicit["Use Explicit Key"]
    CheckExplicit -->|Missing| CheckProviderEnv["Check Provider Env Var (e.g. OPENAI_API_KEY)"]
    CheckProviderEnv -->|Found| UseProviderEnv["Use Provider Env Var"]
    CheckProviderEnv -->|Missing| CheckGlobalEnv["Check LANGEXTRACT_API_KEY"]
    CheckGlobalEnv -->|Found| UseGlobalEnv["Use Global Fallback Key"]
    CheckGlobalEnv -->|Missing| RaiseError["InferenceConfigError or Missing Key"]
```
Sources: `langextract/factory.py:58-109`, `tests/factory_test.py:51-76`, `skills/langextract-usage/references/providers.md:1-106`

---

## Code Entity Mapping: Environment Resolution

The relationship between natural language user configuration and internal factory functions is defined across the model configuration and routing modules.

```mermaid
title "Natural Language to Code Entity Mapping: Factory Resolution"
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        A["Request Gemini or OpenAI Model"]
        B["Provide API Keys via Environment"]
        C["Specify Local Ollama Server URL"]
    end

    subgraph CodeSpace["Code Entity Space"]
        D["ModelConfig dataclass<br/>langextract/factory.py:40"]
        E["_kwargs_with_environment_defaults()<br/>langextract/factory.py:58"]
        F["router.resolve()<br/>langextract/providers/router.py"]
        G["BaseLanguageModel Subclasses<br/>langextract/core/base_model.py"]
    end

    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```
Sources: `langextract/factory.py:40-109`, `langextract/core/base_model.py:1-100`, `skills/langextract-usage/references/providers.md:1-139`

---

## Docker Usage

For isolated or production container deployments, LangExtract provides a production-ready `Dockerfile` based on Python slim images.

### Building and Running the Container

```bash
# Build the Docker image
docker build -t langextract-app .

# Run interactive python session with mounted API keys
docker run --rm -it -e GEMINI_API_KEY="your-key" langextract-app
```

### Dockerfile Implementation Details

The official container pulls `python:3.10-slim`, establishes an `/app` working directory, installs the package without caching (`--no-cache-dir`), and sets the default entrypoint to the Python shell.

Sources: `Dockerfile:1-12`

---

## Troubleshooting Multiple API Keys

If multiple conflicting environment variables are populated (e.g., both `OPENAI_API_KEY` and `LANGEXTRACT_API_KEY` are present during an OpenAI model request), `_kwargs_with_environment_defaults` selects the provider-preferred variable, emits a `UserWarning`, and ignores the fallback key [langextract/factory.py:94-101].

Sources: `langextract/factory.py:94-101`, `tests/factory_test.py:51-76`

---

# Page: First Extraction Walkthrough

# First Extraction Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/scripts/add-new-checks.sh](.github/scripts/add-new-checks.sh)
- [.github/scripts/add-size-labels.sh](.github/scripts/add-size-labels.sh)
- [.github/scripts/revalidate-all-prs.sh](.github/scripts/revalidate-all-prs.sh)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)
- [langextract/io.py](langextract/io.py)
- [langextract/visualization.py](langextract/visualization.py)
- [tests/io_test.py](tests/io_test.py)

</details>



## Purpose and Scope

This page provides a minimal working example demonstrating LangExtract's core functionality: extracting structured information from text using large language models. The walkthrough covers defining `ExampleData`, calling `lx.extract()`, saving results to a JSON Lines (JSONL) file via `langextract.io`, and generating interactive visualizations using `langextract.visualization`.

For comprehensive API documentation, see [lx.extract()](5.1). For detailed installation options and development setup, see [Getting Started](2). For production-scale configuration and advanced features, see [Advanced Configuration](6.7).

Sources: [README.md:47-136](), [tests/init_test.py:41-156]()

---

## Prerequisites

### Installation

Install LangExtract from PyPI:

```bash
pip install langextract
```

For isolated environments, use a virtual environment:

```bash
python -m venv langextract_env
source langextract_env/bin/activate  # On Windows: langextract_env\Scripts\activate
pip install langextract
```

Sources: [README.md:163-178]()

### API Key Setup

Cloud-hosted models require an API key. LangExtract supports several configuration methods:

| Method | Use Case | Configuration |
|--------|----------|---------------|
| Environment Variable | Production, CI/CD | `export LANGEXTRACT_API_KEY="your-key"` |
| `.env` File | Local development | Add `LANGEXTRACT_API_KEY=your-key` to `.env` |
| Direct Parameter | Testing only | `api_key="your-key"` in `lx.extract()` |
| Vertex AI | Enterprise | `language_model_params={"vertexai": True, ...}` |

Obtain API keys from:
- [AI Studio](https://aistudio.google.com/app/apikey) for Gemini models.
- [OpenAI Platform](https://platform.openai.com/api-keys) for OpenAI models.

Sources: [README.md:207-286](), [tests/init_test.py:140-147]()

---

## Complete Minimal Example

Below is a self-contained example that extracts character names, emotions, and relationships from literary text.

```python
import langextract as lx
import textwrap

# 1. Define the extraction task
prompt = textwrap.dedent("""\
    Extract characters, emotions, and relationships in order of appearance.
    Use exact text for extractions. Do not paraphrase or overlap entities.
    Provide meaningful attributes for each entity to add context.""")

# 2. Provide a high-quality example
examples = [
    lx.data.ExampleData(
        text="ROMEO. But soft! What light through yonder window breaks? It is the east, and Juliet is the sun.",
        extractions=[
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="ROMEO",
                attributes={"emotional_state": "wonder"}
            ),
            lx.data.Extraction(
                extraction_class="emotion",
                extraction_text="But soft!",
                attributes={"feeling": "gentle awe"}
            ),
            lx.data.Extraction(
                extraction_class="relationship",
                extraction_text="Juliet is the sun",
                attributes={"type": "metaphor"}
            ),
        ]
    )
]

# 3. Run extraction on new text
input_text = "Lady Juliet gazed longingly at the stars, her heart aching for Romeo"

result = lx.extract(
    text_or_documents=input_text,
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-3.5-flash",
)

# 4. Save and visualize results
lx.io.save_annotated_documents([result], output_name="extraction_results.jsonl", output_dir=".")

html_content = lx.visualize("extraction_results.jsonl")
with open("visualization.html", "w") as f:
    if hasattr(html_content, 'data'):
        f.write(html_content.data)
    else:
        f.write(html_content)
```

Sources: [README.md:47-136](), [tests/init_test.py:41-156]()

---

## Workflow Overview

### High-Level Data Flow

Title: High-Level Extraction Data Flow

```mermaid
flowchart TD
    START["User Code"] --> DEFINE["Define Extraction Task<br/>• Prompt description<br/>• ExampleData instances"]
    DEFINE --> CREATE["Create Example Extractions<br/>• extraction_class<br/>• extraction_text<br/>• attributes dict"]
    CREATE --> INVOKE["Call lx.extract()<br/>• text_or_documents<br/>• prompt_description<br/>• examples<br/>• model_id"]
    INVOKE --> RESULT["Receive AnnotatedDocument<br/>• source text<br/>• list of Extraction objects<br/>• metadata"]
    RESULT --> SAVE["Save to JSONL<br/>lx.io.save_annotated_documents()"]
    SAVE --> VIZ["Generate HTML Visualization<br/>lx.visualize()"]
    VIZ --> END["Interactive HTML Output"]
```

Sources: [README.md:57-136](), [langextract/io.py:85-143]()

**Workflow Description:**

1. **Define Extraction Task**: Create a textual description of what to extract and how to structure it.
2. **Create Examples**: Build `ExampleData` instances with example text and corresponding `Extraction` objects [README.md:68-89]().
3. **Invoke Extraction**: Call `lx.extract()` with input text, prompt, examples, and model configuration [tests/init_test.py:140-147]().
4. **Receive Results**: Get an `AnnotatedDocument` containing extractions aligned to source positions [tests/init_test.py:79-104]().
5. **Save Output**: Persist results to JSONL format for portability using `lx.io.save_annotated_documents` [langextract/io.py:85-143]().
6. **Generate Visualization**: Create interactive HTML for manual review and validation using `lx.visualize` [docs/examples/medication_examples.md:67-75]().

Sources: [README.md:57-136](), [tests/init_test.py:41-156](), [langextract/io.py:85-143]()

---

## Data Structures in the Example

### Core Class Relationships

Title: Core Class Relationships

```mermaid
classDiagram
    class ExampleData {
        +str text
        +List~Extraction~ extractions
    }
    
    class Extraction {
        +str extraction_class
        +str extraction_text
        +Dict~str,Any~ attributes
        +Optional~CharInterval~ char_interval
        +Optional~TokenInterval~ token_interval
    }
    
    ExampleData "1" --> "*" Extraction : contains
```

Sources: [README.md:68-94](), [tests/init_test.py:27-30]()

**Component Responsibilities:**

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `ExampleData` | Demonstrates desired extraction behavior | `text`: example source text<br/>`extractions`: list of expected outputs |
| `Extraction` | Represents a single extracted entity | `extraction_class`: entity type label<br/>`extraction_text`: verbatim text span<br/>`attributes`: key-value metadata |

**Important Constraint**: Each `extraction_text` should ideally appear verbatim in the `ExampleData.text` field. LangExtract automatically detects grounding; extractions that cannot be located in the source text will have `char_interval = None` [README.md:92-94]().

Sources: [README.md:68-94](), [tests/init_test.py:27-30]()

---

## Execution Flow: lx.extract()

### Pipeline Implementation

Title: Pipeline Execution Flow

```mermaid
flowchart TB
    INPUT["lx.extract() Call<br/>text_or_documents=input_text<br/>prompt_description=prompt<br/>examples=examples<br/>model_id=gemini-3.5-flash"]
    
    FACTORY["Provider Resolution<br/>factory.create_model()<br/>• Pattern matching on model_id<br/>• API key hierarchy<br/>• Instantiate GeminiLanguageModel"]
    
    PROMPT_TPL["Create PromptTemplateStructured<br/>• Format examples as JSON/YAML<br/>• Build system instruction"]
    
    ANNOTATOR["Create Annotator<br/>• Language model instance<br/>• Prompt template<br/>• Resolver for alignment"]
    
    INFER["Model Inference<br/>GeminiLanguageModel.infer()<br/>• Send formatted prompt<br/>• Receive structured output"]
    
    PARSE["Output Parsing<br/>Resolver.resolve_to_extractions()<br/>• Extract from JSON fences<br/>• Create Extraction objects"]
    
    ALIGN["Source Alignment<br/>Resolver.align()<br/>• Token-based matching<br/>• Map to CharInterval"]
    
    OUTPUT["Return AnnotatedDocument<br/>• Original text<br/>• Aligned extractions"]
    
    INPUT --> FACTORY
    FACTORY --> PROMPT_TPL
    PROMPT_TPL --> ANNOTATOR
    ANNOTATOR --> INFER
    INFER --> PARSE
    PARSE --> ALIGN
    ALIGN --> OUTPUT
```

Sources: [tests/init_test.py:40-214](), [README.md:96-113]()

**Execution Stages:**

1. **Provider Resolution**: Uses pattern matching in `factory.create_model()` to select the appropriate model implementation (e.g., `GeminiLanguageModel`) [tests/init_test.py:40-42]().
2. **Prompt Template Construction**: `PromptTemplateStructured` formats examples and instructions into a structured prompt [tests/init_test.py:125-128]().
3. **Annotator Initialization**: The `Annotator` manages the extraction process, potentially handling multiple passes or text chunking [tests/init_test.py:205-206]().
4. **Model Inference**: Sends the prompt to the model via `.infer()` and receives a `ScoredOutput` containing the structured response [tests/init_test.py:48-72]().
5. **Output Parsing**: `Resolver` extracts structured data from the model response, often detecting JSON/YAML fences [tests/init_test.py:129-134]().
6. **Source Alignment**: The `Resolver.align()` logic maps extracted text back to character positions (`CharInterval`) in the source text [tests/init_test.py:158-169]().
7. **Result Packaging**: Creates an `AnnotatedDocument` containing the original text and aligned `Extraction` objects [tests/init_test.py:79-104]().

Sources: [tests/init_test.py:40-214](), [README.md:96-113]()

---

## Code Entity Mapping

### Natural Language Space to Code Entity Space

Title: Natural Language Space to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_PROMPT["Prompt Description<br/>(What to extract)"]
        NL_EXAMPLES["Few-Shot Examples<br/>(Demonstration text)"]
        NL_INPUT["Raw Input Text<br/>(Target document)"]
    end
    
    subgraph "CodeEntitySpace"
        PROMPT_TEMPLATE["PromptTemplateStructured<br/>langextract.prompting"]
        EXAMPLE_DATA["ExampleData<br/>langextract.core.data"]
        ANNOTATED_DOC["AnnotatedDocument<br/>langextract.core.data"]
        EXTRACT_FN["lx.extract()<br/>langextract"]
    end
    
    NL_PROMPT --> PROMPT_TEMPLATE
    NL_EXAMPLES --> EXAMPLE_DATA
    NL_INPUT --> EXTRACT_FN
    
        PROMPT_TEMPLATE --> EXTRACT_FN
    EXAMPLE_DATA --> EXTRACT_FN
    EXTRACT_FN --> ANNOTATED_DOC
```

Sources: [tests/init_test.py:15-147](), [README.md:57-130]()

### Codebase Organization

Title: Codebase Architecture Organization

```mermaid
graph TB
    subgraph "User Space"
        USER_PROMPT["prompt string"]
        USER_EXAMPLES["List[ExampleData]"]
        USER_TEXT["input_text string"]
    end
    
    subgraph "langextract.extraction Module"
        EXTRACT_FN["lx.extract() function"]
    end
    
    subgraph "langextract.core.data Module"
        EXAMPLE_DATA["ExampleData dataclass"]
        EXTRACTION["Extraction dataclass"]
        ANNOTATED_DOC["AnnotatedDocument dataclass"]
        CHAR_INTERVAL["CharInterval dataclass"]
    end
    
    subgraph "langextract.prompting Module"
        PROMPT_TEMPLATE["PromptTemplateStructured"]
        QA_GEN["QAPromptGenerator"]
    end
    
    subgraph "langextract.annotation Module"
        ANNOTATOR["Annotator class"]
    end
    
    subgraph "langextract.extraction.factory Module"
        FACTORY["create_model() function"]
    end
    
    subgraph "langextract.providers.schemas.gemini Module"
        GEMINI_SCHEMA["GeminiSchema"]
    end
    
    subgraph "langextract.extraction.resolver Module"
        RESOLVER["Resolver class"]
    end
    
    USER_PROMPT --> EXTRACT_FN
    USER_EXAMPLES --> EXTRACT_FN
    USER_TEXT --> EXTRACT_FN
    
    USER_EXAMPLES --> EXAMPLE_DATA
    EXAMPLE_DATA --> EXTRACTION
    
    EXTRACT_FN --> FACTORY
    EXTRACT_FN --> PROMPT_TEMPLATE
    EXTRACT_FN --> ANNOTATOR
    
    ANNOTATOR --> RESOLVER
    RESOLVER --> CHAR_INTERVAL
    
    ANNOTATOR --> ANNOTATED_DOC
```

Sources: [tests/init_test.py:15-147](), [README.md:57-130]()

**Primary Code Entities:**

| Entity | Module Path | Role in Example |
|--------|-------------|-----------------|
| `lx.extract()` | `langextract` (entry) | Main API entry point, orchestrates entire pipeline [tests/init_test.py:140](). |
| `ExampleData` | `langextract.core.data` | Container for training examples [tests/init_test.py:111](). |
| `Extraction` | `langextract.core.data` | Represents single extracted entity with metadata [tests/init_test.py:82](). |
| `AnnotatedDocument` | `langextract.core.data` | Output container with source text and extractions [tests/init_test.py:79](). |
| `PromptTemplateStructured` | `langextract.prompting` | Formats examples and instructions into prompts [tests/init_test.py:125](). |
| `Annotator` | `langextract.annotation` | Manages extraction passes and text processing [tests/init_test.py:205](). |
| `create_model()` | `langextract.extraction.factory` | Instantiates provider-specific language model [tests/init_test.py:40](). |
| `Resolver` | `langextract.extraction.resolver` | Parses model output and aligns to source [tests/init_test.py:158](). |
| `CharInterval` | `langextract.core.data` | Represents character start/end positions [tests/init_test.py:85](). |

Sources: [tests/init_test.py:15-147](), [README.md:57-130]()

---

## Saving JSONL and Visualizing Results

Once an extraction completes, the resulting `AnnotatedDocument` can be serialized to disk using `langextract.io.save_annotated_documents()` [langextract/io.py:85-143]() and interactively visualized using `langextract.visualization.visualize()` [langextract/visualization.py:15-22]().

```python
import langextract as lx

# Save output to a JSONL file
lx.io.save_annotated_documents(
    annotated_documents=[result],
    output_dir=".",
    output_name="extraction_results.jsonl"
)

# Generate an interactive HTML visualization
html_content = lx.visualize("extraction_results.jsonl")
```

Sources: [langextract/io.py:85-143](), [langextract/visualization.py:15-22]()

---

## Model Selection

The `model_id` parameter determines which language model provider is used. LangExtract uses a factory pattern to resolve these IDs to specific implementations [tests/init_test.py:40-43]().

| Model ID | Provider | Use Case |
|----------|----------|----------|
| `gemini-3.5-flash` | Google Gemini | Recommended default: fast, high quality [README.md:109-118](). |
| `gemini-3.1-flash-lite`| Google Gemini | Cost-sensitive or high-volume workloads [README.md:118](). |
| `gpt-4o` | OpenAI | General purpose cloud model [README.md:22-23](). |
| `gemma2:2b` | Ollama (local) | Local inference via Ollama [README.md:23](). |

Sources: [README.md:109-121](), [tests/init_test.py:40-75]()

---

## Next Steps

- **Long Documents**: Learn chunking and multi-pass strategies in [Long Documents](6.2).
- **Local Models**: Set up Ollama for offline inference in [Using Local LLMs with Ollama](6.3).
- **Cloud Providers**: Configure OpenAI or Vertex AI in [Using Cloud Providers](6.4).
- **Custom Configuration**: Explore advanced parameters like `resolver_params` in [Advanced Configuration](6.7) [tests/init_test.py:192-197]().
- **API Reference**: See complete parameter documentation in [lx.extract()](5.1).

Sources: [README.md:138-156](), [tests/init_test.py:187-197]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [langextract/annotation.py](langextract/annotation.py)
- [langextract/extraction.py](langextract/extraction.py)
- [langextract/prompting.py](langextract/prompting.py)
- [langextract/resolver.py](langextract/resolver.py)
- [pyproject.toml](pyproject.toml)
- [tests/annotation_test.py](tests/annotation_test.py)
- [tests/prompting_test.py](tests/prompting_test.py)

</details>



## Purpose and Scope

This page provides a high-level overview of LangExtract's layered architecture, package organization, and architectural constraints. It describes how the system is structured into distinct layers with clear separation of concerns, enforced through automated import linting in `pyproject.toml` [pyproject.toml:137-162]().

As a parent page, this document summarizes major subsystems and links to detailed child pages:
- [Extraction Pipeline](#3.1) — End-to-end workflow: text input, prompt generation, model inference, output parsing, alignment, and `AnnotatedDocument` production [langextract/extraction.py:45-75]().
- [Provider System](#3.2) — Provider discovery and routing: pattern registration, priority resolution, lazy loading, and entry-point plugin discovery [pyproject.toml:94-98]().
- [Data Structures](#3.3) — Core data types: `Extraction`, `AnnotatedDocument`, `Document`, `ExampleData`, `CharInterval`, `AlignmentStatus`, `FormatType`, and conversions.
- [Tokenization, Chunking and Alignment](#3.4) — Tokenizers (`RegexTokenizer`, `UnicodeTokenizer`), chunking of long text, token-to-char alignment, exact DP and LCS fuzzy matching, and alignment policies [langextract/resolver.py:45-85]().
- [Annotation System](#3.5) — `Annotator` class, multi-pass extraction, context-aware prompt building, batching of chunks, and extraction merging strategies [langextract/annotation.py:46-160]().
- [Prompt Generation and Validation](#3.6) — `PromptTemplateStructured`, `QAPromptGenerator`, example formatting, context injection, and prompt alignment validation levels [langextract/prompting.py:39-138]().
- [Schema and Output Processing](#3.7) — `BaseSchema`, Gemini/OpenAI schemas, `FormatHandler`, fence detection, and JSON/YAML parsing [langextract/prompting.py:65-77]().
- [Errors and Compatibility Layer](#3.8) — Exception hierarchy (`exceptions.LangExtractError`, `InferenceConfigError`, `InferenceRuntimeError`) and `_compat` shims for deprecated modules [pyproject.toml:83-83]().

Sources: [pyproject.toml:83-162](), [langextract/extraction.py:45-75](), [langextract/resolver.py:45-85](), [langextract/annotation.py:46-160](), [langextract/prompting.py:39-138]()

---

## System Overview and Component Relationships

LangExtract implements a layered architecture separating public entry points, high-level orchestration, provider plugins, and foundational data types. The primary entry point `lx.extract()` orchestrates document chunking, prompt generation via `QAPromptGenerator`, inference via `BaseLanguageModel`, and resolution via `Resolver`.

### Diagram: System Component Interaction (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Extraction Request"] --> Pipeline["End-to-End Extraction Workflow"]
        Pipeline --> ModelInference["Language Model Inference"]
    end

    subgraph "Code Entity Space"
        UserCode["User Code"] --> extract["extraction.extract()"]
        extract --> factory["factory.create_model()"]
        factory --> router["router.resolve()"]
        router --> provider["BaseLanguageModel.infer()"]
        extract --> annotator["annotation.Annotator"]
        annotator --> prompt["prompting.QAPromptGenerator"]
        annotator --> resolver["resolver.Resolver"]
        resolver --> formathandler["format_handler.FormatHandler"]
        resolver --> output["data.AnnotatedDocument"]
    end
```

For detailed workflows, see [Extraction Pipeline](#3.1) and [Annotation System](#3.5).

Sources: [langextract/extraction.py:45-75](), [langextract/annotation.py:163-195](), [langextract/prompting.py:85-138]()

---

## Package Organization and Architectural Boundaries

The codebase is structured into top-level modules, `core`, `providers`, and `_compat` as declared in `pyproject.toml` [pyproject.toml:80-87](). Strict import boundaries are enforced using `import-linter` to prevent circular dependencies and maintain clean separation of concerns [pyproject.toml:137-162]().

### Diagram: Module Dependency Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        extraction["extraction.py"]
    end

    subgraph "High-Level Layer"
        annotation["annotation.py"]
        prompting["prompting.py"]
        resolver["resolver.py"]
    end

    subgraph "Provider Layer"
        router["router.py"]
        gemini["gemini.py"]
    end

    subgraph "Foundation Layer"
        base_model["core/base_model.py"]
        data["core/data.py"]
        tokenizer["core/tokenizer.py"]
    end

    extraction --> annotation
    annotation --> prompting
    annotation --> resolver
    router --> base_model
    gemini --> base_model
    extraction --> data
    annotation --> data
    providers_forbidden["Providers"] -.->|FORBIDDEN| inference["inference.py"]
    core_forbidden["Core"] -.->|FORBIDDEN| providers["langextract.providers"]
```

For details on data structures, see [Data Structures](#3.3). For error handling, see [Errors and Compatibility Layer](#3.8).

Sources: [pyproject.toml:80-162](), [langextract/core/base_model.py:1-50]()

---

## Extensibility and Plugin System

LangExtract supports extensible model providers via `setuptools` entry points and custom tokenizers [pyproject.toml:94-98](). Built-in providers like Gemini and Ollama register themselves through entry points, allowing dynamic loading via `factory.create_model()` [pyproject.toml:94-98]().

For deep dives into provider configuration and custom plugins, see [Provider System](#3.2). For tokenization and alignment mechanics, see [Tokenization, Chunking and Alignment](#3.4).

Sources: [pyproject.toml:94-98]()

---

# Page: Extraction Pipeline

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/extraction.py](langextract/extraction.py)
- [langextract/resolver.py](langextract/resolver.py)
- [tests/resolver_test.py](tests/resolver_test.py)

</details>



## Purpose and Scope

This page documents the end-to-end extraction pipeline orchestrated by `lx.extract()`. The pipeline transforms raw text into structured, grounded extractions through five distinct phases: pre-flight validation, model resolution, prompt generation, LLM inference, and resolution/alignment.

For parameter configuration details, see [Configuration Objects](#5.3). For data structures, see [Data Structures](#3.3). For provider system details, see [Provider System](#3.2). For tokenization and alignment internals, see [Tokenization, Chunking and Alignment](#3.4).

Sources: [langextract/extraction.py:45-359]()

## Overview

The extraction pipeline is implemented primarily in [langextract/extraction.py:45-359]() within the `extract()` function. This function coordinates multiple subsystems to transform input text into annotated documents with grounded extractions.

| Pipeline Phase | Primary Module | Purpose |
|----------------|----------------|---------|
| Pre-flight Validation | [langextract/prompt_validation.py]() | Validates few-shot examples align to source text |
| Model Resolution | [langextract/factory.py]() | Resolves model ID to provider implementation |
| Prompt Generation | [langextract/prompting.py]() | Constructs structured prompts from examples |
| LLM Inference | [langextract/annotation.py]() | Executes batch inference via provider |
| Resolution & Alignment | [langextract/resolver.py]() | Parses outputs and grounds to source text |

Sources: [langextract/extraction.py:45-359](), [langextract/annotation.py:163-220](), [langextract/prompting.py:1-200](), [langextract/resolver.py:1-100]()

---

## Pipeline Architecture

Title: Five-Phase Extraction Pipeline
```mermaid
graph TB
    INPUT["Document / Text Input"]
    
    subgraph PHASE1["Phase 1: Pre-flight Validation"]
        VALIDATE["prompt_validation.validate_prompt_alignment()"]
        ALIGNER["resolver.WordAligner"]
        REPORT["ValidationReport"]
    end
    
    subgraph PHASE2["Phase 2: Model Resolution"]
        CONFIG_BUILD["Build ModelConfig"]
        FACTORY["factory.create_model()"]
        ROUTER["router.resolve()"]
        PROVIDER["base_model.BaseLanguageModel"]
    end
    
    subgraph PHASE3["Phase 3: Prompt Generation"]
        TEMPLATE["prompting.PromptTemplateStructured"]
        FORMAT_H["format_handler.FormatHandler"]
        GENERATOR["prompting.QAPromptGenerator"]
    end
    
    subgraph PHASE4["Phase 4: LLM Inference"]
        ANNOTATOR["annotation.Annotator"]
        CHUNKING["chunking.ChunkIterator"]
        BATCH_INFER["BaseLanguageModel.infer()"]
        SCORED["List[ScoredOutput]"]
    end
    
    subgraph PHASE5["Phase 5: Resolution & Alignment"]
        RESOLVER["resolver.Resolver.align()"]
        TOKENIZER["tokenizer.Tokenizer"]
        WORD_ALIGN["resolver.WordAligner"]
        EXTRACTIONS["List[data.Extraction]"]
    end
    
    OUTPUT["data.AnnotatedDocument"]
    
    INPUT --> VALIDATE
    VALIDATE --> ALIGNER
    ALIGNER --> REPORT
    REPORT --> CONFIG_BUILD
    
    CONFIG_BUILD --> FACTORY
    FACTORY --> ROUTER
    ROUTER --> PROVIDER
    
    PROVIDER --> TEMPLATE
    TEMPLATE --> FORMAT_H
    FORMAT_H --> GENERATOR
    
    GENERATOR --> ANNOTATOR
    ANNOTATOR --> CHUNKING
    CHUNKING --> BATCH_INFER
    BATCH_INFER --> SCORED
    
    SCORED --> RESOLVER
    RESOLVER --> TOKENIZER
    TOKENIZER --> WORD_ALIGN
    WORD_ALIGN --> EXTRACTIONS
    
    EXTRACTIONS --> OUTPUT
```

This diagram maps the five-phase pipeline structure, bridging natural language workflow steps directly to their underlying code entities (`prompt_validation`, `factory.create_model`, `prompting`, `annotation.Annotator`, `resolver.Resolver`).

Sources: [langextract/extraction.py:45-359](), [langextract/annotation.py:163-220](), [langextract/prompting.py:1-200](), [langextract/resolver.py:1-100]()

---

## Phase 1: Pre-flight Validation

The pipeline begins by validating that few-shot examples can be successfully aligned to their source text. This prevents misconfigured extraction tasks from wasting API credits.

Title: Pre-flight Validation Sequence
```mermaid
sequenceDiagram
    participant extract as "extraction.extract()"
    participant pv as "prompt_validation"
    participant aligner as "resolver.WordAligner"
    participant tokenizer as "tokenizer"
    
    extract->>extract: "Check examples not empty"
    extract->>pv: "validate_prompt_alignment(examples)"
    
    loop "For each ExampleData"
        pv->>aligner: "align_extractions()"
        aligner->>tokenizer: "tokenize(example.text)"
        tokenizer-->>aligner: "TokenizedText"
        aligner->>aligner: "Match extraction text to tokens"
        aligner-->>pv: "Aligned extractions with status"
    end
    
    pv->>pv: "Build ValidationReport"
    pv-->>extract: "ValidationReport"
    
    extract->>pv: "handle_alignment_report(level, strict)"
    
    alt "PromptValidationLevel.OFF"
        pv-->>extract: "Skip validation"
    else "PromptValidationLevel.WARNING"
        pv->>pv: "Log warnings for issues"
        pv-->>extract: "Continue"
    else "PromptValidationLevel.ERROR"
        pv->>pv: "Check for failed alignments"
        alt "Has failures or strict non-exact"
            pv-->>extract: "raise PromptAlignmentError"
        else "No failures"
            pv-->>extract: "Continue"
        end
    end
```

### Validation Process

The validation phase is implemented in [langextract/extraction.py:176-187]() and delegates to validation logic that:

1. **Empty Check**: [langextract/extraction.py:170-174]() raises `ValueError` if `examples` is `None` or empty (unless an `output_schema` is provided).
2. **Alignment Validation**: The pipeline calls `validate_prompt_alignment()` which creates defensive copies, tokenizes example text, attempts alignment, and collects validation issues.
3. **Report Handling**: Based on `prompt_validation_level`, logs warnings or raises a `PromptAlignmentError`.

### Validation Configuration

| Parameter | Type | Default | Behavior |
|-----------|------|---------|----------|
| `prompt_validation_level` | `PromptValidationLevel` | `WARNING` | `OFF`: skip validation, `WARNING`: log issues, `ERROR`: raise on failures |
| `prompt_validation_strict` | `bool` | `False` | When `True` with `ERROR` level, raises on fuzzy/partial matches |

Sources: [langextract/extraction.py:170-187](), [langextract/extraction.py:71-72]()

---

## Phase 2: Model Resolution

After validation, the pipeline resolves the language model to use for inference. The resolution process supports three configuration approaches with clear precedence.

Title: Model Resolution Hierarchy
```mermaid
graph TB
    START["extraction.extract() parameters"]
    
    CHECK1{"model provided?"}
    CHECK2{"config provided?"}
    
    subgraph PATH1["Path 1: Pre-configured Model"]
        MODEL_PARAM["model parameter"]
        READY1["base_model.BaseLanguageModel"]
    end
    
    subgraph PATH2["Path 2: ModelConfig"]
        CONFIG_PARAM["config parameter"]
        FACTORY1["factory.create_model(config)"]
        READY2["base_model.BaseLanguageModel"]
    end
    
    subgraph PATH3["Path 3: Model ID Resolution"]
        BUILD_CONFIG["Build ModelConfig"]
        MODEL_ID["model_id"]
        API_KEY["api_key"]
        LM_PARAMS["language_model_params"]
        FACTORY2["factory.create_model(config)"]
        ROUTER["router.resolve(model_id)"]
        PROVIDER_CLASS["GeminiLanguageModel / OpenAILanguageModel"]
        READY3["base_model.BaseLanguageModel"]
    end
    
    START --> CHECK1
    CHECK1 -->|"Yes"| MODEL_PARAM
    MODEL_PARAM --> READY1
    
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| CONFIG_PARAM
    CONFIG_PARAM --> FACTORY1
    FACTORY1 --> READY2
    
    CHECK2 -->|"No"| BUILD_CONFIG
    BUILD_CONFIG --> MODEL_ID
    BUILD_CONFIG --> API_KEY
    BUILD_CONFIG --> LM_PARAMS
    MODEL_ID --> FACTORY2
    API_KEY --> FACTORY2
    LM_PARAMS --> FACTORY2
    FACTORY2 --> ROUTER
    ROUTER --> PROVIDER_CLASS
    PROVIDER_CLASS --> READY3
```

### Resolution Paths

#### Path 1: Pre-configured Model (Highest Priority)
When the `model` parameter is provided at [langextract/extraction.py:220](), the pipeline uses it directly, bypassing model creation.

#### Path 2: ModelConfig Object (Medium Priority)
When the `config` parameter is provided at [langextract/extraction.py:231](), it is passed directly to `factory.create_model()`.

#### Path 3: Model ID Resolution (Default Path)
When neither `model` nor `config` is provided, the pipeline constructs a `ModelConfig` at [langextract/extraction.py:255-287]() and resolves it using `router.resolve()`.

Sources: [langextract/extraction.py:218-287](), [langextract/extraction.py:298-299](), [langextract/extraction.py:39-42](), [langextract/extraction.py:120-121]()

---

## Phase 3: Prompt Generation

Once the model is resolved, the pipeline constructs structured prompts that will be sent to the LLM via `prompting.PromptTemplateStructured` [langextract/extraction.py:213-216]() and `fh.FormatHandler.from_resolver_params()` [langextract/extraction.py:289-296](). The `Annotator` uses `QAPromptGenerator` internally [langextract/annotation.py:200-203]() to render final prompts.

Sources: [langextract/extraction.py:213-216](), [langextract/extraction.py:289-296](), [langextract/extraction.py:323-327](), [langextract/annotation.py:191-203]()

---

## Phase 4: LLM Inference

The inference phase executes batch API calls to the language model provider through `annotation.Annotator`. Input text is split into chunks using `chunking.ChunkIterator` [langextract/annotation.py:118-161]() based on `max_char_buffer`. Chunks are processed in batches of `batch_length` via `BaseLanguageModel.infer()` [langextract/annotation.py:233-255](). Multi-pass extractions are merged using first-pass wins logic [langextract/annotation.py:46-84]().

Sources: [langextract/extraction.py:198-204](), [langextract/annotation.py:118-161](), [langextract/annotation.py:46-84](), [langextract/annotation.py:233-255]()

---

## Phase 5: Resolution and Alignment

The final phase transforms raw LLM outputs into grounded `data.Extraction` objects via `resolver.Resolver` [langextract/resolver.py:88-146]() and alignment logic [langextract/resolver.py:158-205]().

### Alignment Parameters

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enable_fuzzy_alignment` | `bool` | `True` | Enable fuzzy matching when exact match fails |
| `fuzzy_alignment_threshold` | `float` | `0.75` | Min token overlap ratio (0.0-1.0) |
| `accept_match_lesser` | `bool` | `True` | Accept partial exact matches |
| `suppress_parse_errors` | `bool` | `True` | Prevents one malformed chunk from failing the doc |

Sources: [langextract/extraction.py:302-306](), [langextract/resolver.py:77-85](), [tests/init_test.py:192-197]()

---

## Performance and Cost

Parallelization requires `batch_length >= max_workers` [langextract/extraction.py:198-204](). Cost factors include `max_char_buffer` [langextract/extraction.py:95-96]() and `extraction_passes` [langextract/extraction.py:96-97](), whereas `max_workers` improves execution concurrency without extra token billing [langextract/extraction.py:97-98]().

Sources: [langextract/extraction.py:93-99](), [langextract/extraction.py:198-204]()

---

## Integration with Core Systems

Title: Core Systems Integration
```mermaid
graph TB
    subgraph "Public API"
        EXTRACT["extraction.extract()"]
    end
    
    subgraph "Provider System"
        FACTORY["factory.create_model()"]
        ROUTER["router.resolve()"]
        BASE["base_model.BaseLanguageModel"]
    end
    
    subgraph "Prompt System"
        TEMPLATE["prompting.PromptTemplateStructured"]
        VALIDATOR["prompt_validation"]
        GENERATOR["prompting.QAPromptGenerator"]
    end
    
    subgraph "Annotation Pipeline"
        ANNOTATOR["annotation.Annotator"]
        RESOLVER["resolver.Resolver"]
        FORMAT_HANDLER["format_handler.FormatHandler"]
    end
    
    subgraph "Data Layer"
        DOCUMENT["data.Document"]
        ANNOTATED["data.AnnotatedDocument"]
        EXTRACTION["data.Extraction"]
    end
    
    EXTRACT --> FACTORY
    FACTORY --> ROUTER
    ROUTER --> BASE
    
    EXTRACT --> TEMPLATE
    EXTRACT --> VALIDATOR
    TEMPLATE --> GENERATOR
    
    EXTRACT --> ANNOTATOR
    EXTRACT --> RESOLVER
    EXTRACT --> FORMAT_HANDLER
    
    ANNOTATOR --> BASE
    ANNOTATOR --> GENERATOR
    ANNOTATOR --> RESOLVER
    
    DOCUMENT --> ANNOTATOR
    ANNOTATOR --> ANNOTATED
    ANNOTATED --> EXTRACTION
```

Sources: [langextract/extraction.py:45-359](), [langextract/annotation.py:163-188](), [langextract/core/data.py:1-100]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/factory.py](langextract/factory.py)
- [langextract/plugins.py](langextract/plugins.py)
- [langextract/providers/__init__.py](langextract/providers/__init__.py)
- [langextract/providers/builtin_registry.py](langextract/providers/builtin_registry.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [langextract/providers/router.py](langextract/providers/router.py)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/provider_plugin_test.py](tests/provider_plugin_test.py)
- [tests/registry_test.py](tests/registry_test.py)

</details>



The Provider System provides a plugin architecture for integrating different LLM backends into LangExtract. It consists of three core components:

1.  **BaseLanguageModel**: Abstract interface that all providers must implement [langextract/core/base_model.py:27-142]().
2.  **Router**: Pattern-based routing system for automatic provider selection [langextract/providers/router.py:15-19]().
3.  **Factory**: Provider instantiation with environment integration [langextract/factory.py:15-20]().

The system supports both built-in providers (Gemini, OpenAI, Ollama) and community-developed providers through Python entry points [langextract/providers/__init__.py:71-76](). Model IDs are matched to providers using regular expression patterns, enabling automatic provider selection without explicit configuration.

Sources: [langextract/core/base_model.py:27-142](), [langextract/providers/router.py:15-19](), [langextract/factory.py:15-20](), [langextract/providers/__init__.py:71-76]()

## BaseLanguageModel Interface

All providers inherit from `BaseLanguageModel` in [langextract/core/base_model.py:27-142](), which defines the contract that providers must implement.

### Core Methods

| Method | Return Type | Purpose |
| :--- | :--- | :--- |
| `infer(batch_prompts, **kwargs)` | `Iterator[Sequence[ScoredOutput]]` | Required. Execute inference on prompt batch [langextract/core/base_model.py:65-79](). |
| `merge_kwargs(runtime_kwargs)` | `dict[str, Any]` | Merge stored and runtime parameters [langextract/core/base_model.py:53-63](). |
| `get_schema_class()` | `type[BaseSchema] \| None` | Optional. Return schema class for structured output [langextract/core/base_model.py:101-108](). |
| `apply_schema(schema_instance)` | `None` | Optional. Apply schema constraints dynamically [langextract/core/base_model.py:110-117](). |

**Parameter Merging Flow**

Title: BaseLanguageModel Parameter Resolution
```mermaid
graph LR
    A["BaseLanguageModel.__init__"] --> B["StoreInSelfExtraKwargs"]
    C["BaseLanguageModel.infer"] --> D["merge_kwargs"]
    B --> D
    D --> E["MergedParameters"]
    E --> F["ProviderAPICall"]
```

The `merge_kwargs()` method combines initialization parameters with runtime parameters, with runtime values taking precedence [langextract/core/base_model.py:53-63](). This allows per-call parameter overrides while maintaining default configuration [tests/factory_test.py:176-191]().

Sources: [langextract/core/base_model.py:27-142](), [tests/factory_test.py:176-191]()

## Provider Discovery and Registration

The provider system uses a two-stage discovery process: built-in provider registration and plugin discovery through Python entry points [langextract/providers/__init__.py:49-76]().

### Built-in Provider Registration

Built-in providers are registered through the `load_builtins_once()` function using lazy registration [langextract/providers/__init__.py:49-56](). This ensures patterns are available even if the provider modules haven't been fully imported yet, using a mapping defined in `builtin_registry.BUILTIN_PROVIDERS` [langextract/providers/__init__.py:61-66]() which references central regex definitions in [langextract/providers/patterns.py:15-67]().

**Registration Decorator Pattern**

Providers can be registered using the `@router.register()` decorator which maps regex patterns to the provider class [langextract/providers/router.py:108-119]().

```python
@router.register(*patterns.GEMINI_PATTERNS, priority=patterns.GEMINI_PRIORITY)
class GeminiLanguageModel(base_model.BaseLanguageModel):
    ...
```

**Built-in Provider Loading Flow**

Title: Lazy Built-in Registration Mapping Model Space to Code Entities
```mermaid
graph TD
    UserRequest["ModelIDInputSpace"] --> FactoryCreate["langextract.factory.create_model"]
    FactoryCreate --> LoadBuiltins["langextract.providers.load_builtins_once"]
    LoadBuiltins --> IterateBuiltins["langextract.providers.builtin_registry.BUILTIN_PROVIDERS"]
    IterateBuiltins --> RouterRegister["langextract.providers.router.register_lazy"]
    RouterRegister --> EntriesPopulated["langextract.providers.router._entries"]
    EntriesPopulated --> FirstResolution["langextract.providers.router.resolve"]
    FirstResolution --> ImportModule["importlib.import_module"]
```

Sources: [langextract/providers/__init__.py:49-70](), [langextract/providers/router.py:83-106](), [langextract/factory.py:155-156](), [langextract/providers/builtin_registry.py:15-51](), [langextract/providers/patterns.py:15-67]()

### Plugin Discovery

Community providers are discovered via `load_plugins_once()`, which scans the `langextract.providers` entry point group [langextract/providers/__init__.py:71-76]().

**Plugin Discovery Mechanism**

Title: Plugin Entry Point Discovery Workflow
```mermaid
graph TD
    A["factory.create_model"] --> B["load_plugins_once"]
    B --> C{"LANGEXTRACT_DISABLE_PLUGINS set?"}
    C -->|No| D["metadata.entry_points"]
    D --> E["Filter group='langextract.providers'"]
    E --> F["For each entry_point"]
    F --> G["entry_point.load"]
    G --> H{"Has get_model_patterns?"}
    H -->|Yes| I["router.register provider class"]
```

The plugin loading handles Python version differences by checking for `.select()` (Python 3.10+) or `.get()` (Python 3.9) on the entry points object [langextract/providers/__init__.py:94-109](). Plugin loading is idempotent and happens once on first provider resolution [langextract/providers/__init__.py:78-79](). Set `LANGEXTRACT_DISABLE_PLUGINS=1` to disable plugin discovery [langextract/providers/__init__.py:81-88]().

Sources: [langextract/providers/__init__.py:71-140](), [langextract/plugins.py:44-60](), [tests/provider_plugin_test.py:73-116]()

## Pattern-Based Resolution

The `router` module in [langextract/providers/router.py]() maintains a registry of `_Entry` objects containing patterns, a loader function, and a priority [langextract/providers/router.py:40-47]().

### Resolution Flow

Title: Model ID to Provider Class Resolution
```mermaid
graph TD
    A["factory.create_model"] --> B["router.resolve"]
    B --> C["Sort router._entries by priority DESC"]
    C --> D["For entry in sorted_entries"]
    D --> E["For pattern in entry.patterns"]
    E --> F["pattern.search"]
    F -->|Match| G["entry.loader"]
    G --> H["Return provider class e.g. GeminiLanguageModel"]
    F -->|No Match| E
```

### Priority System

Priority determines resolution order when multiple patterns match a model ID. Higher numbers take precedence [langextract/providers/router.py:154]().

| Priority | Usage | Example |
| :--- | :--- | :--- |
| 100 | Testing overrides | `FakeGeminiProvider` in tests [tests/factory_test.py:77]() |
| 20 | Default for plugins | Default in `load_plugins_once` [langextract/providers/__init__.py:125]() |
| 0 | Default lazy registration | `register_lazy` default [langextract/providers/router.py:84]() |

**Explicit Provider Selection**

Users can bypass pattern matching using `ModelConfig.provider` [langextract/factory.py:159-160](). This uses `router.resolve_provider(provider_name)` which searches by class name (exact or partial case-insensitive match) [langextract/providers/router.py:170-201]().

Sources: [langextract/providers/router.py:138-214](), [langextract/factory.py:159-162]()

## Configuration and Instantiation

The `factory` module in [langextract/factory.py]() provides the main interface for creating provider instances.

### ModelConfig Structure

`ModelConfig` is a frozen dataclass at [langextract/factory.py:39-53]():

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `model_id` | `str \| None` | Model identifier for pattern matching (e.g., "gemini-3.5-flash"). |
| `provider` | `str \| None` | Explicit provider class name or partial name. |
| `provider_kwargs` | `dict[str, Any]` | Parameters passed to provider constructor. |

### Provider Instantiation Flow

Title: Model Factory Workflow Bridging Config to Instance
```mermaid
graph TD
    A["langextract.factory.create_model"] --> B{"provider specified?"}
    B -->|Yes| C["langextract.providers.router.resolve_provider"]
    B -->|No| D["langextract.providers.router.resolve"]
    
    C --> E["load_builtins_once and load_plugins_once"]
    D --> E
    
    E --> F["langextract.factory._kwargs_with_environment_defaults"]
    F --> G["Merge ENV vars into provider_kwargs"]
    G --> H["provider_class kwargs"]
    
    H --> I["Return BaseLanguageModel instance"]
    
    J["langextract.exceptions.InferenceConfigError"] -.->|"Wrap errors"| H
```

Sources: [langextract/factory.py:106-187](), [tests/factory_test.py:87-104]()

## Environment Variable Resolution

The `_kwargs_with_environment_defaults()` function at [langextract/factory.py:56-103]() injects environment variables into provider configuration if keys are missing from `provider_kwargs`.

### Resolution Hierarchy

Title: API Key and URL Environment Resolution
```mermaid
graph TD
    A["_kwargs_with_environment_defaults"] --> B{"api_key in kwargs?"}
    B -->|Yes| C["Keep explicit api_key"]
    B -->|No| D["Check model_id prefix"]
    
    D --> E{"gemini in model_id?"}
    E -->|Yes| F["Check GEMINI_API_KEY then LANGEXTRACT_API_KEY"]
    
    D --> G{"gpt in model_id?"}
    G -->|Yes| H["Check OPENAI_API_KEY then LANGEXTRACT_API_KEY"]
    
    D --> I{"ollama in model_id?"}
    I -->|Yes| J["Check OLLAMA_BASE_URL Default http://localhost:11434"]
    
    F --> K["Set resolved api_key"]
    H --> K
    J --> L["Set resolved base_url"]
```

### Environment Variable Mapping

| Pattern Detection | Primary Env Var | Fallback | Default Value |
| :--- | :--- | :--- | :--- |
| `'gemini'` | `GEMINI_API_KEY` | `LANGEXTRACT_API_KEY` | None |
| `'gpt'` | `OPENAI_API_KEY` | `LANGEXTRACT_API_KEY` | None |
| `'ollama'` | `OLLAMA_BASE_URL` | - | `http://localhost:11434` |

**Priority Order**:
1.  Explicit values in `provider_kwargs` [langextract/factory.py:68]().
2.  Provider-specific environment variables (e.g., `GEMINI_API_KEY`) [langextract/factory.py:73-74]().
3.  Universal `LANGEXTRACT_API_KEY` fallback [langextract/factory.py:73-74]().

Sources: [langextract/factory.py:56-103](), [tests/factory_test.py:106-154]()

## Error Handling and Validation

The provider system implements validation to ensure providers are correctly configured before inference.

*   **Resolution Errors**: If no provider matches a `model_id`, `router.resolve` raises an `InferenceConfigError` containing a list of available patterns [langextract/providers/router.py:161-166]().
*   **Initialization Errors**: Errors during the provider's `__init__` (like missing API keys) are caught by the factory and wrapped in an `InferenceConfigError` [langextract/factory.py:184-187]().
*   **Dependency Errors**: If a provider module cannot be loaded (e.g., missing dependencies for `openai`), the factory raises `InferenceConfigError` with a tip to check installed packages [langextract/factory.py:163-168]().
*   **Retry Logic**: Specific providers like `GeminiLanguageModel` implement internal retry logic for transient errors (codes 429, 500, 503, etc.) using `_is_retryable_error()` [langextract/providers/gemini.py:45-57]().

Sources: [langextract/factory.py:158-187](), [langextract/providers/router.py:161-166](), [langextract/providers/gemini.py:45-57]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [langextract/core/data.py](langextract/core/data.py)
- [langextract/data.py](langextract/data.py)
- [langextract/data_lib.py](langextract/data_lib.py)
- [langextract/progress.py](langextract/progress.py)
- [langextract/tokenizer.py](langextract/tokenizer.py)
- [tests/data_lib_test.py](tests/data_lib_test.py)
- [tests/extract_precedence_test.py](tests/extract_precedence_test.py)

</details>



This page documents the core data structures used throughout LangExtract for representing documents, extractions, and their relationships. These structures form the foundation of LangExtract's data processing pipeline, serialization format, and provider integration.

For information about the main API functions that use these structures, see [lx.extract()](#5.1). For configuration-related data structures, see [Configuration Objects](#5.3).

Sources: [langextract/core/data.py:15-40](), [langextract/data_lib.py:15-25]()

## Core Data Model

The LangExtract data model centers around documents and their extracted information, bridging natural language text entities with structured Python classes defined in `langextract/core/data.py`. 

### Entity Relationship Diagram (Code Space Mapping)

The following diagram bridges conceptual data entities in natural language processing to their corresponding concrete implementation classes in `langextract.core.data`.

```mermaid
classDiagram
    class Document {
        +str text
        +str additional_context
        +str document_id
        +TokenizedText tokenized_text
        +with_additional_context()
    }
    
    class AnnotatedDocument {
        +str document_id
        +str text
        +List~Extraction~ extractions
        +TokenizedText tokenized_text
    }
    
    class Extraction {
        +str extraction_class
        +str extraction_text
        +CharInterval char_interval
        +AlignmentStatus alignment_status
        +int extraction_index
        +int group_index
        +str description
        +dict attributes
        +TokenInterval token_interval
    }
    
    class CharInterval {
        +int start_pos
        +int end_pos
    }
    
    class AlignmentStatus {
        <<enumeration>>
        MATCH_EXACT
        MATCH_GREATER
        MATCH_LESSER
        MATCH_FUZZY
    }
    
    class ExampleData {
        +str input_text
        +List~Extraction~ extractions
        +str description
    }
    
    AnnotatedDocument "1" --> "*" Extraction : contains
    Extraction "1" --> "0..1" CharInterval : references
    Extraction --> AlignmentStatus : uses
    ExampleData "1" --> "*" Extraction : contains
```

Sources: [langextract/core/data.py:43-240]()

## Serialization and I/O Pipeline

LangExtract provides comprehensive serialization support for persistent storage and data exchange via `langextract.data_lib`, converting rich Python dataclass structures into serializable dictionaries and JSONL records.

### Data Conversion and Flow Diagram

The following flowchart maps runtime data structures to their serialization and persistence code entities.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["RawTextInput"]
        B["URLDownload"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        D["Document [langextract.core.data]"]
        E["Annotator [langextract.annotation]"]
        F["AnnotatedDocument [langextract.core.data]"]
        G["annotated_document_to_dict() [langextract.data_lib]"]
        H["enum_asdict_factory() [langextract.data_lib]"]
        I["dict_to_annotated_document() [langextract.data_lib]"]
    end
    
    subgraph PersistenceOutput ["Persistence & Output"]
        J["JSONLFiles"]
        K["PythonDicts"]
        L["HTMLVisualizer [langextract.progress]"]
    end
    
    A --> D
    B --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> K
    K --> I
    I --> F
    F --> J
    F --> L
    G --> J
```

Sources: [langextract/data_lib.py:27-124](), [langextract/progress.py:81-102]()

## Schema and Output Structures

LangExtract uses schema abstractions to bridge high-level extraction requirements with provider-specific structured output formats.

```mermaid
flowchart LR
    subgraph SchemaDefinitions ["Schema Definitions"]
        S1["BaseSchema [langextract.core.schema]"]
        S2["FormatModeSchema [langextract.core.schema]"]
        S3["GeminiSchema [langextract.providers.schemas.gemini]"]
    end

    subgraph ModelInterface ["Model Interface"]
        M["BaseLanguageModel [langextract.core.base_model]"]
        T["FormatType [langextract.core.types]"]
    end

    subgraph ExtractionFlow ["Extraction Flow"]
        EX["ExampleData [langextract.core.data]"]
        OS["output_schema (JSON Schema)"]
    end

    EX -- "from_examples()" --> S1
    OS -- "from_schema_dict()" --> S1
    S1 -- "to_provider_config()" --> M
    T -- "JSON/YAML" --> S2
    S3 -- "response_schema" --> M
```

Sources: [langextract/core/schema.py:39-115](), [langextract/core/base_model.py:32-151](), [langextract/providers/schemas/gemini.py:34-193]()

## Document

The `Document` class represents a basic text document with an identifier and optional context.

| Field | Type | Description |
|-------|------|-------------|
| `document_id` | `str` | Unique identifier, auto-generated if not provided [langextract/core/data.py:162-166]() |
| `text` | `str` | Raw text representation of the document [langextract/core/data.py:141]() |
| `additional_context` | `str \| None` | Supplementary context for prompt instructions [langextract/core/data.py:142]() |
| `tokenized_text` | `TokenizedText` | Cached tokenization of the text [langextract/core/data.py:174-182]() |

Sources: [langextract/core/data.py:130-203]()

## AnnotatedDocument

The `AnnotatedDocument` class represents the primary output of LangExtract, containing the original text and all successful extractions.

| Field | Type | Description |
|-------|------|-------------|
| `document_id` | `str` | Unique identifier for the document [langextract/core/data.py:223-227]() |
| `text` | `str` | Raw text representation [langextract/core/data.py:218]() |
| `extractions` | `List[Extraction]` | List of extracted entities [langextract/core/data.py:217]() |
| `tokenized_text` | `TokenizedText` | Cached tokenization [langextract/core/data.py:231-235]() |

Sources: [langextract/core/data.py:206-240]()

## Extraction

The `Extraction` class encapsulates an extracted entity, its class, and its location within the source text.

| Field | Type | Description |
|-------|------|-------------|
| `extraction_class` | `str` | The schema class of the extraction [langextract/core/data.py:85]() |
| `extraction_text` | `str` | The literal text of the extraction [langextract/core/data.py:86]() |
| `extraction_index` | `int` | Sequential index within the document [langextract/core/data.py:89]() |
| `group_index` | `int` | Index for grouping related extractions [langextract/core/data.py:90]() |
| `description` | `str` | Human-readable description [langextract/core/data.py:91]() |
| `attributes` | `dict` | Key-value attributes for the extraction [langextract/core/data.py:92]() |
| `char_interval` | `CharInterval` | Character positions in source text [langextract/core/data.py:87]() |
| `token_interval` | `TokenInterval` | Token-level span (internal use) [langextract/core/data.py:121-126]() |
| `alignment_status` | `AlignmentStatus` | Quality of the text alignment [langextract/core/data.py:88]() |

Sources: [langextract/core/data.py:64-126]()

## CharInterval

Specifies character position ranges within text for precise source grounding.

| Field | Type | Description |
|-------|------|-------------|
| `start_pos` | `int` | Starting character position (inclusive) [langextract/core/data.py:59]() |
| `end_pos` | `int` | Ending character position (exclusive) [langextract/core/data.py:60]() |

Sources: [langextract/core/data.py:51-61]()

## AlignmentStatus

An enumeration indicating the quality of alignment between extracted text and source document positions.

| Value | Description |
|-------|-------------|
| `MATCH_EXACT` | Exact character-for-character match [langextract/core/data.py:44]() |
| `MATCH_GREATER` | Alignment found with slightly larger span [langextract/core/data.py:45]() |
| `MATCH_LESSER` | Alignment found with slightly smaller span [langextract/core/data.py:46]() |
| `MATCH_FUZZY` | Close match using fuzzy string logic [langextract/core/data.py:47]() |

Sources: [langextract/core/data.py:43-47]()

## ExampleData

Used to provide few-shot examples to LLMs for structured extraction tasks.

| Field | Type | Description |
|-------|------|-------------|
| `input_text` | `str` | Example input text |
| `extractions` | `List[Extraction]` | Gold-standard extractions for this text |
| `description` | `str \| None` | Optional description of why this example is useful |

Sources: [langextract/core/data.py:36]()

## Serialization Utilities

LangExtract provides specialized serialization functions in `langextract/data_lib.py` that handle complex data types.

### enum_asdict_factory()
A custom factory for `dataclasses.asdict` that handles the following transformations:
- Skips internal fields starting with an underscore [langextract/data_lib.py:44-45]().
- Converts `enum.Enum` members to their raw values [langextract/data_lib.py:48-49]().
- Normalizes `numbers.Integral` (like NumPy integers) to standard Python `int` [langextract/data_lib.py:50-51]().

### annotated_document_to_dict()
Converts an `AnnotatedDocument` to a JSON-serializable dictionary. It ensures `document_id` is explicitly included and applies `enum_asdict_factory` recursively [langextract/data_lib.py:57-82]().

### dict_to_annotated_document()
Reconstructs the object hierarchy from a dictionary, including the instantiation of `TokenInterval`, `CharInterval`, and `AlignmentStatus` enums [langextract/data_lib.py:85-124]().

Sources: [langextract/data_lib.py:27-124]()

---

# Page: Tokenization, Chunking and Alignment

# Tokenization, Chunking and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [langextract/chunking.py](langextract/chunking.py)
- [langextract/core/tokenizer.py](langextract/core/tokenizer.py)
- [langextract/data.py](langextract/data.py)
- [langextract/data_lib.py](langextract/data_lib.py)
- [langextract/extraction.py](langextract/extraction.py)
- [langextract/resolver.py](langextract/resolver.py)
- [langextract/tokenizer.py](langextract/tokenizer.py)
- [tests/chunking_test.py](tests/chunking_test.py)
- [tests/tokenizer_test.py](tests/tokenizer_test.py)

</details>



This document describes the tokenization and alignment subsystems in LangExtract. **Tokenization** converts source text into structured tokens with character positions. **Alignment** uses these tokens to map LLM extraction outputs back to precise locations in the source text, producing grounded `CharInterval` and `TokenInterval` references.

---

## Purpose and Scope

The tokenization and alignment system solves a fundamental problem: LLMs return extracted text as strings, but users need to know *where* in the source document each extraction originated. This system:

1.  **Tokenizes** source text into structured units (words, punctuation, numbers) with character positions.
2.  **Aligns** LLM extraction strings to token sequences in the source.
3.  **Grounds** extractions by computing `CharInterval` (character positions) and `TokenInterval` (token positions).
4.  **Handles mismatches** through fuzzy matching algorithms (LCS or Legacy) when exact alignment fails.

Sources: [langextract/core/tokenizer.py:15-21](), [langextract/resolver.py:168-173](), [langextract/extraction.py:74-75]()

---

## Tokenization System

### Tokenizer Interface

All tokenizers implement the `Tokenizer` abstract base class defined in `langextract.core.tokenizer` [langextract/core/tokenizer.py:165-179](). The core operation is the `tokenize()` method:

```python
tokenizer.tokenize(text: str) -> TokenizedText
```

**Data Structures:**
*   **Token**: Represents a segment of text with an `index`, `token_type` (`WORD`, `NUMBER`, `PUNCTUATION`), and a `CharInterval` [langextract/core/tokenizer.py:109-132]().
*   **TokenizedText**: Holds the original `text` and the list of `Token` objects [langextract/core/tokenizer.py:135-146]().
*   **CharInterval**: Defines `start_pos` (inclusive) and `end_pos` (exclusive) [langextract/core/tokenizer.py:66-76]().
*   **TokenInterval**: Defines `start_index` (inclusive) and `end_index` (exclusive) for tokens [langextract/core/tokenizer.py:79-91]().

Sources: [langextract/core/tokenizer.py:66-146]()

### RegexTokenizer (Default)

The `RegexTokenizer` is the default implementation [langextract/core/tokenizer.py:180-181](). It is optimized for spaced languages (English, Spanish, etc.) and uses regex patterns to identify words, digits, and punctuation while tracking newlines [langextract/core/tokenizer.py:180-228]().

**Characteristics:**
*   **Fast performance**: Skips complex Unicode handling [langextract/core/tokenizer.py:183-184]().
*   **Newline Tracking**: Sets `first_token_after_newline` for tokens following `\n` or `\r` [langextract/core/tokenizer.py:212-218]().

Sources: [langextract/core/tokenizer.py:180-228]()

### UnicodeTokenizer

The `UnicodeTokenizer` provides character-level (grapheme cluster) segmentation. It is essential for non-spaced languages like Japanese or Chinese [langextract/core/tokenizer.py:234-240]().

**Characteristics:**
*   **Grapheme-based**: Each grapheme cluster becomes a token [langextract/core/tokenizer.py:235]().
*   **Non-destructive**: Does NOT normalize the input text to NFC to preserve original character indices [langextract/core/tokenizer.py:139-141]().

Sources: [langextract/core/tokenizer.py:234-275]()

### Tokenizer Selection Flow

```mermaid
graph TD
    Input["Input Text"]
    ExtractCall["lx.extract(text, tokenizer=?)"]
    CheckTokenizer{"tokenizer<br/>parameter<br/>provided?"}
    UseProvided["Use Provided<br/>Tokenizer Implementation"]
    DefaultRegex["Instantiate<br/>RegexTokenizer()"]
    Tokenize["tokenizer.tokenize(text)"]
    TokenizedText["TokenizedText<br/>(list of Token objects)"]
    
    Input --> ExtractCall
    ExtractCall --> CheckTokenizer
    CheckTokenizer -- "Yes" --> UseProvided
    CheckTokenizer -- "No" --> DefaultRegex
    UseProvided --> Tokenize
    DefaultRegex --> Tokenize
    Tokenize --> TokenizedText
    
    subgraph "Code Entities"
    UseProvided -.-> "langextract.core.tokenizer.Tokenizer"
    DefaultRegex -.-> "langextract.core.tokenizer.RegexTokenizer"
    Tokenize -.-> "langextract.core.tokenizer.Tokenizer.tokenize()"
    TokenizedText -.-> "langextract.core.tokenizer.TokenizedText"
    end
```

Sources: [langextract/core/tokenizer.py:165-231](), [langextract/extraction.py:74-75]()

---

## Alignment System

### WordAligner Component

The `WordAligner` class in `langextract.resolver` performs the mapping from LLM extraction strings to the tokenized source text [langextract/resolver.py:277]().

**Key Method:**
```python
WordAligner.align_extractions(
    extraction_groups: Sequence[Sequence[data.Extraction]],
    source_text: str,
    token_offset: int,
    char_offset: int | None = None,
    enable_fuzzy_alignment: bool = True,
    fuzzy_alignment_threshold: float = _FUZZY_ALIGNMENT_MIN_THRESHOLD,
    accept_match_lesser: bool = True,
    *,
    fuzzy_alignment_algorithm: str = _DEFAULT_FUZZY_ALGORITHM,
    fuzzy_alignment_min_density: float = _FUZZY_ALIGNMENT_MIN_DENSITY,
    exact_alignment_algorithm: str = _DEFAULT_EXACT_ALGORITHM,
    tokenizer_impl: tokenizer_lib.Tokenizer | None = None,
    **kwargs,
) -> list[list[data.Extraction]]
```
Sources: [langextract/resolver.py:304-323]()

### Alignment Process and Policies

The system attempts alignment using a hierarchy of strategies:

1.  **Exact Match (`MATCH_EXACT`)**: Uses `difflib.SequenceMatcher` or a DP-based approach to find perfect token-level matches in the source text [langextract/resolver.py:441-447]().
2.  **Fuzzy Match (`MATCH_FUZZY`)**: Triggered if exact matching fails and `enable_fuzzy_alignment` is `True` [langextract/resolver.py:465-470]().
3.  **Lesser Match (`MATCH_LESSER`)**: Triggered if fuzzy alignment fails but a partial match is found and `accept_match_lesser` is `True` [langextract/resolver.py:480-484]().

#### Fuzzy Algorithms
*   **LCS (Longest Common Subsequence)**: The default algorithm (`_FUZZY_ALGORITHM_LCS`). It finds the window in the source text that contains the most tokens from the extraction in the correct relative order [langextract/resolver.py:58-60](), [langextract/resolver.py:560-590]().
*   **Legacy**: A deprecated algorithm (`_FUZZY_ALGORITHM_LEGACY`) based on sliding window token overlap [langextract/resolver.py:59](), [langextract/resolver.py:510-530]().

Sources: [langextract/resolver.py:56-64](), [langextract/resolver.py:441-484](), [langextract/resolver.py:560-590]()

### Alignment Logic Flow

```mermaid
sequenceDiagram
    participant AD as "AnnotatedDocument"
    participant R as "Resolver (langextract.resolver.Resolver)"
    participant WA as "WordAligner (langextract.resolver.WordAligner)"
    participant T as "Tokenizer (langextract.core.tokenizer.Tokenizer)"
    
    AD->>R: "resolve(input_text)"
    R->>WA: "align_extractions(extractions, source_text)"
    WA->>T: "tokenize(source_text)"
    T-->>WA: "TokenizedText"
    
    loop For each Extraction
        WA->>WA: "_exact_align_extraction()"
        alt Success
            WA-->>WA: "status = MATCH_EXACT"
        else Fail & enable_fuzzy_alignment
            WA->>WA: "_lcs_fuzzy_align_extraction()"
            alt Score >= threshold
                WA-->>WA: "status = MATCH_FUZZY"
            else accept_match_lesser
                WA-->>WA: "status = MATCH_LESSER"
            end
        end
    end
    WA-->>R: "Updated Extractions"
    R-->>AD: "Final Sequence[Extraction]"
```

Sources: [langextract/resolver.py:149-162](), [langextract/resolver.py:304-323](), [langextract/resolver.py:441-484]()

---

## Prompt Alignment Validation

LangExtract includes a validation system to ensure that few-shot examples provided in the prompt are correctly alignable to their own text. This prevents "hallucinated" examples from degrading model performance.

### Validation Configuration
Validation is controlled by the `AlignmentPolicy` and `PromptValidationLevel` [langextract/extraction.py:71](), [langextract/extraction.py:72]():
*   **OFF**: No validation.
*   **WARNING**: Logs issues but continues.
*   **ERROR**: Raises `PromptAlignmentError` if validation fails.

### Key Function
`validate_prompt_alignment` iterates through `ExampleData`, aligns the `extractions` to the `text`, and produces a `ValidationReport` [langextract/extraction.py:71-72]().

Sources: [langextract/extraction.py:71-72]()

---

## Alignment Parameters

Alignment behavior is configured via `resolver_params` in `lx.extract()`. These are extracted and passed down the pipeline [langextract/extraction.py:135-142]().

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `enable_fuzzy_alignment` | `True` | Whether to fallback to fuzzy matching. |
| `fuzzy_alignment_threshold` | `0.75` | Min fraction of tokens that must match (0-1). |
| `fuzzy_alignment_algorithm` | `"lcs"` | Algorithm to use: `"lcs"` or `"legacy"`. |
| `fuzzy_alignment_min_density` | `0.33` | Min ratio of matched tokens to source span length. |
| `exact_alignment_algorithm` | `"dp"` | Algorithm for exact matching: `"dp"` or `"difflib"`. |
| `accept_match_lesser` | `True` | Whether to accept matches below the threshold. |

Sources: [langextract/resolver.py:56-76](), [langextract/extraction.py:135-142]()

---

## Chunking and Intervals

When processing long documents, LangExtract uses `ChunkIterator` to break text into manageable pieces [langextract/chunking.py:72-76](). Alignment must account for these offsets:

*   **token_interval**: The token interval of the chunk in the source document [langextract/chunking.py:44]().
*   **char_interval**: The character interval corresponding to the token interval [langextract/chunking.py:125-140]().

The `TextChunk` class stores these intervals and provides methods like `get_char_interval` to map token spans back to character spans within the tokenized document [langextract/chunking.py:39-58](), [langextract/chunking.py:125-140]().

Sources: [langextract/chunking.py:39-140](), [langextract/chunking.py:216-220]()

---

# Page: Annotation System

# Annotation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/annotation.py](langextract/annotation.py)
- [langextract/prompting.py](langextract/prompting.py)
- [tests/annotation_test.py](tests/annotation_test.py)
- [tests/prompting_test.py](tests/prompting_test.py)

</details>





## Purpose and Scope

The Annotation System orchestrates the extraction pipeline's core workflow: chunking input text, generating prompts, invoking language models, parsing outputs, and merging results. The central component is the `Annotator` class, which coordinates between the prompt generation system, language model inference, and output resolution.

For prompt template structure and validation, see [Prompt Generation and Validation](#3.6). For details on parsing model outputs and aligning extractions to source text, see [Tokenization, Chunking and Alignment](#3.4). For the high-level extraction workflow, see [Extraction Pipeline](#3.1).

**Sources:** [langextract/annotation.py:15-24]()

---

## Annotator Class

The `Annotator` class is the primary interface for coordinating extraction operations. It accepts a language model, prompt template, and optional format handler, then provides methods to annotate single texts or batches of documents.

**Constructor signature:**
```python
Annotator(
    language_model: base_model.BaseLanguageModel,
    prompt_template: prompting.PromptTemplateStructured,
    format_type: data.FormatType = data.FormatType.YAML,
    attribute_suffix: str = data.ATTRIBUTE_SUFFIX,
    fence_output: bool = False,
    format_handler: fh.FormatHandler | None = None,
)
```

**Key methods:**
- `annotate_text()` - Processes a single text string, returning an `AnnotatedDocument`.
- `annotate_documents()` - Processes an iterable of `Document` objects, yielding `AnnotatedDocument` results.

The Annotator is instantiated in the main extraction flow at [langextract/extraction.py:328-332]() and delegates text processing to the appropriate method based on input type at [langextract/extraction.py:334-365]().

**Sources:** [langextract/annotation.py:163-203](), [langextract/extraction.py:328-365](), [tests/annotation_test.py:42-45]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Annotator Core [langextract/annotation.py]"
        ANNOTATOR["Annotator<br/>_language_model<br/>_prompt_generator"]
        ANNOTATE_TEXT["annotate_text()<br/>Single text processing"]
        ANNOTATE_DOCS["annotate_documents()<br/>Batch processing<br/>Generator pattern"]
    end
    
    subgraph "Prompt Building System [langextract/prompting.py]"
        PROMPT_BUILDER["PromptBuilder<br/>Base class<br/>build_prompt()"]
        CONTEXT_BUILDER["ContextAwarePromptBuilder<br/>Cross-chunk context<br/>_prev_chunk_by_doc_id"]
        QA_GEN["QAPromptGenerator<br/>render()<br/>format_example_as_text()"]
    end
    
    subgraph "Processing Strategies"
        CHUNKING["Text Chunking [langextract/chunking.py]<br/>max_char_buffer<br/>context_window_chars"]
        MULTIPASS["Multi-Pass Extraction<br/>extraction_passes<br/>_merge_non_overlapping_extractions()"]
        BATCH["Batch Processing<br/>batch_length<br/>max_workers"]
    end
    
    subgraph "External Dependencies"
        LM["BaseLanguageModel [langextract/core/base_model.py]<br/>infer()"]
        RESOLVER["Resolver [langextract/resolver.py]<br/>resolve_to_extractions()"]
        FORMAT["FormatHandler [langextract/core/format_handler.py]<br/>format_extraction_example()"]
    end
    
    ANNOTATOR --> ANNOTATE_TEXT
    ANNOTATOR --> ANNOTATE_DOCS
    
    ANNOTATE_TEXT --> CHUNKING
    ANNOTATE_DOCS --> CHUNKING
    
    CHUNKING --> MULTIPASS
    MULTIPASS --> BATCH
    
    ANNOTATE_TEXT --> PROMPT_BUILDER
    ANNOTATE_DOCS --> PROMPT_BUILDER
    
    PROMPT_BUILDER --> CONTEXT_BUILDER
    CONTEXT_BUILDER --> QA_GEN
    QA_GEN --> FORMAT
    
    BATCH --> LM
    LM --> RESOLVER
    
    ANNOTATOR -.->|uses| LM
    ANNOTATOR -.->|uses| FORMAT
```

**Diagram: Annotator architecture and component relationships**

The Annotator coordinates three major subsystems:
1. **Prompt Building System** - Creates prompts for each text chunk using templates and examples.
2. **Processing Strategies** - Manages chunking, multi-pass extraction, and batch parallelization.
3. **External Dependencies** - Language model inference and output resolution.

**Sources:** [langextract/annotation.py:163-203](), [langextract/extraction.py:328-365](), [langextract/prompting.py:85-276]()

---

## Prompt Building Hierarchy

The prompt building system uses a three-tier architecture to support stateless and stateful prompt generation.

### QAPromptGenerator

[langextract/prompting.py:85-139]() defines `QAPromptGenerator`, which formats few-shot examples and renders prompts in Q&A format.

**Key methods:**
- `format_example_as_text(example)` - Formats a single `ExampleData` into Q&A format with structured output [langextract/prompting.py:98-113]().
- `render(question, additional_context)` - Generates complete prompt with description, examples, and question [langextract/prompting.py:115-138]().

The generator uses the `FormatHandler` to format extraction examples consistently with the target output format (JSON/YAML) [langextract/prompting.py:108-108]().

### PromptBuilder

[langextract/prompting.py:141-177]() provides the base `PromptBuilder` class with a simple interface:

```python
def build_prompt(
    self,
    chunk_text: str,
    document_id: str,
    additional_context: str | None = None,
) -> str
```

This base implementation passes through to `QAPromptGenerator.render()` without maintaining state [langextract/prompting.py:173-176]().

### ContextAwarePromptBuilder

[langextract/prompting.py:179-276]() extends `PromptBuilder` to track cross-chunk context. It maintains a per-document dictionary (`_prev_chunk_by_doc_id`) that stores the previous chunk's text for each document ID [langextract/prompting.py:207-207]().

**Context injection behavior:**
- First chunk of each document: No context prefix.
- Subsequent chunks: Includes `[Previous text]: ...` prefix with trailing characters from previous chunk [langextract/prompting.py:191-191]().
- `context_window_chars` parameter controls how many trailing characters to include [langextract/prompting.py:206-206]().

This enables coreference resolution across chunk boundaries (e.g., resolving "She" to "Dr. Sarah Johnson" from the previous chunk).

**Sources:** [langextract/prompting.py:85-276](), [tests/prompting_test.py:402-592]()

---

## Text Processing Flow

```mermaid
flowchart TD
    START([Annotator.annotate_text<br/>or annotate_documents]) --> BUILDER{Create<br/>PromptBuilder}
    
    BUILDER -->|context_window_chars=None| SIMPLE[PromptBuilder]
    BUILDER -->|context_window_chars set| CONTEXT[ContextAwarePromptBuilder]
    
    SIMPLE --> CHUNK[Chunk text<br/>_document_chunk_iterator]
    CONTEXT --> CHUNK
    
    CHUNK --> PASSES{extraction_passes}
    
    PASSES -->|For each pass| BATCH_PROMPTS[Build batch_prompts list<br/>PromptBuilder.build_prompt<br/>for each chunk]
    
    BATCH_PROMPTS --> BATCHING[Group into batches<br/>batch_length size]
    
    BATCHING --> INFER[BaseLanguageModel.infer<br/>batch_prompts<br/>max_workers threads]
    
    INFER --> PARSE[Resolver.resolve_to_extractions<br/>Parse outputs<br/>Align to source]
    
    PARSE --> COLLECT[Collect extractions<br/>per pass]
    
    COLLECT --> NEXT_PASS{More passes?}
    NEXT_PASS -->|Yes| BATCH_PROMPTS
    NEXT_PASS -->|No| MERGE
    
    MERGE[_merge_non_overlapping_extractions<br/>First pass wins for overlaps]
    
    MERGE --> GROUP{Input type?}
    
    GROUP -->|annotate_text| SINGLE[AnnotatedDocument<br/>Single result]
    GROUP -->|annotate_documents| MULTI[Yield AnnotatedDocument<br/>Per document]
    
    SINGLE --> END([Return])
    MULTI --> END
```

**Diagram: Annotation processing pipeline data flow**

### Single Text Annotation

The `annotate_text()` method [langextract/annotation.py:211-255]() processes a single string:

1. Creates prompt builder (stateful if `context_window_chars` is set).
2. Chunks text based on `max_char_buffer` via `_document_chunk_iterator` [langextract/annotation.py:118-161]().
3. For each extraction pass:
   - Builds prompts for all chunks.
   - Groups prompts into batches of size `batch_length`.
   - Invokes `language_model.infer()` with parallel workers.
   - Parses outputs via `Resolver.resolve_to_extractions()`.
4. Merges extractions from all passes (non-overlapping only) using `_merge_non_overlapping_extractions` [langextract/annotation.py:46-84]().
5. Returns single `AnnotatedDocument`.

### Document Batch Annotation

The `annotate_documents()` method [langextract/annotation.py:257-302]() processes multiple `Document` objects:

1. Validates no duplicate `document_id` values via `_document_chunk_iterator` [langextract/annotation.py:148-151]().
2. For each document:
   - Processes independently through same chunking/multi-pass flow.
   - Uses `yield from` to delegate results.
3. Maintains per-document context isolation when using `ContextAwarePromptBuilder`.

The generator pattern enables streaming results without loading all documents into memory.

**Sources:** [langextract/annotation.py:46-161](), [langextract/annotation.py:211-302](), [tests/annotation_test.py:595-802]()

---

## Multi-Pass Extraction

Multi-pass extraction performs sequential extraction attempts to improve recall, then merges non-overlapping results.

### Execution Flow

When `extraction_passes > 1`, the Annotator runs the same extraction pipeline multiple times over the same text chunks. Each pass operates independently—the language model sees identical prompts for each pass.

**Configuration:**
```python
lx.extract(
    text,
    extraction_passes=3,  # Run extraction 3 times
    ...
)
```

Each pass produces a complete set of extractions. After all passes complete, the merging strategy combines results.

### Merging Strategy

The `_merge_non_overlapping_extractions()` function [langextract/annotation.py:46-84]() implements a first-pass-wins policy:

1. Start with all extractions from pass 1 [langextract/annotation.py:69-69]().
2. For each subsequent pass:
   - Iterate through extractions in order.
   - Check if extraction overlaps with any previously accepted extraction using `_extractions_overlap` [langextract/annotation.py:77-77]().
   - If no overlap, add to result set [langextract/annotation.py:81-82]().
   - If overlap detected, discard.

This prioritizes early passes while allowing later passes to fill in gaps.

### Overlap Detection

The `_extractions_overlap()` function [langextract/annotation.py:87-115]() determines if two extractions overlap based on their `char_interval` values:

```python
def _extractions_overlap(
    extraction1: data.Extraction, extraction2: data.Extraction
) -> bool:
  if extraction1.char_interval is None or extraction2.char_interval is None:
    return False

  start1, end1 = extraction1.char_interval.start_pos, extraction1.char_interval.end_pos
  start2, end2 = extraction2.char_interval.start_pos, extraction2.char_interval.end_pos

  if start1 is None or end1 is None or start2 is None or end2 is None:
    return False

  # Two intervals overlap if one starts before the other ends
  return start1 < end2 and start2 < end1
```

Adjacent intervals (where one ends exactly where another begins) are **not** considered overlapping [langextract/annotation.py:115-115]().

**Sources:** [langextract/annotation.py:46-115](), [tests/annotation_test.py:804-986]()

---

## Context-Aware Chunking

When processing long documents, the Annotator can include trailing text from the previous chunk as context for the current chunk. This enables coreference resolution across chunk boundaries.

### Configuration

```python
lx.extract(
    text,
    max_char_buffer=1000,         # Chunk size
    context_window_chars=200,     # Include 200 chars from prev chunk
    ...
)
```

When `context_window_chars` is set, the Annotator creates a `ContextAwarePromptBuilder` instead of the base `PromptBuilder` [langextract/annotation.py:220-222]().

### Context Injection Mechanism

```mermaid
flowchart LR
    subgraph "Document Processing [langextract/annotation.py]"
        CHUNK1["Chunk 1<br/>'Dr. Sarah Johnson<br/>is a cardiologist.'"]
        CHUNK2["Chunk 2<br/>'She specializes in<br/>heart surgery.'"]
    end
    
    subgraph "ContextAwarePromptBuilder State [langextract/prompting.py]"
        STATE["_prev_chunk_by_doc_id<br/>{'doc1': '...cardiologist.'}" ]
    end
    
    subgraph "Prompt Generation"
        PROMPT1["Prompt 1<br/>Q: Dr. Sarah Johnson...<br/>A: "]
        PROMPT2["Prompt 2<br/>[Previous text]: ...cardiologist.<br/>Q: She specializes...<br/>A: "]
    end
    
    CHUNK1 --> PROMPT1
    CHUNK1 -.->|Store| STATE
    
    STATE --> PROMPT2
    CHUNK2 --> PROMPT2
    CHUNK2 -.->|Update| STATE
```

**Diagram: Context-aware prompt building with cross-chunk state**

The `ContextAwarePromptBuilder` implements this through [langextract/prompting.py:242-276]():

1. `_build_effective_context()` - Retrieves last `context_window_chars` characters from previous chunk [langextract/prompting.py:253-255]().
2. Prepends context with `[Previous text]: ...` prefix [langextract/prompting.py:191-191]().
3. Combines with any `additional_context` parameter [langextract/prompting.py:236-239]().
4. `_update_state()` - Stores current chunk for next iteration [langextract/prompting.py:276-276]().

### Per-Document Isolation

Context tracking is keyed by `document_id`, ensuring no context bleeding between documents [langextract/prompting.py:207-207]().

**Sources:** [langextract/annotation.py:220-222](), [langextract/prompting.py:179-276](), [tests/annotation_test.py:1207-1363](), [tests/prompting_test.py:459-592]()

---

## Batch Processing and Parallelization

The Annotator supports parallel inference through batching and worker threads.

### Batching Strategy

**Parameters:**
- `batch_length` - Number of chunk prompts per batch (default: 10).
- `max_workers` - Maximum parallel workers for inference (default: 10).

Chunks are grouped into batches of size `batch_length`, then passed to `language_model.infer()` which parallelizes across `max_workers` threads [langextract/annotation.py:234-237]().

**Effective parallelization:** `min(batch_length, max_workers)`.

### Inference Delegation

The Annotator builds a list of prompts for all chunks, then delegates to the language model:

```python
batch_prompts = [
    prompt_builder.build_prompt(chunk.text, chunk.document_id)
    for chunk in chunks
]

# Language model handles batching/parallelization
scored_outputs = language_model.infer(
    batch_prompts=batch_prompts,
    max_workers=max_workers
)
```

The language model returns a list of `ScoredOutput` objects corresponding to each input prompt [langextract/core/types.py:54-67]().

### Generator Pattern for Documents

When processing multiple documents via `annotate_documents()`, results are yielded incrementally:

```python
def annotate_documents(...) -> Iterator[data.AnnotatedDocument]:
    # ... setup ...
    for document in documents:
        # Process document through chunking/multi-pass flow
        # result = self._process_single_document(document, ...)
        # yield from result
        pass
```

This enables downstream consumers to process results as they become available without waiting for the entire batch [langextract/annotation.py:257-302]().

**Sources:** [langextract/annotation.py:163-203](), [langextract/annotation.py:234-237](), [langextract/core/types.py:54-67]()

---

## Annotator API Reference

### annotate_text()

Processes a single text string into an `AnnotatedDocument`.

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Source text to annotate. |
| `resolver` | `resolver_lib.Resolver` | Output parser and alignment handler. |
| `max_char_buffer` | `int` | Maximum characters per chunk. |
| `extraction_passes` | `int` | Number of sequential extraction attempts. |
| `context_window_chars` | `int \| None` | Characters from previous chunk to include as context. |
| `max_workers` | `int` | Parallel worker threads. |

**Sources:** [langextract/annotation.py:211-255]()

### annotate_documents()

Processes an iterable of `Document` objects.

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `documents` | `Iterable[data.Document]` | Source documents to annotate. |
| `resolver` | `resolver_lib.Resolver` | Output parser and alignment handler. |
| `max_char_buffer` | `int` | Maximum characters per chunk. |
| `max_workers` | `int` | Parallel worker threads. |

**Validation:**
- Raises `exceptions.InvalidDocumentError` if duplicate `document_id` values are detected [langextract/annotation.py:148-151]().

**Sources:** [langextract/annotation.py:118-161](), [langextract/annotation.py:257-302]()

---

# Page: Prompt Generation and Validation

# Prompt Generation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/fuzzy_benchmark.py](benchmarks/fuzzy_benchmark.py)
- [langextract/annotation.py](langextract/annotation.py)
- [langextract/prompt_validation.py](langextract/prompt_validation.py)
- [langextract/prompting.py](langextract/prompting.py)
- [tests/annotation_test.py](tests/annotation_test.py)
- [tests/fuzzy_alignment_cases_test.py](tests/fuzzy_alignment_cases_test.py)
- [tests/prompt_validation_test.py](tests/prompt_validation_test.py)
- [tests/prompting_test.py](tests/prompting_test.py)

</details>



This document describes the prompt generation and validation subsystems in LangExtract. These systems prepare and verify prompts before LLM inference, ensuring that few-shot examples are well-formed and aligned to their source text.

For information about the overall extraction pipeline flow, see [Extraction Pipeline](3.1). For details on the resolution and alignment algorithms that validate examples, see [Tokenization and Alignment](3.4).

---

## Overview

The prompt generation and validation subsystems operate in sequence during the extraction pipeline:

**Prompt Generation and Validation Flow**
```mermaid
flowchart LR
    subgraph "Pre-Inference Phase"
        EX["examples: List[ExampleData]"]
        DESC["prompt_description: str"]
        VALIDATE["validate_prompt_alignment()"]
        TEMPLATE["PromptTemplateStructured"]
        GENERATOR["QAPromptGenerator"]
        PROMPT["Final Prompt Text"]
    end
    
    subgraph "Validation System"
        ALIGNER["WordAligner"]
        POLICY["AlignmentPolicy"]
        REPORT["ValidationReport"]
    end
    
    EX --> VALIDATE
    VALIDATE --> ALIGNER
    ALIGNER --> REPORT
    POLICY --> ALIGNER
    
    REPORT -->|"Pass/Warn"| TEMPLATE
    REPORT -->|"Fail (ERROR mode)"| ERR["PromptAlignmentError"]
    
    EX --> TEMPLATE
    DESC --> TEMPLATE
    TEMPLATE --> GENERATOR
    GENERATOR --> PROMPT
    
    PROMPT --> LLM["LLM Inference"]
```

**Sources**: [langextract/annotation.py:162-175](), [langextract/prompt_validation.py:130-209](), [langextract/prompting.py:40-138]()

| Phase | Module | Primary Classes | Purpose |
|-------|--------|----------------|---------|
| Validation | `prompt_validation.py` | `validate_prompt_alignment()`, `ValidationReport`, `PromptAlignmentError` | Pre-flight alignment checks on examples |
| Generation | `prompting.py` | `PromptTemplateStructured`, `QAPromptGenerator`, `ContextAwarePromptBuilder` | Construct structured prompts and manage context injection |

---

## Prompt Generation System

### PromptTemplateStructured

The `PromptTemplateStructured` dataclass [langextract/prompting.py:40-50]() serves as the container for prompt components:

```python
@dataclasses.dataclass
class PromptTemplateStructured:
    description: str
    examples: list[data.ExampleData] = dataclasses.field(default_factory=list)
```

This structure is typically populated in the extraction pipeline [langextract/annotation.py:170-171]().

**Sources**: [langextract/prompting.py:40-50](), [langextract/annotation.py:170-171]()

### QAPromptGenerator

The `QAPromptGenerator` class [langextract/prompting.py:85-139]() transforms the structured template into formatted text prompts using a question-answer format.

**Rendering Architecture**
```mermaid
graph TB
    subgraph "QAPromptGenerator Components"
        TPL["template: PromptTemplateStructured"]
        FH["format_handler: FormatHandler"]
        EH["examples_heading: str = 'Examples'"]
        QP["question_prefix: str = 'Q: '"]
        AP["answer_prefix: str = 'A: '"]
    end
    
    subgraph "Rendering Process"
        RENDER["render(question, additional_context)"]
        FORMAT_EX["format_example_as_text(example)"]
        FORMAT_EXT["format_handler.format_extraction_example()"]
    end
    
    TPL --> RENDER
    FH --> FORMAT_EX
    FORMAT_EX --> FORMAT_EXT
    RENDER --> FORMAT_EX
    
    RENDER --> OUTPUT["Formatted Prompt Text"]
```

**Sources**: [langextract/prompting.py:85-139]()

#### Prompt Structure

The `render()` method [langextract/prompting.py:115-138]() constructs prompts with the following structure:

1.  **Description**: Task instructions from `template.description` [langextract/prompting.py:126]().
2.  **Additional Context** (optional): Runtime context injected into the prompt [langextract/prompting.py:128-129]().
3.  **Examples Section**: Few-shot examples formatted as Q&A pairs [langextract/prompting.py:131-134]().
4.  **Current Question**: The text chunk being processed, prefixed by `question_prefix` [langextract/prompting.py:136]().
5.  **Answer Prefix**: Signals the model to begin response [langextract/prompting.py:137]().

**Sources**: [langextract/prompting.py:115-138]()

### Context Injection and Prompt Building

The `PromptBuilder` [langextract/prompting.py:141-177]() and its subclass `ContextAwarePromptBuilder` [langextract/prompting.py:179-242]() manage the final assembly of prompts for specific document chunks.

The `ContextAwarePromptBuilder` implements cross-chunk context tracking to help models resolve coreferences (e.g., "She" referring to a name in the previous chunk). It tracks context per `document_id` to prevent bleeding between documents [langextract/prompting.py:207-208]().

| Class | Method | Logic |
|-----------|--------|-------|
| `PromptBuilder` | `build_prompt` | Simple wrapper around `QAPromptGenerator.render` [langextract/prompting.py:156-177](). |
| `ContextAwarePromptBuilder` | `build_prompt` | Injects a tail of the previous chunk text into the `additional_context` field [langextract/prompting.py:215-242](). |

**Sources**: [langextract/prompting.py:141-242]()

### Example Formatting

The `format_example_as_text()` method [langextract/prompting.py:98-113]() formats each example by delegating to the `FormatHandler`:

| Component | Source | Function |
|-----------|--------|----------|
| Question text | `example.text` | Raw source text from example [langextract/prompting.py:107](). |
| Answer format | `format_handler.format_extraction_example()` | JSON or YAML serialization with optional code fences [langextract/prompting.py:108](). |

**Sources**: [langextract/prompting.py:98-113]()

### File-based Template Loading

Templates can be loaded from disk using `read_prompt_template_structured_from_file()` [langextract/prompting.py:52-81](). This function uses `pydantic.TypeAdapter` to validate the structure of JSON or YAML files [langextract/prompting.py:68-77]().

**Sources**: [langextract/prompting.py:52-81]()

---

## Prompt Validation System

### Validation Levels

The `PromptValidationLevel` enum [langextract/prompt_validation.py:48-53]() controls pre-flight validation behavior:

| Level | Behavior |
|-------|----------|
| `OFF` | Skip validation entirely. |
| `WARNING` | Log issues but continue execution (default). |
| `ERROR` | Raise `PromptAlignmentError` on failures. |

**Sources**: [langextract/prompt_validation.py:48-53]()

### Validation Workflow

**Alignment Validation Sequence**
```mermaid
sequenceDiagram
    participant ANN as "Annotator.annotate_documents()"
    participant VAL as "validate_prompt_alignment()"
    participant ALIGNER as "WordAligner"
    participant HANDLER as "handle_alignment_report()"
    
    ANN->>ANN: Check prompt_validation_level != OFF
    ANN->>VAL: validate_prompt_alignment(examples, aligner, policy, tokenizer)
    
    loop "For each example"
        VAL->>VAL: Copy extractions defensively
        VAL->>ALIGNER: align_extractions(extractions, source_text, ...)
        ALIGNER-->>VAL: aligned_groups
        VAL->>VAL: Check alignment_status
        alt "status is None"
            VAL->>VAL: Append FAILED issue
        else "status is MATCH_FUZZY or MATCH_LESSER"
            VAL->>VAL: Append NON_EXACT issue
        end
    end
    
    VAL-->>ANN: ValidationReport(issues)
    ANN->>HANDLER: handle_alignment_report(report, level, strict)
```

**Sources**: [langextract/annotation.py:162-175](), [langextract/prompt_validation.py:130-209]()

### AlignmentPolicy Configuration

The `AlignmentPolicy` dataclass [langextract/prompt_validation.py:112-122]() configures parameters for validation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `enable_fuzzy_alignment` | `True` | Whether to attempt fuzzy matching for example extractions. |
| `fuzzy_alignment_threshold` | `0.75` | Score threshold for fuzzy matches [langextract/prompt_validation.py:42](). |
| `fuzzy_alignment_algorithm` | `"lcs"` | Algorithm for fuzzy alignment (e.g., "lcs" or "legacy") [langextract/prompt_validation.py:44](). |
| `accept_match_lesser` | `True` | Whether to accept `MATCH_LESSER` as a valid alignment. |

**Sources**: [langextract/prompt_validation.py:42-44](), [langextract/prompt_validation.py:112-122]()

### Validation Process

The `validate_prompt_alignment()` function [langextract/prompt_validation.py:130-209]() iterates through provided few-shot examples and uses the `WordAligner` to ensure that the text in `Extraction.extraction_text` actually exists within the `ExampleData.text`.

Key implementation details:
1.  **Defensive Copying**: Examples are deep-copied [langextract/prompt_validation.py:157-158]() to prevent mutation.
2.  **Issue Categorization**: Issues are categorized as `IssueKind.FAILED` (no alignment possible) or `IssueKind.NON_EXACT` (fuzzy or partial matches) [langextract/prompt_validation.py:56-61]().

**Sources**: [langextract/prompt_validation.py:130-209]()

---

## Integration with Code Entities

The following diagram bridges the high-level prompt generation concepts to specific classes and functions in the codebase.

**System-to-Code Mapping**
```mermaid
classDiagram
    class Annotator {
        <<langextract.annotation>>
        annotate_documents()
    }
    class WordAligner {
        <<langextract.resolver>>
        align_extractions()
        _lcs_fuzzy_align_extraction()
    }
    class QAPromptGenerator {
        <<langextract.prompting>>
        render()
        format_example_as_text()
    }
    class ContextAwarePromptBuilder {
        <<langextract.prompting>>
        build_prompt()
    }
    class PromptValidation {
        <<langextract.prompt_validation>>
        validate_prompt_alignment()
        handle_alignment_report()
    }

    Annotator --> PromptValidation : validates examples
    Annotator --> QAPromptGenerator : uses for rendering
    PromptValidation --> WordAligner : uses for alignment logic
    ContextAwarePromptBuilder --> QAPromptGenerator : wraps for chunking
```

**Sources**: [langextract/annotation.py:162-175](), [langextract/prompt_validation.py:130-170](), [langextract/prompting.py:85-242](), [langextract/resolver.py:39-162]()

---

## Performance and Regression Testing

LangExtract includes specific benchmarks and regression tests for the alignment logic used in validation:
*   `benchmarks/fuzzy_benchmark.py`: Measures wall-time and correctness of `_fuzzy_align_extraction` across different algorithms ("lcs" vs "legacy") [benchmarks/fuzzy_benchmark.py:16-27]().
*   `tests/fuzzy_alignment_cases_test.py`: A "correctness oracle" test suite that uses planted-span cases to ensure alignment remains accurate after performance optimizations [tests/fuzzy_alignment_cases_test.py:15-20]().

**Sources**: [benchmarks/fuzzy_benchmark.py:16-27](), [tests/fuzzy_alignment_cases_test.py:15-20]()

---

# Page: Schema and Output Processing

# Schema and Output Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/output_schema.md](docs/examples/output_schema.md)
- [langextract/core/format_handler.py](langextract/core/format_handler.py)
- [langextract/core/output_schema.py](langextract/core/output_schema.py)
- [langextract/providers/schemas/__init__.py](langextract/providers/schemas/__init__.py)
- [langextract/providers/schemas/openai.py](langextract/providers/schemas/openai.py)
- [tests/factory_schema_test.py](tests/factory_schema_test.py)
- [tests/format_handler_test.py](tests/format_handler_test.py)
- [tests/provider_schema_test.py](tests/provider_schema_test.py)
- [tests/schema_test.py](tests/schema_test.py)
- [tests/test_ollama_integration.py](tests/test_ollama_integration.py)

</details>



## Purpose and Scope

This page documents the schema and output processing subsystem of LangExtract, which transforms raw LLM responses into structured `Extraction` objects. This includes the `FormatHandler` for parsing output formats, the schema system for constraining LLM outputs (e.g., `GeminiSchema`, `OpenAISchema`, `FormatModeSchema`), and the integration between these components.

For information about how extractions are aligned to source text after parsing, see [Tokenization and Alignment](3.4). For the broader extraction pipeline context, see [Extraction Pipeline](3.1).

---

## System Overview

The schema and output processing system bridges the gap between raw LLM text responses and structured data. It consists of two primary subsystems:

1.  `FormatHandler`: Parses raw LLM output (JSON/YAML with optional code fences) into structured dictionaries [langextract/core/format_handler.py:49-53]().
2.  Schema System: Constrains LLM outputs to match expected structures for supported providers like Gemini, OpenAI, and Ollama [langextract/core/schema.py:33-34]().

### Data Flow and Architecture

The following diagram illustrates how configuration parameters flow into schema generation and format handling, ultimately resulting in structured extractions.

**Diagram: Schema and Output Processing System Architecture**

```mermaid
graph TB
    subgraph "Input Configuration"
        USE_SCHEMA["use_schema_constraints<br/>(bool, default=True)"]
        FENCE_OUT["fence_output<br/>(bool or None)"]
        FORMAT_TYPE["format_type<br/>(JSON or YAML)"]
        RESOLVER_PARAMS["resolver_params<br/>(dict)"]
        OUTPUT_SCHEMA["output_schema<br/>(dict)"]
    end
    
    subgraph "Schema Generation"
        EXAMPLES["examples<br/>(List[ExampleData])"]
        SCHEMA_FROM_EXAMPLES["BaseSchema.from_examples()"]
        BASE_SCHEMA["BaseSchema"]
        GEMINI_SCHEMA["GeminiSchema"]
        OPENAI_SCHEMA["OpenAISchema"]
        FORMAT_MODE_SCHEMA["FormatModeSchema"]
    end
    
    subgraph "Format Handler Creation"
        FH_FACTORY["FormatHandler()"]
        FORMAT_HANDLER["FormatHandler"]
        FH_CONFIG["FormatConfig:<br/>format_type, use_fences,<br/>use_wrapper, wrapper_key"]
    end
    
    subgraph "Schema Validation"
        VALIDATE_OUTPUT_SCHEMA["output_schema_lib.validate_output_schema()"]
        VALIDATE_FH["output_schema_lib.validate_output_schema_format_handler()"]
        REQUIRES_RAW["requires_raw_output<br/>flag check"]
    end
    
    subgraph "LLM Inference"
        MODEL_INFER["language_model.infer()"]
        SCHEMA_CONSTRAINT["Schema constraints<br/>applied to LLM"]
        RAW_OUTPUT["Model Output<br/>(raw string)"]
    end
    
    subgraph "Output Parsing"
        RESOLVER["Resolver"]
        FH_PARSE["format_handler.parse_output()"]
        STRUCTURED_DATA["Structured dict:<br/>{'extractions': [...]}"]
        EXTRACTIONS["List[Extraction]"]
    end
    
    USE_SCHEMA --> SCHEMA_FROM_EXAMPLES
    EXAMPLES --> SCHEMA_FROM_EXAMPLES
    SCHEMA_FROM_EXAMPLES --> BASE_SCHEMA
    BASE_SCHEMA --> GEMINI_SCHEMA
    BASE_SCHEMA --> OPENAI_SCHEMA
    BASE_SCHEMA --> FORMAT_MODE_SCHEMA

    OUTPUT_SCHEMA --> VALIDATE_OUTPUT_SCHEMA
    VALIDATE_OUTPUT_SCHEMA --> SCHEMA_CONSTRAINT
    
    FORMAT_TYPE --> FH_FACTORY
    FENCE_OUT --> FH_FACTORY
    RESOLVER_PARAMS --> FH_FACTORY
    FH_FACTORY --> FORMAT_HANDLER
    FORMAT_HANDLER --> FH_CONFIG
    
    GEMINI_SCHEMA --> REQUIRES_RAW
    OPENAI_SCHEMA --> REQUIRES_RAW
    FORMAT_MODE_SCHEMA --> REQUIRES_RAW
    
    FORMAT_HANDLER --> VALIDATE_FH
    
    SCHEMA_CONSTRAINT --> MODEL_INFER
    MODEL_INFER --> RAW_OUTPUT
    
    RAW_OUTPUT --> RESOLVER
    FORMAT_HANDLER --> RESOLVER
    RESOLVER --> FH_PARSE
    FH_PARSE --> STRUCTURED_DATA
    STRUCTURED_DATA --> EXTRACTIONS
```

Sources: [langextract/core/format_handler.py:49-64](), [langextract/core/schema.py:33-34](), [langextract/providers/schemas/gemini.py:33-40](), [langextract/providers/schemas/openai.py:158-160](), [tests/factory_schema_test.py:48-69](), [langextract/core/output_schema.py:108-110](), [langextract/core/output_schema.py:51-78]()

---

## FormatHandler

The `FormatHandler` class centralizes format-specific logic for prompts and parsing [langextract/core/format_handler.py:49-53](). It handles JSON and YAML outputs, including fence detection and wrapper management.

### Core Responsibilities

| Responsibility | Description |
| :--- | :--- |
| **Fence Extraction** | Uses regex to extract content from ` ```json ` or ` ```yaml ` fences [langextract/core/format_handler.py:41-44, 172](). |
| **Thought Stripping** | Removes `<think>` tags often present in reasoning models [langextract/core/format_handler.py:46, 237-238](). |
| **Format Parsing** | Deserializes strings using `json.loads` or `yaml.safe_load` [langextract/core/format_handler.py:216-224](). |
| **Wrapper Handling** | Locates the extractions list within a dictionary using a `wrapper_key` [langextract/core/format_handler.py:193-203](). |

### Creation and Configuration

The `FormatHandler` is typically initialized during the extraction setup. If `use_wrapper` is enabled, it defaults to the `EXTRACTIONS_KEY` ("extractions") [langextract/core/format_handler.py:95-98]().

**Diagram: FormatHandler Parsing Logic**

```mermaid
graph TD
    INPUT["Raw LLM String"] --> THINK["_strip_thought_tags()"]
    THINK --> FENCE["_extract_content()"]
    FENCE -->|"Detect Fences"| REGEX["Regex: ```[lang]...```"]
    REGEX --> PARSE["_parse_with_fallback()"]
    PARSE -->|"JSON/YAML"| DICT["Parsed Dictionary/List"]
    DICT --> WRAP["Wrapper Logic"]
    WRAP -->|"Check wrapper_key"| FINAL["List of Extraction Mappings"]
```

Sources: [langextract/core/format_handler.py:41-46, 172, 193-211, 237-241]()

---

## Schema System

The schema system enables structured output constraints for supported LLM providers. Schemas are generated from example data or user-provided `output_schema` and applied during inference.

### BaseSchema Interface

All provider-specific schemas implement the `BaseSchema` abstract interface [langextract/core/schema.py:33-34]().

| Method/Property | Description |
| :--- | :--- |
| `from_examples()` | Class method to generate schema from `ExampleData` [langextract/core/schema.py:42-43](). |
| `to_provider_config()` | Returns a dictionary of parameters for the provider's API [langextract/core/schema.py:58-59](). |
| `requires_raw_output` | Property indicating if the model should output raw JSON without fences [langextract/core/schema.py:65-66](). |

### Provider Implementations

| Schema Class | Provider | Behavior |
| :--- | :--- | :--- |
| `GeminiSchema` | Gemini | Maps extractions to a JSON schema used by `response_schema` [langextract/providers/schemas/gemini.py:33-40](). |
| `OpenAISchema` | OpenAI | Converts examples into a JSON-Schema for `response_format` [langextract/providers/schemas/openai.py:158-160](). Supports `strict` mode [langextract/providers/schemas/openai.py:168](). |
| `FormatModeSchema` | Ollama | Simply sets `{"format": "json"}` in the provider config [tests/provider_schema_test.py:88-99](). |

### User-Provided Output Schemas

Users can provide an explicit `output_schema` to bypass automatic derivation from examples [langextract/core/output_schema.py:108-110]().
*   The schema must describe a top-level `extractions` array [langextract/core/output_schema.py:153-160]().
*   `extractions_schema()` and `extraction_item_schema()` helpers are provided to build valid envelopes [langextract/core/output_schema.py:200-207, 246-253]().
*   `output_schema` requires raw JSON output and conflicts with code fences [langextract/core/output_schema.py:63-66]().

### Schema Generation Logic

The `factory._create_model_with_schema` function determines which schema to apply [tests/factory_schema_test.py:58-63]().

```mermaid
graph LR
    subgraph "Provider Space"
        GEMINI["GeminiLanguageModel"]
        OPENAI["OpenAILanguageModel"]
        OLLAMA["OllamaLanguageModel"]
    end
    
    subgraph "Schema Space"
        GS["GeminiSchema"]
        OS["OpenAISchema"]
        FMS["FormatModeSchema"]
    end
    
    GEMINI -- "get_schema_class()" --> GS
    OPENAI -- "get_schema_class()" --> OS
    OLLAMA -- "get_schema_class()" --> FMS
```

Sources: [tests/provider_schema_test.py:35-61](), [langextract/core/schema.py:33-72](), [langextract/providers/schemas/openai.py:158-181](), [langextract/core/output_schema.py:108-160]()

---

## Output Parsing and Fencing

The interaction between schema constraints and code fencing is critical for successful extraction.

### Fencing Behavior

The `fence_output` parameter controls whether the system expects code fences. If `None`, it is auto-determined based on the schema's `requires_raw_output` property [tests/factory_schema_test.py:48-69, 146-167]().

*   **Gemini/Ollama**: Usually set `requires_raw_output = True`. Consequently, `fence_output` defaults to `False` [tests/factory_schema_test.py:69, 92]().
*   **OpenAI**: Set `requires_raw_output = True` (for structured outputs), defaulting `fence_output` to `False` [langextract/providers/schemas/openai.py:199-201]().
*   **No Schema**: Defaults to `fence_output = True` to ensure the model wraps JSON/YAML in fences for easier parsing [tests/factory_schema_test.py:167]().

### Integration Example: Ollama

Ollama uses the `FormatModeSchema` to signal the API to return JSON.

```python
# OllamaLanguageModel implementation snippet
model = ollama.OllamaLanguageModel(
    model_id="test-model",
    format_type=data.FormatType.JSON,
)
# The resulting API payload includes: {"format": "json"}
```

Sources: [tests/provider_schema_test.py:151-170](), [tests/factory_schema_test.py:72-92](), [langextract/core/format_handler.py:149]()

---

## Error Handling and Validation

### Format Validation

Schemas validate the `FormatHandler` settings via `validate_format()`. For example, `OpenAISchema` raises an error if `format_type` is not JSON when using structured outputs [langextract/providers/schemas/openai.py:203-210]().

### Parse Errors

The `FormatHandler.parse_output` method raises `FormatParseError` for:
*   Empty or invalid input [langextract/core/format_handler.py:169-170]().
*   JSON/YAML decoding failures [langextract/core/format_handler.py:176-181]().
*   Missing `wrapper_key` when required [langextract/core/format_handler.py:198-202]().

Sources: [langextract/core/format_handler.py:169-211](), [langextract/providers/schemas/openai.py:203-210](), [langextract/core/exceptions.py]()

---

# Page: Errors and Compatibility Layer

# Errors and Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/_compat/README.md](langextract/_compat/README.md)
- [langextract/_compat/__init__.py](langextract/_compat/__init__.py)
- [langextract/_compat/exceptions.py](langextract/_compat/exceptions.py)
- [langextract/_compat/inference.py](langextract/_compat/inference.py)
- [langextract/_compat/registry.py](langextract/_compat/registry.py)
- [langextract/_compat/schema.py](langextract/_compat/schema.py)
- [langextract/core/base_model.py](langextract/core/base_model.py)
- [langextract/core/exceptions.py](langextract/core/exceptions.py)
- [langextract/core/schema.py](langextract/core/schema.py)
- [langextract/core/types.py](langextract/core/types.py)
- [langextract/exceptions.py](langextract/exceptions.py)
- [langextract/providers/schemas/gemini.py](langextract/providers/schemas/gemini.py)
- [langextract/schema.py](langextract/schema.py)

</details>



## Purpose and Scope

This page details the exception hierarchy within LangExtract, primarily focusing on the core error types defined in `langextract.core.exceptions`. It also covers the compatibility layer (`langextract._compat`) which provides shims for deprecated modules and ensures backward compatibility for users during internal refactoring. The compatibility layer issues warnings to guide users towards the canonical import paths, with a planned removal in v2.0.0.

**Sources:** [langextract/core/exceptions.py:15-19](), [langextract/_compat/README.md:1-7](), [langextract/_compat/__init__.py:15-19]()

---

## Exception Hierarchy

LangExtract defines a structured exception hierarchy rooted at `LangExtractError` [langextract/core/exceptions.py:42-48](). This allows users to catch all LangExtract-specific errors with a single `except` clause. The hierarchy categorizes errors into configuration, runtime, output, internal, provider, schema, and format-related issues.

### Core Exception Classes

*   `LangExtractError` [langextract/core/exceptions.py:42-48](): Base exception for all LangExtract errors.
*   `InferenceError` [langextract/core/exceptions.py:51](): Base for all inference-related errors.
    *   `InferenceConfigError` [langextract/core/exceptions.py:55-60](): Raised for configuration issues, such as missing API keys or invalid model IDs.
    *   `InferenceRuntimeError` [langextract/core/exceptions.py:99-104](): Raised for runtime inference problems like API call failures or network errors. It can wrap an `original` exception from the provider SDK and includes the `provider` name [langextract/core/exceptions.py:106-123]().
*   `InferenceOutputError` [langextract/core/exceptions.py:125-131](): Raised when no scored outputs are available from the language model.
*   `InvalidDocumentError` [langextract/core/exceptions.py:134-137](): Raised for invalid document inputs, e.g., duplicate IDs.
*   `InternalError` [langextract/core/exceptions.py:140-143](): Indicates an internal bug or invariant violation within LangExtract.
*   `ProviderError` [langextract/core/exceptions.py:146](): Specific errors related to language model providers.
*   `SchemaError` [langextract/core/exceptions.py:150](): Errors during schema validation or serialization.
*   `FormatError` [langextract/core/exceptions.py:154](): Base for format handling errors.
    *   `FormatParseError` [langextract/core/exceptions.py:159-168](): Raised when parsing of the model output fails, covering issues like missing fence markers, multiple blocks, or JSON/YAML decode errors.

### Exception Hierarchy Diagram

```mermaid
graph TD
    A[Exception] --> B(LangExtractError)
    B --> C(InferenceError)
    B --> D(InferenceOutputError)
    B --> E(InvalidDocumentError)
    B --> F(InternalError)
    B --> G(ProviderError)
    B --> H(SchemaError)
    B --> I(FormatError)

    C --> C1(InferenceConfigError)
    C --> C2(InferenceRuntimeError)

    I --> I1(FormatParseError)
```
**Sources:** [langextract/core/exceptions.py:42-168]()

### Helper Functions for `InferenceConfigError`

Several utility functions are provided to generate consistent `InferenceConfigError` messages for common scenarios related to `output_schema` usage:

*   `unsupported_output_schema_error(target: str)` [langextract/core/exceptions.py:63-68](): Used when a provider does not support user-defined `output_schema`. This is checked in `BaseLanguageModel.apply_output_schema` [langextract/core/base_model.py:79-80]().
*   `output_schema_fence_error()` [langextract/core/exceptions.py:71-76](): Raised when `output_schema` is used with `fence_output=True`, which is incompatible with providers that output raw JSON.
*   `output_schema_format_error()` [langextract/core/exceptions.py:79-84](): Raised if `output_schema` is used with a `format_type` other than JSON.
*   `output_schema_provider_kwargs_error(conflicting_keys: list[str])` [langextract/core/exceptions.py:87-96](): Raised when `output_schema` conflicts with provider-specific kwargs that also configure schema output. This check occurs in `BaseLanguageModel.apply_output_schema` [langextract/core/base_model.py:106-113]().

**Sources:** [langextract/core/exceptions.py:63-96](), [langextract/core/base_model.py:79-80](), [langextract/core/base_model.py:106-113]()

---

## Compatibility Layer

The compatibility layer provides backward compatibility for import paths when internal module organization changes. This system allows existing code to continue using legacy import paths (e.g., `langextract.inference`) while transparently redirecting to new module locations (e.g., `langextract.core.base_model`). This prevents breaking changes for users during refactoring and provides a clear migration path toward the v2.0.0 release.

**Sources:** [langextract/_compat/README.md:1-7](), [langextract/_compat/__init__.py:15-19]()

### Architecture Overview

The compatibility layer consists of thin wrapper modules that implement Python's `__getattr__` mechanism at the module level. When a user imports from a deprecated module, Python's attribute lookup system invokes `__getattr__`, which issues a `FutureWarning` and forwards the request to the actual implementation.

### Compatibility Redirection Flow

```mermaid
graph TB
    subgraph "Deprecated User Imports"
        OLD_INF["from langextract.inference import ..."]
        OLD_SCH["from langextract.schema import ..."]
        OLD_EXC["from langextract.exceptions import ..."]
        OLD_REG["from langextract.registry import ..."]
    end
    
    subgraph "Compatibility Shims (_compat/)"
        INF_SHIM["langextract/_compat/inference.py<br/>__getattr__"]
        SCH_SHIM["langextract/_compat/schema.py<br/>__getattr__"]
        EXC_SHIM["langextract/_compat/exceptions.py<br/>__getattr__"]
        REG_SHIM["langextract/_compat/registry.py<br/>__getattr__"]
    end
    
    subgraph "Canonical Codebase"
        CORE_MODS["langextract.core.*<br/>(base_model, schema, exceptions, types, data)"]
        PROV_MODS["langextract.providers.*<br/>(gemini, openai, ollama, schemas.gemini)"]
        PLUG_MODS["langextract.plugins"]
    end
    
    OLD_INF --> INF_SHIM
    OLD_SCH --> SCH_SHIM
    OLD_EXC --> EXC_SHIM
    OLD_REG --> REG_SHIM
    
    INF_SHIM --> CORE_MODS
    INF_SHIM --> PROV_MODS
    SCH_SHIM --> CORE_MODS
    SCH_SHIM --> PROV_MODS
    EXC_SHIM --> CORE_MODS
    REG_SHIM --> PLUG_MODS
```

**Sources:** [langextract/_compat/inference.py:30-61](), [langextract/_compat/schema.py:23-41](), [langextract/_compat/exceptions.py:26-44](), [langextract/_compat/registry.py:25-33]()

### Implementation Details

#### Dynamic Attribute Resolution
Python 3.7+ supports module-level `__getattr__`, which is invoked when an attribute is not found in the module's namespace. The compatibility layer uses this to map legacy names to their new locations.

| File Path | Logic Description |
|-----------|-------------------|
| [langextract/_compat/inference.py:30-61]() | Maps legacy inference classes to `core.base_model`, `core.types`, and `providers.*`. |
| [langextract/_compat/schema.py:23-41]() | Maps legacy schema components to `core.schema`, `core.data`, and `providers.schemas.gemini`. |
| [langextract/_compat/exceptions.py:26-44]() | Maps all allowed legacy exceptions to `langextract.core.exceptions`. |
| [langextract/_compat/registry.py:25-33]() | Redirects all registry lookups to `langextract.plugins`. |
| [langextract/exceptions.py:27-33]() | Static re-exports of core exceptions for the public `langextract.exceptions` module. |
| [langextract/schema.py:59-81]() | Module-level `__getattr__` for `langextract.schema` to redirect to `langextract.core.schema`, `langextract.core.data`, and `langextract.providers.schemas.gemini`. |

#### Warning Mechanism
Every shim implementation includes a `warnings.warn` call using `FutureWarning`. This alerts developers to update their codebases before the deprecated modules are removed in v2.0.0.

**Example Implementation (Exceptions):**
[langextract/_compat/exceptions.py:37-42]()
```python
warnings.warn(
    "`langextract.exceptions` is deprecated; import from"
    " `langextract.core.exceptions`.",
    FutureWarning,
    stacklevel=2,
)
```

### Migration Mapping

The following table summarizes the primary redirections handled by the compatibility layer.

#### Module Redirections

| Legacy Attribute | New Canonical Path | Source Shim |
|------------------|--------------------|-------------|
| `BaseLanguageModel` | `langextract.core.base_model.BaseLanguageModel` | [langextract/_compat/inference.py:32]() |
| `ScoredOutput` | `langextract.core.types.ScoredOutput` | [langextract/_compat/inference.py:33]() |
| `InferenceOutputError` | `langextract.core.exceptions.InferenceOutputError` | [langextract/_compat/inference.py:34-37]() |
| `GeminiLanguageModel` | `langextract.providers.gemini.GeminiLanguageModel` | [langextract/_compat/inference.py:38-41]() |
| `OpenAILanguageModel` | `langextract.providers.openai.OpenAILanguageModel` | [langextract/_compat/inference.py:42-45]() |
| `OllamaLanguageModel` | `langextract.providers.ollama.OllamaLanguageModel` | [langextract/_compat/inference.py:46-49]() |
| `BaseSchema` | `langextract.core.schema.BaseSchema` | [langextract/schema.py:60-61]() |
| `Constraint` | `langextract.core.schema.Constraint` | [langextract/schema.py:62-63]() |
| `ConstraintType` | `langextract.core.schema.ConstraintType` | [langextract/schema.py:64-65]() |
| `EXTRACTIONS_KEY` | `langextract.core.data.EXTRACTIONS_KEY` | [langextract/schema.py:66-67]() |
| `ATTRIBUTE_SUFFIX` | `langextract.core.data.ATTRIBUTE_SUFFIX` | [langextract/schema.py:68-69]() |
| `FormatModeSchema` | `langextract.core.schema.FormatModeSchema` | [langextract/schema.py:70-71]() |
| `GeminiSchema` | `langextract.providers.schemas.gemini.GeminiSchema` | [langextract/schema.py:80]() |
| `LangExtractError` | `langextract.core.exceptions.LangExtractError` | [langextract/_compat/exceptions.py:28]() |
| `InferenceError` | `langextract.core.exceptions.InferenceError` | [langextract/_compat/exceptions.py:28]() |
| `InferenceConfigError` | `langextract.core.exceptions.InferenceConfigError` | [langextract/_compat/exceptions.py:28]() |
| `InferenceRuntimeError` | `langextract.core.exceptions.InferenceRuntimeError` | [langextract/_compat/exceptions.py:28]() |
| `ProviderError` | `langextract.core.exceptions.ProviderError` | [langextract/_compat/exceptions.py:28]() |
| `SchemaError` | `langextract.core.exceptions.SchemaError` | [langextract/_compat/exceptions.py:28]() |
| `registry` (module) | `langextract.plugins` (module) | [langextract/_compat/registry.py:33]() |

### Data Flow for Deprecated Imports

```mermaid
sequenceDiagram
    participant App as "External Application"
    participant Legacy as "langextract.inference"
    participant Shim as "langextract._compat.inference"
    participant Core as "langextract.core.base_model"
    
    App->>Legacy: from langextract.inference import BaseLanguageModel
    Note over Legacy: Attribute not found in module dict
    Legacy->>Shim: __getattr__("BaseLanguageModel")
    Shim->>Shim: warnings.warn(FutureWarning)
    Shim->>Core: __import__("langextract.core.base_model")
    Core-->>Shim: Module object
    Shim->>Core: getattr(module, "BaseLanguageModel")
    Core-->>Shim: BaseLanguageModel Class
    Shim-->>Legacy: BaseLanguageModel Class
    Legacy-->>App: BaseLanguageModel Class
```

**Sources:** [langextract/_compat/inference.py:51-60](), [langextract/_compat/README.md:9-34](), [langextract/_compat/registry.py:25-33]()

### Special Case: InferenceType

The `InferenceType` enum is a unique case where the definition was retained within the compatibility layer itself to maintain support for legacy execution modes (`ITERATIVE` and `MULTIPROCESS`) that may no longer have direct parallels in the refactored core.

**Definition:** [langextract/_compat/inference.py:23-28]()
```python
class InferenceType(enum.Enum):
  """Enum for inference types - kept for backward compatibility."""

  ITERATIVE = "iterative"
  MULTIPROCESS = "multiprocess"
```

---

## Deprecation Timeline

As stated in the compatibility documentation, all shims located in the `_compat` directory and the redirection modules in the root (like `langextract/exceptions.py` and `langextract/schema.py`) are scheduled for complete removal in **LangExtract v2.0.0**.

**Sources:** [langextract/_compat/README.md:7](), [langextract/exceptions.py:17-18](), [langextract/schema.py:19-20]()

---

# Page: Provider Guide

# Provider Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/plugins.py](langextract/plugins.py)
- [langextract/providers/README.md](langextract/providers/README.md)
- [langextract/providers/__init__.py](langextract/providers/__init__.py)
- [langextract/providers/gemini.py](langextract/providers/gemini.py)
- [langextract/providers/router.py](langextract/providers/router.py)
- [tests/extract_schema_integration_test.py](tests/extract_schema_integration_test.py)
- [tests/provider_plugin_test.py](tests/provider_plugin_test.py)

</details>



The LangExtract provider system enables integration with different language model backends through a plugin architecture. Providers implement the `BaseLanguageModel` interface and register themselves using pattern-based routing. The system supports built-in providers (Gemini, OpenAI, Ollama), custom provider development, and community extensions.

**Navigation**: 
- **[Built-in Providers](#4.1)**: Detailed documentation of `GeminiLanguageModel`, `OpenAILanguageModel`, and `OllamaLanguageModel`
- **[Provider Registration and Resolution](#4.2)**: Pattern matching, priority resolution, lazy loading, and caching mechanisms
- **[Creating Custom Providers](#4.3)**: Tutorial for implementing `BaseLanguageModel`, registering patterns, and entry point configuration
- **[Community Provider Registry](#4.4)**: `COMMUNITY_PROVIDERS.md` listing, submission process, and validation
- **[Provider Configuration](#4.5)**: API key hierarchy, environment variables, parameter normalization, and model-specific options
- **[Batch Inference APIs](#4.6)**: Asynchronous batch processing for providers like Gemini/Vertex AI and OpenAI.

## Provider System Architecture

The provider system consists of layers that work together to enable flexible model backend integration. The architecture enforces separation between provider implementations and the inference coordination layer.

### Core Components

| Component | Purpose | Key Classes/Functions | Location |
|-----------|---------|----------------------|----------|
| Provider Interface | Abstract base class defining provider contract | `BaseLanguageModel` | [langextract/core/base_model.py:27-142]() |
| Router/Registry | Pattern-based provider discovery and resolution | `register()`, `register_lazy()`, `resolve()`, `resolve_provider()` | [langextract/providers/router.py:83-214]() |
| Plugin Discovery | Entry point scanning and lazy loading | `load_plugins_once()`, `load_builtins_once()` | [langextract/providers/__init__.py:49-141]() |
| Built-in Config | Centralized registry for bundled providers | `BUILTIN_PROVIDERS` | [langextract/providers/builtin_registry.py:35-51]() |

### Provider Discovery and Resolution Flow

The following diagram maps the logical discovery process to the specific code entities responsible for loading and resolving providers.

```mermaid
graph TB
    subgraph "1_Entry_Point_Discovery"
        A["metadata.entry_points()"]
        B["group='langextract.providers'"]
    end
    
    subgraph "2_Registration"
        D["load_plugins_once()"]
        E["load_builtins_once()"]
        F["router.register_lazy()"]
        G["builtin_registry.BUILTIN_PROVIDERS"]
    end
    
    subgraph "3_Pattern_Storage"
        H["router._entries: list[_Entry]"]
        I["_Entry(patterns, loader, priority)"]
        J["router._entry_keys for deduplication"]
    end
    
    subgraph "4_Resolution"
        K["factory.create_model()"]
        L["router.resolve(model_id)"]
        M["Pattern matching with priority"]
        N["@lru_cache(maxsize=128)"]
    end
    
    subgraph "5_Provider_Instantiation"
        O["entry.loader()"]
        P["importlib.import_module()"]
        Q["Provider class instance"]
    end
    
    A --> B
    B --> D
    D --> F
    E --> F
    G --> E
    F --> H
    H --> I
    I --> J
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
```

Sources: [langextract/providers/__init__.py:49-141](), [langextract/providers/router.py:40-106](), [langextract/providers/builtin_registry.py:35-51]()

### Pattern-Based Registration System

The router uses regex patterns to match model IDs to providers. Registration can be immediate (via `@register()` decorator) or lazy (via `register_lazy()` with deferred imports). The `resolve()` function performs pattern matching with priority ordering and caches results using `@lru_cache(maxsize=128)`.

**Registration Methods:**

| Method | Use Case | Import Timing | Example |
|--------|----------|---------------|---------|
| `register()` | Direct class registration | Immediate | Decorator on `GeminiLanguageModel` [langextract/providers/gemini.py:181-184]() |
| `register_lazy()` | Deferred import registration | Lazy (on first match) | Built-in providers in `builtin_registry.BUILTIN_PROVIDERS` [langextract/providers/router.py:83-106]() |

**Pattern Resolution Flow** ([langextract/providers/router.py:139-167]()):

```mermaid
graph TB
    subgraph "Input"
        A["model_id = 'gemini-3.5-flash'"]
    end
    
    subgraph "router.resolve()"
        B["Check @lru_cache"]
        C["Iterate sorted_entries<br/>(by priority descending)"]
        D["Pattern matching<br/>any(pattern.search(model_id))"]
    end
    
    subgraph "Match_Found"
        E["entry.loader()"]
        F["importlib.import_module<br/>('langextract.providers.gemini')"]
        G["getattr(module, 'GeminiLanguageModel')"]
        H["Return provider class"]
    end
    
    subgraph "No_Match"
        I["Collect available_patterns"]
        J["Raise InferenceConfigError"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> I
    E --> F
    F --> G
    G --> H
    I --> J
```

**Built-in Provider Patterns** ([langextract/providers/builtin_registry.py:35-51]()):

| Provider Class | Pattern | Priority | Matches |
|----------------|---------|----------|---------|
| `GeminiLanguageModel` | `patterns.GEMINI_PATTERNS` | 100 | `gemini-3.5-flash`, `gemini-1.5-pro` |
| `OpenAILanguageModel` | `patterns.OPENAI_PATTERNS` | 100 | `gpt-4o`, `gpt-4o-mini` |
| `OllamaLanguageModel` | `patterns.OLLAMA_PATTERNS` | 50 | Local Ollama model names |

Sources: [langextract/providers/router.py:83-106](), [langextract/providers/router.py:139-167](), [langextract/providers/__init__.py:49-72](), [langextract/providers/builtin_registry.py:35-51]()

## BaseLanguageModel Interface

All providers implement the `BaseLanguageModel` abstract interface defined in [langextract/core/base_model.py](). The interface defines required methods and optional methods for schema support.

### Required Methods

| Method | Purpose | Returns | Implementation |
|--------|---------|---------|----------------|
| `infer(batch_prompts, **kwargs)` | Execute model inference on batch of prompts | Iterator of `list[ScoredOutput]` | Must be implemented by all providers [langextract/core/base_model.py:53-67]() |
| `merge_kwargs(runtime_kwargs)` | Merge runtime kwargs with stored `_extra_kwargs` | `dict` | Default implementation in base class [langextract/core/base_model.py:127-142]() |

### Optional Methods (Schema Support)

| Method | Purpose | Returns | Default Behavior |
|--------|---------|---------|------------------|
| `get_schema_class()` | Return provider's schema class | `type[BaseSchema]` or `None` | Returns `None` [langextract/core/base_model.py:100-108]() |
| `apply_schema(schema)` | Apply schema constraints to provider | `None` | No-op [langextract/core/base_model.py:110-118]() |

Sources: [langextract/core/base_model.py:27-142](), [langextract/providers/gemini.py:138-164]()

## Configuration and Parameter Flow

Providers accept configuration through multiple mechanisms with precedence ordering. The `merge_kwargs()` method combines constructor parameters stored in `_extra_kwargs` with runtime parameters, with runtime values taking precedence.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "1_Environment_Variables"
        A["LANGEXTRACT_API_KEY"]
        B["GEMINI_API_KEY"]
        C["OPENAI_API_KEY"]
    end
    
    subgraph "2_Constructor_Parameters"
        E["ModelConfig(model_id, api_key, provider_kwargs)"]
        F["Provider.__init__(**kwargs)"]
        G["self._extra_kwargs = kwargs"]
    end
    
    subgraph "3_Runtime_Parameters"
        H["lx.extract(language_model_params)"]
        I["model.infer(**kwargs)"]
        J["self.merge_kwargs(kwargs)"]
    end
    
    subgraph "4_Merged_Configuration"
        K["Merged dict with runtime precedence"]
        L["None values filtered"]
        M["API call with final parameters"]
    end
    
    A --> F
    B --> F
    C --> F
    E --> F
    F --> G
    H --> I
    I --> J
    G --> J
    J --> K
    K --> L
    L --> M
```

**Parameter Precedence** (highest to lowest):
1. Runtime parameters in `infer()`/`language_model_params`
2. Constructor parameters in provider `__init__()`
3. Provider-specific defaults (e.g., `temperature=0.0`) [langextract/providers/gemini.py:190]()

Sources: [langextract/core/base_model.py:127-142](), [langextract/providers/gemini.py:166-210]()

## Custom Provider Development

Custom providers extend LangExtract by implementing `BaseLanguageModel` and registering via Python entry points. The plugin system uses `importlib.metadata` for discovery and lazy loading.

### Development Workflow

1.  **Implementation**: Implement `infer()` and optionally override `get_schema_class()`.
2.  **Registration**: Use `@router.register(*patterns)` or define an entry point in `pyproject.toml` under the `langextract.providers` group.
3.  **Discovery**: `load_plugins_once()` automatically registers the provider.

**Example Registration via Entry Point** ([langextract/providers/__init__.py:111-130]()):

```python
# In your package's pyproject.toml
# [project.entry-points."langextract.providers"]
# my_provider = "my_pkg.module:MyProviderClass"
```

For complete implementation guide and schema support tutorial, see **[Creating Custom Providers](#4.3)**.

Sources: [langextract/providers/__init__.py:71-141](), [langextract/providers/router.py:108-135](), [tests/provider_plugin_test.py:73-117]()

---

# Page: Built-in Providers

# Built-in Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/providers/README.md](langextract/providers/README.md)
- [langextract/providers/gemini.py](langextract/providers/gemini.py)
- [langextract/providers/ollama.py](langextract/providers/ollama.py)
- [langextract/providers/openai.py](langextract/providers/openai.py)
- [tests/extract_schema_integration_test.py](tests/extract_schema_integration_test.py)
- [tests/gemini_retry_test.py](tests/gemini_retry_test.py)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/test_kwargs_passthrough.py](tests/test_kwargs_passthrough.py)

</details>



This page documents the three language model providers bundled with LangExtract: `GeminiLanguageModel`, `OpenAILanguageModel`, and `OllamaLanguageModel`. Each provider implements the `BaseLanguageModel` interface to support inference with different language model APIs.

For information about the provider discovery and routing system, see [Provider Registration and Resolution](4.2). For creating custom providers, see [Creating Custom Providers](4.3). For parameter configuration across providers, see [Provider Configuration](4.5).

## Overview

LangExtract includes three built-in providers that enable extraction using different language model backends:

| Provider | Backend | Authentication | Primary Use Case |
|----------|---------|----------------|------------------|
| `GeminiLanguageModel` | Google Gemini API / Vertex AI | API key or Vertex AI credentials | Cloud-based extraction with Google models |
| `OpenAILanguageModel` | OpenAI API / Compatible endpoints | API key | Cloud-based extraction with OpenAI models |
| `OllamaLanguageModel` | Local Ollama server | None (optional for proxied instances) | Local extraction with open-source models |

All three providers inherit from `BaseLanguageModel` [langextract/core/base_model.py:26-36]() and are automatically registered with the provider router using pattern-based matching.

**Provider Inheritance Structure**

```mermaid
graph TB
    BaseModel["BaseLanguageModel<br/>(langextract/core/base_model.py)"]

    Gemini["GeminiLanguageModel<br/>(langextract/providers/gemini.py)"]
    OpenAI["OpenAILanguageModel<br/>(langextract/providers/openai.py)"]
    Ollama["OllamaLanguageModel<br/>(langextract/providers/ollama.py)"]

    BaseModel -->|inherits| Gemini
    BaseModel -->|inherits| OpenAI
    BaseModel -->|inherits| Ollama

    Router["Provider Router<br/>(langextract/providers/router.py)"]

    Gemini -.->|@router.register| Router
    OpenAI -.->|@router.register| Router
    Ollama -.->|@router.register| Router

    BaseModel -->|defines| InferMethod["infer(batch_prompts, **kwargs)<br/>→ Iterator[ScoredOutput]"]
    BaseModel -->|defines| MergeKwargs["merge_kwargs(runtime_kwargs)<br/>→ dict"]
    BaseModel -->|defines| GetSchema["get_schema_class()<br/>→ BaseSchema | None"]
```

Sources: [langextract/core/base_model.py:26-36](), [langextract/providers/gemini.py:181-184](), [langextract/providers/openai.py:40-43](), [langextract/providers/ollama.py:142-147](), [langextract/providers/router.py:30-45]()

## GeminiLanguageModel

The `GeminiLanguageModel` provider enables extraction using Google's Gemini models through either the Gemini API or Vertex AI.

### Configuration Requirements

**Authentication** (one required):
- **API Key**: Direct Gemini API access via `api_key` parameter [langextract/providers/gemini.py:190]()
- **Vertex AI**: Enterprise access via `vertexai=True`, `project`, and `location` parameters [langextract/providers/gemini.py:191-194]()

**Vertex AI Configuration**:
- Requires both `project` and `location` parameters [langextract/providers/gemini.py:193-194]()
- Supports `credentials` for custom authentication objects [langextract/providers/gemini.py:192]()
- Supports `http_options` for VPC endpoints [langextract/providers/gemini.py:195]()

### Batch API Support
The Gemini provider includes deep integration with the Vertex AI Batch API for cost-efficient processing of large datasets [langextract/providers/gemini_batch.py:1-23]().
- **Automatic Routing**: Switches between real-time and batch based on a `threshold` [langextract/providers/gemini_batch.py:84]().
- **GCS Caching**: Results can be cached in a dedicated GCS bucket to avoid redundant model calls [langextract/providers/gemini_batch.py:89, 98-102]().
- **Job Polling**: Automatically handles job submission and status polling [langextract/providers/gemini_batch.py:153-174]().

### Parameter Handling

The `GeminiLanguageModel` implements an **allow-list filtering** mechanism for parameters. Only recognized parameters defined in `_API_CONFIG_KEYS` are passed to the Google GenAI client [langextract/providers/gemini.py:168-178]().

**Allow-listed Parameters**:
- `response_mime_type`, `response_schema`, `response_json_schema` [langextract/providers/gemini.py:171-173]()
- `tools`, `stop_sequences` [langextract/providers/gemini.py:176-177]()
- `system_instruction` [langextract/providers/gemini.py:175]()
- `candidate_count`, `safety_settings` [langextract/providers/gemini.py:174,178]()

**Parameter Flow in GeminiLanguageModel**

```mermaid
graph TB
    UserParams["User Parameters<br/>(constructor + infer kwargs)"]

    MergeKwargs["merge_kwargs()<br/>(langextract/core/base_model.py)"]

    FilterAllowlist["Filter by _API_CONFIG_KEYS<br/>• tools<br/>• stop_sequences<br/>• system_instruction<br/>• candidate_count<br/>• safety_settings<br/>• temperature/top_p/top_k"]

    FilterNone["Filter None Values<br/>(preserve falsy: 0, False, '')"]

    GenAIClient["google.genai.Client<br/>models.generate_content()"]

    UserParams --> MergeKwargs
    MergeKwargs --> FilterAllowlist
    FilterAllowlist --> FilterNone
    FilterNone --> GenAIClient

    Unknown["Unknown Parameters<br/>(discarded)"]
    FilterAllowlist -.->|not in _API_CONFIG_KEYS| Unknown
```

Sources: [langextract/providers/gemini.py:168-178](), [langextract/core/base_model.py:50-87](), [tests/inference_test.py:350-438](), [langextract/providers/gemini_batch.py:69-91]()

### Retries

The `GeminiLanguageModel` includes built-in retry logic for transient API errors [langextract/providers/gemini.py:46-58]().
- **Retryable HTTP Status Codes**: `408`, `429`, `500`, `502`, `503`, `504` [langextract/providers/gemini.py:50]().
- **Retryable Messages**: Matches phrases like "overloaded", "rate limit", "quota exceeded", "internal server error", "temporarily unavailable", "timeout", "connection reset" [langextract/providers/gemini.py:54-58]().
- **Network Errors**: Standard library `ConnectionError` and `TimeoutError`, as well as `httpx` transport errors (`ConnectError`, `ReadError`, `ConnectTimeout`) are retryable [tests/gemini_retry_test.py:120-132, 160-175]().
- **Exponential Backoff**: Retries use an exponential backoff strategy with jitter, starting at `_DEFAULT_RETRY_DELAY` (1.0s) up to `_DEFAULT_MAX_RETRY_DELAY` (16.0s) [langextract/providers/gemini.py:47-48, 400-402]().
- **Max Retries**: Defaults to `_DEFAULT_MAX_RETRIES` (3 retries) [langextract/providers/gemini.py:46]().
- **SDK Retries**: The provider checks if the underlying GenAI SDK's `http_options` already configure retries and avoids double-retrying [langextract/providers/gemini.py:71-98]().

Sources: [langextract/providers/gemini.py:46-58, 400-402](), [tests/gemini_retry_test.py:60-188]()

## OpenAILanguageModel

The `OpenAILanguageModel` provider enables extraction using OpenAI's models or OpenAI-compatible endpoints.

### Configuration Requirements

**Authentication**:
- **Required**: `api_key` parameter [langextract/providers/openai.py:112,162]()
- **Optional**: `base_url` for custom endpoints (e.g., Azure OpenAI) [langextract/providers/openai.py:113,163]()
- **Optional**: `organization` for organization-scoped API access [langextract/providers/openai.py:114,164]()

### Key Features

**JSON Response Format**: When `format_type=FormatType.JSON`, the provider automatically sets `response_format={"type": "json_object"}` and adds a system message [langextract/providers/openai.py:185-188]().
- No code fences in output (`requires_fence_output` returns `False`) [langextract/providers/openai.py:99-106]()
- System message: "You are a helpful assistant that responds in JSON format." [langextract/providers/openai.py:186-188]()

**Parallel Processing**: Supports concurrent API calls via `max_workers` parameter (default: 10) [langextract/providers/openai.py:115,157]().

**Batch API**: Supports the OpenAI Batch API for processing up to 50,000 requests per job with a 24-hour completion window [langextract/providers/openai_batch.py:34-44, 79]().

**OpenAI Parameter Flow and Normalization**

```mermaid
graph TB
    Constructor["Constructor Parameters<br/>+ Runtime infer() kwargs"]

    MergeKwargs["merge_kwargs()<br/>(langextract/core/base_model.py)"]

    Normalize["_normalize_reasoning_params()<br/>reasoning_effort → reasoning: {effort: ...}"]

    BuildConfig["_build_chat_completions_params()<br/>• temperature<br/>• max_tokens<br/>• top_p<br/>• response_format"]

    AddMessages["Add Messages<br/>System message if JSON/YAML<br/>User message with prompt"]

    OpenAIAPI["openai.OpenAI<br/>chat.completions.create()"]

    Constructor --> MergeKwargs
    MergeKwargs --> Normalize
    Normalize --> BuildConfig
    BuildConfig --> AddMessages
    AddMessages --> OpenAIAPI
```

Sources: [langextract/providers/openai.py:117-268](), [tests/test_kwargs_passthrough.py:128-151](), [langextract/providers/openai_batch.py:52-82]()

## OllamaLanguageModel

The `OllamaLanguageModel` provider enables extraction using local Ollama models.

### Configuration Requirements

**Server Connection**:
- **Default**: `http://localhost:11434` [langextract/providers/ollama.py:105]()
- **Custom**: Specify via `model_url` or `base_url` parameter [langextract/providers/ollama.py:194-195]()

**Authentication**: Supports `api_key` for proxied instances [langextract/providers/ollama.py:167](). Configurable via `_auth_header` (default "Authorization") and `_auth_scheme` (default "Bearer") [langextract/providers/ollama.py:168-169]().

### Format Handler Configuration

Ollama uses a pre-configured `FormatHandler` for consistent JSON output [langextract/providers/ollama.py:133-139]():

```python
OLLAMA_FORMAT_HANDLER = fh.FormatHandler(
    format_type=data.FormatType.JSON,
    use_wrapper=True,
    wrapper_key=None,
    use_fences=False,
    strict_fences=False,
)
```

**Ollama Parameter Organization**

```mermaid
graph TB
    Constructor["Constructor Parameters<br/>+ Runtime infer() kwargs"]

    MergeKwargs["merge_kwargs()<br/>(langextract/core/base_model.py)"]

    Split["Split Parameters"]

    TopLevel["Top-level Parameters<br/>• model<br/>• prompt<br/>• system<br/>• format"]

    Options["options dict<br/>• temperature<br/>• seed<br/>• num_predict<br/>• keep_alive<br/>• num_ctx"]

    OllamaAPI["POST /api/generate<br/>(langextract/providers/ollama.py)"]

    Constructor --> MergeKwargs
    MergeKwargs --> Split
    Split --> TopLevel
    Split --> Options
    TopLevel --> OllamaAPI
    Options --> OllamaAPI
```

Sources: [langextract/providers/ollama.py:105-139, 278-454](), [tests/inference_test.py:90-162]()

### Supported Parameters

- `temperature`: Sampling temperature (default: 0.1) [langextract/providers/ollama.py:106]()
- `num_ctx`: Context window size (default: 2048) [langextract/providers/ollama.py:109]()
- `keep_alive`: Model keep-alive duration (default: 5 minutes) [langextract/providers/ollama.py:108]()
- `num_predict`: Mapped from `max_output_tokens` [langextract/providers/ollama.py:408]()

Sources: [langextract/providers/ollama.py:105-109](), [tests/test_kwargs_passthrough.py:255-428]()

---

# Page: Provider Registration and Resolution

# Provider Registration and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/factory.py](langextract/factory.py)
- [langextract/plugins.py](langextract/plugins.py)
- [langextract/providers/__init__.py](langextract/providers/__init__.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [langextract/providers/router.py](langextract/providers/router.py)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/provider_plugin_test.py](tests/provider_plugin_test.py)
- [tests/registry_test.py](tests/registry_test.py)

</details>





## Purpose and Scope

This document describes the provider registration and resolution system in LangExtract, which maps model identifiers to provider implementation classes. The system supports both built-in providers and extensible plugin providers through pattern-based routing with priority resolution.

For information about implementing custom providers, see [Creating Custom Providers](4.3). For details on the built-in provider implementations, see [Built-in Providers](4.1). For configuration of providers after resolution, see [Provider Configuration](4.5).

**Sources:** [langextract/providers/router.py:1-230](), [langextract/providers/__init__.py:1-159]()

---

## Core Architecture

The provider system consists of three main components: a registration system that accepts provider patterns, a routing system that matches model IDs to providers, and a caching layer that optimizes repeated resolutions.

### Registration Entry Structure

The router maintains a list of `_Entry` objects that encapsulate provider registration information:

```python
@dataclasses.dataclass(frozen=True, slots=True)
class _Entry:
  """Registry entry for a provider."""

  patterns: tuple[re.Pattern[str], ...]
  loader: typing.Callable[[], type[base_model.BaseLanguageModel]]
  priority: int
```

**Key Fields:**
- `patterns`: Compiled regex patterns that match model IDs [langextract/providers/router.py:44]().
- `loader`: Deferred function that returns the provider class when called [langextract/providers/router.py:45]().
- `priority`: Integer priority value (higher wins conflicts) [langextract/providers/router.py:46]().

The global registry state consists of:
- `_entries`: List of all registered entries [langextract/providers/router.py:49]().
- `_entry_keys`: Set for deduplication tracking `(provider_id, patterns, priority)` tuples [langextract/providers/router.py:50-52]().

**Sources:** [langextract/providers/router.py:40-53]()

---

## Registration Mechanisms

### Built-in Provider Registration

Built-in providers use lazy registration to defer imports until needed. This approach enables re-registration after `clear()` operations and avoids circular dependencies by not importing provider modules during router initialization [langextract/providers/router.py:15-19]().

```mermaid
flowchart TB
    BUILTIN_CONFIG["builtin_registry.BUILTIN_PROVIDERS<br/>list of config dicts"]
    LOAD_BUILTINS["load_builtins_once()"]
    REGISTER_LAZY["router.register_lazy()"]
    ENTRY["_Entry added to _entries"]
    LOADER["Loader function:<br/>importlib.import_module<br/>+ getattr"]
    
    BUILTIN_CONFIG -->|"Iterate configs"| LOAD_BUILTINS
    LOAD_BUILTINS -->|"For each config"| REGISTER_LAZY
    REGISTER_LAZY -->|"patterns, target, priority"| ENTRY
    ENTRY -->|"Creates deferred"| LOADER
    
    LOADER -.->|"Only when resolve() called"| IMPORT["Import module<br/>Get class"]
```

**Diagram: Built-in Provider Lazy Registration Flow**

**Sources:** [langextract/providers/__init__.py:49-72](), [langextract/providers/router.py:83-106]()

#### Registration Process

The `load_builtins_once()` function iterates through `builtin_registry.BUILTIN_PROVIDERS` [langextract/providers/__init__.py:55-72](). Built-in patterns and priorities are centralized in `langextract.providers.patterns` to ensure consistency across the framework [langextract/providers/patterns.py:1-65]().

| Config Field | Type | Purpose |
|--------------|------|---------|
| `patterns` | `tuple[str, ...]` | Regex patterns for model ID matching |
| `target` | `str` | Import path in format `"module.path:ClassName"` |
| `priority` | `int` | Resolution priority (Default: 10) |

**Sources:** [langextract/providers/builtin_registry.py:35-51](), [langextract/providers/patterns.py:1-65]()

### Plugin Provider Registration

Plugins are discovered via Python entry points in the `langextract.providers` group using `importlib.metadata` [langextract/providers/__init__.py:102-130]().

```mermaid
flowchart TB
    LOAD_PLUGINS["load_plugins_once()"]
    ENV_CHECK{{"LANGEXTRACT_DISABLE_PLUGINS<br/>environment variable?"}}
    ENTRY_POINTS["metadata.entry_points()"]
    SELECT["eps.select(group='langextract.providers')"]
    
    LOAD_PLUGINS --> ENV_CHECK
    ENV_CHECK -->|"Set to 1/true/yes"| SKIP["Skip plugin loading"]
    ENV_CHECK -->|"Not set"| ENTRY_POINTS
    
    ENTRY_POINTS --> SELECT
    SELECT -->|"For each entry_point"| LOAD["entry_point.load()"]
    
    LOAD -->|"Success"| CHECK_METHOD{{"Has get_model_patterns()?"}}
    LOAD -->|"ImportError/Exception"| LOG_WARNING["Log warning,<br/>continue"]
    
    CHECK_METHOD -->|"Yes"| GET_PATTERNS["Call get_model_patterns()"]
    CHECK_METHOD -->|"No (legacy)"| REGISTER_DIRECT["Use @register decorator<br/>from plugin code"]
    
    GET_PATTERNS --> REGISTER_LOOP["For each pattern:<br/>router.register(pattern, priority)"]
    REGISTER_LOOP --> COMPLETE["Plugin registered"]
    REGISTER_DIRECT --> COMPLETE
```

**Diagram: Plugin Discovery and Registration Flow**

**Sources:** [langextract/providers/__init__.py:74-143](), [tests/provider_plugin_test.py:73-117]()

#### Discovery Details

The system allows disabling plugins via the `LANGEXTRACT_DISABLE_PLUGINS` environment variable [langextract/providers/__init__.py:83-84](). Plugin providers default to a priority of 20, allowing them to override standard built-in providers (priority 10) [langextract/providers/__init__.py:126-129]().

### Direct Registration with Decorator

The `@router.register()` decorator provides immediate registration for classes, typically used in plugin modules or testing [langextract/providers/router.py:108-135]().

```python
@router.register(r"^custom-model", priority=50)
class CustomProvider(BaseLanguageModel):
    ...
```

**Sources:** [langextract/providers/router.py:108-135](), [tests/factory_test.py:77-78]()

---

## Resolution Process

### Resolution by Model ID

The `router.resolve(model_id: str)` function implements priority-based pattern matching [langextract/providers/router.py:138-167]().

```mermaid
flowchart TB
    RESOLVE["router.resolve(model_id)"]
    CACHE_CHECK{{"Result in<br/>@lru_cache?"}}
    SORTED["Sort _entries by priority<br/>(highest first)"]
    
    RESOLVE --> CACHE_CHECK
    CACHE_CHECK -->|"Yes"| RETURN_CACHED["Return cached class"]
    CACHE_CHECK -->|"No"| SORTED
    
    SORTED --> ITERATE["Iterate sorted entries"]
    ITERATE --> MATCH{{"Any pattern.search(model_id)?"}}
    
    MATCH -->|"Yes"| LOAD_CLASS["Call entry.loader()"]
    MATCH -->|"No, continue"| ITERATE
    ITERATE -->|"No more entries"| ERROR["Raise InferenceConfigError"]
    
    LOAD_CLASS --> CACHE_STORE["Store in LRU cache"]
    CACHE_STORE --> RETURN["Return provider class"]
```

**Diagram: Model ID Resolution Algorithm**

**Sources:** [langextract/providers/router.py:138-167]()

### Resolution by Provider Name

The `router.resolve_provider(provider_name: str)` function allows explicit provider selection by name (e.g., "gemini") or class name (e.g., "GeminiLanguageModel") [langextract/providers/router.py:169-215]().

```mermaid
flowchart TB
    RESOLVE_PROVIDER["router.resolve_provider(provider_name)"]
    CACHE_CHECK{{"Result in<br/>@lru_cache?"}}
    
    RESOLVE_PROVIDER --> CACHE_CHECK
    CACHE_CHECK -->|"Yes"| RETURN_CACHED["Return cached class"]
    CACHE_CHECK -->|"No"| EXACT_MATCH["Check for exact pattern match:<br/>^escaped_name$"]
    
    EXACT_MATCH -->|"Found"| LOAD1["Load and return"]
    EXACT_MATCH -->|"Not found"| PARTIAL_MATCH["Check class name contains<br/>provider_name"]
    
    PARTIAL_MATCH -->|"Found"| LOAD2["Load and return"]
    PARTIAL_MATCH -->|"Not found"| CASE_INSENSITIVE["Try case-insensitive<br/>pattern match"]
    
    CASE_INSENSITIVE -->|"Found"| LOAD3["Load and return"]
    CASE_INSENSITIVE -->|"Not found"| ERROR["Raise InferenceConfigError"]
    
    LOAD1 --> CACHE_STORE["Store in LRU cache"]
    LOAD2 --> CACHE_STORE
    LOAD3 --> CACHE_STORE
    CACHE_STORE --> RETURN["Return provider class"]
```

**Diagram: Provider Name Resolution Algorithm**

**Sources:** [langextract/providers/router.py:169-215]()

---

## Factory Integration and Data Flow

The `langextract.factory.create_model` function acts as the primary consumer of the router. It ensures providers are loaded before resolution [langextract/factory.py:155-156]().

```mermaid
sequenceDiagram
    participant User
    participant Factory as langextract.factory.create_model
    participant Providers as langextract.providers
    participant Router as langextract.providers.router
    participant Class as ProviderClass

    User->>Factory: create_model(ModelConfig(model_id="gpt-4o"))
    Factory->>Providers: load_builtins_once()
    Factory->>Providers: load_plugins_once()
    Factory->>Router: resolve("gpt-4o")
    Router->>Router: Sort entries by priority
    Router->>Router: Match "^gpt-4" pattern
    Router->>Class: Call entry.loader()
    Class-->>Router: return OpenAIProvider
    Router-->>Factory: return OpenAIProvider
    Factory->>Factory: _kwargs_with_environment_defaults()
    Factory->>Class: Instantiate(api_key, model_id)
    Class-->>Factory: instance
    Factory-->>User: return model instance
```

**Diagram: Model Creation and Resolution Data Flow**

**Sources:** [langextract/factory.py:106-188](), [langextract/factory.py:56-103]()

---

## Caching and Performance

Resolution functions use `@functools.lru_cache(maxsize=128)` to minimize pattern matching overhead for repeated extractions [langextract/providers/router.py:138, 169]().

**Cache Invalidation:**
The `router.clear()` function resets registry state and clears all caches, primarily used for testing [langextract/providers/router.py:217-224]().

| Variable | Type | Purpose |
|----------|------|---------|
| `_entries` | `list[_Entry]` | Ordered list of registered providers [langextract/providers/router.py:49]() |
| `_entry_keys` | `set[tuple]` | Deduplication tracking set [langextract/providers/router.py:50]() |

**Sources:** [langextract/providers/router.py:49-53, 217-224]()

## Error Handling

- **Resolution Failures**: If no provider matches, an `exceptions.InferenceConfigError` is raised listing all available patterns [langextract/providers/router.py:161-167]().
- **Instantiation Failures**: Errors during provider `__init__` are wrapped in `exceptions.InferenceConfigError` [langextract/factory.py:184-187]().
- **Plugin Errors**: Failures during plugin loading are logged as warnings but do not halt the system [langextract/providers/__init__.py:134-137]().

**Sources:** [langextract/factory.py:163-187](), [langextract/providers/router.py:161-167]()

---

# Page: Creating Custom Providers

# Creating Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom_provider_plugin/README.md](examples/custom_provider_plugin/README.md)
- [examples/custom_provider_plugin/langextract_provider_example/__init__.py](examples/custom_provider_plugin/langextract_provider_example/__init__.py)
- [examples/custom_provider_plugin/langextract_provider_example/provider.py](examples/custom_provider_plugin/langextract_provider_example/provider.py)
- [examples/custom_provider_plugin/langextract_provider_example/schema.py](examples/custom_provider_plugin/langextract_provider_example/schema.py)
- [examples/custom_provider_plugin/pyproject.toml](examples/custom_provider_plugin/pyproject.toml)
- [scripts/create_provider_plugin.py](scripts/create_provider_plugin.py)
- [skills/langextract-usage/README.md](skills/langextract-usage/README.md)
- [skills/langextract-usage/SKILL.md](skills/langextract-usage/SKILL.md)
- [skills/langextract-usage/examples/basic_extraction.py](skills/langextract-usage/examples/basic_extraction.py)
- [skills/langextract-usage/examples/multiple_documents.py](skills/langextract-usage/examples/multiple_documents.py)
- [skills/langextract-usage/examples/relationship_extraction.py](skills/langextract-usage/examples/relationship_extraction.py)
- [skills/langextract-usage/references/prompt-validation.md](skills/langextract-usage/references/prompt-validation.md)
- [tests/create_provider_plugin_test.py](tests/create_provider_plugin_test.py)

</details>



This document covers the step-by-step process for creating custom language model providers that extend LangExtract with new model backends. Custom providers enable LangExtract to support any language model API or local inference engine through a plugin architecture.

For information about using existing built-in providers (Gemini, OpenAI, Ollama), see [Built-in Providers](#4.1). For details about the overall provider system architecture, see [Provider System](#3.2).

## Provider Architecture Overview

LangExtract uses a registry-based provider system that automatically discovers and maps model IDs to provider implementations. The system uses a **router pattern** with **automatic discovery** `[examples/custom_provider_plugin/README.md:45-50]()`.

### Provider Registration and Discovery Flow

The following diagram illustrates how a user-provided `model_id` is resolved to a specific provider class and instance.

**Model Resolution and Instantiation Flow**
```mermaid
graph TD
    subgraph "User_Code"
        A["lx.extract()"] --> B["model_id='mymodel-3b'"]
    end
    
    subgraph "LangExtract_Core"
        B --> C["factory.create_model()"]
        C --> D["router.resolve()"]
        D --> E["Pattern Matching"]
        E --> F["Provider Class"]
        F --> G["Provider Instance"]
    end
    
    subgraph "Plugin_Discovery"
        H["pip install langextract-myprovider"] --> I["pyproject.toml"]
        I --> J["entry-points.'langextract.providers'"]
        J --> K["load_plugins_once()"]
        K --> L["@router.register decorator"]
        L --> M["Registry Patterns"]
    end
    
    subgraph "Provider_Implementation"
        N["MyProviderLanguageModel"] --> O["BaseLanguageModel"]
        N --> P["infer() method"]
        N --> Q["get_schema_class()"]
    end
    
    M --> E
    F --> N
    G --> P
```
Sources: `[examples/custom_provider_plugin/README.md:34-52]()`, `[examples/custom_provider_plugin/langextract_provider_example/provider.py:31-35]()`, `[examples/custom_provider_plugin/README.md:188-192]()`

### Plugin Package Structure

Custom providers are typically structured as independent Python packages that utilize entry points for discovery.

**Package Layout and Entry Point Mapping**
```mermaid
graph TD
    subgraph "External_Plugin_Package"
        A["langextract-myprovider/"] --> B["pyproject.toml"]
        A --> C["README.md"]
        A --> E["langextract_myprovider/"]
        
        E --> F["__init__.py"]
        E --> G["provider.py"]
        E --> H["schema.py"]
        
        B --> I["[project.entry-points.'langextract.providers']"]
        I --> J["myprovider = 'langextract_myprovider.provider:MyProviderLanguageModel'"]
        
        G --> L["@router.register()"]
        G --> M["class MyProviderLanguageModel"]
        H --> N["class MyProviderSchema"]
    end
    
    subgraph "Discovery_Process"
        O["Entry Point Discovery"] --> J
        J --> P["Dynamic Import"]
        P --> L
        L --> Q["Registry Registration"]
    end
```
Sources: `[examples/custom_provider_plugin/README.md:13-24]()`, `[scripts/create_provider_plugin.py:76-103]()`, `[examples/custom_provider_plugin/README.md:45-50]()`

## Creation Approaches

### External Plugin (Recommended)
External plugins are separate packages that extend LangExtract. They are auto-discovered using Python entry points, allowing for independent updates without modifying the core library `[skills/langextract-usage/references/providers.md]()`.

### Built-in Provider
These ship directly with `langextract`. Some, like Gemini and Ollama, are core providers `[skills/langextract-usage/references/providers.md]()`, while others like OpenAI require optional dependencies `[skills/langextract-usage/references/providers.md]()`.

## External Plugin Creation Process

### Automated Generation
The fastest way to create a provider is using the [provider plugin generator script](../../scripts/create_provider_plugin.py) `[examples/custom_provider_plugin/README.md:7-11]()`:

```bash
python scripts/create_provider_plugin.py MyProvider --with-schema
```
This script automates the creation of the package structure, `pyproject.toml`, and boilerplate implementation `[scripts/create_provider_plugin.py:16-33]()`.

### Step 1: Entry Point Configuration
The `pyproject.toml` must define the entry point under the `langextract.providers` group. This allows `langextract` to find the provider class during lazy loading.

```toml
[project.entry-points."langextract.providers"]
myprovider = "langextract_myprovider.provider:MyProviderLanguageModel"
```
Sources: `[examples/custom_provider_plugin/pyproject.toml:33-34]()`, `[examples/custom_provider_plugin/README.md:45-50]()`

### Step 2: Provider Implementation
The provider must inherit from `base_model.BaseLanguageModel` `[examples/custom_provider_plugin/langextract_provider_example/provider.py:35]()` and be decorated with `@router.register()` to define which model ID patterns it handles `[examples/custom_provider_plugin/langextract_provider_example/provider.py:31-33]()`.

```python
from langextract.core import base_model
from langextract.providers import router

@router.register(r'^mymodel')
class MyProviderLanguageModel(base_model.BaseLanguageModel):
    def __init__(self, model_id: str, api_key: str = None, **kwargs):
        super().__init__()
        self.model_id = model_id
        # Initialize client
        
    def infer(self, batch_prompts, **kwargs):
        for prompt in batch_prompts:
            # result = self.client.generate(prompt)
            yield [lx.types.ScoredOutput(score=1.0, output=result)]
```
Sources: `[examples/custom_provider_plugin/langextract_provider_example/provider.py:31-184]()`, `[examples/custom_provider_plugin/README.md:34-43]()`

## Schema Support Integration

Providers can optionally implement custom schemas for structured output. This is useful when a backend supports native JSON mode or specific grammar constraints.

### Schema Architecture Flow
The flow involves converting examples into a provider-specific configuration that is applied before inference.

**Schema to Provider Configuration Flow**
```mermaid
graph LR
    subgraph "Schema_Creation"
        A["examples_data"] --> B["Schema.from_examples()"]
        B --> C["schema_instance"]
    end
    
    subgraph "Provider_Integration"
        C --> D["schema.to_provider_config()"]
        D --> E["provider_kwargs"]
        E --> F["Provider.__init__(**kwargs)"]
        F --> G["Provider.apply_schema()"]
    end
    
    subgraph "Inference_Flow"
        G --> H["Provider.infer()"]
        H --> I["API Call with Schema"]
        I --> J["Structured Output"]
    end
    
    subgraph "Schema_Classes"
        K["BaseSchema"] --> L["MyProviderSchema"]
        L --> M["from_examples()"]
        L --> N["to_provider_config()"]
        L --> O["requires_raw_output"]
    end
    
    B --> M
    D --> N
```
Sources: `[examples/custom_provider_plugin/README.md:58-81]()`, `[examples/custom_provider_plugin/langextract_provider_example/schema.py:25-154]()`

### Implementing the Schema
1.  **Define Schema**: Create a class inheriting from `core_schema.BaseSchema` `[examples/custom_provider_plugin/langextract_provider_example/schema.py:25]()`.
2.  **Implement `from_examples`**: Analyze `lx.data.ExampleData` to build a schema dictionary `[examples/custom_provider_plugin/langextract_provider_example/schema.py:52-122]()`.
3.  **Implement `to_provider_config`**: Return a dictionary of kwargs (e.g., `response_schema`) that the provider's `__init__` or `apply_schema` will receive `[examples/custom_provider_plugin/langextract_provider_example/schema.py:124-144]()`.
4.  **Implement `requires_raw_output`**: Return `True` if the provider emits raw JSON/YAML without markdown fences `[examples/custom_provider_plugin/langextract_provider_example/schema.py:147-154]()`.
5.  **Link to Provider**: In the provider class, implement `get_schema_class()` to return the custom schema class `[examples/custom_provider_plugin/langextract_provider_example/provider.py:106-116]()`.

Sources: `[examples/custom_provider_plugin/langextract_provider_example/schema.py:25-154]()`, `[examples/custom_provider_plugin/langextract_provider_example/provider.py:106-142]()`

## Testing and Distribution

### Manual Testing
During development, you can manually import the provider to trigger registration if it is not yet installed as an entry point. Use `lx.providers.load_plugins_once()` to force discovery in test environments `[tests/create_provider_plugin_test.py:142-143]()`.

### Distribution
| Step | Action |
| :--- | :--- |
| **Local Install** | `pip install -e .` in the plugin directory `[examples/custom_provider_plugin/README.md:108]()`. |
| **Build** | `python -m build` to create sdist and wheel `[examples/custom_provider_plugin/README.md:202]()`. |
| **Publish** | `twine upload dist/*` to PyPI `[examples/custom_provider_plugin/README.md:205]()`. |

Sources: `[examples/custom_provider_plugin/README.md:101-112]()`, `[examples/custom_provider_plugin/README.md:193-206]()`

---

# Page: Community Provider Registry

# Community Provider Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-community-providers.yaml](.github/workflows/validate-community-providers.yaml)
- [COMMUNITY_PROVIDERS.md](COMMUNITY_PROVIDERS.md)
- [scripts/validate_community_providers.py](scripts/validate_community_providers.py)

</details>



This page documents the Community Provider Registry system that maintains a curated list of third-party provider plugins for LangExtract. The registry enables community members to publish and discover extensions that add support for additional language model backends beyond the built-in providers.

For information about built-in providers (Gemini, OpenAI, Ollama), see [Built-in Providers](#4.1). For creating your own custom provider plugin, see [Creating Custom Providers](#4.3). For the technical details of how providers are discovered and registered, see [Provider Registration and Resolution](#4.2).

## Registry Overview

The Community Provider Registry is maintained as a structured table in [COMMUNITY_PROVIDERS.md:10-18]() at the repository root. This file serves as the canonical listing of community-maintained provider plugins, providing package information, maintainer contacts, and documentation links for each registered plugin.

```mermaid
graph TB
    subgraph "Registry Sources"
        REGISTRY["COMMUNITY_PROVIDERS.md<br/>Markdown table"]
        PYPI["PyPI Packages<br/>langextract-* namespace"]
        GITHUB["GitHub Repositories<br/>Plugin source code"]
        ISSUES["LangExtract Issues<br/>Tracking and feedback"]
    end
    
    subgraph "Developer Workflow"
        DEVELOP["Plugin Development"]
        PUBLISH["Publish to PyPI"]
        ISSUE["Create tracking issue"]
        PR["Submit PR to registry"]
    end
    
    subgraph "Validation System"
        SCRIPT["validate_community_providers.py"]
        WORKFLOW["validate-community-providers.yaml<br/>GitHub Actions"]
        CHECKS["Automated Checks<br/>• Format validation<br/>• Pattern matching<br/>• Duplicate detection<br/>• Sorting verification"]
    end
    
    subgraph "User Discovery"
        BROWSE["Browse registry table"]
        REVIEW["Review code & feedback"]
        INSTALL["pip install plugin"]
        ENTRYPOINT["Entry point discovery<br/>langextract.providers group"]
    end
    
    DEVELOP --> PUBLISH
    DEVELOP --> GITHUB
    PUBLISH --> PYPI
    ISSUE --> ISSUES
    PR --> REGISTRY
    
    REGISTRY --> SCRIPT
    SCRIPT --> WORKFLOW
    WORKFLOW --> CHECKS
    
    CHECKS -.->|"Pass"| REGISTRY
    CHECKS -.->|"Fail"| PR
    
    REGISTRY --> BROWSE
    GITHUB --> REVIEW
    ISSUES --> REVIEW
    BROWSE --> INSTALL
    PYPI --> INSTALL
    INSTALL --> ENTRYPOINT
```

**Diagram: Community Provider Registry Ecosystem**

The registry acts as a discovery mechanism connecting plugin developers with users, while automated validation ensures consistency and quality standards.

Sources: [COMMUNITY_PROVIDERS.md:1-53](), [scripts/validate_community_providers.py:1-209]()

## Registry Table Structure

The registry uses a six-column Markdown table format with strict structural requirements enforced by automated validation.

### Column Specifications

| Column | Purpose | Validation Rules | Example |
|--------|---------|------------------|---------|
| **Plugin Name** | Human-readable identifier | Non-empty, case-insensitive uniqueness, alphabetical sorting | `AWS Bedrock` |
| **PyPI Package** | Package installation name | Backtick-wrapped, lowercase normalized, must start with `langextract-` | `` `langextract-bedrock` `` |
| **Maintainer** | GitHub profile link(s) | Markdown link(s) to GitHub profile(s), comma-separated if multiple | `[@andyxhadji](https://github.com/andyxhadji)` |
| **GitHub Repo** | Source repository | Markdown link to GitHub repository | `[andyxhadji/langextract-bedrock](https://github.com/andyxhadji/langextract-bedrock)` |
| **Description** | Plugin capabilities | Minimum 10 characters | `AWS Bedrock provider for LangExtract, supports all models & inference profiles` |
| **Issue Link** | Tracking issue | Markdown link to LangExtract repository issue | `[#148](https://github.com/google/langextract/issues/148)` |

Sources: [COMMUNITY_PROVIDERS.md:11-18](), [scripts/validate_community_providers.py:25-50]()

### Table Boundaries

The registry table is delimited by two markers that the validation system uses to locate plugin entries:

```mermaid
graph LR
    HEADER["| Plugin Name | PyPI Package |<br/>HEADER_ANCHOR"]
    SEPARATOR["|----|----| separator row"]
    ROWS["Plugin entries<br/>One row per plugin"]
    MARKER["<!-- ADD NEW PLUGINS ABOVE THIS LINE --><br/>END_MARKER"]
    
    HEADER --> SEPARATOR
    SEPARATOR --> ROWS
    ROWS --> MARKER
```

**Diagram: Registry Table Structure**

New plugin entries must be inserted between the separator row and the `END_MARKER` comment [COMMUNITY_PROVIDERS.md:18](). The validation script locates these boundaries using the constants `HEADER_ANCHOR` and `END_MARKER` [scripts/validate_community_providers.py:25-26]().

Sources: [COMMUNITY_PROVIDERS.md:10-18](), [scripts/validate_community_providers.py:53-62]()

## Plugin Naming Conventions

### PyPI Package Naming

Community provider packages must follow PEP 503 normalization rules and use the `langextract-` prefix for discoverability:

**Recommended format**: `langextract-provider-<name>` or `langextract-<backend-name>`

**Examples**:
- `langextract-bedrock` (AWS Bedrock provider)
- `langextract-litellm` (LiteLLM provider)
- `langextract-llamacpp` (Llama.cpp provider)

The validation system normalizes package names by converting to lowercase and replacing runs of `[-_.]` with single hyphens [scripts/validate_community_providers.py:48-50](). This normalization is used for duplicate detection to prevent registration of packages that differ only in capitalization or separator style.

### Pattern Matching

The validation script uses regular expressions to enforce format requirements:

```mermaid
graph TB
    subgraph "Pattern Definitions"
        PYPI_PATTERN["PYPI_NORMALIZED<br/>`[a-z0-9]([\\-_.]?[a-z0-9]+)*`"]
        GH_USER["GH_USER_LINK<br/>\\[@username\\]\\(https://github.com/username\\)"]
        GH_REPO["GH_REPO_LINK<br/>\\[text\\]\\(https://github.com/org/repo\\)"]
        ISSUE_PATTERN["LANGEXTRACT_ISSUE_LINK<br/>\\[#123\\]\\(https://github.com/google/langextract/issues/\\d+\\)"]
    end
    
    subgraph "Validation Rules"
        PYPI_CHECK["PyPI package must be<br/>backticked and normalized"]
        PREFIX_CHECK["Must start with<br/>langextract-"]
        USER_CHECK["Maintainer must be<br/>GitHub profile link(s)"]
        REPO_CHECK["Repo must be<br/>GitHub markdown link"]
        ISSUE_TARGET_CHECK["Issue must point to<br/>LangExtract repository"]
    end
    
    PYPI_PATTERN --> PYPI_CHECK
    PYPI_PATTERN --> PREFIX_CHECK
    GH_USER --> USER_CHECK
    GH_REPO --> REPO_CHECK
    ISSUE_PATTERN --> ISSUE_TARGET_CHECK
```

**Diagram: Validation Pattern Hierarchy**

Sources: [scripts/validate_community_providers.py:29-44](), [COMMUNITY_PROVIDERS.md:29]()

## Submission Process

### Prerequisites Checklist

Before submitting a plugin to the registry, developers must complete these requirements from [COMMUNITY_PROVIDERS.md:28-35]():

```mermaid
graph TB
    START["Plugin Development Complete"] --> PYPI_NAME{"PyPI name starts<br/>with langextract-?"}
    PYPI_NAME -->|No| FIX_NAME["Update package name"]
    FIX_NAME --> PYPI_NAME
    PYPI_NAME -->|Yes| PUBLISH{"Package published<br/>to PyPI?"}
    
    PUBLISH -->|No| PUB_PKG["Publish package"]
    PUB_PKG --> PUBLISH
    PUBLISH -->|Yes| ISSUE{"Tracking issue<br/>created?"}
    
    ISSUE -->|No| CREATE_ISSUE["Create issue in<br/>google/langextract"]
    CREATE_ISSUE --> ISSUE
    ISSUE -->|Yes| DESC{"Description<br/>≥10 chars?"}
    
    DESC -->|No| WRITE_DESC["Write detailed<br/>description"]
    WRITE_DESC --> DESC
    DESC -->|Yes| REPO{"Public GitHub<br/>repo available?"}
    
    REPO -->|No| PUBLISH_REPO["Publish source code"]
    PUBLISH_REPO --> REPO
    REPO -->|Yes| READY["Ready to submit PR"]
    
    READY --> FORMAT["Format table row"]
    FORMAT --> INSERT["Insert above marker"]
    INSERT --> SORT["Alphabetize by<br/>Plugin Name"]
    SORT --> PR["Submit Pull Request"]
```

**Diagram: Plugin Submission Workflow**

Sources: [COMMUNITY_PROVIDERS.md:28-35]()

### Row Template

The registry provides a copy-paste template for new entries [COMMUNITY_PROVIDERS.md:22-26]():

```markdown
| Your Plugin | `langextract-provider-yourname` | [@yourhandle](https://github.com/yourhandle) | [yourorg/yourrepo](https://github.com/yourorg/yourrepo) | Brief description (min 10 chars) | [#456](https://github.com/google/langextract/issues/456) |
```

**Critical**: New rows must be inserted **above** the `<!-- ADD NEW PLUGINS ABOVE THIS LINE -->` marker [COMMUNITY_PROVIDERS.md:18]() and sorted alphabetically by plugin name to pass validation.

### Tracking Issue Requirements

Each plugin must have a dedicated tracking issue in the LangExtract repository [COMMUNITY_PROVIDERS.md:34](). This issue serves multiple purposes:

1.  **Integration Feedback**: Users report compatibility issues and request features
2.  **Community Support**: Thumbs-up reactions indicate community interest
3.  **Discussion Thread**: Maintainers coordinate with LangExtract core team
4.  **Visibility**: Listed plugins gain exposure through issue activity

The validation system enforces that issue links point to the `google/langextract` repository [scripts/validate_community_providers.py:38-40](), [scripts/validate_community_providers.py:146-150]().

Sources: [COMMUNITY_PROVIDERS.md:22-35](), [scripts/validate_community_providers.py:38-40]()

## Automated Validation System

### Validation Script Architecture

The validation system is implemented in [scripts/validate_community_providers.py:1-209]() and runs automatically on every pull request that modifies the registry.

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["__main__<br/>validate_community_providers.py"]
        FILE_CHECK{"COMMUNITY_PROVIDERS.md<br/>exists?"}
    end
    
    subgraph "Parsing Phase"
        READ["read_text encoding='utf-8'"]
        FIND_BOUNDS["find_table_bounds<br/>Search for HEADER_ANCHOR<br/>and END_MARKER"]
        PARSE_ROWS["parse_row<br/>Split on '|' delimiter<br/>Extract 6 columns"]
    end
    
    subgraph "Validation Checks"
        PRESENCE["Column Presence<br/>All 6 columns required"]
        FORMAT["Format Validation<br/>Regex pattern matching"]
        PREFIX["PyPI Prefix Check<br/>Must start with langextract-"]
        LENGTH["Description Length<br/>Minimum 10 characters"]
        ISSUE_TARGET["Issue Link Target<br/>Must point to LangExtract repo"]
    end
    
    subgraph "Deduplication"
        NORMALIZE["normalize_pypi<br/>PEP 503 normalization"]
        NAME_DUPE["Check duplicate names<br/>Case-insensitive"]
        PKG_DUPE["Check duplicate packages<br/>Normalized comparison"]
    end
    
    subgraph "Sorting"
        SORT_CHECK["Alphabetical Order<br/>Case-insensitive by Plugin Name"]
    end
    
    subgraph "Output"
        ERRORS["Collect errors list"]
        WARNINGS["Collect warnings list"]
        REPORT["print_report<br/>Format error messages"]
        EXIT["sys.exit 0 if ok else 1"]
    end
    
    MAIN --> FILE_CHECK
    FILE_CHECK -->|Yes| READ
    FILE_CHECK -->|No| ERRORS
    READ --> FIND_BOUNDS
    FIND_BOUNDS --> PARSE_ROWS
    
    PARSE_ROWS --> PRESENCE
    PARSE_ROWS --> FORMAT
    PARSE_ROWS --> PREFIX
    PARSE_ROWS --> LENGTH
    PARSE_ROWS --> ISSUE_TARGET
    
    PRESENCE --> NORMALIZE
    FORMAT --> NORMALIZE
    PREFIX --> NORMALIZE
    LENGTH --> NORMALIZE
    ISSUE_TARGET --> NORMALIZE
    
    NORMALIZE --> NAME_DUPE
    NORMALIZE --> PKG_DUPE
    
    NAME_DUPE --> SORT_CHECK
    PKG_DUPE --> SORT_CHECK
    
    SORT_CHECK --> ERRORS
    ERRORS --> WARNINGS
    WARNINGS --> REPORT
    REPORT --> EXIT
```

**Diagram: validate_community_providers.py Execution Flow**

Sources: [scripts/validate_community_providers.py:1-209]()

### Validation Rules Implementation

The script performs several categories of validation, collecting errors that block merge and warnings that are informational:

#### Format Validation

| Check | Implementation | Error Condition | Line Reference |
|-------|----------------|-----------------|----------------|
| Column Count | `len(cols) != 6` | Row doesn't have exactly 6 columns | [scripts/validate_community_providers.py:105-107]() |
| PyPI Format | `re.fullmatch(PYPI_NORMALIZED, pypi)` | Package not backticked or malformed | [scripts/validate_community_providers.py:115-119]() |
| PyPI Prefix | `not pypi.strip('`').lower().startswith('langextract-')` | Missing `langextract-` prefix | [scripts/validate_community_providers.py:120-124]() |
| Maintainer Links | `re.fullmatch(GH_MULTI_USER, maint)` | Invalid GitHub profile link format | [scripts/validate_community_providers.py:126-130]() |
| Repository Link | `re.fullmatch(GH_REPO_LINK, repo)` | Not a GitHub repo markdown link | [scripts/validate_community_providers.py:132-136]() |
| Description Length | `len(desc) < MIN_DESC_LEN` | Description shorter than 10 characters | [scripts/validate_community_providers.py:138-141]() |
| Issue Link Target | `re.fullmatch(LANGEXTRACT_ISSUE_LINK, issue_link)` | Issue doesn't point to LangExtract repo | [scripts/validate_community_providers.py:146-150]() |

#### Duplicate Detection

The script normalizes identifiers before comparing to catch duplicates that differ only in formatting:

```python
# Plugin name comparison: case-insensitive
pn_key = r['plugin'].strip().casefold()

# PyPI package comparison: PEP 503 normalized
pk_key = normalize_pypi(r['pypi'])
```

The `normalize_pypi` function [scripts/validate_community_providers.py:48-50]() implements PEP 503 normalization by replacing runs of `[-_.]` with single hyphens and converting to lowercase.

Sources: [scripts/validate_community_providers.py:48-50](), [scripts/validate_community_providers.py:159-170]()

#### Alphabetical Sorting

The validation enforces alphabetical order to maintain a browsable registry:

```python
sorted_by_name = sorted(rows, key=lambda r: r['plugin'].casefold())
if [r['plugin'] for r in rows] != [r['plugin'] for r in sorted_by_name]:
    errors.append('Registry rows must be alphabetically sorted by Plugin Name.')
```

This check uses case-insensitive comparison [scripts/validate_community_providers.py:173-175]().

Sources: [scripts/validate_community_providers.py:173-175]()

### GitHub Actions Integration

The validation script runs automatically via GitHub Actions whenever the registry or validation script is modified [.github/workflows/validate-community-providers.yaml:1-44]().

```mermaid
graph LR
    subgraph "Trigger Events"
        PR["Pull Request"]
        PATHS["Modified Paths<br/>• COMMUNITY_PROVIDERS.md<br/>• validate_community_providers.py"]
    end
    
    subgraph "Workflow Steps"
        CHECKOUT["actions/checkout@v6"]
        PYTHON["setup-python@v6<br/>Python 3.11"]
        VALIDATE["Run validation script"]
    end
    
    subgraph "Outcomes"
        PASS["Exit 0: Checks pass"]
        FAIL["Exit 1: Validation errors"]
    end
    
    PR --> PATHS
    PATHS --> CHECKOUT
    CHECKOUT --> PYTHON
    PYTHON --> VALIDATE
    VALIDATE --> PASS
    VALIDATE --> FAIL
    
    PASS --> MERGE["PR can merge"]
    FAIL --> BLOCK["PR blocked"]
```

**Diagram: validate-community-providers.yaml Workflow**

The workflow configuration [.github/workflows/validate-community-providers.yaml:17-21]() specifies path filters to run only when relevant files change, and [.github/workflows/validate-community-providers.yaml:27-29]() uses concurrency groups to cancel in-progress runs when new commits are pushed.

Sources: [.github/workflows/validate-community-providers.yaml:1-44]()

## Safety and Security Guidelines

The registry includes a comprehensive safety disclaimer [COMMUNITY_PROVIDERS.md:41-53]() emphasizing that community plugins are independently developed and not vetted by the LangExtract team.

### Recommended User Due Diligence

The documentation advises users to perform these checks before installing plugins:

| Review Area | Actions | Documentation Reference |
|-------------|---------|------------------------|
| **Code Review** | Examine source code and dependencies on GitHub | [COMMUNITY_PROVIDERS.md:47]() |
| **Community Feedback** | Read issues and discussions for user experiences | [COMMUNITY_PROVIDERS.md:48]() |
| **Maintainer Verification** | Check for active maintenance and responsive support | [COMMUNITY_PROVIDERS.md:49]() |
| **Safe Testing** | Try plugins in isolated environments before production | [COMMUNITY_PROVIDERS.md:50]() |
| **Security Assessment** | Consider your specific security requirements | [COMMUNITY_PROVIDERS.md:51]() |

### Community Support Mechanisms

The registry encourages users to support quality plugins through GitHub engagement [COMMUNITY_PROVIDERS.md:5]():

-   **Star repositories**: Indicates plugin usefulness to other users
-   **Thumbs-up reactions**: Shows community support on tracking issues
-   **Issue participation**: Provides feedback to maintainers

```mermaid
graph TB
    subgraph "User Actions"
        DISCOVER["Discover Plugin<br/>Browse registry"]
        REVIEW["Review Plugin<br/>Check code, issues, maintainer"]
        INSTALL["Install Plugin<br/>pip install"]
        USE["Use Plugin<br/>lx.extract with provider"]
    end
    
    subgraph "Feedback Channels"
        STAR["Star GitHub Repo<br/>Show appreciation"]
        THUMBS["👍 Tracking Issue<br/>Signal community interest"]
        ISSUES["Report Issues<br/>Bug reports, feature requests"]
        DISCUSSIONS["Participate in Discussions<br/>Share experiences"]
    end
    
    subgraph "Maintainer Benefits"
        VISIBILITY["Increased Visibility<br/>Registry listing"]
        FEEDBACK_LOOP["Quality Feedback<br/>Issue reports, PRs"]
        COMMUNITY["Community Building<br/>User engagement"]
    end
    
    DISCOVER --> REVIEW
    REVIEW --> INSTALL
    INSTALL --> USE
    
    USE --> STAR
    USE --> THUMBS
    USE --> ISSUES
    USE --> DISCUSSIONS
    
    STAR --> VISIBILITY
    THUMBS --> VISIBILITY
    ISSUES --> FEEDBACK_LOOP
    DISCUSSIONS --> COMMUNITY
```

**Diagram: Community Engagement Ecosystem**

Sources: [COMMUNITY_PROVIDERS.md:5](), [COMMUNITY_PROVIDERS.md:41-53]()

## Current Registry Plugins

As of the latest registry state, the following plugins are listed:

| Plugin | Package | Key Features |
|--------|---------|--------------|
| AWS Bedrock | `langextract-bedrock` | Supports all AWS Bedrock models and inference profiles |
| LiteLLM | `langextract-litellm` | Unified interface for OpenAI, Azure, Anthropic, and 100+ models |
| Llama.cpp | `langextract-llamacpp` | GGUF model support from HuggingFace and local files |
| Outlines | `langextract-outlines` | Structured generation for various local and API-based models |
| vLLM | `langextract-vllm` | Local and distributed model serving |

Each plugin has a dedicated tracking issue in the LangExtract repository for integration feedback and community support [COMMUNITY_PROVIDERS.md:13-17]().

Sources: [COMMUNITY_PROVIDERS.md:11-17]()

## Related Documentation

-   **Plugin Development**: [Creating Custom Providers](#4.3) covers implementing `BaseLanguageModel`, entry point registration, and pattern definitions
-   **Provider Discovery**: [Provider Registration and Resolution](#4.2) explains how the registry integrates with the runtime provider discovery system
-   **Example Implementation**: The repository includes a complete custom provider plugin example at `examples/custom_provider_plugin/` referenced in [COMMUNITY_PROVIDERS.md:39]()

Sources: [COMMUNITY_PROVIDERS.md:37-39]()

---

# Page: Provider Configuration

# Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/factory.py](langextract/factory.py)
- [langextract/providers/openai.py](langextract/providers/openai.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/registry_test.py](tests/registry_test.py)
- [tests/test_kwargs_passthrough.py](tests/test_kwargs_passthrough.py)

</details>



This page documents configuration options for language model providers in LangExtract. It covers API key management, environment variables, common inference parameters (temperature, top_p, etc.), provider-specific settings, and parameter precedence rules.

For provider registration and routing, see [Provider Registration and Resolution](4.2). For implementing custom providers, see [Creating Custom Providers](4.3). For general API reference, see [Configuration Objects](5.3).

## Overview

Provider configuration occurs at three levels:
1.  **Authentication**: API keys and credentials via explicit parameters or environment variables.
2.  **Inference parameters**: Shared settings like temperature, top_p, max_tokens.
3.  **Provider-specific**: Features unique to each provider (e.g., OpenAI's `reasoning_effort`, Gemini's `safety_settings`, or Ollama's `model_url`).

Configuration can be specified through:
*   Constructor parameters when creating providers directly.
*   `provider_kwargs` in `ModelConfig` when using the factory [langextract/factory.py:46-53]().
*   Runtime parameters passed to `infer()` or through `lx.extract()`.

Sources: [langextract/factory.py:46-53](), [langextract/factory.py:116-128](), [langextract/providers/openai_batch.py:51-81]()

## API Key Resolution

### Hierarchy

LangExtract uses a hierarchical resolution strategy for API keys to allow for global defaults while supporting provider-specific overrides.

**API Key Resolution Priority (Highest to Lowest)**

```mermaid
graph TD
    USER["User calls lx.extract() or<br/>factory.create_model()"]
    
    EXPLICIT["1. Explicit api_key in<br/>provider_kwargs or constructor"]
    
    PROVIDER_ENV["2. Provider-specific<br/>environment variable"]
    GEMINI_ENV["GEMINI_API_KEY"]
    OPENAI_ENV["OPENAI_API_KEY"]
    
    GENERIC_ENV["3. Generic<br/>LANGEXTRACT_API_KEY"]
    
    NONE["4. None - Error if required"]
    
    USER --> EXPLICIT
    EXPLICIT -->|"Not provided"| PROVIDER_ENV
    EXPLICIT -->|"Provided"| USE_EXPLICIT["Use explicit key"]
    
    PROVIDER_ENV --> GEMINI_ENV
    PROVIDER_ENV --> OPENAI_ENV
    PROVIDER_ENV -->|"Not set"| GENERIC_ENV
    PROVIDER_ENV -->|"Set"| USE_PROVIDER["Use provider-specific key"]
    
    GENERIC_ENV -->|"Set"| USE_GENERIC["Use generic key"]
    GENERIC_ENV -->|"Not set"| NONE
    
    NONE --> ERROR["Raise InferenceConfigError"]
    
    USE_EXPLICIT --> PROVIDER["Provider initialized"]
    USE_PROVIDER --> PROVIDER
    USE_GENERIC --> PROVIDER
```

Sources: [langextract/factory.py:56-96](), [tests/factory_test.py:106-145]()

### Environment Variables

| Variable | Providers | Purpose |
| :--- | :--- | :--- |
| `LANGEXTRACT_API_KEY` | All | Generic fallback for any provider [langextract/factory.py:73-74]() |
| `GEMINI_API_KEY` | Gemini | Google Gemini API authentication [langextract/factory.py:73]() |
| `OPENAI_API_KEY` | OpenAI | OpenAI API authentication [langextract/factory.py:74]() |
| `OLLAMA_BASE_URL` | Ollama | Ollama server URL (default: `http://localhost:11434`) [langextract/factory.py:98-101]() |

**Example: API Key Priority**

```python
import os
os.environ['LANGEXTRACT_API_KEY'] = 'generic-key'
os.environ['GEMINI_API_KEY'] = 'gemini-specific-key'

# Uses gemini-specific-key (provider-specific takes precedence)
result = lx.extract(
    text_or_documents="...",
    model_id="gemini-1.5-flash",
    prompt_description="...",
)

# Uses explicit-key (highest priority)
result = lx.extract(
    text_or_documents="...",
    model_id="gemini-1.5-flash",
    prompt_description="...",
    api_key="explicit-key",
)
```

Sources: [langextract/factory.py:56-103](), [tests/factory_test.py:122-155]()

## Common Inference Parameters

### Shared Parameters

These parameters work across all providers (though individual providers may have implementation differences):

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `temperature` | float | Sampling temperature. Higher = more random [langextract/providers/openai.py:129]() |
| `top_p` | float | Nucleus sampling threshold |
| `max_tokens` | int | Maximum tokens to generate [tests/factory_test.py:183]() |
| `seed` | int | Random seed for reproducibility [tests/test_kwargs_passthrough.py:76]() |
| `timeout` | int | Request timeout in seconds [langextract/providers/ollama.py:199]() |

Sources: [langextract/providers/openai.py:129](), [tests/factory_test.py:176-192](), [tests/test_kwargs_passthrough.py:71-78](), [langextract/providers/ollama.py:107]()

### Parameter Flow Through System

**Configuration Parameter Flow**

```mermaid
graph TB
    subgraph "User Input Space"
        EXTRACT["lx.extract(temperature=0.7,<br/>top_p=0.9, seed=42)"]
        MODEL_CFG["ModelConfig(provider_kwargs={...})"]
    end
    
    subgraph "Code Entity Space: Factory Layer"
        CREATE["factory.create_model(config)"]
        RESOLVE_KEY["_kwargs_with_environment_defaults()"]
        MERGE_KWARGS["Merge provider_kwargs with<br/>resolved authentication"]
    end
    
    subgraph "Code Entity Space: Provider Constructor"
        INIT["Provider.__init__(**kwargs)"]
        STORE["BaseLanguageModel._extra_kwargs"]
    end
    
    subgraph "Code Entity Space: Runtime Inference"
        INFER["model.infer(batch_prompts, **runtime_kwargs)"]
        MERGE_RUNTIME["BaseLanguageModel.merge_kwargs()"]
    end
    
    subgraph "External API"
        OPENAI_API["OpenAI SDK / API"]
        GEMINI_API["Gemini SDK / API"]
        OLLAMA_API["Ollama API"]
    end
    
    EXTRACT --> CREATE
    MODEL_CFG --> CREATE
    CREATE --> RESOLVE_KEY
    RESOLVE_KEY --> MERGE_KWARGS
    MERGE_KWARGS --> INIT
    
    INIT --> STORE
    
    STORE --> INFER
    INFER --> MERGE_RUNTIME
    
    MERGE_RUNTIME --> OPENAI_API
    MERGE_RUNTIME --> GEMINI_API
    MERGE_RUNTIME --> OLLAMA_API
```

Sources: [langextract/factory.py:106-188](), [langextract/core/base_model.py:42-69](), [tests/inference_test.py:39-69]()

## Provider-Specific Configuration

### OpenAI Parameters

**OpenAI-Specific Configuration**

```mermaid
graph TB
    subgraph "Natural Language Space"
        REQ["User Request: High Reasoning Effort"]
        BATCH_REQ["Batch Processing Request"]
    end

    subgraph "Code Entity Space: Parameters"
        REASONING["reasoning_effort: 'minimal' | 'low' | 'medium' | 'high'"]
        BATCH_CFG["openai_batch.BatchConfig"]
    end

    subgraph "Code Entity Space: Implementation"
        OAI_MODEL["OpenAILanguageModel"]
        OAI_BATCH["openai_batch.infer_batch()"]
    end

    REQ --> REASONING
    BATCH_REQ --> BATCH_CFG
    REASONING --> OAI_MODEL
    BATCH_CFG --> OAI_BATCH
```

Sources: [langextract/providers/openai_batch.py:51-81](), [tests/test_kwargs_passthrough.py:170-185]()

**OpenAI Batch Configuration (`BatchConfig`)**

| Parameter | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `enabled` | bool | Whether batch mode is enabled | `False` |
| `threshold` | int | Minimum prompts to trigger batch processing | `50` |
| `completion_window` | str | OpenAI completion window (only "24h" supported) | `"24h"` |
| `poll_interval` | int | Seconds between status checks | `10` |
| `timeout` | int | Maximum seconds to wait for completion | `86700` |
| `max_requests_per_job` | int | Safety cap on requests per batch job | `50000` |

Sources: [langextract/providers/openai_batch.py:51-81](), [langextract/providers/openai_batch.py:102-128]()

### Ollama Parameters

Ollama uses a model URL for local or remote server communication and supports specialized reasoning extraction.

| Parameter | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `model_url` | str | Ollama server URL | `http://localhost:11434` [langextract/providers/ollama.py:105]() |
| `timeout` | int | Request timeout in seconds | `120` [langextract/providers/ollama.py:107]() |
| `keep_alive` | int | How long to keep model in memory | `300` [langextract/providers/ollama.py:108]() |

Sources: [langextract/providers/ollama.py:105-110](), [langextract/factory.py:98-101]()

## Parameter Normalization and Merging

### Precedence: Runtime > Constructor

All providers inherit parameter merging from `BaseLanguageModel`. Parameters passed during the `infer()` call override those set during provider instantiation via the `merge_kwargs` method.

```python
# Constructor parameters
model = lx.factory.create_model_from_id(
    model_id="gpt-4o",
    temperature=0.5
)

# Runtime parameters override constructor
result = model.infer(
    ["Extract names..."],
    temperature=0.8  # Overrides 0.5 via model.merge_kwargs()
)
```

Sources: [tests/inference_test.py:39-69](), [tests/test_kwargs_passthrough.py:187-201]()

### OpenAI Batch Parameter Inheritance

When using the OpenAI Batch API, the system reuses structured output parameters (like `response_format` derived from `OpenAISchema`) and other inference parameters (like `seed`) to ensure consistency between real-time and batch calls [tests/test_kwargs_passthrough.py:61-90]().

Sources: [tests/test_kwargs_passthrough.py:61-90]()

### Error Handling

LangExtract wraps provider initialization and configuration errors in `InferenceConfigError` to provide clearer diagnostic messages [langextract/factory.py:179-187]().

Sources: [langextract/factory.py:179-187](), [tests/factory_test.py:157-166]()

---

# Page: Batch Inference APIs

# 4.6 Batch Inference APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/batch_api_example.md](docs/examples/batch_api_example.md)
- [langextract/providers/gemini_batch.py](langextract/providers/gemini_batch.py)
- [langextract/providers/openai_batch.py](langextract/providers/openai_batch.py)
- [tests/openai_batch_test.py](tests/openai_batch_test.py)
- [tests/test_gemini_batch_api.py](tests/test_gemini_batch_api.py)

</details>



This section covers LangExtract's support for asynchronous batch inference APIs offered by cloud language model providers: primarily the Gemini provider via Google Cloud's Vertex AI Batch API, and the OpenAI Batch API provider. These batch APIs allow for efficient, cost-effective processing of large numbers of prompts by submitting them as a batch job rather than sending each request individually. The mechanisms include configuration objects, job submission workflows, caching layers (for Gemini), output ordering and parsing, and polling for job completion.

---

## Overview and Purpose

LangExtract integrates with Gemini/Vertex AI Batch API and OpenAI's Batch API to provide seamless batch inference capabilities. Batch processing enables:

- Cost savings by leveraging cloud batch prediction APIs (e.g., Vertex AI Batch), which typically bill lower rates.
- Automatic routing of requests between real-time and batch inference based on configuration thresholds.
- Input/output handling via JSONL files stored in Google Cloud Storage (GCS) for Gemini, or OpenAI's file-based system.
- Polling and job status checking until batch completion.
- Cache management (for Gemini) to avoid redundant inference on previously processed prompts.
- Fault tolerance with configurable retry and error ignoring options.

This lets users submit thousands of prompts efficiently and retrieve aligned, structured outputs without manual orchestration.

---

## Key Components

### 1. Batch Configuration (`BatchConfig`)

For both Gemini and OpenAI batch APIs, LangExtract defines dataclasses to capture configuration parameters controlling batch usage and polling behavior.

- **Gemini BatchConfig** (`langextract/providers/gemini_batch.py` lines 79-151):
  - `enabled`: Enable batch mode.
  - `threshold`: Minimum number of prompts to trigger batch mode.
  - `poll_interval`: Seconds between polling status checks.
  - `timeout`: Max wait time for job completion.
  - `max_prompts_per_job`: Max number of prompts per batch job.
  - `ignore_item_errors`: Continue processing despite per-item errors.
  - `enable_caching`: Cache results in GCS.
  - `retention_days`: Days to retain GCS cached data (or None for permanent).
  - `on_job_create`: Callback invoked after job creation for logging or side-effects.

- **OpenAI BatchConfig** (`langextract/providers/openai_batch.py` lines 51-129):
  - Similar attributes with slight API-specific differences.
  - Does not support GCS caching; instead uses OpenAI's Files API.
  - Has `completion_window` fixed to "24h".
  - `metadata`: Optional job metadata.
  - `max_requests_per_job`: Cap on number of requests per job.

Configs can be constructed from user dictionaries, with validity checks on numeric parameters.

---

### 2. Gemini/Vertex AI Batch API Workflow

The Gemini batch API integration is implemented in the `gemini_batch` module (`langextract/providers/gemini_batch.py`).

#### Workflow Highlights:

- **Client Abstraction**: Uses the Google `genai.Client` with batch-specific methods.
- **GCS Bucket Management**: Batch input and output files are automatically uploaded/downloaded from a dedicated GCS bucket named according to project and location (`gs://langextract-{project}-{location}-batch`).
- **JSONL Input/Output Files**:
  - Input prompts are serialized as newline-delimited JSON (`.jsonl`) with keys indicating prompt index.
  - Batch job output appears as JSONL files with corresponding keys.
- **Job Submission**:
  - Prompts exceeding the batch threshold are grouped into jobs with size limited by `max_prompts_per_job`.
  - Jobs are created via `client.batches.create()`.
- **Polling**:
  - The system polls the batch job status at intervals defined by `poll_interval`.
  - Terminal states are recognized (succeeded, failed, cancelled, expired).
- **Result Download**:
  - Upon success, output files are downloaded from GCS and parsed.
  - Extracted results are ordered by the prompt key to preserve input-output alignment.
- **Caching Layer**:
  - If enabled, individual prompt results are cached in GCS under a `cache/` prefix.
  - On repeated requests with identical prompts, cached results can be used to avoid recomputation.
- **Error Handling**:
  - The system can ignore individual item errors depending on the config.
  - Batch job-level failures raise exceptions.

#### Job Creation Logging

A default callback `_default_job_create_callback` logs job details including a clickable Cloud Console URL referencing the running batch job for easy tracking.

---

### 3. OpenAI Batch API Workflow

OpenAI batch support is implemented in the `openai_batch` module (`langextract/providers/openai_batch.py`):

#### Workflow Highlights:

- **Generic Client**: The code is designed to work with any client supporting file and batch operations modeled after OpenAI's official client.
- **File Upload via Files API**:
  - Prompt batches are uploaded as files.
- **Job Creation**:
  - Batch jobs are created via `client.batches.create()`.
- **Polling**:
  - Job status polled at configurable intervals.
  - Terminal states like "completed" or "failed" are recognized.
- **Output Download**:
  - Output files are downloaded using the Files API.
  - Content JSON is parsed in order by custom IDs (`idx-xxxxxx`) to align results with input prompts.
- **Error Propagation**:
  - The client surfaces any errors at the request or batch level.
- **Configuration Simplicity**:
  - Omits caching and retention policies as used internally by OpenAI.

---

## Routing Logic for Batch vs. Real-time

LangExtract automatically chooses between real-time inference and batch inference for Gemini and OpenAI providers based on:

- Whether batch mode is enabled in `BatchConfig`.
- The number of input prompts crossing the configured batch threshold.

For prompts below threshold or if batch is disabled, the standard synchronous API is used.

---

## Data Flow Diagram: Natural Language Input to Batch API Processing (Gemini)

```mermaid
flowchart TD
    NL[/"Natural Language Text Input"/] --> Chunker["Text Splitter & Chunker"]
    Chunker --> Prompts["Batched Prompts (JSONL)"]
    Prompts --> GCSIn["Upload Input JSONL to GCS Bucket"]
    GCSIn --> BatchJob["Create Batch Job with Vertex AI Batch API"]
    BatchJob --> PollStatus["Poll Job Status (poll_interval)"]
    PollStatus -- Terminal Success --> GCSOut["Download Output JSONL from GCS"]
    GCSOut --> ParseOutput["Parse JSONL Output, Align by Prompt Index"]
    ParseOutput --> Cache["Cache Results (Optional)"]
    Cache --> LX["Produce AnnotatedDocument/Extractions"]
```

---

## Data Flow Diagram: LangExtract Provider to Code Entities Bridging (Gemini Batch API)

```mermaid
flowchart LR
    lx_extract["lx.extract()"]
    --> gemini_model["gemini.GeminiLanguageModel.infer()"]
    --> batch_check["Check batch config: BatchConfig.enabled & prompt count"]
    batch_check -->|Batch enabled & threshold met| batch_infer["gemini_batch.infer_batch()"]
    batch_infer --> gcs_ops["gcs_upload_input(), gcs_download_output()"]
    batch_infer --> vertexai_api["genai.Client.batches.create(), .get()"]
    vertexai_api --> job_polling["_poll_batch_job_until_done()"]
    job_polling --> output_parsing["_parse_batch_output_jsonl()"]
    output_parsing --> result_ordering["_order_results_by_index()"]
    result_ordering --> batching["Return aligned BatchInferenceResult list"]
    lx_extract -->|Fallback| gemini_model_rt["gemini.GeminiLanguageModel realtime infer"]
```

---

## Data Flow Diagram: LangExtract Provider to Code Entities Bridging (OpenAI Batch API)

```mermaid
flowchart LR
    lx_extract["lx.extract()"]
    --> openai_model["openai.OpenAILanguageModel.infer()"]
    --> batch_check["Check batch config enabled & prompt count"]
    batch_check -->|Batch enabled & threshold met| openai_batch_infer["openai_batch.infer_batch()"]
    openai_batch_infer --> file_upload["client.files.create()"]
    openai_batch_infer --> batch_job_create["client.batches.create()"]
    batch_job_create --> batch_polling["_poll_batch_job_until_done()"]
    batch_polling --> output_download["client.files.content()"]
    output_download --> parse_output["_parse_batch_output()"]
    parse_output --> order_results["order results by custom_id"]
    order_results --> result_list["Return aligned List[str] results"]
    lx_extract -->|Fallback| openai_model_rt["openai.OpenAILanguageModel realtime infer"]
```

---

## Key Functions and Classes

### Gemini Batch API Module (`gemini_batch.py`)

- `BatchConfig`: Configuration dataclass for batch behavior.
- `_default_job_create_callback`: Logs batch job info and console URL.
- `infer_batch()`: Main function to submit prompts as batch job, poll, download, parse, cache results, and return structured outputs.
- `_poll_batch_job_until_done()`: Polls batch job status until terminal state.
- `_parse_batch_output_jsonl()`: Reads and parses JSONL batch output, ordering by prompt index.
- GCS helper functions: uploading input JSONL, downloading output JSONL, managing cache blobs.

---

### OpenAI Batch API Module (`openai_batch.py`)

- `BatchConfig`: Config for OpenAI batch inference.
- `infer_batch()`: Helper function to submit batch job files, poll job status, download results, parse, and order outputs by custom IDs.
- `_parse_batch_output()`: Parses the OpenAI batch JSON response lines into aligned outputs.
- Functions for ID construction: `_custom_id(idx)`, error formatting and extraction.
- Polling utilities for job status.

---

## Example Usage

The documented example demonstrates extracting structured data from a long text (first ~60k characters of *Romeo and Juliet*) using the Gemini Vertex AI Batch API with caching enabled. The key is setting `batch_length` high to submit a large batch in one job, `max_char_buffer` low to create many chunks, and `batch.enabled: True` with a `threshold` below the chunk count. The example also shows logging setup to track job progress and info URLs.

Excerpt from `docs/examples/batch_api_example.md`:
```python
batch_config = {
    "enabled": True,
    "threshold": 10,
    "poll_interval": 30,
    "timeout": 3600,
    "enable_caching": True,
    "retention_days": 30,
}

results = lx.extract(
    text_or_documents=text_subset,
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-3.5-flash",
    max_char_buffer=500,
    batch_length=1000,
    language_model_params={
        "vertexai": True,
        "project": "your-gcp-project",
        "location": "us",
        "batch": batch_config
    }
)
```

This handles chunking, job submission, polling, downloading, caching, and produces aligned extractions upon job completion.

---

## Summary Table of BatchConfig Parameters Comparison

| Parameter           | Gemini/Vertex AI                                  | OpenAI                                       | Notes                                                  |
|---------------------|--------------------------------------------------|----------------------------------------------|--------------------------------------------------------|
| `enabled`           | Enable batch mode                                | Enable batch mode                            |                                                        |
| `threshold`         | Minimum prompts to trigger batch                 | Minimum prompts to trigger batch             |                                                        |
| `poll_interval`     | Seconds between status polls                      | Seconds between status polls                  |                                                        |
| `timeout`           | Max seconds waiting for job completion            | Max seconds waiting for job completion        |                                                        |
| `max_prompts_per_job`| Max prompts per batch job                          | Max requests per job                         | Different terminology, similar concept                 |
| `ignore_item_errors`| If True, ignore individual item errors           | Not supported                                | OpenAI fails batch on any item error                   |
| `enable_caching`    | Cache results in GCS (mandatory explicit)         | Not supported                               | Gemini only                                            |
| `retention_days`    | GCS data retention days, None = permanent         | Not supported                               | Gemini only                                            |
| `metadata`          | Not used                                          | Custom metadata attached to batch job       | OpenAI only                                           |
| `on_job_create`     | Callback on batch job creation                      | Callback on batch job creation                | Both supported                                         |

---

## Testing and Validation

- The `tests/test_gemini_batch_api.py` verifies the Gemini batch job submission, polling, output parsing, real-time fallback behavior, caching, and configuration application.
- The `tests/openai_batch_test.py` covers OpenAI Batch API functions checking job submission, polling, output ordering, error handling, and configuration validation.

---

# Conclusion

LangExtract’s Batch Inference APIs provide comprehensive asynchronous inference support for large-scale extraction pipelines by seamlessly integrating cloud batch prediction services for Gemini/Vertex AI and OpenAI. BatchConfig classes configure this feature, while modules `gemini_batch.py` and `openai_batch.py` implement robust uploading, job submission, polling, caching (for Gemini), output parsing, and result alignment to accelerate large extraction tasks with cost savings and fault tolerance.

---

## Sources

- `langextract/providers/gemini_batch.py:1-207`  
- `langextract/providers/openai_batch.py:1-204`  
- `tests/test_gemini_batch_api.py:1-194`  
- `tests/openai_batch_test.py:1-237`  
- `docs/examples/batch_api_example.md:1-159`

---

# Page: API Reference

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

# Page: lx.extract()

# lx.extract()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/extraction.py](langextract/extraction.py)
- [langextract/resolver.py](langextract/resolver.py)

</details>





## Purpose and Scope

This page provides complete API reference documentation for `lx.extract()`, the primary entry point for extracting structured information from text using language models. This function orchestrates the entire extraction pipeline from input text to grounded, annotated output.

For detailed information about the underlying extraction pipeline phases, see [Extraction Pipeline](3.1). For data structure specifications, see [Data Structures](5.2). For configuration object details, see [Configuration Objects](5.3).

## Function Signature

The `extract()` function is defined in [langextract/extraction.py:45-75]() with the following signature:

```python
def extract(
    text_or_documents: str | Iterable[data.Document],
    prompt_description: str | None = None,
    examples: typing.Sequence[typing.Any] | None = None,
    model_id: str = "gemini-3.5-flash",
    api_key: str | None = None,
    language_model_type: typing.Type[typing.Any] | None = None,
    format_type: typing.Any = None,
    max_char_buffer: int = 1000,
    temperature: float | None = None,
    fence_output: bool | None = None,
    use_schema_constraints: bool = True,
    batch_length: int = 10,
    max_workers: int = 10,
    additional_context: str | None = None,
    resolver_params: dict | None = None,
    language_model_params: dict | None = None,
    debug: bool = False,
    model_url: str | None = None,
    extraction_passes: int = 1,
    context_window_chars: int | None = None,
    config: typing.Any = None,
    model: typing.Any = None,
    *,
    output_schema: core_types.JsonSchema | None = None,
    fetch_urls: bool = False,
    prompt_validation_level: pv.PromptValidationLevel = pv.PromptValidationLevel.WARNING,
    prompt_validation_strict: bool = False,
    show_progress: bool = True,
    tokenizer: tokenizer_lib.Tokenizer | None = None,
) -> list[data.AnnotatedDocument] | data.AnnotatedDocument:
```

**Sources:** [langextract/extraction.py:45-75]()

## Parameter Categories

### Input Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text_or_documents` | `str \| Iterable[data.Document]` | Required | Source text, URL (when `fetch_urls=True`), or iterable of `Document` objects |
| `prompt_description` | `str \| None` | `None` | Task instructions describing what to extract |
| `examples` | `Sequence[typing.Any] \| None` | `None` | Few-shot examples guiding extraction behavior. Required unless `output_schema` is provided [langextract/extraction.py:89-90](). |
| `output_schema` | `core_types.JsonSchema \| None` | `None` | Structured schema constraint for the LLM output [langextract/extraction.py:69](). |
| `tokenizer` | `tokenizer_lib.Tokenizer \| None` | `None` | Tokenizer instance for chunking and alignment. Defaults to `RegexTokenizer` [langextract/extraction.py:91-92](). |

The function accepts text in multiple forms [langextract/extraction.py:84-86]():
- Plain strings are processed directly.
- URLs (starting with `http://` or `https://`) are automatically downloaded when `fetch_urls=True` [langextract/extraction.py:85-86]().
- Iterables of `data.Document` objects enable batch processing.

**Sources:** [langextract/extraction.py:45-92](), [langextract/extraction.py:84-86]()

### Model Configuration Parameters

Title: Precedence Hierarchy for Model Resolution
```mermaid
graph TB
    subgraph "Parameter Precedence"
        MODEL["model<br/>(Pre-configured instance)"]
        CONFIG["config<br/>(ModelConfig object)"]
        MODEL_ID["model_id + api_key<br/>(Factory creation)"]
        LEGACY["language_model_type<br/>(DEPRECATED)"]
    end
    
    MODEL -->|"Takes precedence"| CONFIG
    CONFIG -->|"Takes precedence"| MODEL_ID
    MODEL_ID -->|"Takes precedence"| LEGACY
    
    MODEL -.->|"Skips"| FACTORY["factory.create_model()"]
    CONFIG -->|"Passed to"| FACTORY
    MODEL_ID -->|"Creates"| FACTORY
    
    FACTORY --> PROVIDER["BaseLanguageModel instance"]
```

**Model Configuration Parameter Table**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `typing.Any \| None` | `None` | Pre-configured language model instance. **Highest precedence** [langextract/extraction.py:67](). |
| `config` | `typing.Any \| None` | `None` | Model configuration object. Takes precedence over `model_id` [langextract/extraction.py:66](). |
| `model_id` | `str` | `"gemini-3.5-flash"` | Model identifier resolved by provider router [langextract/extraction.py:49](). |
| `api_key` | `str \| None` | `None` | API key for LLM services. Also reads `LANGEXTRACT_API_KEY` env var [langextract/extraction.py:93-94](). |
| `language_model_type` | `typing.Type[typing.Any] \| None` | `None` | **DEPRECATED.** Use `model`, `config`, or `model_id` instead [langextract/extraction.py:104-107](). |
| `model_url` | `str \| None` | `None` | Endpoint URL for self-hosted models [langextract/extraction.py:63](). |

The precedence hierarchy is implemented in [langextract/extraction.py:237-304]():

1. If `model` is provided, it is used directly [langextract/extraction.py:237-247]().
2. If `config` is provided, `factory.create_model()` is called [langextract/extraction.py:248-262]().
3. Otherwise, a `factory.ModelConfig` is constructed from `model_id` and related parameters [langextract/extraction.py:272-304]().

**Sources:** [langextract/extraction.py:237-304](), [langextract/extraction.py:49](), [langextract/extraction.py:63](), [langextract/extraction.py:66-67](), [langextract/extraction.py:93-94](), [langextract/extraction.py:104-107]()

### Output Format Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `format_type` | `typing.Any` | `None` | Output format (JSON or YAML) [langextract/extraction.py:53](). |
| `fence_output` | `bool \| None` | `None` | Whether to expect fenced output (` ```json ` blocks). When `None`, automatically determined [langextract/extraction.py:113-119](). |
| `use_schema_constraints` | `bool` | `True` | Enable structured output schemas for supported models [langextract/extraction.py:56](). |

**Sources:** [langextract/extraction.py:53](), [langextract/extraction.py:56](), [langextract/extraction.py:113-119]()

### Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_char_buffer` | `int` | `1000` | Max characters per inference chunk [langextract/extraction.py:54](). |
| `temperature` | `float \| None` | `None` | Sampling temperature [langextract/extraction.py:55](). |
| `batch_length` | `int` | `10` | Number of chunks processed per batch [langextract/extraction.py:58](). |
| `max_workers` | `int` | `10` | Maximum concurrent workers [langextract/extraction.py:59](). |
| `extraction_passes` | `int` | `1` | Sequential extraction attempts to improve recall [langextract/extraction.py:64](). |
| `context_window_chars`| `int \| None` | `None` | Total character limit for prompt context [langextract/extraction.py:65](). |
| `additional_context` | `str \| None` | `None` | Additional context added to prompts [langextract/extraction.py:60](). |

A warning is issued when `batch_length < max_workers` [langextract/extraction.py:215-221]():

```python
if max_workers is not None and batch_length < max_workers:
    warnings.warn(
        f"batch_length ({batch_length}) < max_workers ({max_workers}). "
        f"Only {batch_length} workers will be used. "
        "Set batch_length >= max_workers for optimal parallelization.",
        UserWarning,
    )
```

**Sources:** [langextract/extraction.py:54-55](), [langextract/extraction.py:58-60](), [langextract/extraction.py:64-65](), [langextract/extraction.py:215-221]()

### Alignment and Resolution Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `resolver_params` | `dict \| None` | `None` | Configuration for the `resolver.Resolver`. Controls parsing and alignment behavior [langextract/extraction.py:61](). |

Supported keys in `resolver_params` include [langextract/extraction.py:134-146]():
- `extraction_index_suffix` (`str | None`): Suffix for ordering keys.
- `suppress_parse_errors` (`bool`): Default `True` in `extract()`.
- `enable_fuzzy_alignment` (`bool`): Default `True`.
- `fuzzy_alignment_threshold` (`float`): Default `0.75`.
- `fuzzy_alignment_algorithm` (`str`): "lcs" or "legacy".

**Sources:** [langextract/extraction.py:61](), [langextract/extraction.py:134-146](), [langextract/resolver.py:77-85]()

### Validation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_validation_level` | `pv.PromptValidationLevel` | `WARNING` | Pre-flight validation mode: `OFF`, `WARNING`, or `ERROR` [langextract/extraction.py:71](). |
| `prompt_validation_strict` | `bool` | `False` | When `True` in `ERROR` mode, non-exact matches raise errors [langextract/extraction.py:72](). |

**Sources:** [langextract/extraction.py:71-72](), [langextract/extraction.py:193-204]()

## Return Type

Title: Input to Output Mapping
```mermaid
graph LR
    INPUT["text_or_documents input"]
    CHECK{{"isinstance(str)?<br/>(after URL fetch)"}}
    STRING_PATH["annotator.annotate_text()"]
    ITERABLE_PATH["annotator.annotate_documents()"]
    SINGLE["AnnotatedDocument"]
    MULTIPLE["list[AnnotatedDocument]"]
    
    INPUT --> CHECK
    CHECK -->|"Yes"| STRING_PATH
    CHECK -->|"No"| ITERABLE_PATH
    STRING_PATH --> SINGLE
    ITERABLE_PATH --> MULTIPLE
```

**Return Value:**
- `data.AnnotatedDocument`: When input is a string or URL.
- `list[data.AnnotatedDocument]`: When input is an iterable of `data.Document` objects.

The return type is determined by input type [langextract/extraction.py:346-375]().

**Sources:** [langextract/extraction.py:75](), [langextract/extraction.py:346-375]()

## Exceptions

| Exception | Condition | Raised At |
|-----------|-----------|-----------|
| `ValueError` | `examples` and `output_schema` are both `None` | [langextract/extraction.py:187-191]() |
| `pv.PromptAlignmentError` | Validation fails in `ERROR` mode | [langextract/extraction.py:200-204]() |
| `TypeError` | Unknown key in `resolver_params` | [langextract/extraction.py:327-338]() |

**Sources:** [langextract/extraction.py:187-191](), [langextract/extraction.py:327-338]()

## Execution Flow

Title: LangExtract Function Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant extract as "extract()"
    participant pv as "prompt_validation"
    participant factory as "factory.create_model()"
    participant fh as "FormatHandler"
    participant resolver as "Resolver"
    participant annotator as "Annotator"
    
    User->>extract: "Call with text, examples, config"
    
    rect rgb(240, 240, 240)
    Note over extract,pv: Validation Phase
    extract->>extract: "Check examples/schema not empty"
    extract->>pv: "validate_prompt_alignment()"
    pv-->>extract: "ValidationReport"
    extract->>pv: "handle_alignment_report()"
    end
    
    rect rgb(240, 240, 240)
    Note over extract,factory: Model Resolution Phase
    alt model provided
        extract->>extract: "Use model directly"
    else config/model_id provided
        extract->>factory: "create_model(config)"
        factory-->>extract: "BaseLanguageModel"
    end
    end
    
    rect rgb(240, 240, 240)
    Note over extract,resolver: Component Construction
    extract->>fh: "FormatHandler.from_resolver_params()"
    extract->>resolver: "Resolver(**params)"
    extract->>annotator: "Annotator(model, template, handler)"
    end
    
    rect rgb(240, 240, 240)
    Note over extract,annotator: Extraction Phase
    alt Input is string
        extract->>annotator: "annotate_text()"
        annotator-->>extract: "AnnotatedDocument"
    else Input is iterable
        extract->>annotator: "annotate_documents()"
        annotator-->>extract: "Iterator[AnnotatedDocument]"
    end
    end
    
    extract-->>User: "Return result"
```

**Sources:** [langextract/extraction.py:45-375]()

---

# Page: Data Structures API

# Data Structures API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/core/data.py](langextract/core/data.py)
- [langextract/progress.py](langextract/progress.py)
- [tests/data_lib_test.py](tests/data_lib_test.py)
- [tests/extract_precedence_test.py](tests/extract_precedence_test.py)

</details>



This page documents the core data structures used throughout LangExtract for representing documents, extractions, and their relationships. These structures form the foundation of LangExtract's data processing pipeline and serialization format.

For information about the main API functions that use these structures, see [lx.extract()](#5.1). For configuration-related data structures, see [Configuration Objects](#5.3).

## Core Data Model

The LangExtract data model centers around documents and their extracted information, with support for precise text alignment and metadata. Most core structures are implemented as Python dataclasses in `langextract/core/data.py`.

### Relationship Diagram

The following diagram illustrates the relationship between the primary data entities within the system.

```mermaid
classDiagram
    class Document {
        +string document_id
        +string text
        +string additional_context
        +TokenizedText tokenized_text
    }
    
    class AnnotatedDocument {
        +string document_id
        +string text
        +List~Extraction~ extractions
        +TokenizedText tokenized_text
    }
    
    class Extraction {
        +string extraction_class
        +string extraction_text
        +int extraction_index
        +int group_index
        +string description
        +dict attributes
        +CharInterval char_interval
        +TokenInterval token_interval
        +AlignmentStatus alignment_status
    }
    
    class CharInterval {
        +int start_pos
        +int end_pos
    }
    
    class AlignmentStatus {
        <<enumeration>>
        MATCH_EXACT
        MATCH_GREATER
        MATCH_LESSER
        MATCH_FUZZY
    }
    
    class ExampleData {
        +string input_text
        +List~Extraction~ extractions
        +string description
    }
    
    AnnotatedDocument "1" --> "*" Extraction : contains
    Extraction "1" --> "0..1" CharInterval : references
    Extraction --> AlignmentStatus : uses
    ExampleData "1" --> "*" Extraction : contains
```

Sources: [langextract/core/data.py:43-240](), [langextract/core/data.py:243-270]()

## Serialization and I/O Pipeline

LangExtract provides comprehensive serialization support for persistent storage and data exchange, with special handling for complex data types.

```mermaid
flowchart TD
    subgraph "Input Sources"
        A["CSV files via Dataset.load()"]
        B["URL downloads via download_text_from_url()"]  
        C["Direct text input"]
    end
    
    subgraph "Core Processing Entities"
        D["Document [langextract.core.data.Document]"]
        E["lx.extract() [langextract.extract.extract]"]
        F["AnnotatedDocument [langextract.core.data.AnnotatedDocument]"]
    end
    
    subgraph "Serialization Logic" 
        G["annotated_document_to_dict() [langextract.data_lib.annotated_document_to_dict]"]
        H["enum_asdict_factory() [langextract.data_lib.enum_asdict_factory]"]
        I["dict_to_annotated_document() [langextract.data_lib.dict_to_annotated_document]"]
    end
    
    subgraph "Persistence & Output"
        J["JSONL files via save_annotated_documents()"]
        K["Python dictionaries"]
        L["lx.visualize() [langextract.visualize.visualize]"]
    end
    
    A --> D
    B --> D  
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> K
    K --> I
    I --> F
    F --> J
    F --> L
    G --> J
```

Sources: [langextract/data_lib.py:27-124](), [langextract/progress.py:81-102]()

## Schema and Output Structures

LangExtract uses schema abstractions to bridge high-level extraction requirements with provider-specific structured output formats.

```mermaid
flowchart LR
    subgraph "Schema Definitions"
        S1["BaseSchema [langextract.core.schema.BaseSchema]"]
        S2["FormatModeSchema [langextract.core.schema.FormatModeSchema]"]
        S3["GeminiSchema [langextract.providers.schemas.gemini.GeminiSchema]"]
    end

    subgraph "Model Interface"
        M["BaseLanguageModel [langextract.core.base_model.BaseLanguageModel]"]
        T["FormatType [langextract.core.types.FormatType]"]
    end

    subgraph "Extraction Flow"
        EX["ExampleData [langextract.core.data.ExampleData]"]
        OS["output_schema (JSON Schema)"]
    end

    EX -- "from_examples()" --> S1
    OS -- "from_schema_dict()" --> S1
    S1 -- "to_provider_config()" --> M
    T -- "JSON/YAML" --> S2
    S3 -- "response_schema" --> M
```

Sources: [langextract/core/schema.py:39-115](), [langextract/core/base_model.py:32-151](), [langextract/providers/schemas/gemini.py:34-193]()

## Document

The `Document` class represents a basic text document with an identifier and optional context. It is a dataclass defined in [langextract/core/data.py:130-203]().

| Field | Type | Description |
|-------|------|-------------|
| `document_id` | `str` | Unique identifier, auto-generated if not provided [langextract/core/data.py:162-166]() |
| `text` | `str` | Raw text representation of the document [langextract/core/data.py:141]() |
| `additional_context` | `str \| None` | Supplementary context for prompt instructions [langextract/core/data.py:142]() |
| `tokenized_text` | `TokenizedText` | Cached tokenization of the text, computed on first access [langextract/core/data.py:174-182]() |

Sources: [langextract/core/data.py:130-203]()

## AnnotatedDocument

The `AnnotatedDocument` class represents the primary output of LangExtract, containing the original text and all successful extractions. It is a dataclass defined in [langextract/core/data.py:206-240]().

| Field | Type | Description |
|-------|------|-------------|
| `document_id` | `str` | Unique identifier for each document, auto-generated if not set [langextract/core/data.py:223-227]() |
| `text` | `str` | Raw text representation [langextract/core/data.py:218]() |
| `extractions` | `List[Extraction]` | List of extracted entities [langextract/core/data.py:217]() |
| `tokenized_text` | `TokenizedText` | Cached tokenization [langextract/core/data.py:231-235]() |

Sources: [langextract/core/data.py:206-240]()

## Extraction

The `Extraction` class encapsulates an extracted entity, its class, and its location within the source text. It is a dataclass defined in [langextract/core/data.py:64-126]().

| Field | Type | Description |
|-------|------|-------------|
| `extraction_class` | `str` | The class of the extraction [langextract/core/data.py:85]() |
| `extraction_text` | `str` | The text of the extraction [langextract/core/data.py:86]() |
| `extraction_index` | `int \| None` | The index of the extraction in the list of extractions [langextract/core/data.py:89]() |
| `group_index` | `int \| None` | The index of the group the extraction belongs to [langextract/core/data.py:90]() |
| `description` | `str \| None` | A description of the extraction [langextract/core/data.py:91]() |
| `attributes` | `dict[str, str \| list[str]] \| None` | A dictionary of attributes of the extraction [langextract/core/data.py:92]() |
| `char_interval` | `CharInterval \| None` | The character interval of the extraction in the original text. `None` if not located [langextract/core/data.py:87]() |
| `token_interval` | `tokenizer.TokenInterval \| None` | The token interval of the extraction. This is an internal field (`_token_interval`) and accessed via a property [langextract/core/data.py:121-126]() |
| `alignment_status` | `AlignmentStatus \| None` | The alignment status of the extraction [langextract/core/data.py:88]() |

Sources: [langextract/core/data.py:64-126]()

## CharInterval

The `CharInterval` class specifies character position ranges within text for precise source grounding. It is a dataclass defined in [langextract/core/data.py:51-61]().

| Field | Type | Description |
|-------|------|-------------|
| `start_pos` | `int \| None` | The starting position of the interval (inclusive) [langextract/core/data.py:59]() |
| `end_pos` | `int \| None` | The ending position of the interval (exclusive) [langextract/core/data.py:60]() |

Sources: [langextract/core/data.py:51-61]()

## TokenInterval

The `TokenInterval` class, defined in `langextract/core/tokenizer.py`, represents a span of tokens. It is used internally by `Extraction` to store token-level alignment information.

| Field | Type | Description |
|-------|------|-------------|
| `start_index` | `int` | The starting token index (inclusive) |
| `end_index` | `int` | The ending token index (exclusive) |

Sources: [langextract/core/data.py:94]() (referenced in `Extraction`), [langextract/core/data.py:121-126]() (property in `Extraction`)

## AlignmentStatus

`AlignmentStatus` is an enumeration indicating the quality of alignment between extracted text and source document positions. It is defined in [langextract/core/data.py:43-47]().

| Value | Description |
|-------|-------------|
| `MATCH_EXACT` | Exact character-for-character match [langextract/core/data.py:44]() |
| `MATCH_GREATER` | Alignment found with slightly larger span [langextract/core/data.py:45]() |
| `MATCH_LESSER` | Alignment found with slightly smaller span [langextract/core/data.py:46]() |
| `MATCH_FUZZY` | Close match using fuzzy string logic [langextract/core/data.py:47]() |

Sources: [langextract/core/data.py:43-47]()

## ExampleData

The `ExampleData` class is used to provide few-shot examples to LLMs for structured extraction tasks. It is a dataclass defined in [langextract/core/data.py:243-270]().

| Field | Type | Description |
|-------|------|-------------|
| `input_text` | `str` | The example input text [langextract/core/data.py:250]() |
| `extractions` | `List[Extraction]` | Gold-standard extractions for this text [langextract/core/data.py:251]() |
| `description` | `str \| None` | Optional description of why this example is useful [langextract/core/data.py:252]() |

Sources: [langextract/core/data.py:243-270]()

## FormatType

`FormatType` is an enumeration that specifies the expected output format from the language model. It is imported from `langextract.core.types` and re-exported in `langextract.core.data` for backward compatibility [langextract/core/data.py:25]().

| Value | Description |
|-------|-------------|
| `JSON` | JSON format |
| `YAML` | YAML format |

Sources: [langextract/core/data.py:25]()

## Serialization Utilities

LangExtract provides specialized serialization functions in `langextract/data_lib.py` that handle complex data types.

### enum_asdict_factory()
A custom factory for `dataclasses.asdict` that handles the following transformations:
- Skips internal fields starting with an underscore [langextract/data_lib.py:44-45]().
- Converts `enum.Enum` members to their raw values [langextract/data_lib.py:48-49]().
- Normalizes `numbers.Integral` (like NumPy integers) to standard Python `int` [langextract/data_lib.py:50-51]().

Sources: [langextract/data_lib.py:27-54]()

### annotated_document_to_dict()
Converts an `AnnotatedDocument` to a JSON-serializable dictionary. It ensures `document_id` is explicitly included and applies `enum_asdict_factory` recursively [langextract/data_lib.py:57-82](). This function is crucial for saving `AnnotatedDocument` objects to formats like JSONL.

Sources: [langextract/data_lib.py:57-82]()

### dict_to_annotated_document()
Reconstructs the object hierarchy from a dictionary, including the instantiation of `TokenInterval`, `CharInterval`, and `AlignmentStatus` enums [langextract/data_lib.py:85-124](). This function is used when loading `AnnotatedDocument` objects from serialized data.

Sources: [langextract/data_lib.py:85-124]()

---

# Page: Configuration Objects

# Configuration Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/factory.py](langextract/factory.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [skills/langextract-usage/references/resolver-params.md](skills/langextract-usage/references/resolver-params.md)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/registry_test.py](tests/registry_test.py)

</details>



This document describes the configuration classes and parameter dictionaries used in LangExtract to control extraction behavior, model selection, and output processing. These configuration objects serve as structured containers for passing parameters through the extraction pipeline.

For information about data structures representing extraction results, see [Data Structures](). For the main extraction function that accepts these configuration objects, see [lx.extract()]().

---

## Overview

LangExtract uses three primary configuration mechanisms:

| Configuration Object | Purpose | Typical Usage |
|---------------------|---------|---------------|
| `ModelConfig` | Model selection and provider-specific parameters | Creating language model instances |
| `resolver_params` | Output parsing, alignment, and error handling | Controlling extraction resolution behavior |
| `AlignmentPolicy` | Prompt validation alignment thresholds | Pre-flight validation of examples |

These objects work together in the extraction pipeline: `ModelConfig` initializes the language model, `resolver_params` configures output processing, and `AlignmentPolicy` validates prompt alignment before extraction begins.

Sources: [langextract/factory.py:40-54](), [skills/langextract-usage/references/resolver-params.md:1-7]()

---

## ModelConfig

### Purpose and Structure

`ModelConfig` is a frozen dataclass defined in [langextract/factory.py:40-54]() that specifies which language model to use and how to configure it. The class is immutable after creation to prevent accidental modification during execution.

Title: ModelConfig Usage Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        MC["ModelConfig (class)"]
        CM["create_model (function)"]
        RR["router.resolve (function)"]
        BLM["BaseLanguageModel (base class)"]
    end

    subgraph "Natural Language Space"
        ID["Model ID (e.g. 'gpt-4o')"]
        PROV["Provider Name"]
        KWARGS["Provider Parameters"]
    end

    ID --> MC
    PROV --> MC
    KWARGS --> MC
    MC --> CM
    CM --> RR
    RR --> BLM
```

Sources: [langextract/factory.py:40-54](), [langextract/factory.py:112-190](), [langextract/providers/router.py:146-149]()

### Fields

**`model_id: str | None`** [langextract/factory.py:49-49]()
- The model identifier (e.g., `"gemini-3.5-flash"`, `"gpt-4o"`).
- Used by the router to match against registered provider patterns [langextract/factory.py:167-167]().

**`provider: str | None`** [langextract/factory.py:50-50]()
- Optional explicit provider name or class name. Use this to disambiguate when multiple providers support the same `model_id`.
- When specified, `router.resolve_provider` is called directly [langextract/factory.py:165-165]().

**`provider_kwargs: dict[str, typing.Any]`** [langextract/factory.py:51-53]()
- Optional provider-specific keyword arguments.
- Common keys include: `api_key`, `temperature`, `max_tokens`, `base_url`.
- These are passed to the provider class constructor [langextract/factory.py:185-185]().

Sources: [langextract/factory.py:40-54](), [langextract/factory.py:112-190]()

### API Key Resolution Hierarchy

The factory applies a precedence chain when resolving API keys in `_kwargs_with_environment_defaults` [langextract/factory.py:58-109]():

Title: API Key Resolution Priority
```mermaid
flowchart TD
    START["_kwargs_with_environment_defaults"] --> CHECK1{"'api_key' in<br/>provider_kwargs?"}
    CHECK1 -- "Yes" --> USE1["Use explicit api_key"]
    CHECK1 -- "No" --> CHECK2{"Model ID matches<br/>'gemini', 'gpt', or 'ollama'?"}
    
    CHECK2 -- "gemini" --> USE_G["Try GEMINI_API_KEY<br/>then LANGEXTRACT_API_KEY"]
    CHECK2 -- "gpt" --> USE_O["Try OPENAI_API_KEY<br/>then LANGEXTRACT_API_KEY"]
    CHECK2 -- "ollama" --> USE_OL["Try OLLAMA_BASE_URL<br/>for 'base_url'"]
    
    USE_G --> END["Return updated kwargs"]
    USE_O --> END
    USE_OL --> END
    USE1 --> END
```

Sources: [langextract/factory.py:58-109](), [tests/factory_test.py:71-75]()

---

## resolver_params Dictionary

### Purpose

The `resolver_params` dictionary configures the extraction resolution behavior, specifically how the model's output is parsed and aligned to source text [skills/langextract-usage/references/resolver-params.md:1-5]().

### Recognized Keys

#### Parsing and Logic

**`suppress_parse_errors: bool`** (Default: `True` in `extract()`)
- On parse or schema errors for a chunk, log a warning and return `[]` rather than raising [skills/langextract-usage/references/resolver-params.md:29-32](). The chunk is effectively dropped; no partial output is recovered from the malformed response.

**`extraction_index_suffix: str`**
- Attribute name suffix used to preserve extraction ordering (e.g., `"_index"` looks for attributes like `medication_index` and sorts extractions by that value) [skills/langextract-usage/references/resolver-params.md:33-35]().

#### Alignment Parameters

These control the `Resolver.align` behavior during the resolution phase:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `enable_fuzzy_alignment` | `True` | Attempt fuzzy alignment when exact substring match fails [skills/langextract-usage/references/resolver-params.md:37-38](). |
| `fuzzy_alignment_threshold` | `0.75` | Minimum fraction of extraction tokens that must be matched in the source span [skills/langextract-usage/references/resolver-params.md:39-40](). |
| `fuzzy_alignment_algorithm` | `"lcs"` | Algorithm choice: `"lcs"` (Longest Common Subsequence DP, O(n\*m²)) or `"legacy"` (difflib-based, deprecated) [skills/langextract-usage/references/resolver-params.md:41-43](). |
| `fuzzy_alignment_min_density` | `1/3` | Minimum ratio of matched tokens to the span length. Filters out sparse matches where only a few tokens align across a very long source span [skills/langextract-usage/references/resolver-params.md:44-46](). |
| `accept_match_lesser` | `True` | Accept `MATCH_LESSER` alignments — partial exact matches where the model's `extraction_text` is longer than the span that exactly matched in the source [skills/langextract-usage/references/resolver-params.md:47-52]().

Sources: [skills/langextract-usage/references/resolver-params.md:15-52]()

---

## AlignmentPolicy

### Purpose

`AlignmentPolicy` (often represented as a set of parameters) configures thresholds for prompt validation. This occurs before extraction to ensure that the provided `examples` can actually be aligned to their respective source texts.

### Integration with Validation

Title: Alignment Validation Flow
```mermaid
flowchart LR
    subgraph "Code Entity Space"
        VE["validate_prompt_alignment (function)"]
        AP["AlignmentPolicy (config)"]
        WA["WordAligner (class)"]
        AR["AlignmentReport (class)"]
    end

    subgraph "Natural Language Space"
        EX["ExampleData"]
        TOK["Tokenizer"]
    end

    EX --> VE
    TOK --> VE
    AP --> VE
    WA --> AR
```

### Validation Levels

Controlled by the `prompt_validation_level` parameter:

| Level | Behavior |
|-------|----------|
| `OFF` | Skip validation entirely. |
| `WARNING` | Log alignment issues but continue (Default). |
| `ERROR` | Raise `PromptAlignmentError` on failures. |

---

## Configuration Parameter Flow

### Complete Parameter Path

The extraction pipeline processes configuration in stages:

1.  **Model Instantiation**: `lx.extract()` calls `factory.create_model()` using the `ModelConfig` derived from input arguments or provided directly.
2.  **Format Handling**: The `FormatType` (JSON/YAML) and `fence_output` preference are passed to the `Resolver`.
3.  **Alignment Setup**: Alignment-specific keys (defined in `resolver.ALIGNMENT_PARAM_KEYS`) are extracted from `resolver_params` to be used by the alignment logic.
4.  **Resolver Initialization**: The `resolver_params` are used to fine-tune the `Resolver` instance which handles parsing LLM output strings.

### Example: Custom Provider Configuration

When using a custom provider plugin, `ModelConfig` is used to specify the class name or identifier registered via entry points.

```python
config = lx.factory.ModelConfig(
    model_id="gemma2:2b",
    provider="ollama",
    provider_kwargs={"model_url": "http://localhost:11434"},
)
# Used in extraction
result = lx.extract(
    text_or_documents=input_text,
    config=config,
    # ...
)
```

Sources: [skills/langextract-usage/references/providers.md:75-80](), [langextract/factory.py:40-54]()

---

# Page: I/O Operations

# I/O Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langextract/io.py](langextract/io.py)
- [tests/io_test.py](tests/io_test.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all input/output operations in LangExtract. It covers loading datasets from CSV files, saving and loading annotated documents in JSONL format, and downloading text content from URLs. For information about the core data structures used in these operations (such as `Document`, `AnnotatedDocument`, and `Extraction`), see [Data Structures](5.2). For information about the main extraction interface that produces annotated documents, see [lx.extract()](5.1).

All I/O operations are implemented in `langextract/io.py`.

Sources: [langextract/io.py:1-348]()

---

## Overview

The I/O subsystem provides utilities for moving data into and out of the extraction pipeline. It handles three primary data flows:

1.  **Input**: Loading raw documents from CSV datasets or downloading from URLs.
2.  **Output**: Saving annotated documents with extractions to JSONL files.
3.  **Round-trip**: Loading previously saved annotated documents for further processing or visualization.

### Data Flow Diagram

```mermaid
flowchart TB
    subgraph Input["Input Sources"]
        CSV["CSV Dataset<br/>Dataset.load()"]
        URL["Web Documents<br/>download_text_from_url()"]
        DIRECT["Direct Text<br/>Python strings"]
    end
    
    subgraph Extraction["Extraction Pipeline"]
        DOC["Document objects<br/>from core.data"]
        EXTRACT["lx.extract()"]
        ADOC["AnnotatedDocument objects<br/>with Extractions"]
    end
    
    subgraph Output["Output & Storage"]
        JSONL["JSONL Files<br/>save_annotated_documents()"]
        MEMORY["In-memory<br/>Iterator objects"]
    end
    
    subgraph Reload["Reloading"]
        LOAD["load_annotated_documents_jsonl()"]
        VIZ["lx.visualize()"]
        CUSTOM["Custom Processing"]
    end
    
    CSV --> DOC
    URL --> DOC
    DIRECT --> DOC
    
    DOC --> EXTRACT
    EXTRACT --> ADOC
    
    ADOC --> JSONL
    ADOC --> MEMORY
    
    JSONL --> LOAD
    LOAD --> VIZ
    LOAD --> CUSTOM
    MEMORY --> VIZ
    MEMORY --> CUSTOM
```

Sources: [langextract/io.py:15-348]()

---

## Dataset Loading from CSV

The `Dataset` class provides structured loading of input documents from CSV files. It maps CSV columns to `Document` objects for batch processing.

### Dataset Class Architecture

```mermaid
classDiagram
    class Dataset {
        <<dataclass>>
        +Path input_path
        +str id_key
        +str text_key
        +load(delimiter) Iterator[Document]
    }
    
    class Document {
        +str text
        +str document_id
    }
    
    class InvalidDatasetError {
        <<exception>>
    }
    
    Dataset --> Document : yields
    Dataset --> InvalidDatasetError : raises
```

**Attributes:**

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `input_path` | `pathlib.Path` | Path to the CSV file [langextract/io.py:46]() |
| `id_key` | `str` | Column name containing document IDs [langextract/io.py:47]() |
| `text_key` | `str` | Column name containing document text [langextract/io.py:48]() |

### `Dataset.load(delimiter=',')`

Loads documents from the CSV file specified by `input_path`.

*   **Parameters**: `delimiter` (str) defaults to `','` [langextract/io.py:50]().
*   **Returns**: `Iterator[data.Document]` [langextract/io.py:50]().
*   **Implementation**: Internally calls `_read_csv` [langextract/io.py:69](). It yields `data.Document` objects constructed from the specified `text_key` and `id_key` columns [langextract/io.py:77-80]().
*   **Raises**:
    *   `IOError`: If the file does not exist [langextract/io.py:64-65]().
    *   `InvalidDatasetError`: If the dataset is empty [langextract/io.py:74-75]().
    *   `NotImplementedError`: If the file extension is not `.csv` [langextract/io.py:81-82]().

### Internal CSV Reader

The `_read_csv` function implements the underlying logic using `pandas`:

```mermaid
flowchart LR
    FILE["CSV File"] --> PANDAS["pd.read_csv()"]
    PANDAS --> VALIDATE["Validate Columns"]
    VALIDATE --> ITERATE["Iterate Rows"]
    ITERATE --> DICT["Row Dicts"]
    
    VALIDATE -.->|"Missing columns"| ERROR1["InvalidDatasetError"]
    PANDAS -.->|"Empty file"| ERROR2["InvalidDatasetError"]
    FILE -.->|"Not found"| ERROR3["IOError"]
```

Sources: [langextract/io.py:42-83](), [langextract/io.py:195-224]()

---

## Saving Annotated Documents

The `save_annotated_documents` function persists extraction results to disk in JSON Lines (JSONL) format.

### Function Signature

```python
def save_annotated_documents(
    annotated_documents: Iterator[data.AnnotatedDocument],
    output_dir: pathlib.Path | str | None = None,
    output_name: str = 'data.jsonl',
    show_progress: bool = True,
) -> None
```

**Parameters:**

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `annotated_documents` | `Iterator[AnnotatedDocument]` | Required | Documents to save [langextract/io.py:86]() |
| `output_dir` | `Path \| str \| None` | `None` | Directory path. Defaults to `test_output/` [langextract/io.py:87]() |
| `output_name` | `str` | `'data.jsonl'` | Filename [langextract/io.py:88]() |
| `show_progress` | `bool` | `True` | Show progress bar [langextract/io.py:89]()

### Serialization Logic

```mermaid
flowchart TB
    ITER["Iterator[AnnotatedDocument]"] --> CHECK["Check document_id exists"]
    CHECK -->|"Empty ID"| SKIP["Skip document"]
    CHECK -->|"Valid ID"| CONVERT["data_lib.annotated_document_to_dict()"]
    
    CONVERT --> SERIALIZE["json.dumps()"]
    SERIALIZE --> WRITE["Write to file with newline"]
    WRITE --> PROGRESS["Update progress bar"]
    
    PROGRESS --> NEXT["Next document"]
    NEXT --> CHECK
    
    SKIP --> NEXT
    
    NEXT -.->|"All done"| VALIDATE["Validate has_data flag"]
    VALIDATE -.->|"No documents"| ERROR["InvalidDatasetError"]
    VALIDATE -->|"Success"| COMPLETE["Print completion message"]
```

*   **Directory Creation**: Automatically creates `output_dir` and parents [langextract/io.py:112]().
*   **Validation**: Skips documents with no `document_id` [langextract/io.py:126-127]().
*   **Conversion**: Uses `data_lib.annotated_document_to_dict` to serialize the document [langextract/io.py:129]().
*   **Encoding**: Uses `utf-8` and `ensure_ascii=False` to preserve non-ASCII characters [langextract/io.py:124](), [langextract/io.py:130]().

Sources: [langextract/io.py:85-143]()

---

## Loading Annotated Documents

The `load_annotated_documents_jsonl` function reads previously saved annotations.

### Function Signature

```python
def load_annotated_documents_jsonl(
    jsonl_path: pathlib.Path,
    show_progress: bool = True,
) -> Iterator[data.AnnotatedDocument]
```

### Loading Process

```mermaid
flowchart TB
    FILE["JSONL File"] --> EXISTS["Check file exists"]
    EXISTS -.->|"Not found"| ERROR["IOError"]
    EXISTS --> SIZE["Get file size"]
    
    SIZE --> PROGRESS["Create progress bar"]
    PROGRESS --> READ["Read line by line"]
    
    READ --> STRIP["Strip whitespace"]
    STRIP --> EMPTY["Check if empty"]
    EMPTY -->|"Empty line"| SKIP["Skip"]
    EMPTY -->|"Has content"| PARSE["json.loads()"]
    
    PARSE --> CONVERT["data_lib.dict_to_annotated_document()"]
    CONVERT --> YIELD["Yield AnnotatedDocument"]
    YIELD --> UPDATE["Update progress by bytes"]
    
    UPDATE --> NEXT["Next line"]
    SKIP --> NEXT
    NEXT --> READ
    
    NEXT -.->|"EOF"| CLOSE["Close progress bar"]
    CLOSE --> SUMMARY["Print completion summary"]
```

*   **Progress Tracking**: The progress bar is based on `bytes_read` relative to the total file size [langextract/io.py:178-180]().
*   **Deserialization**: Uses `data_lib.dict_to_annotated_document` to reconstruct the `AnnotatedDocument` objects [langextract/io.py:187]().

Sources: [langextract/io.py:144-193]()

---

## URL Download Utilities

### URL Validation

The `is_url` function validates strings using `urllib.parse`.

*   **Rules**:
    *   Must have `http` or `https` scheme [langextract/io.py:252]().
    *   Must have a network location (`netloc`) [langextract/io.py:252]().
    *   Hostname must be `localhost`, a valid IP address, or contain a dot [langextract/io.py:254-259]().
    *   Rejects strings with internal whitespace [langextract/io.py:246-247]().

### Text Download

`download_text_from_url` fetches remote content with automatic encoding detection.

*   **Encodings**: Tries `utf-8`, `latin-1`, `ascii`, and `utf-16` in order [langextract/io.py:328-341]().
*   **Progress**: Displays a download progress bar if `Content-Length` is provided [langextract/io.py:293](), [langextract/io.py:304-306]().
*   **Timeouts**: Defaults to 30 seconds [langextract/io.py:35](), [langextract/io.py:263]().

Sources: [langextract/io.py:226-259](), [langextract/io.py:261-348]()

---

## Progress Tracking and Error Handling

### Progress Integration

The module integrates with `langextract.progress` to provide visual feedback:
*   `create_save_progress_bar` [langextract/io.py:119]()
*   `create_load_progress_bar` [langextract/io.py:167]()
*   `create_download_progress_bar` [langextract/io.py:304]()

### Exception Hierarchy

*   **`InvalidDatasetError`**: Raised for empty datasets, missing columns, or if `save_annotated_documents` is called with no data [langextract/io.py:38-40](), [langextract/io.py:138]().
*   **`IOError`**: Raised for missing files or directory creation failures [langextract/io.py:65](), [langextract/io.py:161]().
*   **`requests.RequestException`**: Propagated from URL download failures [langextract/io.py:286]().

### Robustness

The I/O functions use `try...finally` blocks to ensure progress bars are closed even if errors occur during iteration or streaming [langextract/io.py:134-135](), [langextract/io.py:189](), [langextract/io.py:321-322](). This behavior is verified in unit tests [tests/io_test.py:43-99]().

Sources: [langextract/io.py:38-40](), [langextract/io.py:134-138](), [tests/io_test.py:43-99]()

---

# Page: Visualization and Progress

# Visualization and Progress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/add-new-checks.sh](.github/scripts/add-new-checks.sh)
- [.github/scripts/add-size-labels.sh](.github/scripts/add-size-labels.sh)
- [.github/scripts/revalidate-all-prs.sh](.github/scripts/revalidate-all-prs.sh)
- [langextract/visualization.py](langextract/visualization.py)
- [tests/progress_test.py](tests/progress_test.py)
- [tests/visualization_test.py](tests/visualization_test.py)

</details>



## Purpose and Scope

This page documents the visualization API for reviewing extraction results. LangExtract provides an interactive HTML visualization system that displays extracted entities highlighted within their source text context. This enables rapid quality assessment and verification of extraction outputs. Additionally, this page covers the progress reporting utilities used during various LangExtract operations.

The visualization system is implemented in `langextract/visualization.py` and is primarily accessed via the `lx.visualize()` function. Progress reporting utilities are found in `langextract/progress.py`.

**Sources:** [langextract/visualization.py:15-22]()

---

## Overview

The visualization system transforms `AnnotatedDocument` objects (often serialized as JSONL) into self-contained, interactive HTML. These visualizations display extraction results with in-context highlighting, supporting review of entities across documents.

**Key Features:**
- **Source Grounding**: Each extraction is highlighted at its exact position in the source text using `CharInterval` data [langextract/visualization.py:202-208]().
- **Interactive Controls**: Includes play/pause, step-through navigation, and speed controls for animated review [langextract/visualization.py:100-128]().
- **Color Coding**: Automatically assigns distinct colors to different extraction classes from a predefined palette [langextract/visualization.py:63-74](), [langextract/visualization.py:179-193]().
- **Tooltips and Attributes**: Displays extraction metadata and attributes in hoverable tooltips and a dedicated attributes panel [langextract/visualization.py:79-98](), [langextract/visualization.py:136-139]().
- **Environment Awareness**: Detects if running in a Jupyter/IPython environment to provide inline rendering [langextract/visualization.py:49-60]().

**Sources:** [langextract/visualization.py:63-176](), [langextract/visualization.py:179-193]()

---

## The `lx.visualize()` Function

The visualization function is implemented in the `langextract.visualization` module and exposed as `lx.visualize()`.

### Function Signature

```python
def visualize(
    doc: data.AnnotatedDocument,
    optimize_for_gif: bool = False,
) -> str | HTML:
```

| Component | Details |
|-----------|---------|
| **Module** | `langextract.visualization` [langextract/visualization.py:1-22]() |
| **Parameters** | `doc: data.AnnotatedDocument`, `optimize_for_gif: bool` [langextract/visualization.py:346-349]() |
| **Return Type** | `str` (standard) or `IPython.display.HTML` (Jupyter) [langextract/visualization.py:356-359]() |

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `doc` | `data.AnnotatedDocument` | The document containing text and extractions to visualize. |
| `optimize_for_gif` | `bool` | If True, applies CSS optimizations (larger fonts, thicker highlights) suitable for screen recording/GIFs [langextract/visualization.py:172-175](). |

### Returns

The function adapts its return type based on the execution environment using the `_is_jupyter()` check [langextract/visualization.py:49-60]():

- **Standard Python**: Returns a `str` containing the full HTML document [langextract/visualization.py:388-390]().
- **Jupyter/Colab**: Returns an `IPython.display.HTML` object for immediate inline rendering [langextract/visualization.py:386-387]().

**Sources:** [langextract/visualization.py:346-391]()

---

## Visualization Pipeline

The following diagram shows how data flows from the `AnnotatedDocument` through the internal HTML generation logic.

```mermaid
graph TB
    subgraph "InputProcessing"
        ADOC["data.AnnotatedDocument"]
        FILTER["_filter_valid_extractions()"]
        COLORS["_assign_colors()"]
    end
    
    subgraph "HTMLGenerationLogic"
        GEN["visualize()"]
        TEXT_GEN["_build_highlighted_text()"]
        SPAN_GEN["_generate_span_points()"]
    end
    
    subgraph "OutputComponents"
        CSS["_VISUALIZATION_CSS"]
        JS["_VISUALIZATION_JS"]
        HTML_BODY["HTML Body + Controls"]
    end

    ADOC --> FILTER
    FILTER --> COLORS
    COLORS --> GEN
    GEN --> TEXT_GEN
    TEXT_GEN --> SPAN_GEN
    SPAN_GEN --> HTML_BODY
    CSS --> GEN
    JS --> GEN
    HTML_BODY --> FINAL["Final HTML / IPython.display.HTML"]
```

**Sources:** [langextract/visualization.py:179-193](), [langextract/visualization.py:196-209](), [langextract/visualization.py:346-391]()

---

## Data Transformation Flow

LangExtract maps extraction entities to HTML spans by calculating boundary points.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        EXT["data.Extraction"]
        CLASS["extraction_class: str"]
        TEXT_SPAN["extraction_text: str"]
        INTERVAL["char_interval: data.CharInterval"]
    end

    subgraph "VisualizationLogic"
        POINT["SpanPoint"]
        POS["position: int"]
        TYPE["tag_type: TagType"]
    end

    subgraph "HTMLOutputSpace"
        SPAN["&lt;span class='lx-highlight'&gt;"]
        STYLE["style='background-color: ...'"]
        DATA["data-idx='...'"]
    end

    INTERVAL -- "start_pos" --> POS
    INTERVAL -- "end_pos" --> POS
    CLASS -- "maps to" --> STYLE
    EXT -- "index" --> DATA
    TYPE -- "START/END" --> SPAN
```

### Key Internal Classes

1.  **`TagType` (Enum)**: Defines whether a boundary is the `START` or `END` of a highlighted span [langextract/visualization.py:211-216]().
2.  **`SpanPoint` (Dataclass)**: Represents a specific character position where an HTML tag must be inserted. It tracks the `position`, `tag_type`, and the associated `extraction` [langextract/visualization.py:219-228]().

**Sources:** [langextract/visualization.py:211-228]()

---

## HTML Highlighting Mechanism

The core logic for generating the highlighted text is found in `_build_highlighted_text()`.

1.  **Filtering**: It only processes extractions with valid `char_interval` values [langextract/visualization.py:196-209]().
2.  **Point Generation**: It creates a list of `SpanPoint` objects for every start and end position of every extraction [langextract/visualization.py:231-252]().
3.  **Sorting**: Points are sorted by character position. If positions are identical, `END` tags are prioritized over `START` tags to ensure proper nesting [langextract/visualization.py:246-249]().
4.  **Tag Insertion**: It iterates through the original text, inserting `<span ...>` or `</span>` tags at the calculated positions while escaping the text content for HTML safety [langextract/visualization.py:274-301]().

**Sources:** [langextract/visualization.py:231-306]()

---

## Interactive Features (JavaScript)

The `visualize()` function embeds a JavaScript block (`_VISUALIZATION_JS`) that manages the interactive state in the browser:

-   **Playback Control**: A timer-based loop that advances through extractions [langextract/visualization.py:410-425]().
-   **Highlighting**: Updates the `lx-current-highlight` CSS class to focus on the active entity [langextract/visualization.py:440-460]().
-   **Attributes Panel**: Dynamically populates a panel with the JSON attributes of the currently selected extraction [langextract/visualization.py:462-480]().
-   **Progress Slider**: Allows users to manually scrub through the sequence of extractions [langextract/visualization.py:482-486]().

**Sources:** [langextract/visualization.py:394-490]()

---

## Progress Reporting Utilities

LangExtract provides utility functions in `langextract/progress.py` to display progress bars for various operations, leveraging the `tqdm` library. These are particularly useful for long-running tasks like batch extractions, file downloads, or I/O operations.

### Key Functions

-   `create_download_progress_bar(total_size: int, url: str) -> tqdm.tqdm`: Creates a progress bar for file downloads, showing total size and the URL [tests/progress_test.py:29-36]().
-   `create_extraction_progress_bar(iterable: Iterable[Any], model_info: str | None) -> tqdm.tqdm`: Generates a progress bar for extraction processes, including model information if available [tests/progress_test.py:38-45]().
-   `create_save_progress_bar(filepath: str) -> tqdm.tqdm`: Creates a progress bar for saving data to a file [tests/progress_test.py:47-54]().
-   `create_load_progress_bar(filepath: str) -> tqdm.tqdm`: Creates a progress bar for loading data from a file [tests/progress_test.py:47-54]().
-   `get_model_info(model: Any) -> str | None`: Extracts model identification (e.g., `model_id` or `model_url`) from a model object for display in progress bars [tests/progress_test.py:58-66]().
-   `format_extraction_stats(processed: int, total: int) -> str`: Formats a string showing processed vs. total items for extraction statistics [tests/progress_test.py:68-71]().
-   `format_extraction_progress(model_info: str | None) -> str`: Formats the description string for extraction progress bars [tests/progress_test.py:73-79]().

These functions ensure that users receive clear feedback on the status and progress of operations, enhancing the user experience, especially in interactive environments like Jupyter notebooks or command-line interfaces.

**Sources:** [tests/progress_test.py:29-79]()

---

## Integration Example

Visualization is typically the final step in an extraction pipeline.

```python
import langextract as lx

# 1. Extract data
doc = lx.extract(
    text_or_documents="Patient was prescribed 500mg of Amoxicillin.",
    prompt_description="Extract medications and dosages",
    model_id="gemini-1.5-flash"
)

# 2. Visualize (Returns HTML object in Notebooks)
lx.visualize(doc)
```

### Performance and Constraints
- **Overlapping Spans**: The current implementation handles overlapping spans by inserting tags in the order they appear in the sorted `SpanPoint` list [langextract/visualization.py:246-249]().
- **Escaping**: All text content and attribute values are escaped using `html.escape` to prevent XSS when visualizing untrusted LLM outputs [langextract/visualization.py:276-278](), [langextract/visualization.py:321-323]().

**Sources:** [langextract/visualization.py:15-22](), [langextract/visualization.py:274-301]()

---

# Page: Tokenizer API

# Tokenizer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [langextract/chunking.py](langextract/chunking.py)
- [langextract/core/tokenizer.py](langextract/core/tokenizer.py)
- [langextract/data.py](langextract/data.py)
- [langextract/data_lib.py](langextract/data_lib.py)
- [langextract/tokenizer.py](langextract/tokenizer.py)
- [tests/chunking_test.py](tests/chunking_test.py)
- [tests/tokenizer_test.py](tests/tokenizer_test.py)

</details>





## Purpose and Scope

This document provides comprehensive API reference for LangExtract's tokenization system. The tokenizer API is responsible for segmenting text into tokens and maintaining precise character-level position information, which enables accurate alignment of LLM-extracted entities back to their source text locations [langextract/core/tokenizer.py:15-21]().

For information about how tokenizers integrate into the extraction pipeline, see section 3.4. For data structure definitions that use tokenizer outputs, see section 5.2.

## Overview

The tokenization system provides a pluggable architecture for text segmentation strategies. All tokenizers implement a common `Tokenizer` abstract base class and produce `TokenizedText` objects containing sequences of `Token` instances with precise character intervals [langextract/core/tokenizer.py:134-179]().

### System Architecture

```mermaid
graph TB
    subgraph "Tokenizer Interface"
        BASE["Tokenizer<br/>(Abstract Interface)"]
        TOKENIZE["tokenize(text: str)<br/>→ TokenizedText"]
    end
    
    subgraph "Built-in Implementations"
        REGEX["RegexTokenizer<br/>(Default)"]
        UNICODE["UnicodeTokenizer<br/>(Non-spaced languages)"]
    end
    
    subgraph "Data Structures"
        TOKENIZED["TokenizedText<br/>text, tokens"]
        TOKEN["Token<br/>index, token_type, char_interval"]
        CHAR_INT["CharInterval<br/>start_pos, end_pos"]
        TOKEN_TYPE["TokenType<br/>WORD, NUMBER, PUNCTUATION"]
    end
    
    subgraph "Utility Functions"
        TOKENIZE_FN["tokenize(text)<br/>Uses RegexTokenizer"]
        TOKENS_TEXT["tokens_text(tokens)<br/>Reconstruct text"]
        FIND_SENT["find_sentence_range(tokens, char_pos)<br/>Locate sentence bounds"]
    end
    
    BASE --> TOKENIZE
    REGEX --> BASE
    UNICODE --> BASE
    
    TOKENIZE --> TOKENIZED
    TOKENIZED --> TOKEN
    TOKEN --> CHAR_INT
    TOKEN --> TOKEN_TYPE
    
    TOKENIZE_FN --> REGEX
    TOKENS_TEXT --> TOKEN
    FIND_SENT --> TOKEN
```

**Sources:** [langextract/core/tokenizer.py:35-50](), [langextract/core/tokenizer.py:165-228]()

## Core Data Structures

### CharInterval

Represents a character-level position range in source text. This is the fundamental unit for text alignment [langextract/core/tokenizer.py:66-76]().

| Field | Type | Description |
|-------|------|-------------|
| `start_pos` | `int` | Zero-based starting character position (inclusive) |
| `end_pos` | `int` | Zero-based ending character position (exclusive) |

**Sources:** [langextract/core/tokenizer.py:66-76]()

### TokenInterval

Represents a token-level position range, referencing token indices rather than character positions [langextract/core/tokenizer.py:79-91]().

| Field | Type | Description |
|-------|------|-------------|
| `start_index` | `int` | Zero-based starting token index (inclusive) |
| `end_index` | `int` | Zero-based ending token index (exclusive) |

**Sources:** [langextract/core/tokenizer.py:79-91]()

### TokenType

Enumeration of token categories produced during tokenization [langextract/core/tokenizer.py:94-106]().

| Value | Description |
|-------|-------------|
| `WORD` | Alphabetic word tokens |
| `NUMBER` | Numeric tokens |
| `PUNCTUATION` | Punctuation marks |

**Sources:** [langextract/core/tokenizer.py:94-106]()

### Token

Individual token with type classification and position information. It also tracks if it is the first token after a newline for formatting analysis [langextract/core/tokenizer.py:109-132]().

| Field | Type | Description |
|-------|------|-------------|
| `index` | `int` | Zero-based token position in sequence |
| `token_type` | `TokenType` | Classification of token content |
| `char_interval` | `CharInterval` | Character position in source text |
| `first_token_after_newline`| `bool` | True if the token follows a newline/CR |

**Sources:** [langextract/core/tokenizer.py:109-132]()

### TokenizedText

Complete tokenization result containing the original text and token sequence [langextract/core/tokenizer.py:134-146]().

| Field | Type | Description |
|-------|------|-------------|
| `text` | `str` | Original source text |
| `tokens` | `list[Token]` | Ordered sequence of tokens with positions |

**Sources:** [langextract/core/tokenizer.py:134-146]()

## Tokenizer Interface

### Tokenizer (Base Class)

Abstract base class defining the tokenizer contract [langextract/core/tokenizer.py:165-179]().

```mermaid
classDiagram
    class Tokenizer {
        <<abstract>>
        +tokenize(text: str) TokenizedText
    }
    
    class RegexTokenizer {
        +tokenize(text: str) TokenizedText
    }
    
    class UnicodeTokenizer {
        +tokenize(text: str) TokenizedText
    }
    
    Tokenizer <|-- RegexTokenizer
    Tokenizer <|-- UnicodeTokenizer
    
    class TokenizedText {
        +text: str
        +tokens: list~Token~
    }
    
    RegexTokenizer --> TokenizedText
    UnicodeTokenizer --> TokenizedText
```

**Sources:** [langextract/core/tokenizer.py:165-180]()

## Built-in Tokenizers

### RegexTokenizer

The default tokenizer using regular expression patterns. It is faster than `UnicodeTokenizer` for English text because it skips involved Unicode handling [langextract/core/tokenizer.py:180-228]().

**Characteristics:**
- Uses regex patterns to split text into words, digits, or symbols [langextract/core/tokenizer.py:148-158]().
- Groups identical symbols (e.g., "!!") but splits mixed ones [langextract/core/tokenizer.py:150-151]().
- Optimized newline detection without text slicing using `text.find("\n", previous_end, start_pos)` [langextract/core/tokenizer.py:213-218]().

**Sources:** [langextract/core/tokenizer.py:180-228]()

### UnicodeTokenizer

A tokenizer that uses Unicode-aware segmentation, essential for non-spaced languages (Japanese, Chinese, etc.).

**Characteristics:**
- Preserves indices by not normalizing text to NFC [langextract/core/tokenizer.py:139-140]().
- Handles character categories using `unicodedata` and `regex` modules [langextract/core/tokenizer.py:28-30]().

**Sources:** [langextract/core/tokenizer.py:46](), [langextract/core/tokenizer.py:139-140]()

## Utility Functions

### tokenize()

Convenience function that tokenizes text using the default `RegexTokenizer` instance [langextract/core/tokenizer.py:230-241]().

**Sources:** [langextract/core/tokenizer.py:230-241]()

### tokens_text()

Reconstructs the text within a specific interval of tokens [langextract/core/tokenizer.py:244-266]().

**Function Signature:**
```python
def tokens_text(
    tokenized_text: TokenizedText, 
    token_interval: TokenInterval
) -> str:
```

**Sources:** [langextract/core/tokenizer.py:244-266]()

### find_sentence_range()

Locates sentence boundaries around a character position by looking for sentence-ending punctuation [langextract/core/tokenizer.py:269-331](). It uses patterns to identify common sentence endings while avoiding false positives from known abbreviations like "Mr." or "Dr." [langextract/core/tokenizer.py:152-162]().

**Sources:** [langextract/core/tokenizer.py:269-331](), [langextract/core/tokenizer.py:152-162]()

## Integration with Chunking

The `chunking` library heavily utilizes the Tokenizer API to break documents into chunks of sentences that fit within model context windows [langextract/chunking.py:15-21](). Classes like `TextChunk` store `TokenInterval` and provide properties like `chunk_text` which internally call `get_token_interval_text` [langextract/chunking.py:39-108]().

### Code Entity Space Bridge

```mermaid
graph LR
    subgraph "Natural Language Processing"
        SENT["Sentence Detection"]
        CHUNK["Text Chunking"]
    end
    
    subgraph "langextract.chunking Entities"
        S_ITER["SentenceIterator"]
        C_ITER["ChunkIterator"]
        T_CHUNK["TextChunk"]
        G_TI_T["get_token_interval_text()"]
    end
    
    subgraph "langextract.core.tokenizer Entities"
        TOK_TEXT["TokenizedText"]
        T_INT["TokenInterval"]
        TOK_FN["tokens_text()"]
    end
    
    SENT --> S_ITER
    CHUNK --> C_ITER
    
    S_ITER --> TOK_TEXT
    C_ITER --> TOK_TEXT
    
    S_ITER -- "yields" --> T_INT
    C_ITER -- "yields" --> T_CHUNK
    
    T_CHUNK --> G_TI_T
    G_TI_T --> TOK_FN
```

**Sources:** [langextract/chunking.py:31-48](), [langextract/chunking.py:169-213](), [langextract/chunking.py:233-255](), [langextract/chunking.py:100-108]()

## Error Handling

### BaseTokenizerError
Base class for all tokenizer-related errors [langextract/core/tokenizer.py:53-54]().

### InvalidTokenIntervalError
Raised when a token interval is invalid or out of range [langextract/core/tokenizer.py:57-58]().

### SentenceRangeError
Raised when the start token index for a sentence is out of range during sentence boundary detection [langextract/core/tokenizer.py:61-62]().

**Sources:** [langextract/core/tokenizer.py:53-62]()

## Module Exports and Compatibility

The library provides a compatibility shim at `langextract/tokenizer.py` that re-exports all functionality from `langextract.core.tokenizer` for backward compatibility [langextract/tokenizer.py:15-25]().

| Export | Type | Description |
|--------|------|-------------|
| `Tokenizer` | Class | Abstract tokenizer interface |
| `RegexTokenizer` | Class | Default regex-based tokenizer |
| `UnicodeTokenizer` | Class | Unicode-aware tokenizer |
| `TokenizedText` | Dataclass | Tokenization result |
| `Token` | Dataclass | Individual token with position |
| `CharInterval` | Dataclass | Character position range |
| `TokenInterval` | Dataclass | Token index range |
| `TokenType` | Enum | Token classification |
| `tokenize()` | Function | Convenience tokenization function |
| `tokens_text()` | Function | Reconstruct text from tokens |
| `find_sentence_range()` | Function | Locate sentence boundaries |

**Sources:** [langextract/core/tokenizer.py:35-50](), [langextract/tokenizer.py:25]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)

</details>



This document provides practical examples demonstrating LangExtract's capabilities across different extraction scenarios, document sizes, model providers, and domains. Each example illustrates specific configuration patterns and best practices for common use cases.

For detailed API reference of the functions and parameters used in these examples, see [API Reference](#5). For information on configuring specific model providers, see [Provider Guide](#4). For creating custom extraction workflows, see [Extraction Pipeline](#3.1).

## Overview of Example Scenarios

LangExtract supports a wide range of extraction scenarios through configuration of parameters in the `lx.extract()` function. The examples in this section demonstrate different combinations of:

- **Document scale**: Single paragraphs to full-length novels [docs/examples/longer_text_example.md:3-3]().
- **Model providers**: Cloud-based (Gemini, OpenAI) and local (Ollama).
- **Domain specificity**: General text to specialized medical/clinical content [docs/examples/medication_examples.md:3-3]().
- **Language support**: English and non-English text with appropriate tokenizers.
- **Processing strategies**: Sequential passes, parallel processing, and chunking.

```mermaid
graph TB
    subgraph "Example Categories"
        LONG["Long Documents<br/>(6.1)"]
        OLLAMA["Ollama Local LLMs<br/>(6.2)"]
        CLOUD["Cloud Providers<br/>(6.3)"]
        DOMAIN["Domain-Specific<br/>(6.4)"]
        ADVANCED["Advanced Config<br/>(6.5)"]
    end
    
    subgraph "Core Configuration Parameters"
        MODEL["model_id<br/>Provider selection"]
        SCALE["extraction_passes<br/>max_workers<br/>max_char_buffer"]
        FORMAT["fence_output<br/>use_schema_constraints"]
        TOKEN["tokenizer<br/>UnicodeTokenizer"]
        RESOLVER["resolver_params<br/>Alignment config"]
    end
    
    subgraph "Code Entities"
        EXTRACT["lx.extract()<br/>Main entry point"]
        EXDATA["ExampleData<br/>Few-shot examples"]
        ANNOTDOC["AnnotatedDocument<br/>Result structure"]
        VIZ["lx.visualize()<br/>HTML generation"]
        IO["lx.io.save_annotated_documents()"]
    end
    
    LONG --> SCALE
    LONG --> EXTRACT
    
    OLLAMA --> MODEL
    OLLAMA --> FORMAT
    
    CLOUD --> MODEL
    CLOUD --> FORMAT
    
    DOMAIN --> EXDATA
    DOMAIN --> EXTRACT
    DOMAIN --> TOKEN
    
    ADVANCED --> RESOLVER
    ADVANCED --> MODEL
    
    EXTRACT --> ANNOTDOC
    ANNOTDOC --> IO
    ANNOTDOC --> VIZ
```

**Sources:** [docs/examples/medication_examples.md:1-20](), [docs/examples/longer_text_example.md:1-10]()

## Configuration Pattern Matrix

Different example scenarios require different configuration patterns. This table summarizes the key parameters and their typical values across use cases:

| Use Case | `model_id` | `fence_output` | `use_schema_constraints` | `tokenizer` | Key Parameters |
|----------|-----------|----------------|-------------------------|-------------|----------------|
| Long Documents | `gemini-3.5-flash` | `False` | `True` | `RegexTokenizer` | `extraction_passes=3`, `max_workers=20`, `max_char_buffer=1000` [docs/examples/longer_text_example.md:71-73]() |
| Ollama Local | `gemma2:2b` | `False` | `False` | `RegexTokenizer` | `model_url="http://localhost:11434"` |
| Cloud Providers | `gemini-2.5-pro` / `gpt-4o` | `False` / `True` | `True` / `False` | `RegexTokenizer` | `api_key` required |
| Medical Text | `gemini-2.5-pro` | `False` | `True` | `RegexTokenizer` | Domain-specific `ExampleData` [docs/examples/medication_examples.md:33-52]() |
| Japanese Text | `gemini-3.5-flash` | `False` | `True` | `UnicodeTokenizer` | `tokenizer=UnicodeTokenizer()` |

**Sources:** [docs/examples/longer_text_example.md:66-74](), [docs/examples/medication_examples.md:46-52]()

## Extraction Pipeline Configuration Flow

The following diagram shows how configuration parameters flow through the extraction pipeline and affect different processing stages:

```mermaid
graph TB
    subgraph "Configuration Input"
        MODELID["model_id parameter"]
        APIKEY["api_key parameter<br/>or environment variable"]
        LMPARAMS["language_model_params dict"]
        EXTPARAMS["extraction_passes<br/>max_workers<br/>max_char_buffer"]
        TOKPARAM["tokenizer parameter"]
        RESPARAM["resolver_params dict"]
    end
    
    subgraph "Provider Resolution Stage"
        FACTORY["factory.create_model()"]
        ROUTER["router.resolve()"]
        PROVIDER["GeminiLanguageModel<br/>OpenAILanguageModel<br/>OllamaLanguageModel"]
    end
    
    subgraph "Prompt Generation Stage"
        PROMPT["prompting.create_prompt()"]
        EXAMPLES["ExampleData instances"]
        VALIDATION["prompt_validation.validate_prompt_alignment()"]
    end
    
    subgraph "Inference Stage"
        INFER["provider.infer()"]
        SCHEMA["get_schema_class()"]
        FENCED["fence_output flag"]
        BATCH["gemini_batch.BatchConfig"]
    end
    
    subgraph "Resolution Stage"
        TOKENIZE["tokenizer.tokenize()"]
        RESOLVE["Resolver.resolve()"]
    end
    
    subgraph "Output Stage"
        ANNOTATE["Annotator.annotate_text()"]
        EXTRACTION["Extraction instances"]
        ANNOTDOC["AnnotatedDocument"]
    end
    
    MODELID --> FACTORY
    APIKEY --> FACTORY
    LMPARAMS --> FACTORY
    FACTORY --> ROUTER
    ROUTER --> PROVIDER
    
    EXAMPLES --> PROMPT
    EXAMPLES --> VALIDATION
    PROMPT --> INFER
    
    PROVIDER --> INFER
    SCHEMA -.->|if use_schema_constraints=True| INFER
    FENCED -.->|if fence_output=True| INFER
    
    EXTPARAMS -.->|Controls chunking and parallelism| INFER
    LMPARAMS -.->|Configures BatchConfig| BATCH
    BATCH -.->|Triggers Batch API| INFER
    
    TOKPARAM --> TOKENIZE
    RESPARAM --> RESOLVE
    
    INFER --> RESOLVE
    TOKENIZE --> RESOLVE
    
    RESOLVE --> ANNOTATE
    ANNOTATE --> EXTRACTION
    EXTRACTION --> ANNOTDOC
```

## Long Documents <a id="6.1"></a>

Processing long documents requires configuration adjustments to handle document size efficiently while maintaining extraction quality. The Romeo and Juliet example (approx. 44,000 tokens) demonstrates optimal settings. For details, see [Long Documents](#6.1).

### Key Parameters for Scale
- `extraction_passes=3`: Improves recall by performing independent extraction runs and merging non-overlapping results [docs/examples/longer_text_example.md:71-71](), [docs/examples/longer_text_example.md:154-158]().
- `max_workers=20`: Enables parallel processing of document chunks for speed [docs/examples/longer_text_example.md:72-72]().
- `max_char_buffer=1000`: Uses smaller context windows to improve accuracy by reducing the "needle-in-a-haystack" effect [docs/examples/longer_text_example.md:73-73]().

**Sources:** [docs/examples/longer_text_example.md:66-74](), [docs/examples/longer_text_example.md:154-157]()

## Using Local LLMs with Ollama <a id="6.2"></a>

Local inference with Ollama eliminates API key requirements and enables offline operation. LangExtract includes a built-in `OllamaLanguageModel` provider. For details, see [Using Local LLMs with Ollama](#6.2).

### Configuration Requirements
- **Model ID**: Any model pulled to Ollama (e.g., `gemma2:2b`).
- **Model URL**: Typically `http://localhost:11434`.
- **Fencing**: Often requires `fence_output=False` depending on the local model's instruction following.

## Using Cloud Providers <a id="6.3"></a>

Cloud-based models like Google Gemini and OpenAI GPT-4 offer high reasoning capabilities. For details, see [Using Cloud Providers](#6.3).

- **Gemini**: Recommended default (`gemini-3.5-flash`). Supports `use_schema_constraints=True` for robust structured output.
- **Vertex AI Batch**: Large workloads can use the Vertex AI Batch API via `BatchConfig` to reduce costs.
- **OpenAI**: Often requires `fence_output=True` as the parser expects JSON/YAML within markdown code fences.

## Domain-Specific and Non-English Examples <a id="6.4"></a>

Domain-specific extraction requires carefully crafted `ExampleData` instances. The medication extraction example shows how to link entities (medications) to their attributes (dosage, frequency) using the `attributes` dictionary. For non-English text, appropriate tokenizers are crucial. For details, see [Domain-Specific and Non-English Examples](#6.4).

### Medical Text Example
```python
# Example of grouping attributes to a medication
lx.data.Extraction(
    extraction_class="medication",
    extraction_text="Aspirin",
    attributes={"medication_group": "Aspirin"}
),
lx.data.Extraction(
    extraction_class="dosage",
    extraction_text="100mg",
    attributes={"medication_group": "Aspirin"}
)
```
[docs/examples/medication_examples.md:125-134]()

**Sources:** [docs/examples/medication_examples.md:19-164]()

### Non-English Text Example
- **UnicodeTokenizer**: Used for character-level tokenization in CJK languages to ensure precise alignment.

## Advanced Configuration <a id="6.5"></a>

Advanced scenarios involve fine-tuning the `resolver_params` for alignment or configuring Vertex AI for batch processing. For details, see [Advanced Configuration](#6.5).

- **Resolver Tuning**: Adjusting fuzzy matching thresholds and search distances.
- **Vertex AI Batch**: Enabling `language_model_params={"vertexai": True, "batch": {"enabled": True, "enable_caching": True}}` for cost-effective large-scale processing with GCS-based caching.

---

# Page: Long Documents

# Long Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)
- [langextract/chunking.py](langextract/chunking.py)
- [langextract/core/tokenizer.py](langextract/core/tokenizer.py)
- [tests/chunking_test.py](tests/chunking_test.py)
- [tests/tokenizer_test.py](tests/tokenizer_test.py)

</details>



## Purpose and Scope

This page describes strategies for extracting structured information from long documents using LangExtract. It covers the key parameters that control text chunking, parallel processing, and multi-pass extraction to optimize accuracy and performance when working with documents that exceed typical LLM context windows.

For basic extraction concepts, see [Quick Start Example](). For details on the underlying tokenization system used for chunking, see [Tokenization and Alignment]().

---

## Overview

LangExtract processes long documents by dividing them into overlapping chunks, processing multiple chunks in parallel, and optionally performing multiple extraction passes to improve recall. Four key parameters control this behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `max_char_buffer` | `int` | 1000 | Maximum characters per chunk sent to the LLM |
| `max_workers` | `int` | 10 | Maximum concurrent API requests for parallel processing |
| `extraction_passes` | `int` | 1 | Number of sequential extraction attempts over the entire document |
| `batch_length` | `int` | 10 | Number of chunks processed per batch |

Sources: [langextract/annotation.py:120-123](), [langextract/annotation.py:228-235](), [docs/examples/longer_text_example.md:66-74]()

---

## Text Chunking with `max_char_buffer`

The `max_char_buffer` parameter controls how LangExtract divides long documents into processable chunks. Smaller buffer sizes can improve extraction accuracy by providing more focused context to the LLM, but increase the total number of API calls.

### How Chunking Works

The `chunking` module provides the logic for splitting documents. It utilizes a `SentenceIterator` to identify boundaries and a `ChunkIterator` to aggregate these into buffers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DOC["Long Document Text"]
        SENT["Sentences (identified by chunking.SentenceIterator)"]
    end

    subgraph "Code Entity Space"
        TOKENIZER["tokenizer.RegexTokenizer"]
        T_TEXT["tokenizer.TokenizedText"]
        C_ITER["chunking.ChunkIterator"]
        CHUNK["chunking.TextChunk"]
    end

    DOC --> TOKENIZER
    TOKENIZER --> T_TEXT
    T_TEXT --> C_ITER
    C_ITER --> SENT
    SENT --> CHUNK
```

**Diagram: Document to TextChunk Implementation Flow**

The `annotation._document_chunk_iterator` function uses `chunking.ChunkIterator` to divide the document into `chunking.TextChunk` objects based on `max_char_buffer` [langextract/annotation.py:118-160](). It then processes each chunk through the LLM. Finally, the system aligns all extractions back to their source positions.

**Cost Impact**: Each chunk requires a separate API call. A 150,000 character document with `max_char_buffer=1000` generates approximately 150 API calls (excluding any overlap).

Sources: [langextract/annotation.py:152-160](), [langextract/chunking.py:39-49](), [langextract/chunking.py:152-157](), [docs/examples/longer_text_example.md:73-76]()

### Implementation Details: `ChunkIterator`
The `ChunkIterator` in `langextract/chunking.py` handles the logic of grouping sentences. If a single sentence exceeds `max_char_buffer`, it is further broken down into smaller chunks to ensure the LLM constraints are met [langextract/chunking.py:321-364]().

Sources: [langextract/chunking.py:321-364](), [tests/chunking_test.py:111-163]()

---

## Parallel Processing with `max_workers` and `batch_length`

LangExtract processes multiple document chunks concurrently to improve throughput. The `max_workers` parameter controls parallelism, while `batch_length` determines how many chunks are grouped per batch.

### Parallelization Architecture

```mermaid
graph LR
    subgraph "Batch Processing Logic"
        ANNOTATOR["annotation.Annotator"]
        BATCH_GEN["more_itertools.batched"]
        
        subgraph "Concurrent Execution"
            POOL["concurrent.futures.ThreadPoolExecutor"]
            W1["Worker (max_workers)"]
        end
        
        LLM["core.base_model.BaseLanguageModel.infer()"]
    end
    
    ANNOTATOR --> BATCH_GEN
    BATCH_GEN --> POOL
    POOL --> W1
    W1 --> LLM
```

**Diagram: Parallel Chunk Processing implementation**

The `Annotator.annotate_documents` method groups chunks into batches using `more_itertools.batched` [langextract/annotation.py:228-255](). It distributes them across workers (count = `max_workers`) using a thread pool. Each worker invokes the language model's `infer()` method with the specific prompt for that chunk.

**Key Relationship**: Effective parallelization is limited by `min(batch_length, max_workers)`. If `batch_length < max_workers`, only `batch_length` workers are utilized simultaneously.

Sources: [langextract/annotation.py:228-255](), [docs/examples/longer_text_example.md:72-74]()

---

## Sequential Extraction Passes with `extraction_passes`

The `extraction_passes` parameter enables multiple independent extraction attempts over the entire document to improve recall. The system merges results from all passes, with the first extraction winning for overlapping entities.

### Multi-Pass Extraction Flow

```mermaid
sequenceDiagram
    participant User
    participant Annotator as "annotation.Annotator"
    participant Pass as "Extraction Pass"
    participant Merger as "annotation._merge_non_overlapping_extractions"
    
    User->>Annotator: extraction_passes=3
    
    loop For each pass
        Annotator->>Pass: Process all chunks (Parallel)
        Pass-->>Annotator: list[data.Extraction]
    end
    
    Annotator->>Merger: Combine all extraction lists
    Note right of Merger: First-come, first-served<br/>for overlapping intervals
    Merger-->>Annotator: merged_extractions
    Annotator-->>User: AnnotatedDocument
```

**Diagram: Multi-Pass Extraction and Merging**

Each pass independently processes the entire document. The `Annotator` performs all passes and merges results using `_merge_non_overlapping_extractions`, which ensures that if two extractions from different passes overlap, the one from the earlier pass is preserved [langextract/annotation.py:46-84]().

Sources: [langextract/annotation.py:46-84](), [docs/examples/longer_text_example.md:154-158]()

### Cost Implications

**WARNING**: Each additional pass reprocesses all tokens, potentially multiplying API costs:

| `extraction_passes` | Token Processing Multiplier |
|---------------------|---------------------------|
| 1 | 1x (baseline) |
| 2 | 2x |
| 3 | 3x |

Sources: [docs/examples/longer_text_example.md:9-10](), [docs/examples/longer_text_example.md:154-158]()

---

## Complete Configuration Example

Processing a large text file (e.g., a play) with optimized settings:

```python
import langextract as lx

# Define comprehensive prompt and examples for complex literary text
prompt = textwrap.dedent("""\
    Extract characters, emotions, and relationships from the given text.

    Provide meaningful attributes for every entity to add context and depth.

    Important: Use exact text from the input for extraction_text. Do not paraphrase.
    Extract entities in order of appearance with no overlapping text spans.

    Note: In play scripts, speaker names appear in ALL-CAPS followed by a period.""")

examples = [
    lx.data.ExampleData(
        text=textwrap.dedent("""\
            ROMEO. But soft! What light through yonder window breaks?
            It is the east, and Juliet is the sun.
            JULIET. O Romeo, Romeo! Wherefore art thou Romeo?"""),
        extractions=[
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="ROMEO",
                attributes={"emotional_state": "wonder"}
            ),
            lx.data.Extraction(
                extraction_class="emotion",
                extraction_text="But soft!",
                attributes={"feeling": "gentle awe", "character": "Romeo"}
            ),
            lx.data.Extraction(
                extraction_class="relationship",
                extraction_text="Juliet is the sun",
                attributes={"type": "metaphor", "character_1": "Romeo", "character_2": "Juliet"}
            ),
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="JULIET",
                attributes={"emotional_state": "yearning"}
            ),
            lx.data.Extraction(
                extraction_class="emotion",
                extraction_text="Wherefore art thou Romeo?",
                attributes={"feeling": "longing question", "character": "Juliet"}
            ),
        ]
    )
]

# Process full Romeo & Juliet with optimized settings
result = lx.extract(
    text_or_documents="https://www.gutenberg.org/files/1513/1513-0.txt",
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-3.5-flash",
    extraction_passes=3,      # Multiple passes for improved recall
    max_workers=20,           # Parallel processing for speed
    max_char_buffer=1000      # Smaller contexts for better accuracy
)
```

Sources: [docs/examples/longer_text_example.md:17-74](), [langextract/annotation.py:228-235]()

---

## Parameter Interaction Matrix

| Scenario | `max_char_buffer` | `max_workers` | `batch_length` | `extraction_passes` | Outcome |
|----------|-------------------|---------------|----------------|---------------------|---------|
| **Speed** | 2000 | 20 | 20 | 1 | Fewer calls, high parallelism |
| **Accuracy** | 500 | 10 | 10 | 3 | Focused context, high recall |
| **Balanced** | 1000 | 10 | 10 | 1 | Standard settings |

Sources: [langextract/annotation.py:120-123](), [docs/examples/longer_text_example.md:71-74]()

---

## Related Pages

- [Extraction Pipeline]() - Core pipeline architecture
- [Tokenization and Alignment]() - How chunking interacts with tokenization
- [Advanced Configuration]() - Vertex AI batch processing and resolver parameters

---

# Page: Using Local LLMs with Ollama

# Using Local LLMs with Ollama

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom_provider_plugin/test_example_provider.py](examples/custom_provider_plugin/test_example_provider.py)
- [examples/ollama/.dockerignore](examples/ollama/.dockerignore)
- [examples/ollama/Dockerfile](examples/ollama/Dockerfile)
- [examples/ollama/README.md](examples/ollama/README.md)
- [examples/ollama/demo_ollama.py](examples/ollama/demo_ollama.py)
- [examples/ollama/docker-compose.yml](examples/ollama/docker-compose.yml)
- [langextract/core/format_handler.py](langextract/core/format_handler.py)
- [tests/format_handler_test.py](tests/format_handler_test.py)
- [tests/test_ollama_integration.py](tests/test_ollama_integration.py)

</details>



This page documents the `OllamaLanguageModel` provider, which enables running extractions on local Ollama models without API keys. It covers setup, configuration parameters, authentication options, and deployment patterns.

For cloud providers, see [Built-in Providers](#4.1). For custom provider development, see [Creating Custom Providers](#4.3).

## Provider Architecture

The `OllamaLanguageModel` class [langextract/providers/ollama.py:147-466]() implements local model inference through HTTP requests to an Ollama server. It is designed to bridge the gap between LangExtract's structured extraction pipeline and Ollama's local inference API.

### Provider Registration and Resolution

The provider is registered with the `@router.register()` decorator [langextract/providers/ollama.py:142-145]() using patterns from `patterns.OLLAMA_PATTERNS` with priority `patterns.OLLAMA_PRIORITY`. This allows the `lx.extract()` function to automatically route requests to Ollama based on the `model_id`.

**Code Entity Space Mapping**

```mermaid
graph LR
    subgraph "lx.extract() Call"
        A["model_id='gemma2:2b'"]
    end
    
    subgraph "router.py Resolution"
        B["router.resolve()"]
        C["OLLAMA_PATTERNS"]
        D["Pattern Matching"]
    end
    
    subgraph "OllamaLanguageModel"
        E["__init__()"]
        F["_model"]
        G["_model_url"]
        H["infer()"]
        I["_ollama_query()"]
    end
    
    subgraph "HTTP Layer"
        J["requests.post()"]
        K["/api/generate endpoint"]
    end
    
    subgraph "Ollama Server"
        L["localhost:11434"]
        M["Model Engine"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

Sources: [langextract/providers/ollama.py:142-147](), [langextract/providers/router.py:65-107](), [langextract/providers/patterns.py]()

## Prerequisites and Setup

### Installing Ollama

Ollama must be installed and running before using `OllamaLanguageModel`. Users can verify connectivity using the `/api/tags` endpoint as seen in demo helpers [examples/ollama/demo_ollama.py:67-73]().

```bash
# Install from https://ollama.ai
ollama pull gemma2:2b
ollama serve
```

The default server URL is `_OLLAMA_DEFAULT_MODEL_URL = 'http://localhost:11434'` [langextract/providers/ollama.py:105]().

### Docker Deployment

For containerized environments, a `docker-compose.yml` is provided to orchestrate the Ollama service and the LangExtract application [examples/ollama/docker-compose.yml:15-40]().

```yaml
services:
  ollama:
    image: ollama/ollama:0.5.4
    ports:
      - "127.0.0.1:11434:11434"
    volumes:
      - ollama-data:/root/.ollama
    command: serve
```

The `langextract` service in the `docker-compose.yml` builds a Docker image from `examples/ollama/Dockerfile` [examples/ollama/docker-compose.yml:31](), which installs `langextract` and copies the `demo_ollama.py` script [examples/ollama/Dockerfile:19-21](). It then runs the demo, ensuring the Ollama service is healthy before starting [examples/ollama/docker-compose.yml:33-34](). The `OLLAMA_HOST` environment variable is set to `http://ollama:11434` to allow the LangExtract container to communicate with the Ollama container [examples/ollama/docker-compose.yml:36]().

Sources: [examples/ollama/demo_ollama.py:67-73](), [examples/ollama/docker-compose.yml:15-40](), [langextract/providers/ollama.py:105](), [examples/ollama/Dockerfile:19-21]()

## Basic Usage

### Automatic Provider Resolution

The router automatically resolves Ollama model IDs based on standard naming conventions [langextract/providers/ollama.py:73-76]():

```python
import langextract as lx

result = lx.extract(
    text_or_documents="Isaac Asimov was a prolific science fiction writer.",
    model_id="gemma2:2b",  # Automatically selects OllamaLanguageModel
    prompt_description="Extract the person's name and field",
)
```

### Configuration via ModelConfig

Advanced configuration can be achieved using `lx.factory.ModelConfig` [examples/ollama/README.md:53-60]():

```python
config = lx.factory.ModelConfig(
    model_id="llama3.1:70b",
    provider_kwargs={
        "model_url": "http://localhost:11434",
        "timeout": 300,  # 5 minutes
    }
)
```

Sources: [langextract/providers/ollama.py:37-42](), [examples/ollama/README.md:53-60]()

## Constructor and Constants

### Constructor Parameters

The `OllamaLanguageModel.__init__()` method [langextract/providers/ollama.py:191-255]() accepts:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_id` | `str` | Required | Model identifier (e.g., `gemma2:2b`) |
| `model_url` | `str` | `'http://localhost:11434'` | Ollama server URL |
| `base_url` | `str` | `None` | Alias for `model_url` |
| `format_type` | `FormatType` | `FormatType.JSON` | Output format (JSON or YAML) |
| `timeout` | `int` | `None` | Request timeout in seconds |
| `api_key` | `str` | `None` | For proxied Ollama instances |

### Default Constants

Defined in [langextract/providers/ollama.py:105-109]():

```python
_OLLAMA_DEFAULT_MODEL_URL = 'http://localhost:11434'
_DEFAULT_TEMPERATURE = 0.1
_DEFAULT_TIMEOUT = 120
_DEFAULT_KEEP_ALIVE = 5 * 60  # 5 minutes
_DEFAULT_NUM_CTX = 2048
```

Sources: [langextract/providers/ollama.py:105-109](), [langextract/providers/ollama.py:191-255]()

## Authentication for Proxied Instances

The `OllamaLanguageModel` supports authentication [langextract/providers/ollama.py:153-155]() for proxied Ollama deployments. A warning is issued if an API key is provided for a localhost URL [langextract/providers/ollama.py:241-250]().

```python
model = OllamaLanguageModel(
    model_id="gemma2:2b",
    model_url="https://proxy.example.com",
    api_key="sk-test-key",
)
```

Sources: [langextract/providers/ollama.py:153-155](), [langextract/providers/ollama.py:241-250]()

## Inference and Request Parameters

### Request Parameter Flow

Core inference logic resides in `_ollama_query()` [langextract/providers/ollama.py:289-466](). It separates parameters into top-level keys (like `model`, `prompt`, `format`) and an `options` dictionary for model-specific tunables.

**Data Flow Diagram**

```mermaid
graph TB
    subgraph "infer() Method"
        A["batch_prompts"]
        B["**kwargs"]
    end
    
    subgraph "merge_kwargs()"
        C["Constructor _extra_kwargs"]
        D["Runtime kwargs"]
        E["Merged config"]
    end
    
    subgraph "_ollama_query() Logic"
        F["model"]
        G["temperature"]
        H["timeout"]
        I["num_ctx"]
        J["top_k/top_p"]
        K["stop sequences"]
    end
    
    subgraph "HTTP Payload"
        L["payload dict"]
        M["options dict"]
        N["POST /api/generate"]
    end
    
    A --> E
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    
    F --> L
    G --> M
    I --> M
    J --> M
    K --> L
    L --> N
    M --> L
```

### Supported Parameters

Parameters passed to `_ollama_query()` [langextract/providers/ollama.py:289-307]() map directly to the Ollama API:

- `temperature`: Maps to `options.temperature`.
- `num_ctx`: Maps to `options.num_ctx` (default 2048).
- `num_predict`: Maps to `options.num_predict` (from `max_output_tokens`).
- `timeout`: Controls the `requests` library timeout [langextract/providers/ollama.py:107]().

Sources: [langextract/providers/ollama.py:289-466](), [langextract/providers/base_model.py:42-88]()

## Format Handler Configuration

### Pre-configured Handler

The module exports `OLLAMA_FORMAT_HANDLER` [langextract/providers/ollama.py:133-139]() for consistent output formatting. Because Ollama's JSON mode expects a dictionary root, `use_wrapper=True` is set.

```python
OLLAMA_FORMAT_HANDLER = fh.FormatHandler(
    format_type=data.FormatType.JSON,
    use_wrapper=True,      # Creates {"extractions": [...]}
    use_fences=False,      # Ollama JSON mode returns raw JSON
)
```

### Usage in Extraction

```python
result = lx.extract(
    ...,
    resolver_params={"format_handler": ollama.OLLAMA_FORMAT_HANDLER},
)
```

The `OLLAMA_FORMAT_HANDLER` is specifically configured for Ollama's JSON mode, which typically returns raw JSON without code fences. This is demonstrated in `demo_ollama.py` [examples/ollama/demo_ollama.py:165](). The `FormatHandler` class [langextract/core/format_handler.py:49-104]() manages how examples are formatted for prompts and how model outputs are parsed, including handling of JSON/YAML fences and wrapper objects. The `test_format_and_parse` method in `FormatHandlerTest` [tests/format_handler_test.py:96-146]() verifies that the `FormatHandler` correctly formats examples with or without fences and wrappers, and parses model output accordingly.

Sources: [langextract/providers/ollama.py:133-139](), [examples/ollama/demo_ollama.py:165](), [langextract/core/format_handler.py:49-104](), [tests/format_handler_test.py:96-146]()

## Error Handling

The provider maps Ollama-specific failures to LangExtract's exception hierarchy [langextract/providers/ollama.py:437-466]():

1.  **404 Not Found**: Raises `InferenceConfigError`, suggesting the user run `ollama pull` [langextract/providers/ollama.py:460-463]().
2.  **ReadTimeout**: Raises `InferenceRuntimeError` with details on the timeout value and thread count [langextract/providers/ollama.py:445-452]().
3.  **Connection Errors**: Wrapped in `InferenceRuntimeError` with the `provider='Ollama'` attribute [langextract/providers/ollama.py:453-455]().

Sources: [langextract/providers/ollama.py:437-466]()

---

# Page: Using Cloud Providers

# Using Cloud Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/batch_api_example.md](docs/examples/batch_api_example.md)
- [langextract/providers/gemini_batch.py](langextract/providers/gemini_batch.py)
- [tests/test_gemini_batch_api.py](tests/test_gemini_batch_api.py)
- [tests/test_live_api.py](tests/test_live_api.py)

</details>



This page documents the configuration and usage of cloud-based language model providers with LangExtract, focusing on **OpenAI GPT-4**, **Google Gemini**, and **Vertex AI**. It covers API key configuration, model-specific parameters, and high-throughput batch processing.

---

## 1. Google Gemini & Vertex AI

LangExtract supports Google's Gemini models via the `GeminiLanguageModel` provider. This provider supports both the public Google AI API and the enterprise Vertex AI platform on Google Cloud.

### Authentication & Configuration
The provider automatically detects the environment based on the parameters passed to `lx.extract()` or the constructor.

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | `str` | Required for Google AI API (non-Vertex). [langextract/providers/gemini.py:126-128]() |
| `vertexai` | `bool` | Set to `True` to use Google Cloud Vertex AI. [langextract/providers/gemini.py:129]() |
| `project` | `str` | GCP Project ID (required for Vertex AI). [langextract/providers/gemini.py:130]() |
| `location` | `str` | GCP region (e.g., `us-central1`). [langextract/providers/gemini.py:131]()

### Vertex AI Batch Processing
For large, non-time-critical workloads, Vertex AI offers a Batch API that is significantly cheaper (~50%) than online predictions. LangExtract manages the entire lifecycle: GCS bucket creation, file upload, job polling, and result alignment. [docs/examples/batch_api_example.md:3-6]()

```python
batch_config = {
    "enabled": True,
    "threshold": 10,        # Minimum chunks to trigger batch mode
    "poll_interval": 30,    # Seconds between status checks
    "enable_caching": True, # Cache results in GCS to avoid re-runs
    "retention_days": 30,   # Auto-delete GCS data after 30 days
}

results = lx.extract(
    text_or_documents=large_text,
    model_id="gemini-3.5-flash",
    language_model_params={
        "vertexai": True,
        "project": "your-gcp-project",
        "batch": batch_config
    }
)
```

**Key Implementation Details:**
- **Storage:** Uses a dedicated GCS bucket: `gs://langextract-{project}-{location}-batch`. [docs/examples/batch_api_example.md:84-85]()
- **Routing:** Automatically switches to real-time API if the number of prompts is below the `threshold`. [tests/test_gemini_batch_api.py:152-155]()
- **Order Preservation:** Uses custom keys (e.g., `idx-000001`) in the JSONL files to ensure extractions are mapped back to the correct document chunks. [langextract/providers/gemini_batch.py:52]()
- **Job Monitoring:** Provides logging with direct links to the Google Cloud Console for tracking batch job status. [docs/examples/batch_api_example.md:148-155]()

**Sources:** [langextract/providers/gemini.py:120-150](), [langextract/providers/gemini_batch.py:69-122](), [docs/examples/batch_api_example.md:52-79](), [docs/examples/batch_api_example.md:84-85](), [docs/examples/batch_api_example.md:148-155]()

---

## 2. OpenAI (GPT-4o, GPT-4, GPT-3.5)

The `OpenAILanguageModel` provider interfaces with OpenAI's Chat Completions API. It supports standard sampling parameters and advanced features like parallel thread-based inference and reasoning models (o1/o3).

### API Key Configuration
The provider searches for keys in the following order:
1. `api_key` passed in `language_model_params`. [langextract/providers/openai.py:109-122]()
2. `OPENAI_API_KEY` environment variable. [tests/test_live_api.py:49]()

### Parallel Inference
Unlike Gemini (which often uses server-side batching), the OpenAI provider implements client-side parallelism using a `ThreadPoolExecutor`. This is controlled by the `max_workers` parameter. [langextract/providers/openai.py:54-55]()

```python
result = lx.extract(
    text_or_documents=docs,
    model_id="gpt-4o",
    language_model_params={
        "max_workers": 20, # Process 20 chunks concurrently
        "temperature": 0.0,
        "reasoning_effort": "high" # For o-series models
    }
)
```

### OpenAI Batch API
LangExtract supports the official OpenAI Batch API for 24-hour turnaround jobs. This is managed via the `openai_batch` module, which handles file uploads and job monitoring. [langextract/providers/openai_batch.py:52-72]()

**Sources:** [langextract/providers/openai.py:60-83](), [langextract/providers/openai_batch.py:15-30](), [tests/test_kwargs_passthrough.py:170-183](), [tests/test_live_api.py:49]()

---

## 3. Data Flow & Architecture

The following diagrams illustrate how high-level extraction requests are routed to cloud providers and how parameters are handled.

### Provider Resolution and Parameter Passthrough
This diagram shows how `lx.extract` uses the `factory` to resolve a provider and how `language_model_params` are injected into the specific cloud client.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["prompt_description"]
        TEXT["text_or_documents"]
    end

    subgraph "CodeEntitySpace"
        EXTRACT["lx.extract()"]
        RESOLVER["router.resolve()"]
        FACTORY["factory.create_model()"]
        
        subgraph "Providers"
            GEMINI["GeminiLanguageModel"]
            OPENAI["OpenAILanguageModel"]
        end
        
        subgraph "CloudSDKs"
            G_GENAI["google.genai.Client"]
            O_SDK["openai.OpenAI"]
        end
    end

    TEXT & PROMPT --> EXTRACT
    EXTRACT --> FACTORY
    FACTORY --> RESOLVER
    RESOLVER --> |"matches patterns.GEMINI_PATTERNS"| GEMINI
    RESOLVER --> |"matches patterns.OPENAI_PATTERNS"| OPENAI
    
    GEMINI --> |"maps params"| G_GENAI
    OPENAI --> |"maps params"| O_SDK
```
**Sources:** [langextract/providers/openai.py:37-40](), [langextract/providers/gemini.py:40-43](), [langextract/factory.py:25-40]()

### Batch Processing Workflow (Vertex AI)
This diagram maps the logical batch steps to the internal helper functions and classes in `gemini_batch.py`.

```mermaid
sequenceDiagram
    participant AD as "Annotator"
    participant GLM as "GeminiLanguageModel"
    participant GB as "gemini_batch.py"
    participant GCS as "google.cloud.storage"
    participant VAI as "VertexAIBatchAPI"

    AD->>GLM: "infer(prompts)"
    GLM->>GB: "infer_batch(prompts, cfg)"
    Note over GB: "_get_bucket_name()"
    GB->>GCS: "upload_from_filename(input.jsonl)"
    GB->>VAI: "client.batches.create()"
    
    loop Polling
        GB->>VAI: "client.batches.get()"
        VAI-->>GB: "JobState.JOB_STATE_RUNNING"
    end
    
    VAI-->>GB: "JobState.JOB_STATE_SUCCEEDED"
    GB->>GCS: "list_blobs(output_prefix)"
    GCS-->>GB: "predictions.jsonl"
    GB->>GB: "_extract_text_from_response()"
    GB-->>GLM: "List[ScoredOutput]"
    GLM-->>AD: "Iterator"
```
**Sources:** [langextract/providers/gemini_batch.py:153-174](), [langextract/providers/gemini_batch.py:350-400](), [tests/test_gemini_batch_api.py:81-116]()

---

## 4. Parameter Normalization

Cloud providers often use different names for the same concept. LangExtract normalizes these in the provider layer before passing them to the underlying SDKs.

| LangExtract Param | OpenAI Parameter | Gemini Parameter |
|-------------------|------------------|------------------|
| `max_output_tokens` | `max_tokens` | `max_output_tokens` |
| `temperature` | `temperature` | `temperature` |
| `stop` | `stop` | `stop_sequences` |
| `reasoning_effort` | `reasoning_effort` | N/A |

**Sources:** [langextract/providers/openai.py:117-131](), [langextract/providers/gemini.py:165-185](), [tests/test_kwargs_passthrough.py:170-183]()

---

# Page: Domain-Specific and Non-English Examples

# Domain-Specific and Non-English Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.gitignore](.gitignore)
- [benchmarks/benchmark.py](benchmarks/benchmark.py)
- [benchmarks/utils.py](benchmarks/utils.py)
- [docs/examples/japanese_extraction.md](docs/examples/japanese_extraction.md)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)

</details>



## Purpose and Scope

This document demonstrates how to apply LangExtract to domain-specific extraction tasks across different text types. While LangExtract is domain-agnostic and adapts to any extraction task through prompt engineering and few-shot examples, certain domains have characteristic patterns and requirements. This page covers:

1.  **Medical/Clinical Text** - Medication extraction, clinical notes, and relationship modeling.
2.  **Literary/Creative Text** - Character extraction, narrative analysis, and dialogue processing in large documents.
3.  **Non-English Text** - Specifically Japanese, highlighting the use of `UnicodeTokenizer` for languages without explicit word spacing.
4.  **Specialized Extraction Patterns** - Relationship grouping and multi-pass recall strategies.

Each domain example shows how to configure prompts, examples, and parameters for optimal extraction quality.

**Medical Disclaimer:** Medical examples are for illustrative purposes only to demonstrate LangExtract's baseline capabilities. They do not represent a finished or approved medical product, are not intended to diagnose or suggest treatment, and should not be used for medical advice. [docs/examples/medication_examples.md:5-5]()

**Sources:** [docs/examples/medication_examples.md:1-5](), [docs/examples/longer_text_example.md:1-4]()

---

## Medical Entity Extraction

LangExtract excels at extracting structured medical information from clinical text, a methodology rooted in research demonstrating that LLMs can significantly accelerate annotation for medical information extraction. [docs/examples/medication_examples.md:3-15]()

### Medical Extraction Workflow

This diagram bridges the clinical requirements to the LangExtract system components.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLINICAL["Clinical Text<br/>'Patient took 400 mg PO Ibuprofen...'"]
        RULES["Prompt Description<br/>'Extract medication name, dosage...'"]
    end

    subgraph "Code Entity Space [lx.extract]"
        EXAMPLES["lx.data.ExampleData<br/>(Few-shot examples)"]
        EXTRACTION["lx.data.Extraction<br/>(class='dosage', text='400 mg')"]
        ANNOTATOR["lx.annotation.Annotator<br/>(Core Logic)"]
        DOC["lx.data.AnnotatedDocument<br/>(Final Output)"]
    end

    subgraph "Medical Domain Schema"
        MED["medication"]
        DOSAGE["dosage"]
        ROUTE["route"]
        FREQ["frequency"]
    end

    CLINICAL --> ANNOTATOR
    RULES --> ANNOTATOR
    EXAMPLES --> ANNOTATOR

    MED --> EXAMPLES
    DOSAGE --> EXAMPLES

    ANNOTATOR --> EXTRACTION
    EXTRACTION --> DOC
```

**Sources:** [docs/examples/medication_examples.md:23-52](), [docs/examples/medication_examples.md:110-172]()

### Basic Named Entity Recognition (NER)

The simplest medical task identifies medication names and their attributes from clinical text. Each extraction is grounded to its exact position using the `char_interval` attribute of the `Extraction` class. [docs/examples/medication_examples.md:19-21](), [docs/examples/medication_examples.md:59-62]()

```python
import langextract as lx

# Define extraction prompt
prompt_description = "Extract medication information including medication name, dosage, route, frequency, and duration."

# Define example data
examples = [
    lx.data.ExampleData(
        text="Patient was given 250 mg IV Cefazolin TID for one week.",
        extractions=[
            lx.data.Extraction(extraction_class="dosage", extraction_text="250 mg"),
            lx.data.Extraction(extraction_class="route", extraction_text="IV"),
            lx.data.Extraction(extraction_class="medication", extraction_text="Cefazolin"),
            lx.data.Extraction(extraction_class="frequency", extraction_text="TID"),
            lx.data.Extraction(extraction_class="duration", extraction_text="for one week")
        ]
    )
]

result = lx.extract(
    text_or_documents="Patient took 400 mg PO Ibuprofen q4h for two days.",
    prompt_description=prompt_description,
    examples=examples,
    model_id="gemini-2.5-pro"
)
```

**Sources:** [docs/examples/medication_examples.md:23-52]()

---

## Relationship Extraction (RE)

For complex clinical notes where multiple medications are interleaved, LangExtract uses the `attributes` dictionary within `lx.data.Extraction` to group related information into logical entities. [docs/examples/medication_examples.md:96-98](), [docs/examples/medication_examples.md:125-130]()

### Relationship Grouping Pattern

This diagram shows how unstructured text segments are associated with specific code entities through shared attributes.

```mermaid
graph LR
    subgraph "Clinical Input Text"
        T1["'Lisinopril 10mg daily...'"]
        T2["'Metformin 500mg twice daily...'"]
    end

    subgraph "Code Entity Space [lx.data.Extraction]"
        E1["Extraction(class='medication', text='Lisinopril')"]
        E2["Extraction(class='dosage', text='10mg')"]
        E3["Extraction(class='medication', text='Metformin')"]
    end

    subgraph "Logical Mapping [attributes]"
        G1["'medication_group': 'Lisinopril'"]
        G2["'medication_group': 'Metformin'"]
    end

    T1 --> E1
    T1 --> E2
    T2 --> E3

    E1 --> G1
    E2 --> G1
    E3 --> G2
```

### Implementation with Attributes

By using a `medication_group` attribute, the LLM can link disparate text spans (like a medication name and its later-mentioned dosage) to the same clinical entity. [docs/examples/medication_examples.md:110-118]()

```python
# Define extraction prompt for relationships
prompt_description = """
Extract medications with their details, using attributes to group related information:
1. Each entity must have a 'medication_group' attribute linking it to its medication.
2. All details about a medication should share the same medication_group value.
"""

# Example with medication groups
examples = [
    lx.data.ExampleData(
        text="Patient takes Aspirin 100mg daily and Simvastatin 20mg at bedtime.",
        extractions=[
            lx.data.Extraction(
                extraction_class="medication",
                extraction_text="Aspirin",
                attributes={"medication_group": "Aspirin"}
            ),
            lx.data.Extraction(
                extraction_class="dosage",
                extraction_text="100mg",
                attributes={"medication_group": "Aspirin"}
            )
        ]
    )
]
```

**Sources:** [docs/examples/medication_examples.md:110-144]()

---

## Literary and Creative Text

LangExtract is capable of processing entire literary works (e.g., *Romeo and Juliet*) by fetching text directly from URLs and using advanced extraction parameters to maintain context over large token counts (~44,000 tokens). [docs/examples/longer_text_example.md:1-4](), [docs/examples/longer_text_example.md:9-9]()

### Long Document Extraction Strategies

| Strategy | Implementation Parameter | Purpose |
| :--- | :--- | :--- |
| **Multi-Pass Extraction** | `extraction_passes=3` | Improves recall by merging non-overlapping results from independent runs. [docs/examples/longer_text_example.md:154-158]() |
| **Parallel Processing** | `max_workers=20` | Increases throughput for large documents by processing chunks in parallel. [docs/examples/longer_text_example.md:72-72]() |
| **Context Chunking** | `max_char_buffer=1000` | Uses smaller contexts to improve local accuracy of the LLM. [docs/examples/longer_text_example.md:73-73]() |
| **Direct URL Loading** | `text_or_documents="https://..."` | Streamlines processing of web-hosted datasets like Project Gutenberg. [docs/examples/longer_text_example.md:67-67]() |

### Example: Literary Analysis

This example extracts characters, emotions, and relationships (like metaphors) from Shakespearean text. [docs/examples/longer_text_example.md:16-25]()

```python
import langextract as lx
import textwrap

prompt = textwrap.dedent("""\
    Extract characters, emotions, and relationships.
    Use exact text from the input for extraction_text. Do not paraphrase.""")

examples = [
    lx.data.ExampleData(
        text="ROMEO. But soft! What light through yonder window breaks?",
        extractions=[
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="ROMEO",
                attributes={"emotional_state": "wonder"}
            ),
            lx.data.Extraction(
                extraction_class="emotion",
                extraction_text="But soft!",
                attributes={"feeling": "gentle awe"}
            )
        ]
    )
]

result = lx.extract(
    text_or_documents="https://www.gutenberg.org/files/1513/1513-0.txt",
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-3.5-flash",
    extraction_passes=3,
    max_workers=20
)
```

**Sources:** [docs/examples/longer_text_example.md:16-74](), [examples/notebooks/romeo_juliet_extraction.ipynb:75-102]()

---

## Non-English Extraction: Japanese Example

LangExtract supports extraction from non-English languages. For languages that do not use explicit word spacing, such as Japanese, it is crucial to use `lx.core.tokenizer.UnicodeTokenizer` to ensure correct character-based segmentation and alignment. This tokenizer treats each Unicode grapheme cluster as a token, which is appropriate for such languages.

### Japanese Extraction Workflow

This diagram illustrates the process of extracting entities from Japanese text, emphasizing the role of `UnicodeTokenizer`.

```mermaid
graph TD
    subgraph "Japanese Text Input"
        JAPANESE_TEXT["東京出身の田中さんはGoogleで働いています。<br/>('Mr. Tanaka from Tokyo works at Google.')"]
    end

    subgraph "LangExtract Components"
        UNICODE_TOKENIZER["lx.core.tokenizer.UnicodeTokenizer"]
        PROMPT_DESC["Prompt Description<br/>'Extract named entities...'"]
        EXAMPLES["lx.data.ExampleData<br/>(Japanese few-shot examples)"]
        LX_EXTRACT["lx.extract()"]
        ANNOTATED_DOC["lx.data.AnnotatedDocument<br/>(Extracted Entities)"]
    end

    subgraph "Extracted Entities"
        LOCATION["Location: 東京"]
        PERSON["Person: 田中"]
        ORGANIZATION["Organization: Google"]
    end

    JAPANESE_TEXT --> UNICODE_TOKENIZER
    UNICODE_TOKENIZER --> LX_EXTRACT
    PROMPT_DESC --> LX_EXTRACT
    EXAMPLES --> LX_EXTRACT
    LX_EXTRACT --> ANNOTATED_DOC
    ANNOTATED_DOC --> LOCATION
    ANNOTATED_DOC --> PERSON
    ANNOTATED_DOC --> ORGANIZATION
```

**Sources:** [docs/examples/japanese_extraction.md:1-64](), [langextract/core/tokenizer.py]()

### Implementation with `UnicodeTokenizer`

The `tokenizer` parameter in `lx.extract()` allows specifying a custom tokenizer instance. For Japanese, `UnicodeTokenizer` is recommended. [docs/examples/japanese_extraction.md:33-44]()

```python
import langextract as lx
from langextract.core import tokenizer

# Japanese text with entities (Person, Location, Organization)
input_text = "東京出身の田中さんはGoogleで働いています。" # "Mr. Tanaka from Tokyo works at Google."

# Define extraction prompt
prompt_description = "Extract named entities including Person, Location, and Organization."

# Define example data (few-shot examples help the model understand the task)
examples = [
    lx.data.ExampleData(
        text="大阪の山田さんはソニーに入社しました。",  # Mr. Yamada from Osaka joined Sony.
        extractions=[
            lx.data.Extraction(extraction_class="Location", extraction_text="大阪"),
            lx.data.Extraction(extraction_class="Person", extraction_text="山田"),
            lx.data.Extraction(extraction_class="Organization", extraction_text="ソニー"),
        ]
    )
]

# Initialize the UnicodeTokenizer
unicode_tokenizer = tokenizer.UnicodeTokenizer()

# Run Extraction with the Custom Tokenizer
result = lx.extract(
    text_or_documents=input_text,
    prompt_description=prompt_description,
    examples=examples,
    model_id="gemini-3.5-flash",
    tokenizer=unicode_tokenizer,   # <--- Pass the tokenizer here
    api_key="your-api-key-here"
)

# Display Results
print(f"Input: {input_text}\n")
print("Extracted Entities:")
for entity in result.extractions:
    position_info = ""
    if entity.char_interval:
        start, end = entity.char_interval.start_pos, entity.char_interval.end_pos
        position_info = f" (pos: {start}-{end})"

    print(f"• {entity.extraction_class}: {entity.extraction_text}{position_info}")
```

**Sources:** [docs/examples/japanese_extraction.md:9-64]()

---

## Data Portability and Visualization

For all domains, LangExtract provides tools to persist and visualize the grounding of extracted entities.

1.  **JSONL Storage**: Results are saved as `AnnotatedDocument` objects using `lx.io.save_annotated_documents`. [docs/examples/medication_examples.md:65-65]()
2.  **Interactive HTML**: Generate color-coded visualizations that highlight entities in the original text using `lx.visualize`. [docs/examples/medication_examples.md:68-68]()

```python
# Save results to a portable format
lx.io.save_annotated_documents([result], output_name="domain_extractions.jsonl")

# Generate an interactive visualization for inspection
html_content = lx.visualize("domain_extractions.jsonl")

# In a Jupyter notebook, html_content can be rendered directly
# In a script, write to a file:
with open("visualization.html", "w") as f:
    f.write(html_content.data if hasattr(html_content, 'data') else html_content)
```

**Sources:** [docs/examples/medication_examples.md:65-75](), [examples/notebooks/romeo_juliet_extraction.ipynb:158-187]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/fuzzy_benchmark.py](benchmarks/fuzzy_benchmark.py)
- [docs/examples/output_schema.md](docs/examples/output_schema.md)
- [langextract/core/debug_utils.py](langextract/core/debug_utils.py)
- [langextract/core/output_schema.py](langextract/core/output_schema.py)
- [langextract/prompt_validation.py](langextract/prompt_validation.py)
- [skills/langextract-usage/references/resolver-params.md](skills/langextract-usage/references/resolver-params.md)
- [tests/fuzzy_alignment_cases_test.py](tests/fuzzy_alignment_cases_test.py)
- [tests/prompt_validation_test.py](tests/prompt_validation_test.py)

</details>





## Purpose and Scope

This page documents advanced configuration options for LangExtract that enable fine-grained control over extraction behavior, performance optimization, and production deployment scenarios. Topics covered include:

- Vertex AI integration with batch processing and service account authentication
- Resolver parameter configuration for fuzzy alignment control
- Custom tokenization strategies for specialized text processing
- Prompt validation settings for quality assurance
- Performance tuning for large-scale extraction tasks
- Custom output schemas for strict structure enforcement
- Debug logging and troubleshooting

For basic extraction examples and usage patterns, see pages 6.1 through 6.6. For provider-specific configuration details, see 4.5. For complete API parameter reference, see 5.1 and 5.3.

---

## Vertex AI Configuration

### Batch Processing Mode

Vertex AI's Batch API enables cost-effective processing of large document collections by deferring computation and providing significantly lower per-token costs compared to real-time inference. The batch mode is configured via the `language_model_params` dictionary.

**Basic Batch Configuration:**

```python
import langextract as lx

result = lx.extract(
    text_or_documents=documents,
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-2.0-flash",
    language_model_params={
        "vertexai": True,
        "batch": {
            "enabled": True
        }
    }
)
```

**Sources:** [langextract/extraction.py:52-56]()

### Service Account Authentication

For production deployments, Vertex AI supports service account-based authentication without requiring explicit API keys. This is the recommended approach for server-side applications and automated workflows.

```python
result = lx.extract(
    text_or_documents=input_text,
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-2.0-flash",
    language_model_params={
        "vertexai": True,
        "project": "your-project-id",
        "location": "us-central1"
    }
)
```

The system will automatically use Application Default Credentials (ADC) from your environment. The `location` parameter controls which regional endpoint processes requests, affecting both latency and data residency compliance.

**Sources:** [langextract/extraction.py:130]()

### Vertex AI Configuration Flow

Title: Vertex AI Provider Initialization
```mermaid
graph TB
    extract["lx.extract()"]
    lm_params["language_model_params dict"]
    factory["factory.create_model()"]
    config["factory.ModelConfig"]
    gemini["GeminiLanguageModel"]
    
    extract -->|"language_model_params"| lm_params
    lm_params -->|"Creates"| config
    config -->|"provider_kwargs"| factory
    factory -->|"Instantiates"| gemini
    
    subgraph "Vertex AI Parameters"
        vertexai["vertexai: True"]
        project["project: str"]
        location["location: str"]
        batch_cfg["batch: dict"]
    end
    
    lm_params --> vertexai
    lm_params --> project
    lm_params --> location
    lm_params --> batch_cfg
    
    vertexai -.->|"Enables"| gemini
    project -.->|"GCP Project"| gemini
    location -.->|"Regional Endpoint"| gemini
    batch_cfg -.->|"Batch API Mode"| gemini
```

**Sources:** [langextract/extraction.py:255-287]()

---

## Resolver Parameter Configuration

The `resolver_params` dictionary provides fine-grained control over how raw LLM outputs are parsed and aligned to source text. These parameters directly configure the `resolver.Resolver` class behavior.

### Alignment Parameter Overview

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_fuzzy_alignment` | `bool` | `True` | Enable fuzzy matching when exact match fails. |
| `fuzzy_alignment_threshold` | `float` | `0.75` | Minimum token overlap ratio (0.0-1.0) for fuzzy matches. |
| `fuzzy_alignment_algorithm` | `str` | `"lcs"` | Algorithm choice: `"lcs"` (DP-based) or `"legacy"` (difflib). |
| `fuzzy_alignment_min_density` | `float` | `1/3` | Minimum ratio of matched tokens to the span length. |
| `accept_match_lesser` | `bool` | `True` | Accept partial exact matches (substring matches). |
| `suppress_parse_errors` | `bool` | `True` | Log warnings and return empty results on parse errors instead of raising. |

**Sources:** [skills/langextract-usage/references/resolver-params.md:16-23]()

### Fuzzy Alignment Control

Fuzzy alignment uses token-level similarity matching when exact string matches fail. The `"lcs"` algorithm uses longest-common-subsequence dynamic programming for robust matching [langextract/prompt_validation.py:44]().

```python
# Relaxed alignment with density filtering
result = lx.extract(
    text_or_documents=text,
    prompt_description=prompt,
    examples=examples,
    resolver_params={
        "enable_fuzzy_alignment": True,
        "fuzzy_alignment_threshold": 0.6,
        "fuzzy_alignment_algorithm": "lcs",
        "fuzzy_alignment_min_density": 0.5,
        "accept_match_lesser": True
    }
)
```

**Sources:** [skills/langextract-usage/references/resolver-params.md:17-23]()

### Resolver Parameter Flow

Title: Parameter Distribution from lx.extract() to WordAligner
```mermaid
graph LR
    extract["lx.extract() called"]
    resolver_params["resolver_params dict"]
    format_handler["FormatHandler.from_resolver_params()"]
    split["Parameter Split"]
    resolver["resolver.Resolver"]
    align_kwargs["alignment_kwargs"]
    annotator["Annotator"]
    
    extract -->|"resolver_params"| resolver_params
    resolver_params --> format_handler
    format_handler -->|"Extracts format settings"| split
    split -->|"Format parameters"| resolver
    split -->|"Alignment parameters"| align_kwargs
    
    subgraph "Alignment Parameters"
        enable_fuzzy["enable_fuzzy_alignment"]
        threshold["fuzzy_alignment_threshold"]
        alg["fuzzy_alignment_algorithm"]
        density["fuzzy_alignment_min_density"]
        accept_lesser["accept_match_lesser"]
    end
    
    align_kwargs --> enable_fuzzy
    align_kwargs --> threshold
    align_kwargs --> alg
    align_kwargs --> density
    align_kwargs --> accept_lesser
    
    resolver --> annotator
    align_kwargs --> annotator
    annotator -->|"Passes to WordAligner"| word_aligner["WordAligner.align_extractions()"]
```

**Sources:** [langextract/prompt_validation.py:157-168]()

---

## Custom Output Schema

LangExtract supports `output_schema` to directly constrain raw model output using JSON Schema. This is useful for enforcing enums or specific attribute structures [docs/examples/output_schema.md:3-6]().

### Envelope Validation

When `output_schema` is used, LangExtract enforces a specific JSON envelope. The schema must describe a top-level `extractions` array [langextract/core/output_schema.py:141-142](). Items in this array must use extraction-class keys (e.g., `"condition"`) rather than internal field names [langextract/core/output_schema.py:179-185]().

**Helper usage:**
```python
import langextract as lx

output_schema = lx.schema.extractions_schema(
    lx.schema.extraction_item_schema(
        "condition",
        attributes={
            "status": {
                "type": "string",
                "enum": ["present", "absent"],
            }
        },
    )
)

result = lx.extract(..., output_schema=output_schema)
```

**Sources:** [langextract/core/output_schema.py:200-204](), [docs/examples/output_schema.md:54-65]()

### Output Schema Validation Flow

Title: Output Schema Validation
```mermaid
graph TD
    extract["lx.extract()"]
    output_schema_param["output_schema (dict)"]
    validate_schema["validate_output_schema()"]
    validate_format_handler["validate_output_schema_format_handler()"]
    provider_model["Provider Language Model"]

    extract -->|"output_schema"| output_schema_param
    output_schema_param --> validate_schema
    validate_schema -->|"Validated Schema"| provider_model
    extract -->|"Internal FormatHandler"| validate_format_handler
    validate_format_handler -->|"Checks compatibility"| provider_model

    subgraph "Validation Checks"
        check_top_level_object["Top-level type: 'object'"]
        check_extractions_required["'extractions' key required"]
        check_extractions_array["'extractions' type: 'array'"]
        check_item_branches["'extractions.items' are object schemas"]
        check_no_reserved_keys["No reserved keys in item properties"]
        check_no_fences["No fences in FormatHandler"]
        check_json_format["JSON format in FormatHandler"]
        check_default_wrapper["Default 'extractions' wrapper"]
        check_default_attribute_suffix["Default '_attributes' suffix"]
    end

    validate_schema --> check_top_level_object
    validate_schema --> check_extractions_required
    validate_schema --> check_extractions_array
    validate_schema --> check_item_branches
    validate_schema --> check_no_reserved_keys

    validate_format_handler --> check_no_fences
    validate_format_handler --> check_json_format
    validate_format_handler --> check_default_wrapper
    validate_format_handler --> check_default_attribute_suffix

    check_top_level_object --x InferenceConfigError
    check_extractions_required --x InferenceConfigError
    check_extractions_array --x InferenceConfigError
    check_item_branches --x InferenceConfigError
    check_no_reserved_keys --x InferenceConfigError
    check_no_fences --x InferenceConfigError
    check_json_format --x InferenceConfigError
    check_default_wrapper --x InferenceConfigError
    check_default_attribute_suffix --x InferenceConfigError
```
**Sources:** [langextract/core/output_schema.py:109-185](), [langextract/core/output_schema.py:63-77]()

---

## Custom Tokenization

The `tokenizer` parameter enables domain-specific text segmentation strategies.

### Built-in Tokenizers

- **RegexTokenizer (Default):** Uses `\b` word boundaries. Best for English [langextract/core/tokenizer.py:100-101]().
- **UnicodeTokenizer:** Uses Unicode word/sentence/grapheme boundaries. Best for non-spaced languages like Japanese [langextract/core/tokenizer.py:150-151]().

### Custom Tokenizer Implementation

Custom tokenizers must implement the `tokenizer_lib.Tokenizer` protocol [langextract/core/tokenizer.py:30]().

**Sources:** [langextract/core/tokenizer.py:30](), [langextract/core/tokenizer.py:100-101](), [langextract/core/tokenizer.py:150-151]()

---

## Prompt Validation Configuration

Pre-flight validation checks alignment quality of few-shot examples before LLM inference [langextract/prompt_validation.py:15]().

### Validation Levels

| Level | Behavior |
|-------|----------|
| `OFF` | Skip validation [langextract/prompt_validation.py:51]() |
| `WARNING` | Log issues but continue (default) [langextract/prompt_validation.py:52]() |
| `ERROR` | Raise `PromptAlignmentError` on failure [langextract/prompt_validation.py:53]() |

**Sources:** [langextract/prompt_validation.py:48-53](), [langextract/prompt_validation.py:107]()

### Prompt Validation Flow

Title: Prompt Alignment Validation
```mermaid
graph TD
    extract["lx.extract()"]
    examples["ExampleData (few-shot)"]
    validation_level["PromptValidationLevel"]
    validate_prompt["validate_prompt_alignment()"]
    report["ValidationReport"]
    handle_report["handle_alignment_report()"]

    extract -->|"examples"| examples
    extract -->|"prompt_validation_level"| validation_level
    examples --> validate_prompt
    validate_prompt --> report
    report --> handle_report
    validation_level --> handle_report

    subgraph "validate_prompt_alignment"
        loop_examples["For each example"]
        align_extractions["align_extractions()"]
        collect_issues["Collect ValidationIssue"]
    end

    validate_prompt --> loop_examples
    loop_examples --> align_extractions
    align_extractions --> collect_issues

    subgraph "handle_alignment_report"
        check_failed["If report.has_failed"]
        check_non_exact["If report.has_non_exact and strict_non_exact"]
        log_warning["Log WARNING"]
        raise_error["Raise PromptAlignmentError"]
    end

    handle_report --> check_failed
    handle_report --> check_non_exact
    check_failed -->|Level=WARNING| log_warning
    check_failed -->|Level=ERROR| raise_error
    check_non_exact -->|Level=WARNING| log_warning
    check_non_exact -->|Level=ERROR| raise_error
```
**Sources:** [langextract/prompt_validation.py:130-269](), [langextract/prompt_validation.py:48-53]()

---

## Performance Tuning

### Parallelization Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_length` | `10` | Chunks per batch [langextract/extraction.py:109]() |
| `max_workers` | `10` | Parallel workers [langextract/extraction.py:112]() |

The system emits a warning if `batch_length < max_workers` [langextract/extraction.py:200-204]().

### Debug Logging

The `debug` parameter enables detailed logging of function calls and timing for the `langextract` namespace [langextract/core/debug_utils.py:151-185](). This can be enabled by setting `debug=True` in `lx.extract()` or by calling `langextract.configure_debug_logging()`.

```python
import langextract as lx
lx.configure_debug_logging() # Or pass debug=True to lx.extract()

# Now all langextract calls will log debug information
result = lx.extract(...)
```
The `debug_log_calls` decorator [langextract/core/debug_utils.py:106-148]() is used internally to instrument functions, redacting sensitive information like API keys [langextract/core/debug_utils.py:35-44]() and truncating large outputs [langextract/core/debug_utils.py:49-53]().

**Sources:** [langextract/core/debug_utils.py:151-185](), [langextract/core/debug_utils.py:106-148](), [langextract/core/debug_utils.py:35-44](), [langextract/core/debug_utils.py:49-53]()

---

## Parameter Precedence

Title: Model Resolution Precedence in lx.extract()
```mermaid
graph TD
    extract["lx.extract() called"]
    check_model{"model param<br/>provided?"}
    check_config{"config param<br/>provided?"}
    use_individual["Use model_id, api_key,<br/>language_model_params"]
    
    extract --> check_model
    check_model -->|Yes| use_model["Use provided model<br/>Warning if use_schema_constraints=True"]
    check_model -->|No| check_config
    
    check_config -->|Yes| use_config["Create model from config<br/>Warning about schema constraints"]
    check_config -->|No| use_individual
    
    use_individual --> create_config["Create ModelConfig"]
    create_config --> create_model["factory.create_model()"]
    use_config --> create_model
    
    use_model --> skip_factory["Skip factory.create_model()"]
```

**Sources:** [langextract/extraction.py:220-287]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [autoformat.sh](autoformat.sh)
- [tests/.pylintrc](tests/.pylintrc)
- [tox.ini](tox.ini)

</details>



This guide provides information for developers who want to contribute to LangExtract. It covers the development environment setup, testing infrastructure, code quality standards, CI/CD workflows, and the pull request process.

For detailed information on specific topics, see:
- Test organization: unit tests, integration and live API tests, pytest markers, tox environments: [Testing](#7.1)
- GitHub Actions: format check, test matrix, live API tests, plugin integration, Ollama container tests: [CI/CD Workflows](#7.2)
- pyink formatting, isort, pylint, pytype, import-linter, pre-commit hooks and autoformat.sh: [Code Quality Standards](#7.3)
- PR validation automation: linked issue and community support checks, size labels, template validation, up-to-date/auto-update and revalidation workflows: [Pull Request Process](#7.4)
- Versioning, PyPI publish workflow, Zenodo automated publication, DOI minting, CITATION.cff: [Release and Publishing](#7.5)
- skills/langextract-usage Agent Skill: contents, installation into AI coding assistants, and maintenance: [Agent Skills Integration](#7.6)

---

## Development Workflow Overview

### Development Lifecycle Diagram
This diagram maps the local development process to the CI/CD validation gates.

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer<br/>Workstation"]
        FORK["Fork/Branch<br/>Creation"]
        LOCAL_FMT["./autoformat.sh<br/>pyink + isort"]
        LOCAL_TEST["tox<br/>py310/py311/py312"]
        COMMIT["Git Commit<br/>& Push"]
    end
    
    subgraph "Pre-merge Validation"
        PR["Pull Request<br/>to main"]
        FORMAT_CHECK["format-check<br/>pyink --check<br/>isort --check-only"]
        IMPORT_CHECK["import-check<br/>lint-imports"]
        UNIT_TESTS["test job<br/>py310/py311/py312<br/>tox -e py*,lint-src,lint-tests"]
        SIZE_CHECK["PR Size<br/>Labels (XS to XL)"]
        INFRA_CHECK["Infrastructure<br/>Protection"]
        LINKED_ISSUE["Linked Issue<br/>Validation"]
    end
    
    subgraph "Conditional Integration Tests"
        PROVIDER_CHANGES["Provider Files<br/>Changed?"]
        PLUGIN_TEST["plugin-integration-test<br/>tox -e plugin-smoke<br/>tox -e plugin-integration"]
        OLLAMA_CHANGES["Ollama Files<br/>Changed?"]
        OLLAMA_TEST["ollama-integration-test<br/>Docker + gemma2:2b"]
        API_KEYS["API Keys<br/>Available?"]
        LIVE_API["live-api-tests<br/>tox -e live-api"]
    end
    
    subgraph "Fork PR Workflow"
        FORK_PR["Fork PR<br/>Labeled"]
        READY_LABEL["ready-to-merge<br/>label added"]
        MAINTAINER_CHECK["Maintainer<br/>Permission Check"]
        SHA_PIN["Commit SHA<br/>Pinning"]
        MERGE_TEST["Merge +<br/>Live API Tests"]
    end
    
    DEV --> FORK
    FORK --> LOCAL_FMT
    LOCAL_FMT --> LOCAL_TEST
    LOCAL_TEST --> COMMIT
    COMMIT --> PR
    
    PR --> FORMAT_CHECK
    PR --> IMPORT_CHECK
    PR --> UNIT_TESTS
    PR --> SIZE_CHECK
    PR --> INFRA_CHECK
    PR --> LINKED_ISSUE
    
    PR --> PROVIDER_CHANGES
    PROVIDER_CHANGES -->|"Yes"| PLUGIN_TEST
    
    PR --> OLLAMA_CHANGES
    OLLAMA_CHANGES -->|"Yes"| OLLAMA_TEST
    
    UNIT_TESTS --> API_KEYS
    API_KEYS -->|"Available"| LIVE_API
    
    FORK_PR --> READY_LABEL
    READY_LABEL --> MAINTAINER_CHECK
    MAINTAINER_CHECK --> SHA_PIN
    SHA_PIN --> MERGE_TEST
```

**Sources:** [CONTRIBUTING.md:121-146](), [.github/workflows/ci.yaml:108-134]()

---

## Development Environment Setup

### Required Tools

The development environment requires Python 3.10+ [tox.ini:16](). Install the development and testing dependencies using the `dev` and `test` extras:

```bash
pip install -e ".[dev,test,all]"
```

This installs the following core development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `pyink` | 24.3.0 | Google-style Python formatter (Black fork) |
| `isort` | 5.13.2 | Import statement sorter |
| `pylint` | >=3.0.0 | Static code analyzer |
| `import-linter` | 2.11 | Architectural layer enforcement |
| `tox` | | Multi-environment test automation |
| `pytest` | | Core testing framework |

**Sources:** [tox.ini:29-31](), [tox.ini:37-38](), [tox.ini:43-44](), [CONTRIBUTING.md:70-84](), [.github/workflows/ci.yaml:45-46]()

### Formatting Configuration

LangExtract enforces Google's Python Style Guide. Configuration is centralized in `pyproject.toml` (not provided, but inferred from usage):

- **Line Length**: 80 characters.
- **Indentation**: 2 spaces.
- **Imports**: Sorted using the `google` profile.
- **Pre-commit**: Automated checks for whitespace and YAML [ .pre-commit-config.yaml:34-47]().

### Quick Format Script

The `./autoformat.sh` script is the primary tool for maintaining code style. It runs `isort`, `pyink`, and `pre-commit` in sequence [autoformat.sh:21-25]().

```bash
./autoformat.sh
```

**Sources:** [autoformat.sh:16-25](), [CONTRIBUTING.md:52-55]()

---

## Testing Infrastructure

### Test Execution Flow
The following diagram illustrates how different test types are routed through `tox` and `pytest`.

```mermaid
graph TB
    subgraph "Test Suite (tests/)"
        UNIT["*_test.py<br/>Unit Tests"]
        LIVE_API["test_live_api.py<br/>@pytest.mark.live_api"]
        PLUGIN_E2E["provider_plugin_test.py<br/>@pytest.mark.requires_pip"]
        PLUGIN_SMOKE["provider_plugin_test.py<br/>PluginSmokeTest"]
        OLLAMA_INTEGRATION["test_ollama_integration.py"]
    end
    
    subgraph "Tox Environments"
        PY310["py310<br/>Python 3.10"]
        PY311["py311<br/>Python 3.11"]
        PY312["py312<br/>Python 3.12"]
        FORMAT["format<br/>isort --check<br/>pyink --check"]
        LINT_SRC["lint-src<br/>pylint langextract"]
        LINT_TESTS["lint-tests<br/>pylint tests"]
        LIVE_API_ENV["live-api<br/>pytest -m live_api"]
        OLLAMA_INTEGRATION_ENV["ollama-integration<br/>pytest tests/test_ollama_integration.py"]
        PLUGIN_INTEGRATION_ENV["plugin-integration<br/>pytest tests/provider_plugin_test.py::PluginE2ETest"]
        PLUGIN_SMOKE_ENV["plugin-smoke<br/>pytest tests/provider_plugin_test.py::PluginSmokeTest"]
    end
    
    subgraph "Pytest Markers"
        MARKER_LIVE["live_api"]
        MARKER_PIP["requires_pip"]
        MARKER_INT["integration"]
    end
    
    UNIT --> PY310
    UNIT --> PY311
    UNIT --> PY312
    
    LIVE_API --> MARKER_LIVE
    MARKER_LIVE --> LIVE_API_ENV
    
    PLUGIN_E2E --> MARKER_PIP
    MARKER_PIP --> PLUGIN_INTEGRATION_ENV
    
    PLUGIN_SMOKE --> PLUGIN_SMOKE_ENV
    
    OLLAMA_INTEGRATION --> OLLAMA_INTEGRATION_ENV
    
    PY310 --> LINT_SRC
    PY311 --> LINT_TESTS
    PY312 --> FORMAT
```

**Sources:** [tox.ini:16](), [tox.ini:24-26](), [tox.ini:32-34](), [tox.ini:37-40](), [tox.ini:43-46](), [tox.ini:48-61](), [tox.ini:63-70](), [tox.ini:72-81](), [tox.ini:83-87]()

### Test Categories

Tests are organized using `pytest` markers defined in `tox.ini` and `pyproject.toml` (not provided, but inferred from usage):

| Marker | Purpose |
|--------|---------|
| `live_api` | Marks tests requiring live LLM API access (Gemini, OpenAI, etc.) [tox.ini:25]() |
| `requires_pip` | Tests that perform `pip` operations (used for plugin testing) [tox.ini:25]() |
| `integration` | Tests combining multiple system components [tox.ini:25]() |

### Running Tests Locally

```bash
# Run standard unit tests (excluding live_api, requires_pip, integration)
pytest -ra -m "not live_api and not requires_pip and not integration"

# Run linting for source code
pylint --rcfile=.pylintrc langextract

# Run linting for test code
pylint --rcfile=tests/.pylintrc tests

# Run full suite across supported Python versions and linting environments
tox
```

**Sources:** [CONTRIBUTING.md:85-107](), [tox.ini:24-26](), [tox.ini:39-40](), [tox.ini:45-46]()

---

## Architecture Contracts

LangExtract uses `import-linter` to enforce strict boundaries between architectural layers. For details, see [Package Layout and Import Contracts](#1.1).

---

## Pull Request Process

### Guidelines for Contributors

- **PR Size**: PRs are labeled based on line count: `size/XS` (<50) to `size/XL` (>1000) [CONTRIBUTING.md:127-132]().
- **Linked Issues**: PRs must reference an issue (e.g., "Fixes #123") that has community support [CONTRIBUTING.md:133]().
- **Infrastructure Protection**: Changes to build configuration, CI/CD, and core docs are restricted to maintainers [CONTRIBUTING.md:134]().
- **Single Commit**: Prefer squashed commits representing a single cohesive change [CONTRIBUTING.md:135]().

### Security for Fork PRs

PRs from forks undergo additional scrutiny, especially if they trigger live API tests. A maintainer must apply the `ready-to-merge` label after code review to trigger the full CI suite in a secure environment [CONTRIBUTING.md:117-146](). For details, see [Pull Request Process](#7.4).

---

## Code Quality Standards

### Linting Configuration

The project uses Pylint with specific relaxations for test code to accommodate common patterns like mocks and large golden strings:

- **Source Linting**: Uses `.pylintrc` with Google-style constraints [CONTRIBUTING.md:91]().
- **Test Linting**: Uses `tests/.pylintrc` which disables checks like `missing-function-docstring`, `protected-access`, and `line-too-long` for test data [tests/.pylintrc:23-37]().

### Pre-commit Hooks

The repository includes a `.pre-commit-config.yaml` to automate checks for:
- Import sorting (`isort`) [ .pre-commit-config.yaml:20-25]()
- Formatting (`pyink`) [ .pre-commit-config.yaml:27-32]()
- File hygiene (trailing whitespace, merge conflicts) [ .pre-commit-config.yaml:34-47]()

For details, see [Code Quality Standards](#7.3).

---

## Release and Publishing

- **Versioning**: Managed in `pyproject.toml` (not provided, but inferred from usage).
- **Citation**: Metadata for academic use is maintained in `CITATION.cff` (not provided, but inferred from usage).
- **DOI**: Every release is indexed via Zenodo with a persistent DOI.

For details, see [Release and Publishing](#7.5).

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [tests/resolver_test.py](tests/resolver_test.py)
- [tests/test_live_api.py](tests/test_live_api.py)
- [tox.ini](tox.ini)

</details>



This page documents the test suite organization, test execution strategies, pytest markers, and CI/CD integration for LangExtract. The testing infrastructure validates functionality across multiple Python versions, ensures architectural compliance, and tests integration with external LLM providers.

For information about code quality standards including linting and formatting, see [7.3. Code Quality Standards](). For CI/CD workflow details, see [7.2. CI/CD Workflows]().

---

## Test Suite Organization

The LangExtract test suite is organized into multiple categories, each serving a distinct validation purpose:

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        UNIT["Unit Tests<br/>*_test.py"]
        LIVE["test_live_api.py"]
        PLUGIN["provider_plugin_test.py"]
        OLLAMA["test_ollama_integration.py"]
        FUZZY["fuzzy_alignment_cases_test.py"]
    end
    
    subgraph "Test Categories"
        STANDARD["Standard Tests<br/>No markers"]
        LIVE_MARKER["Live API Tests<br/>@pytest.mark.live_api"]
        PIP_MARKER["Plugin Tests<br/>@pytest.mark.requires_pip"]
        INTEGRATION_MARKER["Integration Tests<br/>@pytest.mark.integration"]
    end
    
    subgraph "Execution Environments"
        TOX["tox environments"]
        PY310["py310, py311, py312"]
        LIVE_ENV["live-api"]
        PLUGIN_ENV["plugin-integration<br/>plugin-smoke"]
        OLLAMA_ENV["ollama-integration"]
    end
    
    TESTS --> UNIT
    TESTS --> LIVE
    TESTS --> PLUGIN
    TESTS --> OLLAMA
    TESTS --> FUZZY
    
    UNIT --> STANDARD
    FUZZY --> STANDARD
    LIVE --> LIVE_MARKER
    PLUGIN --> PIP_MARKER
    OLLAMA --> INTEGRATION_MARKER
    
    STANDARD --> PY310
    LIVE_MARKER --> LIVE_ENV
    PIP_MARKER --> PLUGIN_ENV
    INTEGRATION_MARKER --> OLLAMA_ENV
    
    PY310 --> TOX
    LIVE_ENV --> TOX
    PLUGIN_ENV --> TOX
    OLLAMA_ENV --> TOX
```

**Sources:** [tox.ini:15-84](), [.github/workflows/ci.yaml:108-259]()

---

## Pytest Configuration

The pytest configuration defines test discovery patterns, execution options, and test markers.

### Test Markers

Three pytest markers categorize tests by their execution requirements:

| Marker | Description |
| :--- | :--- |
| `live_api` | Marks tests as requiring live API access [tests/test_live_api.py:97]() |
| `requires_pip` | Marks tests that perform pip install/uninstall operations [tox.ini:79]() |
| `integration` | Marks integration tests that test multiple components together [tox.ini:25]() |

These markers enable selective test execution based on available resources and test scope.

**Sources:** [tox.ini:25](), [tests/test_live_api.py:97]()

---

## Prompt and Alignment Validation

LangExtract includes a specialized validation module for ensuring that few-shot examples in prompts are correctly aligned with their source text.

### Validation Flow

The following diagram shows how `validate_prompt_alignment` associates user-provided `ExampleData` with the `WordAligner` logic.

```mermaid
graph LR
    subgraph "Natural Language Space"
        EX["ExampleData (text)"]
        EXT["Extraction (text)"]
    end

    subgraph "Code Entity Space"
        VAL["validate_prompt_alignment()"]
        ALIGN["WordAligner.align_extractions()"]
        REPORT["ValidationReport"]
        ISSUE["ValidationIssue"]
    end

    EX --> VAL
    EXT --> VAL
    VAL --> ALIGN
    ALIGN --> REPORT
    REPORT --> ISSUE
```

**Sources:** [langextract/prompt_validation.py:130-171]()

### Validation Levels
The `PromptValidationLevel` enum controls the behavior when alignment issues are detected:
*   `OFF`: No validation performed.
*   `WARNING`: Issues are logged but execution continues.
*   `ERROR`: A `PromptAlignmentError` is raised [langextract/prompt_validation.py:48-54](), [langextract/prompt_validation.py:107-108]().

**Sources:** [langextract/prompt_validation.py:48-54](), [langextract/prompt_validation.py:107-108](), [tests/prompt_validation_test.py:159-210]()

---

## Running Tests with Tox

### Test Environment Matrix

The test suite runs across multiple Python versions to ensure compatibility:

```mermaid
graph LR
    subgraph "Base Test Environments"
        PY310["py310<br/>Python 3.10"]
        PY311["py311<br/>Python 3.11"]
        PY312["py312<br/>Python 3.12"]
    end
    
    subgraph "Test Execution"
        PYTEST["pytest -ra -m"]
        EXCLUDE["not live_api<br/>and not requires_pip<br/>and not integration"]
    end
    
    subgraph "Dependencies"
        OPENAI[".[openai,dev,test]"]
    end
    
    PY310 --> PYTEST
    PY311 --> PYTEST
    PY312 --> PYTEST
    
    PYTEST --> EXCLUDE
    
    OPENAI --> PY310
    OPENAI --> PY311
    OPENAI --> PY312
```

**Sources:** [tox.ini:15-25]()

### Running Standard Tests

Execute the standard test suite (excluding live API and pip-requiring tests):

```bash
tox -e py311
```

This runs tests across the default Python version with the exclusion filter defined in `tox.ini`:
`pytest -ra -m "not live_api and not requires_pip and not integration"` [tox.ini:25-25]().

---

## Live API Tests

Live API tests validate integration with real LLM providers. These tests are skipped if API keys are missing from the environment [tests/test_live_api.py:15-19]().

| Provider | Requirement | Skip Condition |
| :--- | :--- | :--- |
| **Gemini** | `GEMINI_API_KEY` | `skip_if_no_gemini` [tests/test_live_api.py:71-77]() |
| **OpenAI** | `OPENAI_API_KEY` | `skip_if_no_openai` [tests/test_live_api.py:78-81]() |
| **Vertex AI** | Cloud Project & Auth | `skip_if_no_vertex` [tests/test_live_api.py:89-95]() |

### Transient Error Handling
The suite uses `retry_on_transient_errors` to wrap live API calls, applying exponential backoff for `LangExtractError`, `ClientError`, and connection timeouts [tests/test_live_api.py:124-165]().

**Execution:**
```bash
export GEMINI_API_KEY="your-key"
tox -e live-api
```

**Sources:** [tests/test_live_api.py:49-97](), [tox.ini:48-58]()

---

## Benchmarking

LangExtract includes performance benchmarks to measure the efficiency of core algorithms, specifically fuzzy alignment.

### Fuzzy Alignment Benchmark
The `fuzzy_benchmark.py` script measures wall-time and correctness of `_fuzzy_align_extraction` across various input sizes [benchmarks/fuzzy_benchmark.py:16-27]().

**Benchmarking Components:**
```mermaid
graph LR
    subgraph "Input Generation"
        GEN["_generate_source_text()"]
        PLANT["_plant_span()"]
    end

    subgraph "Metrics"
        TIME["Wall-time"]
        CORRECT["Correctness (Intervals)"]
    end

    subgraph "Algorithm Under Test"
        LCS["_lcs_fuzzy_align_extraction"]
        LEGACY["_fuzzy_align_extraction"]
    end

    GEN --> PLANT
    PLANT --> LCS
    PLANT --> LEGACY
    LCS --> TIME
    LEGACY --> CORRECT
```

**Sources:** [benchmarks/fuzzy_benchmark.py:111-141](), [tests/fuzzy_alignment_cases_test.py:143-162]()

---

## CI/CD Test Execution

The CI pipeline executes multiple test jobs in parallel.

**Change Detection:**
The `plugin-integration-test` job only runs if changes are detected in provider-related files such as `langextract/providers/`, `factory.py`, or `inference.py` [`.github/workflows/ci.yaml:187-203`]().

**Sources:** [.github/workflows/ci.yaml:52-259]()

### Pass-Through Environment Variables
Live API tests pass through authentication credentials from the host to the tox environment:
- `GEMINI_API_KEY`
- `OPENAI_API_KEY`
- `GOOGLE_CLOUD_PROJECT`
- `GOOGLE_APPLICATION_CREDENTIALS`

**Sources:** [tox.ini:50-58]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-infrastructure-changes.yml](.github/workflows/check-infrastructure-changes.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [tox.ini](tox.ini)

</details>



This document describes the GitHub Actions-based CI/CD infrastructure that validates code quality, runs tests, and performs integration testing for LangExtract. The workflows enforce code standards, test across multiple Python versions, validate provider plugins, and perform live API testing against external LLM services.

For information about release processes and publishing to PyPI/Zenodo, see [Agent Skills Integration](#7.6). For details on code quality tools and standards, see [Pull Request Process](#7.4).

---

## Workflow Overview

The CI/CD system is implemented primarily in [.github/workflows/ci.yaml:1-536]() and consists of seven distinct jobs that run conditionally based on event type, file changes, and repository context. Additionally, specialized workflows handle PR size enforcement, infrastructure protection [.github/workflows/check-infrastructure-changes.yml:1-100](), linked issue requirements, and branch maintenance.

### CI Pipeline Architecture

The following diagram bridges the GitHub Actions workflow triggers to the corresponding execution environments and validation logic.

```mermaid
graph TB
    subgraph "GitHub Event Space"
        PR["pull_request (main)"]
        PUSH["push (main)"]
        PR_TARGET_LABELED["pull_request_target<br/>(labeled)"]
        DISPATCH["workflow_dispatch"]
    end
    
    subgraph "CI Workflow (.github/workflows/ci.yaml)"
        FORMAT["format-check<br/>pyink, isort, lint-imports"]
        TEST_MAT["test (Matrix)<br/>py310, py311, py312"]
        LIVE["live-api-tests<br/>Gemini, OpenAI"]
        PLUGIN["plugin-integration-test<br/>tox -e plugin-integration"]
        OLLAMA["ollama-integration-test<br/>Docker: ollama/ollama"]
    end

    subgraph "Code Quality & Policy Workflows"
        SIZE["check-pr-size.yml<br/>Labels: size/XS to size/XL"]
        INFRA["check-infrastructure-changes.yml<br/>Protects .github/, tox.ini"]
        ISSUE["check-linked-issue.yml<br/>Requires 5+ 👍 reactions"]
        TEMPLATE["validate_pr_template.yaml<br/>Enforces PR description sections"]
        FORK_TEST["test-fork-pr.yml<br/>(Secure Fork Testing)"]
    end
    
    PR --> FORMAT
    PR --> TEST_MAT
    PR --> SIZE
    PR --> INFRA
    PR --> ISSUE
    PR --> TEMPLATE
    
    TEST_MAT --> LIVE
    TEST_MAT --> PLUGIN
    TEST_MAT --> OLLAMA
    
    PUSH --> TEST_MAT
    PUSH --> LIVE
    
    PR_TARGET_LABELED --> FORK_TEST
    
    DISPATCH --> TEST_MAT
```
**Sources:** [.github/workflows/ci.yaml:15-51](), [.github/workflows/check-infrastructure-changes.yml:3-5]()

---

## Workflow Triggers and Concurrency

The CI workflow responds to multiple event types with automatic concurrency control:

| Event Type | Branch/Label | Purpose |
|------------|--------------|---------|
| `pull_request` | `main` | Standard PR validation [.github/workflows/ci.yaml:32-33]() |
| `push` | `main` | Post-merge validation [.github/workflows/ci.yaml:30-31]() |
| `pull_request_target` | `types: [labeled]` | Secure fork PR testing (triggered when a label is added) [.github/workflows/ci.yaml:34-35]() |
| `workflow_dispatch` | N/A | Manual trigger [.github/workflows/ci.yaml:18-29]() |

**Concurrency Control:** The workflow implements automatic cancellation of in-progress runs when new commits are pushed to the same PR or branch, using the group key `${{ github.workflow }}-${{ github.event.inputs.pr_number || github.event.pull_request.number || github.ref }}` [.github/workflows/ci.yaml:37-39]().

**Sources:** [.github/workflows/ci.yaml:17-39]()

---

## Format Check Job

The `format-check` job validates code formatting and import structure before any tests run. It only executes on pull requests [.github/workflows/ci.yaml:54]().

### Format Validation Logic

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant PIP as "pip install"
    participant PYINK as "pyink --check"
    participant ISORT as "isort --check-only"
    participant LINT as "lint-imports"
    
    GHA->>PIP: "Install FORMATTER_PIP_PACKAGES"
    Note over PIP: "pyink==24.3.0, isort==5.13.2"
    GHA->>PYINK: "Check .py files"
    PYINK-->>GHA: "Exit 1 if style mismatch"
    GHA->>ISORT: "Check import order"
    ISORT-->>GHA: "Exit 1 if unsorted"
    GHA->>LINT: "lint-imports --config pyproject.toml"
    LINT-->>GHA: "Verify architecture layers"
```

### Steps and Tools
1. **Tool Versions:** Uses pinned versions `pyink==24.3.0` and `isort==5.13.2` to ensure local development matches CI [.github/workflows/ci.yaml:45]().
2. **Import Linter:** Uses `import-linter==2.11` to enforce the architectural boundaries defined in `pyproject.toml` [.github/workflows/ci.yaml:46](), [.github/workflows/ci.yaml:91]().
3. **PR Feedback:** On failure, it automatically posts a comment suggesting the use of `./autoformat.sh` to fix issues [.github/workflows/ci.yaml:93-106]().

**Sources:** [.github/workflows/ci.yaml:41-107]()

---

## Test Job (Matrix Testing)

The `test` job runs unit tests and linting across a matrix of Python versions (3.10, 3.11, 3.12) [.github/workflows/ci.yaml:111-112]().

### Test Environment Interaction

This diagram shows how the `test` job interacts with the `tox.ini` configuration to execute specific test suites.

| CI Job Step | Tox Environment | Code Entity Space |
|-------------|-----------------|-------------------|
| `Run unit tests` | `py310`, `py311`, `py312` | `pytest -m "not live_api and not requires_pip and not integration"` [tox.ini:25]() |
| `Run linting` | `lint-src` | `pylint --rcfile=.pylintrc langextract` [tox.ini:40]() |
| `Run linting` | `lint-tests` | `pylint --rcfile=tests/.pylintrc tests` [tox.ini:46]() |

**Sources:** [.github/workflows/ci.yaml:129-134](), [tox.ini:15-47]()

---

## Live API Tests

The `live-api-tests` job validates integration with external LLM services (Gemini, OpenAI) using real API credentials.

### Security and Execution
- **Restriction:** Runs only on `push` to `main` or internal PRs to protect secrets [.github/workflows/ci.yaml:138-141]().
- **Skip Logic:** If both `GEMINI_API_KEY` and `OPENAI_API_KEY` are missing, the job exits gracefully with a notice [.github/workflows/ci.yaml:164-167]().
- **Tox Target:** Executes `tox -e live-api`, which targets `tests/test_live_api.py` with the `live_api` marker [tox.ini:61]().

**Sources:** [.github/workflows/ci.yaml:135-172](), [tox.ini:48-62]()

---

## Plugin Integration Tests

The `plugin-integration-test` job validates the provider plugin system by performing end-to-end installation and discovery tests.

### Change Detection
The job only runs if changes are detected in provider-related paths:
- `langextract/providers/**`
- `langextract/factory.py`
- `langextract/inference.py`
- `tests/provider_plugin_test.py`
- `pyproject.toml`
- `.github/workflows/ci.yaml`

**Sources:** [.github/workflows/ci.yaml:187-198]()

### Test Phases
1. **Smoke Test:** `tox -e plugin-smoke` runs `PluginSmokeTest` to verify basic discovery [tox.ini:81-87]().
2. **Integration Test:** `tox -e plugin-integration` runs `PluginE2ETest` which uses the `requires_pip` marker to validate `entry_points` registration [tox.ini:71-79]().

**Sources:** [.github/workflows/ci.yaml:215-220](), [tox.ini:71-87]()

---

## Ollama Integration Tests

The `ollama-integration-test` job validates the Ollama provider using a Dockerized Ollama instance.

### Docker Setup and Model Pulling
- **Container:** Starts `ollama/ollama:0.5.4` [.github/workflows/ci.yaml:239]().
- **Health Check:** Polls `http://localhost:11434/api/version` until ready [.github/workflows/ci.yaml:245]().
- **Model Pull:** Executes `docker exec ollama ollama pull gemma2:2b` to prepare the environment [.github/workflows/ci.yaml:250]().
- **Execution:** Runs `tox -e ollama-integration`, which executes `tests/test_ollama_integration.py` [tox.ini:63-69]().

**Sources:** [.github/workflows/ci.yaml:203-258](), [tox.ini:63-69]()

---

## Repository Policy Workflows

### PR Size Enforcement
The `Check PR size` workflow categorizes PRs based on the sum of additions and deletions:
- **XS:** < 50 lines
- **S:** < 150 lines
- **M:** < 600 lines
- **L:** < 1000 lines
- **XL:** > 1000 lines (Fails unless authorized)

PRs exceeding 1000 lines fail CI unless the author is a maintainer or the `bypass:size-limit` label is present.

### Infrastructure Protection
The `Protect Infrastructure Files` workflow prevents non-maintainers from modifying critical files:
- **Protected Paths:** `.github/`, `pyproject.toml`, `tox.ini`, `Dockerfile`, `LICENSE`, etc. [.github/workflows/check-infrastructure-changes.yml:42-54]().
- **Enforcement:** Fails if structural changes (>5 additions/deletions or >10 total changes) are detected in these files by a non-maintainer [.github/workflows/check-infrastructure-changes.yml:56-95]().

**Sources:** [.github/workflows/check-infrastructure-changes.yml:1-100]()

### Community Support (Linked Issues)
The `Require linked issue` workflow enforces that community PRs are backed by demand:
- **Requirement:** PR must link to an issue using keywords like `Fixes #123` or `Related to #123`.
- **Social Proof:** The linked issue must have **5+ 👍 reactions** from unique users (excluding the author and bots).

### PR Maintenance and Validation
- **Auto Update:** The `Auto Update PR` workflow automatically merges `main` into open PRs if the author allows maintainer edits and there are no conflicts.
- **Up-to-Date Check:** The `Check PR Up-to-Date` workflow warns authors if their branch is behind `main`.
- **Manual Revalidation:** Maintainers can trigger `Revalidate PR` to manually re-run policy checks (size, template, linked issue) and post a detailed status table.

---

# Page: Code Quality Standards

# Code Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [autoformat.sh](autoformat.sh)
- [langextract/data.py](langextract/data.py)
- [langextract/data_lib.py](langextract/data_lib.py)
- [langextract/tokenizer.py](langextract/tokenizer.py)
- [tests/.pylintrc](tests/.pylintrc)

</details>



## Purpose and Scope

This page documents the code quality standards enforced in the LangExtract project, including code formatting, import sorting, linting, type checking, and architectural constraints. These standards ensure consistency, maintainability, and architectural integrity across the codebase.

For information about the CI/CD workflows that enforce these standards, see [7.2 CI/CD Workflows](). For the pull request process that validates quality checks, see [7.4 Pull Request Process](). For information about running tests, see [7.1 Testing]().

---

## Quality Assurance Tool Chain

LangExtract employs a multi-layered quality assurance system that validates code at multiple levels, from syntax and formatting to architectural constraints.

### Tool Chain Flow
The following diagram bridges the "Natural Language Space" (Developer Intent) to the "Code Entity Space" (Automated Enforcement).

```mermaid
graph TB
    subgraph "Formatting Layer"
        PYINK["pyink<br/>Google-style Python formatter"]
        ISORT["isort<br/>Import statement sorter"]
    end
    
    subgraph "Static Analysis Layer"
        PYLINT_SRC["pylint<br/>Source code linting"]
        PYLINT_TEST["pylint<br/>Test code linting"]
        PYTYPE["pytype<br/>Static type checker"]
    end
    
    subgraph "Architecture Layer"
        IMPORT_LINTER["lint-imports<br/>Architecture contract enforcement"]
    end
    
    subgraph "Configuration Files"
        PYPROJECT["pyproject.toml<br/>[tool.pyink]<br/>[tool.isort]"]
        PYLINTRC_SRC[".pylintrc<br/>Source linting rules"]
        PYLINTRC_TEST["tests/.pylintrc<br/>Test linting rules"]
    end
    
    subgraph "Execution Environments"
        AUTOFORMAT["autoformat.sh<br/>Local formatting script"]
        TOX["tox.ini<br/>Test environment manager"]
        CI_FORMAT[".github/workflows/ci.yaml<br/>format-check job"]
        CI_TEST[".github/workflows/ci.yaml<br/>test job"]
        PRE_COMMIT[".pre-commit-config.yaml<br/>Git hooks"]
    end
    
    PYPROJECT --> PYINK
    PYPROJECT --> ISORT
    
    PYLINTRC_SRC --> PYLINT_SRC
    PYLINTRC_TEST --> PYLINT_TEST
    
    PYINK --> AUTOFORMAT
    ISORT --> AUTOFORMAT
    PRE_COMMIT --> AUTOFORMAT
    
    PYINK --> CI_FORMAT
    ISORT --> CI_FORMAT
    IMPORT_LINTER --> CI_FORMAT
    
    PYLINT_SRC --> TOX
    PYLINT_TEST --> TOX
    TOX --> CI_TEST
```

**Sources:** [.github/workflows/ci.yaml:41-51](), [tox.ini:15-16](), [.pre-commit-config.yaml:19-46](), [autoformat.sh:21-25]()

---

## Code Formatting with pyink

LangExtract uses `pyink`, Google's Python formatter based on Black, to enforce consistent code style according to Google's Python Style Guide.

### Configuration
The project pins specific versions to ensure identical formatting across all environments:
- **pyink version**: `24.3.0` [.pre-commit-config.yaml:28]()
- **Indentation**: 2 spaces (Google style) [.pylintrc:176-177]()
- **Line Length**: 80 characters [.pylintrc:179]()

### Enforcement
Format checking occurs in three contexts:

1.  **Pre-commit Hooks**: Configured in [.pre-commit-config.yaml:27-32](), `pyink` runs locally before commits.
2.  **CI Pipeline**: The `format-check` job runs `pyink --check --diff .` on all pull requests [.github/workflows/ci.yaml:82]().
3.  **Tox Environment**: The `format` environment runs checks via `tox -e format` [tox.ini:27-34]().

### Local Usage
Developers should use the `autoformat.sh` script, which wraps `isort`, `pyink`, and `pre-commit` [autoformat.sh:90-123]().

**Sources:** [.pre-commit-config.yaml:28](), [.github/workflows/ci.yaml:82](), [tox.ini:31-34](), [.pre-commit-config.yaml:27-32](), [autoformat.sh:102-108](), [.pylintrc:176-179]()

---

## Import Sorting with isort

The project uses `isort` to maintain a consistent import order.

### Configuration
- **isort version**: `5.13.2` [.pre-commit-config.yaml:21]()
- **Style**: Google profile (single-line imports) [CONTRIBUTING.md:58-59]()

### Enforcement
- **Pre-commit**: Validates imports before commit [.pre-commit-config.yaml:19-25]().
- **CI**: The `format-check` job runs `isort --check-only --diff .` [.github/workflows/ci.yaml:83]().
- **Tox**: Checked via `tox -e format` [tox.ini:33]().

**Sources:** [.github/workflows/ci.yaml:83](), [tox.ini:30-33](), [.pre-commit-config.yaml:19-25](), [CONTRIBUTING.md:58-59]()

---

## Linting with pylint

LangExtract uses `pylint` for static analysis, utilizing separate configurations for source code and tests to accommodate different complexity requirements.

### Source vs. Test Linting Strategy

| Feature | Source Linting (`.pylintrc`) | Test Linting (`tests/.pylintrc`) |
| :--- | :--- | :--- |
| **Target** | `langextract` package [tox.ini:40]() | `tests` directory [tox.ini:46]() |
| **Complexity** | Strict (Max nested blocks: 5) [.pylintrc:91]() | Relaxed (Max args: 10, Max locals: 25) [tests/.pylintrc:41-43]() |
| **Naming** | Standard `snake_case` [.pylintrc:103]() | Allows `setUp`, `tearDown`, `maxDiff` [tests/.pylintrc:48]() |
| **Docstrings** | Required for public modules | Often disabled for test methods [tests/.pylintrc:29]() |

### Implementation in CI
The `test` job in CI executes these checks using `tox` [tox.ini:36-47]():
- `tox -e lint-src` [.github/workflows/ci.yaml:133]()
- `tox -e lint-tests` [.github/workflows/ci.yaml:133]()

**Sources:** [.pylintrc:1-217](), [tests/.pylintrc:1-51](), [tox.ini:36-47](), [.github/workflows/ci.yaml:133]()

---

## Type Checking with pytype

`pytype` is used for static type checking to ensure type correctness and catch potential errors early.

### Configuration
`pytype` is configured via `pyproject.toml` and executed within the `tox` environment.

### Enforcement
- **CI Pipeline**: The `test` job in CI includes a step to run `pytype` via `tox -e pytype` [.github/workflows/ci.yaml:133]().
- **Tox Environment**: The `pytype` environment in `tox.ini` is responsible for running the type checker [tox.ini:50-53]().

### Local Usage
Developers can run `pytype` locally using `tox`:
```bash
tox -e pytype
```

**Sources:** [tox.ini:50-53](), [.github/workflows/ci.yaml:133]()

---

## Architecture Enforcement with import-linter

The project uses `lint-imports` to prevent circular dependencies and enforce the layered architecture.

### Dependency Architecture
"Code Entity Space" mapping of architectural constraints and data flow.

```mermaid
graph TB
    subgraph "High-Level Orchestration"
        FACTORY["langextract/factory.py"]
        INFERENCE["langextract/inference.py"]
    end
    
    subgraph "Provider Layer"
        PROVIDERS["langextract/providers/"]
    end
    
    subgraph "Core Data & Logic"
        CORE_DATA["langextract/core/data.py"]
        CORE_TOK["langextract/core/tokenizer.py"]
    end

    subgraph "Compatibility Layer"
        SHIM_DATA["langextract/data.py"]
        SHIM_TOK["langextract/tokenizer.py"]
    end

    PROVIDERS --> CORE_DATA
    PROVIDERS --> CORE_TOK
    SHIM_DATA --> CORE_DATA
    SHIM_TOK --> CORE_TOK
    
    %% Architectural Restrictions
    PROVIDERS -.->|"❌ FORBIDDEN"| INFERENCE
    CORE_DATA -.->|"❌ FORBIDDEN"| PROVIDERS
```

### Enforcement Rules
1.  **Providers Must Not Import Inference**: Ensures model implementations remain decoupled from high-level orchestration. This is monitored via the `provider-changes` check in CI [.github/workflows/ci.yaml:187-198]().
2.  **Compatibility Shims**: Modules like `langextract/data.py` [langextract/data.py:15-25]() and `langextract/tokenizer.py` [langextract/tokenizer.py:15-25]() act as shims to re-export core functionality from `langextract.core` without violating the intended module structure.
3.  **Automated Check**: The CI `format-check` job runs `lint-imports --config pyproject.toml` to validate these contracts [.github/workflows/ci.yaml:91]().

**Sources:** [langextract/data.py:15-25](), [langextract/tokenizer.py:15-25](), [.github/workflows/ci.yaml:85-92](), [autoformat.sh:126]()

---

## Pre-commit Hooks

LangExtract provides a pre-commit configuration to catch quality issues before they reach the repository.

### Configured Hooks
The following hooks are active in [.pre-commit-config.yaml:34-46]():
- `end-of-file-fixer`: Ensures files end with a newline.
- `trailing-whitespace`: Removes unnecessary whitespace.
- `check-yaml`: Validates YAML syntax.
- `check-added-large-files`: Prevents committing files over 1000KB [.pre-commit-config.yaml:42]().
- `check-merge-conflict`: Detects unresolved merge markers.
- `mixed-line-ending`: Forces `LF` line endings [.pre-commit-config.yaml:46]().

### Installation
```bash
pip install pre-commit
pre-commit install
```
**Sources:** [.pre-commit-config.yaml:1-46](), [CONTRIBUTING.md:72-83]()

---

## Local Quality Check Workflow

To ensure a PR passes CI, developers should follow this sequence:

1.  **Autoformat**: Run `./autoformat.sh` [autoformat.sh:18](). This script orchestrates `isort`, `pyink`, and `pre-commit` hooks [autoformat.sh:21-25]().
2.  **Lint**: Run `pylint --rcfile=.pylintrc langextract` [CONTRIBUTING.md:91]().
3.  **Type Check**: Run `pytype` via `tox -e pytype` [tox.ini:50-53]().
4.  **Test**: Run `pytest tests` [CONTRIBUTING.md:94]().
5.  **Full Suite**: Use `tox` to run all checks across supported Python versions (3.10, 3.11, 3.12) [tox.ini:16]().

**Sources:** [autoformat.sh:1-127](), [CONTRIBUTING.md:39-106](), [tox.ini:1-84]()

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-update-pr.yaml](.github/workflows/auto-update-pr.yaml)
- [.github/workflows/check-linked-issue.yml](.github/workflows/check-linked-issue.yml)
- [.github/workflows/check-pr-size.yml](.github/workflows/check-pr-size.yml)
- [.github/workflows/check-pr-up-to-date.yaml](.github/workflows/check-pr-up-to-date.yaml)
- [.github/workflows/revalidate-pr.yml](.github/workflows/revalidate-pr.yml)
- [.github/workflows/validate_pr_template.yaml](.github/workflows/validate_pr_template.yaml)

</details>



This page documents the automated validation requirements and workflows that execute on pull requests to the LangExtract repository. These checks enforce code quality standards, architectural integrity, and community-driven development practices.

For information about code formatting and linting standards, see [7.3 Code Quality Standards](). For the complete testing infrastructure, see [7.1 Testing]() and [7.2 CI/CD Workflows]().

## Overview

All pull requests undergo a multi-stage validation pipeline enforcing the following requirements:

| Requirement | Enforcing Workflow | Bypass Conditions |
|------------|-------------------|-------------------|
| Linked issue with 5+ 👍 reactions | `check-linked-issue.yml` | Maintainers, draft PRs, bots |
| Maximum 1000 lines changed | `check-pr-size.yml` | Maintainers, `bypass:size-limit` label |
| Infrastructure Protection | `check-infrastructure-changes.yml` | Maintainers |
| Template Compliance | `validate_pr_template.yaml` | Maintainers, bots, community provider PRs |
| Up-to-date with main | `check-pr-up-to-date.yaml` | Bots (warning only) |
| Automated Branch Updates | `auto-update-pr.yaml` | Drafts, bots, no maintainer edit permission |

**Sources:** [.github/workflows/check-linked-issue.yml:1-156](), [.github/workflows/check-pr-size.yml:1-130](), [.github/workflows/validate_pr_template.yaml:1-128](), [.github/workflows/check-pr-up-to-date.yaml:1-87](), [.github/workflows/auto-update-pr.yaml:1-153]()

## PR Validation Pipeline

The validation pipeline consists of several specialized GitHub Actions workflows that trigger on `pull_request_target` or `pull_request` events.

```mermaid
flowchart TB
    PR_EVENT["Pull Request Event (opened, synchronize, etc.)"]
    
    subgraph "Core Validation Workflows (pull_request_target)"
        direction TB
        VALIDATE_TEMPLATE["validate_pr_template.yaml<br/>Validate PR Template"]
        CHECK_LINKED_ISSUE["check-linked-issue.yml<br/>Check Linked Issue & Community Support"]
        CHECK_PR_SIZE["check-pr-size.yml<br/>Label & Enforce PR Size"]
        # CHECK_INFRA_CHANGES["check-infrastructure-changes.yml<br/>Protect Infrastructure Files"]
    end

    subgraph "Branch Management Workflows"
        direction TB
        CHECK_UP_TO_DATE["check-pr-up-to-date.yaml<br/>Check if PR is Up-to-Date"]
        AUTO_UPDATE_PR["auto-update-pr.yaml<br/>Auto-Update PR Branch"]
    end

    subgraph "Manual Revalidation (workflow_dispatch)"
        direction TB
        REVALIDATE_PR["revalidate-pr.yml<br/>Manual PR Revalidation"]
    end
    
    PR_EVENT --> VALIDATE_TEMPLATE
    PR_EVENT --> CHECK_LINKED_ISSUE
    PR_EVENT --> CHECK_PR_SIZE
    PR_EVENT --> CHECK_UP_TO_DATE
    PR_EVENT --> AUTO_UPDATE_PR

    MANUAL_TRIGGER["Manual Trigger (workflow_dispatch)"] --> REVALIDATE_PR

    VALIDATE_TEMPLATE --> TEMPLATE_STATUS["PR Template Status"]
    CHECK_LINKED_ISSUE --> LINKED_ISSUE_STATUS["Linked Issue Status"]
    CHECK_PR_SIZE --> PR_SIZE_STATUS["PR Size Status"]
    CHECK_UP_TO_DATE --> UP_TO_DATE_STATUS["Up-to-Date Status"]
    AUTO_UPDATE_PR --> AUTO_UPDATE_STATUS["Auto-Update Status"]
    REVALIDATE_PR --> MANUAL_VALIDATION_STATUS["Manual Validation Status"]

    style PR_EVENT fill:#f9f,stroke:#333,stroke-width:2px
    style MANUAL_TRIGGER fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [.github/workflows/check-linked-issue.yml:1-156](), [.github/workflows/check-pr-size.yml:1-130](), [.github/workflows/validate_pr_template.yaml:1-128](), [.github/workflows/check-pr-up-to-date.yaml:1-87](), [.github/workflows/auto-update-pr.yaml:1-153](), [.github/workflows/revalidate-pr.yml:1-157]()

## Template and Metadata Validation

The `validate_pr_template.yaml` workflow ensures contributors provide necessary context for their changes.

### Required Sections
PRs must include the following headers from the standard template:
- `# Description`
- `# How Has This Been Tested?`
- `# Checklist`

The workflow fails if placeholder text (e.g., "Replace this with", "Choose one:") is still present in the body. [ .github/workflows/validate_pr_template.yaml:86-118 ]()

### Community Provider PRs
PRs that only modify `COMMUNITY_PROVIDERS.md` are identified as "community provider PRs". These enjoy relaxed validation:
- They can use "Related to #NNN" instead of the strictly required "Fixes #NNN". [ .github/workflows/validate_pr_template.yaml:96-101 ]()
- They are identified by checking if exactly one file was changed and its name is `COMMUNITY_PROVIDERS.md`. [ .github/workflows/validate_pr_template.yaml:36-50 ]()

**Sources:** [.github/workflows/validate_pr_template.yaml:1-128]()

## Linked Issue Requirement

The `check-linked-issue.yml` workflow enforces that all non-maintainer PRs must reference an issue with demonstrated community support.

### Issue Reference Patterns
The workflow recognizes multiple reference formats in PR titles and bodies:
- **Closing keywords**: `Fixes #123`, `Closes #456`, `Resolves #789`
- **Reference keywords**: `Related to #123`, `Refs #456`, `Part of #789`, `See #123`
- **Full URLs**: `https://github.com/owner/repo/issues/123`

**Sources:** [.github/workflows/check-linked-issue.yml:34-44]()

### Community Support Validation
For an issue to be valid for a PR, it must have at least **5 unique 👍 reactions**.

```mermaid
flowchart LR
    REACTIONS["github.rest.reactions.listForIssue"]
    
    subgraph "Filter Rules"
        F1["Content == '+1'"]
        F2["User != PR Author"]
        F3["User != Bot"]
    end
    
    REACTIONS --> F1 --> F2 --> F3
    F3 --> COUNT["Set(UserIDs).size"]
    COUNT --> THRESHOLD{"Size >= 5?"}
    THRESHOLD -->|No| FAIL["core.setFailed()"]
```

**Sources:** [.github/workflows/check-linked-issue.yml:138-164]()

## PR Size Limits

The `check-pr-size.yml` workflow enforces a maximum of 1000 lines changed (additions + deletions).

### Size Labeling System
The workflow automatically applies labels based on total changes:
- `< 50`: `size/XS`
- `< 150`: `size/S`
- `< 600`: `size/M`
- `< 1000`: `size/L`
- `≥ 1000`: `size/XL`

**Sources:** [.github/workflows/check-pr-size.yml:63-70]()

### Enforcement and Bypass
The `MAX_LINES = 1000` limit is enforced for non-maintainers. A PR can bypass this limit if a maintainer applies the `bypass:size-limit` label. [ .github/workflows/check-pr-size.yml:118-130 ]()

**Sources:** [.github/workflows/check-pr-size.yml:1-130]()

## Up-to-Date and Auto-Update Workflows

Two workflows manage the freshness of PR branches relative to the `main` branch.

### Check PR Up-to-Date (`check-pr-up-to-date.yaml`)
This workflow runs on `pull_request` events (opened, synchronize) and checks if the PR's head branch is behind `main`.
- It uses `git rev-list --count HEAD..origin/main` to determine the number of commits the PR is behind. [ .github/workflows/check-pr-up-to-date.yaml:46-49 ]()
- If the PR is behind, it posts a warning comment on the PR, suggesting how to update the branch. [ .github/workflows/check-pr-up-to-date.yaml:50-87 ]()
- To prevent comment spam, it includes a cooldown period of 24 hours before posting a new comment if one already exists. [ .github/workflows/check-pr-up-to-date.yaml:63-78 ]()
- This check is skipped for bot-authored PRs. [ .github/workflows/check-pr-up-to-date.yaml:29 ]()

### Auto Update PR (`auto-update-pr.yaml`)
This workflow automatically updates PRs that are behind `main`. It triggers on `push` to `main`, daily schedule, or manual `workflow_dispatch`.
- It iterates through open PRs, skipping bot PRs and drafts. [ .github/workflows/auto-update-pr.yaml:69-78 ]()
- It compares the PR's head branch with its base branch (`main`) using `github.rest.repos.compareCommits`. [ .github/workflows/auto-update-pr.yaml:81-87 ]()
- If a PR is behind and `maintainer_can_modify` is enabled, the workflow attempts to update the branch using `github.rest.pulls.updateBranch`. [ .github/workflows/auto-update-pr.yaml:93-100 ]()
- If the auto-update is successful, it posts a comment indicating the update. [ .github/workflows/auto-update-pr.yaml:104-110 ]()
- If auto-update fails (e.g., due to merge conflicts or inability to push to a fork), it posts a comment instructing the contributor on how to manually update. [ .github/workflows/auto-update-pr.yaml:111-128 ]()
- If `maintainer_can_modify` is not enabled, it notifies the contributor to update manually, also with a comment cooldown. [ .github/workflows/auto-update-pr.yaml:130-153 ]()

**Sources:** [.github/workflows/check-pr-up-to-date.yaml:1-87](), [.github/workflows/auto-update-pr.yaml:1-153]()

## Manual Revalidation Workflow

The `revalidate-pr.yml` workflow provides a mechanism for maintainers to manually re-run PR validation checks. This is useful for cases where a PR might have been opened before a validation rule was in place, or if a previous check failed due to a transient issue.

### Trigger and Permissions
- The workflow is triggered manually via `workflow_dispatch`, requiring a `pr_number` input. [ .github/workflows/revalidate-pr.yml:4-9 ]()
- It requires `contents: read`, `pull-requests: write`, `issues: write`, `checks: write`, and `statuses: write` permissions to fetch PR data, update statuses, and post comments. [ .github/workflows/revalidate-pr.yml:11-16 ]()

### Validation Steps
1.  **Get PR Data**: Fetches the PR details using `github.rest.pulls.get`. [ .github/workflows/revalidate-pr.yml:22-32 ]()
2.  **Create Pending Status**: Sets a "Manual Validation" commit status to `pending` on the PR's head SHA. [ .github/workflows/revalidate-pr.yml:43-53 ]()
3.  **Validate PR**: This step performs a consolidated check of several validation rules:
    *   **PR Size**: Checks if `additions + deletions` exceeds `MAX_LINES = 1000`. [ .github/workflows/revalidate-pr.yml:64-69 ]()
    *   **Template Compliance**: Verifies the presence of required sections (`# Description`, `Fixes #`, `# How Has This Been Tested?`, `# Checklist`) and absence of placeholders. [ .github/workflows/revalidate-pr.yml:72-85 ]()
    *   **Linked Issue**: Confirms a linked issue using `Fixes|Closes|Resolves #(\d+)` pattern. [ .github/workflows/revalidate-pr.yml:88-91 ]()
    *   If any check fails, `core.setFailed()` is called. [ .github/workflows/revalidate-pr.yml:101-103 ]()
4.  **Update Commit Status**: Updates the "Manual Validation" commit status to `success` or `failure` based on the validation results. [ .github/workflows/revalidate-pr.yml:106-120 ]()
5.  **Add Validation Comment**: Posts a detailed comment on the PR summarizing the validation results, including individual check statuses and any errors. [ .github/workflows/revalidate-pr.yml:123-157 ]()

**Sources:** [.github/workflows/revalidate-pr.yml:1-157]()

## Security and Permissions

### pull_request_target Usage
Most validation workflows use `pull_request_target`. This allows the workflow to:
1. Access `GITHUB_TOKEN` with write permissions even for forks.
2. Add labels and comments to PRs from external contributors.
3. Access repository secrets if needed (e.g., for API tests).

**Sources:** [.github/workflows/check-linked-issue.yml:4-10](), [.github/workflows/validate_pr_template.yaml:4-10]()

### Permission Levels
The codebase distinguishes between different contributor levels using `github.rest.repos.getCollaboratorPermissionLevel`:
- **Maintainers**: `admin`, `maintain`.
- **Write Access**: `write` (can bypass template checks but not the linked issue requirement or infrastructure protection).

**Sources:** [.github/workflows/check-linked-issue.yml:71-77](), [.github/workflows/validate_pr_template.yaml:54-68](), [.github/workflows/check-pr-size.yml:115]()

---

# Page: Release and Publishing

# Release and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/zenodo_publish.py](.github/scripts/zenodo_publish.py)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-community-providers.yaml](.github/workflows/validate-community-providers.yaml)
- [.github/workflows/zenodo-publish.yml](.github/workflows/zenodo-publish.yml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the complete release and publishing process for LangExtract, including versioning strategy, distribution building, publishing to PyPI, and archival publication to Zenodo with DOI minting. For information about CI/CD workflows and pre-merge validation, see page 7.3. For details about code quality standards enforced during development, see page 7.4.

## Versioning Strategy

LangExtract follows semantic versioning (SemVer) with version numbers in the format `MAJOR.MINOR.PATCH`.

### Version Locations

Version information must be synchronized across multiple files:

| File | Purpose | Format |
|------|---------|--------|
| `pyproject.toml` | Python package metadata | `version = "X.Y.Z"` |
| `CITATION.cff` | Citation metadata | `version: X.Y.Z` and `date-released: YYYY-MM-DD` |
| GitHub Release | Tag and release notes | `vX.Y.Z` |

Sources: [CITATION.cff:27-28](), [.github/scripts/zenodo_publish.py:40](), [pyproject.toml:22]()

### Version Number Guidelines

- **MAJOR**: Breaking API changes, architectural refactors.
- **MINOR**: New features, provider additions, backward-compatible changes.
- **PATCH**: Bug fixes, documentation updates, dependency updates.

The current version is `1.7.0`.

Sources: [CITATION.cff:27-28](), [pyproject.toml:22]()

## Pre-Release Validation

Before creating a release, all validation gates must pass. These are defined in the project's development configuration and CI scripts.

**Validation Workflow**

```mermaid
graph TB
    ["Start Release Process"] --> FORMAT["Format Check<br/>pyink, isort"]
    ["Start Release Process"] --> TESTS["Unit Tests<br/>pytest"]
    ["Start Release Process"] --> LINT["Linting<br/>pylint, import-linter"]
    ["Start Release Process"] --> TYPE["Type Checking<br/>pytype"]

    FORMAT --> VERSION["Update Version Numbers"]
    TESTS --> VERSION
    LINT --> VERSION
    TYPE --> VERSION

    VERSION --> COMMIT["Commit Version Updates"]
    COMMIT --> TAG["Create Git Tag<br/>vX.Y.Z"]
```

**Validation Requirements**

All quality gates defined in `pyproject.toml` must pass:
- **Formatting**: Compliance with `pyink` (Google style) and `isort` [pyproject.toml:122-136]().
- **Testing**: Execution of `pytest` across supported versions [pyproject.toml:108-120]().
- **Architectural Integrity**: `import-linter` contracts must be satisfied (e.g., `langextract.core` must not import `langextract.providers`) [pyproject.toml:141-162]().
- **Static Analysis**: `pylint` and `pytype` validation [pyproject.toml:64-65]().

Sources: [pyproject.toml:61-74](), [pyproject.toml:108-162]()

## Building Distributions

### Build Process

Distribution packages are built using Python's `build` module. This process is automated in the GitHub Actions workflows.

```bash
python -m pip install --upgrade pip build
python -m build
```

This creates distribution formats in the `dist/` directory:
- **Wheel**: `langextract-X.Y.Z-py3-none-any.whl`
- **Source Distribution**: `langextract-X.Y.Z.tar.gz`

Sources: [.github/workflows/publish.yml:41-46](), [.github/workflows/zenodo-publish.yml:57-60]()

### Distribution Contents

The build process includes the core package and relevant metadata while excluding development-only artifacts like tests and internal configurations [pyproject.toml:80-106]().

Sources: [pyproject.toml:80-106]()

## GitHub Release Creation

### Release Workflow

```mermaid
sequenceDiagram
    participant Maintainer
    participant Git
    participant GitHub
    participant CI

    Maintainer->>Git: Update version in pyproject.toml & CITATION.cff
    Maintainer->>Git: git commit -m "Release vX.Y.Z"
    Maintainer->>Git: git tag vX.Y.Z
    Maintainer->>Git: git push origin main --tags
    Maintainer->>GitHub: Create release from tag
    GitHub->>CI: Trigger release workflows (publish.yml, zenodo-publish.yml)
    CI->>CI: Build and Publish
    CI->>GitHub: Complete release
```

Sources: [.github/workflows/publish.yml:18-19](), [.github/workflows/zenodo-publish.yml:16-18]()

## PyPI Publication

### Automated Publishing

LangExtract uses GitHub Actions with Trusted Publishing (OIDC) to securely upload artifacts to PyPI.

**PyPI Pipeline**

```mermaid
graph LR
    RELEASE["GitHub Release<br/>Published Event"]
    BUILD["Build Distributions<br/>python -m build"]
    VERIFY["Verify Artifacts<br/>twine check"]
    UPLOAD["Publish to PyPI<br/>pypa/gh-action-pypi-publish"]

    RELEASE --> BUILD
    BUILD --> VERIFY
    VERIFY --> UPLOAD
```

The `pypi-publish` job runs on the `ubuntu-latest` runner and requires `id-token: write` permissions for Trusted Publishing [.github/workflows/publish.yml:21-31]().

Sources: [.github/workflows/publish.yml:21-55]()

## Zenodo Archival and DOI Minting

### Zenodo Publication Workflow

Archival publication is handled by a custom Python script that interacts with the modern Zenodo InvenioRDM API.

**Workflow: Zenodo Publication Pipeline**

```mermaid
graph TB
    TRIGGER["GitHub Release Event"]
    CHECK["Repository & Prerelease Check"]
    BUILD["Build distributions (dist/*)"]
    SCRIPT["python .github/scripts/zenodo_publish.py"]

    subgraph "zenodo_publish.py Logic"
        NEW_VER["new_version_draft(RECORD_ID)<br/>POST /api/records/{id}/versions"]
        UP_FILE["upload_file(draft_id, path)<br/>3-step: Register, Put, Commit"]
        META["update_metadata(draft_id)<br/>Sync title, version, and publication_date"]
        PUB["publish_draft(draft_id)<br/>POST /actions/publish"]
    end

    TRIGGER --> CHECK
    CHECK --> BUILD
    BUILD --> SCRIPT
    SCRIPT --> NEW_VER
    NEW_VER --> UP_FILE
    UP_FILE --> META
    META --> PUB
```

Sources: [.github/workflows/zenodo-publish.yml:15-66](), [.github/scripts/zenodo_publish.py:16-179]()

### Zenodo Publication Details

**Trigger Conditions:**
- Event: `release.published` or `workflow_dispatch` [.github/workflows/zenodo-publish.yml:16-19]().
- Only runs on the `google/langextract` repository and ignores pre-releases to avoid invalid DOI generation [.github/workflows/zenodo-publish.yml:34]().

**Environment Variables Required:**
- `ZENODO_TOKEN`: API token [.github/scripts/zenodo_publish.py:38]().
- `ZENODO_RECORD_ID`: The concept or version ID [.github/scripts/zenodo_publish.py:39]().
- `RELEASE_TAG`: The Git tag being published [.github/scripts/zenodo_publish.py:40]().

Sources: [.github/workflows/zenodo-publish.yml:34-44](), [.github/scripts/zenodo_publish.py:37-43]()

### DOI Minting Process

The script `zenodo_publish.py` implements the modern InvenioRDM flow [.github/scripts/zenodo_publish.py:16-26]():

1.  **Draft Creation**: `new_version_draft` creates a new version of the existing record via the `/api/records/{id}/versions` endpoint [.github/scripts/zenodo_publish.py:67-79]().
2.  **File Upload**: `upload_file` performs a 3-step process: Registering the file, PUTting the content to `/content`, and Committing the upload [.github/scripts/zenodo_publish.py:108-136]().
3.  **Metadata Sync**: `update_metadata` patches the draft with information from `pyproject.toml` and `CITATION.cff` [.github/scripts/zenodo_publish.py:138-168](). It specifically extracts the `date-released` from the CFF file via `release_date()` [.github/scripts/zenodo_publish.py:93-105]().
4.  **Finalization**: `publish_draft` triggers the final publication and DOI minting [.github/scripts/zenodo_publish.py:170-177]().

Sources: [README.md:12](), [CITATION.cff:42-45](), [pyproject.toml:56](), [.github/scripts/zenodo_publish.py:67-201]()

## Citation Metadata Maintenance

### CITATION.cff Structure

The `CITATION.cff` file provides standardized citation metadata. It must be updated manually before each release to ensure the `version` and `date-released` fields are accurate [CITATION.cff:27-28]().

**Key Metadata Fields:**
- `doi`: The persistent identifier `10.5281/zenodo.17015089` [CITATION.cff:42]().
- `version`: Matches the release version [CITATION.cff:27]().
- `date-released`: The date of the release [CITATION.cff:28]().

Sources: [CITATION.cff:1-35]()

### Metadata Propagation

**Metadata Flow from Code to Zenodo**

```mermaid
graph TB
    subgraph "Project Metadata"
        PYP["pyproject.toml<br/>project.name<br/>project.version"]
        CFF["CITATION.cff<br/>date-released"]
    end

    subgraph "Processing (zenodo_publish.py)"
        PAR["tomllib.load()"]
        REG["re.search(date-released)"]
        TITLE["metadata['title'] = display_name() + VERSION"]
    end

    subgraph "Zenodo Record"
        Z_TITLE["Record Title"]
        Z_VER["Record Version"]
        Z_DATE["Publication Date"]
    end

    PYP --> PAR
    CFF --> REG
    PAR --> TITLE
    REG --> Z_DATE
    TITLE --> Z_TITLE
    PAR --> Z_VER
```

The publishing script automatically pulls the project name from `pyproject.toml` [.github/scripts/zenodo_publish.py:47-54]() and the release date from `CITATION.cff` [.github/scripts/zenodo_publish.py:155-156](). The `display_name()` function is used to get the canonical project name, preferring `CITATION.cff`'s title field [.github/scripts/zenodo_publish.py:57-74]().

Sources: [.github/scripts/zenodo_publish.py:47-54](), [.github/scripts/zenodo_publish.py:57-74](), [.github/scripts/zenodo_publish.py:150-160](), [pyproject.toml:21-22]()

## Security Considerations

### Secrets Management

- **ZENODO_TOKEN**: Used for authenticating with the Zenodo API [.github/workflows/zenodo-publish.yml:40]().
- **OIDC**: PyPI publishing uses OIDC tokens (`id-token: write`), removing the need for long-lived PyPI API tokens [.github/workflows/publish.yml:23]().

### Workflow Safety

- **Concurrency Control**: The Zenodo workflow uses a concurrency group to prevent simultaneous attempts to update the same record ID [.github/workflows/zenodo-publish.yml:26-28]().
- **Environment Isolation**: PyPI publishing is restricted to the `pypi` environment [.github/workflows/publish.yml:29]().

Sources: [.github/workflows/publish.yml:21-31](), [.github/workflows/zenodo-publish.yml:26-41]()

---

# Page: Agent Skills Integration

# Agent Skills Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom_provider_plugin/langextract_provider_example/schema.py](examples/custom_provider_plugin/langextract_provider_example/schema.py)
- [skills/langextract-usage/README.md](skills/langextract-usage/README.md)
- [skills/langextract-usage/SKILL.md](skills/langextract-usage/SKILL.md)
- [skills/langextract-usage/examples/basic_extraction.py](skills/langextract-usage/examples/basic_extraction.py)
- [skills/langextract-usage/examples/multiple_documents.py](skills/langextract-usage/examples/multiple_documents.py)
- [skills/langextract-usage/examples/relationship_extraction.py](skills/langextract-usage/examples/relationship_extraction.py)
- [skills/langextract-usage/references/prompt-validation.md](skills/langextract-usage/references/prompt-validation.md)
- [skills/langextract-usage/references/resolver-params.md](skills/langextract-usage/references/resolver-params.md)

</details>



The LangExtract codebase includes a dedicated "Agent Skill" located in the `skills/langextract-usage` directory. This skill is a structured set of documentation and examples designed to be consumed by AI coding assistants (e.g., Gemini, Claude Code, GitHub Copilot) to teach them how to correctly implement, troubleshoot, and maintain LangExtract-based extraction pipelines.

## Purpose and Scope

The `langextract-usage` skill serves as a "context injection" mechanism for LLM-based development tools. It ensures that when an AI agent is asked to write code using LangExtract, it follows current API best practices, understands the grounding/alignment system, and uses the correct provider configurations.

Key objectives include:
- **API Correctness**: Teaching agents the mandatory parameters for `lx.extract()`, such as `examples` and `text_or_documents` [skills/langextract-usage/SKILL.md:9-10]().
- **Alignment Education**: Explaining why `extraction_text` must be verbatim and how to handle `char_interval=None` [skills/langextract-usage/SKILL.md:79-81]().
- **Provider Routing**: Guiding agents on how to use `ModelConfig` for custom endpoints and OpenAI-compatible base URLs [skills/langextract-usage/SKILL.md:165-172]().
- **Schema Integration**: Demonstrating how custom providers can implement `BaseSchema` to control structured output [examples/custom_provider_plugin/langextract_provider_example/schema.py:25-38]().

Sources: [skills/langextract-usage/SKILL.md:9-10](), [skills/langextract-usage/SKILL.md:79-81](), [skills/langextract-usage/SKILL.md:165-172](), [examples/custom_provider_plugin/langextract_provider_example/schema.py:25-38]()

## Skill Structure and Data Flow

The skill follows the open [Agent Skills](https://agentskills.io) format, consisting of a central entry point, specific reference deep-dives, and runnable examples [skills/langextract-usage/README.md:3-6]().

### Component Architecture

| File | Role | Key Technical Content |
| :--- | :--- | :--- |
| `SKILL.md` | **Entry Point** | YAML frontmatter for discovery, `lx.extract()` signature, installation commands, and basic data structures like `Extraction` [skills/langextract-usage/SKILL.md:1-122](). |
| `references/providers.md` | **Provider Specs** | Gemini/OpenAI/Ollama configuration, `ModelConfig` usage, and lazy plugin registration via entry points [skills/langextract-usage/SKILL.md:165-172](). |
| `references/resolver-params.md` | **Alignment Specs** | Tuning fuzzy matching (`fuzzy_alignment_threshold`), `lcs` algorithm, and `accept_match_lesser` [skills/langextract-usage/references/resolver-params.md:9-52](). |
| `references/prompt-validation.md`| **Validation Specs** | `PromptValidationLevel` (OFF, WARNING, ERROR) and strict mode behavior [skills/langextract-usage/references/prompt-validation.md:1-30](). |
| `examples/` | **Reference Implementation**| Runnable scripts demonstrating `lx.data.Document` lists and relationship extraction via `attributes` [skills/langextract-usage/examples/multiple_documents.py:36-52](), [skills/langextract-usage/examples/relationship_extraction.py:23-50](). |

Sources: [skills/langextract-usage/README.md:68-75](), [skills/langextract-usage/SKILL.md:1-122](), [skills/langextract-usage/SKILL.md:165-172](), [skills/langextract-usage/references/resolver-params.md:1-64](), [skills/langextract-usage/references/prompt-validation.md:1-47]()

### Natural Language to Code Entity Mapping

The following diagram illustrates how the Agent Skill bridges the gap between a developer's natural language intent and the specific code entities within the LangExtract library.

**Diagram: Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        "N1"["'Extract medical data'"]
        "N2"["'Use a local model'"]
        "N3"["'Strictly validate examples'"]
        "N4"["'Define custom output schema'"]
    end

    subgraph "LangExtract Code Space"
        "C1"["lx.extract()"]
        "C2"["lx.data.ExampleData"]
        "C3"["lx.providers.router"]
        "C4"["lx.ModelConfig"]
        "C5"["lx.prompt_validation.PromptValidationLevel.ERROR"]
        "C6"["langextract.core.schema.BaseSchema"]
    end

    "N1" -- "Agent reads SKILL.md" --> "C1"
    "N1" -- "Agent reads SKILL.md" --> "C2"
    "N2" -- "Agent reads SKILL.md (Provider Selection)" --> "C3"
    "N2" -- "Agent reads SKILL.md (Provider Selection)" --> "C4"
    "N3" -- "Agent reads prompt-validation.md" --> "C5"
    "N4" -- "Agent reads custom_provider_plugin/langextract_provider_example/schema.py" --> "C6"
```
Sources: [skills/langextract-usage/SKILL.md:9-10](), [skills/langextract-usage/SKILL.md:165-172](), [skills/langextract-usage/references/prompt-validation.md:16-18](), [examples/custom_provider_plugin/langextract_provider_example/schema.py:25-25]()

## Installation and Activation

The skill is not auto-discovered by tools from the `skills/` directory within the repository. It must be copied or symlinked into tool-specific paths [skills/langextract-usage/README.md:8-10]().

### Tool-Specific Paths

| Tool | Project-Scope Path | User-Scope Path |
| :--- | :--- | :--- |
| **Google Antigravity** | `.agents/skills/langextract-usage/` | `~/.gemini/antigravity/skills/langextract-usage/` |
| **Anthropic Claude Code** | `.claude/skills/langextract-usage/` | `~/.claude/skills/langextract-usage/` |
| **GitHub Copilot** | `.github/skills/langextract-usage/` | `~/.copilot/skills/langextract-usage/` |
| **OpenAI Codex** | `.agents/skills/langextract-usage/` | `~/.agents/skills/langextract-usage/` |

Sources: [skills/langextract-usage/README.md:23-28]()

### Activation Methods

1.  **Symlink (Recommended for Contributors)**: Tracks updates to the skill as the repo changes.
    `ln -s "$(pwd)/skills/langextract-usage" <tool-skill-path>` [skills/langextract-usage/README.md:49-51]().
2.  **Static Copy**:
    `cp -R skills/langextract-usage <tool-skill-path>` [skills/langextract-usage/README.md:43-45]().

Sources: [skills/langextract-usage/README.md:43-45](), [skills/langextract-usage/README.md:49-51]()

## Integration Workflow

The following diagram shows how the `langextract-usage` skill interacts with the internal LangExtract `router` and `factory` systems during an AI-assisted coding session.

**Diagram: Skill-Driven Implementation Flow**
```mermaid
sequenceDiagram
    participant D as Developer
    participant A as AI Agent
    participant S as langextract-usage Skill
    participant F as langextract.factory
    participant R as langextract.providers.router

    D->>A: "Implement a medication extraction pipeline"
    A->>S: Query SKILL.md for lx.extract() usage
    S-->>A: Return lx.data.ExampleData & lx.data.Extraction patterns
    A->>S: Query SKILL.md (Provider Selection) for custom model_id routing
    S-->>A: Return ModelConfig(provider='openai') & router.register() info
    A->>D: Generates code using ModelConfig and lx.extract()
    D->>F: Execute code (calls ModelConfig logic)
    F->>R: router.load_plugins_once() (Lazy discovery)
    R-->>F: Registered Provider Class (e.g. MyProvider)
```
Sources: [skills/langextract-usage/SKILL.md:42-58](), [skills/langextract-usage/SKILL.md:165-172](), [skills/langextract-usage/README.md:68-75]()

## Maintenance Guidelines

To prevent "knowledge drift" where the AI agent suggests deprecated APIs, the skill files must be updated in sync with the core library.

1.  **API Changes**: If `lx.extract()` arguments or `lx.data` structures change, update `SKILL.md` [skills/langextract-usage/README.md:79-81]().
2.  **Provider Updates**: If new built-in providers are added or the `router` logic changes, update `SKILL.md` (Provider Selection section) [skills/langextract-usage/README.md:79-81]().
3.  **Validation Logic**: Updates to `PromptValidationLevel` or alignment logic must be reflected in `references/prompt-validation.md` and `references/resolver-params.md` [skills/langextract-usage/README.md:79-81]().
4.  **Lazy Loading**: Ensure the documentation correctly reflects that `load_plugins_once()` is triggered during model creation, not at package import [skills/langextract-usage/SKILL.md:165-172]().
5.  **Schema Constraints**: If the `BaseSchema` interface is modified, update the example implementation in `CustomProviderSchema` [examples/custom_provider_plugin/langextract_provider_example/schema.py:25-56]().

Sources: [skills/langextract-usage/README.md:79-81](), [skills/langextract-usage/SKILL.md:165-172](), [examples/custom_provider_plugin/langextract_provider_example/schema.py:25-56]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmarks/benchmark.py](benchmarks/benchmark.py)
- [benchmarks/config.py](benchmarks/config.py)
- [benchmarks/plotting.py](benchmarks/plotting.py)
- [benchmarks/utils.py](benchmarks/utils.py)
- [docs/examples/japanese_extraction.md](docs/examples/japanese_extraction.md)

</details>



The LangExtract benchmarking system provides performance and quality validation for tokenization and extraction across multiple languages, text types, and LLM providers. It measures tokenization throughput, extraction quality via grounding success rates, and provides specialized benchmarking for fuzzy alignment algorithms.

## Purpose and Scope

The benchmark suite serves four primary purposes:

1.  **Tokenization Performance**: Measures throughput (tokens/second) at various text sizes to detect performance regressions in `RegexTokenizer` and `UnicodeTokenizer` [benchmarks/benchmark.py:94-138]().
2.  **Extraction Quality**: Tests entity extraction grounding across diverse text types (English, Japanese, French, Spanish) using Project Gutenberg texts [benchmarks/benchmark.py:140-153]().
3.  **Fuzzy Alignment Benchmarking**: Measures wall-time and correctness of the `WordAligner`'s fuzzy matching logic across realistic and stress-test input sizes [benchmarks/fuzzy_benchmark.py:16-27]().
4.  **Result Visualization**: Generates comparative plots and HTML reports to track performance trends and extraction grounding success [benchmarks/plotting.py:36-81]().

Sources: [benchmarks/benchmark.py:16-37](), [benchmarks/fuzzy_benchmark.py:16-27](), [benchmarks/utils.py:77-93]()

## System Architecture

The following diagram bridges the high-level benchmarking requirements to the specific code entities responsible for execution and analysis.

### Benchmarking Orchestration and Data Flow

```mermaid
graph TB
    subgraph "Benchmark Orchestration"
        BR["BenchmarkRunner (benchmarks/benchmark.py)"]
        FB["Fuzzy Benchmark (benchmarks/fuzzy_benchmark.py)"]
    end
    
    subgraph "Text Retrieval & Processing"
        GTFG["get_text_from_gutenberg() (benchmarks/utils.py)"]
        DLT["download_text()"]
        ETC["extract_text_content()"]
        GOTS["get_optimal_text_size()"]
    end
    
    subgraph "Core Components Under Test"
        TOK["Tokenizer (langextract.core.tokenizer)"]
        EXT["lx.extract() (langextract)"]
        WA["WordAligner (langextract.resolver)"]
    end
    
    subgraph "Analysis & Visualization"
        AT["analyze_tokenization() (benchmarks/utils.py)"]
        CDP["create_diverse_plots() (benchmarks/plotting.py)"]
        LXV["lx.visualize() (langextract.visualize)"]
    end
    
    BR --> GTFG
    GTFG --> DLT
    GTFG --> ETC
    BR --> GOTS
    BR --> TOK
    BR --> EXT
    
    FB --> WA
    FB --> TOK
    
    BR --> AT
    BR --> CDP
    BR --> LXV
    
    subgraph "Output Artifacts"
        JSON["benchmark_*.json"]
        PNG["benchmark_*.png"]
        HTML["*.html (Grounding Visualization)"]
    end
    
    CDP --> PNG
    LXV --> HTML
    BR --> JSON
```

Sources: [benchmarks/benchmark.py:66-74](), [benchmarks/utils.py:15-24](), [benchmarks/plotting.py:15-34]()

## Tokenization Benchmarking

The `BenchmarkRunner` measures tokenization throughput by generating synthetic text and averaging multiple timed runs [benchmarks/benchmark.py:94-138]().

### Performance Metrics
The system tracks the following metrics for both `RegexTokenizer` and `UnicodeTokenizer`:
*   **Throughput**: Tokens per second [benchmarks/benchmark.py:120-120]().
*   **Latency**: Average milliseconds per request [benchmarks/benchmark.py:118-118]().
*   **Density**: Tokens per character for different languages [benchmarks/plotting.py:125-168]().

### Tokenizer Comparison
| Tokenizer | Command Flag | Characteristics |
| :--- | :--- | :--- |
| `RegexTokenizer` | `--tokenizer regex` | Fast, space-based splitting [benchmarks/benchmark.py:81-82](). |
| `UnicodeTokenizer` | `--tokenizer unicode` | Grapheme-aware, required for Japanese [benchmarks/benchmark.py:77-78](). |

Sources: [benchmarks/benchmark.py:75-83](), [benchmarks/benchmark.py:94-138](), [benchmarks/utils.py:167-191]()

## Fuzzy Alignment Benchmarking

A specialized tool, `benchmarks/fuzzy_benchmark.py`, focuses on the performance and correctness of the alignment logic in `resolver.py`.

### Alignment Logic and Testing

```mermaid
graph LR
    subgraph "Test Case Generation"
        BC["_build_cases() (benchmarks/fuzzy_benchmark.py)"]
        PC["planted_contiguous"]
        PF["planted_fuzzy"]
        PG["planted_gapped"]
        PS["perf_1k / stress"]
    end

    subgraph "Algorithm Execution"
        LCS["_lcs_fuzzy_align_extraction() (langextract.resolver)"]
        LEG["_fuzzy_align_extraction() (Legacy)"]
    end

    subgraph "Validation Oracles"
        CT["Correctness: expect_token_interval"]
        CC["Correctness: expect_char_interval"]
        WT["Performance: Wall-time"]
    end

    BC --> PC & PF & PG & PS
    PC & PF & PG & PS --> LCS & LEG
    LCS & LEG --> CT & CC & WT
```

### Benchmark Cases
The system uses "planted spans" where target text is inserted into a random word pool at known positions to verify the aligner's accuracy [benchmarks/fuzzy_benchmark.py:143-227]().
*   **Contiguous**: Exact match [benchmarks/fuzzy_benchmark.py:152-161]().
*   **Fuzzy**: Stemming variations (e.g., "metformin" vs "metformins") [benchmarks/fuzzy_benchmark.py:164-172]().
*   **Gapped**: Target tokens separated by noise [benchmarks/fuzzy_benchmark.py:175-192]().

Sources: [benchmarks/fuzzy_benchmark.py:16-27](), [benchmarks/fuzzy_benchmark.py:143-227](), [tests/fuzzy_alignment_cases_test.py:15-20]()

## Extraction Quality and Grounding

Extraction quality is measured by running `lx.extract()` against real-world texts from Project Gutenberg [benchmarks/benchmark.py:158-164]().

### Text Sources
| Language | Source Text | URL |
| :--- | :--- | :--- |
| English | Alice's Adventures in Wonderland | [benchmarks/config.py:63-65]() |
| Japanese | Rashomon | [benchmarks/config.py:66-68]() |
| French | Alice (French translation) | [benchmarks/config.py:69-71]() |
| Spanish | El clavo | [benchmarks/config.py:72-74]() |

### Grounding Metrics
The benchmark analyzes the `AnnotatedDocument` returned by `lx.extract()` to determine:
*   **Grounded Entities**: Extractions successfully mapped to a `CharInterval` [benchmarks/benchmark.py:240-250]().
*   **Ungrounded Entities**: Extractions where alignment failed [benchmarks/benchmark.py:246-247]().
*   **Processing Speed**: Normalized by character count [benchmarks/plotting.py:220-227]().

Sources: [benchmarks/benchmark.py:140-274](), [benchmarks/config.py:52-75](), [benchmarks/utils.py:77-93]()

## Prompt Validation Benchmarking

The `prompt_validation` module ensures that few-shot examples provided in prompts are themselves correctly alignable.

### Validation Workflow
1.  **Alignment Check**: Every example in `data.ExampleData` is passed to `validate_prompt_alignment()` [langextract/prompt_validation.py:130-147]().
2.  **Issue Categorization**: Issues are flagged as `FAILED` (no match) or `NON_EXACT` (fuzzy/lesser match) [langextract/prompt_validation.py:56-62]().
3.  **Policy Enforcement**: The `AlignmentPolicy` determines if fuzzy matches are acceptable for prompt examples [langextract/prompt_validation.py:111-122]().

Sources: [langextract/prompt_validation.py:48-106](), [langextract/prompt_validation.py:130-205](), [tests/prompt_validation_test.py:27-60]()

## Result Visualization

The system generates a multi-panel PNG dashboard for every run using `benchmarks/plotting.py` [benchmarks/plotting.py:36-81]().

### Dashboard Components
*   **Tokenization Throughput**: Log-scale plot of tokens/sec vs text size [benchmarks/plotting.py:84-123]().
*   **Tokenization Rate**: Bar chart of tokens per character by language [benchmarks/plotting.py:125-168]().
*   **Extraction Density**: Entities found per 1,000 characters [benchmarks/plotting.py:170-218]().
*   **Summary Table**: Tabular view of git metadata and aggregate stats [benchmarks/plotting.py:255-300]().

Sources: [benchmarks/plotting.py:36-81](), [benchmarks/plotting.py:84-123](), [benchmarks/plotting.py:170-218]()

---

# Page: Benchmark Harness

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmarks/benchmark.py](benchmarks/benchmark.py)
- [benchmarks/config.py](benchmarks/config.py)
- [benchmarks/plotting.py](benchmarks/plotting.py)
- [benchmarks/utils.py](benchmarks/utils.py)
- [docs/examples/japanese_extraction.md](docs/examples/japanese_extraction.md)

</details>



The `benchmarks/benchmark.py` script and its associated utilities in `benchmarks/utils.py` provide a comprehensive benchmarking harness for evaluating LangExtract's performance and extraction quality. This system measures tokenization speed and the accuracy of information extraction across various languages and text types. It automates the download of test texts, execution of benchmarks, and generation of comparative visualizations.

## Purpose and Scope

The primary goals of the benchmark harness are:
*   **Tokenization Speed Measurement**: Quantify the throughput of different tokenizers (e.g., `RegexTokenizer`, `UnicodeTokenizer`) across varying text sizes [benchmarks/benchmark.py:94-138]().
*   **Extraction Quality Measurement**: Assess the success rate, latency, and entity density of the `langextract.extract()` function for different models and text types [benchmarks/benchmark.py:140-249]().
*   **Configuration Options**: Allow users to specify models, tokenizer types, and control benchmark execution parameters [benchmarks/benchmark.py:26-31]().
*   **Comparative Analysis**: Generate plots and summaries to compare performance across different runs or configurations [benchmarks/benchmark.py:32-33]().

## Core Components

The benchmark harness is structured around `BenchmarkRunner` [benchmarks/benchmark.py:66-67]() and helper functions in `benchmarks/utils.py` [benchmarks/utils.py:15-15](). Configuration is managed by `benchmarks/config.py` [benchmarks/config.py:15-19](), and plotting by `benchmarks/plotting.py` [benchmarks/plotting.py:15-19]().

### `BenchmarkRunner` Class

The `BenchmarkRunner` class [benchmarks/benchmark.py:66-67]() orchestrates the entire benchmarking process.

**Initialization**:
*   Records a timestamp for the run [benchmarks/benchmark.py:72-72]().
*   Captures Git branch and commit information for reproducibility [benchmarks/benchmark.py:73-73](), using `utils.get_git_info()` [benchmarks/utils.py:131-165]().
*   Initializes with a default `RegexTokenizer` [benchmarks/benchmark.py:74-74]().

**Key Methods**:
*   `set_tokenizer(tokenizer_type: str)`: Allows switching between `RegexTokenizer` and `UnicodeTokenizer` [benchmarks/benchmark.py:76-83](). The `UnicodeTokenizer` is particularly important for non-spaced languages like Japanese [docs/examples/japanese_extraction.md:4-5]().
*   `benchmark_tokenization()`: Measures the time taken to tokenize texts of various word counts, calculating average time and tokens per second [benchmarks/benchmark.py:94-138]().
*   `test_single_extraction()`: Executes a single extraction test for a given model and text type. It downloads text from Project Gutenberg [benchmarks/benchmark.py:159-160](), analyzes tokenization [benchmarks/benchmark.py:166-172](), and performs `langextract.extract()` [benchmarks/benchmark.py:199-207](). It includes retry logic for transient API failures [benchmarks/benchmark.py:196-196]().
*   `run_diverse_text_benchmark()`: Iterates through different `TextTypes` defined in `config.py` [benchmarks/benchmark.py:251-267]() to perform extraction tests across languages.
*   `save_results(results: dict[str, Any], filepath: Path)`: Stores benchmark results as a JSON file [benchmarks/benchmark.py:300-304]().
*   `load_results(filepath: Path)`: Loads previously saved benchmark results [benchmarks/benchmark.py:306-310]().

### `benchmarks/utils.py`

This module provides helper functions for data acquisition and analysis.

*   `download_text(url: str)`: Downloads text content from a given URL [benchmarks/utils.py:26-39]().
*   `extract_text_content(full_text: str)`: Extracts the main content from Project Gutenberg texts by stripping headers and footers [benchmarks/utils.py:42-74]().
*   `get_text_from_gutenberg(text_type: config.TextTypes)`: Retrieves a text sample for a specified language from Project Gutenberg [benchmarks/utils.py:77-93]().
*   `get_optimal_text_size(text: str, model_id: str)`: Truncates text to an optimal size based on the model, with smaller contexts for local models [benchmarks/utils.py:96-114]().
*   `get_extraction_example(text_type: config.TextTypes)`: Provides a generic prompt for character extraction [benchmarks/utils.py:117-128]().
*   `get_git_info()`: Fetches current Git branch and commit hash, marking as "dirty" if there are uncommitted changes [benchmarks/utils.py:131-165]().
*   `analyze_tokenization(text: str, tokenizer_inst: tokenizer.Tokenizer | None = None)`: Calculates tokenization metrics like number of tokens and tokens per character [benchmarks/utils.py:167-191]().

### `benchmarks/config.py`

This module centralizes all configuration settings for the benchmark suite.

*   `TokenizationConfig`: Defines parameters for tokenization tests, such as `default_text_sizes` (word counts) and `benchmark_iterations` [benchmarks/config.py:33-38]().
*   `ModelConfig`: Contains default model IDs (`default_model`, `local_model`), `temperature`, `max_workers`, and `extraction_passes` [benchmarks/config.py:41-50]().
*   `TextTypes`: An `enum` listing supported languages for extraction testing (e.g., `ENGLISH`, `JAPANESE`, `FRENCH`, `SPANISH`) [benchmarks/config.py:53-59]().
*   `GUTENBERG_TEXTS`: A dictionary mapping `TextTypes` to Project Gutenberg URLs for test data [benchmarks/config.py:62-75]().
*   `DisplayConfig`: Configures display parameters for plots, including separator widths and figure sizes [benchmarks/config.py:78-87]().
*   `PathConfig`: Manages paths for saving benchmark results, defaulting to `benchmark_results/` [benchmarks/config.py:90-93](). The `.gitignore` file explicitly ignores this directory [benchmarks/.gitignore:169-170]().

### `benchmarks/plotting.py`

This module is responsible for generating visualizations of benchmark results.

*   `create_diverse_plots(results: dict[str, Any], filepath: Path)`: Generates a multi-panel plot summarizing tokenization throughput, tokenization rate by text type, extraction density, and processing speed [benchmarks/plotting.py:38-77]().
*   Internal helper functions like `_plot_tokenization_throughput` [benchmarks/plotting.py:84-123](), `_plot_tokenization_rate` [benchmarks/plotting.py:125-168](), `_plot_extraction_density` [benchmarks/plotting.py:170-214]() handle individual subplots.

## Data Flow and Execution

The benchmark execution follows a structured flow:

```mermaid
graph TD
    A[Start Benchmark] --> B{Initialize BenchmarkRunner};
    B --> C[Get Git Info];
    B --> D[Set Default Tokenizer (RegexTokenizer)];

    subgraph Tokenization Benchmark
        D --> E[Loop: For each word_count in config.TOKENIZATION.default_text_sizes];
        E --> F[Generate dummy text];
        F --> G[Perform N iterations of tokenizer.tokenize(text)];
        G --> H[Calculate avg_time, tokens_per_sec];
        H --> I[Store Tokenization Results];
    end

    subgraph Extraction Benchmark
        I --> J[Loop: For each TextType in config.TextTypes];
        J --> K[Download text from Project Gutenberg via utils.get_text_from_gutenberg];
        K --> L[Truncate text to optimal size via utils.get_optimal_text_size];
        L --> M[Analyze tokenization of text via utils.analyze_tokenization];
        M --> N[Prepare extraction config and example];
        N --> O{Call langextract.extract() with model_id, api_key, prompt, examples, tokenizer};
        O -- Success --> P[Record extraction metrics: time, entities, success];
        O -- Failure --> Q[Record failure details];
        P --> R[Store Extraction Results];
        Q --> R;
    end

    R --> S[Aggregate All Results];
    S --> T[Save Results to JSON file via BenchmarkRunner.save_results];
    T --> U[Generate Plots via plotting.create_diverse_plots];
    U --> V[End Benchmark];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style V fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Benchmark Execution Flow
Sources:
- [benchmarks/benchmark.py:66-74]()
- [benchmarks/benchmark.py:94-138]()
- [benchmarks/benchmark.py:140-249]()
- [benchmarks/benchmark.py:251-267]()
- [benchmarks/benchmark.py:300-304]()
- [benchmarks/benchmark.py:312-316]()
- [benchmarks/utils.py:77-93]()
- [benchmarks/utils.py:96-114]()
- [benchmarks/utils.py:167-191]()
- [benchmarks/plotting.py:38-77]()
- [benchmarks/config.py:33-38]()
- [benchmarks/config.py:53-59]()
- [benchmarks/config.py:62-75]()

## Configuration Options

The benchmark can be configured via command-line arguments:

*   `--model`: Specifies the model ID to use for extraction (e.g., `gemini-2.5-flash`, `gemma2:2b`). Defaults to `config.MODELS.default_model` [benchmarks/benchmark.py:330-330]().
*   `--tokenizer`: Selects the tokenizer type (`regex` or `unicode`). Defaults to `regex` [benchmarks/benchmark.py:333-333]().
*   `--compare`: Generates comparison plots from existing benchmark results without running new tests [benchmarks/benchmark.py:336-336]().
*   `--output_dir`: Specifies the directory to save results and plots. Defaults to `benchmark_results` [benchmarks/benchmark.py:339-339]().

```mermaid
graph TD
    A[User Command Line] --> B{argparse.ArgumentParser};
    B --> C{--model <model_id>};
    B --> D{--tokenizer <regex|unicode>};
    B --> E{--compare};
    B --> F{--output_dir <path>};

    C --> G[BenchmarkRunner.test_single_extraction(model_id=...)];
    D --> H[BenchmarkRunner.set_tokenizer(tokenizer_type=...)];
    E --> I[plotting.create_comparison_plots(loaded_results)];
    F --> J[config.PATHS.results_dir = Path(output_dir)];

    G --> K[Run Benchmark];
    H --> K;
    I --> L[Generate Plots];
    J --> K;
    J --> L;
```
Title: Benchmark Configuration Options
Sources:
- [benchmarks/benchmark.py:327-342]()
- [benchmarks/benchmark.py:76-83]()
- [benchmarks/benchmark.py:140-249]()
- [benchmarks/plotting.py:38-77]()
- [benchmarks/config.py:90-93]()

## Output and Visualization

Benchmark results are saved in a JSON file within the `benchmark_results/` directory (or the specified `--output_dir`) [benchmarks/config.py:90-93](). The filename includes a timestamp for easy identification [benchmarks/config.py:99-100]().

The `benchmarks/plotting.py` module generates PNG plots that summarize the performance. These plots include:
*   **Tokenization Throughput**: Tokens per second versus number of words [benchmarks/plotting.py:84-123]().
*   **Tokenization Rate**: Tokens per character for different text types [benchmarks/plotting.py:125-168]().
*   **Extraction Density**: Entities extracted per 1000 characters for various text types [benchmarks/plotting.py:170-214]().
*   **Processing Speed**: Characters processed per second during extraction [benchmarks/plotting.py:216-259]().
*   **Summary Table**: A table summarizing key metrics like average latency and success rate [benchmarks/plotting.py:261-309]().

An example of the multi-panel plot structure:

```mermaid
graph TD
    subgraph "Benchmark Visualization (PNG)"
        A[Overall Title: LangExtract Benchmark - Timestamp]
        A --> B(Tokenization Throughput);
        A --> C(Tokenization Rate by Text Type);
        A --> D(Extraction Density);
        A --> E(Processing Speed);
        A --> F(Summary Metrics Table);
        A --> G(Unused Panel);
    end

    B -- "X: Words (log scale)" --> B_data[Y: Tokens per Second];
    C -- "X: Text Type" --> C_data[Y: Tokens per Character];
    D -- "X: Text Type" --> D_data[Y: Entities per 1K Characters];
    E -- "X: Text Type" --> E_data[Y: Chars per Second];
    F -- "Rows: Metric" --> F_data[Cols: Value];

    style A fill:#fff,stroke:#333,stroke-width:2px
```
Title: Benchmark Plot Structure
Sources:
- [benchmarks/plotting.py:38-77]()
- [benchmarks/plotting.py:84-123]()
- [benchmarks/plotting.py:125-168]()
- [benchmarks/plotting.py:170-214]()
- [benchmarks/plotting.py:216-259]()
- [benchmarks/plotting.py:261-309]()

---

# Page: Fuzzy Alignment Benchmarks

# Fuzzy Alignment Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/config.py](benchmarks/config.py)
- [benchmarks/fuzzy_benchmark.py](benchmarks/fuzzy_benchmark.py)
- [benchmarks/plotting.py](benchmarks/plotting.py)
- [langextract/prompt_validation.py](langextract/prompt_validation.py)
- [tests/fuzzy_alignment_cases_test.py](tests/fuzzy_alignment_cases_test.py)
- [tests/prompt_validation_test.py](tests/prompt_validation_test.py)

</details>



This page details the `fuzzy_benchmark.py` script and the `tests/fuzzy_alignment_cases_test.py` suite, which are used to evaluate the performance and correctness of fuzzy alignment algorithms within LangExtract. The primary focus is on comparing the quality and speed of the Longest Common Subsequence (LCS) algorithm against a legacy fuzzy alignment method. The benchmarks include various test cases, from small, planted spans for correctness verification to larger texts for performance measurement, and provide plotting capabilities to visualize the results.

## Fuzzy Alignment Benchmarking Script (`fuzzy_benchmark.py`)

The `fuzzy_benchmark.py` script is designed to measure the wall-time and correctness of the `_fuzzy_align_extraction` function, particularly comparing the LCS algorithm with a legacy approach. It generates synthetic source texts and "plants" specific extractions within them to create controlled test scenarios.

The script can be executed from the repository root with various command-line arguments to control the benchmark:
*   `python benchmarks/fuzzy_benchmark.py`
*   `python benchmarks/fuzzy_benchmark.py --sizes planted_contiguous,perf_1k`
*   `python benchmarks/fuzzy_benchmark.py --sizes large --runs 1`
*   `python benchmarks/fuzzy_benchmark.py --tokenizer unicode`
*   `python benchmarks/fuzzy_benchmark.py --algorithm lcs`
*   `python benchmarks/fuzzy_benchmark.py --algorithm legacy`
[benchmarks/fuzzy_benchmark.py:19-27]()

### Data Generation

The benchmark relies on generating source text and planting specific extraction spans.
*   `_generate_source_text(n_tokens: int, seed: int = 42) -> str` [benchmarks/fuzzy_benchmark.py:111-115]() creates a deterministic source text by randomly selecting words from `_WORD_POOL` [benchmarks/fuzzy_benchmark.py:43-108]().
*   `_plant_span(source: str, target: str, position: int) -> str` [benchmarks/fuzzy_benchmark.py:118-123]() inserts a target string at a specified token position in the source text.
*   `_plant_gapped(source: str, tokens: list[str], start: int, gap: int) -> str` [benchmarks/fuzzy_benchmark.py:126-133]() inserts tokens with specified gaps between them into the source text, simulating non-contiguous matches.

### Benchmark Cases

The `_build_cases()` function [benchmarks/fuzzy_benchmark.py:143-223]() defines various benchmark scenarios:
*   **Planted correctness cases**: Small, fast tests with known outcomes.
    *   `planted_contiguous`: An exact, contiguous 3-token span planted in a 200-token source.
    *   `planted_fuzzy`: A 3-token fuzzy match (e.g., with stemming variations) in a 200-token source.
    *   `planted_gapped`: A 3-token gapped match (tokens separated by noise) in a 200-token source.
    *   `planted_negative`: A near-miss negative case where extraction tokens are not present in the source.
*   **Performance stress cases**:
    *   `perf_1k`: A 5-token in-vocabulary extraction in a 1000-token source.
*   **Scale cases (opt-in)**:
    *   `large`: A 5-token in-vocabulary extraction in a 5000-token source.
    *   `stress`: A 5-token in-vocabulary extraction in a 10000-token source.

Each case specifies the source text, the `extraction_text`, and expected outcomes such as `expect_match`, `expect_token_interval`, `expect_char_interval`, and `expect_substring`.

### Execution and Reporting

The `main()` function [benchmarks/fuzzy_benchmark.py:226-499]() parses command-line arguments, iterates through the selected benchmark cases, and runs the alignment process.
For each case and algorithm (`lcs` or `legacy`), it performs the following steps:
1.  Initializes a `WordAligner` [langextract/resolver.py]().
2.  Tokenizes the source text using the specified tokenizer (default `RegexTokenizer` [langextract/core/tokenizer.py](), or `UnicodeTokenizer` [langextract/core/tokenizer.py]() if `--tokenizer unicode` is used).
3.  Calls either `aligner._lcs_fuzzy_align_extraction` [tests/fuzzy_alignment_cases_test.py:147-154]() or `aligner._fuzzy_align_extraction` [tests/fuzzy_alignment_cases_test.py:155-162]() based on the chosen algorithm.
4.  Measures the execution time.
5.  Compares the actual alignment results (e.g., `alignment_status`, `token_interval`, `char_interval`, `matched_text`) against the expected values defined in the benchmark case.
6.  Collects performance metrics (wall-time) and correctness results (pass/fail).
7.  Prints a summary of the results, including average wall-time and correctness for each algorithm and case.
8.  Optionally, it can generate plots using `benchmarks/plotting.py` [benchmarks/fuzzy_benchmark.py:496]().

#### Fuzzy Alignment Algorithms

The `AlignmentPolicy` class [langextract/prompt_validation.py:112-122]() defines configuration for alignment validation, including:
*   `enable_fuzzy_alignment`: Whether to use fuzzy alignment.
*   `fuzzy_alignment_threshold`: Minimum similarity score for a fuzzy match.
*   `accept_match_lesser`: Whether to accept `MATCH_LESSER` status.
*   `fuzzy_alignment_algorithm`: Specifies the fuzzy algorithm, defaulting to `"lcs"` [langextract/prompt_validation.py:44]().
*   `exact_alignment_algorithm`: Specifies the exact algorithm, defaulting to `"dp"` (dynamic programming) [langextract/prompt_validation.py:45]().

The `validate_prompt_alignment` function [langextract/prompt_validation.py:130-145]() uses these policies when aligning extractions.

### Plotting Results

The `benchmarks/plotting.py` script provides functions to visualize benchmark results. The `create_diverse_plots` function [benchmarks/plotting.py:36-78]() generates a multi-panel plot, though the `fuzzy_benchmark.py` script primarily focuses on reporting raw performance and correctness. The plotting module is more generally used by `benchmarks/benchmark.py` for broader performance metrics.

#### Diagram: Fuzzy Alignment Benchmark Data Flow

```mermaid
graph TD
    A[Start fuzzy_benchmark.py] --> B{Parse Arguments};
    B --> C{Select Tokenizer};
    C --> D{Build Benchmark Cases};
    D -- For each Case --> E{Generate Source Text};
    E --> F{Plant Spans/Gaps};
    F --> G{Create Extraction};
    G --> H{Run Alignment};
    H -- "Algorithm: LCS or Legacy" --> I[resolver.WordAligner._lcs_fuzzy_align_extraction];
    H -- "Algorithm: LCS or Legacy" --> J[resolver.WordAligner._fuzzy_align_extraction];
    I --> K{Measure Time & Validate Result};
    J --> K;
    K --> L{Collect Metrics};
    L -- All Cases Done --> M{Generate Report};
    M --> N[Print Summary];
    M --> O{Optional: Generate Plots};
    O --> P[benchmarks/plotting.py];
    P --> Q[Output PNG];
```
Sources:
*   [benchmarks/fuzzy_benchmark.py:19-27]()
*   [benchmarks/fuzzy_benchmark.py:111-115]()
*   [benchmarks/fuzzy_benchmark.py:43-108]()
*   [benchmarks/fuzzy_benchmark.py:118-123]()
*   [benchmarks/fuzzy_benchmark.py:126-133]()
*   [benchmarks/fuzzy_benchmark.py:143-223]()
*   [benchmarks/fuzzy_benchmark.py:226-499]()
*   [langextract/resolver.py]()
*   [langextract/core/tokenizer.py]()
*   [tests/fuzzy_alignment_cases_test.py:147-154]()
*   [tests/fuzzy_alignment_cases_test.py:155-162]()
*   [benchmarks/plotting.py:36-78]()
*   [benchmarks/fuzzy_benchmark.py:496]()
*   [langextract/prompt_validation.py:112-122]()
*   [langextract/prompt_validation.py:44]()
*   [langextract/prompt_validation.py:45]()
*   [langextract/prompt_validation.py:130-145]()

## Fuzzy Alignment Case Tests (`tests/fuzzy_alignment_cases_test.py`)

This test suite provides correctness oracles for fuzzy alignment, ensuring that changes to the `_fuzzy_align_extraction` implementation do not introduce regressions. It uses planted-span cases similar to the benchmark script but focuses on asserting exact `token_interval`, `char_interval`, and `matched_substring` values.
[tests/fuzzy_alignment_cases_test.py:15-20]()

### Test Setup

The test file defines helper functions for generating source text and planting spans, mirroring those in `fuzzy_benchmark.py`:
*   `_generate_source(n, seed=42)` [tests/fuzzy_alignment_cases_test.py:101-104]()
*   `_plant_span(source, target, pos)` [tests/fuzzy_alignment_cases_test.py:107-112]()
*   `_plant_gapped(source, tokens, start, gap)` [tests/fuzzy_alignment_cases_test.py:115-122]()

It pre-defines base source texts and planted versions:
*   `_BASE_200`: A 200-token source.
*   `_PLANTED`: `_BASE_200` with "metformin hydrochloride tablet" planted at token 50.
*   `_GAPPED`: A 200-token source with "metformin", "hydrochloride", "tablet" planted with gaps.
[tests/fuzzy_alignment_cases_test.py:165-172]()

### Test Cases

The `_PLANTED_POSITIVE_CASES` tuple [tests/fuzzy_alignment_cases_test.py:175-236]() contains a series of `dict` objects, each representing a test case. These cases cover:
*   **Contiguous matches**: Exact matches for both LCS and legacy algorithms.
*   **Fuzzy stemming matches**: Cases where the extraction text has morphological variations (e.g., "metformins" vs. "metformin") but should still align to the original text. Both LCS and legacy algorithms are tested.
*   **Gapped matches**: Cases where the extraction tokens are scattered within the source text with intervening words. Both LCS and legacy algorithms are tested.

Each test case specifies:
*   `testcase_name`: A descriptive name.
*   `algorithm`: `"lcs"` or `"legacy"`.
*   `source`: The source text.
*   `extraction_text`: The text to be aligned.
*   `expect_token_interval`: The expected token span.
*   `expect_char_interval`: The expected character span.
*   `expect_substring`: The exact substring expected to be matched in the source.

### Test Execution

The `FuzzyAlignmentTest` class [tests/fuzzy_alignment_cases_test.py:240-656]() uses `parameterized.named_parameters` to run each case with both `RegexTokenizer` and `UnicodeTokenizer`.
The `test_planted_positive_cases` method [tests/fuzzy_alignment_cases_test.py:249-290]() performs the following for each case:
1.  Initializes a `WordAligner` [langextract/resolver.py]().
2.  Calls the `_run` helper function [tests/fuzzy_alignment_cases_test.py:125-162]() to execute the specified fuzzy alignment algorithm (`_lcs_fuzzy_align_extraction` or `_fuzzy_align_extraction`).
3.  Asserts that the `alignment_status` is `MATCH_FUZZY`.
4.  Asserts that the `token_interval`, `char_interval`, and the extracted `matched_text` match the expected values.

There are also tests for negative cases (`test_planted_negative_cases` [tests/fuzzy_alignment_cases_test.py:292-319]()) and edge cases like empty extractions (`test_empty_extraction` [tests/fuzzy_alignment_cases_test.py:321-339]()).

### Diagram: Fuzzy Alignment Test Flow

```mermaid
graph TD
    A[Start tests/fuzzy_alignment_cases_test.py] --> B{Parameterized Test Cases};
    B -- For each Case --> C{Setup Source & Extraction};
    C --> D{Select Tokenizer};
    D --> E{Initialize WordAligner};
    E --> F{Call _run function};
    F -- "Algorithm: LCS" --> G[resolver_lib._lcs_fuzzy_align_extraction];
    F -- "Algorithm: Legacy" --> H[resolver_lib._fuzzy_align_extraction];
    G --> I{Assert Alignment Status};
    H --> I;
    I --> J{Assert Token Interval};
    J --> K{Assert Char Interval};
    K --> L{Assert Matched Substring};
    L -- All Assertions Pass --> M[Test Case Passed];
    L -- Any Assertion Fails --> N[Test Case Failed];
```
Sources:
*   [tests/fuzzy_alignment_cases_test.py:15-20]()
*   [tests/fuzzy_alignment_cases_test.py:101-104]()
*   [tests/fuzzy_alignment_cases_test.py:107-112]()
*   [tests/fuzzy_alignment_cases_test.py:115-122]()
*   [tests/fuzzy_alignment_cases_test.py:165-172]()
*   [tests/fuzzy_alignment_cases_test.py:175-236]()
*   [tests/fuzzy_alignment_cases_test.py:240-656]()
*   [tests/fuzzy_alignment_cases_test.py:249-290]()
*   [langextract/resolver.py]()
*   [tests/fuzzy_alignment_cases_test.py:125-162]()
*   [tests/fuzzy_alignment_cases_test.py:292-319]()
*   [tests/fuzzy_alignment_cases_test.py:321-339]()

## Prompt Validation Integration

The `prompt_validation` module [langextract/prompt_validation.py]() plays a crucial role in ensuring the quality of few-shot examples by aligning extractions to their source text. The `validate_prompt_alignment` function [langextract/prompt_validation.py:130-145]() uses the `WordAligner` [langextract/resolver.py]() and `AlignmentPolicy` [langextract/prompt_validation.py:112-122]() to perform these checks.

The `tests/prompt_validation_test.py` [tests/prompt_validation_test.py]() verifies that different alignment types (exact, fuzzy, failed) are correctly detected and reported. For instance, `test_alignment_detection` [tests/prompt_validation_test.py:29-70]() includes cases for `MATCH_LESSER` (a type of fuzzy match) and `None` (failed alignment). This ensures that the fuzzy alignment logic, including the algorithms benchmarked, correctly informs the prompt validation system.

Sources:
*   [langextract/prompt_validation.py]()
*   [langextract/prompt_validation.py:130-145]()
*   [langextract/resolver.py]()
*   [langextract/prompt_validation.py:112-122]()
*   [tests/prompt_validation_test.py]()
*   [tests/prompt_validation_test.py:29-70]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/batch_api_example.md](docs/examples/batch_api_example.md)
- [langextract/core/data.py](langextract/core/data.py)
- [langextract/extraction.py](langextract/extraction.py)
- [langextract/factory.py](langextract/factory.py)
- [langextract/progress.py](langextract/progress.py)
- [langextract/providers/gemini_batch.py](langextract/providers/gemini_batch.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [langextract/resolver.py](langextract/resolver.py)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [tests/data_lib_test.py](tests/data_lib_test.py)
- [tests/extract_precedence_test.py](tests/extract_precedence_test.py)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/registry_test.py](tests/registry_test.py)
- [tests/test_gemini_batch_api.py](tests/test_gemini_batch_api.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout LangExtract. It is intended to help onboarding engineers navigate the extraction pipeline, provider system, and data structures.

## Core Extraction Terminology

Terms related to the primary function of the library: extracting structured data from unstructured text.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AnnotatedDocument** | The final output container of an extraction task, containing the original text and a list of `Extraction` objects. | [langextract/core/data.py:206-211]() |
| **Extraction** | A single unit of information (e.g., a "medication" or "date") identified in the source text, including its class, text, and attributes. | [langextract/core/data.py:64-96]() |
| **Extraction Pass** | A sequential iteration over the text. Multiple passes can improve recall by asking the LLM to find entities missed in previous passes. | [langextract/extraction.py:64-64]() |
| **Source Grounding** | The process of mapping an LLM's text output back to specific character offsets in the original input document. | [README.md:39-39]() |
| **ExampleData** | Few-shot examples provided in the prompt to guide the LLM's extraction behavior and schema adherence. | [langextract/core/data.py:236-244]() |
| **TextChunk** | A segment of a document, typically split by sentences, used to fit within LLM context windows. | [langextract/chunking.py:40-49]() |

**Sources:** [langextract/core/data.py:64-244](), [langextract/extraction.py:45-75](), [README.md:33-47](), [langextract/chunking.py:40-49]()

---

## Provider System Concepts

LangExtract uses a plugin-based architecture to support multiple LLM backends (Gemini, OpenAI, Ollama).

### Provider Discovery and Routing
The system uses a "lazy" registration pattern where providers are only loaded when a matching `model_id` is requested.

*   **Registry**: A runtime mapping of model ID regex patterns to provider classes. [langextract/providers/router.py:15-19]()
*   **Entry Points**: A Python mechanism used to discover third-party provider plugins installed as separate packages under the `langextract.providers` group. [tests/provider_plugin_test.py:53-55]()
*   **Priority**: A numeric value used to resolve conflicts when multiple providers match the same `model_id` pattern. [langextract/providers/router.py:46-46]()

### Provider Data Flow
The following diagram bridges the **Natural Language Space** (Model IDs and Patterns) to the **Code Entity Space** (Classes and Methods).

**Diagram: Provider Resolution and Inference**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ID["model_id (e.g. 'gemini-3.5-flash')"]
        PAT["Regex Pattern (e.g. '^gemini-.*')"]
    end

    subgraph "Code Entity Space"
        Router["router.resolve(model_id)"]
        Factory["factory.create_model()"]
        Base["BaseLanguageModel (Interface)"]
        Impl["GeminiLanguageModel (Implementation)"]
        
        Router -- "matches" --> PAT
        Factory -- "calls" --> Router
        Router -- "returns" --> Impl
        Impl -- "implements" --> Base
        Impl -- "executes" --> Infer["infer(batch_prompts)"]
    end

    ID --> Router
```

**Sources:** [langextract/providers/router.py:139-166](), [langextract/core/base_model.py:32-51](), [tests/provider_plugin_test.py:73-110]()

---

## Alignment and Tokenization

Alignment ensures that every extraction is linked to its exact location in the source text.

*   **CharInterval**: A data structure representing the `start_pos` (inclusive) and `end_pos` (exclusive) of a string in the source text. [langextract/core/data.py:51-60]()
*   **TokenInterval**: Represents an interval over tokens (start/end indices) in tokenized text. [langextract/core/tokenizer.py:79-88]()
*   **AlignmentStatus**: An enum describing the quality of the match between the LLM output and source text (e.g., `MATCH_EXACT`, `MATCH_FUZZY`, `MATCH_LESSER`). [langextract/core/data.py:43-47]()
*   **Fuzzy Alignment**: A fallback mechanism using algorithms like Longest Common Subsequence (LCS) to find matches when the LLM slightly paraphrases the source text. [langextract/resolver.py:158-171]()

**Sources:** [langextract/core/data.py:43-126](), [langextract/core/tokenizer.py:79-131](), [langextract/resolver.py:158-205]()

---

## CI/CD and Configuration Terms

*   **Resolver Params**: A dictionary passed to `lx.extract()` to tune alignment behavior, such as `enable_fuzzy_alignment` or `fuzzy_alignment_threshold`. [langextract/extraction.py:130-146]()
*   **Fenced Output**: LLM output wrapped in Markdown code blocks (e.g., ` ```json `). The `AbstractResolver` can be configured to expect or strip these via `fence_output`. [langextract/resolver.py:94-115]()
*   **Schema Constraints**: Forcing the LLM to output valid JSON/YAML that follows a specific structure, often implemented via `BaseLanguageModel.apply_output_schema`. [langextract/core/base_model.py:68-77]()
*   **Output Schema**: A `JsonSchema` defining the raw output envelope, enabling structured output modes in supported models. [langextract/extraction.py:69-69]()

**Diagram: Configuration to Execution**
```mermaid
graph LR
    subgraph "Configuration Objects"
        RC["resolver_params (dict)"]
        MC["ModelConfig (class)"]
        AS["AlignmentStatus (enum)"]
    end

    subgraph "Execution Logic"
        Ext["lx.extract()"]
        Res["Resolver.align()"]
        Tok["RegexTokenizer.tokenize()"]
    end

    RC --> Res
    MC --> Ext
    AS --> Res
    Ext -- "uses" --> Tok
    Ext -- "delegates to" --> Res
```

**Sources:** [langextract/extraction.py:45-75](), [langextract/resolver.py:77-85](), [langextract/core/base_model.py:116-152]()

---

## Batch Processing

Terms related to processing multiple prompts or documents in a single, often asynchronous, operation.

*   **BatchConfig**: A dataclass defining parameters for batch inference, such as `enabled`, `threshold`, `poll_interval`, and `enable_caching`. [langextract/providers/gemini_batch.py:79-103]()
*   **Batch Job**: An asynchronous task submitted to a language model provider (e.g., Vertex AI Batch Prediction) to process a large number of prompts. [tests/test_gemini_batch_api.py:37-46]()
*   **Threshold**: The minimum number of prompts required to trigger batch processing instead of real-time inference. [langextract/providers/gemini_batch.py:108-109]()
*   **Caching**: Storing batch inference results in a persistent storage (like GCS) to avoid re-processing identical prompts, controlled by `enable_caching` and `retention_days`. [langextract/providers/gemini_batch.py:90-92]()

**Diagram: Batch Processing Workflow**
```mermaid
graph TD
    subgraph "User Interaction"
        A[("lx.extract() call")]
    end

    subgraph "LangExtract Internal Logic"
        B{{"Check BatchConfig.enabled"}}
        C{{"Check prompt count >= BatchConfig.threshold"}}
        D["factory.create_model()"]
        E["GeminiLanguageModel.infer()"]
        F["_submit_batch_job()"]
        G["_poll_batch_job()"]
        H["_download_and_parse_results()"]
        I["AnnotatedDocument output"]
    end

    A --> B
    B -- "True" --> C
    C -- "True" --> D
    D --> E
    E -- "Batch Mode" --> F
    F --> G
    G -- "Job Succeeded" --> H
    H --> I
    C -- "False" --> E
    E -- "Real-time Mode" --> I

    subgraph "External Services"
        J["GCS Bucket (Input/Output/Cache)"]
        K["Vertex AI Batch Prediction API"]
    end

    F --> K
    G --> K
    H --> J
```

**Sources:** [langextract/providers/gemini_batch.py:79-103](), [langextract/providers/gemini_batch.py:108-109](), [langextract/providers/gemini_batch.py:90-92](), [tests/test_gemini_batch_api.py:37-46](), [docs/examples/batch_api_example.md:52-62]()

---

## Technical Jargon Summary Table

| Abbreviation / Term | Full Name | Context |
| :--- | :--- | :--- |
| **LCS** | Longest Common Subsequence | Default algorithm for fuzzy alignment. [langextract/resolver.py:59-61]() |
| **DP** | Dynamic Programming | Default algorithm for exact alignment. [langextract/resolver.py:66-68]() |
| **JSONL** | JSON Lines | The standard format for saving multiple annotated documents. [README.md:123-125]() |
| **Prompt Alignment** | N/A | A state where few-shot examples match their provided source text verbatim. [README.md:92-92]() |
| **NFC** | Normalization Form C | Unicode normalization; `UnicodeTokenizer` avoids this to preserve indices. [langextract/core/tokenizer.py:139-140]() |

**Sources:** [langextract/resolver.py:59-72](), [langextract/core/tokenizer.py:139-145](), [README.md:92-125]()