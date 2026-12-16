# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [migration_guide.md](migration_guide.md)
- [spacy_llm/tasks/sentiment/parser.py](spacy_llm/tasks/sentiment/parser.py)
- [usage_examples/README.md](usage_examples/README.md)
- [usage_examples/tests/test_readme_examples.py](usage_examples/tests/test_readme_examples.py)
- [usage_examples/tests/test_usage_examples.py](usage_examples/tests/test_usage_examples.py)
- [usage_examples/textcat_dolly/fewshot.cfg](usage_examples/textcat_dolly/fewshot.cfg)
- [usage_examples/textcat_dolly/zeroshot.cfg](usage_examples/textcat_dolly/zeroshot.cfg)

</details>



This document provides an introduction to using spacy-llm, covering installation, basic concepts, and common usage patterns. It focuses on getting you productive quickly with simple examples and fundamental workflows.

For advanced configuration options, see [Configuration System](#6). For detailed information about specific tasks, see [Tasks](#4). For model provider integrations, see [Models](#5).

## Overview

spacy-llm enables you to integrate Large Language Models (LLMs) directly into spaCy's NLP pipelines. The library provides a unified interface for various LLM providers (OpenAI, Anthropic, HuggingFace, etc.) and pre-built tasks for common NLP operations like named entity recognition, text classification, and sentiment analysis.

The core workflow involves:
1. Defining a **task** that specifies what you want the LLM to do
2. Configuring a **model** that defines which LLM to use
3. Adding the `llm` component to your spaCy pipeline
4. Processing text through the pipeline to get structured NLP results

Sources: [usage_examples/README.md:1-50](), [usage_examples/tests/test_readme_examples.py:14-40]()

## Core Architecture

```mermaid
graph TB
    subgraph "spaCy Integration"
        A[nlp] --> B["llm pipeline component"]
        B --> C["processed Doc objects"]
    end
    
    subgraph "spacy-llm Components"
        D["LLMWrapper"] --> E["Task"]
        D --> F["Model"]
        D --> G["Cache"]
        
        E --> H["generate_prompts()"]
        E --> I["parse_responses()"]
        
        F --> J["External LLM API"]
        F --> K["Local HuggingFace Model"]
        F --> L["LangChain Integration"]
    end
    
    subgraph "Configuration System"
        M["@llm_tasks registry"]
        N["@llm_models registry"]
        O["spaCy config (.cfg files)"]
    end
    
    B --> D
    M --> E
    N --> F
    O --> D
```

The `LLMWrapper` component orchestrates the interaction between tasks and models, while the registry system enables modular configuration of different combinations.

Sources: [usage_examples/README.md:14-30](), [spacy_llm/tasks/sentiment/parser.py:8-18]()

## Basic Usage Patterns

### Text Classification Example

The simplest way to get started is with text classification. Here's a complete configuration:

```ini
[nlp]
lang = "en"
pipeline = ["llm"]

[components]

[components.llm]
factory = "llm"

[components.llm.task]
@llm_tasks = "spacy.TextCat.v2"
labels = ["COMPLIMENT", "INSULT"]

[components.llm.model]
@llm_models = "spacy.GPT-3-5.v2"
```

This configuration creates a pipeline that classifies text into `COMPLIMENT` or `INSULT` categories using OpenAI's GPT-3.5 model.

Sources: [usage_examples/tests/test_readme_examples.py:16-32]()

### Python API Usage

You can also configure spacy-llm programmatically:

```python
import spacy

nlp = spacy.blank("en")
nlp.add_pipe(
    "llm",
    config={
        "task": {
            "@llm_tasks": "spacy.TextCat.v2",
            "labels": ["COMPLIMENT", "INSULT"]
        },
        "model": {
            "@llm_models": "spacy.GPT-3-5.v2"
        }
    }
)
nlp.initialize()
doc = nlp("You look gorgeous!")
print(doc.cats)  # {'COMPLIMENT': 0.9, 'INSULT': 0.1}
```

Sources: [usage_examples/tests/test_readme_examples.py:123-156]()

### Local Model Usage

For local models using HuggingFace:

```ini
[components.llm.model]
@llm_models = "spacy.Dolly.v1"
name = "dolly-v2-3b"
```

This uses the Dolly model running locally instead of making API calls.

Sources: [usage_examples/textcat_dolly/zeroshot.cfg:11-13](), [usage_examples/tests/test_readme_examples.py:44-64]()

## Configuration Workflow

```mermaid
sequenceDiagram
    participant User
    participant Config["spaCy Config System"]
    participant Registry["spacy-llm Registry"]
    participant Factory["Component Factory"]
    participant Pipeline["spaCy Pipeline"]
    
    User->>Config: "Load .cfg file"
    Config->>Registry: "Resolve @llm_tasks"
    Config->>Registry: "Resolve @llm_models"
    Registry->>Factory: "Create task instance"
    Registry->>Factory: "Create model instance"
    Factory->>Pipeline: "Create LLMWrapper component"
    Pipeline->>User: "Ready for processing"
```

The configuration system uses spaCy's registry to dynamically resolve task and model factories, enabling flexible composition of different components.

Sources: [usage_examples/README.md:32-34](), [usage_examples/tests/test_readme_examples.py:164-204]()

## Common Task Types

| Task Type | Registry Name | Output Location | Description |
|-----------|---------------|-----------------|-------------|
| Text Classification | `spacy.TextCat.v2` | `doc.cats` | Classify entire documents |
| Named Entity Recognition | `spacy.NER.v3` | `doc.ents` | Extract named entities |
| Sentiment Analysis | `spacy.Sentiment.v1` | `doc._.sentiment` | Determine sentiment scores |
| Relation Extraction | `spacy.REL.v1` | `doc._.rel` | Find relationships between entities |
| Span Categorization | `spacy.SpanCat.v1` | `doc.spans` | Categorize text spans |

Each task follows the same pattern of taking `Doc` objects as input and enriching them with structured NLP annotations.

Sources: [usage_examples/tests/test_usage_examples.py:18-36](), [usage_examples/tests/test_usage_examples.py:144-157]()

## Model Provider Options

### REST API Models
- **OpenAI**: `spacy.GPT-3-5.v2`, `spacy.GPT-4.v2`
- **Anthropic**: `spacy.Claude-1.v1`, `spacy.Claude-2.v1`
- **Cohere**: `spacy.Command.v1`
- **PaLM**: `spacy.PaLM.v1`

### Local Models
- **HuggingFace**: `spacy.Dolly.v1`, `spacy.Falcon.v1`, `spacy.Llama2.v1`
- **LangChain**: `langchain.OpenAI.v1`, `langchain.Anthropic.v1`

### Development/Testing
- **NoOp**: `spacy.NoOp.v1` for testing without actual LLM calls

Sources: [usage_examples/tests/test_readme_examples.py:164-177](), [usage_examples/textcat_dolly/fewshot.cfg:14-16]()

## Few-Shot Learning

Most tasks support few-shot learning through example configurations:

```ini
[components.llm.task]
@llm_tasks = "spacy.NER.v3"
labels = ["DISH", "INGREDIENT", "EQUIPMENT"]
description = "Entities are food dishes, ingredients, and cooking equipment"

[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "./examples.json"

[components.llm.task.label_definitions]
DISH = "Known food dishes, e.g. Lobster Ravioli, garlic bread"
INGREDIENT = "Individual parts of a food dish, including herbs and spices"
EQUIPMENT = "Any kind of cooking equipment, e.g. oven, cooking pot, grill"
```

The examples file contains training examples in JSON format that help the LLM understand the desired output format.

Sources: [usage_examples/tests/test_readme_examples.py:76-120](), [migration_guide.md:40-46]()

## Pipeline Processing Flow

```mermaid
graph LR
    A["Input Text"] --> B["spaCy nlp()"]
    B --> C["LLMWrapper.process()"]
    C --> D["Task.generate_prompts()"]
    D --> E["Model.execute()"]
    E --> F["LLM API/Local Model"]
    F --> G["Task.parse_responses()"]
    G --> H["Updated Doc Objects"]
    H --> I["Output with NLP Annotations"]
    
    J["Cache System"] -.-> C
    C -.-> J
```

The processing flow shows how text moves through the pipeline, with caching optimization to avoid redundant LLM calls for identical inputs.

Sources: [usage_examples/README.md:127-133](), [spacy_llm/tasks/sentiment/parser.py:8-29]()

## Next Steps

Once you have basic usage working:

1. **Explore specific tasks**: See [Tasks](#4) for detailed documentation of available NLP tasks and their configuration options.

2. **Configure advanced features**: See [Advanced Features](#7) for caching, document sharding, and performance optimization.

3. **Integrate different models**: See [Models](#5) for comprehensive model provider documentation.

4. **Customize configuration**: See [Configuration System](#6) for advanced configuration patterns and custom component development.

5. **Build custom tasks**: Follow the patterns in [usage_examples/README.md:36-98]() to implement custom NLP tasks for your specific use cases.

Sources: [usage_examples/README.md:1-175](), [usage_examples/tests/test_usage_examples.py:1-158]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_llm/pipeline/llm.py](spacy_llm/pipeline/llm.py)
- [spacy_llm/tasks/__init__.py](spacy_llm/tasks/__init__.py)
- [spacy_llm/tests/pipeline/test_llm.py](spacy_llm/tests/pipeline/test_llm.py)
- [spacy_llm/tests/sharding/test_sharding.py](spacy_llm/tests/sharding/test_sharding.py)
- [spacy_llm/tests/tasks/test_raw.py](spacy_llm/tests/tasks/test_raw.py)
- [spacy_llm/tests/tasks/test_translation.py](spacy_llm/tests/tasks/test_translation.py)

</details>



This page covers the fundamental architectural components that make up spacy-llm's integration with spaCy pipelines. These core components work together to enable LLM-powered NLP tasks within the spaCy framework.

For information about specific tasks and their implementations, see [Tasks](#4). For details about model provider integrations, see [Models](#5). For configuration patterns, see [Configuration System](#6).

## System Architecture Overview

The spacy-llm system consists of four primary components that work together to provide LLM capabilities within spaCy pipelines:

```mermaid
graph TB
    subgraph "spaCy Integration Layer"
        A["`LLMWrapper`"]
        B["`make_llm` Factory"]
        C["`@Language.factory('llm')`"]
    end
    
    subgraph "Core Components"
        D["`LLMTask` Protocol"]
        E["`PromptExecutorType` Protocol"] 
        F["`Cache` System"]
        G["`Registry` System"]
    end
    
    subgraph "Implementation Layer"
        H["`BuiltinTask` Classes"]
        I["`Model` Implementations"]
        J["`BatchCache`"]
        K["`@llm_tasks` Registry"]
        L["`@llm_models` Registry"]
    end
    
    C --> B
    B --> A
    A --> D
    A --> E
    A --> F
    A --> G
    
    D --> H
    E --> I
    F --> J
    G --> K
    G --> L
    
    H --> K
    I --> L
```

**Core Component Architecture**

This diagram shows how the four core components integrate with spaCy's pipeline system and provide the foundation for LLM-powered NLP tasks.

Sources: [spacy_llm/pipeline/llm.py:47-96](), [spacy_llm/tasks/__init__.py:30-42]()

## LLMWrapper Pipeline Component

The `LLMWrapper` class serves as the primary pipeline component that integrates LLM functionality into spaCy pipelines. It acts as an orchestrator between tasks, models, and caching systems.

### Component Structure

```mermaid
graph TD
    subgraph "LLMWrapper"
        A["`_task: LLMTask`"]
        B["`_model: PromptExecutorType`"]
        C["`_cache: Cache`"]
        D["`_save_io: bool`"]
    end
    
    subgraph "Core Methods"
        E["`__call__(doc)`"]
        F["`pipe(stream)`"]
        G["`_process_docs(docs)`"]
    end
    
    subgraph "Supporting Methods"
        H["`labels` Property"]
        I["`add_label()`"]
        J["`score()`"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> G
    F --> G
    
    A --> H
    A --> I
    A --> J
```

**LLMWrapper Internal Structure**

Sources: [spacy_llm/pipeline/llm.py:98-136]()

### Document Processing Flow

The `LLMWrapper` implements a sophisticated document processing pipeline that handles caching, sharding, and response parsing:

```mermaid
sequenceDiagram
    participant Doc
    participant LLMWrapper
    participant Cache
    participant Task
    participant Model
    
    Doc->>LLMWrapper: "__call__(doc)"
    LLMWrapper->>Cache: "check cache"
    
    alt "Document cached"
        Cache-->>LLMWrapper: "return cached doc"
    else "Document not cached"
        LLMWrapper->>Task: "generate_prompts(docs)"
        Task-->>LLMWrapper: "prompts"
        
        LLMWrapper->>Model: "execute prompts"
        Model-->>LLMWrapper: "responses"
        
        LLMWrapper->>Task: "parse_responses(docs, responses)"
        Task-->>LLMWrapper: "updated docs"
        
        LLMWrapper->>Cache: "store result"
    end
    
    LLMWrapper-->>Doc: "processed doc"
```

**Document Processing Sequence**

The processing flow includes automatic sharding for documents that exceed model context limits, type validation between tasks and models, and preservation of custom document data.

Sources: [spacy_llm/pipeline/llm.py:209-319]()

## Task System Architecture

Tasks define how to interact with LLMs for specific NLP objectives. They implement prompt generation and response parsing logic for different types of language understanding tasks.

### Task Protocol Hierarchy

```mermaid
graph TD
    subgraph "Protocol Layer"
        A["`LLMTask` Protocol"]
        B["`LabeledTask` Protocol"]
        C["`ScorableTask` Protocol"]
        D["`ShardingLLMTask` Protocol"]
    end
    
    subgraph "Base Classes"
        E["`BuiltinTask`"]
        F["`BuiltinTaskWithLabels`"]
    end
    
    subgraph "Concrete Tasks"
        G["`NERTask`"]
        H["`TextCatTask`"]
        I["`SentimentTask`"]
        J["`SpanCatTask`"]
        K["`RELTask`"]
        L["`RawTask`"]
    end
    
    A --> E
    B --> F
    C --> E
    D --> E
    
    E --> F
    F --> G
    F --> H
    E --> I
    F --> J
    F --> K
    E --> L
```

**Task Class Hierarchy**

Sources: [spacy_llm/tasks/__init__.py:5-16](), [spacy_llm/tasks/builtin_task.py]()

### Task Interface

All tasks implement the core `LLMTask` protocol which defines two essential methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `generate_prompts` | `(docs: Iterable[Doc]) -> Iterable[Any]` | Convert spaCy docs to LLM prompts |
| `parse_responses` | `(docs: Iterable[Doc], responses: Iterable[Any]) -> Iterable[Doc]` | Parse LLM responses back into spaCy annotations |

Tasks that support document sharding implement an extended signature for `generate_prompts` that accepts a `context_length` parameter for splitting long documents.

Sources: [spacy_llm/ty.py]()

## Model System Architecture

The model system provides a unified interface for different LLM providers while maintaining type safety and consistency validation.

### Model Provider Integration

```mermaid
graph TD
    subgraph "Protocol Layer"
        A["`PromptExecutorType`"]
        B["`ModelWithContextLength`"]
    end
    
    subgraph "REST API Models"
        C["`OpenAI Models`"]
        D["`Anthropic Models`"]
        E["`Cohere Models`"]
        F["`PaLM Models`"]
        G["`Azure OpenAI`"]
    end
    
    subgraph "Local Models"
        H["`HuggingFace Models`"]
        I["`LangChain Models`"]
    end
    
    subgraph "Utility Models"
        J["`NoOp Models`"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
```

**Model Provider Architecture**

All models implement the `PromptExecutorType` protocol, which accepts an iterable of prompts and returns an iterable of responses. Models that support sharding also implement `ModelWithContextLength` to provide context limit information.

Sources: [spacy_llm/ty.py](), [README.md:20-33]()

## Registry System

The registry system enables modular composition of tasks and models through spaCy's configuration system. Components are registered using decorators and can be referenced in configuration files.

### Registry Structure

```mermaid
graph TD
    subgraph "Registry Decorators"
        A["`@llm_tasks`"]
        B["`@llm_models`"]
        C["`@llm_misc`"]
        D["`@spacy_factories`"]
    end
    
    subgraph "Task Registration"
        E["`spacy.NER.v3`"]
        F["`spacy.TextCat.v3`"]
        G["`spacy.Sentiment.v1`"]
        H["`spacy.Raw.v1`"]
    end
    
    subgraph "Model Registration"
        I["`spacy.GPT-3-5.v2`"]
        J["`spacy.Claude-2.v1`"]
        K["`spacy.Llama2.v1`"]
    end
    
    subgraph "Factory Registration"
        L["`llm_ner`"]
        M["`llm_textcat`"]
        N["`llm_sentiment`"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    B --> J
    B --> K
    
    D --> L
    D --> M
    D --> N
```

**Registry System Organization**

The system automatically creates `llm_TASK` factory functions for each registered task, allowing users to quickly create pipelines with sensible defaults.

Sources: [spacy_llm/tasks/__init__.py:30-42](), [spacy_llm/registry/__init__.py]()

### Factory Function Generation

For each task in `_LATEST_TASKS`, the system automatically registers a corresponding factory function:

```python
# Generated factory pattern
@Language.factory(
    name="llm_ner",  # from task_handle.split('.')[1].lower()
    default_config={
        "task": {"@llm_tasks": "spacy.NER.v3"},
        "model": DEFAULT_MODEL_CONFIG,
        "cache": DEFAULT_CACHE_CONFIG,
        "save_io": DEFAULT_SAVE_IO,
        "validate_types": DEFAULT_VALIDATE_TYPES,
    },
    func=make_llm,
)
```

This pattern allows users to add pre-configured components directly: `nlp.add_pipe("llm_ner")`.

Sources: [spacy_llm/tasks/__init__.py:30-42]()

## Component Integration Flow

The following diagram shows how the core components work together during pipeline execution:

```mermaid
graph TB
    subgraph "Configuration Phase"
        A["`Config` File"]
        B["`@llm_tasks` Registry"]
        C["`@llm_models` Registry"]
        D["`make_llm` Factory"]
    end
    
    subgraph "Initialization Phase"
        E["`LLMWrapper` Instance"]
        F["`Task` Instance"]
        G["`Model` Instance"]
        H["`Cache` Instance"]
    end
    
    subgraph "Execution Phase"
        I["`generate_prompts()`"]
        J["`model(prompts)`"]
        K["`parse_responses()`"]
        L["`cache.add()`"]
    end
    
    A --> B
    A --> C
    A --> D
    
    D --> E
    B --> F
    C --> G
    E --> H
    
    E --> F
    E --> G
    E --> H
    
    F --> I
    G --> J
    F --> K
    H --> L
    
    I --> J
    J --> K
    K --> L
```

**Component Integration and Execution Flow**

This flow demonstrates how configuration drives component instantiation and how components collaborate during document processing.

Sources: [spacy_llm/pipeline/llm.py:59-96](), [spacy_llm/pipeline/llm.py:209-319]()

## Type Safety and Validation

The system includes comprehensive type validation to ensure compatibility between tasks and models:

```mermaid
graph TD
    subgraph "Type Validation System"
        A["`validate_type_consistency()`"]
        B["`Task Prompt Types`"]
        C["`Model Input Types`"]
        D["`Model Output Types`"]
        E["`Task Response Types`"]
    end
    
    subgraph "Validation Checks"
        F["Task → Model Compatibility"]
        G["Model → Task Compatibility"]
        H["Sharding Support"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> F
    D --> G
    E --> G
    
    A --> H
```

**Type Validation Architecture**

The validation system checks that the types returned by `task.generate_prompts()` match the types expected by the model, and that the types returned by the model match those expected by `task.parse_responses()`.

Sources: [spacy_llm/pipeline/llm.py:85-86](), [spacy_llm/ty.py]()

---

# Page: LLMWrapper Pipeline Component

# LLMWrapper Pipeline Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy_llm/pipeline/llm.py](spacy_llm/pipeline/llm.py)
- [spacy_llm/tests/pipeline/test_llm.py](spacy_llm/tests/pipeline/test_llm.py)

</details>



## Purpose and Scope

The `LLMWrapper` is the core pipeline component that integrates Large Language Models into spaCy's processing pipeline. It serves as the orchestration layer that coordinates between LLM tasks, models, caching, and spaCy's document processing system. This component handles the complete lifecycle of LLM-powered NLP processing, from prompt generation through response parsing and document annotation.

For information about the tasks that `LLMWrapper` coordinates with, see [Task System](#3.2). For details about the models it interfaces with, see [Model System](#3.3). For caching behavior, see [Caching System](#7.1).

## Architecture Overview

The `LLMWrapper` integrates into spaCy as a standard pipeline component through the factory system:

```mermaid
graph TB
    subgraph "spaCy Framework"
        Lang["Language Pipeline"]
        Factory["@Language.factory('llm')"]
        Pipe["Pipe Base Class"]
    end
    
    subgraph "LLMWrapper Component"
        MakeLLM["make_llm() Factory Function"]
        LLMWrapper["LLMWrapper Class"]
        
        MakeLLM --> LLMWrapper
    end
    
    subgraph "Core Dependencies"
        Task["LLMTask Instance"]
        Model["PromptExecutorType Instance"]
        Cache["Cache Instance"]
        Vocab["Vocab Instance"]
    end
    
    subgraph "Processing Methods"
        ProcessDocs["_process_docs()"]
        Call["__call__()"]
        PipeMethod["pipe()"]
    end
    
    Lang -->|"add_pipe('llm')"| Factory
    Factory --> MakeLLM
    LLMWrapper -.->|"extends"| Pipe
    
    MakeLLM --> Task
    MakeLLM --> Model
    MakeLLM --> Cache
    MakeLLM --> Vocab
    
    LLMWrapper --> ProcessDocs
    LLMWrapper --> Call
    LLMWrapper --> PipeMethod
```

**Sources:** [spacy_llm/pipeline/llm.py:47-96]()

## Factory Function and Configuration

The `make_llm` factory function creates `LLMWrapper` instances with specific configuration:

| Configuration Key | Type | Purpose |
|-------------------|------|---------|
| `task` | `LLMTask` | Generates prompts and parses responses |
| `model` | `PromptExecutorType` | Executes prompts against LLM APIs |
| `cache` | `Cache` | Caches responses to avoid redundant API calls |
| `save_io` | `bool` | Whether to save prompts/responses in `Doc.user_data` |
| `validate_types` | `bool` | Whether to validate task/model type consistency |

The factory includes default configurations for common scenarios:

```mermaid
graph LR
    subgraph "Default Configurations"
        ModelDefault["DEFAULT_MODEL_CONFIG"]
        CacheDefault["DEFAULT_CACHE_CONFIG"]
        SaveIODefault["DEFAULT_SAVE_IO = False"]
        ValidateDefault["DEFAULT_VALIDATE_TYPES = True"]
    end
    
    subgraph "Factory Function"
        MakeLLM["make_llm()"]
        TypeValidation["validate_type_consistency()"]
        LLMWrapperInit["LLMWrapper.__init__()"]
    end
    
    ModelDefault --> MakeLLM
    CacheDefault --> MakeLLM
    SaveIODefault --> MakeLLM
    ValidateDefault --> MakeLLM
    
    MakeLLM --> TypeValidation
    MakeLLM --> LLMWrapperInit
```

**Sources:** [spacy_llm/pipeline/llm.py:26-38](), [spacy_llm/pipeline/llm.py:59-96]()

## LLMWrapper Class Structure

The `LLMWrapper` class extends spaCy's `Pipe` interface and manages several key responsibilities:

```mermaid
classDiagram
    class Pipe {
        <<interface>>
        +__call__(doc: Doc) Doc
        +pipe(stream: Iterable[Doc]) Iterator[Doc]
        +score(examples: Iterable[Example]) Dict
    }
    
    class LLMWrapper {
        -_name: str
        -_task: LLMTask
        -_model: PromptExecutorType
        -_cache: Cache
        -_save_io: bool
        
        +__init__(name, vocab, task, model, cache, save_io)
        +__call__(doc: Doc) Doc
        +pipe(stream, batch_size) Iterator[Doc]
        +score(examples) Dict
        +_process_docs(docs: List[Doc]) List[Doc]
        +_check_sharding()
        +labels: Tuple[str, ...]
        +add_label(label: str) int
        +clear()
        +task: LLMTask
        +to_bytes() bytes
        +from_bytes(bytes_data) LLMWrapper
        +to_disk(path: Path)
        +from_disk(path: Path) LLMWrapper
    }
    
    class Initializable {
        <<interface>>
        +initialize()
    }
    
    class LabeledTask {
        <<interface>>
        +labels: Tuple[str, ...]
        +add_label(label: str) int
        +clear()
    }
    
    class ScorableTask {
        <<interface>>
        +scorer(examples) Dict
    }
    
    Pipe <|-- LLMWrapper
    LLMWrapper --> LabeledTask : "delegates to _task if isinstance"
    LLMWrapper --> ScorableTask : "delegates to _task if isinstance"
    LLMWrapper --> Initializable : "delegates to _task if isinstance"
```

**Sources:** [spacy_llm/pipeline/llm.py:98-199]()

## Document Processing Flow

The core processing logic in `_process_docs` handles batches of documents through caching, prompt generation, model execution, and response parsing:

```mermaid
sequenceDiagram
    participant Client
    participant LLMWrapper
    participant Cache
    participant Task as "LLMTask"
    participant Model as "PromptExecutorType"
    
    Client->>LLMWrapper: "_process_docs(docs: List[Doc])"
    
    LLMWrapper->>Cache: "Check cache for each doc"
    Cache-->>LLMWrapper: "is_cached: List[bool]"
    
    LLMWrapper->>LLMWrapper: "Filter non-cached docs"
    
    alt "Has non-cached docs"
        LLMWrapper->>Task: "generate_prompts(noncached_doc_batch)"
        Task-->>LLMWrapper: "prompts iterator"
        
        alt "Task supports sharding"
            Note over LLMWrapper: "Pass context_length to task"
        end
        
        LLMWrapper->>Model: "Execute prompts (nested structure)"
        Model-->>LLMWrapper: "responses iterator"
        
        LLMWrapper->>Task: "parse_responses(docs, responses)"
        Task-->>LLMWrapper: "modified docs"
        
        LLMWrapper->>Cache: "add(doc) for each processed doc"
    end
    
    LLMWrapper->>LLMWrapper: "Merge cached and processed docs"
    
    alt "save_io == True"
        LLMWrapper->>LLMWrapper: "Save prompts/responses to doc.user_data"
    end
    
    LLMWrapper-->>Client: "final_docs: List[Doc]"
```

**Sources:** [spacy_llm/pipeline/llm.py:209-319]()

## Key Features

### Caching Integration

The `LLMWrapper` integrates with the caching system to avoid redundant LLM API calls:

```mermaid
graph TD
    subgraph "Cache Workflow"
        CheckCache["doc in self._cache"]
        UseCache["Use cached doc"]
        ProcessNew["Process through LLM"]
        AddCache["self._cache.add(doc)"]
    end
    
    ProcessDocs["_process_docs()"] --> CheckCache
    CheckCache -->|"True"| UseCache
    CheckCache -->|"False"| ProcessNew
    ProcessNew --> AddCache
    UseCache --> MergeDocs["Merge cached and new docs"]
    AddCache --> MergeDocs
```

**Sources:** [spacy_llm/pipeline/llm.py:217-224](), [spacy_llm/pipeline/llm.py:276-281](), [spacy_llm/pipeline/llm.py:316]()

### Sharding Support

The component automatically detects when tasks support sharding and validates model context length compatibility:

```mermaid
graph LR
    subgraph "Sharding Detection"
        CheckSharding["supports_sharding(self._task)"]
        CheckContextLength["isinstance(self._model, ModelWithContextLength)"]
        Warning["warnings.warn() if context_length is None"]
    end
    
    CheckSharding --> CheckContextLength
    CheckContextLength --> Warning
```

**Sources:** [spacy_llm/pipeline/llm.py:138-148]()

### Type Validation

The factory function validates consistency between task and model type signatures:

```mermaid
graph TD
    ValidateTypes{"validate_types == True"}
    TypeCheck["validate_type_consistency(task, model)"]
    CreateWrapper["LLMWrapper(...)"]
    
    ValidateTypes -->|"True"| TypeCheck
    ValidateTypes -->|"False"| CreateWrapper
    TypeCheck --> CreateWrapper
```

**Sources:** [spacy_llm/pipeline/llm.py:85-86]()

### Serialization

The `LLMWrapper` supports spaCy's serialization protocol for both disk and byte storage:

| Method | Purpose |
|--------|---------|
| `to_bytes()` | Serialize to byte string |
| `from_bytes()` | Deserialize from byte string |
| `to_disk()` | Serialize to disk path |
| `from_disk()` | Deserialize from disk path |

All methods delegate to the underlying task and model if they implement the `Serializable` protocol.

**Sources:** [spacy_llm/pipeline/llm.py:321-399]()

## Integration Points

### Task Interface

The `LLMWrapper` delegates several operations to the configured task:

```mermaid
graph LR
    subgraph "Task Delegation"
        Labels["labels property"]
        AddLabel["add_label() method"]
        Clear["clear() method"]
        Initialize["initialize() method"]
        Score["score() method"]
    end
    
    subgraph "Conditional Checks"
        LabeledTaskCheck["isinstance(self._task, LabeledTask)"]
        ScorableCheck["isinstance(self._task, ScorableTask)"]
        InitializableCheck["isinstance(self._task, Initializable)"]
    end
    
    Labels --> LabeledTaskCheck
    AddLabel --> LabeledTaskCheck
    Clear --> LabeledTaskCheck
    Score --> ScorableCheck
    Initialize --> InitializableCheck
```

**Sources:** [spacy_llm/pipeline/llm.py:150-166](), [spacy_llm/pipeline/llm.py:181-193](), [spacy_llm/pipeline/llm.py:133-134]()

### Logging Integration

The component includes comprehensive debug logging through the `spacy_llm` logger:

```mermaid
graph TD
    LoggerSetup["logger = logging.getLogger('spacy_llm')"]
    NullHandler["logger.addHandler(logging.NullHandler())"]
    DebugPrompt["logger.debug('Generated prompt for doc: %s', ...)"]
    DebugResponse["logger.debug('LLM response for doc: %s', ...)"]
    
    LoggerSetup --> NullHandler
    LoggerSetup --> DebugPrompt
    LoggerSetup --> DebugResponse
```

**Sources:** [spacy_llm/pipeline/llm.py:23-24](), [spacy_llm/pipeline/llm.py:256-261]()

---

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/builtin_task.py](spacy_llm/tasks/builtin_task.py)
- [spacy_llm/tasks/rel/task.py](spacy_llm/tasks/rel/task.py)
- [spacy_llm/tasks/span/parser.py](spacy_llm/tasks/span/parser.py)
- [spacy_llm/tasks/span/task.py](spacy_llm/tasks/span/task.py)
- [spacy_llm/tasks/spancat/registry.py](spacy_llm/tasks/spancat/registry.py)
- [spacy_llm/tasks/summarization/task.py](spacy_llm/tasks/summarization/task.py)
- [spacy_llm/tasks/textcat/task.py](spacy_llm/tasks/textcat/task.py)
- [spacy_llm/tasks/util/__init__.py](spacy_llm/tasks/util/__init__.py)

</details>



The Task System defines how spacy-llm transforms natural language processing problems into LLM prompts and processes their responses. Tasks encapsulate the prompt generation logic, response parsing logic, and domain-specific configuration for different NLP capabilities like named entity recognition, text classification, and summarization. For information about the LLMWrapper component that orchestrates tasks, see [LLMWrapper Pipeline Component](#3.1). For details about specific task implementations, see [Tasks](#4).

## Task Architecture

The task system is built around a hierarchical class structure that provides common functionality while allowing specialization for different NLP tasks.

```mermaid
graph TB
    subgraph "Base Classes"
        BuiltinTask["BuiltinTask<br/>(abc.ABC)"]
        BuiltinTaskWithLabels["BuiltinTaskWithLabels<br/>(BuiltinTask)"]
        SpanTask["SpanTask<br/>(BuiltinTaskWithLabels)"]
    end
    
    subgraph "Concrete Task Implementations"
        RELTask["RELTask<br/>(BuiltinTaskWithLabels)"]
        TextCatTask["TextCatTask<br/>(BuiltinTaskWithLabels)"]
        SummarizationTask["SummarizationTask<br/>(BuiltinTask)"]
        NERTask["NERTask<br/>(SpanTask)"]
        SpanCatTask["SpanCatTask<br/>(SpanTask)"]
    end
    
    subgraph "Core Protocols"
        ShardingLLMTask["ShardingLLMTask<br/>(Protocol)"]
        TaskResponseParser["TaskResponseParser<br/>(Protocol)"]
        FewshotExample["FewshotExample<br/>(Protocol)"]
    end
    
    BuiltinTask --> BuiltinTaskWithLabels
    BuiltinTaskWithLabels --> SpanTask
    BuiltinTaskWithLabels --> RELTask
    BuiltinTaskWithLabels --> TextCatTask
    BuiltinTask --> SummarizationTask
    SpanTask --> NERTask
    SpanTask --> SpanCatTask
    
    BuiltinTask -.-> ShardingLLMTask
    BuiltinTask --> TaskResponseParser
    BuiltinTask --> FewshotExample
```

**Task Class Hierarchy**

The `BuiltinTask` class [spacy_llm/tasks/builtin_task.py:18-286]() provides core functionality including:

- Jinja2 template rendering for prompts [spacy_llm/tasks/builtin_task.py:68-84]()
- Document sharding for long texts [spacy_llm/tasks/builtin_task.py:86-98]()
- Few-shot example integration [spacy_llm/tasks/builtin_task.py:144-149]()
- Serialization support [spacy_llm/tasks/builtin_task.py:175-255]()

The `BuiltinTaskWithLabels` class [spacy_llm/tasks/builtin_task.py:288-417]() extends this with label management:

- Label normalization and validation [spacy_llm/tasks/builtin_task.py:327-331]()
- Automatic label discovery from examples [spacy_llm/tasks/builtin_task.py:361-375]()
- Label definitions for prompt enhancement [spacy_llm/tasks/builtin_task.py:394-399]()

Sources: [spacy_llm/tasks/builtin_task.py:1-417](), [spacy_llm/tasks/span/task.py:23-153](), [spacy_llm/tasks/rel/task.py:16-187]()

## Prompt Generation Process

Tasks transform spaCy `Doc` objects into LLM prompts through a multi-stage process that handles templating, sharding, and context injection.

```mermaid
sequenceDiagram
    participant LLMWrapper as "LLMWrapper"
    participant Task as "BuiltinTask"
    participant Jinja as "Jinja2 Environment"
    participant ShardMapper as "ShardMapper"
    
    LLMWrapper->>Task: "generate_prompts(docs, context_length)"
    Task->>Task: "_preprocess_docs_for_prompt(docs)"
    
    loop "For each document"
        Task->>ShardMapper: "shard_mapper(doc, context_length, render_template)"
        ShardMapper-->>Task: "doc_shards[]"
        
        loop "For each shard"
            Task->>Task: "_get_prompt_data(shard, i_shard, i_doc, n_shards)"
            Task->>Jinja: "template.render(text=shard.text, **prompt_data)"
            Jinja-->>Task: "rendered_prompt"
        end
    end
    
    Task-->>LLMWrapper: "[(prompts[], shards[]), ...]"
```

**Prompt Template Rendering**

The prompt generation process [spacy_llm/tasks/builtin_task.py:57-98]() involves:

1. **Document Preprocessing**: Tasks can modify documents before prompt generation via `_preprocess_docs_for_prompt()` [spacy_llm/tasks/builtin_task.py:112-117]()

2. **Template Data Injection**: The `_get_prompt_data()` method [spacy_llm/tasks/builtin_task.py:99-110]() provides task-specific variables for template rendering

3. **Jinja2 Rendering**: Templates are rendered using a sandboxed Jinja2 environment [spacy_llm/tasks/builtin_task.py:68-84]() with access to:
   - `text`: The document text
   - `prompt_examples`: Few-shot examples
   - Task-specific data from `_get_prompt_data()`

4. **Document Sharding**: Long documents are automatically split to fit within model context limits [spacy_llm/tasks/builtin_task.py:86-98]()

Sources: [spacy_llm/tasks/builtin_task.py:57-117](), [spacy_llm/tasks/rel/task.py:62-73](), [spacy_llm/tasks/textcat/task.py:92-100]()

## Response Parsing Process

Tasks convert LLM text responses back into structured spaCy annotations through customizable parsing logic.

```mermaid
graph TD
    subgraph "Response Processing Pipeline"
        A["LLM Responses<br/>(Iterable[Iterable[str]])"]
        B["Doc Shards<br/>(Iterable[Iterable[Doc]])"]
        
        A --> C["TaskResponseParser"]
        B --> C
        
        C --> D["Parsed Annotations<br/>(entities, labels, etc.)"]
        D --> E["assign_to_shards()"]
        E --> F["ShardReducer"]
        F --> G["Final Doc with Annotations"]
    end
    
    subgraph "Task-Specific Parsers"
        H["parse_span_responses()"]
        I["parse_textcat_responses()"]
        J["parse_rel_responses()"]
    end
    
    C --> H
    C --> I
    C --> J
```

**Response Parser Implementation**

Each task implements the `parse_responses()` method [spacy_llm/tasks/builtin_task.py:119-128]() which:

1. **Tees Response Iterables**: Creates multiple iterators from the response data [spacy_llm/tasks/builtin_task.py:276-285]()

2. **Delegates to Parser Function**: Calls the task's `TaskResponseParser` function to extract structured data [spacy_llm/tasks/rel/task.py:143-144]()

3. **Assigns to Documents**: Updates spaCy `Doc` objects with parsed annotations [spacy_llm/tasks/textcat/task.py:111-113]()

4. **Reduces Shards**: Merges document shards back into complete documents [spacy_llm/tasks/rel/task.py:150]()

**Example: REL Task Response Parsing**

The relation extraction task demonstrates the pattern [spacy_llm/tasks/rel/task.py:138-151]():

```python
def parse_responses(self, shards: Iterable[Iterable[Doc]], responses: Iterable[Iterable[str]]) -> Iterable[Doc]:
    self._check_extension(self._field)  # Ensure Doc._.rel exists
    shards_teed = self._tee_2d_iterable(shards, 2)
    for shards_for_doc, rel_items_for_doc in zip(shards_teed[0], self._parse_responses(self, shards_teed[1], responses)):
        for shard, rel_items in zip(shards_for_doc, rel_items_for_doc):
            shard._.rel = rel_items  # Assign relations to shard
        yield self._shard_reducer(self, shards_for_doc)  # Merge shards
```

Sources: [spacy_llm/tasks/builtin_task.py:119-128](), [spacy_llm/tasks/rel/task.py:138-151](), [spacy_llm/tasks/span/parser.py:37-71]()

## Task Registration System

Tasks are registered using spaCy's registry system, enabling declarative configuration and dynamic loading.

```mermaid
graph LR
    subgraph "Registry Decorators"
        A["@registry.llm_tasks()"]
        B["@registry.llm_misc()"]
    end
    
    subgraph "Factory Functions"
        C["make_spancat_task()"]
        D["make_textcat_task()"]
        E["make_shard_reducer()"]
    end
    
    subgraph "Task Configuration"
        F["spacy.SpanCat.v3"]
        G["spacy.TextCat.v2"]
        H["spacy.SpanCatShardReducer.v1"]
    end
    
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
```

**Task Factory Pattern**

Task registration follows a factory pattern [spacy_llm/tasks/spancat/registry.py:23-77]():

```python
@registry.llm_tasks("spacy.SpanCat.v1")
def make_spancat_task(
    parse_responses: Optional[TaskResponseParser[SpanCatTask]] = None,
    prompt_example_type: Optional[Type[FewshotExample]] = None,
    labels: str = "",
    # ... other parameters
):
    return SpanCatTask(...)
```

**Registry Components**

The registration system includes:

- **Task Factories**: Functions decorated with `@registry.llm_tasks()` [spacy_llm/tasks/spancat/registry.py:23]()
- **Utility Functions**: Helpers registered under `@registry.llm_misc()` [spacy_llm/tasks/spancat/registry.py:18]()
- **Versioned Names**: Registry keys like `"spacy.SpanCat.v3"` enable evolution [spacy_llm/tasks/spancat/registry.py:144]()

Sources: [spacy_llm/tasks/spancat/registry.py:18-210]()

## Built-in Task Features

### Few-shot Learning Support

Tasks support few-shot learning through example integration [spacy_llm/tasks/builtin_task.py:144-149]():

- **Example Generation**: Automatic conversion from spaCy `Example` objects
- **Template Integration**: Examples are injected into prompts as `prompt_examples`
- **Type Safety**: Examples use task-specific `FewshotExample` types

### Label Management

Label-aware tasks provide comprehensive label handling [spacy_llm/tasks/builtin_task.py:356-375]():

- **Auto-discovery**: Labels extracted from training examples
- **Normalization**: Consistent label formatting via normalizer functions
- **Definitions**: Optional label descriptions for prompt clarity

### Document Sharding

Long documents are automatically split to respect model context limits:

- **Shard Mapping**: `ShardMapper` functions split documents intelligently
- **Shard Reduction**: `ShardReducer` functions merge results back together
- **Context Awareness**: Sharding considers actual prompt lengths, not just document lengths

### Serialization Support

All built-in tasks support full serialization [spacy_llm/tasks/builtin_task.py:175-255]():

- **Configuration**: Task settings via `get_cfg()` and `set_cfg()`
- **Examples**: Few-shot examples preserved across save/load cycles
- **Disk and Memory**: Support for both `to_disk()`/`from_disk()` and `to_bytes()`/`from_bytes()`

Sources: [spacy_llm/tasks/builtin_task.py:130-174](), [spacy_llm/tasks/builtin_task.py:333-417](), [spacy_llm/tasks/builtin_task.py:175-255]()

## Task Types Overview

| Task Type | Base Class | Output Location | Purpose |
|-----------|------------|-----------------|---------|
| **NER** | `SpanTask` | `Doc.ents` | Named entity recognition |
| **TextCat** | `BuiltinTaskWithLabels` | `Doc.cats` | Text classification |
| **SpanCat** | `SpanTask` | `Doc.spans[key]` | Span categorization |
| **REL** | `BuiltinTaskWithLabels` | `Doc._.rel` | Relation extraction |
| **Summarization** | `BuiltinTask` | `Doc._.summary` | Text summarization |
| **Sentiment** | `BuiltinTask` | `Doc._.sentiment` | Sentiment analysis |
| **Translation** | `BuiltinTask` | `Doc._.translation` | Language translation |

Each task type specializes the base functionality for its specific NLP domain while maintaining consistent interfaces for prompt generation, response parsing, and configuration.

Sources: [spacy_llm/tasks/textcat/task.py:18-174](), [spacy_llm/tasks/rel/task.py:16-187](), [spacy_llm/tasks/summarization/task.py:16-125](), [spacy_llm/tasks/span/task.py:23-153]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)
- [spacy_llm/compat.py](spacy_llm/compat.py)
- [spacy_llm/models/langchain/model.py](spacy_llm/models/langchain/model.py)
- [spacy_llm/models/rest/anthropic/model.py](spacy_llm/models/rest/anthropic/model.py)
- [spacy_llm/models/rest/azure/model.py](spacy_llm/models/rest/azure/model.py)
- [spacy_llm/models/rest/base.py](spacy_llm/models/rest/base.py)
- [spacy_llm/models/rest/cohere/model.py](spacy_llm/models/rest/cohere/model.py)
- [spacy_llm/models/rest/noop/model.py](spacy_llm/models/rest/noop/model.py)
- [spacy_llm/models/rest/openai/model.py](spacy_llm/models/rest/openai/model.py)
- [spacy_llm/models/rest/palm/__init__.py](spacy_llm/models/rest/palm/__init__.py)
- [spacy_llm/models/rest/palm/model.py](spacy_llm/models/rest/palm/model.py)
- [spacy_llm/tests/models/test_anthropic.py](spacy_llm/tests/models/test_anthropic.py)
- [spacy_llm/tests/models/test_langchain.py](spacy_llm/tests/models/test_langchain.py)

</details>



## Purpose and Scope

The Model System defines how spacy-llm integrates with various Large Language Model (LLM) providers through a unified interface. This system abstracts away the differences between cloud-based APIs (OpenAI, Anthropic, Cohere, etc.) and local model implementations (HuggingFace, LangChain) while providing consistent functionality for prompt execution, context length management, and error handling.

For information about how models are configured and registered, see [Registry System](#3.4). For details about specific model provider implementations, see [Models](#5).

## Model Architecture Overview

The Model System follows a layered architecture where all model implementations conform to common protocols, enabling interchangeable use across different LLM providers.

```mermaid
graph TB
    subgraph "Protocol Layer"
        A["PromptExecutorType Protocol"]
        B["ModelWithContextLength Protocol"]
    end
    
    subgraph "Base Classes"
        C["REST Base Class"]
        D["LangChain Class"]
    end
    
    subgraph "REST API Implementations"
        E["OpenAI"]
        F["Anthropic"] 
        G["Cohere"]
        H["PaLM"]
        I["AzureOpenAI"]
    end
    
    subgraph "Local Model Implementations"
        J["LangChain Models"]
        K["HuggingFace Models"]
    end
    
    subgraph "Testing Models"
        L["NoOpModel"]
    end
    
    subgraph "Registry Integration"
        M["@llm_models Registry"]
        N["Model Factory Functions"]
    end
    
    A --> C
    A --> D
    A --> L
    B --> C
    B --> D
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> L
    
    D --> J
    
    E --> M
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N
```

**Sources:** [spacy_llm/models/rest/base.py:19-161](), [spacy_llm/models/langchain/model.py:14-185](), [spacy_llm/models/rest/noop/model.py:10-42]()

## Common Model Interface

All models in spacy-llm implement the `PromptExecutorType` protocol, which defines the essential interface for executing prompts and managing context lengths.

### Core Protocol Requirements

| Method/Property | Description | Return Type |
|-----------------|-------------|-------------|
| `__call__` | Execute prompts on the model | `Iterable[Iterable[str]]` |
| `context_length` | Maximum context length in tokens | `Optional[int]` |

### Model Execution Pattern

```mermaid
sequenceDiagram
    participant Task as "LLM Task"
    participant Model as "Model Instance"
    participant Provider as "External Provider"
    
    Task->>Model: "__call__(prompts)"
    Model->>Model: "validate_prompts()"
    Model->>Provider: "HTTP Request / Local Call"
    Provider-->>Model: "raw_response"
    Model->>Model: "parse_response()"
    Model-->>Task: "formatted_responses"
```

**Sources:** [spacy_llm/models/rest/base.py:70-76](), [spacy_llm/models/langchain/model.py:86-91]()

## REST API Models

The REST API models inherit from the `REST` base class, which provides common functionality for HTTP-based LLM providers.

### REST Base Class Architecture

```mermaid
classDiagram
    class REST {
        <<abstract>>
        +str _name
        +str _endpoint
        +Dict _config
        +bool _strict
        +int _max_tries
        +float _interval
        +float _max_request_time
        +Optional[int] _context_length
        +__call__(prompts) Iterable[Iterable[str]]
        +retry(call_method, url, **kwargs) Response
        +credentials()* Dict[str, str]
        +_verify_auth()*
        +_get_context_lengths()*
    }
    
    class OpenAI {
        +Endpoints _endpoint
        +credentials() Dict[str, str]
        +_verify_auth()
        +_get_context_lengths() Dict[str, int]
    }
    
    class Anthropic {
        +Endpoints COMPLETIONS
        +SystemPrompt HUMAN
        +SystemPrompt ASST
        +credentials() Dict[str, str]
        +_verify_auth()
        +_get_context_lengths() Dict[str, int]
    }
    
    class Cohere {
        +Endpoints COMPLETION
        +credentials() Dict[str, str]
        +_verify_auth()
        +_get_context_lengths() Dict[str, int]
    }
    
    REST <|-- OpenAI
    REST <|-- Anthropic
    REST <|-- Cohere
    REST <|-- PaLM
    REST <|-- AzureOpenAI
```

### Key REST Features

- **Retry Logic**: Exponential backoff for rate limiting and network errors
- **Authentication**: Environment variable-based API key management
- **Context Length**: Provider-specific token limits for prompt sharding
- **Error Handling**: Strict vs. non-strict modes for malformed responses

**Sources:** [spacy_llm/models/rest/base.py:19-161](), [spacy_llm/models/rest/openai/model.py:18-174](), [spacy_llm/models/rest/anthropic/model.py:26-141]()

## Local Model Providers

### LangChain Integration

The LangChain integration provides access to a wide range of local and cloud models through the LangChain ecosystem.

```mermaid
graph TB
    subgraph "LangChain Integration"
        A["LangChain Class"]
        B["_langchain_model: BaseLLM"]
        C["query: Callable"]
        D["_context_length: Optional[int]"]
    end
    
    subgraph "Model Initialization"
        E["get_type_to_cls_dict()"]
        F["_init_langchain_model()"]
        G["Model ID Arguments"]
    end
    
    subgraph "Supported Models"
        H["OpenAI"]
        I["AzureOpenAI"]
        J["HuggingFace"]
        K["Anthropic"]
        L["Cohere"]
        M["Any LangChain Model"]
    end
    
    subgraph "Registration"
        N["register_models()"]
        O["@llm_models Registry"]
        P["langchain.{ClassName}.v1"]
    end
    
    A --> B
    A --> C
    A --> D
    
    E --> F
    F --> G
    
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
    F --> M
    
    N --> O
    O --> P
```

### LangChain Model Registration

The system automatically registers all available LangChain models using the pattern `langchain.{ClassName}.v1`:

**Sources:** [spacy_llm/models/langchain/model.py:152-171](), [spacy_llm/models/langchain/model.py:76-84]()

## Model Registration System

Models are registered through the spacy-llm registry system, which allows for declarative configuration and dynamic model selection.

### Registration Patterns

| Provider | Registry Pattern | Example |
|----------|------------------|---------|
| OpenAI | `spacy.GPT-3-5.v1` | `@llm_models("spacy.GPT-3-5.v1")` |
| Anthropic | `spacy.Claude-2.v1` | `@llm_models("spacy.Claude-2.v1")` |
| LangChain | `langchain.{Class}.v1` | `@llm_models("langchain.OpenAI.v1")` |
| HuggingFace | `spacy.Falcon.v1` | `@llm_models("spacy.Falcon.v1")` |

### Dynamic Registration Example

```mermaid
flowchart TD
    A["LangChain.register_models()"] --> B["has_langchain check"]
    B --> C["get_type_to_cls_dict()"]
    C --> D["For each LangChain class"]
    D --> E["registry.llm_models.register()"]
    E --> F["langchain.{ClassName}.v1"]
    F --> G["_langchain_model_maker()"]
    G --> H["Model Factory Function"]
```

**Sources:** [spacy_llm/models/langchain/model.py:153-171](), [spacy_llm/models/langchain/model.py:116-143]()

## Context Length Management

Context length management is crucial for handling documents that exceed LLM token limits, enabling automatic prompt sharding.

### Context Length Resolution

```mermaid
graph TB
    subgraph "Context Length Sources"
        A["Model Constructor Parameter"]
        B["_get_context_lengths() Static Method"]
        C["Provider-Specific Defaults"]
    end
    
    subgraph "Resolution Logic"
        D["context_length Property"]
        E["Check _context_length"]
        F["Fallback to _get_context_lengths()"]
        G["Return None if unknown"]
    end
    
    subgraph "Usage in Sharding"
        H["Task Sharding Check"]
        I["Document Splitting"]
        J["Prompt Batching"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    D --> H
    H --> I
    I --> J
```

### Provider Context Lengths

**REST API Models:**
- OpenAI: [spacy_llm/models/rest/openai/model.py:148-173]()
- Anthropic: [spacy_llm/models/rest/anthropic/model.py:120-140]()
- Cohere: [spacy_llm/models/rest/cohere/model.py:124-130]()

**Sources:** [spacy_llm/models/rest/base.py:85-93](), [spacy_llm/models/langchain/model.py:145-150]()

## Error Handling and Authentication

### Authentication Management

Each model provider implements authentication through environment variables and credential validation:

| Provider | Environment Variable | Validation Method |
|----------|---------------------|-------------------|
| OpenAI | `OPENAI_API_KEY` | Model list verification |
| Anthropic | `ANTHROPIC_API_KEY` | Dummy prompt test |
| Cohere | `CO_API_KEY` | Dummy prompt test |
| Azure OpenAI | `AZURE_OPENAI_KEY` | Dummy prompt test |
| PaLM | `PALM_API_KEY` | Dummy prompt test |

### Error Handling Modes

```mermaid
graph TB
    subgraph "Strict Mode = True"
        A["API Error"] --> B["ValueError Raised"]
        B --> C["Pipeline Stops"]
    end
    
    subgraph "Strict Mode = False"
        D["API Error"] --> E["Error Response Returned"]
        E --> F["Processing Continues"]
        F --> G["Error Logged in Response"]
    end
    
    subgraph "Common Error Types"
        H["Authentication Errors"]
        I["Rate Limiting (429)"]
        J["Service Unavailable (503)"]
        K["Model Not Found"]
        L["Malformed Response"]
    end
```

**Sources:** [spacy_llm/models/rest/base.py:106-160](), [spacy_llm/models/rest/openai/model.py:41-69](), [spacy_llm/models/rest/anthropic/model.py:40-51]()

---

# Page: Registry System

# Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/models/rest/anthropic/registry.py](spacy_llm/models/rest/anthropic/registry.py)
- [spacy_llm/models/rest/cohere/registry.py](spacy_llm/models/rest/cohere/registry.py)
- [spacy_llm/models/rest/openai/registry.py](spacy_llm/models/rest/openai/registry.py)
- [spacy_llm/models/rest/palm/registry.py](spacy_llm/models/rest/palm/registry.py)
- [spacy_llm/tasks/__init__.py](spacy_llm/tasks/__init__.py)
- [spacy_llm/tests/models/test_palm.py](spacy_llm/tests/models/test_palm.py)
- [spacy_llm/tests/models/test_rest.py](spacy_llm/tests/models/test_rest.py)
- [spacy_llm/tests/sharding/test_sharding.py](spacy_llm/tests/sharding/test_sharding.py)
- [spacy_llm/tests/tasks/test_raw.py](spacy_llm/tests/tasks/test_raw.py)
- [spacy_llm/tests/tasks/test_translation.py](spacy_llm/tests/tasks/test_translation.py)

</details>



## Purpose and Scope

The Registry System in spacy-llm provides a centralized mechanism for discovering, registering, and instantiating LLM components (models, tasks, and utilities) through a declarative configuration system. This system enables modular composition of LLM pipelines by allowing components to be referenced by string identifiers rather than requiring direct imports.

For information about how registered components are used in pipeline configuration, see [Configuration System](#6). For details about the specific task and model implementations, see [Task System](#3.2) and [Model System](#3.3).

## Core Architecture

The registry system extends spaCy's existing registry functionality with three primary component types: models, tasks, and miscellaneous utilities. Each component type uses a decorator-based registration pattern that associates string identifiers with factory functions.

```mermaid
graph TB
    subgraph "Registry Categories"
        A["@registry.llm_models"]
        B["@registry.llm_tasks"] 
        C["@registry.llm_misc"]
    end
    
    subgraph "Component Factories"
        D["openai_gpt_4_v3()"]
        E["anthropic_claude_2_v2()"]
        F["make_ner_task_v3()"]
        G["make_textcat_task()"]
        H["CandidateSelector"]
        I["FileReader"]
    end
    
    subgraph "Registry Identifiers"
        J['"spacy.GPT-4.v3"']
        K['"spacy.Claude-2.v2"']
        L['"spacy.NER.v3"']
        M['"spacy.TextCat.v3"']
        N['"spacy.CandidateSelector.v1"']
        O['"spacy.FileReader.v1"']
    end
    
    A --> D
    A --> E
    B --> F
    B --> G
    C --> H
    C --> I
    
    D --> J
    E --> K
    F --> L
    G --> M
    H --> N
    I --> O
    
    subgraph "Runtime Resolution"
        P[Config] --> Q[Factory Function]
        Q --> R[Component Instance]
    end
    
    J --> P
    K --> P
    L --> P
```

**Registry Architecture Overview**

The system uses a three-tier architecture where decorators associate string identifiers with factory functions, which are then resolved at runtime based on configuration.

Sources: [spacy_llm/models/rest/openai/registry.py:25-56](), [spacy_llm/models/rest/anthropic/registry.py:10-44](), [spacy_llm/tasks/__init__.py:30-42]()

## Model Registration Pattern

Model registration follows a consistent factory pattern where each model provider implements versioned factory functions that return configured model instances. The registration system supports both REST API models and local models through a common interface.

```mermaid
graph TD
    subgraph "OpenAI Models"
        A[openai_gpt_4_v3] --> A1['"spacy.GPT-4.v3"']
        B[openai_gpt_3_5_v3] --> B1['"spacy.GPT-3-5.v3"']
        C[openai_text_davinci_v3] --> C1['"spacy.Text-Davinci.v3"']
    end
    
    subgraph "Anthropic Models"
        D[anthropic_claude_2_v2] --> D1['"spacy.Claude-2.v2"']
        E[anthropic_claude_instant_1_v2] --> E1['"spacy.Claude-instant-1.v2"']
    end
    
    subgraph "PaLM Models"
        F[palm_bison_v2] --> F1['"spacy.PaLM.v2"']
    end
    
    subgraph "Cohere Models"
        G[cohere_command_v2] --> G1['"spacy.Command.v2"']
    end
    
    subgraph "Factory Parameters"
        H["config: Dict[Any, Any]"]
        I["name: str"]
        J["strict: bool"] 
        K["max_tries: int"]
        L["interval: float"]
        M["context_length: Optional[int]"]
    end
    
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
```

**Model Factory Registration Pattern**

Each model provider implements factory functions with standardized parameters for configuration, error handling, and API behavior.

The model factory functions follow a consistent signature pattern:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config` | `Dict[Any, Any]` | LLM-specific configuration parameters |
| `name` | `str` | Model variant identifier |
| `strict` | `bool` | Error handling behavior for malformed responses |
| `max_tries` | `int` | Maximum retry attempts for API requests |
| `interval` | `float` | Retry interval with exponential backoff |
| `context_length` | `Optional[int]` | Context window size for sharding |

Sources: [spacy_llm/models/rest/openai/registry.py:25-56](), [spacy_llm/models/rest/anthropic/registry.py:10-44](), [spacy_llm/models/rest/palm/registry.py:10-46](), [spacy_llm/models/rest/cohere/registry.py:10-44]()

## Task Registration System

Task registration provides a mapping between string identifiers and task factory functions. The system automatically registers convenience factories for common pipeline configurations and supports both built-in and custom task implementations.

```mermaid
graph LR
    subgraph "Task Factories"
        A[make_ner_task_v3]
        B[make_textcat_task]
        C[make_sentiment_task]
        D[make_spancat_task_v3]
        E[make_rel_task]
        F[make_summarization_task]
        G[make_translation_task]
        H[make_raw_task]
    end
    
    subgraph "Registry Identifiers"
        A1['"spacy.NER.v3"']
        B1['"spacy.TextCat.v3"']
        C1['"spacy.Sentiment.v1"']
        D1['"spacy.SpanCat.v3"']
        E1['"spacy.REL.v1"']
        F1['"spacy.Summarization.v1"']
        G1['"spacy.Translation.v1"']
        H1['"spacy.Raw.v1"']
    end
    
    subgraph "Pipeline Factories"
        I['"llm_ner"']
        J['"llm_textcat"']
        K['"llm_sentiment"']
        L['"llm_spancat"']
        M['"llm_rel"']
        N['"llm_summarization"']
        O['"llm_translation"']
        P['"llm_raw"']
    end
    
    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
    H --> H1
    
    A1 --> I
    B1 --> J
    C1 --> K
    D1 --> L
    E1 --> M
    F1 --> N
    G1 --> O
    H1 --> P
```

**Task Registration and Pipeline Factory Generation**

The system automatically creates pipeline factories for each registered task, enabling both direct task usage and convenient pipeline component registration.

The registry automatically generates `Language.factory` registrations for common tasks:

```python
# Generated factory pattern from tasks/__init__.py:30-42
for task_handle in _LATEST_TASKS:
    Language.factory(
        name=f"llm_{task_handle.split('.')[1].lower()}",
        default_config={
            "task": {"@llm_tasks": task_handle},
            "model": DEFAULT_MODEL_CONFIG,
            "cache": DEFAULT_CACHE_CONFIG,
            "save_io": DEFAULT_SAVE_IO,
            "validate_types": DEFAULT_VALIDATE_TYPES,
        },
        func=make_llm,
    )
```

Sources: [spacy_llm/tasks/__init__.py:18-42]()

## Factory Pattern and Configuration Resolution

The registry system implements a factory pattern where registered functions return configured component instances. This pattern enables late binding of configuration parameters and supports both programmatic and declarative component creation.

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Registry as "Registry System"
    participant Factory as "Factory Function"
    participant Component as "Component Instance"
    
    Config->>Registry: '@llm_models": "spacy.GPT-4.v3"'
    Registry->>Factory: openai_gpt_4_v3(**config_params)
    Factory->>Component: OpenAI(name="gpt-4", endpoint=...)
    Component-->>Factory: Configured instance
    Factory-->>Registry: Model instance
    Registry-->>Config: Ready component
```

**Configuration Resolution Flow**

The system resolves string identifiers to component instances through factory function invocation with configuration parameters.

Configuration parameters are passed through the factory functions to create properly initialized components:

| Configuration Level | Purpose | Example |
|-------------------|---------|---------|
| Registry identifier | Component selection | `"spacy.GPT-4.v3"` |
| Factory parameters | Component configuration | `{"temperature": 0.0, "max_tokens": 1000}` |
| Runtime parameters | Dynamic behavior | `{"strict": True, "max_tries": 3}` |

Sources: [spacy_llm/models/rest/openai/registry.py:25-56](), [spacy_llm/pipeline/llm.py]()

## Naming Conventions and Versioning

The registry uses a hierarchical naming convention that follows the pattern `"{namespace}.{ComponentName}.v{version}"`. This convention enables clear component identification, version management, and namespace organization.

```mermaid
graph TD
    subgraph "Naming Pattern"
        A['"spacy.{ComponentName}.v{version}"']
    end
    
    subgraph "Component Categories"
        B[Models]
        C[Tasks]
        D[Miscellaneous]
    end
    
    subgraph "Model Examples"
        E['"spacy.GPT-4.v3"']
        F['"spacy.Claude-2.v2"']
        G['"spacy.PaLM.v2"']
    end
    
    subgraph "Task Examples"
        H['"spacy.NER.v3"']
        I['"spacy.TextCat.v3"']
        J['"spacy.Sentiment.v1"']
    end
    
    subgraph "Utility Examples"
        K['"spacy.FileReader.v1"']
        L['"spacy.CandidateSelector.v1"']
        M['"spacy.KBFileLoader.v1"']
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    B --> F
    B --> G
    
    C --> H
    C --> I
    C --> J
    
    D --> K
    D --> L
    D --> M
```

**Registry Naming Convention Structure**

The hierarchical naming system provides clear component identification and supports backward compatibility through versioning.

Version management follows semantic principles:

| Version Change | Meaning | Example |
|---------------|---------|---------|
| Major (v1 → v2) | Breaking API changes | Parameter signature changes |
| Minor (implied) | Feature additions | New optional parameters |
| Patch (implied) | Bug fixes | Error handling improvements |

Sources: [spacy_llm/models/rest/openai/registry.py:25](), [spacy_llm/models/rest/anthropic/registry.py:10](), [spacy_llm/tasks/__init__.py:18-28]()

## Integration with spaCy Registry

The spacy-llm registry system extends spaCy's existing `confection`-based registry with specialized decorators and integrates seamlessly with spaCy's configuration system and pipeline management.

```mermaid
graph TB
    subgraph "spaCy Core Registry"
        A[registry.llm_models]
        B[registry.llm_tasks]
        C[registry.llm_misc]
        D[Language.factory]
    end
    
    subgraph "spacy-llm Extensions"
        E[@registry.llm_models]
        F[@registry.llm_tasks]
        G[@registry.llm_misc]
        H[make_llm]
    end
    
    subgraph "Configuration Integration"
        I[Config.from_str]
        J[nlp.add_pipe]
        K[assemble_from_config]
    end
    
    subgraph "Runtime Resolution"
        L[Component Discovery]
        M[Factory Invocation]
        N[Instance Creation]
    end
    
    E --> A
    F --> B
    G --> C
    H --> D
    
    A --> L
    B --> L
    C --> L
    D --> L
    
    I --> L
    J --> L
    K --> L
    
    L --> M
    M --> N
```

**Registry Integration Architecture**

The system extends spaCy's registry with specialized component types while maintaining full compatibility with spaCy's configuration and pipeline systems.

The integration enables multiple configuration approaches:

1. **Declarative Configuration**: Using `.cfg` files with `@llm_tasks` and `@llm_models` references
2. **Programmatic Configuration**: Direct `nlp.add_pipe()` calls with component dictionaries
3. **Hybrid Configuration**: Mixing configuration files with runtime parameter overrides

Sources: [spacy_llm/tasks/__init__.py:30-42](), [spacy_llm/registry.py](), [spacy_llm/tests/sharding/test_sharding.py:20-39]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/util/__init__.py](spacy_llm/tasks/util/__init__.py)
- [spacy_llm/tests/tasks/test_ner.py](spacy_llm/tests/tasks/test_ner.py)
- [spacy_llm/tests/tasks/test_textcat.py](spacy_llm/tests/tasks/test_textcat.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the available NLP tasks in spacy-llm and their capabilities. Tasks define the specific NLP operations that can be performed on documents using language models, from named entity recognition to text classification to relation extraction.

For information about configuring these tasks, see [Configuration System](#6). For details about the underlying task architecture and base classes, see [Task System](#3.2). For specific implementation details of individual tasks, see the sub-pages for [Named Entity Recognition and Text Classification](#4.1), [Sentiment Analysis](#4.2), [Relation Extraction](#4.3), and [Span Categorization and Other Tasks](#4.4).

## Task Registry and Architecture

Tasks in spacy-llm are registered components that can be dynamically loaded and configured. The task system provides a standardized interface for different NLP operations while allowing for specialized implementations.

**Task Registry Structure**
```mermaid
graph TD
    subgraph "Registry System"
        A[llm_tasks_registry] --> B["spacy.NER.v3"]
        A --> C["spacy.TextCat.v1"]
        A --> D["spacy.TextCat.v2"] 
        A --> E["spacy.TextCat.v3"]
        A --> F["spacy.Sentiment.v1"]
        A --> G["spacy.REL.v1"]
        A --> H["spacy.SpanCat.v1"]
        A --> I["spacy.Summarization.v1"]
        A --> J["spacy.Translation.v1"]
        A --> K["spacy.Lemma.v1"]
        A --> L["spacy.EntityLinker.v1"]
        A --> M["spacy.Raw.v1"]
    end
    
    subgraph "Task Factories"
        N[make_ner_task_v3]
        O[make_textcat_task_v3]
        P[make_sentiment_task_v1]
        Q[make_rel_task_v1]
        R[make_spancat_task_v1]
        S[make_summarization_task_v1]
        T[make_translation_task_v1]
        U[make_lemma_task_v1]
        V[make_entitylinker_task_v1]
        W[make_raw_task_v1]
    end
    
    B --> N
    C --> O
    D --> O
    E --> O
    F --> P
    G --> Q
    H --> R
    I --> S
    J --> T
    K --> U
    L --> V
    M --> W
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:56-57](), [spacy_llm/tests/tasks/test_textcat.py:39](), [spacy_llm/tests/tasks/test_textcat.py:97](), [spacy_llm/tests/tasks/test_textcat.py:127]()

## Task Integration with spaCy Pipeline

Tasks integrate seamlessly with spaCy's pipeline architecture through the `LLMWrapper` component. Each task processes documents and updates specific attributes based on the NLP operation performed.

**Task Pipeline Integration**
```mermaid
graph LR
    subgraph "spaCy Pipeline"
        A[Doc] --> B[LLMWrapper]
        B --> C[Updated_Doc]
    end
    
    subgraph "Task Outputs"
        D[NERTask] --> E["doc.ents"]
        F[TextCatTask] --> G["doc.cats"]
        H[SentimentTask] --> I["doc._.sentiment"]
        J[RELTask] --> K["doc._.rel"]
        L[SpanCatTask] --> M["doc.spans"]
        N[SummarizationTask] --> O["doc._.summary"]
        P[TranslationTask] --> Q["doc._.translation"]
        R[LemmaTask] --> S["token.lemma_"]
    end
    
    B --> D
    B --> F
    B --> H
    B --> J
    B --> L
    B --> N
    B --> P
    B --> R
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:207-208](), [spacy_llm/tests/tasks/test_textcat.py:206-207]()

## Core Task Categories

### Sequence Labeling Tasks

Tasks that identify and label spans of text within documents.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **NER** | `spacy.NER.v3` | `doc.ents` | Named Entity Recognition |
| **SpanCat** | `spacy.SpanCat.v1` | `doc.spans` | Span Categorization |

### Classification Tasks

Tasks that assign categories or labels to entire documents or text segments.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **TextCat** | `spacy.TextCat.v1-v3` | `doc.cats` | Text Classification |
| **Sentiment** | `spacy.Sentiment.v1` | `doc._.sentiment` | Sentiment Analysis |

### Relation and Structure Tasks

Tasks that identify relationships between entities or extract structured information.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **REL** | `spacy.REL.v1` | `doc._.rel` | Relation Extraction |
| **EntityLinker** | `spacy.EntityLinker.v1` | `doc.ents` | Entity Linking |

### Generation Tasks

Tasks that generate new text content based on input documents.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **Summarization** | `spacy.Summarization.v1` | `doc._.summary` | Text Summarization |
| **Translation** | `spacy.Translation.v1` | `doc._.translation` | Language Translation |

### Token-Level Tasks

Tasks that process individual tokens within documents.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **Lemma** | `spacy.Lemma.v1` | `token.lemma_` | Lemmatization |

### Utility Tasks

Tasks for custom or specialized use cases.

| Task | Registry Name | Output Attribute | Purpose |
|------|---------------|------------------|---------|
| **Raw** | `spacy.Raw.v1` | Custom | Raw LLM Output |

## Common Task Features

### Label Management

Most tasks support label configuration for defining the categories or types they can recognize.

```python
# Configuration example
[components.llm.task]
@llm_tasks = "spacy.NER.v3"
labels = ["PER", "ORG", "LOC"]
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:57](), [spacy_llm/tests/tasks/test_textcat.py:40]()

### Few-Shot Examples

Tasks support few-shot learning by providing examples in various formats.

```python
# Configuration example
[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "examples/ner.json"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:62-64](), [spacy_llm/tests/tasks/test_textcat.py:69-71]()

### Label Definitions

Tasks can include explicit definitions for labels to improve LLM understanding.

```python
# Configuration example
[components.llm.task.label_definitions]
PER = "Any named individual in the text"
ORG = "Any named organization in the text"
LOC = "The name of any politically or geographically defined location"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:95-98](), [spacy_llm/tests/tasks/test_textcat.py:131-132]()

### Custom Templates

Tasks support custom Jinja2 templates for prompt generation.

```python
# Configuration example
[components.llm.task.template]
@misc = "spacy.FileReader.v1"
path = "templates/ner.jinja2"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:161-163](), [spacy_llm/tests/tasks/test_textcat.py:101-103]()

### Normalizers

Tasks support text normalization for consistent processing.

```python
# Configuration example
[components.llm.task.normalizer]
@misc = "spacy.LowercaseNormalizer.v1"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:59-60](), [spacy_llm/tests/tasks/test_textcat.py:43-44]()

## Task Initialization and Runtime

### Dynamic Label Discovery

Tasks can automatically discover labels from training examples during initialization.

**Sources:** [spacy_llm/tests/tasks/test_ner.py:722-765](), [spacy_llm/tests/tasks/test_textcat.py:736-787]()

### Sharding Support

Tasks implement the `ShardingLLMTask` protocol to handle documents that exceed LLM context limits.

**Sources:** [spacy_llm/tests/tasks/test_ner.py:208](), [spacy_llm/tests/tasks/test_textcat.py:207]()

### Label Consistency Validation

Tasks validate consistency between configured labels and examples, issuing warnings when mismatches are detected.

**Sources:** [spacy_llm/tests/tasks/test_ner.py:824-906]()

## Task-Specific Configuration Options

### NER Task Options

- `alignment_mode`: Controls how predicted entities are aligned with token boundaries (`"strict"`, `"contract"`, `"expand"`)
- `case_sensitive_matching`: Whether entity matching is case-sensitive

**Sources:** [spacy_llm/tests/tasks/test_ner.py:403-457](), [spacy_llm/tests/tasks/test_ner.py:465-508]()

### TextCat Task Options

- `exclusive_classes`: Whether classification is exclusive (single label) or non-exclusive (multiple labels)
- Automatic binary classification detection

**Sources:** [spacy_llm/tests/tasks/test_textcat.py:292-296](), [spacy_llm/tests/tasks/test_textcat.py:326-357]()

## Serialization and Persistence

Tasks support serialization for model persistence and deployment.

**Task State Persistence**
```mermaid
graph TD
    subgraph "Task Serialization"
        A[Task_Instance] --> B[to_bytes]
        A --> C[to_disk]
        D[from_bytes] --> A
        E[from_disk] --> A
    end
    
    subgraph "Serialized Components"
        F[_label_dict]
        G[_prompt_examples]
        H[configuration]
    end
    
    B --> F
    B --> G
    B --> H
    C --> F
    C --> G  
    C --> H
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:767-790](), [spacy_llm/tests/tasks/test_ner.py:792-821](), [spacy_llm/tests/tasks/test_textcat.py:789-823]()

---

# Page: Named Entity Recognition and Text Classification

# Named Entity Recognition and Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tests/tasks/test_ner.py](spacy_llm/tests/tasks/test_ner.py)
- [spacy_llm/tests/tasks/test_textcat.py](spacy_llm/tests/tasks/test_textcat.py)

</details>



This document covers the Named Entity Recognition (NER) and Text Classification (TextCat) tasks in spacy-llm, which are the two most commonly used LLM-powered NLP tasks. These tasks demonstrate how spacy-llm integrates large language models into spaCy pipelines for core NLP functionality.

For information about other available tasks like sentiment analysis, see [Sentiment Analysis](#4.2). For relation extraction capabilities, see [Relation Extraction](#4.3). For an overview of the task system architecture, see [Task System](#3.2).

## Overview

The NER and TextCat tasks represent the most mature and widely-used implementations in spacy-llm. Both tasks inherit from the base task system and provide comprehensive support for few-shot learning, custom templates, label definitions, and various configuration options.

```mermaid
graph TB
    subgraph "Task Classes"
        A[BuiltinTaskWithLabels] --> B[NERTask]
        A --> C[TextCatTask]
    end
    
    subgraph "Registry Registration"
        D["@llm_tasks spacy.NER.v3"] --> B
        E["@llm_tasks spacy.TextCat.v3"] --> C
        F["@llm_tasks spacy.TextCat.v2"] --> C
        G["@llm_tasks spacy.TextCat.v1"] --> C
    end
    
    subgraph "Factory Functions"
        H[make_ner_task_v3] --> B
        I[make_textcat_task_v3] --> C
    end
    
    subgraph "spaCy Integration"
        J[Doc.ents] --> B
        K[Doc.cats] --> C
    end
    
    subgraph "Common Features"
        L[LabeledTask]
        M[ShardingLLMTask]
        N[Few-shot Examples]
        O[Label Definitions]
        P[Custom Templates]
        Q[Normalizers]
    end
    
    B -.-> L
    C -.-> L
    B -.-> M
    C -.-> M
    B --> N
    C --> N
    B --> O
    C --> O
    B --> P
    C --> P
    B --> Q
    C --> Q
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:19-24](), [spacy_llm/tests/tasks/test_textcat.py:15-16]()

## Named Entity Recognition (NER) Task

The `NERTask` class provides LLM-powered named entity recognition that identifies and classifies entities in text. It outputs entities to `Doc.ents` following standard spaCy conventions.

### Core Configuration

The NER task is registered as `spacy.NER.v3` and created using the `make_ner_task_v3` factory function:

```toml
[components.llm.task]
@llm_tasks = "spacy.NER.v3"
labels = ["PER", "ORG", "LOC"]
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:56-57](), [spacy_llm/tests/tasks/test_ner.py:122-124]()

### Entity Alignment and Matching

The NER task provides sophisticated entity alignment capabilities to handle cases where the LLM's entity boundaries don't exactly match token boundaries:

| Alignment Mode | Behavior | Use Case |
|----------------|----------|----------|
| `strict` | Requires exact token boundary matches | High precision scenarios |
| `contract` | Contracts to largest token-aligned subset | Conservative entity extraction |
| `expand` | Expands to include full tokens | Recall-focused scenarios |

```toml
[components.llm.task]
@llm_tasks = "spacy.NER.v3"
alignment_mode = "expand"
case_sensitive_matching = false
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:403-456](), [spacy_llm/tests/tasks/test_ner.py:465-507]()

### Label Definitions Support

The NER task supports detailed label definitions to guide LLM predictions:

```toml
[components.llm.task.label_definitions]
PER = "Any named individual in the text"
ORG = "Any named organization in the text"
LOC = "The name of any politically or geographically defined location"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:95-98](), [spacy_llm/tests/tasks/test_ner.py:606-610]()

## Text Classification (TextCat) Task

The `TextCatTask` class provides LLM-powered text classification with support for both binary and multi-label scenarios. It outputs classification scores to `Doc.cats`.

### Binary vs Multi-label Classification

The TextCat task automatically handles different classification scenarios:

```mermaid
graph LR
    A[TextCatTask] --> B{"exclusive_classes?"}
    B -->|true + single label| C[Binary Classification]
    B -->|true + multiple labels| D[Multi-label Exclusive]
    B -->|false| E[Multi-label Non-exclusive]
    
    C --> F["POS/NEG responses"]
    D --> G["Single label response"]
    E --> H["Comma-separated labels"]
    
    F --> I[Doc.cats]
    G --> I
    H --> I
```

**Sources:** [spacy_llm/tests/tasks/test_textcat.py:292-295](), [spacy_llm/tests/tasks/test_textcat.py:326-356]()

### Configuration Examples

Binary classification (automatically sets `exclusive_classes=True`):
```toml
[components.llm.task]
@llm_tasks = "spacy.TextCat.v3"
labels = "Recipe"
```

Multi-label exclusive:
```toml
[components.llm.task]
@llm_tasks = "spacy.TextCat.v3"
labels = ["Recipe", "Feedback", "Comment"]
exclusive_classes = true
```

Multi-label non-exclusive:
```toml
[components.llm.task]
@llm_tasks = "spacy.TextCat.v3"
labels = ["Recipe", "Feedback", "Comment"]
exclusive_classes = false
```

**Sources:** [spacy_llm/tests/tasks/test_textcat.py:114-139](), [spacy_llm/tests/tasks/test_textcat.py:143-169]()

## Prompt Template System

Both tasks use Jinja2 templates for prompt generation with sophisticated context-aware formatting:

```mermaid
graph TB
    subgraph "Template Sources"
        A[Default Templates] --> D[Template Engine]
        B[External Files] --> D
        C[Inline Templates] --> D
    end
    
    subgraph "Template Context"
        E[Task Labels]
        F[Few-shot Examples]
        G[Label Definitions]
        H[Document Text]
    end
    
    subgraph "Template Processing"
        D --> I[Jinja2 Renderer]
        E --> I
        F --> I
        G --> I
        H --> I
    end
    
    I --> J[Generated Prompts]
    J --> K[LLM Model]
    K --> L[Parsed Responses]
    
    subgraph "Output Processing"
        L --> M[NERTask] --> N[Doc.ents]
        L --> O[TextCatTask] --> P[Doc.cats]
    end
```

### External Template Loading

Templates can be loaded from external files using the `FileReader`:

```toml
[components.llm.task.template]
@misc = "spacy.FileReader.v1"
path = "path/to/template.jinja2"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:161-163](), [spacy_llm/tests/tasks/test_textcat.py:101-103](), [spacy_llm/tests/tasks/test_ner.py:685-694]()

## Few-shot Example System

Both tasks support few-shot learning through structured example files in multiple formats:

### Example File Formats

| Format | File Extension | Use Case |
|--------|----------------|----------|
| JSON | `.json` | Structured data with arrays |
| YAML | `.yml`, `.yaml` | Human-readable configuration |
| JSONL | `.jsonl` | Line-delimited streaming |

### NER Example Structure

```yaml
- text: "Jack and Jill went up the hill."
  spans:
    - text: "Jack"
      is_entity: true
      label: "PER"
      reason: "is the name of a person"
    - text: "Jill"
      is_entity: true
      label: "PER"
      reason: "is the name of a person"
    - text: "hill"
      is_entity: true
      label: "LOC"
      reason: "is a location"
```

### TextCat Example Structure

```yaml
- text: "2 cups soy sauce, 1/2 lb. of chicken"
  label: "Recipe"
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:552-587](), [spacy_llm/tests/tasks/test_textcat.py:361-425]()

## Pipeline Integration and Initialization

Both tasks integrate seamlessly with spaCy's pipeline system and support dynamic label management:

```mermaid
graph TB
    subgraph "Pipeline Setup"
        A[spacy.blank] --> B[nlp.add_pipe]
        B --> C[LLMWrapper]
        C --> D[NERTask/TextCatTask]
    end
    
    subgraph "Label Management"
        E[Static Labels] --> F[Task._label_dict]
        G[Dynamic Labels] --> F
        H[add_label] --> F
        I[clear] --> F
    end
    
    subgraph "Initialization"
        J[nlp.initialize] --> K[Training Examples]
        K --> L[Extract Labels]
        L --> M[Build Prompt Examples]
        M --> N[Task._prompt_examples]
    end
    
    subgraph "Serialization"
        O[nlp.to_disk] --> P[Save _label_dict]
        Q[nlp.from_disk] --> R[Load _label_dict]
        S[nlp.to_bytes] --> T[Serialize State]
        U[nlp.from_bytes] --> V[Deserialize State]
    end
    
    F --> D
    N --> D
    D --> C
```

### Dynamic Label Addition

Both tasks support runtime label addition:

```python
# Add labels dynamically
llm.add_label("PERSON", "Every person with the name Jack")
llm.add_label("LOCATION", "A geographical location")

# Clear all labels
llm.clear()
```

**Sources:** [spacy_llm/tests/tasks/test_ner.py:977-1005](), [spacy_llm/tests/tasks/test_textcat.py:825-850]()

## Evaluation and Scoring

Both tasks integrate with spaCy's evaluation system to provide standard NLP metrics:

### NER Scoring
- Precision, Recall, F1 at entity level
- Token-level accuracy
- Label-specific performance

### TextCat Scoring  
- Micro/macro precision, recall, F1
- Per-category performance
- Threshold-based metrics for multi-label

**Sources:** [spacy_llm/tests/tasks/test_ner.py:697-718](), [spacy_llm/tests/tasks/test_textcat.py:634-665]()

---

# Page: Sentiment Analysis

# Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/sentiment/registry.py](spacy_llm/tasks/sentiment/registry.py)
- [spacy_llm/tasks/sentiment/task.py](spacy_llm/tasks/sentiment/task.py)
- [spacy_llm/tasks/sentiment/util.py](spacy_llm/tasks/sentiment/util.py)
- [spacy_llm/tests/tasks/test_sentiment.py](spacy_llm/tests/tasks/test_sentiment.py)

</details>



This document covers the sentiment analysis task implementation in spacy-llm, which performs text sentiment classification using Large Language Models. The sentiment task analyzes text and returns a continuous sentiment score between 0.0 (negative) and 1.0 (positive).

For information about other classification tasks like named entity recognition and text categorization, see [Named Entity Recognition and Text Classification](#4.1). For relation extraction capabilities, see [Relation Extraction](#4.3).

## Overview

The sentiment analysis task is implemented through the `SentimentTask` class and provides continuous sentiment scoring rather than discrete categories. It integrates with spaCy's extension system to store sentiment scores in document attributes.

```mermaid
graph TD
    A["SentimentTask"] --> B["BuiltinTask"]
    A --> C["Doc._.sentiment"]
    A --> D["SentimentExample"]
    A --> E["Template System"]
    A --> F["Shard Reduction"]
    
    E --> G["DEFAULT_SENTIMENT_TEMPLATE_V1"]
    E --> H["External Templates"]
    E --> I["Jinja2 Rendering"]
    
    D --> J["Few-shot Examples"]
    D --> K["Text + Score Pairs"]
    
    F --> L["reduce_shards_to_doc"]
    F --> M["Weighted Average"]
```

**Sources:** [spacy_llm/tasks/sentiment/task.py:15-101](), [spacy_llm/tasks/sentiment/registry.py:17-56]()

## Task Configuration

The sentiment task is registered as `"spacy.Sentiment.v1"` and can be configured in multiple ways:

### Basic Zero-shot Configuration

```ini
[components.llm.task]
@llm_tasks = "spacy.Sentiment.v1"
```

### Configuration with Custom Field

```ini
[components.llm.task]
@llm_tasks = "spacy.Sentiment.v1"
field = "custom_sentiment"
```

### Few-shot Configuration

```ini
[components.llm.task]
@llm_tasks = "spacy.Sentiment.v1"

[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "path/to/sentiment_examples.yml"
```

The task factory accepts these parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `template` | `str` | `DEFAULT_SENTIMENT_TEMPLATE_V1` | Prompt template |
| `field` | `str` | `"sentiment"` | Doc extension field name |
| `examples` | `ExamplesConfigType` | `None` | Few-shot examples |
| `parse_responses` | `TaskResponseParser` | `parse_responses_v1` | Response parser |
| `shard_mapper` | `ShardMapper` | `make_shard_mapper()` | Document sharding |
| `shard_reducer` | `ShardReducer` | `make_shard_reducer()` | Shard combination |
| `scorer` | `Scorer` | `score` | Evaluation function |

**Sources:** [spacy_llm/tasks/sentiment/registry.py:17-56](), [spacy_llm/tests/tasks/test_sentiment.py:20-88]()

## Template System

The sentiment task uses Jinja2 templates for prompt generation. The default template prompts the LLM to analyze sentiment and respond with a float between 0 and 1.

### Default Template Structure

```mermaid
graph TD
    A["Prompt Generation"] --> B["Template Rendering"]
    B --> C["Text Insertion"]
    B --> D["Few-shot Examples"]
    
    C --> E["Text surrounded by '''"]
    D --> F["Example Text + Score Pairs"]
    
    E --> G["Final Prompt"]
    F --> G
    
    G --> H["LLM Response"]
    H --> I["Float Parsing"]
    I --> J["Doc._.sentiment"]
```

The default template without examples generates:

```
Analyse whether the text surrounded by ''' is positive or negative. 
Respond with a float value between 0 and 1. 1 represents an exclusively 
positive sentiment, 0 an exclusively negative sentiment.

Text:
'''
{text}
'''
Answer:
```

### External Templates

Custom templates can be loaded from files:

```ini
[components.llm.task.template]
@misc = "spacy.FileReader.v1"
path = "custom_sentiment.jinja2"
```

**Sources:** [spacy_llm/tasks/sentiment/task.py:12](), [spacy_llm/tests/tasks/test_sentiment.py:167-268]()

## Few-shot Learning

The sentiment task supports few-shot learning through `SentimentExample` instances:

### Example Format

```yaml
- text: "This is horrifying."
  score: 0.0
- text: "This is underwhelming."
  score: 0.25
- text: "This is ok."
  score: 0.5
- text: "I'm looking forward to this!"
  score: 1.0
```

### SentimentExample Class

The `SentimentExample` class extends `FewshotExample` and contains:

- `text`: The example text
- `score`: Float sentiment score (0.0-1.0)

```mermaid
graph TD
    A["SentimentExample"] --> B["FewshotExample[SentimentTask]"]
    A --> C["text: str"]
    A --> D["score: float"]
    
    E["Example.generate()"] --> F["Extract text"]
    E --> G["Extract score from Doc._"]
    F --> C
    G --> D
```

**Sources:** [spacy_llm/tasks/sentiment/util.py:12-22](), [spacy_llm/tests/tasks/test_sentiment.py:193-249]()

## Document Sharding

For documents exceeding model context limits, the sentiment task implements intelligent shard reduction:

### Shard Reduction Process

```mermaid
graph TD
    A["Long Document"] --> B["Shard Mapping"]
    B --> C["Multiple Shards"]
    C --> D["Individual LLM Calls"]
    D --> E["Shard Sentiment Scores"]
    E --> F["reduce_shards_to_doc()"]
    
    F --> G["Calculate Weights"]
    F --> H["Weighted Average"]
    
    G --> I["weight = shard_length / total_length"]
    H --> J["final_score = Σ(score × weight)"]
    
    J --> K["Doc._.sentiment"]
```

The `reduce_shards_to_doc` function:

1. Calculates weights based on shard length
2. Computes weighted average of shard sentiment scores
3. Merges shards back into a single document
4. Sets the final sentiment score

**Sources:** [spacy_llm/tasks/sentiment/util.py:24-48](), [spacy_llm/tasks/sentiment/registry.py:12-14]()

## Scoring and Evaluation

The sentiment task provides an accuracy-based scoring function:

### Scoring Mechanism

```mermaid
graph TD
    A["Evaluation Examples"] --> B["score() function"]
    B --> C["Calculate Absolute Differences"]
    C --> D["|predicted - reference|"]
    D --> E["Average Difference"]
    E --> F["Accuracy = 1 - avg_diff"]
    F --> G["acc_sentiment metric"]
```

The scoring function:
- Computes absolute differences between predicted and reference scores
- Returns `{"acc_sentiment": 1 - average_difference}`
- Perfect predictions yield `acc_sentiment = 1.0`

### Usage Example

```python
# Scoring with custom field
score_result = nlp.get_pipe("llm").score(examples)
accuracy = score_result["acc_sentiment"]
```

**Sources:** [spacy_llm/tasks/sentiment/util.py:51-64](), [spacy_llm/tests/tasks/test_sentiment.py:270-284]()

## Implementation Details

### Task Class Structure

```mermaid
classDiagram
    class SentimentTask {
        +str _field
        +Scorer _scorer
        +__init__(template, parse_responses, ...)
        +initialize(get_examples, nlp, n_prompt_examples)
        +parse_responses(shards, responses)
        +scorer(examples)
        +field: str
        +_check_doc_extension()
    }
    
    class BuiltinTask {
        <<abstract>>
        +template
        +prompt_examples
        +shard_mapper
        +shard_reducer
    }
    
    SentimentTask --|> BuiltinTask
```

### Key Components

- **Extension Management**: Automatically creates `Doc._.{field}` extension if it doesn't exist
- **Response Parsing**: Converts LLM string responses to float values
- **Error Handling**: Sets `None` for unparseable responses
- **Initialization**: Supports automatic few-shot example generation from training data

### Registry Integration

The task is registered through the factory pattern:

```python
@registry.llm_tasks("spacy.Sentiment.v1")
def make_sentiment_task(...)
```

This enables configuration-driven instantiation and supports dependency injection for all components.

**Sources:** [spacy_llm/tasks/sentiment/task.py:15-101](), [spacy_llm/tasks/sentiment/registry.py:17-56]()

---

# Page: Relation Extraction

# Relation Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/builtin_task.py](spacy_llm/tasks/builtin_task.py)
- [spacy_llm/tasks/rel/task.py](spacy_llm/tasks/rel/task.py)
- [spacy_llm/tasks/span/parser.py](spacy_llm/tasks/span/parser.py)
- [spacy_llm/tasks/span/task.py](spacy_llm/tasks/span/task.py)
- [spacy_llm/tasks/spancat/registry.py](spacy_llm/tasks/spancat/registry.py)
- [spacy_llm/tasks/summarization/task.py](spacy_llm/tasks/summarization/task.py)
- [spacy_llm/tasks/textcat/task.py](spacy_llm/tasks/textcat/task.py)
- [spacy_llm/tests/tasks/test_rel.py](spacy_llm/tests/tasks/test_rel.py)
- [usage_examples/rel_openai/fewshot.cfg](usage_examples/rel_openai/fewshot.cfg)
- [usage_examples/rel_openai/zeroshot.cfg](usage_examples/rel_openai/zeroshot.cfg)

</details>



The Relation Extraction (REL) task identifies relationships between named entities in text. It operates on documents that already contain recognized entities (typically from NER) and populates the `Doc._.rel` custom attribute with `RelationItem` instances representing relationships between entity pairs.

For information about Named Entity Recognition, see [Named Entity Recognition and Text Classification](#4.1). For general task system architecture, see [Task System](#3.2).

## Purpose and Architecture

The REL task extends the base task system to identify semantic relationships between entities. Unlike other tasks that classify text or extract spans, REL specifically models relationships as directed connections between entity pairs.

```mermaid
graph TB
    subgraph "Input Processing"
        A["Doc with .ents"] --> B["RELTask._preannotate()"]
        B --> C["Annotated Text with [ENT0:LABEL] markers"]
    end
    
    subgraph "Task Execution"
        C --> D["Template Rendering"]
        D --> E["LLM API Call"]
        E --> F["JSON Response Parsing"]
    end
    
    subgraph "Output Processing"
        F --> G["RelationItem Creation"]
        G --> H["Doc._.rel Population"]
        H --> I["Validation & Error Handling"]
    end
    
    subgraph "Configuration"
        J["labels: List[str]"] --> D
        K["template: str"] --> D
        L["examples: Optional"] --> D
        M["normalizer: Callable"] --> B
    end
```

Sources: [spacy_llm/tasks/rel/task.py:16-187](), [spacy_llm/tests/tasks/test_rel.py:108-112]()

## Core Components

### RELTask Class

The `RELTask` class inherits from `BuiltinTaskWithLabels` and implements relation extraction functionality:

```mermaid
classDiagram
    class BuiltinTaskWithLabels {
        +parse_responses()
        +initialize()
        +labels: Tuple[str]
        +_label_dict: Dict[str, str]
    }
    
    class RELTask {
        +_field: str = "rel"
        +_preannotate() Doc -> str
        +_preprocess_docs_for_prompt()
        +_get_prompt_data()
        +parse_responses()
        +_extract_labels_from_example()
    }
    
    class RelationItem {
        +dep: int
        +dest: int  
        +relation: str
    }
    
    BuiltinTaskWithLabels <|-- RELTask
    RELTask --> RelationItem : "creates"
```

Sources: [spacy_llm/tasks/rel/task.py:16-41](), [spacy_llm/tasks/builtin_task.py:288-417]()

### RelationItem Structure

The `RelationItem` represents a relationship between two entities:

| Field | Type | Description |
|-------|------|-------------|  
| `dep` | `int` | Index of the dependent entity in `doc.ents` |
| `dest` | `int` | Index of the destination entity in `doc.ents` |
| `relation` | `str` | The relationship type/label |

Sources: [spacy_llm/tasks/rel/items.py](), [spacy_llm/tests/tasks/test_rel.py:110-111]()

## Configuration and Usage

### Basic Configuration

The REL task requires a list of relationship labels and typically operates after NER:

```
[nlp]
lang = "en"
pipeline = ["ner", "llm"]

[components.ner]
source = "en_core_web_md"

[components.llm]
factory = "llm"

[components.llm.task]
@llm_tasks = "spacy.REL.v1"
labels = "LivesIn,Visits"

[components.llm.model]
@llm_models = "spacy.GPT-3-5.v2"
```

Sources: [usage_examples/rel_openai/zeroshot.cfg:1-25](), [spacy_llm/tests/tasks/test_rel.py:24-47]()

### Few-Shot Learning

For improved accuracy, the task supports few-shot examples:

```
[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = ${paths.examples}
```

Sources: [usage_examples/rel_openai/fewshot.cfg:20-22](), [spacy_llm/tests/tasks/test_rel.py:70-72]()

## Prompt Generation and Pre-annotation

### Entity Pre-annotation Process

The REL task uses a unique pre-annotation strategy to help the LLM identify entity positions:

```mermaid
graph LR
    subgraph "Original Text"
        A["Alice travelled to London."]
    end
    
    subgraph "Entity Recognition"
        B["ents[0]: Alice (PER)"]
        C["ents[1]: London (LOC)"]
    end
    
    subgraph "Pre-annotation"
        D["Alice[ENT0:PER] travelled to London[ENT1:LOC]."]
    end
    
    subgraph "LLM Response"
        E["{\"dep\": 0, \"dest\": 1, \"relation\": \"Visits\"}"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
```

The `_preannotate()` method processes documents by:

1. Inserting entity markers `[ENT{i}:{label}]` after each entity
2. Adjusting token positions and spaces to maintain document structure  
3. Reconstructing a new `Doc` with annotated entities for template rendering

Sources: [spacy_llm/tasks/rel/task.py:74-136](), [spacy_llm/tests/tasks/test_rel.py:284-290]()

### Template Data Injection

The task provides specific data to the prompt template:

```python
def _get_prompt_data(self, shard: Doc, i_shard: int, i_doc: int, n_shards: int) -> Dict[str, Any]:
    return {
        "labels": list(self._label_dict.values()),
        "label_definitions": self._label_definitions,
        "preannotate": RELTask._preannotate,
    }
```

Sources: [spacy_llm/tasks/rel/task.py:65-72]()

## Response Parsing and Validation

### JSON Response Processing

The task expects JSON responses with `dep`, `dest`, and `relation` fields. The parsing process includes validation:

```mermaid
graph TB
    subgraph "Response Parsing"
        A["JSON String Response"] --> B["Parse RelationItem"]
        B --> C["Validate Entity Indices"]
        C --> D["Check dep < len(doc.ents)"]
        C --> E["Check dest < len(doc.ents)"]
        D --> F["Create Valid RelationItem"]
        E --> F
        C --> G["Skip Invalid Relations"]
    end
    
    subgraph "Document Update"
        F --> H["Add to Doc._.rel"]
        H --> I["Shard Reduction"]
        I --> J["Final Document"]
    end
```

The validation ensures that entity indices reference valid entities in `doc.ents`, preventing runtime errors from malformed LLM responses.

Sources: [spacy_llm/tests/tasks/test_rel.py:239-271](), [spacy_llm/tasks/rel/task.py:138-151]()

### Error Handling

The task implements robust error handling for common LLM response issues:

- **Invalid entity indices**: Relations referencing non-existent entities are filtered out
- **Malformed JSON**: Parse errors are caught and invalid responses are skipped  
- **Missing required fields**: Relations without `dep`, `dest`, or `relation` are rejected

Sources: [spacy_llm/tests/tasks/test_rel.py:252-270]()

## Initialization and Label Management

### Dynamic Label Discovery

The task supports automatic label discovery from training examples:

```python
def _extract_labels_from_example(self, example: Example) -> List[str]:
    rels: List[RelationItem] = example.reference._.rel
    return [rel.relation for rel in rels]
```

This allows the task to infer relationship types from annotated examples when labels are not explicitly provided.

Sources: [spacy_llm/tasks/rel/task.py:176-178](), [spacy_llm/tests/tasks/test_rel.py:188-198]()

### Extension Registration

The task automatically registers the `rel` extension on `Doc` objects:

```python
def initialize(self, get_examples: Callable[[], Iterable["Example"]], nlp: Language, labels: List[str] = [], n_prompt_examples: int = 0) -> None:
    self._check_extension(self._field)
    # ... initialization logic
```

Sources: [spacy_llm/tasks/rel/task.py:152-165](), [spacy_llm/tasks/builtin_task.py:267-273]()

## Testing and Validation

The REL task includes comprehensive test coverage:

- **Configuration loading**: Tests verify proper task instantiation from config
- **External API integration**: Tests validate end-to-end functionality with real LLMs
- **Error handling**: Tests ensure robust handling of malformed responses
- **Serialization**: Tests verify proper saving/loading of task state

Sources: [spacy_llm/tests/tasks/test_rel.py:114-153](), [spacy_llm/tests/tasks/test_rel.py:201-237]()

---

# Page: Span Categorization and Other Tasks

# Span Categorization and Other Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tests/tasks/test_lemma.py](spacy_llm/tests/tasks/test_lemma.py)
- [spacy_llm/tests/tasks/test_spancat.py](spacy_llm/tests/tasks/test_spancat.py)
- [spacy_llm/tests/tasks/test_summarization.py](spacy_llm/tests/tasks/test_summarization.py)

</details>



This document covers the specialized NLP tasks in spacy-llm beyond the core NER and text classification tasks. This includes span categorization for overlapping entity detection, text summarization, lemmatization, and other domain-specific tasks. For information about NER and text classification, see [Named Entity Recognition and Text Classification](#4.1). For relation extraction, see [Relation Extraction](#4.3).

## Overview

The tasks covered in this section extend spacy-llm's capabilities into specialized NLP domains:

- **Span Categorization**: Identifies overlapping named entities and categories within text
- **Summarization**: Generates concise summaries of input text with configurable length limits
- **Lemmatization**: Determines the base form of words using LLM reasoning
- **Translation**: Translates text between languages (implementation varies by provider)

These tasks follow the same architectural patterns as core tasks but provide specialized functionality for specific use cases.

## Task Architecture and Output Integration

```mermaid
graph TB
    subgraph "Specialized Tasks"
        A[SpanCatTask] 
        B[SummarizationTask]
        C[LemmaTask] 
        D[TranslationTask]
    end
    
    subgraph "spaCy Doc Integration"
        E["doc.spans['sc']"]
        F["doc._.summary"]
        G["token.lemma_"]
        H["doc._.translation"]
    end
    
    subgraph "Task Features"
        I["make_spancat_task_v3"]
        J["make_summarization_task"]
        K["make_lemma_task"]
        L["make_translation_task"]
    end
    
    subgraph "Configuration"
        M["@llm_tasks registry"]
        N["spacy.SpanCat.v3"]
        O["spacy.Summarization.v1"]
        P["spacy.Lemma.v1"]
        Q["spacy.Translation.v1"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    I --> A
    J --> B
    K --> C
    L --> D
    
    M --> N
    M --> O
    M --> P
    M --> Q
    
    N --> I
    O --> J
    P --> K
    Q --> L
```

Sources: [spacy_llm/tests/tasks/test_spancat.py:14-18](), [spacy_llm/tests/tasks/test_summarization.py:14](), [spacy_llm/tests/tasks/test_lemma.py:14]()

## Span Categorization

The SpanCat task identifies overlapping entities and categories within text, extending beyond traditional NER by allowing entities to overlap and providing more flexible categorization.

### Core Features

The SpanCat task supports several advanced features:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| Overlapping Spans | Entities can overlap spatially | Built-in support |
| Label Normalization | Normalize LLM output labels | `normalizer` parameter |
| Alignment Modes | Handle misaligned spans | `alignment_mode: strict/contract/expand` |
| Case Sensitivity | Control case-sensitive matching | `case_sensitive_matching` |
| Few-shot Examples | Provide training examples | `examples` parameter |

### Configuration Example

```python
[components.llm.task]
@llm_tasks = "spacy.SpanCat.v3"
labels = ["PER", "ORG", "LOC", "DESTINATION"]

[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "spancat_examples.yml"

[components.llm.task.normalizer]
@misc = "spacy.LowercaseNormalizer.v1"
```

### Span Alignment and Matching

```mermaid
graph TD
    subgraph "LLM Response Processing"
        A["Raw LLM Response"]
        B["find_substrings"]
        C["Alignment Mode"]
    end
    
    subgraph "Alignment Strategies"
        D["strict: Exact match required"]
        E["contract: Shrink to token boundaries"]
        F["expand: Extend to token boundaries"]
    end
    
    subgraph "Output Integration"
        G["Span Objects"]
        H["doc.spans['sc']"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E 
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
```

Sources: [spacy_llm/tests/tasks/test_spancat.py:215-223](), [spacy_llm/tests/tasks/test_spancat.py:338-387]()

### Response Parsing

The SpanCat task expects LLM responses in a specific format:

```
1. Entity Text | True | LABEL | explanation
2. Non-entity | False | ==NONE== | explanation
```

The task handles overlapping entities by preserving all valid spans that can be aligned to the original text.

Sources: [spacy_llm/tests/tasks/test_spancat.py:227-262]()

## Summarization

The Summarization task generates concise summaries of input text with configurable length constraints.

### Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_n_words` | int | Maximum words in summary | None |
| `field` | str | Doc extension field name | "summary" |
| `examples` | List | Few-shot examples | [] |
| `template` | str | Custom Jinja2 template | Built-in |

### Configuration Example

```python
[components.llm.task]
@llm_tasks = "spacy.Summarization.v1"
max_n_words = 20
field = "summary"

[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "summarization_examples.yml"
```

### Template Structure

The default template includes word count constraints and few-shot examples:

```jinja2
You are an expert summarization system. Your task is to accept Text as input and summarize the Text in a concise way.
The summary must not, under any circumstances, contain more than {{ max_n_words }} words.
{% if examples %}
Below are some examples (only use these as a guide):
{% for example in examples %}
Text: {{ example.text }}
Summary: {{ example.summary }}
{% endfor %}
{% endif %}
Here is the Text that needs to be summarized:
{{ text }}
Summary:
```

Sources: [spacy_llm/tests/tasks/test_summarization.py:246-268](), [spacy_llm/tests/tasks/test_summarization.py:279-336]()

## Lemmatization

The Lemmatization task determines the base form (lemma) of each token using LLM reasoning, particularly useful for languages or domains where traditional lemmatizers are inadequate.

### Output Format

The task expects LLM responses in the format:

```
Word1: Lemma1
Word2: Lemma2
Word3: Lemma3
```

Each token's lemma is assigned to the `token.lemma_` attribute in the processed document.

### Configuration Example

```python
[components.llm.task]
@llm_tasks = "spacy.Lemma.v1"

[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "lemma_examples.yml"
```

### Contraction Handling

The lemmatization task explicitly handles contractions by treating them as separate tokens:

```
I: I
'm: be
buying: buy
ice: ice
cream: cream
```

Sources: [spacy_llm/tests/tasks/test_lemma.py:191-223](), [spacy_llm/tests/tasks/test_lemma.py:234-326]()

## Task Initialization and Examples

```mermaid
graph TD
    subgraph "Initialization Process"
        A["nlp.initialize()"]
        B["n_prompt_examples parameter"]
        C["Training Examples"]
    end
    
    subgraph "Example Selection"
        D["n_prompt_examples = -1: Use all"]
        E["n_prompt_examples = 0: Use none"] 
        F["n_prompt_examples = N: Use N examples"]
    end
    
    subgraph "Task Integration"
        G["task._prompt_examples"]
        H["Few-shot Prompt Generation"]
        I["Template Rendering"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    H --> I
```

Sources: [spacy_llm/tests/tasks/test_spancat.py:557-603](), [spacy_llm/tests/tasks/test_lemma.py:347-379]()

## Common Configuration Patterns

All specialized tasks share common configuration patterns:

### External Templates

```python
[components.llm.task.template]
@misc = "spacy.FileReader.v1"
path = "custom_template.jinja2"
```

### Few-shot Examples

```python
[components.llm.task.examples]
@misc = "spacy.FewShotReader.v1"
path = "examples.yml"  # Supports .yml, .json, .jsonl
```

### Sharding Support

All tasks implement `ShardingLLMTask` for handling large documents:

```python
with pytest.warns(UserWarning, match="Task supports sharding"):
    nlp = assemble_from_config(config)
```

Sources: [spacy_llm/tests/tasks/test_spancat.py:91-122](), [spacy_llm/tests/tasks/test_summarization.py:69-93](), [spacy_llm/tests/tasks/test_lemma.py:88-111]()

## Task Serialization

All specialized tasks support serialization for model persistence:

```python
# Save model
nlp.to_disk(path)

# Load model  
nlp2 = spacy.load(path)

# Byte-level serialization
bytes_data = nlp.to_bytes()
nlp2.from_bytes(bytes_data)
```

The serialization preserves task-specific state including label mappings, prompt examples, and configuration parameters.

Sources: [spacy_llm/tests/tasks/test_spancat.py:605-626](), [spacy_llm/tests/tasks/test_summarization.py:356-376](), [spacy_llm/tests/tasks/test_lemma.py:173-188]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/models/hf/__init__.py](spacy_llm/models/hf/__init__.py)
- [spacy_llm/models/hf/mistral.py](spacy_llm/models/hf/mistral.py)
- [spacy_llm/models/rest/anthropic/model.py](spacy_llm/models/rest/anthropic/model.py)
- [spacy_llm/models/rest/azure/model.py](spacy_llm/models/rest/azure/model.py)
- [spacy_llm/models/rest/base.py](spacy_llm/models/rest/base.py)
- [spacy_llm/models/rest/cohere/model.py](spacy_llm/models/rest/cohere/model.py)
- [spacy_llm/models/rest/noop/model.py](spacy_llm/models/rest/noop/model.py)
- [spacy_llm/models/rest/openai/model.py](spacy_llm/models/rest/openai/model.py)
- [spacy_llm/models/rest/palm/__init__.py](spacy_llm/models/rest/palm/__init__.py)
- [spacy_llm/models/rest/palm/model.py](spacy_llm/models/rest/palm/model.py)
- [spacy_llm/tests/models/test_anthropic.py](spacy_llm/tests/models/test_anthropic.py)
- [spacy_llm/tests/models/test_hf.py](spacy_llm/tests/models/test_hf.py)
- [spacy_llm/tests/models/test_mistral.py](spacy_llm/tests/models/test_mistral.py)

</details>



This document covers the model system in spacy-llm, which provides integrations with various Large Language Model providers. The model system abstracts different LLM APIs and local models behind a common interface, enabling seamless switching between providers while maintaining consistent behavior for tasks.

For detailed information about specific model types, see [REST API Models](#5.1), [HuggingFace Models](#5.2), and [LangChain Integration](#5.3). For information about how models work with tasks, see [Model System](#3.3).

## Model System Architecture

The model system is built on a hierarchical class structure that provides common functionality while allowing provider-specific implementations.

### Model Class Hierarchy

```mermaid
graph TD
    subgraph "Abstract Base Classes"
        A[REST] --> A1["__call__()"]
        A --> A2["credentials"]
        A --> A3["_verify_auth()"]
        A --> A4["context_length"]
        A --> A5["retry()"]
        
        B[HuggingFace] --> B1["init_model()"]
        B --> B2["__call__()"]
        B --> B3["hf_account"]
        B --> B4["context_length"]
    end
    
    subgraph "REST API Providers"
        C[OpenAI] --> A
        D[Anthropic] --> A
        E[Cohere] --> A
        F[PaLM] --> A
        G[AzureOpenAI] --> A
        H[NoOpModel] --> A
    end
    
    subgraph "HuggingFace Providers"
        I[Mistral] --> B
        J[Llama2] --> B
        K[Falcon] --> B
        L[Dolly] --> B
        M[OpenLlama] --> B
        N[StableLM] --> B
    end
    
    subgraph "Protocol Implementation"
        O["PromptExecutorType"]
        P["ModelWithContextLength"]
        
        A -.-> O
        B -.-> O
        A -.-> P
        B -.-> P
    end
```

Sources: [spacy_llm/models/rest/base.py:19-161](), [spacy_llm/models/hf/mistral.py:10-90](), [spacy_llm/models/hf/__init__.py:1-17]()

### Model Provider Ecosystem

```mermaid
graph TB
    subgraph "REST API Models"
        A["OpenAI"] --> A1["gpt-4, gpt-3.5-turbo, text-davinci-003"]
        B["Anthropic"] --> B1["claude-2, claude-instant-1, claude-1"]
        C["Cohere"] --> C1["command, command-light"]
        D["PaLM"] --> D1["text-bison-001, chat-bison-001"]
        E["AzureOpenAI"] --> E1["Azure-hosted OpenAI models"]
        F["NoOpModel"] --> F1["Testing and development"]
    end
    
    subgraph "HuggingFace Models"
        G["Mistral"] --> G1["Mistral-7B-v0.1, Mistral-7B-Instruct-v0.1"]
        H["Llama2"] --> H1["Llama-2-7b-hf, Llama-2-13b-hf, Llama-2-70b-hf"]
        I["Falcon"] --> I1["falcon-7b, falcon-40b, falcon-7b-instruct"]
        J["Dolly"] --> J1["dolly-v2-3b, dolly-v2-7b, dolly-v2-12b"]
        K["OpenLlama"] --> K1["open_llama_3b, open_llama_7b, open_llama_13b"]
        L["StableLM"] --> L1["stablelm-tuned-alpha-3b, stablelm-tuned-alpha-7b"]
    end
    
    subgraph "Authentication & Config"
        M["Environment Variables"] --> M1["OPENAI_API_KEY, ANTHROPIC_API_KEY, CO_API_KEY"]
        N["Configuration"] --> N1["config_init, config_run, context_length"]
        O["Registry System"] --> O1["@llm_models decorators"]
    end
    
    A --> M
    B --> M
    C --> M
    D --> M
    E --> M
    
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    
    A --> O
    B --> O
    C --> O
    D --> O
    E --> O
    G --> O
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
```

Sources: [spacy_llm/models/rest/openai/model.py:148-173](), [spacy_llm/models/rest/anthropic/model.py:120-140](), [spacy_llm/models/rest/cohere/model.py:124-130](), [spacy_llm/models/hf/__init__.py:9-17](), [spacy_llm/models/hf/mistral.py:92-107]()

## Model Provider Types

### REST API Models

REST API models connect to cloud-based LLM services through HTTP APIs. All REST models inherit from the `REST` base class which provides:

- **Retry Logic**: Exponential backoff for rate limiting and temporary failures
- **Authentication**: API key management through environment variables
- **Error Handling**: Consistent error handling across providers
- **Context Length**: Automatic context length detection per model

| Provider | Environment Variable | Supported Models | Context Lengths |
|----------|---------------------|------------------|-----------------|
| OpenAI | `OPENAI_API_KEY` | GPT-4, GPT-3.5, text-davinci | 4K-32K tokens |
| Anthropic | `ANTHROPIC_API_KEY` | Claude-2, Claude-instant | 100K tokens |
| Cohere | `CO_API_KEY` | Command, Command-light | 4K tokens |
| PaLM | `PALM_API_KEY` | text-bison, chat-bison | 8K tokens |
| Azure OpenAI | `AZURE_OPENAI_KEY` | Azure-hosted OpenAI | 4K-32K tokens |

Sources: [spacy_llm/models/rest/base.py:22-68](), [spacy_llm/models/rest/openai/model.py:20-39](), [spacy_llm/models/rest/anthropic/model.py:26-38]()

### Local HuggingFace Models

HuggingFace models run locally using the Transformers library. They provide:

- **Device Management**: Automatic GPU/CPU placement with device mapping
- **Memory Optimization**: Support for quantization and efficient loading
- **Generation Control**: Fine-grained control over text generation parameters
- **Model Variants**: Support for base and instruction-tuned variants

The `HuggingFace` base class handles common functionality like tokenization, device management, and generation configuration.

Sources: [spacy_llm/models/hf/mistral.py:10-51](), [spacy_llm/tests/models/test_hf.py:24-51]()

### NoOp Models

The `NoOpModel` is used for testing and development. It provides a consistent interface without making actual API calls, returning empty responses with simulated latency.

Sources: [spacy_llm/models/rest/noop/model.py:10-41]()

## Common Model Interface

All models implement the `PromptExecutorType` protocol, providing a consistent interface regardless of the underlying provider:

### Core Methods

```mermaid
graph LR
    A["Model Instance"] --> B["__call__(prompts)"]
    B --> C["Iterable[Iterable[str]]"]
    
    A --> D["context_length"]
    D --> E["Optional[int]"]
    
    A --> F["credentials"]
    F --> G["Dict[str, str]"]
    
    A --> H["_verify_auth()"]
    H --> I["None"]
    
    subgraph "Input Format"
        J["prompts: Iterable[Iterable[str]]"]
        J --> K["Documents"]
        K --> L["Prompts per document"]
    end
    
    subgraph "Output Format"
        M["responses: Iterable[Iterable[str]]"]
        M --> N["Documents"]
        N --> O["Responses per prompt"]
    end
    
    B --> J
    C --> M
```

Sources: [spacy_llm/models/rest/base.py:71-75](), [spacy_llm/models/rest/anthropic/model.py:53-117]()

## Context Length Management

Models provide context length information to enable document sharding when inputs exceed model limits:

### Context Length Resolution

```mermaid
graph TD
    A["context_length Property"] --> B{"_context_length set?"}
    B -->|Yes| C["Return _context_length"]
    B -->|No| D["_get_context_lengths()"]
    D --> E["Static model mappings"]
    E --> F["Return length for model name"]
    F --> G{"Found?"}
    G -->|Yes| H["Return context length"]
    G -->|No| I["Return None"]
    
    subgraph "Static Mappings"
        J["OpenAI: gpt-4 -> 8192"]
        K["Anthropic: claude-2 -> 100000"]
        L["Cohere: command -> 4096"]
        M["HuggingFace: mistral -> 8000"]
    end
    
    E --> J
    E --> K
    E --> L
    E --> M
```

Sources: [spacy_llm/models/rest/base.py:84-93](), [spacy_llm/models/rest/openai/model.py:148-173](), [spacy_llm/models/rest/anthropic/model.py:120-140]()

## Authentication and Configuration

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Model as "Model Class"
    participant Env as "Environment"
    participant API as "External API"
    
    User->>Model: Initialize model
    Model->>Env: Check environment variables
    Env-->>Model: API keys
    Model->>Model: Set credentials
    Model->>API: _verify_auth()
    API-->>Model: Validation response
    alt Authentication successful
        Model-->>User: Model ready
    else Authentication failed
        Model-->>User: Warning/Error
    end
```

### Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `strict` | `bool` | Raise errors vs. return error responses | `True` |
| `max_tries` | `int` | Maximum API retry attempts | `5` |
| `interval` | `float` | Base retry interval in seconds | `1.0` |
| `max_request_time` | `float` | Request timeout in seconds | `30` |
| `context_length` | `Optional[int]` | Override context length | `None` |

Sources: [spacy_llm/models/rest/base.py:22-68](), [spacy_llm/models/rest/openai/model.py:41-69](), [spacy_llm/models/rest/anthropic/model.py:40-51]()

## Model Execution Flow

```mermaid
sequenceDiagram
    participant Task
    participant Model
    participant Cache as "Cache System"
    participant API as "External API"
    
    Task->>Model: __call__(prompts)
    
    loop For each document
        Model->>Model: Convert prompts to API format
        
        alt REST API Model
            loop For each prompt (if no batching)
                Model->>API: HTTP POST request
                API-->>Model: JSON response
            end
        else HuggingFace Model
            Model->>Model: Tokenize inputs
            Model->>Model: Generate with model
            Model->>Model: Decode outputs
        end
        
        Model->>Model: Parse and format responses
    end
    
    Model-->>Task: Formatted responses
```

Sources: [spacy_llm/models/rest/anthropic/model.py:53-117](), [spacy_llm/models/hf/mistral.py:57-89]()

## Error Handling and Resilience

### REST Model Error Handling

REST models implement comprehensive error handling:

- **Rate Limiting**: Automatic retry with exponential backoff for 429 errors
- **Network Issues**: Retry on connection timeouts and service unavailable errors  
- **API Errors**: Specific error messages for authentication and model availability issues
- **Strict Mode**: Configurable behavior for malformed responses

### Provider-Specific Error Handling

| Provider | Special Handling |
|----------|------------------|
| Cohere | Detects "blocked" content violations |
| PaLM | Handles safety filter responses |
| Anthropic | Model availability validation |
| OpenAI | Model existence verification |

Sources: [spacy_llm/models/rest/base.py:106-160](), [spacy_llm/models/rest/cohere/model.py:68-84](), [spacy_llm/models/rest/palm/model.py:78-87]()

---

# Page: REST API Models

# REST API Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/models/rest/anthropic/model.py](spacy_llm/models/rest/anthropic/model.py)
- [spacy_llm/models/rest/anthropic/registry.py](spacy_llm/models/rest/anthropic/registry.py)
- [spacy_llm/models/rest/azure/model.py](spacy_llm/models/rest/azure/model.py)
- [spacy_llm/models/rest/base.py](spacy_llm/models/rest/base.py)
- [spacy_llm/models/rest/cohere/model.py](spacy_llm/models/rest/cohere/model.py)
- [spacy_llm/models/rest/cohere/registry.py](spacy_llm/models/rest/cohere/registry.py)
- [spacy_llm/models/rest/noop/model.py](spacy_llm/models/rest/noop/model.py)
- [spacy_llm/models/rest/openai/model.py](spacy_llm/models/rest/openai/model.py)
- [spacy_llm/models/rest/openai/registry.py](spacy_llm/models/rest/openai/registry.py)
- [spacy_llm/models/rest/palm/__init__.py](spacy_llm/models/rest/palm/__init__.py)
- [spacy_llm/models/rest/palm/model.py](spacy_llm/models/rest/palm/model.py)
- [spacy_llm/models/rest/palm/registry.py](spacy_llm/models/rest/palm/registry.py)
- [spacy_llm/tests/models/test_anthropic.py](spacy_llm/tests/models/test_anthropic.py)
- [spacy_llm/tests/models/test_palm.py](spacy_llm/tests/models/test_palm.py)
- [spacy_llm/tests/models/test_rest.py](spacy_llm/tests/models/test_rest.py)

</details>



This document covers the REST API-based model integrations in spacy-llm, which enable communication with cloud-based LLM providers through HTTP APIs. These models provide access to external LLM services like OpenAI, Anthropic, Cohere, Google PaLM, and Azure OpenAI.

For information about local model integrations, see [HuggingFace Models](#5.2). For LangChain-based integrations, see [LangChain Integration](#5.3).

## Architecture Overview

REST API models in spacy-llm follow a common architecture pattern built around the `REST` base class. All provider-specific implementations inherit from this base and implement standardized interfaces for authentication, request handling, and response parsing.

```mermaid
graph TB
    subgraph "REST Base Infrastructure"
        A[REST] --> B["credentials @property"]
        A --> C["__call__()"]
        A --> D["_verify_auth()"]
        A --> E["retry()"]
        A --> F["_get_context_lengths()"]
    end
    
    subgraph "Provider Implementations"
        G[OpenAI] --> A
        H[Anthropic] --> A
        I[AzureOpenAI] --> A
        J[Cohere] --> A
        K[PaLM] --> A
        L[NoOpModel] --> A
    end
    
    subgraph "Registry Integration"
        M["@registry.llm_models"] --> G
        M --> H
        M --> I
        M --> J
        M --> K
        M --> L
    end
    
    subgraph "Configuration Support"
        N["Factory Functions"] --> O["Model Instances"]
        P["Config Validation"] --> O
        Q["Context Length Management"] --> O
    end
    
    M --> N
    G --> O
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
```

**REST API Model Architecture**

Sources: [spacy_llm/models/rest/base.py:19-161](), [spacy_llm/models/rest/openai/model.py:18-174](), [spacy_llm/models/rest/anthropic/model.py:26-141]()

## Base REST Implementation

The `REST` class provides common functionality for all REST API-based models, including authentication management, retry logic, and error handling.

```mermaid
graph TB
    subgraph "REST Base Class"
        A["REST.__init__()"] --> B["name: str"]
        A --> C["endpoint: str"]
        A --> D["config: Dict[Any, Any]"]
        A --> E["strict: bool"]
        A --> F["max_tries: int"]
        A --> G["interval: float"]
        A --> H["max_request_time: float"]
        A --> I["context_length: Optional[int]"]
    end
    
    subgraph "Authentication Flow"
        J["credentials @property"] --> K["Environment Variables"]
        K --> L["API Keys"]
        L --> M["Headers/Auth Info"]
        M --> N["_verify_auth()"]
    end
    
    subgraph "Request Processing"
        O["__call__()"] --> P["prompts: Iterable[Iterable[str]]"]
        P --> Q["Provider-specific formatting"]
        Q --> R["retry() method"]
        R --> S["HTTP Request"]
        S --> T["Response Processing"]
        T --> U["Iterable[Iterable[str]]"]
    end
    
    subgraph "Error Handling"
        V["_HTTPRetryErrorCodes"] --> W["TOO_MANY_REQUESTS: 429"]
        V --> X["SERVICE_UNAVAILABLE: 503"]
        W --> R
        X --> R
    end
    
    A --> J
    N --> O
    R --> V
```

**REST Base Class Structure**

The base class defines several key constants and abstract methods:

| Constant | Default Value | Purpose |
|----------|---------------|---------|
| `DEFAULT_STRICT` | `True` | Error handling mode |
| `DEFAULT_MAX_TRIES` | `5` | Retry attempts |
| `DEFAULT_INTERVAL` | `1.0` | Initial retry interval |
| `DEFAULT_MAX_REQUEST_TIME` | `30` | Request timeout |

Sources: [spacy_llm/models/rest/base.py:22-26](), [spacy_llm/models/rest/base.py:106-161]()

## Provider-Specific Implementations

### OpenAI Integration

The OpenAI integration supports both chat and completion endpoints, with automatic model verification and comprehensive error handling.

```mermaid
graph TB
    subgraph "OpenAI Class Structure"
        A["OpenAI"] --> B["credentials @property"]
        A --> C["_verify_auth()"]
        A --> D["__call__()"]
        A --> E["_get_context_lengths()"]
    end
    
    subgraph "Endpoint Types"
        F["Endpoints.CHAT"] --> G["https://api.openai.com/v1/chat/completions"]
        F["Endpoints.NON_CHAT"] --> H["https://api.openai.com/v1/completions"]
    end
    
    subgraph "Authentication"
        I["OPENAI_API_KEY"] --> J["Environment Variable"]
        K["OPENAI_API_ORG"] --> L["Optional Organization"]
        J --> M["Bearer Token"]
        L --> N["OpenAI-Organization Header"]
    end
    
    subgraph "Supported Models"
        O["GPT-4 Models"] --> P["gpt-4, gpt-4-32k, gpt-4-0314"]
        Q["GPT-3.5 Models"] --> R["gpt-3.5-turbo, gpt-3.5-turbo-16k"]
        S["Legacy Models"] --> T["text-davinci-003, code-davinci-002"]
    end
    
    B --> I
    B --> K
    C --> U["Model Verification via /v1/models"]
    D --> F
    E --> O
    E --> Q
    E --> S
```

**OpenAI Integration Architecture**

The OpenAI integration provides extensive model support through registry functions:

- **GPT-4 variants**: Multiple versions including 32k context models
- **GPT-3.5 variants**: Chat and instruct models with different context lengths
- **Legacy models**: Davinci, Curie, Babbage, and Ada models

Sources: [spacy_llm/models/rest/openai/model.py:13-174](), [spacy_llm/models/rest/openai/registry.py:25-587]()

### Anthropic Integration

The Anthropic integration provides access to Claude models through their completion API.

```mermaid
graph TB
    subgraph "Anthropic Class Structure"
        A["Anthropic"] --> B["credentials @property"]
        A --> C["_verify_auth()"]
        A --> D["__call__()"]
        A --> E["_get_context_lengths()"]
    end
    
    subgraph "System Prompts"
        F["SystemPrompt.HUMAN"] --> G["\n\nHuman:"]
        F["SystemPrompt.ASST"] --> H["\n\nAssistant:"]
    end
    
    subgraph "Authentication"
        I["ANTHROPIC_API_KEY"] --> J["Environment Variable"]
        J --> K["X-API-Key Header"]
    end
    
    subgraph "Supported Models"
        L["Claude-2 Models"] --> M["claude-2, claude-2-100k"]
        N["Claude-1 Models"] --> O["claude-1, claude-1-100k, claude-1.3"]
        P["Claude Instant"] --> Q["claude-instant-1, claude-instant-1.1"]
    end
    
    subgraph "Request Format"
        R["Prompt Template"] --> S["{SystemPrompt.HUMAN} {prompt}{SystemPrompt.ASST}"]
        D --> R
    end
    
    B --> I
    D --> F
    E --> L
    E --> N
    E --> P
```

**Anthropic Integration Architecture**

All Claude models use a consistent 100,000 token context length and require specific prompt formatting with Human/Assistant markers.

Sources: [spacy_llm/models/rest/anthropic/model.py:13-141](), [spacy_llm/models/rest/anthropic/registry.py:10-509]()

### Azure OpenAI Integration

The Azure OpenAI integration extends the base functionality to work with Azure-hosted OpenAI models.

```mermaid
graph TB
    subgraph "AzureOpenAI Class Structure"
        A["AzureOpenAI"] --> B["deployment_name: str"]
        A --> C["api_version: str"]
        A --> D["model_type: ModelType"]
        A --> E["endpoint @property"]
    end
    
    subgraph "Model Types"
        F["ModelType.COMPLETION"] --> G["completions"]
        F["ModelType.CHAT"] --> H["chat"]
    end
    
    subgraph "Endpoint Construction"
        I["Base URL"] --> J["{endpoint}/openai/deployments/{deployment_name}/"]
        J --> K["completions OR chat/completions"]
        E --> I
        D --> K
    end
    
    subgraph "Authentication"
        L["AZURE_OPENAI_KEY"] --> M["Environment Variable"]
        M --> N["api-key Header"]
    end
    
    subgraph "API Parameters"
        O["api-version"] --> P["2023-05-15 (default)"]
        Q["Query Parameters"] --> O
    end
    
    A --> F
    A --> L
    E --> Q
```

**Azure OpenAI Integration Architecture**

Sources: [spacy_llm/models/rest/azure/model.py:18-183]()

## Registry System Integration

All REST API models are registered through the spaCy registry system, enabling declarative configuration and dynamic loading.

```mermaid
graph TB
    subgraph "Registry Functions"
        A["@registry.llm_models"] --> B["Factory Function"]
        B --> C["Configuration Parameters"]
        C --> D["Model Instance"]
    end
    
    subgraph "Common Parameters"
        E["config: Dict[Any, Any]"] --> F["API-specific settings"]
        G["name: str"] --> H["Model identifier"]
        I["strict: bool"] --> J["Error handling mode"]
        K["max_tries: int"] --> L["Retry attempts"]
        M["interval: float"] --> N["Retry interval"]
        O["max_request_time: float"] --> P["Request timeout"]
        Q["context_length: Optional[int]"] --> R["Override context length"]
    end
    
    subgraph "Registry Entries"
        S["spacy.GPT-4.v3"] --> T["OpenAI GPT-4"]
        U["spacy.Claude-2.v2"] --> V["Anthropic Claude-2"]
        W["spacy.Command.v2"] --> X["Cohere Command"]
        Y["spacy.PaLM.v2"] --> Z["Google PaLM"]
        AA["spacy.Azure.v1"] --> BB["Azure OpenAI"]
    end
    
    B --> E
    B --> G
    B --> I
    B --> K
    B --> M
    B --> O
    B --> Q
    
    A --> S
    A --> U
    A --> W
    A --> Y
    A --> AA
```

**Registry System for REST Models**

Sources: [spacy_llm/models/rest/openai/registry.py:25-56](), [spacy_llm/models/rest/anthropic/registry.py:10-44](), [spacy_llm/models/rest/cohere/registry.py:10-44]()

## Error Handling and Retry Logic

REST API models implement sophisticated error handling and retry mechanisms to handle network issues and rate limits.

```mermaid
sequenceDiagram
    participant Client
    participant REST as "REST.retry()"
    participant API as "External API"
    participant Handler as "Error Handler"
    
    Client->>REST: Request with prompts
    REST->>API: HTTP Request (attempt 1)
    
    alt Success
        API-->>REST: 200 OK
        REST-->>Client: Response
    else Rate Limited
        API-->>REST: 429 Too Many Requests
        REST->>REST: Wait interval (1.0s)
        REST->>API: HTTP Request (attempt 2)
        REST->>REST: Double interval (2.0s)
        REST->>API: HTTP Request (attempt 3)
        API-->>REST: 200 OK
        REST-->>Client: Response
    else Service Unavailable
        API-->>REST: 503 Service Unavailable
        REST->>REST: Exponential backoff
        REST->>API: Retry with increased interval
    else Authentication Error
        API-->>REST: 401/403 Error
        REST->>Handler: Process auth error
        Handler-->>Client: ValueError with details
    else Timeout
        API--xREST: Timeout
        REST->>REST: Check max_tries
        alt More tries available
            REST->>API: Retry request
        else Max tries exceeded
            REST->>Handler: TimeoutError
            Handler-->>Client: TimeoutError
        end
    end
```

**Error Handling and Retry Flow**

### Error Types and Handling

| Error Type | HTTP Code | Handling Strategy |
|------------|-----------|-------------------|
| Rate Limiting | 429 | Exponential backoff retry |
| Service Unavailable | 503 | Exponential backoff retry |
| Authentication | 401/403 | Immediate failure with warning |
| Invalid Model | 404 | Model verification failure |
| Timeout | N/A | Retry up to `max_tries` |
| Malformed Response | 200 | Strict mode: error, Non-strict: pass through |

Sources: [spacy_llm/models/rest/base.py:106-161](), [spacy_llm/models/rest/openai/model.py:41-69](), [spacy_llm/models/rest/anthropic/model.py:40-51]()

## Context Length Management

REST API models provide context length information to support document sharding when prompts exceed model limits.

```mermaid
graph TB
    subgraph "Context Length Sources"
        A["Model-specific Defaults"] --> B["_get_context_lengths()"]
        C["User Override"] --> D["context_length parameter"]
        E["Registry Configuration"] --> D
    end
    
    subgraph "Context Length Resolution"
        F["context_length @property"] --> G["User override available?"]
        G -->|Yes| H["Return user override"]
        G -->|No| I["Check model defaults"]
        I --> J["Return default or None"]
    end
    
    subgraph "Model Context Lengths"
        K["OpenAI Models"] --> L["GPT-4: 8192/32768"]
        K --> M["GPT-3.5: 4097/16385"]
        N["Anthropic Models"] --> O["All Claude: 100000"]
        P["Cohere Models"] --> Q["Command: 4096"]
        R["PaLM Models"] --> S["Bison: 8192"]
    end
    
    B --> F
    D --> F
    F --> T["Used by Sharding System"]
    
    B --> K
    B --> N
    B --> P
    B --> R
```

**Context Length Management System**

Sources: [spacy_llm/models/rest/base.py:84-93](), [spacy_llm/models/rest/openai/model.py:147-174](), [spacy_llm/models/rest/anthropic/model.py:119-141]()

## Authentication and Environment Variables

Each REST API provider requires specific environment variables for authentication:

| Provider | Environment Variable | Header/Auth Method |
|----------|---------------------|-------------------|
| OpenAI | `OPENAI_API_KEY` | `Authorization: Bearer {key}` |
| OpenAI | `OPENAI_API_ORG` (optional) | `OpenAI-Organization: {org}` |
| Anthropic | `ANTHROPIC_API_KEY` | `X-API-Key: {key}` |
| Azure OpenAI | `AZURE_OPENAI_KEY` | `api-key: {key}` |
| Cohere | `CO_API_KEY` | `Authorization: Bearer {key}` |
| PaLM | `PALM_API_KEY` | URL parameter `key={key}` |

All providers implement authentication verification during initialization, issuing warnings if credentials are missing or invalid.

Sources: [spacy_llm/models/rest/openai/model.py:19-39](), [spacy_llm/models/rest/anthropic/model.py:27-38](), [spacy_llm/models/rest/azure/model.py:60-74](), [spacy_llm/models/rest/cohere/model.py:18-28](), [spacy_llm/models/rest/palm/model.py:19-30]()

---

# Page: HuggingFace Models

# HuggingFace Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/models/hf/__init__.py](spacy_llm/models/hf/__init__.py)
- [spacy_llm/models/hf/base.py](spacy_llm/models/hf/base.py)
- [spacy_llm/models/hf/dolly.py](spacy_llm/models/hf/dolly.py)
- [spacy_llm/models/hf/falcon.py](spacy_llm/models/hf/falcon.py)
- [spacy_llm/models/hf/mistral.py](spacy_llm/models/hf/mistral.py)
- [spacy_llm/models/hf/openllama.py](spacy_llm/models/hf/openllama.py)
- [spacy_llm/models/hf/stablelm.py](spacy_llm/models/hf/stablelm.py)
- [spacy_llm/tests/models/test_dolly.py](spacy_llm/tests/models/test_dolly.py)
- [spacy_llm/tests/models/test_falcon.py](spacy_llm/tests/models/test_falcon.py)
- [spacy_llm/tests/models/test_hf.py](spacy_llm/tests/models/test_hf.py)
- [spacy_llm/tests/models/test_mistral.py](spacy_llm/tests/models/test_mistral.py)
- [spacy_llm/tests/models/test_openllama.py](spacy_llm/tests/models/test_openllama.py)
- [spacy_llm/tests/models/test_stablelm.py](spacy_llm/tests/models/test_stablelm.py)

</details>



This document covers the HuggingFace model integrations within spacy-llm, which enable the use of local transformer models for NLP tasks. These integrations provide an alternative to cloud-based API models by running models locally using the HuggingFace transformers library.

For information about cloud-based API models, see [REST API Models](#5.1). For general model system architecture, see [Model System](#3.3).

## Architecture Overview

The HuggingFace integration follows a class hierarchy pattern where all models inherit from a common `HuggingFace` base class. Each model implementation provides specific configuration and inference logic while maintaining a consistent interface.

### HuggingFace Model Class Hierarchy

```mermaid
classDiagram
    class HuggingFace {
        <<abstract>>
        +MODEL_NAMES: Literal
        +_name: str
        +_context_length: int
        +_config_init: Dict
        +_config_run: Dict
        +_model: Any
        +__init__(name, config_init, config_run, context_length)
        +__call__(prompts)* Iterable[Iterable[str]]
        +init_model()* Any
        +hf_account()* str
        +get_model_names() Tuple[str]
        +context_length() int
        +check_installation()
        +compile_default_configs() Tuple[Dict, Dict]
        +_check_model()
    }

    class Mistral {
        +MODEL_NAMES: "Mistral-7B-v0.1" | "Mistral-7B-Instruct-v0.1"
        +_tokenizer: AutoTokenizer
        +_is_instruct: bool
        +_hf_config_run: GenerationConfig
        +init_model() AutoModelForCausalLM
        +hf_account() "mistralai"
        +__call__(prompts) Iterable[Iterable[str]]
    }

    class Falcon {
        +MODEL_NAMES: "falcon-rw-1b" | "falcon-7b" | "falcon-7b-instruct" | "falcon-40b-instruct"
        +_tokenizer: AutoTokenizer
        +_hf_config_run: GenerationConfig
        +init_model() pipeline
        +hf_account() "tiiuae"
        +compile_default_configs() Tuple[Dict, Dict]
    }

    class Dolly {
        +MODEL_NAMES: "dolly-v2-3b" | "dolly-v2-7b" | "dolly-v2-12b"
        +init_model() pipeline
        +hf_account() "databricks"
        +compile_default_configs() Tuple[Dict, Dict]
    }

    class StableLM {
        +MODEL_NAMES: "stablelm-base-alpha-3b" | "stablelm-base-alpha-7b" | "stablelm-tuned-alpha-3b" | "stablelm-tuned-alpha-7b"
        +_SYSTEM_PROMPT: str
        +_tokenizer: AutoTokenizer
        +_is_tuned: bool
        +init_model() AutoModelForCausalLM
        +hf_account() "stabilityai"
        +compile_default_configs() Tuple[Dict, Dict]
    }

    class OpenLLaMA {
        +MODEL_NAMES: "open_llama_3b" | "open_llama_7b" | "open_llama_7b_v2" | "open_llama_13b"
        +_tokenizer: AutoTokenizer
        +init_model() AutoModelForCausalLM
        +hf_account() "openlm-research"
        +compile_default_configs() Tuple[Dict, Dict]
    }

    HuggingFace <|-- Mistral
    HuggingFace <|-- Falcon
    HuggingFace <|-- Dolly
    HuggingFace <|-- StableLM
    HuggingFace <|-- OpenLLaMA
```

Sources: [spacy_llm/models/hf/base.py:10-160](), [spacy_llm/models/hf/mistral.py:10-27](), [spacy_llm/models/hf/falcon.py:10-28](), [spacy_llm/models/hf/dolly.py:10-11](), [spacy_llm/models/hf/stablelm.py:22-28](), [spacy_llm/models/hf/openllama.py:10-16]()

### Registry Integration Flow

```mermaid
flowchart TD
    A["@registry.llm_models('spacy.Mistral.v1')"] --> B["mistral_hf()"]
    C["@registry.llm_models('spacy.Falcon.v1')"] --> D["falcon_hf()"]
    E["@registry.llm_models('spacy.Dolly.v1')"] --> F["dolly_hf()"]
    G["@registry.llm_models('spacy.StableLM.v1')"] --> H["stablelm_hf()"]
    I["@registry.llm_models('spacy.OpenLLaMA.v1')"] --> J["openllama_hf()"]

    B --> K["Mistral(name, config_init, config_run, context_length=8000)"]
    D --> L["Falcon(name, config_init, config_run, context_length=2048)"]
    F --> M["Dolly(name, config_init, config_run, context_length=2048)"]
    H --> N["StableLM(name, config_init, config_run, context_length=4096)"]
    J --> O["OpenLLaMA(name, config_init, config_run, context_length=2048)"]

    K --> P["HuggingFace.__init__()"]
    L --> P
    M --> P
    N --> P
    O --> P

    P --> Q["init_model()"]
    Q --> R["transformers.AutoModelForCausalLM.from_pretrained()"]
    Q --> S["transformers.pipeline()"]
```

Sources: [spacy_llm/models/hf/mistral.py:92-107](), [spacy_llm/models/hf/falcon.py:77-92](), [spacy_llm/models/hf/dolly.py:54-69](), [spacy_llm/models/hf/stablelm.py:125-144](), [spacy_llm/models/hf/openllama.py:95-110]()

## Supported Models

The following table shows all supported HuggingFace models and their characteristics:

| Model Family | Registry Name | Supported Variants | Context Length | HF Account |
|--------------|---------------|-------------------|----------------|------------|
| Mistral | `spacy.Mistral.v1` | `Mistral-7B-v0.1`, `Mistral-7B-Instruct-v0.1` | 8000 | `mistralai` |
| Falcon | `spacy.Falcon.v1` | `falcon-rw-1b`, `falcon-7b`, `falcon-7b-instruct`, `falcon-40b-instruct` | 2048 | `tiiuae` |
| Dolly | `spacy.Dolly.v1` | `dolly-v2-3b`, `dolly-v2-7b`, `dolly-v2-12b` | 2048 | `databricks` |
| StableLM | `spacy.StableLM.v1` | `stablelm-base-alpha-3b`, `stablelm-base-alpha-7b`, `stablelm-tuned-alpha-3b`, `stablelm-tuned-alpha-7b` | 4096 | `stabilityai` |
| OpenLLaMA | `spacy.OpenLLaMA.v1` | `open_llama_3b`, `open_llama_7b`, `open_llama_7b_v2`, `open_llama_13b` | 2048 | `openlm-research` |

Sources: [spacy_llm/models/hf/__init__.py:1-17](), [spacy_llm/models/hf/mistral.py:11](), [spacy_llm/models/hf/falcon.py:11-13](), [spacy_llm/models/hf/dolly.py:11](), [spacy_llm/models/hf/stablelm.py:23-28](), [spacy_llm/models/hf/openllama.py:11-16]()

## Configuration

HuggingFace models support two types of configuration parameters:

### Initialization Configuration (`config_init`)

Used during model loading and initialization. Common parameters include:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `device` | str | Target device (`"cuda:0"`, `"cpu"`) | `"cuda:0"` (if GPU available) |
| `device_map` | str | Device mapping strategy (`"auto"`) | `"auto"` (if no GPU) |
| `torch_dtype` | str | Data type (`"float16"`, `"bfloat16"`, `"auto"`) | `"bfloat16"` |
| `trust_remote_code` | bool | Allow custom code execution | Model-specific |

### Runtime Configuration (`config_run`)

Used during text generation. Common parameters include:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_new_tokens` | int | Maximum tokens to generate | Model-specific |
| `temperature` | float | Sampling temperature | Model-specific |
| `do_sample` | bool | Enable sampling | Model-specific |
| `pad_token_id` | int | Padding token ID | Tokenizer-specific |

Sources: [spacy_llm/models/hf/base.py:126-153](), [spacy_llm/models/hf/mistral.py:32-36](), [spacy_llm/models/hf/falcon.py:31-38](), [spacy_llm/models/hf/stablelm.py:112-122]()

## Device Management

The HuggingFace integration includes sophisticated device management to handle different hardware configurations:

### Device Configuration Logic

```mermaid
flowchart TD
    A["HuggingFace.__init__()"] --> B{"Has GPU?"}
    B -->|Yes| C["device = 'cuda:0'"]
    B -->|No| D{"Has accelerate?"}
    
    D -->|Yes| E["device_map = 'auto'"]
    D -->|No| F["Raise ValueError"]
    
    G["User config_init"] --> H{"Both device and device_map set?"}
    H -->|Yes| I["Warn and drop device"]
    H -->|No| J{"GPU + device_map set?"}
    J -->|Yes| K["Drop default device"]
    J -->|No| L{"No GPU + device set?"}
    L -->|Yes| M["Drop default device_map"]
    L -->|No| N["Use defaults"]
    
    C --> O["Final config"]
    E --> O
    I --> O
    K --> O
    M --> O
    N --> O
```

Sources: [spacy_llm/models/hf/base.py:40-54](), [spacy_llm/models/hf/base.py:134-151]()

### Torch Data Type Handling

The system automatically converts string-based `torch_dtype` specifications to actual PyTorch data types:

```python
# String specifications are converted to torch types
config_init = {"torch_dtype": "float16"}  # -> torch.float16
config_init = {"torch_dtype": "bfloat16"} # -> torch.bfloat16
config_init = {"torch_dtype": "auto"}     # -> "auto" (unchanged)
```

Sources: [spacy_llm/models/hf/base.py:56-70](), [spacy_llm/tests/models/test_hf.py:56-78]()

## Usage Examples

### Basic Configuration

```toml
[components.llm.model]
@llm_models = "spacy.Mistral.v1"
name = "Mistral-7B-Instruct-v0.1"
```

### Advanced Configuration with Custom Settings

```toml
[components.llm.model]
@llm_models = "spacy.Falcon.v1"
name = "falcon-7b-instruct"

[components.llm.model.config_init]
device = "cuda:0"
torch_dtype = "float16"

[components.llm.model.config_run]
max_new_tokens = 64
temperature = 0.7
do_sample = true
```

Sources: [spacy_llm/tests/models/test_mistral.py:18-36](), [spacy_llm/tests/models/test_falcon.py:19-37]()

## Implementation Patterns

### Two Inference Approaches

HuggingFace models in spacy-llm use two main approaches for text generation:

1. **Direct Model Generation** (Mistral, StableLM, OpenLLaMA):
   - Use `transformers.AutoModelForCausalLM.from_pretrained()`
   - Call `model.generate()` directly
   - Manual tokenization and decoding

2. **Transformers Pipeline** (Falcon, Dolly):
   - Use `transformers.pipeline("text-generation")`
   - Higher-level interface with built-in tokenization

### Model-Specific Customizations

Each model family includes specific customizations:

- **Mistral**: Instruct formatting with `<s>[INST] {prompt} [/INST]` wrapper
- **Falcon**: `trust_remote_code=True` for custom model code
- **Dolly**: Custom instruction pipeline with `trust_remote_code=True`
- **StableLM**: System prompt formatting for tuned variants
- **OpenLLaMA**: Float16 precision by default

Sources: [spacy_llm/models/hf/mistral.py:67-68](), [spacy_llm/models/hf/falcon.py:66-74](), [spacy_llm/models/hf/dolly.py:40-51](), [spacy_llm/models/hf/stablelm.py:29-35](), [spacy_llm/models/hf/openllama.py:84-92]()

### Error Handling and Validation

The system includes comprehensive validation:

- **Model name validation**: Ensures only supported model variants are used
- **Installation checks**: Verifies PyTorch and transformers dependencies
- **Device conflict detection**: Warns about conflicting device configurations
- **Type conversion**: Handles string-to-torch-dtype conversion with error handling

Sources: [spacy_llm/models/hf/base.py:84-89](), [spacy_llm/models/hf/base.py:112-124](), [spacy_llm/models/hf/base.py:40-54](), [spacy_llm/models/hf/base.py:56-70]()

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)
- [spacy_llm/compat.py](spacy_llm/compat.py)
- [spacy_llm/models/langchain/model.py](spacy_llm/models/langchain/model.py)
- [spacy_llm/tests/models/test_langchain.py](spacy_llm/tests/models/test_langchain.py)

</details>



This page documents the LangChain integration in spacy-llm, which enables the use of any LangChain-compatible model within spacy-llm pipelines. This integration provides access to the extensive LangChain ecosystem of model providers and tools.

For information about direct REST API model integrations, see [REST API Models](#5.1). For local HuggingFace model integration, see [HuggingFace Models](#5.2).

## Overview

The LangChain integration serves as a bridge between spacy-llm and the LangChain ecosystem, allowing users to leverage any model supported by LangChain within their spacy-llm pipelines. This integration automatically discovers and registers all available LangChain model classes, making them accessible through spacy-llm's configuration system.

The integration is implemented through the `LangChain` wrapper class that adapts LangChain model interfaces to work with spacy-llm's model protocol. This enables seamless integration while maintaining compatibility with spacy-llm's caching, sharding, and type safety features.

**Sources:** [spacy_llm/models/langchain/model.py:1-185](), [setup.cfg:45-46]()

## Architecture

The LangChain integration follows a wrapper pattern that adapts LangChain models to the spacy-llm model interface:

```mermaid
graph TB
    subgraph "spacy-llm Pipeline"
        A["LLMWrapper"]
        B["Task Instance"]
    end
    
    subgraph "LangChain Integration Layer"
        C["LangChain Class"]
        D["query_langchain Function"]
        E["Model Registration System"]
    end
    
    subgraph "LangChain Ecosystem"
        F["langchain_community.llms.BaseLLM"]
        G["OpenAIChat"]
        H["AzureOpenAI"]
        I["HuggingFacePipeline"]
        J["Anthropic"]
        K["Other LangChain Models"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    
    C -.-> L["Context Length Management"]
    C -.-> M["Error Handling"]
    C -.-> N["Configuration Validation"]
```

**Sources:** [spacy_llm/models/langchain/model.py:14-151]()

## Model Registration and Discovery

The LangChain integration includes an automatic model discovery system that registers all available LangChain model classes:

```mermaid
graph LR
    subgraph "Discovery Process"
        A["LangChain.register_models()"]
        B["get_type_to_cls_dict()"]
        C["langchain_community.llms.__all__"]
    end
    
    subgraph "Registration System"
        D["registry.llm_models"]
        E["Model Factory Functions"]
        F["_langchain_model_maker()"]
    end
    
    subgraph "Available Models"
        G["langchain.OpenAIChat.v1"]
        H["langchain.AzureOpenAI.v1"]
        I["langchain.Anthropic.v1"]
        J["langchain.HuggingFacePipeline.v1"]
        K["Other langchain.*.v1 Models"]
    end
    
    A --> B
    B --> C
    A --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
```

**Sources:** [spacy_llm/models/langchain/model.py:153-171](), [spacy_llm/models/langchain/model.py:76-84](), [spacy_llm/models/langchain/model.py:116-143]()

## Configuration and Usage

### Basic Configuration

LangChain models are configured using the standard spacy-llm configuration system. The model name corresponds to the actual model identifier expected by the LangChain class:

```python
# Configuration structure
model_config = {
    "@llm_models": "langchain.OpenAIChat.v1",
    "name": "gpt-3.5-turbo",
    "config": {"temperature": 0.3},
    "context_length": 4096
}
```

### Model Initialization Parameters

The `LangChain` class accepts the following initialization parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Model identifier passed to LangChain |
| `api` | `str` | LangChain class name (e.g., "OpenAIChat") |
| `config` | `Dict[Any, Any]` | Configuration passed to LangChain model |
| `query` | `Callable` | Custom query function (optional) |
| `context_length` | `Optional[int]` | Context length for sharding support |

**Sources:** [spacy_llm/models/langchain/model.py:15-38](), [spacy_llm/tests/models/test_langchain.py:11-18]()

## Request Processing Flow

The LangChain integration processes requests through a standardized flow that adapts spacy-llm's batch processing to LangChain's model interface:

```mermaid
sequenceDiagram
    participant Pipeline as "spacy-llm Pipeline"
    participant LCWrapper as "LangChain Wrapper"
    participant LCModel as "LangChain Model"
    participant External as "External API/Service"
    
    Pipeline->>LCWrapper: "__call__(prompts)"
    LCWrapper->>LCWrapper: "query(langchain_model, prompts)"
    
    loop "For each document batch"
        LCWrapper->>LCModel: "invoke(prompt)"
        LCModel->>External: "API request"
        External-->>LCModel: "response"
        LCModel-->>LCWrapper: "processed response"
    end
    
    LCWrapper-->>Pipeline: "Iterable[Iterable[Any]]"
```

**Sources:** [spacy_llm/models/langchain/model.py:86-104](), [spacy_llm/models/langchain/model.py:94-104]()

## Model Initialization and Error Handling

The LangChain integration includes robust error handling for model initialization, as different LangChain models expect different parameter names for model identification:

### Dynamic Parameter Resolution

The system attempts multiple common parameter names when initializing LangChain models:

| Parameter Name | Used By |
|----------------|---------|
| `model` | Most OpenAI-based models |
| `model_name` | Some legacy implementations |
| `model_id` | HuggingFace and other providers |

### Error Handling Flow

```mermaid
graph TD
    A["Initialize LangChain Model"]
    B["Try model parameter"]
    C["Try model_name parameter"]
    D["Try model_id parameter"]
    E["Success"]
    F["ValidationError Check"]
    G["ExtraError Analysis"]
    H["Raise Helpful Error"]
    I["Raise Original Error"]
    
    A --> B
    B -->|ValidationError| C
    C -->|ValidationError| D
    D -->|ValidationError| F
    B -->|Success| E
    C -->|Success| E
    D -->|Success| E
    
    F --> G
    G -->|ExtraError + model param| H
    G -->|Other error| I
```

**Sources:** [spacy_llm/models/langchain/model.py:40-75](), [spacy_llm/models/langchain/model.py:52-74]()

## Installation and Dependencies

### Required Dependencies

The LangChain integration requires the `langchain` package as an optional dependency:

```
# Via pip with LangChain support
pip install spacy-llm[langchain]

# Or install LangChain separately
pip install "langchain>=0.1,<0.2"
```

### Compatibility Checking

The integration includes runtime checks for LangChain availability:

```python
# Compatibility check implementation
try:
    import langchain
    import langchain_community
    has_langchain = True
except (ImportError, AttributeError):
    has_langchain = False
```

**Sources:** [setup.cfg:45-46](), [spacy_llm/compat.py:20-28](), [spacy_llm/models/langchain/model.py:107-113]()

## Query System Integration

The LangChain integration provides a registered query function that can be customized or replaced:

### Default Query Implementation

The `spacy.CallLangChain.v1` query function provides basic LangChain model invocation:

```python
@registry.llm_queries("spacy.CallLangChain.v1")
def query_langchain():
    return LangChain.query_langchain
```

### Custom Query Functions

Users can provide custom query functions for specialized LangChain model interactions, enabling advanced features like:
- Custom prompt formatting
- Response post-processing
- Error handling and retries
- Batch optimization

**Sources:** [spacy_llm/models/langchain/model.py:173-184](), [spacy_llm/models/langchain/model.py:117-143]()

## Examples and Testing

### Basic Usage Example

```python
# Pipeline configuration
config = {
    "model": {
        "@llm_models": "langchain.OpenAIChat.v1",
        "name": "gpt-3.5-turbo",
        "config": {"temperature": 0.3}
    },
    "task": {"@llm_tasks": "spacy.NoOp.v1"}
}
```

### Azure OpenAI Example

```python
# Azure OpenAI configuration
config = {
    "model": {
        "@llm_models": "langchain.AzureOpenAI.v1",
        "name": "gpt-35-turbo",
        "config": {
            "deployment_name": "gpt-35-turbo",
            "openai_api_version": "2023-05-15",
            "openai_api_base": "https://explosion.openai.azure.com/"
        }
    },
    "task": {"@llm_tasks": "spacy.NoOp.v1"}
}
```

**Sources:** [spacy_llm/tests/models/test_langchain.py:11-63]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.cfg](setup.cfg)
- [spacy_llm/compat.py](spacy_llm/compat.py)
- [spacy_llm/models/langchain/model.py](spacy_llm/models/langchain/model.py)
- [spacy_llm/tests/models/test_langchain.py](spacy_llm/tests/models/test_langchain.py)
- [usage_examples/README.md](usage_examples/README.md)

</details>



## Purpose and Scope

This document covers the declarative configuration system that enables spacy-llm to integrate with spaCy's pipeline architecture. The configuration system allows users to define LLM pipelines using `.cfg` files rather than imperative Python code, leveraging spaCy's built-in configuration framework and the registry pattern.

For information about individual tasks and models, see [Tasks](#4) and [Models](#5). For details about the registry system implementation, see [Registry System](#3.4).

## Configuration Architecture

The spacy-llm configuration system is built on top of spaCy's configuration framework, which uses the `confection` library for type-safe configuration parsing and dependency injection.

### Configuration Flow

```mermaid
graph TD
    A["config.cfg"] --> B["confection.Config"]
    B --> C["spaCy Registry System"]
    C --> D["Entry Points Resolution"]
    D --> E["spacy_factories"]
    D --> F["spacy_misc"]
    
    E --> G["make_llm factory"]
    F --> H["fewshot_reader"]
    F --> I["file_reader"]
    
    C --> J["@llm_tasks Registry"]
    C --> K["@llm_models Registry"]
    C --> L["@llm_queries Registry"]
    
    J --> M["Task Instance"]
    K --> N["Model Instance"]
    L --> O["Query Function"]
    
    G --> P["LLMWrapper Component"]
    M --> P
    N --> P
    O --> P
```

**Configuration Resolution Process**: This diagram shows how spacy-llm's configuration system resolves configuration files into runtime components through spaCy's registry system and entry points.

*Sources: [setup.cfg:37-42](), [spacy_llm/models/langchain/model.py:173-184]()*

### Component Registration Architecture

```mermaid
graph TB
    subgraph "Entry Points System"
        A["setup.cfg entry_points"]
        B["spacy_factories"]
        C["spacy_misc"]
    end
    
    subgraph "Registry Decorators"
        D["@registry.llm_tasks"]
        E["@registry.llm_models"]
        F["@registry.llm_queries"]
    end
    
    subgraph "Factory Functions"
        G["make_llm"]
        H["fewshot_reader"]
        I["file_reader"]
    end
    
    subgraph "Component Instances"
        J["LLMWrapper"]
        K["Task Classes"]
        L["Model Classes"]
        M["Query Functions"]
    end
    
    A --> B
    A --> C
    B --> G
    C --> H
    C --> I
    
    D --> K
    E --> L
    F --> M
    
    G --> J
    K --> J
    L --> J
    M --> J
```

**Registry and Factory System**: This diagram illustrates how spacy-llm components are registered and instantiated through spaCy's factory system and custom registries.

*Sources: [setup.cfg:37-42](), [spacy_llm/models/langchain/model.py:153-171]()*

## Configuration File Structure

### Basic Configuration Syntax

spacy-llm configurations follow spaCy's INI-style format with registry references:

```ini
[nlp]
lang = "en"
pipeline = ["llm"]

[components]

[components.llm]
factory = "llm"

[components.llm.task]
@llm_tasks = "spacy.TextCat.v1"
labels = "POSITIVE,NEGATIVE"

[components.llm.model]
@llm_models = "spacy.GPT-3-5.v1"
config = {"temperature": 0.3}
```

### Registry Reference Resolution

The configuration system uses registry references (prefixed with `@`) to resolve components:

| Registry Type | Purpose | Example |
|---------------|---------|---------|
| `@llm_tasks` | Task implementations | `spacy.TextCat.v1` |
| `@llm_models` | Model providers | `spacy.GPT-3-5.v1` |
| `@llm_queries` | Query functions | `spacy.CallLangChain.v1` |
| `@llm_misc` | Utility functions | `spacy.FewShotReader.v1` |

*Sources: [usage_examples/README.md:88-93](), [spacy_llm/models/langchain/model.py:173-184]()*

## Configuration Sources and Loading

### Entry Points Configuration

The package defines entry points in `setup.cfg` that register core factories:

```ini
[options.entry_points]
spacy_factories =
    llm = spacy_llm.pipeline.llm:make_llm
spacy_misc =
    spacy.FewShotReader.v1 = spacy_llm.registry:fewshot_reader
    spacy.FileReader.v1 = spacy_llm.registry:file_reader
```

### Dependency Management

The configuration system handles optional dependencies through conditional imports:

| Dependency | Configuration Impact | Registry Effect |
|------------|---------------------|-----------------|
| `langchain` | Enables LangChain models | Registers `langchain.*` models |
| `transformers` | Enables HuggingFace models | Registers local model support |
| `torch` | Enables GPU acceleration | Affects model initialization |

*Sources: [setup.cfg:37-42](), [spacy_llm/compat.py:20-53]()*

## Component Configuration Patterns

### Task Configuration

```mermaid
graph LR
    A["@llm_tasks reference"] --> B["Registry Lookup"]
    B --> C["Task Factory Function"]
    C --> D["Task Instance"]
    
    E["Configuration Parameters"] --> C
    F["labels"] --> E
    G["examples"] --> E
    H["template"] --> E
```

**Task Configuration Resolution**: Shows how task configurations are resolved from registry references to instantiated task objects.

### Model Configuration

```mermaid
graph LR
    A["@llm_models reference"] --> B["Registry Lookup"]
    B --> C["Model Factory Function"]
    C --> D["Model Instance"]
    
    E["Configuration Parameters"] --> C
    F["name"] --> E
    G["config"] --> E
    H["context_length"] --> E
```

**Model Configuration Resolution**: Shows how model configurations are resolved from registry references to instantiated model objects.

*Sources: [spacy_llm/models/langchain/model.py:116-143](), [usage_examples/README.md:106-110]()*

## Advanced Configuration Features

### Dynamic Model Registration

The LangChain integration demonstrates dynamic model registration:

```python
@staticmethod
def register_models() -> None:
    """Registers APIs supported by langchain (one API is registered as one model)."""
    if not has_langchain or any([
        (handle.startswith("langchain"))
        for handle in registry.llm_models.get_all()
    ]):
        return
    
    for class_id, cls in LangChain.get_type_to_cls_dict().items():
        registry.llm_models.register(
            f"langchain.{cls.__name__}.v1",
            func=LangChain._langchain_model_maker(class_id=class_id),
        )
```

### Configuration Variable References

The configuration system supports variable references for reusing values:

```ini
[components.llm.task]
@llm_tasks = "spacy.TextCat.v1"
labels = "POSITIVE,NEGATIVE"

[components.llm.model]
@llm_models = "RandomClassification.v1"
labels = ${components.llm.task.labels}  # Reference to task labels
```

*Sources: [spacy_llm/models/langchain/model.py:153-171](), [usage_examples/README.md:154-164]()*

## Configuration Validation and Type Safety

### Pydantic Integration

The system uses Pydantic for configuration validation:

```python
from confection import SimpleFrozenDict
from ...compat import ExtraError, ValidationError

class LangChain:
    def __init__(
        self,
        name: str,
        api: str,
        config: Dict[Any, Any],
        query: Callable[...],
        context_length: Optional[int],
    ):
        self._langchain_model = LangChain._init_langchain_model(name, api, config)
```

### Error Handling

The configuration system provides detailed error messages for invalid configurations:

- Registry reference resolution errors
- Type validation errors
- Missing dependency errors
- Invalid parameter errors

*Sources: [spacy_llm/models/langchain/model.py:25-38](), [spacy_llm/compat.py:55-66]()*

## Testing Configuration

### Test Configuration Patterns

```python
PIPE_CFG = {
    "model": {
        "@llm_models": "langchain.OpenAIChat.v1",
        "name": "gpt-3.5-turbo",
        "config": {"temperature": 0.3},
    },
    "task": {"@llm_tasks": "spacy.NoOp.v1"},
}
```

### Pytest Configuration

The system includes pytest configuration for testing:

```ini
[tool:pytest]
markers = 
    external: interacts with a (potentially cost-incurring) third-party API
    gpu: requires a GPU to run
filterwarnings =
    ignore:pkg_resources:DeprecationWarning
```

*Sources: [spacy_llm/tests/models/test_langchain.py:11-18](), [setup.cfg:64-70]()*

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/cache.py](spacy_llm/cache.py)
- [spacy_llm/tasks/summarization/util.py](spacy_llm/tasks/summarization/util.py)
- [spacy_llm/tasks/textcat/util.py](spacy_llm/tasks/textcat/util.py)
- [spacy_llm/tests/test_cache.py](spacy_llm/tests/test_cache.py)
- [spacy_llm/ty.py](spacy_llm/ty.py)

</details>



This document covers the sophisticated capabilities that make spacy-llm production-ready and robust. These advanced features include intelligent caching to optimize performance, a comprehensive type system for safety and validation, and document sharding to handle LLM context limitations.

For basic configuration and usage patterns, see [Configuration System](#6). For specific task implementations, see [Tasks](#4). For model provider details, see [Models](#5).

## Overview

spacy-llm implements three major advanced features that distinguish it from basic LLM integrations:

| Feature | Purpose | Key Benefits |
|---------|---------|--------------|
| **Caching System** | Avoid redundant LLM API calls | Cost reduction, performance optimization, reproducible results |
| **Type System** | Ensure task-model compatibility | Runtime safety, clear interfaces, better error messages |
| **Document Sharding** | Handle context length limitations | Process large documents, maintain quality across shards |

These features work together to provide a robust, scalable LLM integration that can handle production workloads efficiently.

## System Architecture

The advanced features integrate seamlessly with spacy-llm's core architecture:

```mermaid
graph TB
    subgraph "LLMWrapper Integration"
        A[LLMWrapper] --> B["Cache.__contains__()"]
        A --> C["Cache.__getitem__()"]
        A --> D["validate_type_consistency()"]
        A --> E["supports_sharding()"]
    end
    
    subgraph "Cache System"
        F["BatchCache"] --> G["_doc_id()"]
        F --> H["_batch_id()"]
        F --> I["_persist()"]
        B --> F
        C --> F
    end
    
    subgraph "Type Validation"
        J["ShardingLLMTask"] --> K["generate_prompts()"]
        J --> L["parse_responses()"]
        M["NonshardingLLMTask"] --> N["generate_prompts()"]
        M --> O["parse_responses()"]
        D --> J
        D --> M
        E --> J
        E --> M
    end
    
    subgraph "Sharding System"
        P["ShardMapper"] --> Q["Doc shards"]
        R["ShardReducer"] --> S["reduce_shards_to_doc()"]
        K --> P
        L --> R
    end
    
    subgraph "Protocol Interfaces"
        T["ModelWithContextLength"] --> U["context_length property"]
        V["PromptTemplateProvider"] --> W["prompt_template property"]
        X["Cache"] --> Y["initialize()"]
        X --> Z["add()"]
    end
    
    A --> T
    A --> V
    A --> X
```

**Sources:** [spacy_llm/ty.py:1-448](), [spacy_llm/cache.py:1-270]()

## Caching Architecture

The `BatchCache` system provides sophisticated document-level caching with batch-based persistence:

```mermaid
graph TD
    subgraph "Cache Operations"
        A["Doc input"] --> B["BatchCache._doc_id()"]
        B --> C["numpy.sum(doc.to_array(['ORTH']))"]
        C --> D["Unique doc hash"]
    end
    
    subgraph "Batch Management"
        E["Cache queue"] --> F["_batch_size reached?"]
        F -->|Yes| G["BatchCache._persist()"]
        F -->|No| H["Continue queuing"]
        G --> I["_batch_id(doc_ids)"]
        I --> J["DocBin.to_disk()"]
        J --> K["Update index.jsonl"]
    end
    
    subgraph "Retrieval"
        L["Cache lookup"] --> M["_doc2batch mapping"]
        M --> N["Batch in memory?"]
        N -->|No| O["Load from disk"]
        N -->|Yes| P["Return cached Doc"]
        O --> Q["DocBin.from_disk()"]
        Q --> R["Update _loaded_docs"]
        R --> P
    end
    
    subgraph "Memory Management"
        S["max_batches_in_mem"] --> T["LRU eviction"]
        T --> U["_batch_hashes tracking"]
        R --> S
    end
    
    D --> E
    K --> L
```

**Sources:** [spacy_llm/cache.py:158-175](), [spacy_llm/cache.py:196-216](), [spacy_llm/cache.py:228-269]()

## Type System and Validation

The type system ensures compatibility between tasks and models through runtime validation:

```mermaid
graph TB
    subgraph "Protocol Definitions"
        A["ShardingLLMTask"] --> B["generate_prompts(docs, context_length)"]
        A --> C["parse_responses(shards, responses)"]
        D["NonshardingLLMTask"] --> E["generate_prompts(docs)"]
        D --> F["parse_responses(docs, responses)"]
        G["PromptExecutorType"] --> H["Callable[[Iterable[Iterable[Any]]], Iterable[Any]]"]
    end
    
    subgraph "Type Validation Process"
        I["validate_type_consistency()"] --> J["_extract_model_call_signature()"]
        I --> K["typing.get_type_hints()"]
        J --> L["Model signature"]
        K --> M["Task signatures"]
        L --> N["_do_args_match()"]
        M --> N
        N --> O["Compatibility check"]
    end
    
    subgraph "Runtime Checks"
        P["supports_sharding()"] --> Q["Check return type structure"]
        Q --> R["Tuple[Iterable[Any], Iterable[Doc]]?"]
        R -->|Yes| S["ShardingLLMTask"]
        R -->|No| T["NonshardingLLMTask"]
    end
    
    subgraph "Context Length Protocol"
        U["ModelWithContextLength"] --> V["context_length property"]
        V --> W["Sharding decisions"]
    end
    
    A --> I
    D --> I
    G --> I
    S --> W
    T --> W
```

**Sources:** [spacy_llm/ty.py:343-448](), [spacy_llm/ty.py:290-324](), [spacy_llm/ty.py:326-341]()

## Document Sharding Flow

When documents exceed model context limits, the sharding system automatically splits and recombines them:

```mermaid
sequenceDiagram
    participant Task as "ShardingLLMTask"
    participant Mapper as "ShardMapper"
    participant Model as "PromptExecutorType"
    participant Reducer as "ShardReducer"
    
    Task->>Task: "Check doc length vs context_length"
    Task->>Mapper: "Split doc into shards"
    Mapper-->>Task: "Iterable[Doc] shards"
    
    loop "For each shard"
        Task->>Task: "generate_prompts(shard)"
        Task->>Model: "Execute prompt"
        Model-->>Task: "Response"
    end
    
    Task->>Task: "parse_responses(shards, responses)"
    Task->>Reducer: "reduce_shards_to_doc(task, shards)"
    Reducer-->>Task: "Final merged Doc"
    
    Note over Reducer: "Task-specific reduction logic"
    Note over Reducer: "e.g., weighted averages for TextCat"
    Note over Reducer: "e.g., concatenation for Summarization"
```

**Sources:** [spacy_llm/ty.py:96-120](), [spacy_llm/tasks/textcat/util.py:54-79](), [spacy_llm/tasks/summarization/util.py:24-46]()

## Integration Patterns

Advanced features integrate through well-defined interfaces:

```mermaid
graph LR
    subgraph "Cache Integration"
        A["LLMWrapper.__call__()"] --> B["cache.__contains__(doc)"]
        B -->|Hit| C["cache.__getitem__(doc)"]
        B -->|Miss| D["Process with LLM"]
        D --> E["cache.add(processed_doc)"]
    end
    
    subgraph "Type Safety Integration"
        F["Pipeline initialization"] --> G["validate_type_consistency()"]
        G --> H["supports_sharding()"]
        H --> I["Configure sharding behavior"]
    end
    
    subgraph "Sharding Integration"
        J["Context length check"] --> K["ShardMapper.__call__()"]
        K --> L["Multiple prompts"]
        L --> M["Batch execution"]
        M --> N["ShardReducer.__call__()"]
    end
    
    subgraph "Protocol Compliance"
        O["Task registration"] --> P["@runtime_checkable protocols"]
        P --> Q["Interface validation"]
        Q --> R["Component compatibility"]
    end
```

The advanced features are configured through the standard spacy-llm configuration system, with caching controlled by cache-specific settings, type validation happening automatically at initialization, and sharding triggered by context length constraints.

**Sources:** [spacy_llm/ty.py:35-67](), [spacy_llm/ty.py:151-158](), [spacy_llm/cache.py:71-88]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/cache.py](spacy_llm/cache.py)
- [spacy_llm/tests/test_cache.py](spacy_llm/tests/test_cache.py)

</details>



The caching system in spacy-llm provides persistent storage of LLM processing results to optimize performance and reduce API costs. It automatically caches processed documents and reuses them when identical input text is encountered again, eliminating redundant LLM calls.

This document covers the `BatchCache` implementation, configuration options, and performance characteristics. For information about other performance optimization features, see [Document Sharding](#7.3).

## Core Architecture

The caching system operates on a batch-based approach where processed documents are grouped into batches and persisted to disk using spaCy's `DocBin` format. The system maintains an in-memory index for fast lookups and implements a least-recently-used eviction policy for memory management.

### Cache Components Overview

```mermaid
graph TB
    subgraph "Cache System Components"
        BatchCache["BatchCache"]
        Registry["@registry.llm_misc('spacy.BatchCache.v1')"]
        MakeCache["make_cache()"]
    end
    
    subgraph "Core Data Structures"
        Doc2Batch["_doc2batch: Dict[int, int]"]
        LoadedDocs["_loaded_docs: Dict[int, Dict[int, Doc]]"]
        CacheQueue["_cache_queue: List[Doc]"]
        BatchHashes["_batch_hashes: List[int]"]
    end
    
    subgraph "Persistence Layer"
        IndexFile["index.jsonl"]
        BatchFiles["*.spacy files"]
        PromptTemplate["prompt_template.txt"]
    end
    
    subgraph "Hash Functions"
        DocID["_doc_id()"]
        BatchID["_batch_id()"]
    end
    
    Registry --> MakeCache
    MakeCache --> BatchCache
    BatchCache --> Doc2Batch
    BatchCache --> LoadedDocs
    BatchCache --> CacheQueue
    BatchCache --> BatchHashes
    
    BatchCache --> DocID
    BatchCache --> BatchID
    DocID --> Doc2Batch
    BatchID --> BatchFiles
    
    BatchCache --> IndexFile
    BatchCache --> BatchFiles
    BatchCache --> PromptTemplate
```

Sources: [spacy_llm/cache.py:14-22](), [spacy_llm/cache.py:25-68]()

## Document Processing Flow

The cache system integrates seamlessly into the LLM processing pipeline, intercepting documents before they reach the LLM model and serving cached results when available.

### Cache Lookup and Storage Process

```mermaid
sequenceDiagram
    participant LLMWrapper as "LLMWrapper"
    participant BatchCache as "BatchCache"
    participant DocID as "_doc_id()"
    participant Persistence as "Disk Storage"
    participant Memory as "Memory Cache"
    
    LLMWrapper->>BatchCache: doc in cache?
    BatchCache->>DocID: generate doc hash
    DocID-->>BatchCache: doc_id
    BatchCache->>BatchCache: check _doc2batch[doc_id]
    
    alt Document found in cache
        BatchCache->>Memory: batch in memory?
        alt Batch not in memory
            BatchCache->>Persistence: load batch from disk
            Persistence-->>BatchCache: DocBin data
            BatchCache->>Memory: store in _loaded_docs
        end
        Memory-->>BatchCache: cached Doc
        BatchCache-->>LLMWrapper: return cached Doc
    else Document not cached
        BatchCache-->>LLMWrapper: return None
        Note over LLMWrapper: Process with LLM
        LLMWrapper->>BatchCache: add(processed_doc)
        BatchCache->>BatchCache: append to _cache_queue
        alt Queue full (batch_size reached)
            BatchCache->>BatchCache: _persist()
            BatchCache->>Persistence: write DocBin + index
        end
    end
```

Sources: [spacy_llm/cache.py:217-226](), [spacy_llm/cache.py:228-269](), [spacy_llm/cache.py:176-194]()

## BatchCache Class

The `BatchCache` class implements the core caching functionality with configurable batch sizing and memory management.

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `path` | `Optional[Union[str, Path]]` | Cache directory path; if `None`, caching is disabled |
| `batch_size` | `int` | Number of documents per batch file |
| `max_batches_in_mem` | `int` | Maximum number of batches to keep in memory |

### Key Methods

| Method | Purpose |
|--------|---------|
| `initialize(vocab, task)` | Set up cache with vocabulary and task-specific data |
| `add(doc)` | Add processed document to cache queue |
| `__contains__(doc)` | Check if document exists in cache |
| `__getitem__(doc)` | Retrieve cached document |
| `_persist()` | Write current batch to disk |

Sources: [spacy_llm/cache.py:30-40](), [spacy_llm/cache.py:71-87](), [spacy_llm/cache.py:176-194]()

## Document and Batch Identification

The cache system uses hash-based identification to uniquely identify documents and batches, enabling efficient lookups and avoiding duplicates.

### Hashing Strategy

```mermaid
graph LR
    subgraph "Document Hashing"
        Doc["Doc"]
        DocArray["doc.to_array(['ORTH'])"]
        DocSum["numpy.sum()"]
        DocID["doc_id: int"]
        
        Doc --> DocArray
        DocArray --> DocSum
        DocSum --> DocID
    end
    
    subgraph "Batch Hashing"
        DocIDs["doc_ids: Iterable[int]"]
        BatchSum["numpy.sum(doc_ids)"]
        BatchID["batch_id: int"]
        
        DocIDs --> BatchSum
        BatchSum --> BatchID
    end
    
    subgraph "Index Mapping"
        Doc2Batch["_doc2batch[doc_id] = batch_id"]
        
        DocID --> Doc2Batch
        BatchID --> Doc2Batch
    end
```

The `_doc_id()` method generates unique identifiers by summing the orthographic features of tokens, while `_batch_id()` creates batch identifiers from the sum of constituent document IDs.

Sources: [spacy_llm/cache.py:158-174]()

## File System Structure

The cache persists data using a structured directory layout with separate files for indexing, batch storage, and configuration validation.

### Cache Directory Layout

```
cache_directory/
├── index.jsonl              # Document-to-batch mapping
├── prompt_template.txt      # Prompt template for validation
├── {batch_id_1}.spacy      # DocBin batch file
├── {batch_id_2}.spacy      # DocBin batch file
└── ...
```

### Persistence Implementation

The `_persist()` method writes batches using spaCy's `DocBin` format with user data preservation, ensuring that all document attributes and extensions are maintained across cache operations.

Sources: [spacy_llm/cache.py:196-215](), [spacy_llm/cache.py:150-156]()

## Prompt Template Validation

The cache implements prompt template validation to ensure cache consistency when prompt templates change, preventing the use of cached results generated with different prompts.

### Template Consistency Check

```mermaid
graph TD
    subgraph "Template Validation Flow"
        SetTemplate["prompt_template setter called"]
        FileExists{"prompt_template.txt exists?"}
        WriteFile["Write template to file"]
        ReadFile["Read existing template"]
        CompareHash{"hash(existing) == hash(new)?"}
        RaiseError["Raise ValueError"]
        Continue["Continue normally"]
        
        SetTemplate --> FileExists
        FileExists -->|No| WriteFile
        FileExists -->|Yes| ReadFile
        ReadFile --> CompareHash
        CompareHash -->|No| RaiseError
        CompareHash -->|Yes| Continue
        WriteFile --> Continue
    end
```

The system stores the prompt template as plain text for debugging purposes and validates consistency by comparing hash values of the stored and current templates.

Sources: [spacy_llm/cache.py:96-122]()

## Memory Management

The cache implements a memory management strategy to prevent unbounded memory growth while maintaining performance for frequently accessed batches.

### Batch Eviction Policy

The system maintains a maximum number of batches in memory (`max_batches_in_mem`) and uses a simple FIFO eviction policy when this limit is exceeded:

1. When loading a new batch would exceed the limit
2. Remove the oldest batch from `_loaded_docs`
3. Update the `_batch_hashes` list to reflect the change
4. Load the new batch into memory

Sources: [spacy_llm/cache.py:255-267]()

## Statistics and Monitoring

The `BatchCache` tracks detailed statistics about cache performance to help with optimization and debugging.

### Performance Metrics

| Metric | Description |
|--------|-------------|
| `hit` | Successful cache retrievals |
| `hit_contains` | Successful cache existence checks |
| `missed` | Cache misses during retrieval |
| `missed_contains` | Cache misses during existence checks |
| `added` | Documents added to cache queue |
| `persisted` | Documents written to disk |

These statistics are accessible via the `_stats` dictionary and can be used to monitor cache effectiveness and identify performance bottlenecks.

Sources: [spacy_llm/cache.py:60-67](), [spacy_llm/tests/test_cache.py:58-86]()

## Configuration and Usage

The cache is configured through the spaCy configuration system and registered as a miscellaneous component in the LLM registry.

### Registry Integration

```python
@registry.llm_misc("spacy.BatchCache.v1")
def make_cache(
    path: Optional[Union[str, Path]],
    batch_size: int,
    max_batches_in_mem: int,
):
    return BatchCache(
        path=path, batch_size=batch_size, max_batches_in_mem=max_batches_in_mem
    )
```

### Configuration Example

```python
config = {
    "cache": {
        "@llm_misc": "spacy.BatchCache.v1",
        "path": "./cache_dir",
        "batch_size": 64,
        "max_batches_in_mem": 8
    }
}
```

Sources: [spacy_llm/cache.py:14-22](), [spacy_llm/tests/test_cache.py:17-24]()

---

# Page: Type System and Protocols

# Type System and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/summarization/util.py](spacy_llm/tasks/summarization/util.py)
- [spacy_llm/tasks/textcat/util.py](spacy_llm/tasks/textcat/util.py)
- [spacy_llm/ty.py](spacy_llm/ty.py)

</details>



This document covers the type system and protocols that ensure type safety and compatibility between spacy-llm components. The type system defines interfaces for tasks, models, caches, and other components, along with validation mechanisms to verify their compatibility at runtime.

For information about specific task implementations, see [Tasks](#4). For model implementations, see [Models](#5). For the caching system implementation, see [Caching System](#7.1).

## Overview

The spacy-llm type system is built around Python protocols that define interfaces for different component types. These protocols ensure that tasks and models can work together regardless of their specific implementations, while providing runtime type validation to catch compatibility issues early.

```mermaid
graph TB
    subgraph "Core Type System"
        A[PromptExecutorType] --> B["Type Validation System"]
        C[LLMTask] --> B
        D[TaskContraT] --> B
        E[ShardingTaskContraT] --> B
    end
    
    subgraph "Task Protocols"
        F[ShardingLLMTask] --> C
        G[NonshardingLLMTask] --> C
        H[LabeledTask] --> I["Task Capabilities"]
        J[ScorableTask] --> I
        K[PromptTemplateProvider] --> I
    end
    
    subgraph "Infrastructure Protocols"
        L[Cache] --> M["Infrastructure Types"]
        N[Serializable] --> M
        O[ModelWithContextLength] --> M
        P[ShardReducer] --> M
    end
    
    subgraph "Validation Functions"
        B --> Q[validate_type_consistency]
        B --> R[supports_sharding]
        B --> S[_do_args_match]
        B --> T[_extract_model_call_signature]
    end
    
    F --> D
    G --> D
    Q --> U["Runtime Safety"]
    R --> U
```

Sources: [spacy_llm/ty.py:1-448]()

## Core Task Protocols

The system defines two primary task protocols that handle prompt generation and response parsing differently based on whether they support document sharding.

### Sharding vs Non-Sharding Tasks

```mermaid
graph TB
    subgraph "ShardingLLMTask Protocol"
        A[generate_prompts] --> B["Iterable[Tuple[Iterable[_PromptType], Iterable[Doc]]]"]
        C[parse_responses] --> D["Iterable[Doc]"]
        A --> E["Input: docs, context_length"]
        C --> F["Input: shards, responses"]
    end
    
    subgraph "NonshardingLLMTask Protocol"
        G[generate_prompts] --> H["Iterable[_PromptType]"]
        I[parse_responses] --> J["Iterable[Doc]"]
        G --> K["Input: docs"]
        I --> L["Input: docs, responses"]
    end
    
    subgraph "Union Type"
        M[LLMTask] --> A
        M --> G
    end
    
    subgraph "Type Variables"
        N[TaskContraT] --> O["Contravariant bound"]
        P[ShardingTaskContraT] --> Q["Sharding-specific contravariant"]
    end
    
    O --> M
    Q --> A
```

The key difference is that `ShardingLLMTask` returns tuples of prompts and corresponding document shards, enabling processing of documents that exceed model context limits.

Sources: [spacy_llm/ty.py:96-141]()

### Task Capability Protocols

Additional protocols define optional capabilities that tasks may implement:

| Protocol | Purpose | Key Methods/Properties |
|----------|---------|----------------------|
| `LabeledTask` | Tasks with predefined labels | `labels`, `add_label()`, `clear()` |
| `ScorableTask` | Tasks that can be evaluated | `scorer()` |
| `PromptTemplateProvider` | Tasks with customizable prompts | `prompt_template` property |

Sources: [spacy_llm/ty.py:70-201]()

## Model and Infrastructure Protocols

### Model Interface

The `PromptExecutorType` defines the core model interface as a callable that processes batches of prompts:

```python
PromptExecutorType = Callable[
    [Iterable[Iterable[_PromptType]]], Iterable[_ResponseType]
]
```

Models that provide context length information implement `ModelWithContextLength`:

```mermaid
graph LR
    A[ModelWithContextLength] --> B[context_length]
    B --> C["int: Maximum context tokens"]
    
    D[PromptExecutorType] --> E["Callable[[Iterable[Iterable[_PromptType]]], Iterable[_ResponseType]]"]
    
    F["Model Implementation"] --> A
    F --> D
```

Sources: [spacy_llm/ty.py:20-22](), [spacy_llm/ty.py:246-253]()

### Cache Protocol

The `Cache` protocol defines the interface for caching processed documents:

```mermaid
graph TB
    A[Cache] --> B[initialize]
    A --> C[add]
    A --> D[__contains__]
    A --> E[__getitem__]
    A --> F[prompt_template]
    
    B --> G["Setup with vocab and task"]
    C --> H["Queue doc for caching"]
    D --> I["Check if doc cached"]
    E --> J["Retrieve cached doc"]
    F --> K["Get/set prompt template"]
```

Sources: [spacy_llm/ty.py:203-244]()

## Type Validation System  

The type validation system ensures compatibility between tasks and models through runtime checks.

### Validation Process

```mermaid
sequenceDiagram
    participant V as validate_type_consistency
    participant T as Task
    participant M as Model
    participant H as Type Hints Extraction
    
    V->>T: Extract generate_prompts signature
    V->>T: Extract parse_responses signature  
    V->>M: Extract model call signature
    V->>H: Get type hints for all methods
    
    H-->>V: Return type information
    
    V->>V: Check model has 1 input + 1 output
    V->>V: Check parse_responses has 2 inputs + 1 output
    V->>V: Check all types are Iterables
    V->>V: Validate template output matches model input
    V->>V: Validate model output matches parser input
    
    alt Type mismatch found
        V-->>V: Issue warnings for type mismatches
    else All types compatible
        V-->>V: Validation passes
    end
```

The validation process checks:
1. **Method signatures** - Correct number of parameters and return values
2. **Type compatibility** - Output types match expected input types
3. **Iterable nesting** - Proper nesting levels for batch processing
4. **Sharding support** - Whether task supports document sharding

Sources: [spacy_llm/ty.py:343-448]()

### Sharding Detection

The `supports_sharding()` function determines task type by examining return type signatures:

```python
def supports_sharding(task: Union[NonshardingLLMTask, ShardingLLMTask]) -> bool:
    prompt_ret_type = typing.get_type_hints(task.generate_prompts)["return"].__args__[0]
    return (
        hasattr(prompt_ret_type, "_name")
        and prompt_ret_type._name == "Tuple"
        and len(prompt_ret_type.__args__) == 2
    )
```

Sources: [spacy_llm/ty.py:326-341]()

## Generic Types and Examples

### FewshotExample Generic Class

The system provides a generic base class for few-shot examples that are typed to specific task types:

```mermaid
graph TB
    A[FewshotExample] --> B[Generic[TaskContraT]]
    A --> C[ABC]
    A --> D[GenericModel]
    
    E[generate] --> F["@classmethod @abstractmethod"]
    E --> G["Input: Example, task"]
    E --> H["Output: Optional[Self]"]
    
    A --> E
    
    subgraph "Concrete Implementations"
        I[TextCatExample] --> A
        J[SummarizationExample] --> A
        K["FewshotExample[TextCatTask]"] --> I
        L["FewshotExample[SummarizationTask]"] --> J
    end
```

Sources: [spacy_llm/ty.py:160-169](), [spacy_llm/tasks/textcat/util.py:14-39](), [spacy_llm/tasks/summarization/util.py:12-22]()

### Utility Types

The system defines several utility types for specific use cases:

| Type | Purpose | Signature |
|------|---------|-----------|
| `NTokenEstimator` | Token counting | `Callable[[str], int]` |
| `ShardMapper` | Document sharding | `Callable[[Doc, int, int, Callable], Iterable[Doc]]` |
| `ShardReducer` | Shard combination | `Protocol[ShardingTaskContraT]` |
| `TaskResponseParser` | Response parsing | `Protocol[TaskContraT]` |

Sources: [spacy_llm/ty.py:26-32](), [spacy_llm/ty.py:151-181]()

## Runtime Type Safety

The type system provides multiple layers of safety:

1. **Protocol compliance** - Using `@runtime_checkable` decorators
2. **Type validation** - Runtime checking of method signatures  
3. **Compatibility warnings** - Non-fatal warnings for type mismatches
4. **Sharding detection** - Automatic detection of task capabilities

This ensures that components can be safely composed while providing clear error messages when incompatibilities are detected.

Sources: [spacy_llm/ty.py:35](), [spacy_llm/ty.py:69](), [spacy_llm/ty.py:82](), [spacy_llm/ty.py:95](), [spacy_llm/ty.py:122](), [spacy_llm/ty.py:151](), [spacy_llm/ty.py:183](), [spacy_llm/ty.py:190](), [spacy_llm/ty.py:203](), [spacy_llm/ty.py:246]()

---

# Page: Document Sharding

# Document Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tasks/summarization/util.py](spacy_llm/tasks/summarization/util.py)
- [spacy_llm/tasks/textcat/util.py](spacy_llm/tasks/textcat/util.py)
- [spacy_llm/tasks/util/__init__.py](spacy_llm/tasks/util/__init__.py)
- [spacy_llm/ty.py](spacy_llm/ty.py)

</details>



Document sharding enables spacy-llm to process documents that exceed an LLM's context length limits by automatically splitting them into smaller, manageable pieces called shards. This system ensures that large documents can still be processed while maintaining the integrity of the final results through intelligent shard reduction strategies.

For information about the overall task system architecture, see [Task System](#3.2). For details about caching optimizations, see [Caching System](#7.1).

## Purpose and Architecture

Document sharding addresses the fundamental constraint that LLMs have fixed context length limits (typically measured in tokens). When a document's content combined with the task's prompt template exceeds this limit, the system automatically:

1. **Splits the document** into smaller shards that fit within the context window
2. **Processes each shard independently** through the LLM
3. **Reduces the results** back into a single coherent document

```mermaid
graph TB
    subgraph "Input Processing"
        A[Large_Document] --> B[context_length_check]
        B --> C{Exceeds_Limit?}
    end
    
    subgraph "Sharding Process"
        C -->|Yes| D[ShardMapper]
        D --> E[shard_1]
        D --> F[shard_2] 
        D --> G[shard_n]
        C -->|No| H[process_directly]
    end
    
    subgraph "LLM Processing"
        E --> I[generate_prompts]
        F --> I
        G --> I
        I --> J[LLM_calls]
        J --> K[responses]
    end
    
    subgraph "Result Fusion"
        K --> L[parse_responses]
        L --> M[ShardReducer]
        M --> N[Final_Document]
        H --> N
    end
```

**Sources:** [spacy_llm/ty.py:96-120](), [spacy_llm/ty.py:152-157]()

## Sharding vs Non-Sharding Tasks

The system defines two distinct task protocols to handle documents with and without sharding capabilities:

| Protocol | Interface | Use Case |
|----------|-----------|----------|
| `NonshardingLLMTask` | Simple 1:1 doc-to-prompt mapping | Documents that fit within context limits |
| `ShardingLLMTask` | Complex shard-aware processing | Large documents requiring fragmentation |

```mermaid
graph LR
    subgraph "NonshardingLLMTask"
        A[docs] --> B[generate_prompts]
        B --> C[Iterable_PromptType]
        C --> D[LLM]
        D --> E[responses]
        E --> F[parse_responses]
        F --> G[updated_docs]
    end
    
    subgraph "ShardingLLMTask"
        H[docs] --> I[generate_prompts_with_context_length]
        I --> J[Tuple_prompts_shards]
        J --> K[LLM]
        K --> L[shard_responses]
        L --> M[parse_responses_with_shards]
        M --> N[ShardReducer]
        N --> O[fused_docs]
    end
```

**Sources:** [spacy_llm/ty.py:122-141](), [spacy_llm/ty.py:96-120]()

## Type System and Protocols

The sharding system relies on several key protocols and type definitions:

### ShardMapper Protocol
```python
ShardMapper = Callable[
    [Doc, int, int, Callable[[Doc, int, int, int], str]],
    Iterable[Doc],
]
```

The `ShardMapper` takes a document, document index, context length, and a template rendering function, then returns an iterable of document shards.

### ShardReducer Protocol
The `ShardReducer` protocol defines how to merge processed shards back into a single document:

```mermaid
graph TD
    A[ShardReducer] --> B[__call__]
    B --> C[task_ShardingTaskContraT]
    B --> D[shards_Iterable_Doc]
    C --> E[merged_Doc]
    D --> E
```

**Sources:** [spacy_llm/ty.py:27-32](), [spacy_llm/ty.py:152-157]()

## Shard Generation Process

When `generate_prompts` is called on a `ShardingLLMTask`, the system performs context-aware shard generation:

```mermaid
sequenceDiagram
    participant Task as ShardingLLMTask
    participant Mapper as ShardMapper
    participant Template as PromptTemplate
    
    Task->>Task: generate_prompts(docs, context_length)
    Task->>Mapper: split_document(doc, context_length)
    Mapper->>Mapper: calculate_shard_boundaries
    Mapper-->>Task: document_shards
    
    loop For each shard
        Task->>Template: render_template(shard)
        Template-->>Task: prompt
    end
    
    Task-->>Task: Tuple[prompts, shards]
```

The key difference from non-sharding tasks is that `generate_prompts` accepts an optional `context_length` parameter and returns tuples of `(prompts, shards)` instead of simple prompts.

**Sources:** [spacy_llm/ty.py:97-107]()

## Shard Reduction Strategies

After LLM processing, shards must be intelligently combined back into coherent documents. Different tasks implement task-specific reduction strategies:

### TextCat Shard Reduction
Text classification tasks use weighted averaging based on shard length:

```mermaid
graph TD
    A[textcat_shards] --> B[calculate_shard_weights]
    B --> C[length_weighted_average]
    C --> D[merged_categories]
    D --> E[Doc_from_docs]
    E --> F[final_doc_with_cats]
```

The algorithm computes `weight = shard_length / total_length` and averages category scores accordingly.

### Summarization Shard Reduction  
Summarization tasks concatenate individual shard summaries:

```mermaid
graph TD
    A[summary_shards] --> B[extract_shard_summaries]
    B --> C[concatenate_summaries]
    C --> D[Doc_from_docs]
    D --> E[final_doc_with_summary]
```

**Sources:** [spacy_llm/tasks/textcat/util.py:54-79](), [spacy_llm/tasks/summarization/util.py:24-46]()

## Task Detection and Validation

The system automatically detects whether a task supports sharding through type inspection:

```mermaid
graph TD
    A[task_instance] --> B[supports_sharding]
    B --> C[inspect_generate_prompts_return_type]
    C --> D{return_type_is_Tuple?}
    D -->|Yes| E[ShardingLLMTask]
    D -->|No| F[NonshardingLLMTask]
```

The `supports_sharding` function examines the return type of `generate_prompts` to determine if it returns `Tuple[Iterable[PromptType], Iterable[Doc]]` (sharding) or `Iterable[PromptType]` (non-sharding).

**Sources:** [spacy_llm/ty.py:326-341]()

## Type Validation

The system validates type consistency between tasks and models through comprehensive type checking:

```mermaid
graph TD
    A[validate_type_consistency] --> B[extract_task_types]
    A --> C[extract_model_types]
    B --> D[template_return_type]
    B --> E[parse_input_type]
    C --> F[model_input_type]
    C --> G[model_output_type]
    
    D --> H[check_template_model_compatibility]
    G --> I[check_model_parser_compatibility]
    E --> I
    F --> H
```

This validation ensures that:
- Template output types match model input expectations
- Model output types match parser input expectations  
- Sharding vs non-sharding protocols are correctly implemented

**Sources:** [spacy_llm/ty.py:343-447]()

## Configuration and Usage

Document sharding is automatically handled by the system when:
1. A task implements the `ShardingLLMTask` protocol
2. A model provides `context_length` information via `ModelWithContextLength`
3. Document content exceeds the available context window

No explicit configuration is required - the system detects and applies sharding transparently based on document size and model constraints.

**Sources:** [spacy_llm/ty.py:247-252](), [spacy_llm/ty.py:96-120]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/explosionbot.yml](.github/workflows/explosionbot.yml)
- [.github/workflows/test_external.yml](.github/workflows/test_external.yml)
- [.github/workflows/test_gpu.yml](.github/workflows/test_gpu.yml)
- [spacy_llm/tests/models/test_cohere.py](spacy_llm/tests/models/test_cohere.py)
- [spacy_llm/tests/test_combinations.py](spacy_llm/tests/test_combinations.py)
- [usage_examples/multitask_openai/fewshot.cfg](usage_examples/multitask_openai/fewshot.cfg)
- [usage_examples/multitask_openai/zeroshot.cfg](usage_examples/multitask_openai/zeroshot.cfg)

</details>



This document covers the development and testing infrastructure for spacy-llm, including test organization, CI/CD workflows, and development practices. This information is intended for contributors and developers working on the spacy-llm codebase.

For information about using spacy-llm in production, see [Advanced Features](#7). For configuration and setup, see [Configuration System](#6).

## Testing Infrastructure Overview

The spacy-llm project maintains a comprehensive testing infrastructure that handles multiple categories of tests, from unit tests that can run offline to integration tests that require external API access. The testing system is designed to support the complex requirements of LLM integration testing while maintaining fast feedback loops for development.

## Test Categories and Organization

### Test Classification System

The testing infrastructure is organized into several distinct categories, each serving different purposes in the development lifecycle:

```mermaid
graph TB
    subgraph "Test Categories"
        A["Unit Tests"]
        B["Integration Tests"]
        C["External API Tests"]
        D["GPU Tests"]
        E["Usage Example Tests"]
    end
    
    subgraph "Test Execution Context"
        F["Local Development"]
        G["CI/CD Pipeline"]
        H["Scheduled Runs"]
        I["Manual Triggers"]
    end
    
    subgraph "Test Infrastructure Components"
        J["pytest Framework"]
        K["NoOp Test Models"]
        L["Mock Components"]
        M["Test Fixtures"]
        N["API Key Management"]
    end
    
    A --> F
    A --> G
    
    B --> F
    B --> G
    
    C --> G
    C --> H
    C --> I
    
    D --> H
    D --> I
    
    E --> G
    E --> H
    
    J --> A
    J --> B
    J --> C
    J --> D
    J --> E
    
    K --> A
    K --> B
    
    L --> A
    L --> B
    
    M --> A
    M --> B
    M --> C
    
    N --> C
```

**Sources:** [.github/workflows/test_external.yml:1-75](), [spacy_llm/tests/test_combinations.py:1-64](), [spacy_llm/tests/models/test_cohere.py:1-98]()

### External API Testing

External API tests verify integration with third-party LLM providers and require live API access. These tests are marked with the `@pytest.mark.external` decorator and are conditionally executed based on available API keys and environment configuration.

The test system includes specific handling for different model providers:

| Provider | Environment Variable | Test Coverage |
|----------|---------------------|---------------|
| OpenAI | `OPENAI_API_KEY` | GPT-3.5, GPT-4 variants |
| Anthropic | `ANTHROPIC_API_KEY` | Claude models |
| Cohere | `CO_API_KEY` | Command models |

**Sources:** [.github/workflows/test_external.yml:10-16](), [spacy_llm/tests/models/test_cohere.py:9-11]()

### Combination Testing

The test suite includes comprehensive combination testing that validates different permutations of tasks and models to ensure compatibility across the ecosystem:

```mermaid
graph LR
    subgraph "Models Under Test"
        A["langchain.OpenAIChat.v1"]
        B["spacy.GPT-3-5.v3"]
        C["spacy.GPT-4.v3"]
    end
    
    subgraph "Tasks Under Test"
        D["spacy.NER.v1"]
        E["spacy.NER.v3"]
        F["spacy.TextCat.v1"]
    end
    
    subgraph "Processing Modes"
        G["n_process=1"]
        H["n_process=2"]
    end
    
    subgraph "Test Execution"
        I["test_combinations()"]
    end
    
    A --> I
    B --> I
    C --> I
    
    D --> I
    E --> I
    F --> I
    
    G --> I
    H --> I
```

**Sources:** [spacy_llm/tests/test_combinations.py:13-23](), [spacy_llm/tests/test_combinations.py:24-63]()

## CI/CD Workflows

### External Testing Workflow

The external testing workflow is designed to validate integrations with live APIs while managing resource constraints and API costs:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Actions"
    participant Runner as "CI Runner"
    participant APIs as "External APIs"
    
    Note over Dev,APIs: External Test Trigger Conditions
    Dev->>GitHub: "Push with 'Test external' label"
    Dev->>GitHub: "Manual workflow_dispatch"
    GitHub->>GitHub: "Daily scheduled run (cron)"
    
    Note over GitHub,Runner: Test Execution Flow
    GitHub->>Runner: "Trigger external tests"
    Runner->>Runner: "Build sdist package"
    Runner->>Runner: "Install from sdist"
    Runner->>Runner: "Install test dependencies"
    
    Note over Runner,APIs: API Integration Testing
    Runner->>APIs: "Execute pytest with external markers"
    APIs-->>Runner: "API responses"
    Runner->>Runner: "Run usage example tests"
    
    Runner-->>GitHub: "Test results"
```

**Sources:** [.github/workflows/test_external.yml:3-9](), [.github/workflows/test_external.yml:20-21](), [.github/workflows/test_external.yml:57-63]()

### GPU Testing Infrastructure

GPU testing is handled through integration with Buildkite infrastructure, allowing for specialized hardware testing:

```mermaid
graph TB
    subgraph "GitHub Triggers"
        A["Pull Request with 'Test GPU' label"]
        B["Manual workflow_dispatch"]
        C["Issue Comment Trigger"]
    end
    
    subgraph "GitHub Actions"
        D["GPU Test Workflow"]
    end
    
    subgraph "Buildkite Infrastructure"
        E["explosion-ai/spacy-llm-gpu-tests"]
        F["GPU-enabled Runners"]
        G["Test Execution"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
```

**Sources:** [.github/workflows/test_gpu.yml:9-11](), [.github/workflows/test_gpu.yml:19-25]()

## Development Workflow Integration

### Automation and Bot Integration

The development workflow includes automated assistance through the explosionbot system:

```mermaid
graph LR
    subgraph "Developer Actions"
        A["Issue Comment Creation"]
        B["Comment Editing"]
    end
    
    subgraph "Bot Processing"
        C["explosionbot Trigger"]
        D["Command Recognition"]
        E["Action Execution"]
    end
    
    subgraph "Available Commands"
        F["test_gpu"]
        G["test_llm_external"]
    end
    
    subgraph "Execution Context"
        H["Buildkite Integration"]
        I["GitHub Actions"]
    end
    
    A --> C
    B --> C
    
    C --> D
    D --> E
    
    D --> F
    D --> G
    
    F --> H
    G --> I
    
    E --> H
    E --> I
```

**Sources:** [.github/workflows/explosionbot.yml:4-8](), [.github/workflows/explosionbot.yml:27-28]()

### Test Configuration Management

The testing system handles complex configuration scenarios through parametrized tests and conditional logic:

```python
# Example test configuration from test_combinations.py
@pytest.mark.parametrize("model", ["langchain.OpenAIChat.v1", "spacy.GPT-3-5.v3"])
@pytest.mark.parametrize("task", ["spacy.NER.v1", "spacy.TextCat.v1"])
@pytest.mark.parametrize("n_process", [1, 2])
```

The test system dynamically configures components based on the test parameters, handling provider-specific settings and task requirements.

**Sources:** [spacy_llm/tests/test_combinations.py:30-45]()

## Error Handling and Validation

### API Error Testing

The test suite includes comprehensive error handling validation for external API integrations:

```mermaid
graph TB
    subgraph "Error Test Categories"
        A["Invalid Model Names"]
        B["Configuration Errors"]
        C["API Rate Limiting"]
        D["Authentication Failures"]
    end
    
    subgraph "Test Implementation"
        E["pytest.raises() Assertions"]
        F["Exception Message Validation"]
        G["Graceful Degradation Tests"]
    end
    
    subgraph "Provider-Specific Tests"
        H["Cohere Error Handling"]
        I["OpenAI Error Handling"]
        J["Anthropic Error Handling"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    
    H --> A
    H --> B
    I --> A
    I --> B
    J --> A
    J --> B
```

**Sources:** [spacy_llm/tests/models/test_cohere.py:64-80](), [spacy_llm/tests/models/test_cohere.py:82-98]()

### Usage Example Validation

The testing infrastructure includes validation of usage examples to ensure documentation accuracy:

```mermaid
graph LR
    subgraph "Usage Examples"
        A["multitask_openai/fewshot.cfg"]
        B["multitask_openai/zeroshot.cfg"]
        C["Other Example Configs"]
    end
    
    subgraph "Validation Process"
        D["Configuration Parsing"]
        E["Component Instantiation"]
        F["Pipeline Execution"]
    end
    
    subgraph "Test Execution Context"
        G["usage_examples Test Suite"]
        H["External Test Workflow"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    
    F --> G
    G --> H
```

**Sources:** [usage_examples/multitask_openai/fewshot.cfg:1-42](), [usage_examples/multitask_openai/zeroshot.cfg:1-30](), [.github/workflows/test_external.yml:61-63]()

## Quality Assurance Process

The development workflow enforces quality standards through multiple checkpoints:

1. **Local Development**: Unit tests and integration tests can run without external dependencies
2. **Pull Request Validation**: Automated testing on code changes
3. **External API Validation**: Comprehensive integration testing with live services
4. **Scheduled Testing**: Daily validation of external integrations
5. **Manual Testing**: On-demand testing for specific scenarios

The testing infrastructure supports both development velocity and production reliability by providing multiple test execution contexts and comprehensive coverage of the complex LLM integration scenarios.

**Sources:** [.github/workflows/test_external.yml:1-75](), [spacy_llm/tests/test_combinations.py:1-64](), [.github/workflows/test_gpu.yml:1-26]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy_llm/tests/conftest.py](spacy_llm/tests/conftest.py)
- [spacy_llm/tests/models/test_cohere.py](spacy_llm/tests/models/test_cohere.py)
- [spacy_llm/tests/test_combinations.py](spacy_llm/tests/test_combinations.py)
- [usage_examples/multitask_openai/fewshot.cfg](usage_examples/multitask_openai/fewshot.cfg)
- [usage_examples/multitask_openai/zeroshot.cfg](usage_examples/multitask_openai/zeroshot.cfg)

</details>



This document covers the testing infrastructure for spacy-llm, including test organization, mock components, external API testing strategies, and CI/CD integration. The testing system ensures reliability across different LLM providers, task types, and deployment scenarios while managing the complexity of external API dependencies.

For information about CI/CD workflows and quality assurance processes, see [CI/CD and Quality Assurance](#8.2).

## Test Categories and Organization

The spacy-llm testing infrastructure is organized into several distinct categories, each serving different validation purposes:

```mermaid
graph TD
    subgraph "Test Categories"
        A["Unit Tests"]
        B["Integration Tests"] 
        C["External API Tests"]
        D["GPU Tests"]
        E["Combination Tests"]
    end
    
    subgraph "Test Markers"
        F["@pytest.mark.external"]
        G["@pytest.mark.gpu"]
        H["@pytest.mark.skipif"]
    end
    
    subgraph "Test Infrastructure"
        I["conftest.py"]
        J["NoOp Models"]
        K["Mock Components"]
        L["Test Fixtures"]
    end
    
    C --> F
    D --> G
    A --> H
    B --> H
    C --> H
    D --> H
    
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
    I --> L
    
    E --> C
    E --> B
```

**Test Infrastructure Architecture**

Sources: [spacy_llm/tests/conftest.py:1-49](), [spacy_llm/tests/test_combinations.py:1-64]()

### External API Tests

External API tests validate real integrations with LLM providers but require proper API credentials and network connectivity. These tests are marked with `@pytest.mark.external` and can be conditionally skipped:

```mermaid
graph LR
    subgraph "External Test Flow"
        A["pytest_addoption"] --> B["--external flag"]
        B --> C["TEST_EXTERNAL env var"]
        C --> D["pytest_runtest_setup"]
        D --> E["Skip if not enabled"]
    end
    
    subgraph "API Provider Tests"
        F["test_cohere.py"]
        G["test_openai.py"]
        H["test_anthropic.py"]
        I["test_combinations.py"]
    end
    
    subgraph "Test Utilities"
        J["has_cohere_key"]
        K["has_openai_key"]
        L["API Key Detection"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    F --> J
    G --> K
    H --> L
```

**External API Testing Strategy**

The Cohere API tests demonstrate the external testing pattern:

- **API Response Validation**: Tests verify correct response structure and data types [spacy_llm/tests/models/test_cohere.py:11-30]()
- **Configuration Testing**: Tests validate model configuration parameters [spacy_llm/tests/models/test_cohere.py:34-60]()
- **Error Handling**: Tests ensure graceful handling of API errors [spacy_llm/tests/models/test_cohere.py:64-97]()

Sources: [spacy_llm/tests/models/test_cohere.py:1-98](), [spacy_llm/tests/conftest.py:9-21]()

### GPU Tests

GPU tests validate functionality on CUDA-enabled hardware and are marked with `@pytest.mark.gpu`. Similar to external tests, they can be conditionally executed:

```python
@pytest.mark.gpu
def test_gpu_functionality():
    # GPU-specific test logic
```

The test configuration automatically detects GPU availability through the `TEST_GPU` environment variable [spacy_llm/tests/conftest.py:17-21]().

Sources: [spacy_llm/tests/conftest.py:17-21]()

### Combination Tests

The combination testing system validates interoperability between different models and tasks through parametrized tests:

```mermaid
graph TB
    subgraph "Test Parameters"
        A["Model Types"]
        B["Task Types"]
        C["Process Counts"]
    end
    
    subgraph "Model Variants"
        D["langchain.OpenAIChat.v1"]
        E["spacy.GPT-3-5.v3"]
        F["spacy.GPT-4.v3"]
    end
    
    subgraph "Task Variants"
        G["spacy.NER.v1"]
        H["spacy.NER.v3"]
        I["spacy.TextCat.v1"]
    end
    
    subgraph "Process Variants"
        J["n_process=1"]
        K["n_process=2"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    
    C --> J
    C --> K
    
    subgraph "Test Execution"
        L["test_combinations"]
        M["Dynamic Config"]
        N["Pipeline Creation"]
        O["Document Processing"]
    end
    
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M
    M --> N
    N --> O
```

**Combination Test Matrix**

The combination tests create dynamic configurations and validate end-to-end functionality [spacy_llm/tests/test_combinations.py:24-63](). Key aspects include:

- **Parametrized Testing**: Uses `@pytest.mark.parametrize` to test multiple model/task combinations
- **Dynamic Configuration**: Builds configuration dictionaries programmatically based on test parameters
- **Process Validation**: Tests both single-process and multi-process execution modes
- **Hardware Compatibility**: Skips multi-process tests on non-CPU hardware

Sources: [spacy_llm/tests/test_combinations.py:13-63]()

## Mock Components and Test Utilities

The testing infrastructure provides several mock components to enable testing without external dependencies:

### NoOp Model Factory

The `conftest.py` file defines a NoOp model factory that enables testing without making real API calls:

```mermaid
graph LR
    subgraph "NoOp Factory"
        A["@registry.llm_models"]
        B["test.NoOpModel.v1"]
        C["noop_factory"]
    end
    
    subgraph "Function Signature"
        D["output: str = ''"]
        E["prompts: Iterable[Iterable[str]]"]
        F["returns: Iterable[Iterable[str]]"]
    end
    
    subgraph "Mock Behavior"
        G["Fixed Output"]
        H["Preserves Structure"]
        I["No External Calls"]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    F --> G
    G --> H
    H --> I
```

**NoOp Model Implementation**

The NoOp model provides consistent, predictable responses for testing:

```python
@registry.llm_models("test.NoOpModel.v1")
def noop_factory(output: str = ""):
    def noop(prompts: Iterable[Iterable[str]]) -> Iterable[Iterable[str]]:
        return [[output]] * len(list(prompts))
    return noop
```

This factory preserves the expected input/output structure while avoiding external API dependencies [spacy_llm/tests/conftest.py:43-48]().

Sources: [spacy_llm/tests/conftest.py:43-48]()

## Test Configuration and Markers

The pytest configuration system provides flexible test execution control through custom markers and options:

### Command Line Options

```mermaid
graph TD
    subgraph "CLI Options"
        A["--external"]
        B["--gpu"]
    end
    
    subgraph "Environment Variables"
        C["TEST_EXTERNAL"]
        D["TEST_GPU"]
    end
    
    subgraph "Default Behavior"
        E["bool(int(os.environ.get()))"]
        F["Skip if not enabled"]
    end
    
    subgraph "Test Execution"
        G["pytest_runtest_setup"]
        H["pytest_collection_modifyitems"]
        I["Skip Markers"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    
    F --> G
    F --> H
    G --> I
    H --> I
```

**Test Configuration Flow**

The configuration system allows tests to be selectively enabled:

- **Command Line Flags**: `--external` and `--gpu` enable respective test categories
- **Environment Variables**: `TEST_EXTERNAL` and `TEST_GPU` provide default values
- **Automatic Skipping**: Tests are automatically skipped if requirements aren't met

Sources: [spacy_llm/tests/conftest.py:9-41]()

### Conditional Test Execution

The `pytest_runtest_setup` function implements conditional test execution logic:

```python
def pytest_runtest_setup(item):
    def getopt(opt):
        return item.config.getoption(f"--{opt}", False)
    
    for opt in ["external", "gpu"]:
        if opt in item.keywords and not getopt(opt):
            pytest.skip(f"need --{opt} option to run")
```

This ensures tests with specific requirements are only executed when appropriate conditions are met [spacy_llm/tests/conftest.py:24-31]().

Sources: [spacy_llm/tests/conftest.py:24-41]()

## API Key Management and Security

External API tests require proper credential management while maintaining security:

### Credential Detection

```mermaid
graph LR
    subgraph "API Providers"
        A["Cohere"]
        B["OpenAI"]
        C["Anthropic"]
        D["Other Providers"]
    end
    
    subgraph "Detection Logic"
        E["has_cohere_key"]
        F["has_openai_key"]
        G["Environment Check"]
        H["@pytest.mark.skipif"]
    end
    
    subgraph "Test Execution"
        I["Skip if No Key"]
        J["Run if Available"]
        K["Error Handling"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> G
    
    E --> H
    F --> H
    G --> H
    
    H --> I
    H --> J
    J --> K
```

**API Key Security Pattern**

Tests use conditional skipping to handle missing credentials gracefully:

```python
@pytest.mark.skipif(has_cohere_key is False, reason="Cohere API key not available")
def test_cohere_api_response_is_correct():
    # Test implementation
```

This pattern ensures tests don't fail due to missing credentials while still validating functionality when keys are available [spacy_llm/tests/models/test_cohere.py:10]().

Sources: [spacy_llm/tests/models/test_cohere.py:10](), [spacy_llm/tests/compat.py]()

## Test Data and Configuration Examples

The testing infrastructure leverages configuration examples from the usage examples directory to validate real-world scenarios:

### Configuration Testing

```mermaid
graph TB
    subgraph "Config Sources"
        A["fewshot.cfg"]
        B["zeroshot.cfg"]
        C["Dynamic Configs"]
    end
    
    subgraph "Config Structure"
        D["[nlp] section"]
        E["[components] section"]
        F["Task Configuration"]
        G["Model Configuration"]
    end
    
    subgraph "Validation"
        H["Pipeline Creation"]
        I["Component Loading"]
        J["End-to-End Testing"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    E --> G
    
    F --> H
    G --> H
    H --> I
    I --> J
```

**Configuration Example Integration**

The testing system validates configuration patterns used in real applications:

- **Multi-task Pipelines**: Tests configurations with multiple LLM components [usage_examples/multitask_openai/fewshot.cfg:1-42]()
- **Different Task Types**: Validates NER and TextCat task configurations
- **Model Variations**: Tests different model configurations and parameters

Sources: [usage_examples/multitask_openai/fewshot.cfg:1-42](), [usage_examples/multitask_openai/zeroshot.cfg:1-30]()

The testing infrastructure provides comprehensive coverage of spacy-llm functionality while managing the complexity of external dependencies and ensuring reliable validation across different deployment scenarios.

---

# Page: CI/CD and Quality Assurance

# CI/CD and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/explosionbot.yml](.github/workflows/explosionbot.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_external.yml](.github/workflows/test_external.yml)
- [.github/workflows/test_gpu.yml](.github/workflows/test_gpu.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This document covers the continuous integration and deployment (CI/CD) infrastructure and quality assurance practices for spacy-llm. It details the automated testing workflows, code quality checks, and external service integrations that ensure reliable releases and maintain code standards.

For information about the actual testing infrastructure and test organization, see [Testing Infrastructure](#8.1). For development setup and contribution guidelines, refer to the overall [Development and Testing](#8) section.

## Overview

The spacy-llm project employs a comprehensive CI/CD strategy that handles multiple testing scenarios: core functionality across platforms, external API integrations, GPU-accelerated models, and code quality enforcement. The system is designed to catch issues early while accommodating the unique challenges of testing LLM integrations.

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        A["Push to main"]
        B["Pull Request"]
        C["Daily Cron"]
        D["Manual Dispatch"]
        E["Issue Comments"]
        F["PR Labels"]
    end
    
    subgraph "Core Workflows"
        G["Core Tests"]
        H["Pre-commit Validation"]
        I["External Tests"]
        J["GPU Tests"]
        K["Explosion Bot"]
    end
    
    subgraph "Testing Matrix"
        L["Multi-OS Testing"]
        M["Multi-Python Testing"] 
        N["API Integration Testing"]
        O["GPU Model Testing"]
    end
    
    subgraph "Quality Gates"
        P["Code Formatting"]
        Q["Type Checking"]
        R["Import Sorting"]
        S["Linting"]
    end
    
    A --> G
    B --> G
    B --> H
    C --> I
    D --> I
    D --> J
    E --> K
    F --> I
    F --> J
    
    G --> L
    G --> M
    I --> N
    J --> O
    
    H --> P
    H --> Q
    H --> R
    H --> S
```

Sources: [.github/workflows/test.yml:1-97](), [.github/workflows/test_external.yml:1-75](), [.github/workflows/test_gpu.yml:1-26](), [.github/workflows/validate.yml:1-34](), [.github/workflows/explosionbot.yml:1-29]()

## Core Testing Workflow

The primary testing workflow (`test.yml`) provides comprehensive validation across multiple environments and Python versions. This workflow is triggered on every push to main and pull request, ensuring continuous validation of core functionality.

### Testing Matrix Configuration

```mermaid
graph TD
    subgraph "OS Matrix"
        A["ubuntu-latest"]
        B["windows-latest"] 
        C["macos-latest"]
    end
    
    subgraph "Python Versions"
        D["Python 3.9"]
        E["Python 3.10"]
        F["Python 3.11"]
        G["Python 3.12"]
    end
    
    subgraph "Test Phases"
        H["Build sdist"]
        I["MyPy Check"]
        J["Import Test"] 
        K["Core Tests"]
        L["Usage Examples"]
    end
    
    A --> D
    A --> G
    B --> D
    B --> E
    B --> G
    C --> D
    C --> F
    C --> G
    
    H --> I
    I --> J
    J --> K
    K --> L
```

The workflow implements several key quality assurance practices:

| Phase | Purpose | Implementation |
|-------|---------|----------------|
| **Source Deletion** | Ensures testing against installed package | [.github/workflows/test.yml:61-64]() |
| **Clean Installation** | Validates packaging and dependencies | [.github/workflows/test.yml:66-75]() |
| **Import Testing** | Catches import-time errors | [.github/workflows/test.yml:77-80]() |
| **Module Testing** | Core functionality validation | [.github/workflows/test.yml:88-91]() |
| **Usage Examples** | Integration testing | [.github/workflows/test.yml:93-96]() |

Sources: [.github/workflows/test.yml:20-97]()

## External API Testing

The external testing workflow (`test_external.yml`) handles integration testing with real LLM providers. This workflow runs on a daily schedule and can be triggered manually or via pull request labels.

### External Testing Triggers

```mermaid
graph TD
    subgraph "Automatic Triggers"
        A["Daily Cron (0 0 * * *)"]
        B["workflow_dispatch"]
    end
    
    subgraph "Manual Triggers"
        C["PR Label: 'Test external'"]
        D["Explosion Org Only"]
    end
    
    subgraph "API Keys"
        E["OPENAI_API_KEY"]
        F["ANTHROPIC_API_KEY"] 
        G["CO_API_KEY"]
    end
    
    subgraph "Test Environment"
        H["TEST_EXTERNAL=1"]
        I["Ubuntu Latest"]
        J["Python 3.9"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    D --> G
    
    E --> H
    F --> H
    G --> H
    
    H --> I
    H --> J
```

The external testing workflow includes additional safety measures:

- **Repository Ownership Check**: Only runs for `explosion` organization [.github/workflows/test_external.yml:20]()
- **API Key Management**: Uses GitHub secrets for sensitive credentials [.github/workflows/test_external.yml:12-14]()
- **Fail-Fast Strategy**: Stops on first failure with `-x` flag [.github/workflows/test_external.yml:59,63]()

Sources: [.github/workflows/test_external.yml:1-75]()

## GPU Testing Infrastructure

GPU testing is handled through integration with Buildkite, allowing access to GPU resources not available in standard GitHub Actions runners.

### GPU Testing Pipeline

```mermaid
graph TD
    subgraph "GitHub Triggers"
        A["PR Label: 'Test GPU'"]
        B["workflow_dispatch"]
        C["issue_comment"]
    end
    
    subgraph "GitHub Actions"
        D["test_gpu.yml"]
        E["Repository Check"]
        F["Buildkite Trigger"]
    end
    
    subgraph "Buildkite Infrastructure"
        G["explosion-ai/spacy-llm-gpu-tests"]
        H["GPU Runners"]
        I["HuggingFace Models"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    
    F --> G
    G --> H
    H --> I
```

The GPU testing configuration uses:

- **Pipeline**: `explosion-ai/spacy-llm-gpu-tests` [.github/workflows/test_gpu.yml:22]()
- **Authentication**: `BUILDKITE_API_ACCESS_TOKEN` secret [.github/workflows/test_gpu.yml:25]()
- **Branch Targeting**: Tests against `main` branch [.github/workflows/test_gpu.yml:23]()

Sources: [.github/workflows/test_gpu.yml:1-26]()

## Code Quality Assurance

Code quality is enforced through pre-commit hooks and automated validation workflows. The system uses multiple tools to maintain consistency and catch issues early.

### Pre-commit Hook Configuration

```mermaid
graph TD
    subgraph "Code Quality Tools"
        A["ruff"]
        B["isort"]
        C["black"]
        D["mypy"]
    end
    
    subgraph "File Types"
        E["Python Files"]
        F["Cython Files"]
        G["Type Stub Files"]
    end
    
    subgraph "Quality Checks"
        H["Linting Rules"]
        I["Import Sorting"]
        J["Code Formatting"]
        K["Type Checking"]
    end
    
    A --> H
    B --> I
    C --> J
    D --> K
    
    E --> A
    E --> B
    E --> C
    E --> D
    
    F --> B
    G --> B
```

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **ruff** | Fast Python linter | [.pre-commit-config.yaml:2-5]() |
| **isort** | Import statement sorting | [.pre-commit-config.yaml:7-17]() |
| **black** | Code formatting | [.pre-commit-config.yaml:19-24]() |
| **mypy** | Static type checking | [.pre-commit-config.yaml:26-36]() |

The validation workflow runs these checks on every pull request:

- **Caching Strategy**: Uses Python version and dependency hashing [.github/workflows/validate.yml:21-29]()
- **Skip Configuration**: Currently skips `isort` pending cleanup [.github/workflows/validate.yml:33]()
- **Manual Hook Stage**: Uses `--hook-stage manual` for comprehensive checking [.github/workflows/validate.yml:33]()

Sources: [.pre-commit-config.yaml:1-36](), [.github/workflows/validate.yml:1-34]()

## Automation and Bot Integration

The project uses Explosion Bot for automated command execution and workflow triggering through issue comments.

### Explosion Bot Commands

```mermaid
graph TD
    subgraph "Comment Triggers"
        A["issue_comment created"]
        B["issue_comment edited"]
    end
    
    subgraph "Bot Authentication"
        C["EXPLOSIONBOT_TOKEN"]
        D["BUILDKITE_SECRET"]
        E["Repository Owner Check"]
    end
    
    subgraph "Enabled Commands"
        F["test_gpu"]
        G["test_llm_external"]
    end
    
    subgraph "Team Permissions"
        H["spaCy Team Only"]
    end
    
    A --> E
    B --> E
    E --> C
    E --> D
    
    C --> F
    C --> G
    D --> F
    D --> G
    
    F --> H
    G --> H
```

The bot configuration includes:

- **Command Whitelist**: Only `test_gpu` and `test_llm_external` commands [.github/workflows/explosionbot.yml:27]()
- **Team Restrictions**: Limited to `spaCy` team members [.github/workflows/explosionbot.yml:28]()
- **Token Management**: Uses separate tokens for GitHub and Buildkite access [.github/workflows/explosionbot.yml:25-26]()

Sources: [.github/workflows/explosionbot.yml:1-29]()

## Quality Gate Integration

The CI/CD system implements multiple quality gates that must pass before code can be merged:

### Validation Pipeline

```mermaid
graph TD
    subgraph "Pull Request Checks"
        A["Pre-commit Validation"]
        B["Core Tests"]
        C["Import Tests"]
        D["Usage Examples"]
    end
    
    subgraph "Optional Checks"
        E["External API Tests"]
        F["GPU Tests"]
    end
    
    subgraph "Merge Requirements"
        G["All Required Checks Pass"]
        H["Code Review Approval"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    
    E --> H
    F --> H
    
    G --> H
```

The quality assurance system provides:

- **Fast Feedback**: Pre-commit hooks catch issues locally
- **Comprehensive Testing**: Multi-platform and multi-version validation
- **External Integration**: Real API testing for production readiness
- **Specialized Testing**: GPU acceleration validation when needed

This multi-layered approach ensures that spacy-llm maintains high quality standards while accommodating the complex requirements of LLM integration testing.

Sources: [.github/workflows/test.yml:1-97](), [.github/workflows/validate.yml:1-34](), [.pre-commit-config.yaml:1-36]()