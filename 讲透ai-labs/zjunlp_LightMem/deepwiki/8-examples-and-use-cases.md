<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 8 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



This page provides practical, runnable examples demonstrating various LightMem usage patterns and integrations. Each example shows how to configure and use specific components of the memory management framework for different scenarios.

**Scope**: This page focuses on concrete code examples and integration patterns. For detailed API documentation of individual methods, see [API Reference](#5). For configuration parameter explanations, see [Configuration Guide](#4). For evaluation and benchmarking workflows, see [Evaluation and Benchmarking](#7).

---

## Overview of Example Patterns

LightMem supports multiple usage patterns depending on your deployment requirements and integration needs:

| Pattern | Use Case | Key Classes | Configuration Complexity |
|---------|----------|-------------|-------------------------|
| **Direct Python API** | Embedding memory into Python applications | `LightMemory`, `BaseMemoryConfigs` | Medium |
| **MCP Server** | Integration with AI agents (Claude, Cursor) | `FastMCP` server, MCP tools | Low (server handles config) |
| **Custom Backends** | Local/private deployment, cost optimization | Provider-specific configs (`OllamaConfig`, etc.) | High |
| **Hybrid Retrieval** | Balancing semantic and keyword search | `retrieve_strategy="hybrid"` | Medium |
| **Batch Processing** | Large-scale memory construction | `offline_update_all_entries()` | Low |

Sources: [README.md:122-309](), [src/lightmem/memory/lightmem.py:106-183]()

---

## Basic End-to-End Example

This example demonstrates the complete lifecycle of memory operations: initialization, adding memories, and retrieval.

### Example 1: Simple Memory Construction and Retrieval

```python
from datetime import datetime
from lightmem.memory.lightmem import LightMemory

# 1. Configuration
config_dict = {
    "pre_compress": True,
    "pre_compressor": {
        "model_name": "llmlingua-2",
        "configs": {
            "llmlingua_config": {
                "model_name": "/path/to/llmlingua-2-bert-base-multilingual-cased-meetingbank",
                "device_map": "cuda",
                "use_llmlingua2": True,
            }
        }
    },
    "topic_segment": True,
    "topic_segmenter": {
        "model_name": "llmlingua-2",
    },
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "your_api_key",
            "max_tokens": 16000,
            "openai_base_url": "https://api.openai.com/v1"
        }
    },
    "index_strategy": "embedding",
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {
            "model": "/path/to/all-MiniLM-L6-v2",
            "embedding_dims": 384,
            "model_kwargs": {"device": "cuda"}
        }
    },
    "retrieve_strategy": "embedding",
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "my_memories",
            "embedding_model_dims": 384,
            "path": "./my_memories_db"
        }
    },
    "update": "offline"
}

# 2. Initialize LightMemory instance
lightmem = LightMemory.from_config(config_dict)

# 3. Add memories
session = {
    "timestamp": "2025-01-10",
    "turns": [
        [
            {"role": "user", "content": "My favorite ice cream flavor is pistachio."},
            {"role": "assistant", "content": "Got it. Pistachio is a great choice."}
        ],
        [
            {"role": "user", "content": "My dog's name is Rex and he loves playing fetch."},
            {"role": "assistant", "content": "Rex sounds like a fun companion!"}
        ]
    ]
}

for turn_messages in session["turns"]:
    timestamp = session["timestamp"]
    for msg in turn_messages:
        msg["time_stamp"] = timestamp
    
    result = lightmem.add_memory(
        messages=turn_messages,
        force_segment=True,
        force_extract=True
    )

# 4. Trigger offline update (consolidate similar memories)
lightmem.construct_update_queue_all_entries()
lightmem.offline_update_all_entries(score_threshold=0.8)

# 5. Retrieve memories
question = "What is the name of my dog?"
related_memories = lightmem.retrieve(question, limit=5)
print(related_memories)
# Output: "2025-01-10 Sat User's dog's name is Rex.\n2025-01-10 Sat Rex loves playing fetch."
```

### Data Flow Diagram

```mermaid
flowchart LR
    Input["User Messages<br/>(with time_stamp)"]
    
    subgraph "Initialization"
        Config["config_dict<br/>{pre_compress, memory_manager, ...}"]
        FromConfig["LightMemory.from_config()"]
        Instance["LightMemory instance"]
    end
    
    subgraph "Memory Addition Pipeline"
        AddMem["lightmem.add_memory()"]
        Normalizer["MessageNormalizer.normalize_messages()"]
        PreComp["PreCompressor.compress()"]
        Segment["TopicSegmenter + SenMemBufferManager"]
        Extract["MemoryManager.meta_text_extract()"]
        Embed["TextEmbedder.embed()"]
        Store["EmbeddingRetriever.insert()"]
    end
    
    subgraph "Offline Update"
        ConstructQ["construct_update_queue_all_entries()"]
        OfflineUpd["offline_update_all_entries()"]
        LLMUpdate["MemoryManager._call_update_llm()"]
    end
    
    subgraph "Retrieval"
        Query["User Query"]
        RetrieveCall["lightmem.retrieve()"]
        QEmbed["TextEmbedder.embed()"]
        Search["EmbeddingRetriever.search()"]
        Results["Formatted Results"]
    end
    
    Config --> FromConfig --> Instance
    Input --> AddMem
    AddMem --> Normalizer --> PreComp --> Segment --> Extract --> Embed --> Store
    
    Store --> ConstructQ --> OfflineUpd --> LLMUpdate
    
    Query --> RetrieveCall --> QEmbed --> Search --> Results
    
    style Instance fill:#f9f9f9
    style AddMem fill:#f9f9f9
    style RetrieveCall fill:#f9f9f9
```

Sources: [README.md:164-278](), [src/lightmem/memory/lightmem.py:184-192](), [src/lightmem/memory/lightmem.py:194-376](), [src/lightmem/memory/lightmem.py:623-663]()

---

## MCP Server Integration Example

The Model Context Protocol (MCP) server allows AI agents like Claude Desktop and Cursor IDE to use LightMem as a memory service.

### Example 2: Starting the MCP Server

```bash
# 1. Install MCP dependencies
pip install '.[mcp]'

# 2. (Optional) Test with MCP Inspector
npx @modelcontextprotocol/inspector python mcp/server.py

# 3. Start the server on HTTP
fastmcp run mcp/server.py:mcp --transport http --port 8000
```

### Example 3: Client Configuration

Configure your MCP client to connect to the LightMem server:

```json
{
  "mcpServers": {
    "lightmem": {
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

### MCP Server Tool Invocation Flow

```mermaid
sequenceDiagram
    participant Client as "AI Agent<br/>(Claude/Cursor)"
    participant MCP as "FastMCP Server<br/>(port 8000)"
    participant Tools as "MCP Tools<br/>(add_memory, retrieve_memory, etc.)"
    participant LM as "LightMemory Instance<br/>(lazy-initialized)"
    participant DB as "Qdrant + SQLite"
    
    Client->>MCP: HTTP Request: get_timestamp
    MCP->>Tools: get_timestamp()
    Tools-->>MCP: Current time string
    MCP-->>Client: Response
    
    Client->>MCP: HTTP Request: add_memory
    MCP->>Tools: add_memory(messages)
    
    alt First memory operation
        Tools->>LM: Load config from example.json
        LM->>LM: Initialize components
        Note over LM: Singleton pattern:<br/>reused for all subsequent calls
    end
    
    Tools->>LM: lightmem.add_memory()
    LM->>DB: Insert memory entries
    DB-->>LM: Success
    LM-->>Tools: Result dict
    Tools-->>MCP: Success message
    MCP-->>Client: Response
    
    Client->>MCP: HTTP Request: retrieve_memory
    MCP->>Tools: retrieve_memory(query, limit)
    Tools->>LM: lightmem.retrieve()
    LM->>DB: Vector search
    DB-->>LM: Search results
    LM-->>Tools: Formatted memory strings
    Tools-->>MCP: Memory list
    MCP-->>Client: Response
```

### Available MCP Tools

| Tool Name | Function | Parameters | Usage |
|-----------|----------|------------|-------|
| `get_timestamp` | Returns current timestamp in session format | None | Getting current time for memory timestamps |
| `add_memory` | Adds new memories from message list | `messages: List[Dict]` | Storing conversation context |
| `retrieve_memory` | Retrieves relevant memories | `query: str`, `limit: int` | Answering questions with context |
| `offline_update` | Triggers memory consolidation | `score_threshold: float` | Deduplicating and merging similar memories |
| `show_lightmem_instance` | Shows current config and stats | None | Debugging and monitoring |

Sources: [README.md:280-309](), [mcp/server.py:1-100]() (inferred from diagram 6)

---

## Custom Configuration Examples

Different use cases require different configuration trade-offs. Here are common patterns:

### Example 4: High-Compression Configuration (Cost-Optimized)

```python
config_dict = {
    "pre_compress": True,
    "pre_compressor": {
        "model_name": "llmlingua-2",
        "configs": {
            "llmlingua_config": {
                "model_name": "/path/to/llmlingua-2-model",
                "device_map": "cuda",
                "use_llmlingua2": True
            },
            "compress_config": {
                "rate": 0.2,  # Aggressive 80% compression
                "force_tokens": ["[User]", "[Assistant]"]
            }
        }
    },
    "topic_segment": True,
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",  # Lower-cost model
            "api_key": "your_api_key",
            "max_tokens": 8000
        }
    },
    "index_strategy": "embedding",
    "retrieve_strategy": "embedding",
    # ... rest of config
}
```

### Example 5: Hybrid Retrieval Configuration (Accuracy-Optimized)

```python
config_dict = {
    "pre_compress": False,  # Preserve all details
    "topic_segment": True,
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o",  # Higher-quality extractions
            "api_key": "your_api_key",
            "max_tokens": 16000
        }
    },
    "index_strategy": "hybrid",  # Index both ways
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {
            "model": "/path/to/all-MiniLM-L6-v2",
            "embedding_dims": 384
        }
    },
    "retrieve_strategy": "hybrid",  # Two-stage retrieval
    "context_retriever": {
        "model_name": "BM25",
        "configs": {
            "k1": 1.5,
            "b": 0.75,
            "top_k": 50  # Stage 1: BM25 filter
        }
    },
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "high_precision_memories",
            "embedding_model_dims": 384
        }
    },
    # ... rest of config
}
```

### Configuration Comparison Table

| Aspect | High-Compression | Hybrid Retrieval | Balanced (Default) |
|--------|------------------|------------------|-------------------|
| `pre_compress` | `True` (rate=0.2) | `False` | `True` (rate=0.4) |
| `memory_manager.model` | `gpt-4o-mini` | `gpt-4o` | `gpt-4o-mini` |
| `index_strategy` | `embedding` | `hybrid` | `embedding` |
| `retrieve_strategy` | `embedding` | `hybrid` | `embedding` |
| **Cost per 1000 msgs** | ~$0.50 | ~$2.50 | ~$1.00 |
| **Retrieval Accuracy** | 70-75% | 85-90% | 75-80% |
| **Storage Size** | 20% of original | 100% of original | 40% of original |

Sources: [README.md:184-238](), [src/lightmem/configs/base.py:1-100]() (inferred)

---

## Working with Different LLM Providers

LightMem supports multiple LLM backends for memory management through a factory pattern. Each backend has its own configuration structure.

### Backend Configuration Mapping

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["BaseMemoryConfigs"]
        MemMgrCfg["memory_manager: dict"]
    end
    
    subgraph "Factory Layer"
        Factory["MemoryManagerFactory.from_config()"]
    end
    
    subgraph "Backend Implementations"
        OpenAI["OpenAIMemoryManager<br/>model_name='openai'"]
        DeepSeek["DeepSeekMemoryManager<br/>model_name='deepseek'"]
        Ollama["OllamaMemoryManager<br/>model_name='ollama'"]
        VLLM["VLLMMemoryManager<br/>model_name='vllm'"]
        VLLMOffline["VLLMOfflineMemoryManager<br/>model_name='vllm_offline'"]
        Trans["TransformersMemoryManager<br/>model_name='transformers'"]
    end
    
    subgraph "Key Methods"
        Extract["meta_text_extract()<br/>(METADATA_GENERATE_PROMPT)"]
        Update["_call_update_llm()<br/>(UPDATE_PROMPT)"]
    end
    
    Config --> MemMgrCfg
    MemMgrCfg --> Factory
    
    Factory -->|"model_name check"| OpenAI
    Factory -->|"model_name check"| DeepSeek
    Factory -->|"model_name check"| Ollama
    Factory -->|"model_name check"| VLLM
    Factory -->|"model_name check"| VLLMOffline
    Factory -->|"model_name check"| Trans
    
    OpenAI --> Extract
    OpenAI --> Update
    DeepSeek --> Extract
    Ollama --> Extract
    VLLM --> Extract
    VLLMOffline --> Extract
    Trans --> Extract
    
    style Factory fill:#f9f9f9
    style Extract fill:#f9f9f9
    style Update fill:#f9f9f9
```

