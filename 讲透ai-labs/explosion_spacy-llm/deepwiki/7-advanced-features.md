<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 7 Advanced Features · fetched 2026-11-19 -->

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

