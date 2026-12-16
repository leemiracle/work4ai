<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 4 Configuration Guide · fetched 2026-11-19 -->

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide to configuring LightMem. All system behaviors—from message pre-processing and memory extraction to retrieval strategies and storage—are controlled through the `BaseMemoryConfigs` configuration class. This page introduces the configuration architecture and the major configuration categories.

For detailed API documentation of the configuration classes themselves, see [Configuration Classes](#5.3). For practical examples of common configuration patterns, see [Custom Configuration Examples](#8.3).

---

## Configuration Architecture

LightMem uses a hierarchical configuration system where a single `BaseMemoryConfigs` object controls all framework components. Configuration can be provided as:

- **Python dictionary** - passed to `LightMemory.from_config(config_dict)`
- **Configuration object** - instantiated `BaseMemoryConfigs` passed to `LightMemory.__init__()`
- **JSON file** - loaded and parsed into a dictionary

The configuration system follows a modular design where each major component (pre-compressor, memory manager, embedder, retriever) has its own sub-configuration object.

### Configuration Loading Flow

```mermaid
flowchart TD
    User["User provides config_dict"] --> FromConfig["LightMemory.from_config()"]
    FromConfig --> ParseDict["BaseMemoryConfigs.from_dict()"]
    
    ParseDict --> ValidateTop["Validate top-level fields"]
    ValidateTop --> CreateSub["Create sub-config objects"]
    
    CreateSub --> PreComp["PreCompressorConfig"]
    CreateSub --> Topic["TopicSegmenterConfig"]
    CreateSub --> MemMgr["MemoryManagerConfig"]
    CreateSub --> TextEmb["TextEmbedderConfig"]
    CreateSub --> CtxRet["ContextRetrieverConfig"]
    CreateSub --> EmbRet["EmbeddingRetrieverConfig"]
    CreateSub --> Log["LoggingConfig"]
    
    PreComp --> InitComp["Initialize Components"]
    Topic --> InitComp
    MemMgr --> InitComp
    TextEmb --> InitComp
    CtxRet --> InitComp
    EmbRet --> InitComp
    Log --> InitComp
    
    InitComp --> Factory["Factory Pattern creates backends"]
    Factory --> LM["LightMemory instance ready"]
```

**Sources:** [README.md:167-241](), [README.md:454-483]()

### Configuration Class Hierarchy

```mermaid
classDiagram
    class BaseMemoryConfigs {
        +bool pre_compress
        +bool topic_segment
        +bool metadata_generate
        +bool text_summary
        +str messages_use
        +float extract_threshold
        +str index_strategy
        +str retrieve_strategy
        +str update
        +PreCompressorConfig pre_compressor
        +TopicSegmenterConfig topic_segmenter
        +MemoryManagerConfig memory_manager
        +TextEmbedderConfig text_embedder
        +ContextRetrieverConfig context_retriever
        +EmbeddingRetrieverConfig embedding_retriever
        +LoggingConfig logging
        +from_dict()
    }
    
    class PreCompressorConfig {
        +str model_name
        +dict configs
        +LLMLinguaConfig llmlingua_config
    }
    
    class TopicSegmenterConfig {
        +str model_name
        +dict configs
    }
    
    class MemoryManagerConfig {
        +str model_name
        +dict configs
        +str model
        +str api_key
        +int max_tokens
    }
    
    class TextEmbedderConfig {
        +str model_name
        +dict configs
        +str model
        +int embedding_dims
    }
    
    class ContextRetrieverConfig {
        +str model_name
        +dict configs
        +BM25Config bm25_config
    }
    
    class EmbeddingRetrieverConfig {
        +str model_name
        +dict configs
        +str collection_name
        +str path
    }
    
    class LoggingConfig {
        +str level
        +bool file_enabled
        +str log_dir
    }
    
    BaseMemoryConfigs --> PreCompressorConfig
    BaseMemoryConfigs --> TopicSegmenterConfig
    BaseMemoryConfigs --> MemoryManagerConfig
    BaseMemoryConfigs --> TextEmbedderConfig
    BaseMemoryConfigs --> ContextRetrieverConfig
    BaseMemoryConfigs --> EmbeddingRetrieverConfig
    BaseMemoryConfigs --> LoggingConfig
```

**Sources:** [README.md:184-238]()

---

## Configuration Categories

LightMem configuration is organized into several functional categories. Each category controls a specific aspect of the memory management pipeline.

### Processing Pipeline Configuration

| Category | Config Field | Child Page | Purpose |
|----------|-------------|------------|---------|
| **Pre-Compression** | `pre_compress`, `pre_compressor` | [4.2](#4.2) | Reduce message size before processing using LLMLingua-2 or entropy compression |
| **Topic Segmentation** | `topic_segment`, `topic_segmenter` | [4.3](#4.3) | Split long conversations into semantic topic segments |
| **Memory Management** | `memory_manager`, `messages_use`, `metadata_generate`, `text_summary` | [4.4](#4.4) | Configure LLM backend for extracting metadata and summaries |
| **Embedding & Indexing** | `index_strategy`, `text_embedder`, `multimodal_embedder` | [4.5](#4.5) | Configure vector embeddings and indexing strategy |
| **Retrieval** | `retrieve_strategy`, `context_retriever`, `embedding_retriever` | [4.6](#4.6) | Configure how memories are retrieved at query time |
| **Storage** | `history_db_path`, `kv_cache_path`, `embedding_retriever.configs.path` | [4.8](#4.8) | Configure persistent storage locations |
| **Updates** | `update`, `extract_threshold` | [6.1](#6.1) | Control online vs offline memory updates |
| **Logging** | `logging` | [4.7](#4.7) | Configure logging levels and output |

**Sources:** [README.md:454-483]()

---

## Core Configuration Fields

The following table lists the top-level fields in `BaseMemoryConfigs` that control overall system behavior.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `pre_compress` | `bool` | `False` | Enable message compression before storage |
| `topic_segment` | `bool` | `False` | Enable topic-based conversation segmentation |
| `precomp_topic_shared` | `bool` | `False` | Share intermediate results between pre-compression and topic segmentation |
| `messages_use` | `str` | `'user_only'` | Which messages to use for metadata extraction: `'user_only'`, `'assistant_only'`, or `'hybrid'` |
| `metadata_generate` | `bool` | `True` | Extract keywords, entities, and other metadata |
| `text_summary` | `bool` | `True` | Generate text summaries of conversations |
| `extract_threshold` | `float` | `0.5` | Threshold (0.0-1.0) for importance-based extraction |
| `index_strategy` | `str` | `None` | How to index memories: `'embedding'`, `'context'`, `'hybrid'`, or `None` |
| `retrieve_strategy` | `str` | `'embedding'` | How to retrieve memories: `'embedding'`, `'context'`, or `'hybrid'` |
| `update` | `str` | `'offline'` | When to update memories: `'online'` (immediate) or `'offline'` (batch) |
| `kv_cache` | `bool` | `False` | Enable KV cache for LLM acceleration |
| `graph_mem` | `bool` | `False` | Enable graph-based memory organization |
| `version` | `str` | `'v1.1'` | Configuration schema version |

**Sources:** [README.md:459-483]()

---

## Backend Selection via Factories

LightMem uses the factory pattern to instantiate different backend implementations. The `model_name` field in each sub-configuration determines which backend factory is invoked.

```mermaid
flowchart LR
    subgraph "Configuration"
        PreCompConf["pre_compressor:<br/>model_name='llmlingua-2'"]
        MemMgrConf["memory_manager:<br/>model_name='openai'"]
        EmbedConf["text_embedder:<br/>model_name='huggingface'"]
        RetConf["embedding_retriever:<br/>model_name='qdrant'"]
    end
    
    subgraph "Factories"
        PreCompFact["PreCompressorFactory.create()"]
        MemMgrFact["MemoryManagerFactory.create()"]
        EmbedFact["TextEmbedderFactory.create()"]
        RetFact["RetrieverFactory.create()"]
    end
    
    subgraph "Backend Instances"
        LLMLingua["LLMLingua2Compressor"]
        OpenAI["OpenAIMemoryManager"]
        HF["HuggingFaceTextEmbedder"]
        Qdrant["QdrantRetriever"]
    end
    
    PreCompConf --> PreCompFact
    MemMgrConf --> MemMgrFact
    EmbedConf --> EmbedFact
    RetConf --> RetFact
    
    PreCompFact --> LLMLingua
    MemMgrFact --> OpenAI
    EmbedFact --> HF
    RetFact --> Qdrant
```

**Sources:** [README.md:149-161]()

### Supported Backend Values

The following table lists the recognized `model_name` values for each factory. These strings are case-sensitive and must match exactly.

| Factory | Recognized `model_name` Values | Config Page |
|---------|-------------------------------|-------------|
| `PreCompressorFactory` | `llmlingua-2`, `entropy_compress` | [4.2](#4.2) |
| `TopicSegmenterFactory` | `llmlingua-2` | [4.3](#4.3) |
| `MemoryManagerFactory` | `openai`, `deepseek`, `ollama`, `vllm`, `vllm_offline`, `transformers` | [4.4](#4.4) |
| `TextEmbedderFactory` | `huggingface`, `openai` | [4.5](#4.5) |
| `MMEmbedderFactory` | `huggingface` | [4.5](#4.5) |
| `EmbeddingRetrieverFactory` | `qdrant` | [4.6](#4.6) |
| `ContextRetrieverFactory` | `BM25` | [4.6.1](#4.6.1) |

**Sources:** [README.md:153-160]()

---

## Minimal Configuration Example

The following example shows a minimal configuration that uses default values for most options:

```python
config_dict = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "your-api-key",
        }
    },
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {
            "model": "all-MiniLM-L6-v2",
            "embedding_dims": 384,
        }
    },
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "my_memories",
            "embedding_model_dims": 384,
            "path": "./qdrant_storage",
        }
    }
}

lightmem = LightMemory.from_config(config_dict)
```

This minimal configuration:
- Uses OpenAI GPT-4o-mini for memory management
- Uses HuggingFace SentenceTransformers for embeddings
- Uses Qdrant for vector storage
- Disables pre-compression and topic segmentation (defaults to `False`)
- Uses embedding-based retrieval (default)
- Uses offline updates (default)

**Sources:** [README.md:167-241]()

---

## Full-Featured Configuration Example

The following example shows a comprehensive configuration that enables all major features:

```python
config_dict = {
    # Pre-processing
    "pre_compress": True,
    "pre_compressor": {
        "model_name": "llmlingua-2",
        "configs": {
            "llmlingua_config": {
                "model_name": "/path/to/llmlingua-2-model",
                "device_map": "cuda",
                "use_llmlingua2": True,
            },
        }
    },
    "topic_segment": True,
    "precomp_topic_shared": True,
    "topic_segmenter": {
        "model_name": "llmlingua-2",
    },
    
    # Memory extraction
    "messages_use": "hybrid",
    "metadata_generate": True,
    "text_summary": True,
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "your-api-key",
            "max_tokens": 16000,
            "openai_base_url": "https://api.openai.com/v1",
        }
    },
    "extract_threshold": 0.7,
    
    # Indexing
    "index_strategy": "hybrid",
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {
            "model": "/path/to/all-MiniLM-L6-v2",
            "embedding_dims": 384,
            "model_kwargs": {"device": "cuda"},
        },
    },
    
    # Retrieval
    "retrieve_strategy": "hybrid",
    "context_retriever": {
        "model_name": "BM25",
        "configs": {
            "bm25_config": {
                "k1": 1.5,
                "b": 0.75,
            }
        }
    },
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "full_featured_memory",
            "embedding_model_dims": 384,
            "path": "./qdrant_data", 
        }
    },
    
    # Storage
    "history_db_path": "./memory_history.db",
    "kv_cache": True,
    "kv_cache_path": "./kv_cache.db",
    
    # Updates
    "update": "offline",
    
    # Logging
    "logging": {
        "level": "INFO",
        "file_enabled": True,
        "log_dir": "./logs",
    }
}
```

**Sources:** [README.md:184-238]()

---

## Configuration Validation and Defaults

When `BaseMemoryConfigs.from_dict()` is called, the following validation and defaulting occurs:

1. **Required fields**: If `memory_manager` is not provided, an error is raised
2. **Conditional requirements**: 
   - If `index_strategy` or `retrieve_strategy` includes `'embedding'`, then `text_embedder` and `embedding_retriever` must be provided
   - If `retrieve_strategy` includes `'context'`, then `context_retriever` must be provided
   - If `pre_compress=True`, then `pre_compressor` must be provided
   - If `topic_segment=True`, then `topic_segmenter` must be provided
3. **Default paths**: Storage paths are auto-generated in the `.lightmem` directory if not specified
4. **Sub-config instantiation**: Dictionary configs are converted to typed config objects (e.g., `MemoryManagerConfig`)

### Configuration to Component Mapping

```mermaid
flowchart TD
    BaseConf["BaseMemoryConfigs"]
    
    BaseConf --> CheckPre{"pre_compress<br/>== True?"}
    CheckPre -->|Yes| InitPre["PreCompressor initialized<br/>from pre_compressor config"]
    CheckPre -->|No| SkipPre["PreCompressor = None"]
    
    BaseConf --> CheckTopic{"topic_segment<br/>== True?"}
    CheckTopic -->|Yes| InitTopic["TopicSegmenter initialized<br/>from topic_segmenter config"]
    CheckTopic -->|No| SkipTopic["TopicSegmenter = None"]
    
    BaseConf --> AlwaysMgr["MemoryManager always<br/>initialized from<br/>memory_manager config"]
    
    BaseConf --> CheckIndex{"index_strategy<br/>!= None?"}
    CheckIndex -->|Yes| InitEmbed["TextEmbedder initialized<br/>from text_embedder config"]
    CheckIndex -->|No| SkipEmbed["TextEmbedder = None"]
    
    BaseConf --> CheckRetrieve{"retrieve_strategy"}
    CheckRetrieve -->|embedding| InitEmbedRet["EmbeddingRetriever<br/>required"]
    CheckRetrieve -->|context| InitCtxRet["ContextRetriever<br/>required"]
    CheckRetrieve -->|hybrid| InitBoth["Both retrievers<br/>required"]
```

**Sources:** [README.md:454-483]()

---

## Strategy Combinations and Compatibility

Not all configuration combinations are valid. The following table shows compatible strategy combinations:

| `index_strategy` | `retrieve_strategy` | Requirements | Use Case |
|------------------|---------------------|--------------|----------|
| `'embedding'` | `'embedding'` | `text_embedder`, `embedding_retriever` | Pure semantic search |
| `'context'` | `'context'` | `context_retriever` | Pure keyword/BM25 search |
| `'hybrid'` | `'hybrid'` | `text_embedder`, `embedding_retriever`, `context_retriever` | Two-stage retrieval with filtering + reranking |
| `'embedding'` | `'hybrid'` | All retrieval components | ⚠️ Hybrid retrieval but only embedding indexed |
| `None` | `'embedding'` | ❌ Invalid | Cannot retrieve embeddings if not indexed |
| `'context'` | `'embedding'` | ❌ Invalid | Cannot retrieve embeddings if not indexed |

**Best practice**: Match `index_strategy` and `retrieve_strategy` for optimal performance.

**Sources:** [README.md:471-477]()

---

## Environment Variables and Security

Configuration often contains sensitive information like API keys. LightMem supports loading values from environment variables:

```python
import os

config_dict = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": os.getenv("OPENAI_API_KEY"),
            "openai_base_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        }
    }
}
```

### Common Environment Variables

| Variable | Purpose | Used By |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication | OpenAI memory manager, OpenAI embedder |
| `OPENAI_BASE_URL` | Custom OpenAI endpoint | OpenAI memory manager, OpenAI embedder |
| `DEEPSEEK_API_KEY` | DeepSeek API authentication | DeepSeek memory manager |
| `DEEPSEEK_BASE_URL` | DeepSeek endpoint | DeepSeek memory manager |
| `HF_HOME` | HuggingFace cache directory | HuggingFace embedder, transformers |
| `CUDA_VISIBLE_DEVICES` | GPU device selection | All CUDA-enabled components |

**Sources:** [README.md:178-210]()

---

## Configuration for Different Deployment Scenarios

### Cloud API Deployment

For production deployments using cloud APIs with minimal local compute:

```python
config_dict = {
    "pre_compress": False,  # Minimize local processing
    "topic_segment": False,
    "memory_manager": {
        "model_name": "openai",
        "configs": {"model": "gpt-4o-mini", "api_key": "..."}
    },
    "text_embedder": {
        "model_name": "openai",  # Use API embeddings
        "configs": {"model": "text-embedding-3-small"}
    },
    "index_strategy": "embedding",
    "retrieve_strategy": "embedding",
    "update": "offline",  # Batch updates to reduce API calls
}
```

### Local Deployment

For privacy-sensitive deployments running entirely locally:

```python
config_dict = {
    "pre_compress": True,  # Local compression to reduce storage
    "pre_compressor": {
        "model_name": "llmlingua-2",
        "configs": {"llmlingua_config": {"model_name": "local/path", "device_map": "cuda"}}
    },
    "memory_manager": {
        "model_name": "ollama",  # Local Ollama server
        "configs": {"model": "qwen2.5:32b"}
    },
    "text_embedder": {
        "model_name": "huggingface",  # Local embeddings
        "configs": {"model": "local/path/to/model", "model_kwargs": {"device": "cuda"}}
    },
    "update": "online",  # No API cost concerns
}
```

### Resource-Constrained Deployment

For edge devices or limited hardware:

```python
config_dict = {
    "pre_compress": False,  # Skip expensive compression
    "topic_segment": False,
    "metadata_generate": False,  # Minimize LLM calls
    "text_summary": False,
    "memory_manager": {
        "model_name": "ollama",
        "configs": {"model": "gemma2:2b"}  # Small model
    },
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {
            "model": "all-MiniLM-L6-v2",  # Small embedder
            "embedding_dims": 384,
            "model_kwargs": {"device": "cpu"}  # CPU only
        }
    },
    "retrieve_strategy": "context",  # BM25 is lightweight
    "context_retriever": {"model_name": "BM25"},
}
```

**Sources:** [README.md:167-241]()

---

## Next Steps

This page provided an overview of the LightMem configuration system. For detailed documentation of specific configuration categories:

- [BaseMemoryConfigs Overview](#4.1) - Detailed field reference
- [Pre-Compression Configuration](#4.2) - LLMLingua-2 and entropy compression
- [Topic Segmentation Configuration](#4.3) - Conversation segmentation
- [Memory Manager Configuration](#4.4) - LLM backend selection and parameters
- [Embedding and Indexing Configuration](#4.5) - Vector embeddings and indexing
- [Retrieval Strategy Configuration](#4.6) - Search strategies and retrieval
- [Logging Configuration](#4.7) - Logging system setup
- [Storage and Database Configuration](#4.8) - Persistent storage

For working examples, see [Custom Configuration Examples](#8.3).

---

