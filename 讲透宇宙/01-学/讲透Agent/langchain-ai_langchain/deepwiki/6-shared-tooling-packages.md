<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 6 Shared Tooling Packages · fetched 2026-11-13 -->

# Shared Tooling Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/model-profiles/pyproject.toml](libs/model-profiles/pyproject.toml)
- [libs/model-profiles/uv.lock](libs/model-profiles/uv.lock)
- [libs/standard-tests/pyproject.toml](libs/standard-tests/pyproject.toml)
- [libs/standard-tests/uv.lock](libs/standard-tests/uv.lock)
- [libs/text-splitters/pyproject.toml](libs/text-splitters/pyproject.toml)
- [libs/text-splitters/uv.lock](libs/text-splitters/uv.lock)

</details>



## Purpose and Scope

The LangChain monorepo includes several standalone support and tooling packages located under `libs/` that provide cross-cutting capabilities for text manipulation, conformance testing, and model metadata management. These packages decouple heavy testing dependencies, NLP libraries, and CLI utilities from `langchain-core` while providing standardized infrastructure utilized across partner integration packages and the primary runtime packages (`libs/text-splitters/`, `libs/standard-tests/`, `libs/model-profiles/`) [libs/text-splitters/pyproject.toml:6-22](), [libs/standard-tests/pyproject.toml:6-22](), [libs/model-profiles/pyproject.toml:6-22]().

For detailed documentation, refer to the child pages:
- [Text Splitters](#6.1) — TextSplitter base, character/markdown/HTML/JSON/JSX splitters and NLP-based splitters.
- [Standard Tests (langchain-tests)](#6.2) — Conformance test suites for chat models, tools, vector stores, retrievers, stores; pytest plugin and sandboxes.
- [Model Profiles](#6.3) — ModelProfile schema, langchain-profiles CLI refresh/summarize, augmentation TOMLs, generated _profiles.py per provider.

---

## Big Picture: Shared Tooling in the Monorepo Architecture

The shared tooling packages act as utility layers supporting core abstractions, partner packages, and continuous integration pipelines. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:TextProcessing"
        NL_Text["RawDocumentCorpus"] --> TS["langchain-text-splitters package libs/text-splitters"]
    end
    
    subgraph "CodeEntitySpace:SplitterClasses"
        TS --> TS_Base["TextSplitter"]
        TS --> TS_Character["CharacterTextSplitter"]
        TS --> TS_Markdown["MarkdownTextSplitter"]
        TS --> TS_HTML["HTMLHeaderTextSplitter"]
        TS --> TS_JSON["RecursiveJsonSplitter"]
        TS --> TS_Spacy["SpacyTextSplitter"]
        TS --> TS_SentenceTransformers["SentenceTransformersTokenTextSplitter"]
    end

    subgraph "TestingAndConformanceSpace"
        ST["langchain-tests package libs/standard-tests"] --> TestRunner["pytest Conformance Suites"]
        TestRunner --> ChatModelTests["ChatModelTests"]
        TestRunner --> VectorStoreTests["VectorStoreIntegrationTests"]
    end

    subgraph "ModelMetadataSpace"
        MP["langchain-model-profiles package libs/model-profiles"] --> CLI["langchain-profiles CLI entrypoint"]
        CLI --> Profiles["Generated _profiles.py files per provider"]
    end

    %% Bridges from Natural Language Space to Code Entity Space
    NL_Text -->|chunking| TS_Base
    NL_Text -->|tokenizer support| TS_SentenceTransformers

    %% Bridge from Testing Space to Model Metadata Space by provider metadata
    ChatModelTests --> MP
```

Sources:  
- [libs/text-splitters/pyproject.toml:6-22]()  
- [libs/standard-tests/pyproject.toml:6-22]()  
- [libs/model-profiles/pyproject.toml:6-22]()  

---

## 6.1. Text Splitters

The `langchain-text-splitters` package (`libs/text-splitters`) provides modular and extensible text chunking utilities to break down large documents or structured data into manageable pieces [libs/text-splitters/pyproject.toml:7](). The package defines the abstract base class `TextSplitter` which supports configurable chunk size, overlap, and separator handling.

Specialized splitters handle various data formats and tokenization requirements, including character-based splitting, Markdown structural parsing, HTML tag extraction, JSON recursive hierarchy splitting, and NLP-based tokenization via spaCy and Sentence Transformers. The package depends on `langchain-core` [libs/text-splitters/pyproject.toml:28-29]().

For details, see [Text Splitters](#6.1).

Sources:  
- [libs/text-splitters/pyproject.toml:7]()  
- [libs/text-splitters/pyproject.toml:28-29]()  

---

## 6.2. Standard Tests (langchain-tests)

The `langchain-tests` package (`libs/standard-tests`) contains comprehensive conformance and integration test suites for critical LangChain components such as chat models, tools, vector stores, retrievers, and key-value stores [libs/standard-tests/pyproject.toml:7](). It exposes a pytest plugin (`langsmith_ci = "langchain_tests._langsmith_plugin"`) that standardizes test setup, fixture parametrization, and snapshot/VCR-based replay testing [libs/standard-tests/pyproject.toml:51-52]().

These test suites guarantee behavioral consistency and cross-provider compliance across all partner integration packages and core runtime implementations. The package lists `langchain-core`, `pytest`, `syrupy`, `vcrpy`, and `httpx` as key dependencies [libs/standard-tests/pyproject.toml:27-39]().

For details, see [Standard Tests (langchain-tests)](#6.2).

Sources:  
- [libs/standard-tests/pyproject.toml:7]()  
- [libs/standard-tests/pyproject.toml:27-39]()  
- [libs/standard-tests/pyproject.toml:51-52]()  

---

## 6.3. Model Profiles

The `langchain-model-profiles` package (`libs/model-profiles`) maintains structured schema definitions and metadata about various language and chat model providers [libs/model-profiles/pyproject.toml:7](). It provides the `langchain-profiles` CLI script (`langchain_model_profiles.cli:main`) to refresh profile data, summarize model capabilities, and generate provider-specific Python modules (`_profiles.py`) [libs/model-profiles/pyproject.toml:32-33]().

These generated modules ensure that model capability flags, context window limitations, and feature support matrices remain synchronized across the ecosystem. The package depends on `httpx` and `typing-extensions` [libs/model-profiles/pyproject.toml:27-30]().

For details, see [Model Profiles](#6.3).

Sources:  
- [libs/model-profiles/pyproject.toml:7]()  
- [libs/model-profiles/pyproject.toml:27-30]()  
- [libs/model-profiles/pyproject.toml:32-33]()  

---

This overview highlights the architectural role and contents of the shared tooling packages, clarifying their relationships and providing entry points to detailed child documentation pages.

---

