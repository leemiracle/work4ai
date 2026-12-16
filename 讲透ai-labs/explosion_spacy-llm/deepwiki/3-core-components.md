<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 3 Core Components · fetched 2026-11-19 -->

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

