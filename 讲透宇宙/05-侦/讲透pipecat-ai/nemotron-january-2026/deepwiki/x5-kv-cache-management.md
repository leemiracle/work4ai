<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page KV Cache Management · fetched 2026-11-25 -->

# KV Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/two-slot-llm-implementation.md](docs/two-slot-llm-implementation.md)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)

</details>



## Purpose and Scope

This document details the KV (Key-Value) cache management strategy used by the `LlamaCppBufferedLLMService` to achieve 100% cache reuse and avoid race conditions during multi-turn conversations. The single-slot operation approach ensures deterministic behavior and optimal performance by never canceling in-flight generations.

For information about the overall buffered LLM architecture, see [6.3.1 Buffered LLM with llama.cpp](). For vLLM's cache management (which differs significantly), see [6.3.3 vLLM Integration]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31]()

---

## KV Cache Fundamentals

### What is KV Cache?

The KV cache stores the computed key and value tensors from the transformer's attention mechanism for previously processed tokens. When generating token N+1, instead of recomputing attention for all N previous tokens, the model reuses the cached K and V tensors, dramatically reducing computation.

**Cache Hit Ratio = tokens_cached / (tokens_cached + tokens_evaluated)**

- **tokens_cached**: Tokens retrieved from cache (no computation needed) [pipecat_bots/llama_cpp_buffered_llm.py:89-99]()
- **tokens_evaluated**: Tokens requiring full attention computation [pipecat_bots/llama_cpp_buffered_llm.py:90-100]()
- High cache hit ratio (>90%) = Fast Time-To-First-Byte (TTFB) [pipecat_bots/llama_cpp_buffered_llm.py:115-116]()
- Low cache hit ratio (<50%) = Context shifted or cold start [pipecat_bots/llama_cpp_buffered_llm.py:116-117]()

### Why Cache Reuse Matters for Voice Agents

In conversational AI, each turn's prompt includes:
1. System prompt (constant across conversation)
2. Conversation history (grows with each turn)
3. Current user message (new)

Without cache reuse, the LLM recomputes attention for the entire conversation history on every turn, creating O(n²) complexity as the conversation grows. With 100% cache reuse, only the new user message requires computation.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-145](), [pipecat_bots/llama_cpp_buffered_llm.py:105-119]()

---

## Single-Slot Operation Strategy

### Core Principle: Never Cancel Mid-Stream

The buffered LLM service achieves 100% KV cache reuse by running generations to completion without mid-stream cancellation. This single-slot strategy eliminates race conditions inherent in two-slot alternation approaches described in historical documentation.

```mermaid
graph TB
    subgraph "Turn 1"
        T1_Prompt["Prompt: System + User1"]
        T1_Cache["KV Cache: Empty"]
        T1_Gen["Generate Response1<br/>(all tokens evaluated)"]
        T1_CacheEnd["KV Cache: System + User1 + Response1"]
        
        T1_Prompt --> T1_Cache
        T1_Cache --> T1_Gen
        T1_Gen --> T1_CacheEnd
    end
    
    subgraph "Turn 2"
        T2_Prompt["Prompt: System + User1 + Response1 + User2"]
        T2_Cache["KV Cache: System + User1 + Response1<br/>(100% reused)"]
        T2_Gen["Generate Response2<br/>(only User2 evaluated)"]
        T2_CacheEnd["KV Cache: Full history + Response2"]
        
        T2_Prompt --> T2_Cache
        T2_Cache --> T2_Gen
        T2_Gen --> T2_CacheEnd
    end
    
    subgraph "Turn 3"
        T3_Prompt["Prompt: Full history + User3"]
        T3_Cache["KV Cache: Full history<br/>(100% reused)"]
        T3_Gen["Generate Response3<br/>(only User3 evaluated)"]
        T3_CacheEnd["KV Cache: Full history + Response3"]
        
        T3_Prompt --> T3_Cache
        T3_Cache --> T3_Gen
        T3_Gen --> T3_CacheEnd
    end
    
    T1_CacheEnd -.preserved.-> T2_Cache
    T2_CacheEnd -.preserved.-> T3_Cache
```

