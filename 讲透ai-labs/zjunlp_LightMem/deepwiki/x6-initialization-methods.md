<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Initialization Methods · fetched 2026-11-19 -->

# Initialization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



## Purpose and Scope

This page documents the initialization methods for the `LightMemory` class, the main entry point for the LightMem framework. It covers the `__init__()` constructor and the `from_config()` class method used to create `LightMemory` instances.

For details on configuration options, see [Configuration Classes](#5.3). For usage examples, see [Your First LightMemory Instance](#2.1).

---

## Overview

The `LightMemory` class provides two initialization methods:

1. **`__init__(config: BaseMemoryConfigs)`** - Direct constructor accepting a configuration object
2. **`from_config(config: Dict[str, Any])`** - Class method for dictionary-based initialization with validation

Both methods initialize the same set of components based on the provided configuration, but `from_config()` adds Pydantic validation before instantiation.

Sources: [src/lightmem/memory/lightmem.py:106-191]()

---

## The `__init__()` Constructor

### Method Signature

```python
def __init__(self, config: BaseMemoryConfigs = BaseMemoryConfigs()):
```

**Parameters:**
- `config` (`BaseMemoryConfigs`, optional): Configuration object containing initialization parameters for all submodules. Defaults to a default-initialized `BaseMemoryConfigs` instance.

**Returns:** None (constructor)

Sources: [src/lightmem/memory/lightmem.py:107]()

---

### Initialization Flow

The constructor follows a specific initialization sequence with conditional component creation based on configuration flags:

```mermaid
flowchart TD
    Start["__init__ called"] --> LogConfig["Apply logging configuration<br/>(if config.logging exists)"]
    LogConfig --> Logger["Initialize logger<br/>get_logger('LightMemory')"]
    Logger --> TokenStats["Initialize token_stats dict<br/>(tracking API usage)"]
    TokenStats --> StoreConfig["Store config reference<br/>self.config = config"]
    
    StoreConfig --> CheckPreComp{"config.pre_compress<br/>== True?"}
    CheckPreComp -->|Yes| InitPreComp["PreCompressorFactory.from_config()<br/>→ self.compressor"]
    CheckPreComp -->|No| CheckTopicSeg
    InitPreComp --> CheckTopicSeg
    
    CheckTopicSeg{"config.topic_segment<br/>== True?"}
    CheckTopicSeg -->|Yes| InitTopicSeg["TopicSegmenterFactory.from_config()<br/>→ self.segmenter"]
    CheckTopicSeg -->|No| InitMemMgr
    InitTopicSeg --> InitSenBuf["SenMemBufferManager<br/>→ self.senmem_buffer_manager"]
    InitSenBuf --> InitMemMgr
    
    InitMemMgr["MemoryManagerFactory.from_config()<br/>→ self.manager"] --> InitShortBuf["ShortMemBufferManager<br/>→ self.shortmem_buffer_manager"]
    
    InitShortBuf --> CheckIndexStrat{"config.index_strategy<br/>in ['embedding', 'hybrid']?"}
    CheckIndexStrat -->|Yes| InitTextEmbed["TextEmbedderFactory.from_config()<br/>→ self.text_embedder"]
    CheckIndexStrat -->|No| CheckRetrieveStrat
    InitTextEmbed --> CheckRetrieveStrat
    
    CheckRetrieveStrat{"config.retrieve_strategy"}
    CheckRetrieveStrat -->|"context" or "hybrid"| InitContextRet["ContextRetrieverFactory.from_config()<br/>→ self.context_retriever"]
    CheckRetrieveStrat -->|"embedding" or "hybrid"| InitEmbedRet["EmbeddingRetrieverFactory.from_config()<br/>→ self.embedding_retriever"]
    CheckRetrieveStrat -->|other| CheckGraphMem
    InitContextRet --> CheckGraphMem
    InitEmbedRet --> CheckGraphMem
    
    CheckGraphMem{"config.graph_mem<br/>enabled?"}
    CheckGraphMem -->|Yes| InitGraph["Import GraphMem<br/>→ self.graph"]
    CheckGraphMem -->|No| Complete
    InitGraph --> Complete["Initialization complete<br/>Log success message"]
```

**Initialization Flow Details**

Sources: [src/lightmem/memory/lightmem.py:137-182]()

---

### Component Initialization Details

The table below maps configuration flags to the components they control:

| Configuration Flag | Component Initialized | Attribute Name | Factory Used |
|-------------------|----------------------|----------------|--------------|
| `config.logging` | Logging configuration | N/A | Direct application |
| Always | Token statistics tracking | `self.token_stats` | N/A |
| `config.pre_compress` | Pre-compressor | `self.compressor` | `PreCompressorFactory` |
| `config.topic_segment` | Topic segmenter | `self.segmenter` | `TopicSegmenterFactory` |
| `config.topic_segment` | Sensory memory buffer | `self.senmem_buffer_manager` | `SenMemBufferManager` |
| Always | Memory manager | `self.manager` | `MemoryManagerFactory` |
| Always | Short-term memory buffer | `self.shortmem_buffer_manager` | `ShortMemBufferManager` |
| `'embedding'` or `'hybrid'` | Text embedder | `self.text_embedder` | `TextEmbedderFactory` |
| `'context'` or `'hybrid'` | Context retriever | `self.context_retriever` | `ContextRetrieverFactory` |
| `'embedding'` or `'hybrid'` | Embedding retriever | `self.embedding_retriever` | `EmbeddingRetrieverFactory` |
| `config.graph_mem` | Graph memory | `self.graph` | `GraphMem` (direct) |

Sources: [src/lightmem/memory/lightmem.py:137-182]()

---

### Token Statistics Initialization

The constructor always initializes a `token_stats` dictionary to track API usage across operations:

```python
self.token_stats = {
    "add_memory_calls": 0,
    "add_memory_prompt_tokens": 0,
    "add_memory_completion_tokens": 0,
    "add_memory_total_tokens": 0,
    "update_calls": 0,
    "update_prompt_tokens": 0,
    "update_completion_tokens": 0,
    "update_total_tokens": 0,
    "embedding_calls": 0,
    "embedding_total_tokens": 0,
}
```

This tracking is used throughout the lifecycle of the instance. Access statistics via the `get_token_statistics()` method (see [LightMemory Class](#5.1)).

Sources: [src/lightmem/memory/lightmem.py:142-153]()

---

### Buffer Manager Initialization

Two buffer managers are initialized with specific token limits:

**Sensory Memory Buffer** (conditional, only if `config.topic_segment == True`):
- Created via `SenMemBufferManager(max_tokens=self.segmenter.buffer_len, tokenizer=self.segmenter.tokenizer)`
- Uses the segmenter's tokenizer and buffer length
- Accumulates messages before topic-based segmentation

**Short-Term Memory Buffer** (always initialized):
- Created via `ShortMemBufferManager(max_tokens=512, tokenizer=...)`
- Hardcoded to 512 tokens maximum
- Uses the memory manager's tokenizer if available, otherwise falls back to the model name
- Tracks when memory extraction threshold is reached

Sources: [src/lightmem/memory/lightmem.py:163-166]()

---

### Component Dependency Graph

This diagram shows the code-level dependencies between initialized components:

```mermaid
graph TB
    Config["BaseMemoryConfigs<br/>(input parameter)"]
    
    Config -->|"config.logging"| LoggingApply["logging.apply()"]
    LoggingApply --> Logger["self.logger"]
    
    Config -->|"config.pre_compressor"| PreCompFact["PreCompressorFactory"]
    PreCompFact --> Compressor["self.compressor"]
    
    Config -->|"config.topic_segmenter<br/>config.precomp_topic_shared"| TopicSegFact["TopicSegmenterFactory"]
    Compressor -.->|"shared if precomp_topic_shared"| TopicSegFact
    TopicSegFact --> Segmenter["self.segmenter"]
    
    Segmenter -->|"buffer_len, tokenizer"| SenBuf["self.senmem_buffer_manager<br/>SenMemBufferManager"]
    
    Config -->|"config.memory_manager"| MemMgrFact["MemoryManagerFactory"]
    MemMgrFact --> Manager["self.manager"]
    
    Manager -->|"tokenizer or model name"| ShortBuf["self.shortmem_buffer_manager<br/>ShortMemBufferManager"]
    
    Config -->|"config.text_embedder"| TextEmbedFact["TextEmbedderFactory"]
    TextEmbedFact --> TextEmbed["self.text_embedder"]
    
    Config -->|"config.context_retriever"| CtxRetFact["ContextRetrieverFactory"]
    CtxRetFact --> CtxRet["self.context_retriever"]
    
    Config -->|"config.embedding_retriever"| EmbedRetFact["EmbeddingRetrieverFactory"]
    EmbedRetFact --> EmbedRet["self.embedding_retriever"]
    
    Config -->|"config.graph_mem"| GraphImport["from .graph import GraphMem"]
    GraphImport --> Graph["self.graph<br/>GraphMem instance"]
    
    Config --> TokenStats["self.token_stats<br/>(dict)"]
    Config --> ConfigStore["self.config<br/>(stored reference)"]
    Config --> RetrieveStrat["self.retrieve_strategy<br/>(string)"]
```

Sources: [src/lightmem/memory/lightmem.py:107-182]()

---

## The `from_config()` Class Method

### Method Signature

```python
@classmethod
def from_config(cls, config: Dict[str, Any]):
```

**Parameters:**
- `config` (`Dict[str, Any]`): Dictionary containing configuration parameters matching the `BaseMemoryConfigs` schema

**Returns:** `LightMemory` instance

**Raises:**
- `ValidationError`: If the configuration dictionary does not match the `BaseMemoryConfigs` Pydantic schema

Sources: [src/lightmem/memory/lightmem.py:184-191]()

---

### Configuration Validation Flow

The `from_config()` method adds Pydantic validation before construction:

```mermaid
flowchart TD
    Input["config: Dict[str, Any]<br/>(JSON-like dictionary)"]
    
    Input --> Validate["BaseMemoryConfigs(**config)<br/>Pydantic validation"]
    
    Validate -->|Success| ConfigObj["configs: BaseMemoryConfigs<br/>(validated object)"]
    Validate -->|ValidationError| PrintErr["Print error message<br/>to console"]
    PrintErr --> Raise["Raise ValidationError"]
    
    ConfigObj --> Constructor["cls(configs)<br/>Call __init__()"]
    Constructor --> Return["Return LightMemory instance"]
    
    Raise -.->|"Exception propagates"| End["Caller handles error"]
    Return --> End
```

Sources: [src/lightmem/memory/lightmem.py:184-191]()

---

### Usage Pattern

The `from_config()` method is the recommended way to create `LightMemory` instances when loading configuration from JSON files or dictionaries:

**Direct constructor usage:**
```python
from lightmem.configs.base import BaseMemoryConfigs
from lightmem.memory.lightmem import LightMemory

# Requires pre-validated config object
config_obj = BaseMemoryConfigs(...)
memory = LightMemory(config_obj)
```

**Using from_config() (recommended):**
```python
from lightmem.memory.lightmem import LightMemory
import json

# Load from JSON file
with open("config.json") as f:
    config_dict = json.load(f)

# Validation happens automatically
memory = LightMemory.from_config(config_dict)
```

The `from_config()` method provides:
1. **Automatic validation** - Pydantic checks all fields and types
2. **Clear error messages** - Validation errors are printed before raising
3. **Dictionary support** - Works directly with JSON-loaded dictionaries

Sources: [src/lightmem/memory/lightmem.py:184-191]()

---

### Validation Error Handling

When validation fails, the error is printed and then re-raised:

```python
try:
    configs = BaseMemoryConfigs(**config)
except ValidationError as e:
    print(f"Configuration validation error: {e}")
    raise
```

This design ensures that:
- Configuration errors are visible in console output
- The exception propagates for proper error handling by callers
- Detailed Pydantic error messages explain what went wrong

Sources: [src/lightmem/memory/lightmem.py:186-190]()

---

## Initialization Sequence Summary

The complete initialization sequence with concrete class names:

```mermaid
sequenceDiagram
    participant Caller
    participant from_config as "LightMemory.from_config()"
    participant Pydantic as "BaseMemoryConfigs"
    participant __init__ as "LightMemory.__init__()"
    participant Factories as "Component Factories"
    
    Caller->>from_config: config: Dict[str, Any]
    from_config->>Pydantic: **config
    
    alt Validation Success
        Pydantic-->>from_config: BaseMemoryConfigs instance
        from_config->>__init__: configs
    else Validation Error
        Pydantic-->>from_config: ValidationError
        from_config->>Caller: print + raise ValidationError
    end
    
    __init__->>__init__: Apply logging (if configured)
    __init__->>__init__: Initialize logger
    __init__->>__init__: Initialize token_stats
    __init__->>__init__: Store config reference
    
    alt config.pre_compress
        __init__->>Factories: PreCompressorFactory.from_config()
        Factories-->>__init__: self.compressor
    end
    
    alt config.topic_segment
        __init__->>Factories: TopicSegmenterFactory.from_config()
        Factories-->>__init__: self.segmenter
        __init__->>__init__: Create SenMemBufferManager
    end
    
    __init__->>Factories: MemoryManagerFactory.from_config()
    Factories-->>__init__: self.manager
    __init__->>__init__: Create ShortMemBufferManager
    
    alt index_strategy requires embedding
        __init__->>Factories: TextEmbedderFactory.from_config()
        Factories-->>__init__: self.text_embedder
    end
    
    alt retrieve_strategy == context/hybrid
        __init__->>Factories: ContextRetrieverFactory.from_config()
        Factories-->>__init__: self.context_retriever
    end
    
    alt retrieve_strategy == embedding/hybrid
        __init__->>Factories: EmbeddingRetrieverFactory.from_config()
        Factories-->>__init__: self.embedding_retriever
    end
    
    alt config.graph_mem
        __init__->>__init__: Import and create GraphMem
    end
    
    __init__-->>from_config: LightMemory instance
    from_config-->>Caller: LightMemory instance
```

Sources: [src/lightmem/memory/lightmem.py:107-191]()

---

## Instance Attributes After Initialization

After successful initialization, a `LightMemory` instance will have the following attributes:

| Attribute | Type | Always Present? | Description |
|-----------|------|-----------------|-------------|
| `self.logger` | `Logger` | Yes | Logger instance for this component |
| `self.token_stats` | `dict` | Yes | Token usage statistics dictionary |
| `self.config` | `BaseMemoryConfigs` | Yes | Stored configuration reference |
| `self.compressor` | `PreCompressor` | Conditional | Pre-compression backend (if enabled) |
| `self.segmenter` | `TopicSegmenter` | Conditional | Topic segmentation backend (if enabled) |
| `self.senmem_buffer_manager` | `SenMemBufferManager` | Conditional | Sensory memory buffer (if segmentation enabled) |
| `self.manager` | `MemoryManager` | Yes | Memory manager backend for extraction |
| `self.shortmem_buffer_manager` | `ShortMemBufferManager` | Yes | Short-term memory buffer |
| `self.text_embedder` | `TextEmbedder` | Conditional | Text embedding backend (if indexing with embeddings) |
| `self.retrieve_strategy` | `str` | Yes | Retrieval strategy identifier |
| `self.context_retriever` | `ContextRetriever` | Conditional | BM25 context retriever (if using context strategy) |
| `self.embedding_retriever` | `EmbeddingRetriever` | Conditional | Vector DB retriever (if using embedding strategy) |
| `self.graph` | `GraphMem` | Conditional | Graph memory store (if enabled) |

Sources: [src/lightmem/memory/lightmem.py:107-182]()

---

## Related API Documentation

- [add_memory() Method](#5.1.2) - Adding memories after initialization
- [retrieve() Method](#5.1.3) - Retrieving stored memories
- [Configuration Classes](#5.3) - Details on `BaseMemoryConfigs` and related classes
- [Factory Pattern and Component Selection](#3.5) - How factories create backend components

---

