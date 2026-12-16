<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 3 Core Architecture · fetched 2026-11-19 -->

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

