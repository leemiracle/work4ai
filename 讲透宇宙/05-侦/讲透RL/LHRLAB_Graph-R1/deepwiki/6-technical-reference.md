<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 6 Technical Reference · fetched 2026-11-13 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphr1/graphr1.py](graphr1/graphr1.py)

</details>



This document provides deep technical documentation of the Graph-R1 core implementations and architectural patterns. It covers the fundamental design principles, storage abstractions, async processing patterns, and extensibility mechanisms that underpin the Graph-R1 system.

For specific implementation details of the GraphR1 core class and graph operations, see [GraphR1 Core Implementation](#6.1). For distributed training framework architecture, see [Training Framework Architecture](#6.2).

## Core Architecture Overview

The Graph-R1 system is built around a central `GraphR1` dataclass that coordinates multiple storage backends and processing components through a pluggable architecture.

```mermaid
graph TB
    subgraph "GraphR1 Core"
        GR1["GraphR1<br/>(dataclass)"]
        Config["Configuration<br/>Management"]
        AsyncLoop["Event Loop<br/>Management"]
    end
    
    subgraph "Storage Layer"
        KVStorage["BaseKVStorage<br/>Interface"]
        VectorStorage["BaseVectorStorage<br/>Interface"] 
        GraphStorage["BaseGraphStorage<br/>Interface"]
    end
    
    subgraph "Storage Implementations"
        JsonKV["JsonKVStorage"]
        NanoVector["NanoVectorDBStorage"]
        NetworkX["NetworkXStorage"]
        OracleKV["OracleKVStorage"]
        MilvusVector["MilvusVectorDBStorge"]
        Neo4J["Neo4JStorage"]
    end
    
    subgraph "Processing Components"
        LLMFunc["llm_model_func<br/>(gpt_4o_mini_complete)"]
        EmbedFunc["embedding_func<br/>(openai_embedding)"]
        ExtractOps["extract_entities<br/>(operate.py)"]
    end
    
    subgraph "Storage Instances"
        FullDocs["full_docs<br/>(KV namespace)"]
        TextChunks["text_chunks<br/>(KV namespace)"]
        EntitiesVDB["entities_vdb<br/>(KV namespace)"]
        HyperedgesVDB["hyperedges_vdb<br/>(KV namespace)"]
        ChunkGraph["chunk_entity_relation_graph<br/>(Graph namespace)"]
    end
    
    GR1 --> Config
    GR1 --> AsyncLoop
    GR1 --> KVStorage
    GR1 --> VectorStorage
    GR1 --> GraphStorage
    
    KVStorage --> JsonKV
    KVStorage --> OracleKV
    VectorStorage --> NanoVector
    VectorStorage --> MilvusVector
    GraphStorage --> NetworkX
    GraphStorage --> Neo4J
    
    GR1 --> LLMFunc
    GR1 --> EmbedFunc
    GR1 --> ExtractOps
    
    GR1 --> FullDocs
    GR1 --> TextChunks
    GR1 --> EntitiesVDB
    GR1 --> HyperedgesVDB
    GR1 --> ChunkGraph
```

The `GraphR1` class serves as the main coordinator, instantiating multiple storage backends through a factory pattern and providing unified async interfaces for document insertion, querying, and knowledge graph operations.

Sources: [graphr1/graphr1.py:108-190]()

## Storage Abstraction Layer

Graph-R1 implements a three-tier storage abstraction that allows pluggable backends for different data types while maintaining consistent interfaces.

```mermaid
graph TD
    subgraph "Storage Interfaces"
        BaseKV["BaseKVStorage<br/>Key-Value Interface"]
        BaseVector["BaseVectorStorage<br/>Vector Search Interface"]
        BaseGraph["BaseGraphStorage<br/>Graph Operations Interface"]
        StorageNS["StorageNameSpace<br/>Common Protocol"]
    end
    
    subgraph "Local Implementations"
        JsonKV["JsonKVStorage<br/>File-based KV"]
        NanoVDB["NanoVectorDBStorage<br/>In-memory Vector DB"]
        NetworkXG["NetworkXStorage<br/>In-memory Graph"]
    end
    
    subgraph "External Integrations"
        OracleStack["Oracle Database<br/>KV + Vector + Graph"]
        MilvusVec["MilvusVectorDBStorge<br/>Distributed Vector DB"]
        Neo4JGraph["Neo4JStorage<br/>Native Graph DB"]
        ChromaVec["ChromaVectorDBStorage<br/>Vector Search"]
        TiDBStack["TiDB<br/>KV + Vector"]
        MongoKV["MongoKVStorage<br/>Document Store"]
    end
    
    subgraph "Lazy Import Pattern"
        LazyImport["lazy_external_import<br/>Dynamic Loading"]
        ImportClass["import_class<br/>Factory Function"]
    end
    
    BaseKV -.-> JsonKV
    BaseKV -.-> OracleStack
    BaseKV -.-> MongoKV
    BaseKV -.-> TiDBStack
    
    BaseVector -.-> NanoVDB
    BaseVector -.-> MilvusVec
    BaseVector -.-> ChromaVec
    BaseVector -.-> TiDBStack
    BaseVector -.-> OracleStack
    
    BaseGraph -.-> NetworkXG
    BaseGraph -.-> Neo4JGraph
    BaseGraph -.-> OracleStack
    
    LazyImport --> ImportClass
    ImportClass -.-> OracleStack
    ImportClass -.-> MilvusVec
    ImportClass -.-> Neo4JGraph
    ImportClass -.-> ChromaVec
    ImportClass -.-> TiDBStack
    ImportClass -.-> MongoKV
    
    StorageNS --> BaseKV
    StorageNS --> BaseVector  
    StorageNS --> BaseGraph
```

### Storage Factory Pattern

The `_get_storage_class()` method implements a factory pattern that maps string identifiers to storage implementation classes:

| Storage Type | Identifier | Implementation Class | Backend |
|--------------|------------|---------------------|---------|
| Key-Value | `JsonKVStorage` | `JsonKVStorage` | Local JSON files |
| Key-Value | `OracleKVStorage` | `OracleKVStorage` | Oracle Database |
| Key-Value | `MongoKVStorage` | `MongoKVStorage` | MongoDB |
| Vector | `NanoVectorDBStorage` | `NanoVectorDBStorage` | In-memory FAISS |
| Vector | `MilvusVectorDBStorge` | `MilvusVectorDBStorge` | Milvus Cluster |
| Graph | `NetworkXStorage` | `NetworkXStorage` | NetworkX in-memory |
| Graph | `Neo4JStorage` | `Neo4JStorage` | Neo4j Database |

Sources: [graphr1/graphr1.py:248-266](), [graphr1/graphr1.py:49-81]()

## Async Processing Patterns

Graph-R1 extensively uses async/await patterns for I/O operations and implements sophisticated event loop management to handle both sync and async contexts.

```mermaid
graph TD
    subgraph "Event Loop Management"
        SyncAPI["Sync API Methods<br/>(insert, query, delete_by_entity)"]
        AsyncAPI["Async API Methods<br/>(ainsert, aquery, adelete_by_entity)"]
        LoopManager["always_get_an_event_loop<br/>Event Loop Coordinator"]
    end
    
    subgraph "Async Operation Flow"
        Insert["ainsert<br/>Document Processing"]
        Chunking["chunking_by_token_size<br/>Text Segmentation"]
        EntityExtract["extract_entities<br/>KG Construction"]
        StorageUpsert["Storage Upserts<br/>Batch Operations"]
        IndexCallback["index_done_callback<br/>Finalization"]
    end
    
    subgraph "Concurrency Controls"
        LLMLimit["limit_async_func_call<br/>(llm_model_max_async)"]
        EmbedLimit["limit_async_func_call<br/>(embedding_func_max_async)"]
        AsyncGather["asyncio.gather<br/>Parallel Execution"]
    end
    
    subgraph "Storage Namespaces"
        FullDocsNS["full_docs<br/>namespace='full_docs'"]
        ChunksNS["text_chunks<br/>namespace='text_chunks'"]
        EntitiesNS["entities_vdb<br/>namespace='entities'"]
        HyperedgesNS["hyperedges_vdb<br/>namespace='hyperedges'"]
        GraphNS["chunk_entity_relation_graph<br/>namespace='chunk_entity_relation'"]
    end
    
    SyncAPI --> LoopManager
    LoopManager --> AsyncAPI
    
    AsyncAPI --> Insert
    Insert --> Chunking
    Chunking --> EntityExtract
    EntityExtract --> StorageUpsert
    StorageUpsert --> IndexCallback
    
    LLMLimit --> AsyncAPI
    EmbedLimit --> AsyncAPI
    AsyncGather --> IndexCallback
    
    StorageUpsert --> FullDocsNS
    StorageUpsert --> ChunksNS
    StorageUpsert --> EntitiesNS
    StorageUpsert --> HyperedgesNS
    StorageUpsert --> GraphNS
```

### Event Loop Management

The `always_get_an_event_loop()` function ensures robust async operation in different execution contexts:

```python
# Handles both existing and missing event loops
current_loop = asyncio.get_event_loop()
if current_loop.is_closed():
    new_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(new_loop)
```

### Concurrency Limiting

Function calls are wrapped with `limit_async_func_call()` to prevent resource exhaustion:
- `llm_model_max_async: int = 16` - Maximum concurrent LLM calls
- `embedding_func_max_async: int = 16` - Maximum concurrent embedding calls

Sources: [graphr1/graphr1.py:83-106](), [graphr1/graphr1.py:204-206](), [graphr1/graphr1.py:240-246]()

## Configuration and Extensibility

The `GraphR1` dataclass uses a comprehensive configuration system that supports both built-in defaults and runtime customization.

```mermaid
graph LR
    subgraph "Configuration Categories"
        TextConfig["Text Processing<br/>chunk_token_size<br/>chunk_overlap_token_size<br/>tiktoken_model_name"]
        EntityConfig["Entity Extraction<br/>entity_extract_max_gleaning<br/>entity_summary_to_max_tokens"]
        EmbedConfig["Embedding<br/>embedding_func<br/>embedding_batch_num<br/>embedding_func_max_async"]
        LLMConfig["LLM Integration<br/>llm_model_func<br/>llm_model_name<br/>llm_model_max_token_size"]
        StorageConfig["Storage Selection<br/>kv_storage<br/>vector_storage<br/>graph_storage"]
        CacheConfig["Caching<br/>enable_llm_cache<br/>embedding_cache_config"]
    end
    
    subgraph "Runtime Adaptation"
        PostInit["__post_init__<br/>Setup Logic"]
        StorageFactory["_get_storage_class<br/>Backend Selection"]
        NamespaceCreation["Storage Namespace<br/>Instantiation"]
        FunctionWrapping["Async Function<br/>Wrapping"]
    end
    
    subgraph "Extension Points"
        AddonParams["addon_params<br/>Custom Extensions"]
        ConvertFunc["convert_response_to_json_func<br/>Response Processing"]
        CustomKG["insert_custom_kg<br/>External KG Import"]
    end
    
    TextConfig --> PostInit
    EntityConfig --> PostInit
    EmbedConfig --> PostInit
    LLMConfig --> PostInit
    StorageConfig --> PostInit
    CacheConfig --> PostInit
    
    PostInit --> StorageFactory
    PostInit --> NamespaceCreation
    PostInit --> FunctionWrapping
    
    AddonParams --> PostInit
    ConvertFunc --> PostInit
    CustomKG --> NamespaceCreation
```

### Default Configuration Values

| Category | Parameter | Default Value | Purpose |
|----------|-----------|---------------|---------|
| Text Processing | `chunk_token_size` | 1200 | Token limit per chunk |
| Text Processing | `chunk_overlap_token_size` | 100 | Overlap between chunks |
| Entity Extraction | `entity_extract_max_gleaning` | 2 | Max refinement iterations |
| LLM | `llm_model_func` | `gpt_4o_mini_complete` | LLM completion function |
| Storage | `kv_storage` | "JsonKVStorage" | Key-value backend |
| Storage | `vector_storage` | "NanoVectorDBStorage" | Vector search backend |
| Storage | `graph_storage` | "NetworkXStorage" | Graph storage backend |

### Custom Knowledge Graph Integration

The `insert_custom_kg()` method provides a structured interface for importing external knowledge graphs:

```python
custom_kg = {
    "chunks": [{"content": "...", "source_id": "..."}],
    "entities": [{"entity_name": "...", "entity_type": "...", "description": "..."}],
    "relationships": [{"src_id": "...", "tgt_id": "...", "description": "...", "keywords": "..."}]
}
```

Sources: [graphr1/graphr1.py:108-170](), [graphr1/graphr1.py:171-247](), [graphr1/graphr1.py:353-487]()

## Key Implementation Patterns

### Namespace-Based Storage Organization

Each storage backend is instantiated with specific namespaces to logically separate different data types:

```mermaid
graph TD
    subgraph "Storage Namespaces"
        FullDocs["full_docs<br/>Original documents"]
        TextChunks["text_chunks<br/>Segmented content"]
        Entities["entities<br/>Extracted entities"]
        Hyperedges["hyperedges<br/>Entity relationships"]
        ChunkGraph["chunk_entity_relation<br/>Knowledge graph"]
        LLMCache["llm_response_cache<br/>Cached responses"]
    end
    
    subgraph "Data Flow"
        RawDoc["Raw Document"]
        ChunkedDoc["Chunked Document"]
        ExtractedKG["Extracted Knowledge"]
        StoredKG["Stored Knowledge Graph"]
    end
    
    RawDoc --> FullDocs
    RawDoc --> ChunkedDoc
    ChunkedDoc --> TextChunks
    ChunkedDoc --> ExtractedKG
    ExtractedKG --> Entities
    ExtractedKG --> Hyperedges
    ExtractedKG --> ChunkGraph
    ExtractedKG --> StoredKG
```

### Error Handling and Resource Management

The system implements comprehensive error handling with `try`/`finally` blocks to ensure storage consistency:

```python
async def ainsert(self, string_or_strings):
    update_storage = False
    try:
        # Processing logic
        update_storage = True
    finally:
        if update_storage:
            await self._insert_done()
```

### Lazy Loading for Optional Dependencies

External storage integrations use lazy loading to avoid import errors when dependencies are not available:

```python
def lazy_external_import(module_name: str, class_name: str):
    def import_class(*args, **kwargs):
        module = importlib.import_module(module_name, package=package)
        cls = getattr(module, class_name)
        return cls(*args, **kwargs)
    return import_class
```

This pattern allows Graph-R1 to support multiple storage backends without requiring all dependencies to be installed.

Sources: [graphr1/graphr1.py:272-336](), [graphr1/graphr1.py:49-81](), [graphr1/graphr1.py:208-239]()

---

