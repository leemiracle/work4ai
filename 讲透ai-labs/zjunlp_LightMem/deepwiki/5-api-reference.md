<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 5 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



This page provides a comprehensive reference for the LightMem public API. It documents the main classes, methods, and configuration objects that developers interact with when using LightMem for memory management in LLM applications.

For step-by-step usage examples, see [Getting Started](#2). For detailed configuration options, see [Configuration Guide](#4). For architectural concepts, see [Core Concepts](#3).

## Scope of This Reference

This API reference covers:
- **Core Classes**: `LightMemory`, `MessageNormalizer`, `MemoryEntry`
- **Configuration Objects**: `BaseMemoryConfigs` and related configuration classes
- **Logging Utilities**: Functions for initializing and managing logging
- **Factory Components**: Internal factory classes for component creation (documented for extension purposes)

## API Architecture Overview

```mermaid
graph TB
    subgraph "User-Facing API Layer"
        User["Application Code"]
        
        subgraph "Primary Classes"
            LightMemory["LightMemory<br/>src/lightmem/memory/lightmem.py:104-597"]
            MessageNormalizer["MessageNormalizer<br/>src/lightmem/memory/lightmem.py:25-102"]
            MemoryEntry["MemoryEntry<br/>src/lightmem/memory/utils.py"]
        end
        
        subgraph "Configuration Classes"
            BaseMemoryConfigs["BaseMemoryConfigs<br/>src/lightmem/configs/base.py"]
            LoggingConfig["LoggingConfig<br/>src/lightmem/configs/logging/base.py"]
        end
        
        subgraph "Logging Utilities"
            GetLogger["get_logger()<br/>src/lightmem/configs/logging/utils.py"]
            InitLogging["init_logging()<br/>src/lightmem/configs/logging/utils.py"]
        end
    end
    
    subgraph "Internal Factory Layer"
        PreCompressorFactory["PreCompressorFactory"]
        TopicSegmenterFactory["TopicSegmenterFactory"]
        MemoryManagerFactory["MemoryManagerFactory"]
        TextEmbedderFactory["TextEmbedderFactory"]
        EmbeddingRetrieverFactory["EmbeddingRetrieverFactory"]
        ContextRetrieverFactory["ContextRetrieverFactory"]
    end
    
    subgraph "Memory Buffer Components"
        SenMemBufferManager["SenMemBufferManager<br/>src/lightmem/factory/memory_buffer/sensory_memory.py:4-114"]
        ShortMemBufferManager["ShortMemBufferManager"]
    end
    
    User --> LightMemory
    User --> BaseMemoryConfigs
    User --> MessageNormalizer
    
    LightMemory --> BaseMemoryConfigs
    LightMemory --> MessageNormalizer
    LightMemory --> MemoryEntry
    LightMemory --> GetLogger
    
    BaseMemoryConfigs --> LoggingConfig
    LoggingConfig --> InitLogging
    
    LightMemory --> PreCompressorFactory
    LightMemory --> TopicSegmenterFactory
    LightMemory --> MemoryManagerFactory
    LightMemory --> TextEmbedderFactory
    LightMemory --> EmbeddingRetrieverFactory
    LightMemory --> ContextRetrieverFactory
    
    LightMemory --> SenMemBufferManager
    LightMemory --> ShortMemBufferManager
```

**Sources**: [src/lightmem/memory/lightmem.py:1-597](), [src/lightmem/configs/base.py](), [src/lightmem/configs/logging/utils.py]()

## Core API Classes

The following table summarizes the main classes exposed by the LightMem API:

| Class | Location | Purpose | Key Methods |
|-------|----------|---------|-------------|
| `LightMemory` | [src/lightmem/memory/lightmem.py:104-597]() | Main entry point for memory management | `from_config()`, `add_memory()`, `retrieve()`, `online_update()`, `offline_update()`, `construct_update_queue_all_entries()`, `offline_update_all_entries()` |
| `MessageNormalizer` | [src/lightmem/memory/lightmem.py:25-102]() | Normalizes message timestamps and formats | `normalize_messages()` |
| `MemoryEntry` | [src/lightmem/memory/utils.py]() | Data class representing a single memory entry | Properties: `id`, `time_stamp`, `float_time_stamp`, `weekday`, `memory`, `category`, `subcategory` |
| `BaseMemoryConfigs` | [src/lightmem/configs/base.py]() | Configuration object for LightMemory | Validated fields for all memory configuration options |
| `LoggingConfig` | [src/lightmem/configs/logging/base.py]() | Configuration for logging system | `apply()` method to activate logging |

**Sources**: [src/lightmem/memory/lightmem.py:25-597](), [src/lightmem/memory/utils.py](), [src/lightmem/configs/base.py]()

## API Usage Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Config as "BaseMemoryConfigs"
    participant LM as "LightMemory"
    participant MN as "MessageNormalizer"
    participant VDB as "Vector Database<br/>(via embedding_retriever)"
    
    Note over App,Config: 1. Configuration Phase
    App->>Config: Create config dict
    App->>LM: LightMemory.from_config(config_dict)
    Config->>Config: Validate configuration
    Config-->>LM: Return validated configs
    LM->>LM: Initialize components<br/>(factories, buffers, embedders)
    LM-->>App: Return LightMemory instance
    
    Note over App,VDB: 2. Memory Addition Phase
    App->>LM: add_memory(messages)
    LM->>MN: normalize_messages(messages)
    MN-->>LM: Normalized messages
    LM->>LM: Pre-compress (optional)
    LM->>LM: Topic segment (optional)
    LM->>LM: Extract metadata
    LM->>LM: Create MemoryEntry objects
    LM->>VDB: Insert embeddings + payloads
    LM-->>App: Return result dict
    
    Note over App,VDB: 3. Retrieval Phase
    App->>LM: retrieve(query, limit, filters)
    LM->>LM: Embed query
    LM->>VDB: search(query_vector, limit, filters)
    VDB-->>LM: Return search results
    LM->>LM: Format results
    LM-->>App: Return formatted strings
    
    Note over App,VDB: 4. Maintenance Phase (Optional)
    App->>LM: construct_update_queue_all_entries()
    LM->>VDB: get_all()
    VDB-->>LM: All entries
    LM->>VDB: Update each entry with update_queue
    
    App->>LM: offline_update_all_entries(score_threshold)
    LM->>VDB: get_all()
    LM->>LM: Process updates via LLM
    LM->>VDB: Update or delete entries
```

**Sources**: [src/lightmem/memory/lightmem.py:104-597](), [README.md:104-256]()

## Primary Methods Reference

### LightMemory Class Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `from_config()` | `from_config(cls, config: Dict[str, Any])` | `LightMemory` | Class method to create instance from configuration dictionary. See [Initialization Methods](#5.1.1) |
| `__init__()` | `__init__(self, config: BaseMemoryConfigs)` | `None` | Initialize with validated configuration object. See [Initialization Methods](#5.1.1) |
| `add_memory()` | `add_memory(self, messages, *, force_segment: bool, force_extract: bool)` | `dict` | Add new memories from message history. See [add_memory() Method](#5.1.2) |
| `retrieve()` | `retrieve(self, query: str, limit: int, filters: dict)` | `str` | Retrieve relevant memory entries. See [retrieve() Method](#5.1.3) |
| `online_update()` | `online_update(self, memory_list: List)` | `None` | Perform immediate online update. See [Update Methods](#5.1.4) |
| `offline_update()` | `offline_update(self, memory_list: List, construct_update_queue_trigger: bool, offline_update_trigger: bool)` | `None` | Store memories for batch processing. See [Update Methods](#5.1.4) |
| `construct_update_queue_all_entries()` | `construct_update_queue_all_entries(self, top_k: int, keep_top_n: int, max_workers: int)` | `None` | Build update queues for all entries. See [Update Methods](#5.1.4) |
| `offline_update_all_entries()` | `offline_update_all_entries(self, score_threshold: float, max_workers: int)` | `None` | Process pending updates in batch. See [Update Methods](#5.1.4) |

**Sources**: [src/lightmem/memory/lightmem.py:104-597]()

### MessageNormalizer Class Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `__init__()` | `__init__(self, offset_ms: int = 1000)` | `None` | Initialize with timestamp offset for sequential messages |
| `normalize_messages()` | `normalize_messages(self, messages: Any)` | `List[Dict[str, Any]]` | Normalize message timestamps and add metadata. See [MessageNormalizer Class](#5.2) |

**Sources**: [src/lightmem/memory/lightmem.py:25-102]()

## Configuration API

```mermaid
graph LR
    subgraph "Configuration Entry Point"
        ConfigDict["config_dict<br/>(Python dict)"]
    end
    
    subgraph "BaseMemoryConfigs Fields"
        BaseMemoryConfigs["BaseMemoryConfigs"]
        
        PreCompressConfig["pre_compress: bool<br/>pre_compressor: PreCompressorConfig"]
        TopicSegmentConfig["topic_segment: bool<br/>topic_segmenter: TopicSegmenterConfig"]
        MemoryManagerCfg["metadata_generate: bool<br/>text_summary: bool<br/>memory_manager: MemoryManagerConfig"]
        IndexConfig["index_strategy: str<br/>text_embedder: TextEmbedderConfig"]
        RetrieveConfig["retrieve_strategy: str<br/>embedding_retriever: EmbeddingRetrieverConfig<br/>context_retriever: ContextRetrieverConfig"]
        UpdateConfig["update: str"]
        LogConfig["logging: LoggingConfig"]
    end
    
    subgraph "Component-Specific Configs"
        PreCompressorConfig["PreCompressorConfig<br/>model_name: str<br/>configs: dict"]
        TopicSegmenterConfig["TopicSegmenterConfig<br/>model_name: str<br/>configs: dict"]
        MemoryManagerConfig["MemoryManagerConfig<br/>model_name: str<br/>configs: dict"]
        TextEmbedderConfig["TextEmbedderConfig<br/>model_name: str<br/>configs: dict"]
        EmbeddingRetrieverConfig["EmbeddingRetrieverConfig<br/>model_name: str<br/>configs: dict"]
        LoggingConfig["LoggingConfig<br/>level: str<br/>file_enabled: bool<br/>log_dir: str"]
    end
    
    ConfigDict --> BaseMemoryConfigs
    BaseMemoryConfigs --> PreCompressConfig
    BaseMemoryConfigs --> TopicSegmentConfig
    BaseMemoryConfigs --> MemoryManagerCfg
    BaseMemoryConfigs --> IndexConfig
    BaseMemoryConfigs --> RetrieveConfig
    BaseMemoryConfigs --> UpdateConfig
    BaseMemoryConfigs --> LogConfig
    
    PreCompressConfig --> PreCompressorConfig
    TopicSegmentConfig --> TopicSegmenterConfig
    MemoryManagerCfg --> MemoryManagerConfig
    IndexConfig --> TextEmbedderConfig
    RetrieveConfig --> EmbeddingRetrieverConfig
    LogConfig --> LoggingConfig
```

**Sources**: [src/lightmem/configs/base.py](), [README.md:259-288]()

## Logging API

The logging system provides utilities for configuring and retrieving loggers throughout the LightMem system.

| Function | Location | Signature | Purpose |
|----------|----------|-----------|---------|
| `init_logging()` | [src/lightmem/configs/logging/utils.py]() | `init_logging(level, file_enabled, console_enabled, log_dir, log_filename, console_format, file_format)` | Initialize the root logger with specified configuration |
| `apply_logging_config()` | [src/lightmem/configs/logging/utils.py]() | `apply_logging_config(logging_config: LoggingConfig)` | Apply a LoggingConfig object to the logging system |
| `get_logger()` | [src/lightmem/configs/logging/utils.py]() | `get_logger(name: str)` | Retrieve a logger instance by name |

**Sources**: [src/lightmem/configs/logging/utils.py]()

## Data Structures

### MemoryEntry

The `MemoryEntry` class represents a single unit of stored memory with metadata:

```mermaid
classDiagram
    class MemoryEntry {
        +str id
        +str time_stamp
        +float float_time_stamp
        +str weekday
        +str category
        +str subcategory
        +str memory_class
        +str memory
        +str original_memory
        +str compressed_memory
    }
```

**Key Fields**:
- `id`: Unique identifier (UUID)
- `time_stamp`: ISO format timestamp string
- `float_time_stamp`: Unix timestamp (float) for efficient range queries
- `weekday`: Day of week (e.g., "Mon", "Tue")
- `memory`: The extracted/summarized memory content
- `original_memory`: Original unprocessed memory text
- `compressed_memory`: Token-compressed version

**Sources**: [src/lightmem/memory/utils.py](), [src/lightmem/memory/lightmem.py:321-329]()

## Factory Components

While primarily internal, factory classes are documented for developers extending LightMem with custom components:

| Factory | Location | Purpose | Supported Backends |
|---------|----------|---------|-------------------|
| `PreCompressorFactory` | [src/lightmem/factory/pre_compressor/factory.py]() | Create pre-compressor instances | `llmlingua-2`, `entropy_compress` |
| `TopicSegmenterFactory` | [src/lightmem/factory/topic_segmenter/factory.py]() | Create topic segmenter instances | `llmlingua-2` |
| `MemoryManagerFactory` | [src/lightmem/factory/memory_manager/factory.py]() | Create memory manager instances | `openai`, `deepseek` |
| `TextEmbedderFactory` | [src/lightmem/factory/text_embedder/factory.py]() | Create text embedder instances | `huggingface` |
| `EmbeddingRetrieverFactory` | [src/lightmem/factory/retriever/embeddingretriever/factory.py]() | Create embedding retriever instances | `qdrant` |
| `ContextRetrieverFactory` | [src/lightmem/factory/retriever/contextretriever/factory.py]() | Create context retriever instances | `BM25` |

**Sources**: [README.md:129-141](), [src/lightmem/memory/lightmem.py:12-17]()

## API Method Categories

### Initialization Methods
Methods for creating and configuring `LightMemory` instances. See [Initialization Methods](#5.1.1) for details:
- `LightMemory.__init__(config: BaseMemoryConfigs)`
- `LightMemory.from_config(config: Dict[str, Any])`

### Memory Ingestion Methods
Methods for adding new information to the memory system. See [add_memory() Method](#5.1.2) for details:
- `LightMemory.add_memory(messages, *, force_segment: bool = False, force_extract: bool = False)`

### Memory Retrieval Methods
Methods for querying stored memories. See [retrieve() Method](#5.1.3) for details:
- `LightMemory.retrieve(query: str, limit: int = 10, filters: dict = None)`

### Memory Update Methods
Methods for maintaining and consolidating stored memories. See [Update Methods](#5.1.4) for details:
- `LightMemory.online_update(memory_list: List)`
- `LightMemory.offline_update(memory_list: List, construct_update_queue_trigger: bool = False, offline_update_trigger: bool = False)`
- `LightMemory.construct_update_queue_all_entries(top_k: int = 20, keep_top_n: int = 10, max_workers: int = 8)`
- `LightMemory.offline_update_all_entries(score_threshold: float = 0.5, max_workers: int = 5)`

**Sources**: [src/lightmem/memory/lightmem.py:104-597]()

## Message Format Specifications

### Input Message Format

Messages passed to `add_memory()` must follow this structure:

```python
# Single message (dict)
message = {
    "role": "user" | "assistant",
    "content": "message text",
    "time_stamp": "2023/05/20 (Sat) 00:44"  # Session-level timestamp
}

# Multiple messages (list of dicts)
messages = [
    {"role": "user", "content": "...", "time_stamp": "..."},
    {"role": "assistant", "content": "...", "time_stamp": "..."},
]
```

### Normalized Message Format

After `MessageNormalizer.normalize_messages()` processes input messages:

```python
normalized_message = {
    "role": "user" | "assistant",
    "content": "message text",
    "time_stamp": "2023-05-20T00:44:00.000",  # ISO format with milliseconds
    "float_time_stamp": 1684540440.0,  # Unix timestamp
    "session_time": "2023/05/20 (Sat) 00:44",  # Original session timestamp
    "weekday": "Sat"  # Extracted weekday
}
```

**Sources**: [src/lightmem/memory/lightmem.py:25-102](), [src/lightmem/memory/lightmem.py:56-101]()

## Buffer Components

LightMem uses a two-tier buffering system for memory processing:

| Buffer | Class | Location | Purpose | Threshold |
|--------|-------|----------|---------|-----------|
| Sensory Memory | `SenMemBufferManager` | [src/lightmem/factory/memory_buffer/sensory_memory.py:4-114]() | Accumulate messages until segmentation threshold | `max_tokens` (default 512) |
| Short-term Memory | `ShortMemBufferManager` | [src/lightmem/factory/memory_buffer/short_term_memory.py]() | Accumulate segments until extraction threshold | Token-based threshold |

**Key Methods**:
- `SenMemBufferManager.add_messages(messages, segmenter, text_embedder)` - [src/lightmem/factory/memory_buffer/sensory_memory.py:15-35]()
- `SenMemBufferManager.cut_with_segmenter(segmenter, text_embedder, force_segment)` - [src/lightmem/factory/memory_buffer/sensory_memory.py:40-110]()

**Sources**: [src/lightmem/factory/memory_buffer/sensory_memory.py:4-114](), [src/lightmem/memory/lightmem.py:147-150]()

## Error Handling

### Configuration Validation Errors

`LightMemory.from_config()` validates configuration dictionaries using Pydantic. Invalid configurations raise `ValidationError`:

```python
try:
    lightmem = LightMemory.from_config(config_dict)
except ValidationError as e:
    print(f"Configuration validation error: {e}")
```

See [src/lightmem/memory/lightmem.py:168-174]() for implementation.

### Timestamp Parsing Errors

`MessageNormalizer.normalize_messages()` raises `ValueError` if timestamp format is invalid:

```python
# Raises ValueError if time_stamp format is invalid
normalized = normalizer.normalize_messages(messages)
```

Expected formats:
- `"2023/05/20 (Sat) 00:44"`
- `"2023-05-20 (Sat) 00:44:30"`
- ISO 8601 format strings

See [src/lightmem/memory/lightmem.py:35-54]() for parsing logic.

**Sources**: [src/lightmem/memory/lightmem.py:25-102](), [src/lightmem/memory/lightmem.py:167-174]()

## Thread Safety

The following methods use thread-safe operations for concurrent processing:

- `construct_update_queue_all_entries()` - Uses `ThreadPoolExecutor` with locks for parallel queue construction [src/lightmem/memory/lightmem.py:396-476]()
- `offline_update_all_entries()` - Uses `ThreadPoolExecutor` with locks for parallel updates [src/lightmem/memory/lightmem.py:478-554]()

Both methods accept a `max_workers` parameter to control concurrency level.

**Sources**: [src/lightmem/memory/lightmem.py:396-554]()

## Detailed Documentation

For in-depth documentation of specific components, see the following pages:

- **[LightMemory Class](#5.1)** - Complete reference for the main `LightMemory` class
  - [Initialization Methods](#5.1.1)
  - [add_memory() Method](#5.1.2)
  - [retrieve() Method](#5.1.3)
  - [Update Methods](#5.1.4)
- **[MessageNormalizer Class](#5.2)** - Message timestamp normalization
- **[Configuration Classes](#5.3)** - All configuration object details
- **[Logging Utilities](#5.4)** - Logging system functions

---

