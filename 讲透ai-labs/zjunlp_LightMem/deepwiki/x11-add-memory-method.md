<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page add_memory() Method · fetched 2026-11-19 -->

# add_memory() Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/memory/lightmem.py](src/lightmem/memory/lightmem.py)
- [src/lightmem/memory/prompts.py](src/lightmem/memory/prompts.py)

</details>



This document provides detailed technical documentation for the `add_memory()` method of the [LightMemory](#5.1) class, which serves as the primary entry point for processing conversational messages and extracting structured memory entries.

For information about retrieving stored memories, see [retrieve() Method](#5.1.3). For memory consolidation operations, see [Update Methods](#5.1.4). For configuration of the underlying components, see [Configuration Guide](#4).

**Sources:** [src/lightmem/memory/lightmem.py:194-376]()

---

## Purpose and Scope

The `add_memory()` method implements the complete memory ingestion pipeline, transforming raw conversational messages into structured, searchable memory entries. This method orchestrates multiple processing stages including normalization, optional compression, topic segmentation, buffering, LLM-based extraction, and persistent storage.

This method is invoked whenever new conversational data needs to be added to the memory system. It handles both single messages and batches of messages, automatically managing buffers and triggering extraction based on configured thresholds.

**Sources:** [src/lightmem/memory/lightmem.py:194-238]()

---

## Method Signature

```python
def add_memory(
    self,
    messages,
    METADATA_GENERATE_PROMPT,
    *,
    force_segment: bool = False, 
    force_extract: bool = False
)
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `messages` | `dict` or `List[dict]` | Yes | Input message(s) to process. Each message must be a dict containing at minimum a `time_stamp` field in session format (e.g., "2023/05/20 (Sat) 00:44"). |
| `METADATA_GENERATE_PROMPT` | `str` | Yes | The prompt template used by the LLM to extract metadata and facts from conversations. Typically imported from [lightmem.memory.prompts](#5.6). |
| `force_segment` | `bool` | No (default: `False`) | When `True`, forces immediate topic segmentation regardless of buffer state. Useful for processing the final messages in a conversation. |
| `force_extract` | `bool` | `bool` | No (default: `False`) | When `True`, forces memory extraction even if the short-term buffer threshold has not been reached. |

### Return Value

Returns a `dict` containing pipeline execution metadata:

| Key | Type | Description |
|-----|------|-------------|
| `"add_input_prompt"` | `List[str]` | List of input prompts sent to the LLM for metadata generation (one per API call). |
| `"add_output_prompt"` | `List[str]` | Corresponding raw output responses from the LLM. |
| `"api_call_nums"` | `int` | Total number of API calls made during this invocation. |

**Note:** If topic segmentation is disabled (`config.topic_segment == False`), the method returns early with a different structure containing `"triggered"`, `"cut_index"`, `"boundaries"`, `"emitted_messages"`, and `"carryover_size"` fields.

**Sources:** [src/lightmem/memory/lightmem.py:194-201](), [src/lightmem/memory/lightmem.py:240-247](), [src/lightmem/memory/lightmem.py:276-285]()

---

## Processing Pipeline Overview

```mermaid
flowchart TD
    Input["messages input<br/>(dict or List[dict])"]
    
    Norm["MessageNormalizer.normalize_messages()<br/>Lines 251-253"]
    
    CompCheck{config.pre_compress<br/>enabled?<br/>Lines 254-274}
    
    Compress["PreCompressor.compress()<br/>Line 262"]
    
    TopicCheck{config.topic_segment<br/>enabled?<br/>Lines 276-285}
    
    EarlyReturn["Return segmentation result<br/>Lines 278-285"]
    
    SenBuf["SenMemBufferManager.add_messages()<br/>Line 287"]
    
    ForceSeg{force_segment<br/>== True?<br/>Lines 289-290}
    
    CutSeg["SenMemBufferManager.cut_with_segmenter()<br/>Line 290"]
    
    ShortBuf["ShortMemBufferManager.add_segments()<br/>Line 299"]
    
    ExtractCheck{extract_trigger_num<br/>> 0?<br/>Lines 301-303}
    
    NoExtract["Return empty result<br/>Line 303"]
    
    TopicMap["Assign global topic IDs<br/>Lines 305-316"]
    
    MetaCheck{config.metadata_generate<br/>&& config.text_summary?<br/>Lines 320-352}
    
    Extract["MemoryManager.meta_text_extract()<br/>Line 322"]
    
    Convert["convert_extraction_results_to_memory_entries()<br/>Lines 353-361"]
    
    UpdateMode{config.update<br/>mode?<br/>Lines 366-369}
    
    Online["online_update()<br/>Line 367"]
    
    Offline["offline_update()<br/>Line 369"]
    
    Return["Return result dict<br/>Line 376"]
    
    Input --> Norm
    Norm --> CompCheck
    CompCheck -->|Yes| Compress
    CompCheck -->|No| TopicCheck
    Compress --> TopicCheck
    TopicCheck -->|No| EarlyReturn
    TopicCheck -->|Yes| SenBuf
    SenBuf --> ForceSeg
    ForceSeg -->|Yes| CutSeg
    ForceSeg -->|No| ShortBuf
    CutSeg --> ShortBuf
    ShortBuf --> ExtractCheck
    ExtractCheck -->|No| NoExtract
    ExtractCheck -->|Yes| TopicMap
    TopicMap --> MetaCheck
    MetaCheck -->|Yes| Extract
    MetaCheck -->|No| Convert
    Extract --> Convert
    Convert --> UpdateMode
    UpdateMode -->|"online"| Online
    UpdateMode -->|"offline"| Offline
    Online --> Return
    Offline --> Return
```

**Diagram: add_memory() Processing Pipeline with Code References**

**Sources:** [src/lightmem/memory/lightmem.py:194-376]()

---

## Detailed Stage Descriptions

### Stage 1: Message Normalization

The first stage uses `MessageNormalizer` to standardize input messages with consistent timestamps and session tracking.

```mermaid
graph LR
    RawMsg["Raw messages<br/>(various formats)"]
    
    Normalizer["MessageNormalizer<br/>offset_ms=500<br/>Line 251"]
    
    Enriched["Enriched messages<br/>+ session_time<br/>+ time_stamp (ISO)<br/>+ weekday"]
    
    RawMsg --> Normalizer
    Normalizer --> Enriched
```

**Key operations:**
- Parses session-level timestamps from format `"2023/05/20 (Sat) 00:44"` [src/lightmem/memory/lightmem.py:37-56]()
- Maintains incrementing timestamps within each session using `last_timestamp_map` [src/lightmem/memory/lightmem.py:34-35]()
- Adds `offset_ms` (500ms by default) between consecutive messages in the same session [src/lightmem/memory/lightmem.py:92]()
- Enriches each message with `session_time`, ISO `time_stamp`, and `weekday` fields [src/lightmem/memory/lightmem.py:97-99]()

**Input validation:**
- Each message must be a dict [src/lightmem/memory/lightmem.py:79-80]()
- Each message must contain a `time_stamp` field [src/lightmem/memory/lightmem.py:81-83]()
- String inputs are rejected with a helpful error message [src/lightmem/memory/lightmem.py:71-72]()

**Sources:** [src/lightmem/memory/lightmem.py:27-103](), [src/lightmem/memory/lightmem.py:251-253]()

---

### Stage 2: Optional Pre-Compression

When `config.pre_compress` is enabled, messages undergo token-level compression before further processing.

```python
if self.config.pre_compress:
    if hasattr(self.compressor, "tokenizer") and self.compressor.tokenizer is not None:
        args = (msgs, self.compressor.tokenizer)
    elif self.config.topic_segment and hasattr(self.segmenter, "tokenizer"):
        args = (msgs, self.segmenter.tokenizer)
    else:
        args = (msgs,)
    
    compressed_messages = self.compressor.compress(*args)
```

The compression stage:
- Reduces token count by 60-80% using LLMLingua-2 or entropy-based methods [src/lightmem/memory/lightmem.py:254-274]()
- Intelligently selects tokenizer (compressor's, segmenter's, or none) [src/lightmem/memory/lightmem.py:255-260]()
- Logs target compression rate from configuration [src/lightmem/memory/lightmem.py:263-270]()
- Preserves message structure while compressing content

**Sources:** [src/lightmem/memory/lightmem.py:254-274]()

---

### Stage 3: Topic Segmentation and Sensory Buffer

This stage manages the sensory memory buffer and performs topic-based segmentation when enabled.

```mermaid
graph TB
    CompMsg["Compressed messages<br/>(or normalized if no compression)"]
    
    SenBuf["SenMemBufferManager<br/>max_tokens from segmenter.buffer_len<br/>Line 163"]
    
    AddMsg["add_messages()<br/>Line 287"]
    
    TokenCheck{Buffer tokens<br/>exceed max?}
    
    AutoCut["Automatic cut_with_segmenter()<br/>Called by add_messages internally"]
    
    ForceCut["Force cut_with_segmenter()<br/>Line 290<br/>if force_segment==True"]
    
    Segments["all_segments<br/>List of topic-coherent segments"]
    
    CompMsg --> SenBuf
    SenBuf --> AddMsg
    AddMsg --> TokenCheck
    TokenCheck -->|Yes| AutoCut
    TokenCheck -->|No| ForceCut
    AutoCut --> Segments
    ForceCut --> Segments
```

**SenMemBufferManager responsibilities:**
- Accumulates messages until `max_tokens` limit is reached [src/lightmem/memory/lightmem.py:163]()
- Uses `TopicSegmenter` to identify semantic boundaries for cutting [src/lightmem/memory/lightmem.py:287]()
- Returns list of topic-coherent message segments
- Each segment maintains original message structure with `sequence_number` prefixes

**Force segment behavior:**
- When `force_segment=True`, immediately cuts remaining buffer content [src/lightmem/memory/lightmem.py:289-290]()
- Useful for processing final messages in a conversation session
- Ensures no messages remain unprocessed in the buffer

**Sources:** [src/lightmem/memory/lightmem.py:276-297]()

---

### Stage 4: Short-Term Buffer and Extraction Triggering

The short-term buffer manages segments and determines when to trigger memory extraction.

```mermaid
graph TB
    AllSegs["all_segments<br/>from sensory buffer"]
    
    ShortBuf["ShortMemBufferManager<br/>max_tokens=512<br/>Line 166"]
    
    AddSegs["add_segments(all_segments,<br/>config.messages_use,<br/>force_extract)<br/>Line 299"]
    
    Check{Threshold<br/>reached?}
    
    NoExtract["extract_trigger_num = 0<br/>Return early<br/>Line 303"]
    
    Extract["extract_trigger_num > 0<br/>extract_list populated<br/>Lines 299-303"]
    
    AllSegs --> ShortBuf
    ShortBuf --> AddSegs
    AddSegs --> Check
    Check -->|No| NoExtract
    Check -->|Yes| Extract
```

**ShortMemBufferManager behavior:**
- Initialized with `max_tokens=512` and appropriate tokenizer [src/lightmem/memory/lightmem.py:166]()
- Tracks accumulated segments until extraction threshold
- Returns tuple: `(extract_trigger_num, extract_list)`
  - `extract_trigger_num`: Number of times extraction was triggered (0 if not triggered)
  - `extract_list`: Batched segments ready for extraction

**Force extract behavior:**
- When `force_extract=True`, triggers extraction regardless of buffer state [src/lightmem/memory/lightmem.py:299]()
- Ensures remaining buffered segments are processed

**Early termination:**
- If `extract_trigger_num == 0`, method returns immediately with empty result [src/lightmem/memory/lightmem.py:301-303]()
- No LLM calls are made, no storage operations occur

**Sources:** [src/lightmem/memory/lightmem.py:166](), [src/lightmem/memory/lightmem.py:299-303]()

---

### Stage 5: Global Topic ID Assignment

Before extraction, each segment receives a globally unique topic ID for tracking.

```python
global GLOBAL_TOPIC_IDX
topic_id_mapping = []
for api_call_segments in extract_list:
    api_call_topic_ids = []
    for topic_segment in api_call_segments:
        api_call_topic_ids.append(GLOBAL_TOPIC_IDX)
        GLOBAL_TOPIC_IDX += 1
    topic_id_mapping.append(api_call_topic_ids)
```

**Topic ID management:**
- Uses module-level `GLOBAL_TOPIC_IDX` counter [src/lightmem/memory/lightmem.py:24]()
- Increments globally across all `add_memory()` invocations
- Maintains mapping structure aligned with `extract_list` batching
- Enables tracing memories back to their original conversation topics

**Timestamp assignment:**
- Calls `assign_sequence_numbers_with_timestamps()` to enrich segments [src/lightmem/memory/lightmem.py:316]()
- Returns enriched `extract_list`, `timestamps_list`, `weekday_list`, `speaker_list`, `topic_id_map`

**Sources:** [src/lightmem/memory/lightmem.py:24](), [src/lightmem/memory/lightmem.py:305-316]()

---

### Stage 6: LLM-Based Metadata Extraction

When metadata generation is enabled, the LLM extracts structured facts from conversation segments.

```mermaid
graph LR
    ExtractList["extract_list<br/>Batched segments"]
    
    Prompt["METADATA_GENERATE_PROMPT<br/>From lightmem.memory.prompts"]
    
    Manager["MemoryManager.meta_text_extract()<br/>Line 322"]
    
    LLM["LLM Backend<br/>(OpenAI/Transformers/etc)"]
    
    Results["extracted_results<br/>List of extraction outputs"]
    
    ExtractList --> Manager
    Prompt --> Manager
    Manager --> LLM
    LLM --> Results
```

**Extraction process:**
- Only executes if both `config.metadata_generate` and `config.text_summary` are `True` [src/lightmem/memory/lightmem.py:320]()
- Calls `MemoryManager.meta_text_extract()` with the prompt, segments, and topic IDs [src/lightmem/memory/lightmem.py:322]()
- LLM returns structured JSON containing extracted facts with `source_id` references

**Result structure:**
Each item in `extracted_results` contains:
- `"input_prompt"`: The formatted prompt sent to the LLM
- `"output_prompt"`: Raw LLM response text
- `"cleaned_result"`: Parsed JSON containing extracted facts
- `"usage"`: Token consumption metrics (prompt, completion, total)

**Token tracking:**
Token statistics are accumulated for each API call [src/lightmem/memory/lightmem.py:325-347]():

```python
if "usage" in item:
    usage = item["usage"]
    self.token_stats["add_memory_calls"] += 1
    self.token_stats["add_memory_prompt_tokens"] += usage.get("prompt_tokens", 0)
    self.token_stats["add_memory_completion_tokens"] += usage.get("completion_tokens", 0)
    self.token_stats["add_memory_total_tokens"] += usage.get("total_tokens", 0)
```

**Sources:** [src/lightmem/memory/lightmem.py:320-352](), [src/lightmem/memory/prompts.py:1-134]()

---

### Stage 7: Memory Entry Conversion

Extracted facts are converted into structured `MemoryEntry` objects with full metadata.

```python
memory_entries = convert_extraction_results_to_memory_entries(
    extracted_results=extracted_results,
    timestamps_list=timestamps_list,
    weekday_list=weekday_list,
    speaker_list=speaker_list,
    topic_id_map=topic_id_map,
    max_source_ids=max_source_ids,
    logger=self.logger
)
```

**MemoryEntry structure:**
Each `MemoryEntry` object contains [src/lightmem/memory/utils.py]():
- `id`: Unique UUID for the memory
- `time_stamp`: ISO timestamp string
- `float_time_stamp`: Float representation for filtering
- `weekday`: Day of the week (e.g., "Mon", "Tue")
- `topic_id`: Assigned topic identifier
- `topic_summary`: Optional topic description
- `category`, `subcategory`: Taxonomic classification
- `memory_class`: Type of memory
- `memory`: The extracted fact text
- `original_memory`, `compressed_memory`: Preservation of source content
- `speaker_id`, `speaker_name`: Speaker attribution

**Conversion logic:**
- Maps `source_id` from LLM output to corresponding timestamp/weekday [src/lightmem/memory/lightmem.py:353-361]()
- Validates `max_source_ids` to ensure facts reference valid messages [src/lightmem/memory/lightmem.py:318-319]()
- Logs details for each created entry for debugging [src/lightmem/memory/lightmem.py:363-364]()

**Sources:** [src/lightmem/memory/lightmem.py:353-365]()

---

### Stage 8: Storage and Indexing

The final stage persists `MemoryEntry` objects using either online or offline update strategies.

```mermaid
graph TB
    MemEntries["memory_entries<br/>List of MemoryEntry objects"]
    
    UpdateCheck{config.update<br/>mode?}
    
    OnlineMode["online_update(memory_entries)<br/>Line 367"]
    
    OfflineMode["offline_update(memory_entries)<br/>Line 369"]
    
    SaveFile{index_strategy<br/>includes context?}
    
    EmbedCheck{index_strategy<br/>includes embedding?}
    
    FileStore["save_memory_entries()<br/>memory_entries.json"]
    
    EmbedLoop["For each memory:<br/>1. text_embedder.embed()<br/>2. embedding_retriever.insert()"]
    
    QdrantDB[("Qdrant Vector DB<br/>collection from config")]
    
    BM25File[("memory_entries.json<br/>for BM25 indexing")]
    
    MemEntries --> UpdateCheck
    UpdateCheck -->|"online"| OnlineMode
    UpdateCheck -->|"offline"| OfflineMode
    
    OfflineMode --> SaveFile
    SaveFile -->|Yes| FileStore
    FileStore --> BM25File
    SaveFile -->|No or Also| EmbedCheck
    
    EmbedCheck -->|Yes| EmbedLoop
    EmbedLoop --> QdrantDB
```

**Online update mode:**
- Defined at [src/lightmem/memory/lightmem.py:378-379]()
- Currently a placeholder returning `None`
- Intended for immediate memory indexing in future implementations

**Offline update mode:**
- Implements batch storage operations [src/lightmem/memory/lightmem.py:381-434]()
- Behavior depends on `config.index_strategy`:

| Strategy | File Storage | Vector Storage | Context Storage |
|----------|-------------|----------------|-----------------|
| `"context"` | Yes (`memory_entries.json`) | No | Yes (BM25 uses file) |
| `"embedding"` | No | Yes (Qdrant) | No |
| `"hybrid"` | Yes | Yes | Yes |

**Embedding and insertion process** (when `index_strategy` includes `"embedding"`):

```python
for mem_obj in memory_list:
    embedding_vector = self.text_embedder.embed(mem_obj.memory)
    ids = mem_obj.id
    while self.embedding_retriever.exists(ids):
        ids = str(uuid.uuid4())
        mem_obj.id = ids
    
    payload = {
        "time_stamp": mem_obj.time_stamp,
        "float_time_stamp": mem_obj.float_time_stamp,
        "weekday": mem_obj.weekday,
        # ... all MemoryEntry fields ...
    }
    
    self.embedding_retriever.insert(
        vectors=[embedding_vector],
        payloads=[payload],
        ids=[ids]
    )
```

**Key behaviors:**
- Embeds the `memory` field (extracted fact text) [src/lightmem/memory/lightmem.py:395]()
- Ensures unique IDs by regenerating on collision [src/lightmem/memory/lightmem.py:397-399]()
- Stores complete `MemoryEntry` metadata in Qdrant payload [src/lightmem/memory/lightmem.py:400-414]()
- Logs insertion count on completion [src/lightmem/memory/lightmem.py:422]()

**Optional triggers:**
The `offline_update()` method accepts additional flags:
- `construct_update_queue_trigger`: Builds update queues for memory consolidation [src/lightmem/memory/lightmem.py:423-428]()
- `offline_update_trigger`: Triggers memory merging/deletion based on similarity [src/lightmem/memory/lightmem.py:430-434]()

**Sources:** [src/lightmem/memory/lightmem.py:366-434]()

---

## Configuration Dependencies

The `add_memory()` method behavior is controlled by multiple configuration fields:

| Configuration Field | Impact on add_memory() | Related Components |
|---------------------|------------------------|-------------------|
| `config.pre_compress` | Enables/disables token compression stage | `PreCompressor` [src/lightmem/memory/lightmem.py:157-159]() |
| `config.topic_segment` | Enables/disables topic segmentation and buffers | `TopicSegmenter`, `SenMemBufferManager` [src/lightmem/memory/lightmem.py:160-163]() |
| `config.metadata_generate` | Enables/disables LLM extraction | `MemoryManager` [src/lightmem/memory/lightmem.py:320]() |
| `config.text_summary` | Must be True (with metadata_generate) for extraction | `MemoryManager` [src/lightmem/memory/lightmem.py:320]() |
| `config.messages_use` | Passed to buffer manager and extraction logic | `ShortMemBufferManager` [src/lightmem/memory/lightmem.py:299]() |
| `config.index_strategy` | Determines storage backend (`"context"`, `"embedding"`, `"hybrid"`) | `TextEmbedder`, `EmbeddingRetriever` [src/lightmem/memory/lightmem.py:167-169]() |
| `config.update` | Selects online vs offline update mode | `online_update()`, `offline_update()` [src/lightmem/memory/lightmem.py:366-369]() |

**Early termination conditions:**
- If `config.topic_segment == False`, returns after normalization/compression [src/lightmem/memory/lightmem.py:276-285]()
- If extraction is not triggered (and not forced), returns empty result [src/lightmem/memory/lightmem.py:301-303]()

**Sources:** [src/lightmem/memory/lightmem.py:107-182](), [src/lightmem/memory/lightmem.py:194-376]()

---

## Token Statistics Tracking

The method maintains comprehensive token usage statistics accessible via `self.token_stats`.

```mermaid
graph LR
    InitStats["Initialize token_stats dict<br/>Lines 142-153"]
    
    Usage["LLM returns usage dict<br/>prompt_tokens<br/>completion_tokens<br/>total_tokens"]
    
    Accumulate["Accumulate per API call<br/>Lines 331-334"]
    
    Log["Log cumulative stats<br/>Lines 371-375"]
    
    GetStats["get_token_statistics()<br/>Lines 665-698"]
    
    InitStats --> Usage
    Usage --> Accumulate
    Accumulate --> Log
    Log --> GetStats
```

**Tracked metrics for add_memory:**
- `add_memory_calls`: Number of LLM invocations
- `add_memory_prompt_tokens`: Total prompt tokens consumed
- `add_memory_completion_tokens`: Total completion tokens generated
- `add_memory_total_tokens`: Sum of prompt and completion tokens

**Access pattern:**
```python
lm = LightMemory.from_config(config)
lm.add_memory(messages, METADATA_GENERATE_PROMPT)
stats = lm.get_token_statistics()

print(f"API calls: {stats['llm']['add_memory']['calls']}")
print(f"Total tokens: {stats['llm']['add_memory']['total_tokens']}")
```

**Sources:** [src/lightmem/memory/lightmem.py:142-153](), [src/lightmem/memory/lightmem.py:325-347](), [src/lightmem/memory/lightmem.py:665-698]()

---

## Call Identification and Logging

Each `add_memory()` invocation generates a unique call ID for structured logging.

```python
call_id = f"add_memory_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
self.logger.info(f"========== START {call_id} ==========")
# ... processing ...
self.logger.info(f"========== END {call_id} ==========")
```

**Logging coverage:**
- Call parameters (`force_segment`, `force_extract`) [src/lightmem/memory/lightmem.py:242]()
- Input/output samples at DEBUG level [src/lightmem/memory/lightmem.py:248-253]()
- Compression rates and results [src/lightmem/memory/lightmem.py:270-271]()
- Segment counts and details [src/lightmem/memory/lightmem.py:296-297]()
- Extraction trigger status [src/lightmem/memory/lightmem.py:302-315]()
- API call token consumption [src/lightmem/memory/lightmem.py:336-341]()
- Created MemoryEntry details [src/lightmem/memory/lightmem.py:362-364]()
- Cumulative token statistics [src/lightmem/memory/lightmem.py:371-375]()

**Log levels:**
- `INFO`: High-level pipeline progress and statistics
- `DEBUG`: Detailed data samples and intermediate results

**Sources:** [src/lightmem/memory/lightmem.py:240-376]()

---

## Usage Examples

### Basic Usage

```python
from lightmem.memory.lightmem import LightMemory
from lightmem.memory.prompts import METADATA_GENERATE_PROMPT

# Initialize from configuration
lm = LightMemory.from_config(config_dict)

# Single message
message = {
    "time_stamp": "2024/01/15 (Mon) 14:30",
    "role": "user",
    "content": "I just finished reading The Great Gatsby."
}

result = lm.add_memory(message, METADATA_GENERATE_PROMPT)
print(f"API calls made: {result['api_call_nums']}")
```

### Batch Processing

```python
# Multiple messages in a conversation
messages = [
    {"time_stamp": "2024/01/15 (Mon) 14:30", "role": "user", "content": "I'm planning a trip to Japan."},
    {"time_stamp": "2024/01/15 (Mon) 14:31", "role": "assistant", "content": "That sounds exciting!"},
    {"time_stamp": "2024/01/15 (Mon) 14:32", "role": "user", "content": "I want to visit Tokyo and Kyoto."}
]

result = lm.add_memory(messages, METADATA_GENERATE_PROMPT)
```

### Forced Extraction

```python
# Force extraction at conversation boundaries
messages = [
    {"time_stamp": "2024/01/15 (Mon) 15:00", "role": "user", "content": "Thanks for the help!"}
]

# Force both segmentation and extraction to process final messages
result = lm.add_memory(
    messages, 
    METADATA_GENERATE_PROMPT,
    force_segment=True,
    force_extract=True
)
```

### Using Alternative Prompts

```python
from lightmem.memory.prompts import METADATA_GENERATE_PROMPT_locomo

# For multi-speaker conversations with image descriptions
result = lm.add_memory(messages, METADATA_GENERATE_PROMPT_locomo)
```

**Sources:** [src/lightmem/memory/lightmem.py:194-376](), [src/lightmem/memory/prompts.py:1-134]()

---

## Error Handling and Edge Cases

### Input Validation Errors

The method performs strict validation on input messages:

**Missing timestamp:**
```python
# This will raise ValueError
messages = [{"role": "user", "content": "Hello"}]
# ValueError: Each message should contain a 'time_stamp' field
```

**Invalid timestamp format:**
```python
# This will raise ValueError
messages = [{"time_stamp": "invalid format", "content": "Hello"}]
# ValueError: Failed to parse session time format: 'invalid format'
```

**Non-dict message:**
```python
# This will raise ValueError
messages = ["string message"]
# ValueError: Each item in messages list must be a dict.
```

### Empty Segment Conditions

If no segments are generated (empty buffer, no content):
```python
if not all_segments:
    self.logger.debug(f"[{call_id}] No segments generated, returning empty result")
    return result  # Returns {"add_input_prompt": [], "add_output_prompt": [], "api_call_nums": 0}
```

### Topic Segmentation Disabled

When `config.topic_segment == False`, the method returns immediately after compression:
```python
return {
    "triggered": True,
    "cut_index": len(msgs),
    "boundaries": [0, len(msgs)],
    "emitted_messages": msgs,
    "carryover_size": 0,
}
```

**Sources:** [src/lightmem/memory/lightmem.py:71-83](), [src/lightmem/memory/lightmem.py:37-56](), [src/lightmem/memory/lightmem.py:292-294](), [src/lightmem/memory/lightmem.py:276-285]()

---

## Performance Considerations

### API Call Batching

The method batches segments to minimize API calls:
- `ShortMemBufferManager` accumulates segments before triggering extraction [src/lightmem/memory/lightmem.py:166]()
- `extract_list` groups segments into batches for `meta_text_extract()` [src/lightmem/memory/lightmem.py:299]()
- Each batch becomes one API call to the LLM [src/lightmem/memory/lightmem.py:322]()

### Token Compression

Pre-compression reduces downstream costs:
- 60-80% token reduction before segmentation [documented in prompts analysis]
- Smaller segments require less LLM context
- Fewer tokens in prompts = lower API costs

### Buffer Management

Two-stage buffering optimizes processing:
- **Sensory buffer**: Accumulates until topic boundary detected
- **Short-term buffer**: Waits for sufficient context before extraction
- Prevents premature extraction from incomplete context

### Embedding Batch Operations

While the current implementation embeds memories individually [src/lightmem/memory/lightmem.py:394-420](), the loop structure allows for future batching optimization.

**Sources:** [src/lightmem/memory/lightmem.py:163](), [src/lightmem/memory/lightmem.py:166](), [src/lightmem/memory/lightmem.py:254-274](), [src/lightmem/memory/lightmem.py:394-420]()

---

## Related Methods and Components

### Complementary Methods

- **[retrieve()](#5.1.3)**: Query and retrieve stored memories
- **[offline_update()](#5.1.4)**: Called by `add_memory()` for storage
- **[construct_update_queue_all_entries()](#5.1.4)**: Memory consolidation queue building
- **[offline_update_all_entries()](#5.1.4)**: Batch memory merging and deduplication

### Key Components Used

| Component | Role in add_memory() | Configuration |
|-----------|---------------------|---------------|
| `MessageNormalizer` | Timestamp standardization | Hardcoded `offset_ms=500` [src/lightmem/memory/lightmem.py:251]() |
| `PreCompressor` | Token reduction | `config.pre_compress`, `config.pre_compressor` |
| `TopicSegmenter` | Semantic boundary detection | `config.topic_segment`, `config.topic_segmenter` |
| `SenMemBufferManager` | Sensory memory accumulation | `max_tokens` from segmenter |
| `ShortMemBufferManager` | Short-term memory threshold | `max_tokens=512` |
| `MemoryManager` | LLM-based extraction | `config.memory_manager` |
| `TextEmbedder` | Vector generation | `config.text_embedder` |
| `EmbeddingRetriever` | Vector storage (Qdrant) | `config.embedding_retriever` |

**Sources:** [src/lightmem/memory/lightmem.py:107-182](), [src/lightmem/memory/lightmem.py:194-434]()

---

## Integration with MCP Server

The MCP server exposes `add_memory()` as a tool:

```python
@mcp.tool()
async def add_memory(
    messages: str,
    force_segment: bool = False,
    force_extract: bool = False
) -> str:
    """Add new memories from message history."""
    messages_list = json.loads(messages)
    
    result = lightmem_instance.add_memory(
        messages_list,
        METADATA_GENERATE_PROMPT,
        force_segment=force_segment,
        force_extract=force_extract
    )
    
    return json.dumps({
        "status": "success",
        "api_calls": result.get("api_call_nums", 0),
        "message": f"Successfully processed {len(messages_list)} messages"
    })
```

**Key differences from direct API usage:**
- Messages passed as JSON string (serialized `List[dict]`)
- Returns simplified status response
- Always uses `METADATA_GENERATE_PROMPT` (not customizable via MCP)
- Integrated with singleton `lightmem_instance`

**Sources:** [mcp/server.py]() (MCP server implementation)

---

