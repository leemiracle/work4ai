<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



This page explains the fundamental architectural concepts and design patterns used throughout LightMem. It covers the core components, data flow transformations, processing pipeline stages, and key abstractions that enable the framework's memory management capabilities.

For detailed configuration options, see [Configuration Guide](#4). For API documentation of specific methods, see [API Reference](#5). For step-by-step usage instructions, see [Getting Started](#2).

---

## Overview

LightMem implements a layered architecture where raw conversational messages are transformed through multiple processing stages before being stored as structured memory entries. The system is designed around five core concepts:

1. **Message Normalization**: Standardizing timestamps and enriching messages with session metadata
2. **Two-Stage Buffering**: Managing message accumulation in sensory and short-term memory buffers
3. **Memory Entry Structure**: Representing extracted knowledge as structured `MemoryEntry` objects
4. **Factory Pattern**: Dynamically instantiating pluggable backend components
5. **Processing Pipeline**: Orchestrating the flow from raw messages to searchable memories

The following sections detail each concept and its implementation.

---

## Core Components and Relationships

The `LightMemory` class serves as the central orchestrator, managing the lifecycle of all memory operations. It coordinates between several specialized components, each responsible for a specific transformation or storage operation.

```mermaid
graph TB
    subgraph "Main Orchestrator"
        LM["LightMemory<br/>src/lightmem/memory/lightmem.py:106-698"]
    end
    
    subgraph "Message Processing"
        MsgNorm["MessageNormalizer<br/>lightmem.py:27-104"]
        PreComp["PreCompressor<br/>factory/pre_compressor/"]
        TopicSeg["TopicSegmenter<br/>factory/topic_segmenter/"]
    end
    
    subgraph "Buffer Management"
        SenBuf["SenMemBufferManager<br/>factory/memory_buffer/sensory_memory.py"]
        ShortBuf["ShortMemBufferManager<br/>factory/memory_buffer/short_term_memory.py"]
    end
    
    subgraph "Memory Operations"
        MemMgr["MemoryManager<br/>factory/memory_manager/"]
        TextEmbed["TextEmbedder<br/>factory/text_embedder/"]
    end
    
    subgraph "Storage and Retrieval"
        EmbedRet["EmbeddingRetriever<br/>factory/retriever/embeddingretriever/"]
        CtxRet["ContextRetriever<br/>factory/retriever/contextretriever/"]
    end
    
    subgraph "Data Model"
        MemEntry["MemoryEntry<br/>memory/utils.py"]
    end
    
    LM --> MsgNorm
    LM --> PreComp
    LM --> TopicSeg
    LM --> SenBuf
    LM --> ShortBuf
    LM --> MemMgr
    LM --> TextEmbed
    LM --> EmbedRet
    LM --> CtxRet
    
    MsgNorm --> SenBuf
    TopicSeg --> SenBuf
    SenBuf --> ShortBuf
    ShortBuf --> MemMgr
    MemMgr --> MemEntry
    MemEntry --> TextEmbed
    TextEmbed --> EmbedRet
```

**Key Method Signatures**:

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `LightMemory` | `from_config(config)` | Factory method to create instances from configuration |
| | `add_memory(messages, *, force_segment, force_extract)` | Main entry point for adding new memories |
| | `retrieve(query, limit, filters)` | Search and return relevant memories |
| | `offline_update(memory_list)` | Store memories and optionally trigger consolidation |
| `MessageNormalizer` | `normalize_messages(messages)` | Standardize timestamps and add weekday metadata |
| `SenMemBufferManager` | `add_messages(messages, segmenter, embedder)` | Accumulate messages and trigger segmentation |
| `ShortMemBufferManager` | `add_segments(segments, messages_use, force_extract)` | Track extraction threshold and emit extraction batches |
| `MemoryManager` | `meta_text_extract(prompt, extract_list, messages_use)` | Use LLM to extract structured facts from conversations |

Sources: [src/lightmem/memory/lightmem.py:106-698](), [src/lightmem/memory/utils.py](), [README.md:130-147]()

---

## Message Normalization and Timestamp Management

The `MessageNormalizer` class is responsible for ensuring consistent timestamp handling across all messages. It performs two critical functions:

1. **Session-level timestamp parsing**: Converts various timestamp formats into ISO 8601 format
2. **Microsecond-level incrementing**: Ensures each message within a session has a unique, monotonically increasing timestamp

### Timestamp Format Support

```mermaid
flowchart LR
    Input["Raw Timestamp<br/>Formats"] --> Parser["_parse_session_timestamp()<br/>lightmem.py:37-56"]
    
    Format1["'2023/05/20 (Sat) 00:44'"] --> Parser
    Format2["'2023-05-20 (Sat) 00:44:30'"] --> Parser
    Format3["ISO 8601 string"] --> Parser
    
    Parser --> BaseTime["base_dt: datetime<br/>weekday: str"]
    
    BaseTime --> Incrementer["normalize_messages()<br/>lightmem.py:58-103"]
    
    Incrementer --> State["last_timestamp_map<br/>Dict[str, datetime]"]
    
    State --> Output["Enriched Messages<br/>time_stamp (ISO)<br/>session_time<br/>weekday"]
```

**Session Tracking**: The normalizer maintains a `last_timestamp_map` dictionary keyed by the raw session timestamp string. For each message in the same session, it increments the timestamp by `offset_ms` milliseconds (default: 500ms) to ensure ordering.

**Weekday Enrichment**: Each message is enriched with a `weekday` field extracted from the session timestamp, enabling temporal queries like "What did I discuss on Saturdays?"

Sources: [src/lightmem/memory/lightmem.py:27-104]()

---

## Two-Stage Buffer Management

LightMem implements a hierarchical buffering system inspired by cognitive psychology's model of human memory. Messages flow through two sequential buffers before knowledge extraction occurs.

```mermaid
graph TB
    Input["Normalized Messages"] --> SenCheck{Config:<br/>topic_segment?}
    
    SenCheck -->|Yes| SenBuf["SenMemBufferManager<br/>sensory_memory.py"]
    SenCheck -->|No| DirectExtract["Direct Extraction"]
    
    SenBuf --> TokenCheck{Token count ><br/>buffer_len?}
    
    TokenCheck -->|No| Accumulate["Accumulate in buffer"]
    TokenCheck -->|Yes| Segment["cut_with_segmenter()<br/>Semantic boundary detection"]
    
    Segment --> Segments["Topic Segments"]
    Accumulate --> WaitMore["Wait for more input"]
    
    Segments --> ShortBuf["ShortMemBufferManager<br/>short_term_memory.py"]
    
    ShortBuf --> ThreshCheck{Segment tokens ><br/>threshold?}
    
    ThreshCheck -->|No| Queue["Queue segments"]
    ThreshCheck -->|Yes| Extract["Trigger extraction"]
    
    Extract --> MemMgr["MemoryManager<br/>meta_text_extract()"]
    Queue --> WaitMore2["Wait for threshold"]
```

### Sensory Memory Buffer (SenMemBufferManager)

**Purpose**: Accumulate incoming messages until a topic boundary is detected, then emit coherent segments.

**Key Mechanisms**:
- **Token-based accumulation**: Tracks total token count using the segmenter's tokenizer
- **Semantic segmentation**: Uses `TopicSegmenter` to identify natural conversation boundaries
- **Overlap handling**: Maintains context across segments to avoid information loss

**Configuration Parameters**:
- `max_tokens`: Maximum tokens before forcing segmentation (default: from `TopicSegmenterConfig.buffer_len`)
- `tokenizer`: Tokenizer instance for accurate token counting

### Short-Term Memory Buffer (ShortMemBufferManager)

**Purpose**: Collect topic segments until sufficient context exists for meaningful knowledge extraction.

**Key Mechanisms**:
- **Extraction threshold**: Configurable via `BaseMemoryConfigs.extract_threshold` (default: 0.5)
- **Batch formation**: Groups segments to optimize LLM API calls
- **Role filtering**: Selects messages based on `messages_use` parameter (`user_only`, `assistant_only`, `hybrid`)

**Triggering Conditions**:
```python
# From add_segments() logic:
if force_extract:
    emit_all_accumulated_segments()
elif accumulated_token_ratio >= extract_threshold:
    emit_batch_for_extraction()
```

Sources: [src/lightmem/factory/memory_buffer/sensory_memory.py](), [src/lightmem/factory/memory_buffer/short_term_memory.py](), [src/lightmem/memory/lightmem.py:163-166](), [src/lightmem/memory/lightmem.py:287-303]()

---

## Memory Entry Structure

The `MemoryEntry` dataclass represents the fundamental unit of stored knowledge in LightMem. Each entry encapsulates a single extracted fact along with rich metadata for retrieval and updating.

```mermaid
classDiagram
    class MemoryEntry {
        +str id
        +str time_stamp
        +float float_time_stamp
        +str weekday
        +int topic_id
        +str topic_summary
        +str category
        +str subcategory
        +str memory_class
        +str memory
        +str original_memory
        +str compressed_memory
        +int speaker_id
        +str speaker_name
        +int source_id
    }
    
    class ExtractionResult {
        +List~dict~ data
        +dict usage
    }
    
    class VectorDBPayload {
        +str time_stamp
        +float float_time_stamp
        +str weekday
        +int topic_id
        +str category
        +str memory
        +List~dict~ update_queue
    }
    
    ExtractionResult --> MemoryEntry : convert_extraction_results_to_memory_entries()
    MemoryEntry --> VectorDBPayload : offline_update() transforms
```

### Field Descriptions

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `id` | `str` | Unique identifier (UUID) | `"a3f2e1d0-..."` |
| `time_stamp` | `str` | ISO 8601 timestamp | `"2024-01-15T14:30:00.000"` |
| `float_time_stamp` | `float` | Unix timestamp for numeric filtering | `1705330200.0` |
| `weekday` | `str` | Day of week abbreviation | `"Mon"` |
| `topic_id` | `int` | Global topic identifier | `42` |
| `topic_summary` | `str` | Brief description of topic | `"Travel planning discussion"` |
| `category` | `str` | High-level classification | `"User-related"` |
| `subcategory` | `str` | Detailed classification | `"Preferences"` |
| `memory_class` | `str` | Memory type classification | `"fact"` |
| `memory` | `str` | Extracted fact (primary content) | `"User prefers morning flights"` |
| `original_memory` | `str` | Original uncompressed text | Full conversation snippet |
| `compressed_memory` | `str` | Pre-compressed version | Compressed snippet |
| `speaker_id` | `int` | Numeric speaker identifier | `0` (user), `1` (assistant) |
| `speaker_name` | `str` | Speaker role name | `"User"`, `"Assistant"` |
| `source_id` | `int` | Sequence number of source message | `15` |

### Creation and Transformation

**Extraction to MemoryEntry Conversion**:

The conversion from raw LLM extraction results to `MemoryEntry` objects happens in `convert_extraction_results_to_memory_entries()`:

```mermaid
flowchart TD
    LLM["MemoryManager.meta_text_extract()"] --> RawJSON["JSON Output<br/>{data: [{source_id, fact}]}"]
    
    RawJSON --> Convert["convert_extraction_results_to_memory_entries()<br/>memory/utils.py"]
    
    Timestamps["timestamps_list<br/>from assign_sequence_numbers_with_timestamps()"] --> Convert
    Weekdays["weekday_list"] --> Convert
    Speakers["speaker_list"] --> Convert
    TopicMap["topic_id_map"] --> Convert
    SourceIDs["max_source_ids"] --> Convert
    
    Convert --> MemEntries["List[MemoryEntry]"]
    
    MemEntries --> UUID["Assign UUID ids"]
    MemEntries --> FloatTS["Convert time_stamp to float_time_stamp"]
    
    UUID --> Final["Final MemoryEntry objects"]
    FloatTS --> Final
```

**Storage Transformation**:

When storing to vector database, the `MemoryEntry` is transformed into a payload dictionary:

```python
# From lightmem.py:400-414
payload = {
    "time_stamp": mem_obj.time_stamp,
    "float_time_stamp": mem_obj.float_time_stamp,
    "weekday": mem_obj.weekday,
    "topic_id": mem_obj.topic_id,
    "topic_summary": mem_obj.topic_summary,
    "category": mem_obj.category,
    "subcategory": mem_obj.subcategory,
    "memory_class": mem_obj.memory_class,
    "memory": mem_obj.memory,
    "original_memory": mem_obj.original_memory,
    "compressed_memory": mem_obj.compressed_memory,
    "speaker_id": mem_obj.speaker_id,
    "speaker_name": mem_obj.speaker_name,
}
```

Sources: [src/lightmem/memory/utils.py](), [src/lightmem/memory/lightmem.py:353-365](), [src/lightmem/memory/lightmem.py:400-420]()

---

## Factory Pattern and Dynamic Component Selection

LightMem uses the Factory design pattern to enable runtime selection of backend implementations. Each major component type has a dedicated factory class that instantiates concrete implementations based on configuration.

```mermaid
graph TB
    subgraph "Configuration Layer"
        BaseConfig["BaseMemoryConfigs<br/>configs/base.py"]
        
        PreCompConfig["PreCompressorConfig"]
        MemMgrConfig["MemoryManagerConfig"]
        EmbedConfig["TextEmbedderConfig"]
        RetConfig["RetrieverConfig"]
    end
    
    subgraph "Factory Layer"
        PreCompFactory["PreCompressorFactory<br/>factory/pre_compressor/factory.py"]
        MemMgrFactory["MemoryManagerFactory<br/>factory/memory_manager/factory.py"]
        EmbedFactory["TextEmbedderFactory<br/>factory/text_embedder/factory.py"]
        RetFactory["RetrieverFactory<br/>factory/retriever/*/factory.py"]
    end
    
    subgraph "Implementation Layer - Memory Managers"
        OpenAI["OpenAIMemoryManager"]
        Ollama["OllamaMemoryManager"]
        VLLM["VLLMMemoryManager"]
        Transformers["TransformersMemoryManager"]
        DeepSeek["DeepSeekMemoryManager"]
    end
    
    subgraph "Implementation Layer - Embedders"
        HFEmbed["HuggingFaceTextEmbedder"]
        OpenAIEmbed["OpenAITextEmbedder"]
    end
    
    subgraph "Implementation Layer - Retrievers"
        Qdrant["QdrantEmbeddingRetriever"]
        BM25["BM25ContextRetriever"]
    end
    
    BaseConfig --> PreCompConfig
    BaseConfig --> MemMgrConfig
    BaseConfig --> EmbedConfig
    BaseConfig --> RetConfig
    
    PreCompConfig --> PreCompFactory
    MemMgrConfig --> MemMgrFactory
    EmbedConfig --> EmbedFactory
    RetConfig --> RetFactory
    
    MemMgrFactory --> OpenAI
    MemMgrFactory --> Ollama
    MemMgrFactory --> VLLM
    MemMgrFactory --> Transformers
    MemMgrFactory --> DeepSeek
    
    EmbedFactory --> HFEmbed
    EmbedFactory --> OpenAIEmbed
    
    RetFactory --> Qdrant
    RetFactory --> BM25
```

### Factory Initialization Pattern

All factories follow a consistent pattern:

```python
# Generic factory method signature:
@staticmethod
def from_config(config: ComponentConfig) -> ComponentInterface:
    model_name = config.model_name
    
    if model_name == "backend_a":
        return BackendAImplementation(config)
    elif model_name == "backend_b":
        return BackendBImplementation(config)
    else:
        raise ValueError(f"Unsupported backend: {model_name}")
```

### Supported Backend Mappings

| Factory | Config Parameter | Supported Values | Implementation Location |
|---------|------------------|------------------|-------------------------|
| `PreCompressorFactory` | `model_name` | `llmlingua-2`, `entropy_compress` | `factory/pre_compressor/` |
| `TopicSegmenterFactory` | `model_name` | `llmlingua-2` | `factory/topic_segmenter/` |
| `MemoryManagerFactory` | `model_name` | `openai`, `deepseek`, `ollama`, `vllm`, `vllm_offline`, `transformers` | `factory/memory_manager/` |
| `TextEmbedderFactory` | `model_name` | `huggingface`, `openai` | `factory/text_embedder/` |
| `EmbeddingRetrieverFactory` | `model_name` | `qdrant` | `factory/retriever/embeddingretriever/` |
| `ContextRetrieverFactory` | `model_name` | `BM25` | `factory/retriever/contextretriever/` |

### LightMemory Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant LM as LightMemory.__init__()
    participant Factories as Factory Classes
    participant Backends as Backend Implementations
    
    User->>LM: LightMemory.from_config(config_dict)
    LM->>LM: Validate config with BaseMemoryConfigs
    
    alt config.pre_compress == True
        LM->>Factories: PreCompressorFactory.from_config()
        Factories->>Backends: Instantiate compressor
        Backends-->>LM: compressor instance
    end
    
    alt config.topic_segment == True
        LM->>Factories: TopicSegmenterFactory.from_config()
        Factories->>Backends: Instantiate segmenter
        Backends-->>LM: segmenter instance
        LM->>LM: Create SenMemBufferManager
    end
    
    LM->>Factories: MemoryManagerFactory.from_config()
    Factories->>Backends: Instantiate memory_manager
    Backends-->>LM: manager instance
    
    LM->>LM: Create ShortMemBufferManager
    
    alt config.index_strategy in ["embedding", "hybrid"]
        LM->>Factories: TextEmbedderFactory.from_config()
        Factories->>Backends: Instantiate embedder
        Backends-->>LM: text_embedder instance
    end
    
    alt config.retrieve_strategy in ["context", "hybrid"]
        LM->>Factories: ContextRetrieverFactory.from_config()
        Factories->>Backends: Instantiate context retriever
        Backends-->>LM: context_retriever instance
    end
    
    alt config.retrieve_strategy in ["embedding", "hybrid"]
        LM->>Factories: EmbeddingRetrieverFactory.from_config()
        Factories->>Backends: Instantiate embedding retriever
        Backends-->>LM: embedding_retriever instance
    end
    
    LM-->>User: LightMemory instance ready
```

Sources: [src/lightmem/memory/lightmem.py:107-182](), [src/lightmem/factory/](), [README.md:149-161]()

---

## Memory Processing Pipeline

The complete pipeline from raw messages to searchable memories involves multiple transformation stages, each with distinct responsibilities.

### add_memory() Pipeline

```mermaid
flowchart TD
    Start["add_memory(messages, *, force_segment, force_extract)"] --> CallID["Generate call_id for logging"]
    
    CallID --> Normalize["MessageNormalizer.normalize_messages()<br/>Add timestamps, weekday metadata"]
    
    Normalize --> CompressCheck{config.pre_compress?}
    
    CompressCheck -->|Yes| Compress["PreCompressor.compress()<br/>LLMLingua-2 or entropy"]
    CompressCheck -->|No| SkipCompress["Use normalized messages"]
    
    Compress --> SegmentCheck{config.topic_segment?}
    SkipCompress --> SegmentCheck
    
    SegmentCheck -->|No| EarlyReturn["Return emitted messages"]
    SegmentCheck -->|Yes| SenBuf["SenMemBufferManager.add_messages()"]
    
    SenBuf --> SegmentTrigger{force_segment OR<br/>buffer overflow?}
    
    SegmentTrigger -->|Yes| CutSeg["cut_with_segmenter()<br/>Semantic boundaries"]
    SegmentTrigger -->|No| NoSeg["No segments yet"]
    
    CutSeg --> Segments["Topic segments generated"]
    NoSeg --> CheckEmpty{segments empty?}
    
    CheckEmpty -->|Yes| ReturnEarly["Return empty result"]
    
    Segments --> ShortBuf["ShortMemBufferManager.add_segments()"]
    
    ShortBuf --> ExtractCheck{force_extract OR<br/>threshold reached?}
    
    ExtractCheck -->|No| WaitMore["Return result, wait for more"]
    ExtractCheck -->|Yes| AssignIDs["Assign global topic IDs<br/>GLOBAL_TOPIC_IDX increments"]
    
    AssignIDs --> SeqNums["assign_sequence_numbers_with_timestamps()<br/>Create timestamps_list, weekday_list, etc."]
    
    SeqNums --> MetaCheck{config.metadata_generate<br/>AND config.text_summary?}
    
    MetaCheck -->|Yes| Extract["MemoryManager.meta_text_extract()<br/>Use METADATA_GENERATE_PROMPT"]
    MetaCheck -->|No| SkipExtract["Skip extraction"]
    
    Extract --> TrackTokens["Update token_stats<br/>Track API usage"]
    
    TrackTokens --> Convert["convert_extraction_results_to_memory_entries()<br/>Create MemoryEntry objects"]
    
    Convert --> UpdateCheck{config.update mode?}
    
    UpdateCheck -->|online| Online["online_update()"]
    UpdateCheck -->|offline| Offline["offline_update()"]
    
    Online --> Done["Return result dict"]
    Offline --> Done
```

**Key Decision Points**:

1. **Pre-compression**: Controlled by `config.pre_compress` (line 254-274)
2. **Topic segmentation**: Controlled by `config.topic_segment` (line 276-294)
3. **Extraction triggering**: Based on `force_extract` flag or `extract_threshold` (line 299-303)
4. **Metadata generation**: Controlled by `config.metadata_generate` and `config.text_summary` (line 320-351)
5. **Update mode**: Controlled by `config.update` ("online" or "offline") (line 366-369)

### offline_update() and Memory Consolidation

```mermaid
flowchart TD
    Start["offline_update(memory_list)"] --> SaveCheck{config.index_strategy<br/>includes context?}
    
    SaveCheck -->|Yes| SaveFile["save_memory_entries()<br/>Write to memory_entries.json"]
    
    SaveCheck -->|No| SkipSave["Skip file save"]
    SaveFile --> EmbedCheck{config.index_strategy<br/>includes embedding?}
    SkipSave --> EmbedCheck
    
    EmbedCheck -->|No| EndEarly["End"]
    EmbedCheck -->|Yes| LoopStart["For each MemoryEntry:"]
    
    LoopStart --> Embed["TextEmbedder.embed(memory)"]
    
    Embed --> CheckExists{embedding_retriever.exists(id)?}
    
    CheckExists -->|Yes| NewUUID["Generate new UUID"]
    CheckExists -->|No| UseID["Use existing id"]
    
    NewUUID --> BuildPayload["Build payload dict<br/>14 fields from MemoryEntry"]
    UseID --> BuildPayload
    
    BuildPayload --> Insert["embedding_retriever.insert()<br/>vectors, payloads, ids"]
    
    Insert --> LoopNext{More entries?}
    
    LoopNext -->|Yes| LoopStart
    LoopNext -->|No| QueueCheck{construct_update_queue_trigger?}
    
    QueueCheck -->|Yes| ConstructQ["construct_update_queue_all_entries()"]
    QueueCheck -->|No| UpdateCheck{offline_update_trigger?}
    
    ConstructQ --> UpdateCheck
    
    UpdateCheck -->|Yes| UpdateAll["offline_update_all_entries()"]
    UpdateCheck -->|No| End["End"]
    
    UpdateAll --> End
```

### construct_update_queue_all_entries()

This method prepares each memory entry for future consolidation by finding similar memories that occurred earlier in time:

```mermaid
flowchart LR
    GetAll["embedding_retriever.get_all()"] --> Parallel["ThreadPoolExecutor<br/>max_workers threads"]
    
    Parallel --> ForEach["For each entry:"]
    
    ForEach --> Search["Search with entry.vector<br/>filter: float_time_stamp <= entry.time"]
    
    Search --> Filter["Remove self from results"]
    
    Filter --> Sort["Sort by similarity score"]
    
    Sort --> TopN["Keep top keep_top_n candidates"]
    
    TopN --> UpdatePayload["Add update_queue to payload<br/>[{id, score}, ...]"]
    
    UpdatePayload --> Write["embedding_retriever.update()"]
```

**Key Parameters**:
- `top_k`: Number of nearest neighbors to retrieve (default: 20)
- `keep_top_n`: Number of candidates to keep in update_queue (default: 10)
- `max_workers`: Number of parallel threads (default: 8)

### offline_update_all_entries()

This method performs the actual memory consolidation by using an LLM to decide whether to update, delete, or ignore each memory based on its update_queue:

```mermaid
flowchart TB
    GetAll["embedding_retriever.get_all()"] --> FindCandidates["For each entry:<br/>Find entries that have this entry in their update_queue"]
    
    FindCandidates --> HasCandidates{candidate_sources<br/>not empty?}
    
    HasCandidates -->|No| Skip["Skip entry"]
    HasCandidates -->|Yes| CallLLM["MemoryManager._call_update_llm()<br/>Use UPDATE_PROMPT"]
    
    CallLLM --> TrackTokens["Track update token usage"]
    
    TrackTokens --> ActionCheck{LLM action?}
    
    ActionCheck -->|delete| Delete["embedding_retriever.delete(id)"]
    ActionCheck -->|update| Update["Update payload.memory<br/>embedding_retriever.update()"]
    ActionCheck -->|ignore| Ignore["No operation"]
    
    Delete --> Next["Process next entry"]
    Update --> Next
    Ignore --> Next
```

**Key Parameters**:
- `score_threshold`: Minimum similarity score to consider for updates (default: 0.9)
- `max_workers`: Number of parallel threads (default: 5)

**LLM Decision Logic** (from `UPDATE_PROMPT`):
1. **Update**: Target and candidates describe the same fact but candidates provide more details
2. **Delete**: Direct conflict exists; candidates (more recent) take precedence
3. **Ignore**: Target and candidates are unrelated

Sources: [src/lightmem/memory/lightmem.py:194-377](), [src/lightmem/memory/lightmem.py:381-435](), [src/lightmem/memory/lightmem.py:436-516](), [src/lightmem/memory/lightmem.py:518-621](), [src/lightmem/memory/prompts.py:331-403]()

---

## Retrieval Operations

The `retrieve()` method provides a unified interface for querying stored memories, with the actual retrieval strategy determined by configuration.

```mermaid
flowchart TD
    Query["retrieve(query, limit, filters)"] --> GenEmbed["TextEmbedder.embed(query)"]
    
    GenEmbed --> Strategy{config.retrieve_strategy}
    
    Strategy -->|embedding| VectorSearch["embedding_retriever.search()<br/>query_vector, limit, filters"]
    Strategy -->|context| ContextSearch["context_retriever.search()<br/>BM25 keyword matching"]
    Strategy -->|hybrid| Stage1["Stage 1: BM25 filter<br/>Get top-N candidates"]
    
    Stage1 --> Stage2["Stage 2: Vector rerank<br/>Semantic similarity on candidates"]
    
    VectorSearch --> Results["List of results with payloads"]
    ContextSearch --> Results
    Stage2 --> Results
    
    Results --> Format["Format each result:<br/>'time_stamp weekday memory'"]
    
    Format --> Join["Join with newlines"]
    
    Join --> Return["Return formatted string"]
```

**Formatted Output Structure**:
```
2024-01-15T14:30:00.000 Mon User prefers morning flights
2024-01-15T14:35:00.000 Mon User travels for business quarterly
2024-01-16T09:20:00.000 Tue User's favorite destination is Barcelona
```

Each line contains:
1. ISO 8601 timestamp
2. Weekday abbreviation
3. Extracted memory text

This format enables the downstream LLM to understand temporal context when answering questions.

Sources: [src/lightmem/memory/lightmem.py:623-663]()

---

## Configuration-Driven Behavior

LightMem's behavior is entirely determined by the `BaseMemoryConfigs` object passed during initialization. Key architectural decisions are made at configuration time:

### Configuration Decision Tree

```mermaid
graph TB
    Config["BaseMemoryConfigs"] --> PreComp{pre_compress}
    Config --> TopicSeg{topic_segment}
    Config --> IndexStrat{index_strategy}
    Config --> RetrieveStrat{retrieve_strategy}
    Config --> UpdateMode{update}
    
    PreComp -->|True| UseComp["Instantiate PreCompressor"]
    PreComp -->|False| NoComp["Skip compression"]
    
    TopicSeg -->|True| UseSeg["Instantiate TopicSegmenter<br/>+ SenMemBufferManager"]
    TopicSeg -->|False| NoSeg["Direct extraction"]
    
    IndexStrat -->|embedding| VecIndex["TextEmbedder + EmbeddingRetriever"]
    IndexStrat -->|context| CtxIndex["ContextRetriever + save_memory_entries()"]
    IndexStrat -->|hybrid| BothIndex["Both vector and context"]
    
    RetrieveStrat -->|embedding| VecRetrieve["Semantic vector search"]
    RetrieveStrat -->|context| CtxRetrieve["BM25 keyword search"]
    RetrieveStrat -->|hybrid| HybridRetrieve["Two-stage: BM25 + vector rerank"]
    
    UpdateMode -->|online| OnlineUp["Immediate memory updates"]
    UpdateMode -->|offline| OfflineUp["Batch consolidation workflow"]
```

### Critical Configuration Fields

| Field | Type | Default | Impact on Architecture |
|-------|------|---------|------------------------|
| `pre_compress` | `bool` | `False` | Whether to instantiate `PreCompressor` |
| `topic_segment` | `bool` | `False` | Whether to use `TopicSegmenter` and `SenMemBufferManager` |
| `extract_threshold` | `float` | `0.5` | When `ShortMemBufferManager` triggers extraction |
| `index_strategy` | `str` | `None` | Which storage backends to use: `"embedding"`, `"context"`, `"hybrid"` |
| `retrieve_strategy` | `str` | `"embedding"` | Which retrieval method: `"embedding"`, `"context"`, `"hybrid"` |
| `update` | `str` | `"offline"` | Update mode: `"online"` (immediate) or `"offline"` (batch) |
| `messages_use` | `str` | `"user_only"` | Message filtering: `"user_only"`, `"assistant_only"`, `"hybrid"` |
| `metadata_generate` | `bool` | `True` | Whether to extract structured metadata |
| `text_summary` | `bool` | `True` | Whether to generate memory summaries |

Sources: [src/lightmem/configs/base.py](), [src/lightmem/memory/lightmem.py:107-182](), [README.md:454-483]()

---

## Summary

The core concepts of LightMem revolve around:

1. **Standardization**: `MessageNormalizer` ensures consistent timestamp handling across all messages
2. **Buffering**: Two-stage buffering (`SenMemBufferManager` → `ShortMemBufferManager`) enables intelligent batching
3. **Structure**: `MemoryEntry` dataclass provides a rich, queryable representation of extracted knowledge
4. **Extensibility**: Factory pattern allows pluggable backends for compression, extraction, embedding, and retrieval
5. **Pipeline**: Multi-stage transformation pipeline from raw messages to searchable, consolidated memories

These concepts combine to create a flexible, efficient memory management system that can be adapted to different use cases through configuration alone, without code modifications.

For detailed information on configuring these components, see [Configuration Guide](#4). For API usage examples, see [Getting Started](#2) and [Examples and Use Cases](#8).

---