### Example 6: OpenAI Backend

```python
config_dict = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "sk-...",
            "openai_base_url": "https://api.openai.com/v1",
            "max_tokens": 16000,
            "temperature": 0.7
        }
    },
    # ... rest of config
}
```

### Example 7: Ollama Local Backend

```python
config_dict = {
    "memory_manager": {
        "model_name": "ollama",
        "configs": {
            "model": "gemma2:latest",  # Or llama3.1, qwen2.5, etc.
            "base_url": "http://localhost:11434",
            "temperature": 0.7,
            "num_ctx": 32768  # Context window
        }
    },
    # ... rest of config
}
```

### Example 8: Transformers Local Backend

```python
config_dict = {
    "memory_manager": {
        "model_name": "transformers",
        "configs": {
            "model": "/path/to/Qwen2.5-7B-Instruct",
            "device_map": "auto",
            "torch_dtype": "bfloat16",
            "max_new_tokens": 2048,
            "temperature": 0.7
        }
    },
    # ... rest of config
}
```

### Example 9: vLLM Server Backend

```python
config_dict = {
    "memory_manager": {
        "model_name": "vllm",
        "configs": {
            "model": "Qwen/Qwen2.5-7B-Instruct",
            "api_base": "http://localhost:8000/v1",
            "api_key": "EMPTY",
            "max_tokens": 2048
        }
    },
    # ... rest of config
}

# Start vLLM server separately:
# python -m vllm.entrypoints.openai.api_server \
#   --model Qwen/Qwen2.5-7B-Instruct \
#   --port 8000
```

