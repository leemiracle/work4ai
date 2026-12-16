<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose**: This page provides a high-level introduction to the LightMem framework, its architecture, and core capabilities. It explains what LightMem is, how its components interact, and where to find key code entities in the repository.

For detailed configuration options, see [Configuration Guide](#4). For API documentation, see [API Reference](#5). For installation instructions, see [Installation and Setup](#1.2).

---

## What is LightMem

LightMem is a memory management framework designed to provide Large Language Models (LLMs) and AI agents with long-term memory capabilities. It handles the complete lifecycle of conversational memory: ingesting messages, extracting structured facts, indexing for retrieval, and consolidating memories over time.

The framework addresses the context window limitations of LLMs by maintaining a persistent memory store that can be queried semantically or contextually. Rather than storing raw conversation history, LightMem uses LLMs to extract metadata, summaries, and structured facts, enabling efficient retrieval of relevant information.

**Sources**: [README.md:27-28](), [README.md:41]()

---

## Key Features

LightMem is designed around four core principles, as stated in the project documentation:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Lightweight & Efficient** | Minimal resource consumption with fast response times | Optional pre-compression (60-80% reduction), two-stage buffering, batch offline updates |
| **Easy to Use** | Simple API with minimal code required | `LightMemory.from_config()` initialization, `add_memory()` and `retrieve()` methods |
| **Flexible & Extensible** | Modular architecture with pluggable components | Factory pattern for backends, configuration-driven component selection |
| **Broad Compatibility** | Support for cloud and local LLM deployments | 6 LLM backends (OpenAI, DeepSeek, Ollama, vLLM, Transformers), multiple embedding providers |

**Sources**: [README.md:29-39]()

---

## Core Components

LightMem consists of several major subsystems that work together to provide memory capabilities. The following diagram shows the primary code entities and their relationships:

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Point"
        LightMemory["LightMemory<br/>(lightmem.py)"]
    end
    
    subgraph "Configuration System"
        BaseMemoryConfigs["BaseMemoryConfigs<br/>(base_memory_configs.py)"]
        MemMgrConfig["MemoryManagerConfig"]
        PreCompConfig["PreCompressorConfig"]
        TopicSegConfig["TopicSegmenterConfig"]
        EmbedderConfig["TextEmbedderConfig"]
        RetrieverConfig["EmbeddingRetrieverConfig"]
    end
    
    subgraph "Message Processing"
        MessageNormalizer["MessageNormalizer<br/>(normalizer.py)"]
        SenMemBufferManager["SenMemBufferManager<br/>(buffer_manager.py)"]
        ShortMemBufferManager["ShortMemBufferManager<br/>(buffer_manager.py)"]
    end
    
    subgraph "Pre-Processing"
        PreCompressor["PreCompressor<br/>(pre_compressor/)"]
        TopicSegmenter["TopicSegmenter<br/>(topic_segment/)"]
    end
    
    subgraph "Memory Management"
        MemoryManager["MemoryManager<br/>(memory_manager/)"]
        OpenAIManager["OpenAIMemoryManager<br/>(openai.py)"]
        OllamaManager["OllamaMemoryManager<br/>(ollama.py)"]
        TransformersManager["TransformersMemoryManager<br/>(transformers.py)"]
    end
    
    subgraph "Embeddings & Indexing"
        TextEmbedder["TextEmbedder<br/>(text_embedder/)"]
        EmbeddingRetriever["EmbeddingRetriever<br/>(retriever/)"]
        ContextRetriever["ContextRetriever<br/>(retriever/)"]
    end
    
    subgraph "Storage"
        HistoryDB["history.db<br/>(SQLite)"]
        QdrantStore["Qdrant Vector Store<br/>(embedding_retriever/)"]
        KVCacheDB["kv_cache.db<br/>(SQLite)"]
    end
    
    subgraph "Data Structures"
        MemoryEntry["MemoryEntry<br/>(dataclass)"]
    end
    
    LightMemory --> BaseMemoryConfigs
    BaseMemoryConfigs --> MemMgrConfig
    BaseMemoryConfigs --> PreCompConfig
    BaseMemoryConfigs --> TopicSegConfig
    BaseMemoryConfigs --> EmbedderConfig
    BaseMemoryConfigs --> RetrieverConfig
    
    LightMemory --> MessageNormalizer
    LightMemory --> SenMemBufferManager
    LightMemory --> ShortMemBufferManager
    LightMemory --> PreCompressor
    LightMemory --> TopicSegmenter
    LightMemory --> MemoryManager
    LightMemory --> TextEmbedder
    LightMemory --> EmbeddingRetriever
    LightMemory --> ContextRetriever
    
    MemoryManager --> OpenAIManager
    MemoryManager --> OllamaManager
    MemoryManager --> TransformersManager
    
    LightMemory --> MemoryEntry
    LightMemory --> HistoryDB
    LightMemory --> QdrantStore
    LightMemory --> KVCacheDB
```

### Component Descriptions

| Component | Location | Purpose |
|-----------|----------|---------|
| `LightMemory` | [src/lightmem/memory/lightmem.py]() | Main orchestrator class providing `add_memory()`, `retrieve()`, and update methods |
| `BaseMemoryConfigs` | [src/lightmem/configs/base_memory_configs.py]() | Configuration dataclass controlling all system behavior |
| `MessageNormalizer` | [src/lightmem/memory_toolkits/normalizer.py]() | Adds timestamps and weekday information to messages |
| `SenMemBufferManager` | [src/lightmem/memory_toolkits/buffer_manager.py]() | Accumulates messages for sensory memory stage |
| `ShortMemBufferManager` | [src/lightmem/memory_toolkits/buffer_manager.py]() | Tracks short-term memory extraction threshold |
| `PreCompressor` | [src/lightmem/factory/pre_compressor/]() | Compresses messages using LLMLingua-2 or entropy methods |
| `TopicSegmenter` | [src/lightmem/factory/topic_segment/]() | Segments conversations by topic boundaries |
| `MemoryManager` | [src/lightmem/factory/memory_manager/]() | Extracts metadata and summaries using LLMs |
| `TextEmbedder` | [src/lightmem/factory/text_embedder/]() | Generates vector embeddings for semantic search |
| `EmbeddingRetriever` | [src/lightmem/factory/retriever/embedding_retriever/]() | Retrieves memories using vector similarity |
| `ContextRetriever` | [src/lightmem/factory/retriever/context_retriever/]() | Retrieves memories using BM25 keyword matching |
| `MemoryEntry` | [src/lightmem/memory/memory_entry.py]() | Dataclass representing a single memory with metadata |

**Sources**: [README.md:136-147](), [src/lightmem/memory/lightmem.py](), [src/lightmem/configs/base_memory_configs.py]()

---

## System Architecture

The following diagram shows how data flows through LightMem from message input to memory storage and retrieval:

### Data Flow Architecture

```mermaid
flowchart TD
    Input["User Messages<br/>(list of dicts)"]
    
    Input --> Normalize["MessageNormalizer.normalize_messages()<br/>(normalizer.py:88-159)"]
    
    Normalize --> PreCompCheck{pre_compress?}
    
    PreCompCheck -->|True| PreComp["PreCompressor.compress()<br/>(llmlingua-2 or entropy)"]
    PreCompCheck -->|False| TopicCheck
    
    PreComp --> TopicCheck{topic_segment?}
    
    TopicCheck -->|True| TopicSeg["TopicSegmenter.segment()<br/>(topic_segment/)"]
    TopicCheck -->|False| SenBuffer
    
    TopicSeg --> SenBuffer["SenMemBufferManager<br/>accumulate messages"]
    
    SenBuffer --> TokenCheck{Token<br/>threshold?}
    
    TokenCheck -->|Exceeded| Cut["Cut at segment boundary"]
    TokenCheck -->|Not exceeded| SenBuffer
    
    Cut --> ShortBuffer["ShortMemBufferManager<br/>track extraction ratio"]
    
    ShortBuffer --> ExtractCheck{extract_threshold<br/>reached?}
    
    ExtractCheck -->|No| Wait["Wait for more input"]
    ExtractCheck -->|Yes| Extract["MemoryManager.extract_metadata()<br/>MemoryManager.summarize()"]
    
    Extract --> MemEntry["MemoryEntry objects<br/>(memory_entry.py)"]
    
    MemEntry --> Embed["TextEmbedder.embed_batch()<br/>(text_embedder/)"]
    
    Embed --> IndexStrat{index_strategy}
    
    IndexStrat -->|embedding| VectorDB["EmbeddingRetriever.add_memory_batch()<br/>Qdrant collection"]
    IndexStrat -->|context| ContextDB["ContextRetriever.add_memory_batch()<br/>BM25 index"]
    IndexStrat -->|hybrid| BothDB["Both Vector & Context"]
    
    VectorDB --> HistDB["history.db<br/>INSERT INTO memories"]
    ContextDB --> HistDB
    BothDB --> HistDB
    
    Query["retrieve(query)"] --> RetrieveStrat{retrieve_strategy}
    
    RetrieveStrat -->|embedding| VectorSearch["EmbeddingRetriever.retrieve_memories()"]
    RetrieveStrat -->|context| ContextSearch["ContextRetriever.retrieve_memories()"]
    RetrieveStrat -->|hybrid| HybridSearch["BM25 filter + Vector rerank"]
    
    VectorSearch --> Results["List of MemoryEntry"]
    ContextSearch --> Results
    HybridSearch --> Results
```

**Sources**: [src/lightmem/memory/lightmem.py:235-392](), [src/lightmem/memory/lightmem.py:394-476](), [src/lightmem/memory_toolkits/normalizer.py](), [src/lightmem/memory_toolkits/buffer_manager.py]()

---

## Entry Points and Interfaces

LightMem can be accessed through three primary interfaces:

### Python API

The main programmatic interface is the `LightMemory` class:

```python
from lightmem.memory.lightmem import LightMemory

# Initialize from configuration dictionary
lightmem = LightMemory.from_config(config_dict)

# Add memories
lightmem.add_memory(messages, force_segment=True, force_extract=True)

# Retrieve memories
results = lightmem.retrieve(query, limit=5)

# Offline updates
lightmem.construct_update_queue_all_entries()
lightmem.offline_update_all_entries(score_threshold=0.8)
```

**Sources**: [src/lightmem/memory/lightmem.py:67-163](), [README.md:167-278]()

### MCP Server

The Model Context Protocol server provides tool-based access for AI agents:

| Tool | Implementation | Purpose |
|------|----------------|---------|
| `get_timestamp` | [mcp/server.py:52-59]() | Returns current timestamp |
| `add_memory` | [mcp/server.py:61-94]() | Adds messages to memory |
| `retrieve_memory` | [mcp/server.py:96-117]() | Queries memory store |
| `offline_update` | [mcp/server.py:119-132]() | Triggers memory consolidation |
| `show_lightmem_instance` | [mcp/server.py:134-147]() | Displays current configuration |

The server uses lazy initialization via `get_or_create_lightmem()` to create a singleton `LightMemory` instance on first tool invocation.

**Sources**: [mcp/server.py:1-147](), [README.md:280-309]()

### Experiment Scripts

Pre-built experiment scripts demonstrate usage with different backends:

- `run_lightmem_qwen.py` - Uses Qwen models via Transformers/vLLM
- `run_lightmem_gpt.py` - Uses OpenAI GPT models
- `run_lightmem_transformers.py` - Uses local Transformers models
- `add_locomo.py` - Batch processing for LoCoMo dataset
- `search_locomo.py` - Retrieval evaluation on LoCoMo

**Sources**: [experiments/](), [README.md:122-126]()

---

## Backend Support

LightMem uses a factory pattern to support multiple backend implementations for each component type:

### Memory Manager Backends

```mermaid
graph LR
    Factory["MemoryManagerFactory.create_memory_manager()"]
    
    Factory --> OpenAI["OpenAIMemoryManager<br/>(openai.py)"]
    Factory --> DeepSeek["DeepSeekMemoryManager<br/>(deepseek.py)"]
    Factory --> Ollama["OllamaMemoryManager<br/>(ollama.py)"]
    Factory --> VLLMServer["VLLMMemoryManager<br/>(vllm.py)"]
    Factory --> VLLMOffline["VLLMOfflineMemoryManager<br/>(vllm_offline.py)"]
    Factory --> Transformers["TransformersMemoryManager<br/>(transformers.py)"]
```

Each `MemoryManager` subclass implements:
- `extract_metadata()` - Extracts categories, speakers, keywords, entities from messages
- `summarize()` - Generates text summaries of message content
- `update_memory()` - Consolidates similar memories

**Sources**: [src/lightmem/factory/memory_manager/](), [README.md:149-161]()

### Other Backend Types

| Component | Factory | Supported Backends |
|-----------|---------|-------------------|
| Pre-Compressor | `PreCompressorFactory` | `llmlingua-2`, `entropy_compress` |
| Topic Segmenter | `TopicSegmenterFactory` | `llmlingua-2` |
| Text Embedder | `TextEmbedderFactory` | `huggingface` (SentenceTransformers), `openai` |
| Embedding Retriever | `EmbeddingRetrieverFactory` | `qdrant` |
| Context Retriever | `ContextRetrieverFactory` | `BM25` |

**Sources**: [src/lightmem/factory/](), [README.md:153-161]()

---

## Memory Storage Schema

LightMem maintains several persistent stores:

### SQLite History Database

The `history.db` SQLite database stores memory entries with the following schema:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `memories` | Stores all memory entries | `id`, `text`, `summary`, `metadata`, `timestamp`, `weekday` |
| `conversations` | Tracks conversation sessions | `session_id`, `start_time`, `end_time` |

**Sources**: [src/lightmem/memory/lightmem.py:165-182]()

### Qdrant Vector Store

When `index_strategy` includes `"embedding"`, memories are indexed in Qdrant with:
- Vector embeddings from `TextEmbedder`
- Metadata fields for filtering (timestamp, weekday, categories, speakers)
- Configurable collection name via `EmbeddingRetrieverConfig`

**Sources**: [src/lightmem/factory/retriever/embedding_retriever/qdrant.py]()

### BM25 Context Index

When `index_strategy` includes `"context"`, an in-memory BM25 index is built for keyword-based retrieval.

**Sources**: [src/lightmem/factory/retriever/context_retriever/bm25.py]()

---

## Configuration System

All LightMem behavior is controlled through the `BaseMemoryConfigs` dataclass. The configuration hierarchy is:

```mermaid
graph TD
    Base["BaseMemoryConfigs<br/>(base_memory_configs.py)"]
    
    Base --> PreComp["pre_compress: bool<br/>pre_compressor: PreCompressorConfig"]
    Base --> Topic["topic_segment: bool<br/>topic_segmenter: TopicSegmenterConfig"]
    Base --> MemMgr["memory_manager: MemoryManagerConfig"]
    Base --> Embed["text_embedder: TextEmbedderConfig<br/>multimodal_embedder: MMEmbedderConfig"]
    Base --> Index["index_strategy: str<br/>embedding_retriever: EmbeddingRetrieverConfig<br/>context_retriever: ContextRetrieverConfig"]
    Base --> Retrieve["retrieve_strategy: str"]
    Base --> Update["update: str<br/>extract_threshold: float"]
    Base --> Storage["history_db_path: str<br/>kv_cache: bool<br/>kv_cache_path: str"]
    Base --> Logging["logging: LoggingConfig"]
```

Configuration can be provided as:
1. Dictionary passed to `LightMemory.from_config(config_dict)`
2. `BaseMemoryConfigs` object passed to `LightMemory.__init__(configs)`
3. JSON file loaded and parsed

**Sources**: [src/lightmem/configs/base_memory_configs.py](), [README.md:184-239](), [README.md:454-484]()

---

## Memory Update Mechanism

LightMem supports two update modes for memory consolidation:

### Online Updates
- Set `update: "online"` in configuration
- Memories are checked for consolidation immediately after extraction
- Higher latency but always up-to-date

### Offline Updates
- Set `update: "offline"` in configuration
- Updates are queued and processed in batch
- Lower per-operation latency, more efficient for high throughput
- Triggered via `construct_update_queue_all_entries()` and `offline_update_all_entries()`

The update process:
1. Retrieves similar existing memories using vector search
2. Calculates similarity scores
3. For scores above threshold, calls `MemoryManager.update_memory()` to merge
4. Updates or replaces memory entries

**Sources**: [src/lightmem/memory/lightmem.py:478-606](), [README.md:267-271]()

---

## Extension Points

The factory pattern enables easy extension of LightMem:

| Extension Point | Factory Class | Base Class | Registration Method |
|----------------|---------------|------------|---------------------|
| Memory Managers | `MemoryManagerFactory` | `BaseMemoryManager` | Register in factory dict |
| Pre-Compressors | `PreCompressorFactory` | `BasePreCompressor` | Register in factory dict |
| Topic Segmenters | `TopicSegmenterFactory` | `BaseTopicSegmenter` | Register in factory dict |
| Text Embedders | `TextEmbedderFactory` | `BaseTextEmbedder` | Register in factory dict |
| Retrievers | `EmbeddingRetrieverFactory`, `ContextRetrieverFactory` | `BaseEmbeddingRetriever`, `BaseContextRetriever` | Register in factory dict |

To add a new backend:
1. Implement the base class interface
2. Add factory registration mapping `"backend_name"` to implementation class
3. Reference via `model_name` field in configuration

**Sources**: [src/lightmem/factory/](), see [Adding New Memory Managers](#9.2.1) for detailed guide

---

## Evaluation Framework

LightMem includes a comprehensive evaluation system:

### Datasets

| Dataset | Location | Purpose |
|---------|----------|---------|
| LoCoMo | [datasets/locomo/]() | Long conversation understanding and retrieval |
| LongMemEval | Tutorial notebooks | Long-term memory retention testing |
| Multi-domain | Tutorial notebooks | Code assistant and travel planning scenarios |

### Evaluation Scripts

- `run_lightmem_qwen.py` - Evaluate with Qwen models
- `run_lightmem_gpt.py` - Evaluate with OpenAI models  
- `run_lightmem_transformers.py` - Evaluate with local models
- `naive_rag.py` - Baseline using Mem0
- `full_context.py` - Baseline with full context (no retrieval)
- `llm_judge.py` - GPT-4o-mini based evaluation

Results are tracked across multiple dimensions: accuracy, token usage, runtime, and memory construction cost.

**Sources**: [experiments/](), [README.md:311-452]()

---

## Directory Structure

```
LightMem/
├── src/lightmem/                    # Main package
│   ├── configs/                     # Configuration classes
│   │   └── base_memory_configs.py  # BaseMemoryConfigs
│   ├── factory/                     # Factory implementations
│   │   ├── memory_manager/          # LLM backends for extraction
│   │   ├── pre_compressor/          # Message compression
│   │   ├── topic_segment/           # Conversation segmentation
│   │   ├── text_embedder/           # Embedding generation
│   │   └── retriever/               # Memory retrieval
│   ├── memory/                      # Core memory management
│   │   ├── lightmem.py             # LightMemory main class
│   │   └── memory_entry.py         # MemoryEntry dataclass
│   └── memory_toolkits/            # Supporting utilities
│       ├── normalizer.py           # MessageNormalizer
│       ├── buffer_manager.py       # Buffer managers
│       └── utils.py                # Helper functions
├── mcp/                            # MCP server implementation
│   └── server.py                   # FastMCP server with tools
├── experiments/                    # Evaluation scripts
│   └── locomo/                     # LoCoMo experiments
├── datasets/                       # Benchmark datasets
└── tutorial-notebooks/             # Jupyter tutorials
```

**Sources**: [README.md:136-147]()

---

## Next Steps

- For installation instructions, see [Installation and Setup](#1.2)
- For first-time usage, see [Getting Started](#2)
- For detailed architecture, see [Core Concepts](#3)
- For configuration options, see [Configuration Guide](#4)
- For API documentation, see [API Reference](#5)

---