**Diagram: KV Cache Growth Across Conversation Turns**

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:6-7](), [pipecat_bots/llama_cpp_buffered_llm.py:22-26]()

### Slot Configuration

The service operates with a single slot identifier, configured at initialization:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `slot_id` | 0 (default) | Fixed slot for all generations [pipecat_bots/llama_cpp_buffered_llm.py:164]() |
| `--parallel` | 1 (llama.cpp server) | Single slot, no alternation [pipecat_bots/llama_cpp_buffered_llm.py:26]() |
| `cache_prompt` | `True` | Enable KV cache for this slot [pipecat_bots/llama_cpp_buffered_llm.py:621]() |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:164](), [pipecat_bots/llama_cpp_buffered_llm.py:621]()

---

## Cache State Management

### Prompt Construction and Cache Alignment

The service maintains two critical state variables to ensure cache alignment:

```mermaid
graph LR
    subgraph "Generation N"
        PromptN["_prompt<br/>(System + History)"]
        GenTextN["_generated_text<br/>(Response so far)"]
        FullPromptN["full_prompt = _prompt + _generated_text"]
        
        PromptN --> FullPromptN
        GenTextN --> FullPromptN
        FullPromptN --> HTTPRequestN["HTTP POST /completion<br/>cache_prompt: True"]
    end
    
    subgraph "Generation N+1"
        PromptNP1["_prompt<br/>(System + History + New User Msg)"]
        GenTextNP1["_generated_text<br/>(Empty string)"]
        FullPromptNP1["full_prompt = _prompt + ''"]
        
        PromptNP1 --> FullPromptNP1
        GenTextNP1 --> FullPromptNP1
        FullPromptNP1 --> HTTPRequestNP1["HTTP POST /completion<br/>cache_prompt: True"]
    end
    
    HTTPRequestN -.cache updated.-> HTTPRequestNP1
```

**Diagram: Cache State Variables Across Generations**

The implementation maintains these variables:

- **`_prompt`**: Formatted ChatML prompt without generated text [pipecat_bots/llama_cpp_buffered_llm.py:195]()
- **`_generated_text`**: Accumulated response from current turn [pipecat_bots/llama_cpp_buffered_llm.py:196]()
- **`full_prompt`**: Combined prompt sent to llama.cpp [pipecat_bots/llama_cpp_buffered_llm.py:615]()

Each time the service generates more tokens (within the same turn), it appends to `_generated_text`, ensuring the next HTTP request's prompt matches the cache state exactly.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:195-196](), [pipecat_bots/llama_cpp_buffered_llm.py:615](), [pipecat_bots/llama_cpp_buffered_llm.py:694]()

### Context Window Management

The service queries the llama.cpp server for its actual context size and trims messages when necessary:

```mermaid
graph TB
    Start["Receive LLMContext"]
    Query["Query Server Props<br/>/props endpoint"]
    GetCtx["Extract n_ctx<br/>(e.g., 16384 tokens)"]
    Reserve["Calculate available<br/>= n_ctx - reserve_tokens"]
    Estimate["Estimate tokens per message<br/>(~4 chars/token + 10 overhead)"]
    Trim["Trim oldest messages<br/>(keep system + recent)"]
    Format["Format as ChatML<br/>_format_messages()"]
    Send["Send to llama.cpp"]
    
    Start --> Query
    Query --> GetCtx
    GetCtx --> Reserve
    Reserve --> Estimate
    Estimate --> Trim
    Trim --> Format
    Format --> Send
    
    Preserve["Always Preserve:<br/>- System message (first)<br/>- Most recent messages"]
    Trim -.->|"if needed"| Preserve
```

**Diagram: Context Window Management Flow**

The trimming logic ensures:
1. System message always kept (provides consistent base for cache) [pipecat_bots/llama_cpp_buffered_llm.py:356-358]()
2. Oldest messages dropped first when limit exceeded [pipecat_bots/llama_cpp_buffered_llm.py:378-386]()
3. Cache remains valid because prefix (system + kept messages) is unchanged.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:228-260](), [pipecat_bots/llama_cpp_buffered_llm.py:346-386]()

---

## Generation Lifecycle and Cache Updates

### Incremental Generation Within a Turn