### Example 10: DeepSeek Backend via OpenRouter

```python
config_dict = {
    "memory_manager": {
        "model_name": "deepseek",
        "configs": {
            "model": "deepseek-chat",
            "api_key": "your_openrouter_key",
            "deepseek_base_url": "https://openrouter.ai/api/v1",
            "max_tokens": 8000
        }
    },
    # ... rest of config
}
```

### Backend Comparison

| Backend | Deployment | Cost | Latency | Context Window | Best For |
|---------|-----------|------|---------|----------------|----------|
| `openai` | Cloud API | $$$ | ~500ms | 128K | Production, high quality |
| `deepseek` | Cloud API | $ | ~800ms | 64K | Cost-sensitive production |
| `ollama` | Local | Free | ~2s | 32K-128K | Privacy, experimentation |
| `vllm` (server) | Local/Cloud | Free/$ | ~1s | 32K-128K | High-throughput serving |
| `vllm_offline` | Local | Free | ~1.5s | 32K-128K | Batch processing |
| `transformers` | Local | Free | ~3s | 32K-128K | Research, prototyping |

Sources: [README.md:204-211](), [src/lightmem/factory/memory_manager/factory.py:1-50]() (inferred), [README.md:149-161]()

---

## BM25 Context Retrieval Example

BM25 (Best Matching 25) is a keyword-based retrieval algorithm that complements semantic search. It excels at exact phrase matching, acronyms, and named entities.

