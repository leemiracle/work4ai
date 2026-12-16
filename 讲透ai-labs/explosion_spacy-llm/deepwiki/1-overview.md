<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)
- [spacy_llm/compat.py](spacy_llm/compat.py)
- [spacy_llm/models/langchain/model.py](spacy_llm/models/langchain/model.py)
- [spacy_llm/pipeline/llm.py](spacy_llm/pipeline/llm.py)
- [spacy_llm/tests/models/test_langchain.py](spacy_llm/tests/models/test_langchain.py)
- [spacy_llm/tests/pipeline/test_llm.py](spacy_llm/tests/pipeline/test_llm.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to `spacy-llm`, a Python package that integrates Large Language Models (LLMs) into [spaCy](https://spacy.io) natural language processing pipelines. The system enables structured NLP tasks using LLM prompting without requiring training data, while maintaining compatibility with spaCy's ecosystem and performance optimizations.

For detailed information about specific components, see [Core Components](#3). For task-specific documentation, see [Tasks](#4). For model provider integrations, see [Models](#5).

## System Architecture

`spacy-llm` operates as a modular extension to spaCy, providing the `LLMWrapper` pipeline component that orchestrates prompt generation, LLM execution, and response parsing through a registry-based configuration system.

```mermaid
graph TB
    subgraph "spaCy Integration Layer"
        A[Language] --> B["LLMWrapper Component"]
        B --> C["llm pipeline factory"]
    end
    
    subgraph "Core spacy-llm Architecture"
        D["@llm_tasks Registry"] --> E["Task Implementations"]
        F["@llm_models Registry"] --> G["Model Providers"]
        H["Cache System"] --> I["BatchCache"]
        J["Configuration System"] --> K["confection.Config"]
    end
    
    subgraph "Task Ecosystem"
        E --> L["NERTask"]
        E --> M["TextCatTask"] 
        E --> N["SentimentTask"]
        E --> O["SummarizationTask"]
        E --> P["Other Tasks"]
    end
    
    subgraph "Model Ecosystem"
        G --> Q["OpenAI Models"]
        G --> R["Anthropic Models"]
        G --> S["HuggingFace Models"]
        G --> T["LangChain Integration"]
        G --> U["Other Providers"]
    end
    
    B --> D
    B --> F
    B --> H
    B --> J
    
    K --> B
    I --> B
```

**System Architecture Overview**
*Sources: [spacy_llm/pipeline/llm.py:47-96](), [setup.cfg:37-42](), [README.md:14-48]()*

## Component Relationships

The system implements a clean separation between task logic (prompt generation and response parsing) and model execution, enabling flexible composition through spaCy's registry system.

```mermaid
graph LR
    subgraph "Document Processing Flow"
        A["Doc"] --> B["LLMWrapper.__call__"]
        B --> C["task.generate_prompts"]
        C --> D["model.execute"]
        D --> E["task.parse_responses"]
        E --> F["Updated Doc"]
    end
    
    subgraph "Core Components"
        G["LLMTask Protocol"] --> H["BuiltinTask"]
        G --> I["ShardingLLMTask"]
        J["PromptExecutorType"] --> K["ModelWithContextLength"]
        L["Cache Protocol"] --> M["BatchCache implementation"]
    end
    
    subgraph "Type Safety Layer"
        N["validate_type_consistency"] --> O["Task-Model compatibility"]
        P["Protocol definitions"] --> Q["Runtime type checking"]
    end
    
    C -.-> G
    D -.-> J
    B -.-> L
    B -.-> N
```

**Component Interaction Model**
*Sources: [spacy_llm/pipeline/llm.py:98-399](), [spacy_llm/ty.py](), [spacy_llm/registry.py]()*

## Key Capabilities

### Modular Task System

The system provides built-in implementations for common NLP tasks while supporting custom task development through the registry system:

| Task Category | Built-in Tasks | Registry Handle Pattern |
|---------------|----------------|-------------------------|
| **Entity Processing** | NER, Entity Linking | `@llm_tasks = "spacy.NER.v3"` |
| **Classification** | TextCat, Sentiment, SpanCat | `@llm_tasks = "spacy.TextCat.v3"` |
| **Generation** | Summarization, Translation | `@llm_tasks = "spacy.Summarization.v1"` |
| **Linguistic Analysis** | Lemmatization, Relation Extraction | `@llm_tasks = "spacy.REL.v1"` |
| **Custom Processing** | Raw prompt execution | `@llm_tasks = "spacy.Raw.v1"` |

*Sources: [README.md:34-47](), [spacy_llm/tasks/](), [spacy_llm/tests/pipeline/test_llm.py:310-338]()*

### Multi-Provider Model Support

The system integrates with both cloud-based APIs and local model implementations:

```mermaid
graph TD
    subgraph "REST API Providers"
        A["@llm_models"] --> B["spacy.GPT-4.v2"]
        A --> C["spacy.Claude-2.v1"] 
        A --> D["spacy.Command.v1"]
        A --> E["spacy.PaLM.v1"]
    end
    
    subgraph "Local Model Providers"
        A --> F["spacy.Falcon.v1"]
        A --> G["spacy.Llama2.v1"]
        A --> H["spacy.Mistral.v1"]
    end
    
    subgraph "Integration Layers"
        A --> I["langchain.*.v1"]
        A --> J["spacy.NoOp.v1"]
    end
    
    subgraph "Common Interface"
        K["PromptExecutorType"] --> L["Iterable[Iterable[str]] input"]
        K --> M["Iterable[Iterable[str]] output"]
        N["ModelWithContextLength"] --> O["context_length property"]
    end
    
    B --> K
    I --> K
    B --> N
```

**Model Provider Architecture**
*Sources: [spacy_llm/models/](), [spacy_llm/models/langchain/model.py:14-185](), [README.md:20-33]()*

### Performance Optimization Features

The system includes several optimization mechanisms:

- **Caching System**: Document-level caching with configurable persistence via `BatchCache`
- **Document Sharding**: Automatic splitting of large documents that exceed model context limits
- **Batch Processing**: Efficient processing of document streams through `LLMWrapper.pipe()`
- **Type Validation**: Runtime consistency checking between task and model interfaces

*Sources: [spacy_llm/pipeline/llm.py:209-319](), [spacy_llm/cache/](), [spacy_llm/ty.py:21]()*

## Integration with spaCy

`spacy-llm` integrates seamlessly with spaCy's pipeline architecture through the factory system:

```python
# Configuration-based setup
[components.llm]
factory = "llm"

[components.llm.task]
@llm_tasks = "spacy.TextCat.v3"
labels = ["POSITIVE", "NEGATIVE"]

[components.llm.model]  
@llm_models = "spacy.GPT-3-5.v2"
```

The `LLMWrapper` component implements spaCy's `Pipe` interface, supporting standard pipeline operations including serialization, scoring, and error handling. Task outputs integrate directly with spaCy's `Doc` object attributes (`Doc.ents`, `Doc.cats`, `Doc.spans`, etc.).

*Sources: [spacy_llm/pipeline/llm.py:47-58](), [README.md:99-134](), [spacy_llm/tests/pipeline/test_llm.py:49-52]()*

## Configuration System

The system leverages spaCy's `confection`-based configuration system, enabling declarative pipeline definition and component composition. The registry system supports automatic discovery of tasks and models through entry points, while maintaining backward compatibility and version management.

*Sources: [setup.cfg:28-42](), [spacy_llm/registry.py](), [spacy_llm/util.py]()*

---