A single turn may involve multiple HTTP requests to llama.cpp, each building on the previous cache state:

```mermaid
sequenceDiagram
    participant Service as "LlamaCppBufferedLLMService"
    participant LlamaCpp as "llama.cpp Server<br/>(Slot 0)"
    participant Buffer as "SentenceBuffer"
    
    Note over Service: New turn begins<br/>_generated_text = ""
    
    Service->>Service: Format prompt from messages
    Service->>LlamaCpp: POST /completion<br/>prompt=_prompt + ""<br/>n_predict=24<br/>slot_id=0
    
    Note over LlamaCpp: First generation<br/>Cache: System + History<br/>(tokens_cached > 0)
    
    LlamaCpp-->>Service: Stream tokens (24 max)<br/>timings: {cache_n: 150, prompt_n: 5}
    
    Service->>Service: _generated_text += "Hello, how can"
    Service->>Buffer: Add text + token count
    
    Buffer-->>Service: No complete sentence yet
    
    Note over Service: Continue generation<br/>(same turn)
    
    Service->>LlamaCpp: POST /completion<br/>prompt=_prompt + "Hello, how can"<br/>n_predict=32<br/>slot_id=0
    
    Note over LlamaCpp: Incremental generation<br/>Cache: Previous + "Hello, how can"
    
    LlamaCpp-->>Service: Stream tokens (32 max)<br/>timings: {cache_n: 159, prompt_n: 0}
    
    Service->>Service: _generated_text += " I help you?"
    Service->>Buffer: Add text + token count
    
    Buffer-->>Service: Complete sentence extracted:<br/>"Hello, how can I help you?"
    
    Service->>Service: Emit to TTS and wait
```

**Diagram: Incremental Generation with Cache Updates**

Key observations:
- Each generation within a turn extends `_generated_text` [pipecat_bots/llama_cpp_buffered_llm.py:694]()
- Subsequent requests see higher `cache_n` (tokens cached) and lower `prompt_n` (tokens evaluated) [pipecat_bots/llama_cpp_buffered_llm.py:665-667]()
- Cache hit ratio improves as the response grows.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:459-527](), [pipecat_bots/llama_cpp_buffered_llm.py:600-696]()

### Generation Interruption Handling

When a user interrupts, the service increments `_generation_id` to invalidate in-flight results:

```mermaid
graph TB
    InFlight["Generation in progress<br/>generation_id = 5"]
    Interrupt["InterruptionFrame received"]
    Increment["generation_id = 6"]
    Check["HTTP response arrives<br/>checks generation_id"]
    Discard["generation_id mismatch<br/>(5 != 6)<br/>Discard results"]
    NewGen["Start new generation<br/>generation_id = 6"]
    
    InFlight --> Interrupt
    Interrupt --> Increment
    Increment --> Check
    Check --> Discard
    Discard --> NewGen
    
    State["State reset:<br/>- _buffer.clear()<br/>- _cancelled = True<br/>- _continue_event.set()"]
    Interrupt --> State
```

**Diagram: Interruption Handling with Generation ID**

This avoids race conditions where stale results from a cancelled generation could corrupt the output stream. The check occurs at [pipecat_bots/llama_cpp_buffered_llm.py:638-639]() on every streaming chunk.

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:313-328](), [pipecat_bots/llama_cpp_buffered_llm.py:417-418](), [pipecat_bots/llama_cpp_buffered_llm.py:638-639]()

---

## Metrics and Monitoring

### Cache Hit Ratio Tracking

The `LLMSlotMetricsFrame` [pipecat_bots/llama_cpp_buffered_llm.py:78-131]() captures detailed cache metrics:

| Metric | Source | Purpose |
|--------|--------|---------|
| `tokens_cached` | `timings.cache_n` | Tokens retrieved from cache [pipecat_bots/llama_cpp_buffered_llm.py:665]() |
| `tokens_evaluated` | `timings.prompt_n` | Tokens requiring computation [pipecat_bots/llama_cpp_buffered_llm.py:666]() |
| `tokens_predicted` | `timings.predicted_n` | Tokens generated in response [pipecat_bots/llama_cpp_buffered_llm.py:667]() |
| `first_segment_tokens_cached` | First gen `cache_n` | TTFB analysis [pipecat_bots/llama_cpp_buffered_llm.py:671]() |
| `first_segment_tokens_evaluated` | First gen `prompt_n` | TTFB analysis [pipecat_bots/llama_cpp_buffered_llm.py:672]() |