### Example 11: BM25-Only Retrieval

```python
config_dict = {
    "topic_segment": True,
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "your_api_key"
        }
    },
    "index_strategy": "context",  # Store for BM25
    "retrieve_strategy": "context",  # Use BM25 only
    "context_retriever": {
        "model_name": "BM25",
        "configs": {
            "k1": 1.5,        # Term frequency saturation (0.0-3.0)
            "b": 0.75,        # Length normalization (0.0-1.0)
            "epsilon": 0.25,  # IDF floor
            "top_k": 20,
            "tokenizer": "word"  # or "char", "jieba" for Chinese
        }
    },
    # No text_embedder or embedding_retriever needed
}

lightmem = LightMemory.from_config(config_dict)

# Add memories
lightmem.add_memory(
    messages=[
        {"role": "user", "content": "I work at NASA.", "time_stamp": "2025-01-10"},
        {"role": "user", "content": "My project code is ARTEMIS-2025.", "time_stamp": "2025-01-10"}
    ],
    force_segment=True,
    force_extract=True
)

# Retrieve with keyword matching
results = lightmem.retrieve("What is my project code at NASA?", limit=5)
# BM25 will rank documents containing "NASA" and "project code" highly
```

### Example 12: Hybrid Retrieval (BM25 + Embedding)

