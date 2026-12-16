<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



This page introduces the essential concepts and workflow for using LightMem. It provides an overview of the three core operations: initialization ([Your First LightMemory Instance](#2.1)), adding memories ([Adding and Retrieving Memories](#2.2)), and integration with AI agents ([MCP Server Setup](#2.3)).

LightMem operates through the `LightMemory` class, which orchestrates message processing, memory extraction, embedding generation, and storage/retrieval operations. The basic workflow involves: (1) creating a `LightMemory` instance from configuration, (2) calling `add_memory()` to process conversations, and (3) calling `retrieve()` to fetch relevant memories.

**Sources:** [README.md:27-41](), [src/lightmem/memory/lightmem.py:106-192]()

---

## Prerequisites

Before using LightMem, ensure the following components are available:

| Requirement | Purpose | Installation Reference |
|-------------|---------|----------------------|
| Python 3.10+ | Runtime environment | [Installation and Setup](#1.2) |
| Qdrant | Vector database for embeddings | [Storage and Database Configuration](#4.8) |
| LLM API credentials | Memory extraction via OpenAI/DeepSeek/etc. | [Memory Manager Configuration](#4.4) |
| Embedding model | Text vectorization (HuggingFace/OpenAI) | [Embedding and Indexing Configuration](#4.5) |
| LLMLingua-2 (optional) | Message compression | [Pre-Compression Configuration](#4.2) |

**Sources:** [README.md:98-120](), [src/lightmem/configs/base.py:1-145]()

---

## Core Workflow Overview

The LightMem workflow consists of three main phases, each implemented through specific methods of the `LightMemory` class:

**Diagram 1: LightMemory Operational Flow with Code Entities**

```mermaid
graph TB
    UserApp["User Application"]
    
    subgraph "Phase 1: Initialization"
        ConfigDict["BaseMemoryConfigs<br/>(config_dict)"]
        FromConfig["LightMemory.from_config()"]
        Instance["lightmem: LightMemory"]
        
        ConfigDict -->|"validates via pydantic"| FromConfig
        FromConfig -->|"instantiates factories"| Instance
    end
    
    subgraph "Phase 2: Memory Addition"
        Messages["messages: List[Dict]<br/>(role, content, time_stamp)"]
        AddMemory["lightmem.add_memory()"]
        
        Normalizer["MessageNormalizer"]
        Compressor["PreCompressor (optional)"]
        SenBuffer["SenMemBufferManager"]
        ShortBuffer["ShortMemBufferManager"]
        MemMgr["MemoryManager.meta_text_extract()"]
        Embedder["TextEmbedder.embed()"]
        Retriever["EmbeddingRetriever.insert()"]
        
        Messages --> AddMemory
        AddMemory --> Normalizer
        Normalizer --> Compressor
        Compressor --> SenBuffer
        SenBuffer --> ShortBuffer
        ShortBuffer -->|"threshold reached"| MemMgr
        MemMgr -->|"MemoryEntry objects"| Embedder
        Embedder --> Retriever
        Retriever --> QdrantDB
    end
    
    subgraph "Phase 3: Memory Retrieval"
        Query["query: str"]
        RetrieveMethod["lightmem.retrieve()"]
        SearchEmbed["TextEmbedder.embed()"]
        SearchDB["EmbeddingRetriever.search()"]
        Results["formatted_results: List[str]"]
        
        Query --> RetrieveMethod
        RetrieveMethod --> SearchEmbed
        SearchEmbed --> SearchDB
        SearchDB --> QdrantDB
        QdrantDB --> SearchDB
        SearchDB --> Results
    end
    
    QdrantDB[("Qdrant Collection<br/>(collection_name)")]
    
    UserApp --> ConfigDict
    Instance -.-> Messages
    Instance -.-> Query
    Results --> UserApp
```

This diagram maps natural language operations to concrete code entities. The `LightMemory` class acts as the orchestrator, delegating to specialized components created by factory classes. Each phase corresponds to a child page in this section.

**Sources:** [src/lightmem/memory/lightmem.py:106-182](), [src/lightmem/memory/lightmem.py:194-377](), [src/lightmem/memory/lightmem.py:623-663]()

---

## Initialization: Configuration to Instance

Creating a `LightMemory` instance requires a configuration dictionary that specifies backend components. The `from_config()` class method validates the configuration and instantiates the necessary factories.

**Diagram 2: Configuration Processing and Component Instantiation**

```mermaid
graph TB
    ConfigDict["config_dict: Dict[str, Any]"]
    FromConfig["LightMemory.from_config()"]
    Validation["BaseMemoryConfigs<br/>Pydantic validation"]
    Constructor["LightMemory.__init__()"]
    
    subgraph "Factory Instantiation"
        PreCompFact["PreCompressorFactory"]
        TopicFact["TopicSegmenterFactory"]
        MemMgrFact["MemoryManagerFactory"]
        EmbedFact["TextEmbedderFactory"]
        RetFact["EmbeddingRetrieverFactory"]
    end
    
    subgraph "Component Instances"
        PreComp["self.compressor<br/>(if pre_compress=True)"]
        Topic["self.segmenter<br/>(if topic_segment=True)"]
        MemMgr["self.manager<br/>(MemoryManager)"]
        Embed["self.text_embedder"]
        Ret["self.embedding_retriever"]
        SenBuf["self.senmem_buffer_manager"]
        ShortBuf["self.shortmem_buffer_manager"]
    end
    
    ConfigDict --> FromConfig
    FromConfig --> Validation
    Validation --> Constructor
    
    Constructor --> PreCompFact
    Constructor --> TopicFact
    Constructor --> MemMgrFact
    Constructor --> EmbedFact
    Constructor --> RetFact
    
    PreCompFact -.->|"optional"| PreComp
    TopicFact -.->|"optional"| Topic
    MemMgrFact --> MemMgr
    EmbedFact --> Embed
    RetFact --> Ret
    
    Constructor --> SenBuf
    Constructor --> ShortBuf
```

**Minimal Configuration Example:**

```python
from lightmem.memory.lightmem import LightMemory

config_dict = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {"model": "gpt-4o-mini", "api_key": "YOUR_API_KEY"}
    },
    "text_embedder": {
        "model_name": "huggingface",
        "configs": {"model": "/path/to/all-MiniLM-L6-v2", "embedding_dims": 384}
    },
    "embedding_retriever": {
        "model_name": "qdrant",
        "configs": {"collection_name": "my_memories", "embedding_model_dims": 384}
    }
}

lightmem = LightMemory.from_config(config_dict)
```

For comprehensive initialization details including backend selection and advanced configuration, see [Your First LightMemory Instance](#2.1).

**Sources:** [src/lightmem/memory/lightmem.py:184-192](), [src/lightmem/memory/lightmem.py:106-182](), [src/lightmem/configs/base.py:1-145]()

---

## Adding and Retrieving Memories

The `add_memory()` and `retrieve()` methods form the core API for memory operations. Messages are processed through a multi-stage pipeline before storage, and queries are converted to embeddings for semantic search.

**Diagram 3: add_memory() Processing Pipeline with Code Entities**

```mermaid
graph TB
    Input["messages: List[Dict]<br/>(role, content, time_stamp)"]
    AddMem["LightMemory.add_memory()"]
    
    Norm["MessageNormalizer.normalize_messages()"]
    NormOut["enriched: session_time,<br/>weekday, time_stamp"]
    
    OptCompress{{"pre_compress<br/>enabled?"}}
    Compress["PreCompressor.compress()"]
    
    OptSegment{{"topic_segment<br/>enabled?"}}
    SenBuf["SenMemBufferManager.add_messages()"]
    Segments["all_segments: List"]
    
    ShortBuf["ShortMemBufferManager.add_segments()"]
    ExtractCheck{{"extract_threshold<br/>reached?"}}
    
    Extract["MemoryManager.meta_text_extract()"]
    ExtractOut["extracted_results"]
    
    Convert["convert_extraction_results_to_memory_entries()"]
    MemEntries["memory_entries: List[MemoryEntry]"]
    
    UpdateMode{{"update mode"}}
    Online["online_update()"]
    Offline["offline_update()"]
    
    Embed["TextEmbedder.embed()"]
    Insert["EmbeddingRetriever.insert()"]
    DB[("Qdrant<br/>collection_name")]
    
    Input --> AddMem
    AddMem --> Norm
    Norm --> NormOut
    NormOut --> OptCompress
    OptCompress -->|"yes"| Compress
    OptCompress -->|"no"| OptSegment
    Compress --> OptSegment
    OptSegment -->|"yes"| SenBuf
    OptSegment -->|"no"| ShortBuf
    SenBuf --> Segments
    Segments --> ShortBuf
    ShortBuf --> ExtractCheck
    ExtractCheck -->|"no"| Return["return result"]
    ExtractCheck -->|"yes"| Extract
    Extract --> ExtractOut
    ExtractOut --> Convert
    Convert --> MemEntries
    MemEntries --> UpdateMode
    UpdateMode -->|"online"| Online
    UpdateMode -->|"offline"| Offline
    Offline --> Embed
    Embed --> Insert
    Insert --> DB
```

**Basic Usage Example:**

```python
# Add conversation memories
messages = [
    {"role": "user", "content": "My dog's name is Rex.", "time_stamp": "2025-01-10"},
    {"role": "assistant", "content": "Rex is a wonderful name!"}
]

result = lightmem.add_memory(messages, force_extract=True)

# Retrieve memories
query = "What is the name of my dog?"
results = lightmem.retrieve(query, limit=5)
# Returns: "2025-01-10T00:00:00.000 Thu User's dog is named Rex."
```

The `add_memory()` method returns a dictionary containing `add_input_prompt`, `add_output_prompt`, and `api_call_nums` for tracking LLM interactions. The `retrieve()` method accepts optional `filters` parameter for temporal or attribute-based filtering (e.g., `{"float_time_stamp": {"gte": 1704931200.0}}`).

For detailed explanations of message formats, buffer thresholds, and retrieval strategies, see [Adding and Retrieving Memories](#2.2).

**Sources:** [src/lightmem/memory/lightmem.py:194-377](), [src/lightmem/memory/lightmem.py:623-663](), [README.md:243-278]()

---

## MCP Server Integration

LightMem provides a Model Context Protocol (MCP) server implementation that exposes memory operations as tools for AI agents. The server runs as a standalone FastMCP application and communicates via HTTP.

**Diagram 4: MCP Server Architecture with Code Entities**

```mermaid
graph TB
    Client["MCP Client<br/>(Claude Desktop, Cursor, etc.)"]
    
    subgraph "mcp/server.py"
        MCPServer["FastMCP Server<br/>(port 8000)"]
        Tools["MCP Tools Registry"]
        
        T1["get_timestamp()"]
        T2["add_memory()"]
        T3["retrieve_memory()"]
        T4["offline_update()"]
        T5["show_lightmem_instance()"]
    end
    
    subgraph "Lazy Initialization"
        LazyInit["get_lightmem_instance()"]
        ConfigLoad["load example.json"]
        LMInstance["LightMemory instance<br/>(singleton)"]
    end
    
    Storage[("Qdrant + SQLite")]
    
    Client -->|"HTTP POST"| MCPServer
    MCPServer --> Tools
    Tools --> T1
    Tools --> T2
    Tools --> T3
    Tools --> T4
    Tools --> T5
    
    T2 --> LazyInit
    T3 --> LazyInit
    T4 --> LazyInit
    T5 --> LazyInit
    
    LazyInit -->|"first call only"| ConfigLoad
    ConfigLoad --> LMInstance
    LazyInit -.->|"subsequent calls"| LMInstance
    
    LMInstance --> Storage
```

**Starting the MCP Server:**

```bash
# Install MCP dependencies
pip install '.[mcp]'

# Start server on port 8000
fastmcp run mcp/server.py:mcp --transport http --port 8000
```

**Client Configuration Example:**

```json
{
  "mcpServers": {
    "LightMem": {
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

The MCP server implements lazy initialization via `get_lightmem_instance()` [mcp/server.py:21-36](), which loads the configuration from `example.json` on the first tool invocation. All subsequent tool calls reuse the same `LightMemory` instance, ensuring consistent state.

For detailed MCP server setup, tool descriptions, and client integration examples, see [MCP Server Setup](#2.3).

**Sources:** [mcp/server.py:1-100](), [README.md:280-309]()

---

## Configuration Strategies

LightMem configuration parameters control the trade-offs between speed, cost, and accuracy. The `BaseMemoryConfigs` class defines all available options.

**Configuration Trade-offs:**

| Strategy | Configuration | Use Case |
|----------|---------------|----------|
| **Minimal** | `pre_compress=False`, `topic_segment=False`, `index_strategy="embedding"` | Simplest setup for testing |
| **Speed-Optimized** | `update="online"`, no pre-processing | Low-latency applications |
| **Cost-Optimized** | `pre_compress=True`, `update="offline"`, `text_summary=False` | Minimize LLM API calls |
| **Accuracy-Optimized** | `retrieve_strategy="hybrid"`, `topic_segment=True` | Maximum retrieval quality |

**Backend Selection:**

The configuration uses the factory pattern to dynamically select backend implementations:

- **MemoryManager**: `openai`, `deepseek`, `ollama`, `vllm`, `transformers`
- **PreCompressor**: `llmlingua-2`, `entropy_compress`
- **TextEmbedder**: `huggingface`, `openai`
- **Retriever**: `qdrant` (embedding), `BM25` (context)

Each backend is instantiated via its corresponding factory class (`MemoryManagerFactory`, `PreCompressorFactory`, etc.) based on the `model_name` field in the configuration.

For comprehensive configuration documentation including all parameters, validation rules, and backend-specific settings, see [Configuration Guide](#4).

**Sources:** [src/lightmem/configs/base.py:1-145](), [README.md:454-483](), [src/lightmem/factory/]()

---

## Advanced Operations

Beyond basic add/retrieve operations, LightMem supports memory consolidation, batch processing, and custom retrieval strategies.

**Offline Memory Consolidation:**

```python
# Step 1: Build update queues (similarity-based candidate search)
lightmem.construct_update_queue_all_entries(top_k=20, keep_top_n=10)

# Step 2: Execute LLM-driven memory updates
lightmem.offline_update_all_entries(score_threshold=0.8)
```

The `construct_update_queue_all_entries()` method [src/lightmem/memory/lightmem.py:436-516]() performs parallel similarity search to identify candidate memories for consolidation. Each memory entry's `update_queue` field is populated with similar memories having earlier timestamps. The `offline_update_all_entries()` method [src/lightmem/memory/lightmem.py:518-621]() then calls the LLM to decide whether to update, delete, or ignore each memory based on its candidates.

**Key Advanced Features:**

| Feature | Configuration | Implementation |
|---------|---------------|----------------|
| Topic Segmentation | `topic_segment=True` | `TopicSegmenter` + `SenMemBufferManager` [src/lightmem/factory/memory_buffer/sensory_memory.py:1-114]() |
| Pre-Compression | `pre_compress=True` | `PreCompressor` (llmlingua-2 or entropy) [src/lightmem/factory/pre_compressor/]() |
| Hybrid Retrieval | `retrieve_strategy="hybrid"` | BM25 filtering + vector reranking |
| Buffer Thresholds | `extract_threshold` | `ShortMemBufferManager` [src/lightmem/factory/memory_buffer/short_term_memory.py:1-91]() |

For detailed explanations of the memory processing pipeline, buffer management, and update mechanisms, see [Core Concepts](#3) and [Memory Management](#6).

**Sources:** [src/lightmem/memory/lightmem.py:436-621](), [README.md:267-271]()

---

## Next Steps

Now that you understand the basics:

1. **Run the example script:** Navigate to the `experiments/` directory and execute:
   ```bash
   cd experiments
   python run_lightmem_qwen.py
   ```

2. **Explore configuration options:** Review [Configuration Guide](#4) to customize LightMem for your use case

3. **Understand the architecture:** Read [Core Concepts](#3) to learn about the internal processing pipeline

4. **Review API documentation:** See [API Reference](#5) for detailed method documentation

5. **Study examples:** Examine the example scripts in [Examples and Use Cases](#8)

**Sources:** [README.md:103-107](), [experiments/run_lightmem_qwen.py]()

---