**Cache Hit Ratio Calculation:**
```python
cache_hit_ratio = tokens_cached / (tokens_cached + tokens_evaluated)
```
[pipecat_bots/llama_cpp_buffered_llm.py:108-109]()

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:78-131](), [pipecat_bots/llama_cpp_buffered_llm.py:665-673]()

### First Segment Metrics (TTFB Analysis)

The service tracks first segment metrics separately [pipecat_bots/llama_cpp_buffered_llm.py:670-673]() because they correlate directly with Time-To-First-Byte (TTFB):

```mermaid
graph LR
    HighCache["first_segment_cache_hit_ratio > 90%"]
    FastTTFB["Fast TTFB<br/>(~200-400ms)"]
    
    LowCache["first_segment_cache_hit_ratio < 50%"]
    SlowTTFB["Slow TTFB<br/>(~800-1500ms)"]
    
    Reasons["Possible causes:<br/>- Context shifted<br/>- Slot evicted<br/>- Server restarted"]
    
    HighCache --> FastTTFB
    LowCache --> SlowTTFB
    LowCache --> Reasons
```

**Diagram: First Segment Cache Hit Ratio and TTFB Correlation**

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:111-119](), [pipecat_bots/llama_cpp_buffered_llm.py:670-673](), [pipecat_bots/llama_cpp_buffered_llm.py:541-552]()

---

## Comparison: Single-Slot vs Two-Slot Alternation

### Historical Context
Historical plans [docs/two-slot-llm-implementation.md:1-13]() proposed alternating between two slots to avoid `GGML_ASSERT` crashes caused by mid-stream cancellations. The current `LlamaCppBufferedLLMService` implementation solves this by removing mid-stream cancellations entirely [pipecat_bots/llama_cpp_buffered_llm.py:22-26]().

### Single-Slot Benefits

| Aspect | Two-Slot Alternation (Legacy) | Single-Slot Buffered (Current) |
|--------|---------------------|----------------------|
| Cache reuse | ~80-90% (misses missed chunks) | 100% (deterministic) [pipecat_bots/llama_cpp_buffered_llm.py:23]() |
| Memory | `--parallel 2` (2x VRAM) | `--parallel 1` (1x VRAM) [pipecat_bots/llama_cpp_buffered_llm.py:26]() |
| Race conditions | Frequent (GGML_ASSERT) | None [pipecat_bots/llama_cpp_buffered_llm.py:24]() |
| Code complexity | High (guards, alternation) | Low (linear flow) [pipecat_bots/llama_cpp_buffered_llm.py:25]() |

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:22-26](), [docs/two-slot-llm-implementation.md:116-126]()

---

## Implementation Details

### HTTP Client Configuration

The service uses specific HTTP client settings to avoid connection reuse issues after interruptions:

```python
self._client = httpx.AsyncClient(
    timeout=300.0,
    limits=httpx.Limits(max_keepalive_connections=0)
)
```
[pipecat_bots/llama_cpp_buffered_llm.py:263-266]()

Setting `max_keepalive_connections=0` prevents the client from reusing connections, ensuring that llama.cpp's streaming state remains consistent after an interrupted request.

### Payload Construction

Each generation request [pipecat_bots/llama_cpp_buffered_llm.py:617-626]() includes:

```python
payload = {
    "prompt": full_prompt,          # _prompt + _generated_text
    "n_predict": max_tokens,        # Dynamic segment size
    "id_slot": self._params.slot_id, # Fixed at 0
    "cache_prompt": True,           # Enable KV cache
    "temperature": 0.0,             # Greedy decoding
    "stream": True,                 # Server-Sent Events
}
```

The `cache_prompt: True` parameter instructs llama.cpp to update the slot's KV cache with this prompt's computed keys and values [pipecat_bots/llama_cpp_buffered_llm.py:621]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:263-266](), [pipecat_bots/llama_cpp_buffered_llm.py:617-626]()

---