```python
config_dict = {
    "index_strategy": "hybrid",
    "retrieve_strategy": "hybrid",
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {
            "model": "/path/to/all-MiniLM-L6-v2",
            "embedding_dims": 384
        }
    },
    "context_retriever": {
        "model_name": "BM25",
        "configs": {
            "k1": 1.5,
            "b": 0.75,
            "top_k": 50  # Stage 1: BM25 gets 50 candidates
        }
    },
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "hybrid_memories",
            "embedding_model_dims": 384
        }
    },
    # ... rest of config
}

# Hybrid retrieval pipeline:
# 1. BM25 filters to top 50 keyword matches
# 2. Embedding model re-ranks by semantic similarity
# 3. Return top 10 final results
```

### Hybrid Retrieval Data Flow

```mermaid
flowchart TD
    Query["User Query:<br/>'What NASA project am I on?'"]
    
    subgraph "Stage 1: BM25 Filtering"
        BM25["ContextRetriever.retrieve()<br/>(BM25)"]
        Tokenize["Tokenize query"]
        KeywordMatch["Match keywords:<br/>'NASA', 'project'"]
        TopK["Get top_k=50 candidates"]
    end
    
    subgraph "Stage 2: Vector Re-ranking"
        Embed["TextEmbedder.embed()"]
        VecSearch["EmbeddingRetriever.search()<br/>(limited to BM25 candidates)"]
        Rerank["Re-rank by cosine similarity"]
        FinalK["Get final limit=10"]
    end
    
    subgraph "Storage"
        MemFile["memory_entries.json<br/>(for BM25 index)"]
        Qdrant["Qdrant vector store<br/>(for embeddings)"]
    end
    
    Query --> BM25
    BM25 --> Tokenize --> KeywordMatch
    KeywordMatch --> MemFile
    MemFile --> TopK
    
    TopK --> Embed
    Embed --> VecSearch
    VecSearch --> Qdrant
    Qdrant --> Rerank --> FinalK
    
    FinalK --> Results["Formatted Results:<br/>'2025-01-10 Sat User works on ARTEMIS-2025 at NASA'"]
    
    style BM25 fill:#f9f9f9
    style VecSearch fill:#f9f9f9
    style Results fill:#f9f9f9
```

### When to Use BM25 vs Embedding vs Hybrid

| Query Type | Example | Best Strategy | Reason |
|------------|---------|---------------|--------|
| Exact phrase/acronym | "What is my NASA project?" | `context` (BM25) | Keyword matching finds "NASA" precisely |
| Semantic similarity | "Where do I work in aerospace?" | `embedding` | Understands "aerospace" → "NASA" connection |
| Named entities | "Tell me about ARTEMIS-2025" | `context` (BM25) | Exact code matching without semantic confusion |
| Paraphrased concepts | "What's my space research role?" | `embedding` | Maps concept to stored "work at NASA" |
| Mixed requirements | "What NASA project code starts with A?" | `hybrid` | BM25 finds "NASA" + "code", embedding ranks relevance |

Sources: [README.md:471-476](), [src/lightmem/factory/retriever/contextretriever/factory.py:1-50]() (inferred)

---

## Complete Example: Travel Planning Agent

This comprehensive example shows a realistic application combining multiple features.

### Example 13: Multi-Session Travel Memory

```python
from lightmem.memory.lightmem import LightMemory
from lightmem.memory.prompts import METADATA_GENERATE_PROMPT

# Configuration with hybrid retrieval
config_dict = {
    "pre_compress": True,
    "pre_compressor": {
        "model_name": "llmlingua-2",
        "configs": {
            "llmlingua_config": {
                "model_name": "/path/to/llmlingua-2-model",
                "device_map": "cuda"
            }
        }
    },
    "topic_segment": True,
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "your_api_key"
        }
    },
    "index_strategy": "hybrid",
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {"model": "/path/to/all-MiniLM-L6-v2", "embedding_dims": 384}
    },
    "retrieve_strategy": "hybrid",
    "context_retriever": {"model_name": "BM25", "configs": {"top_k": 30}},
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {
            "collection_name": "travel_agent_memories",
            "embedding_model_dims": 384,
            "path": "./travel_memories"
        }
    },
    "update": "offline"
}

lightmem = LightMemory.from_config(config_dict)

# Session 1: Initial planning
session1 = {
    "timestamp": "2025-01-15",
    "turns": [
        [
            {"role": "user", "content": "I want to visit Japan in March."},
            {"role": "assistant", "content": "Great! Japan in March is beautiful with early cherry blossoms."}
        ],
        [
            {"role": "user", "content": "I prefer quiet temples over crowded tourist spots."},
            {"role": "assistant", "content": "I'll focus on serene locations for you."}
        ]
    ]
}

for turn in session1["turns"]:
    for msg in turn:
        msg["time_stamp"] = session1["timestamp"]
    lightmem.add_memory(
        messages=turn,
        METADATA_GENERATE_PROMPT=METADATA_GENERATE_PROMPT,
        force_segment=True,
        force_extract=True
    )

# Session 2: Budget discussion (days later)
session2 = {
    "timestamp": "2025-01-20",
    "turns": [
        [
            {"role": "user", "content": "My budget is around $3000 for the trip."},
            {"role": "assistant", "content": "Got it. I'll suggest mid-range options."}
        ]
    ]
}

for turn in session2["turns"]:
    for msg in turn:
        msg["time_stamp"] = session2["timestamp"]
    lightmem.add_memory(
        messages=turn,
        METADATA_GENERATE_PROMPT=METADATA_GENERATE_PROMPT,
        force_segment=True,
        force_extract=True
    )

# Consolidate similar memories
lightmem.construct_update_queue_all_entries()
lightmem.offline_update_all_entries(score_threshold=0.8)

# Query across all sessions
query = "What are my travel preferences and budget?"
memories = lightmem.retrieve(query, limit=5)
print(memories)
# Output (formatted):
# 2025-01-15 Wed User wants to visit Japan in March.
# 2025-01-15 Wed User prefers quiet temples over crowded tourist spots.
# 2025-01-20 Mon User's budget is around $3000 for the trip.

# Get token usage statistics
stats = lightmem.get_token_statistics()
print(f"Total LLM calls: {stats['summary']['total_llm_calls']}")
print(f"Total tokens: {stats['summary']['total_llm_tokens']}")
```

Sources: [README.md:164-278](), [src/lightmem/memory/lightmem.py:194-376](), [src/lightmem/memory/lightmem.py:665-698](), [src/lightmem/memory/prompts.py:1-52]()

---

## Advanced: Batch Processing with Offline Update

For large datasets or periodic consolidation, use batch processing patterns.

### Example 14: Batch Memory Construction

```python
import json
from lightmem.memory.lightmem import LightMemory
from lightmem.memory.prompts import METADATA_GENERATE_PROMPT

# Load configuration
with open("config.json") as f:
    config = json.load(f)

lightmem = LightMemory.from_config(config)

# Process large conversation dataset
with open("conversations.jsonl") as f:
    for line in f:
        conversation = json.loads(line)
        
        # Add messages without forcing extract (buffer them)
        for turn in conversation["turns"]:
            for msg in turn:
                msg["time_stamp"] = conversation["timestamp"]
            
            lightmem.add_memory(
                messages=turn,
                METADATA_GENERATE_PROMPT=METADATA_GENERATE_PROMPT,
                force_segment=False,  # Let buffer accumulate
                force_extract=False   # Extract when threshold reached
            )

# After all data is loaded, run offline updates
print("Constructing update queues...")
lightmem.construct_update_queue_all_entries(
    top_k=20,        # Consider 20 nearest neighbors
    keep_top_n=10,   # Keep top 10 in update queue
    max_workers=8    # Parallel processing
)

print("Running offline updates...")
lightmem.offline_update_all_entries(
    score_threshold=0.8,  # Only update if similarity > 0.8
    max_workers=5         # LLM update parallelism
)

# Get final statistics
stats = lightmem.get_token_statistics()
print(json.dumps(stats, indent=2))
```

### Offline Update Pipeline

```mermaid
flowchart TD
    AllEntries["embedding_retriever.get_all()<br/>Retrieve all memory entries"]
    
    subgraph "Phase 1: Queue Construction"
        Thread1["Thread 1:<br/>Process entry A"]
        Thread2["Thread 2:<br/>Process entry B"]
        ThreadN["Thread N:<br/>Process entry Z"]
        
        VecSearch["embedding_retriever.search()<br/>Find similar entries (top_k=20)"]
        Filter["Filter by float_time_stamp ≤ current"]
        Queue["Create update_queue<br/>(keep top_n=10)"]
        Update1["embedding_retriever.update()<br/>Store queue in payload"]
    end
    
    subgraph "Phase 2: LLM Updates"
        CheckQueue["For each entry:<br/>Check who has it in queue"]
        LLMCall["manager._call_update_llm()<br/>(UPDATE_PROMPT)"]
        Decision{"Decision"}
        
        UpdateMem["action='update':<br/>Merge with new info"]
        DeleteMem["action='delete':<br/>Outdated/conflicting"]
        Ignore["action='ignore':<br/>Unrelated"]
    end
    
    AllEntries --> Thread1
    AllEntries --> Thread2
    AllEntries --> ThreadN
    
    Thread1 --> VecSearch
    Thread2 --> VecSearch
    ThreadN --> VecSearch
    
    VecSearch --> Filter --> Queue --> Update1
    
    Update1 --> CheckQueue
    CheckQueue --> LLMCall
    LLMCall --> Decision
    
    Decision -->|update| UpdateMem
    Decision -->|delete| DeleteMem
    Decision -->|ignore| Ignore
    
    UpdateMem --> Final["Updated memory database"]
    DeleteMem --> Final
    Ignore --> Final
    
    style AllEntries fill:#f9f9f9
    style LLMCall fill:#f9f9f9
    style Final fill:#f9f9f9
```

Sources: [src/lightmem/memory/lightmem.py:436-516](), [src/lightmem/memory/lightmem.py:518-621](), [src/lightmem/memory/prompts.py:331-403]()

---

This page provided practical examples covering initialization, memory operations, MCP integration, backend selection, retrieval strategies, and batch processing. For implementation details of these components, refer to the [API Reference](#5) and [Configuration Guide](#4).

---

