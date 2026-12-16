<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Buffered LLM with llama.cpp · fetched 2026-11-25 -->

# Buffered LLM with llama.cpp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/buffered-chunked-llm-implementation-plan.md](docs/buffered-chunked-llm-implementation-plan.md)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)

</details>



## Purpose and Scope

This page documents the `LlamaCppBufferedLLMService` implementation in [pipecat_bots/llama_cpp_buffered_llm.py](), which provides LLM inference optimized for single-GPU operation with minimal voice-to-voice latency. This service uses a buffered generation approach that extracts sentences at boundaries and achieves near-perfect KV cache reuse through single-slot operation.

The service is designed to eliminate mid-stream HTTP cancellations, which can cause instability in llama.cpp, by decoupling LLM generation boundaries from TTS emission boundaries [docs/buffered-chunked-llm-implementation-plan.md:3-5]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-31](), [docs/buffered-chunked-llm-implementation-plan.md:1-13]()

---

## Architecture Overview

The buffered LLM service operates as a Pipecat `AIService` that orchestrates three concurrent concerns: generation, buffering, and emission. Unlike streaming approaches that emit tokens immediately, this service accumulates output in a `SentenceBuffer` and emits complete sentences to TTS, waiting for completion signals before continuing generation [pipecat_bots/llama_cpp_buffered_llm.py:133-145]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "LlamaCppBufferedLLMService"
        ProcessFrame["process_frame()<br/>pipecat_bots/llama_cpp_buffered_llm.py:270"]
        Generator["_generate()<br/>pipecat_bots/llama_cpp_buffered_llm.py:600"]
        Buffer["SentenceBuffer<br/>sentence_buffer.py:1"]
        Emitter["_emit_and_wait()<br/>pipecat_bots/llama_cpp_buffered_llm.py:589"]
    end
    
    subgraph "External Systems"
        LlamaServer["llama-server<br/>:8000/completion<br/>--parallel 1"]
        TTS["TTS Service<br/>Downstream Pipeline"]
    end
    
    subgraph "Input Frames"
        ContextFrame["LLMContextFrame<br/>pipecat.frames.frames"]
        ContinueFrame["ChunkedLLMContinueGenerationFrame<br/>frames.py:1"]
        InterruptFrame["InterruptionFrame<br/>pipecat.frames.frames"]
    end
    
    subgraph "Output Frames"
        StartFrame["LLMFullResponseStartFrame"]
        TextFrame["LLMTextFrame<br/>Complete Sentences"]
        EndFrame["LLMFullResponseEndFrame"]
        MetricsFrame["LLMSlotMetricsFrame<br/>pipecat_bots/llama_cpp_buffered_llm.py:78"]
    end
    
    ContextFrame --> ProcessFrame
    ContinueFrame --> ProcessFrame
    InterruptFrame --> ProcessFrame
    
    ProcessFrame -->|"New Context"| Generator
    ProcessFrame -->|"Continue Signal"| Emitter
    
    Generator -->|"HTTP POST /completion"| LlamaServer
    LlamaServer -->|"SSE Stream"| Generator
    
    Generator -->|"collected_text"| Buffer
    Buffer -->|"extract_complete_sentences()"| Emitter
    Buffer -->|"extract_at_boundary()"| Emitter
    
    Emitter -->|"push_frame()"| TextFrame
    TextFrame --> TTS
    TTS -->|"Playback Complete"| ContinueFrame
    
    ProcessFrame --> StartFrame
    ProcessFrame --> EndFrame
    ProcessFrame --> MetricsFrame
```

**Key Design Principles:**

1. **Run to Completion:** Each generation request runs to `n_predict` limit or EOS without mid-stream cancellation [docs/buffered-chunked-llm-implementation-plan.md:42-43]().
2. **Sentence Boundaries:** Buffer accumulates tokens and extracts at sentence boundaries for natural TTS phrasing [pipecat_bots/llama_cpp_buffered_llm.py:5-6]().
3. **Single-Slot Operation:** Uses `slot_id=0` consistently for 100% KV cache reuse [pipecat_bots/llama_cpp_buffered_llm.py:164]().
4. **Synchronous Emission:** Waits for TTS completion signal before emitting next chunk [pipecat_bots/llama_cpp_buffered_llm.py:143]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:133-223](), [docs/buffered-chunked-llm-implementation-plan.md:14-35]()

---

## Configuration Parameters

The service is configured via the `InputParams` class, which separates first-segment settings (optimized for fast TTFB) from subsequent segments (optimized for quality and complete sentences) [pipecat_bots/llama_cpp_buffered_llm.py:147-169]().

### Configuration Mapping Diagram

```mermaid
graph LR
    subgraph "InputParams [pipecat_bots/llama_cpp_buffered_llm.py:147]"
        FirstSeg["first_segment_max_tokens=24<br/>first_segment_hard_max_tokens=24"]
        SubSeg["segment_max_tokens=32<br/>segment_hard_max_tokens=96"]
        LLMParams["temperature=0.0<br/>repeat_penalty=1.0"]
        SlotConfig["slot_id=0"]
        ContextConfig["max_context_tokens=16384"]
    end
    
    FirstSeg -->|"_process_context()"| GenerationLoop["Generation Loop"]
    SubSeg -->|"_process_context()"| GenerationLoop
    LLMParams -->|"_generate() payload"| LlamaServer["llama-server"]
    SlotConfig -->|"id_slot"| LlamaServer
    ContextConfig -->|"_trim_messages_to_fit_context()"| PromptFormatter["Prompt Formatter"]
```

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `first_segment_max_tokens` | 24 | Token limit for first generation (fast TTFB) [pipecat_bots/llama_cpp_buffered_llm.py:150]() |
| `first_segment_hard_max_tokens` | 24 | Hard limit for first segment (emit immediately) [pipecat_bots/llama_cpp_buffered_llm.py:151]() |
| `segment_max_tokens` | 32 | Token limit per generation for subsequent segments [pipecat_bots/llama_cpp_buffered_llm.py:154]() |
| `segment_hard_max_tokens` | 96 | Accumulation limit before forced boundary extraction [pipecat_bots/llama_cpp_buffered_llm.py:155]() |
| `temperature` | 0.0 | Greedy decoding (deterministic output) [pipecat_bots/llama_cpp_buffered_llm.py:160]() |
| `slot_id` | 0 | Single slot for KV cache persistence [pipecat_bots/llama_cpp_buffered_llm.py:164]() |

**Rationale for Equal First Segment Limits:**
Setting `first_segment_max_tokens == first_segment_hard_max_tokens = 24` ensures the first segment always emits after a single generation, minimizing TTFB. The small limit typically produces one complete sentence, starting TTS playback quickly while the LLM continues [pipecat_bots/llama_cpp_buffered_llm.py:141-143]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:147-169](), [docs/buffered-chunked-llm-implementation-plan.md:52-73]()

---

## Generation Loop and State Machine

The core generation logic in `_process_context()` implements a state machine that decides when to generate, emit, or terminate based on buffer state and EOS status [pipecat_bots/llama_cpp_buffered_llm.py:388-538]().

### State Transition Logic

```mermaid
stateDiagram-v2
    [*] --> ReceiveContext: LLMContextFrame
    
    ReceiveContext --> InitBuffer: Create SentenceBuffer
    InitBuffer --> FirstGeneration: max_tokens=24
    
    FirstGeneration --> CheckBuffer: new_text + hit_eos
    
    CheckBuffer --> EmitSentences: Has complete sentences?
    CheckBuffer --> CheckHardMax: No sentences
    
    CheckHardMax --> EmitBoundary: token_count >= hard_max?
    CheckHardMax --> CheckEOS: Under hard_max
    
    CheckEOS --> EmitRemainder: hit_eos=true
    CheckEOS --> ContinueGeneration: hit_eos=false
    
    EmitSentences --> WaitTTS: push LLMTextFrame
    EmitBoundary --> WaitTTS
    
    WaitTTS --> CheckEOSAfterEmit: ChunkedLLMContinueGenerationFrame
    
    CheckEOSAfterEmit --> EmitRemainder: hit_eos=true
    CheckEOSAfterEmit --> SubsequentGeneration: hit_eos=false
    
    SubsequentGeneration --> CheckBuffer: max_tokens=32
    
    ContinueGeneration --> SubsequentGeneration
    
    EmitRemainder --> Complete
    Complete --> [*]: LLMFullResponseEndFrame
```

**Decision Priority:**
1. **Complete Sentences Found:** `buffer.extract_complete_sentences()` returns text [pipecat_bots/llama_cpp_buffered_llm.py:466-470]().
2. **Hard Max Reached:** `buffer.token_count >= hard_max` triggers `buffer.extract_at_boundary()` [pipecat_bots/llama_cpp_buffered_llm.py:472-476]().
3. **EOS Reached:** `hit_eos` is true, remaining buffer content is emitted [pipecat_bots/llama_cpp_buffered_llm.py:478-482]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:456-527](), [docs/buffered-chunked-llm-implementation-plan.md:140-180]()

---

## TTS Synchronization with Continue Frames

The service implements a wait-for-completion pattern to prevent overwhelming TTS with faster-than-realtime generation [pipecat_bots/llama_cpp_buffered_llm.py:143]().

```mermaid
sequenceDiagram
    participant LLM as LlamaCppBufferedLLMService
    participant TTS as TTS Service
    
    LLM->>LLM: _emit_and_wait(text)
    LLM->>TTS: push_frame(LLMTextFrame)
    LLM->>LLM: self._continue_event.wait(timeout=30)
    activate LLM
    
    TTS->>TTS: Play audio
    TTS->>LLM: ChunkedLLMContinueGenerationFrame
    
    LLM->>LLM: self._continue_event.set()
    deactivate LLM
    LLM->>LLM: Resume generation loop
```

The `_emit_and_wait()` method [pipecat_bots/llama_cpp_buffered_llm.py:589-599]() performs:
1. **Emit:** Pushes `LLMTextFrame` and `LLMFullResponseEndFrame` (internal for this chunk).
2. **Reset Buffer:** Calls `buffer.reset_token_count()` [pipecat_bots/llama_cpp_buffered_llm.py:596]().
3. **Wait:** Blocks on `asyncio.Event` with a 30-second timeout [pipecat_bots/llama_cpp_buffered_llm.py:598]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:294-297](), [pipecat_bots/llama_cpp_buffered_llm.py:589-599]()

---

## Metrics and Monitoring

The service tracks comprehensive metrics to enable performance analysis and cache hit ratio monitoring [pipecat_bots/llama_cpp_buffered_llm.py:78-131]().

| Metric Field | Source | Description |
|--------------|--------|-------------|
| `tokens_cached` | `timings["cache_n"]` | Tokens reused from KV cache [pipecat_bots/llama_cpp_buffered_llm.py:683]() |
| `tokens_evaluated` | `timings["prompt_n"]` | Tokens evaluated (cache miss) [pipecat_bots/llama_cpp_buffered_llm.py:684]() |
| `tokens_predicted` | `tokens_predicted` | New tokens generated in request [pipecat_bots/llama_cpp_buffered_llm.py:685]() |
| `cache_hit_ratio` | Calculated | `cached / (cached + evaluated)` [pipecat_bots/llama_cpp_buffered_llm.py:106-109]() |

**First Segment Tracking:**
The service specifically tracks `first_segment_tokens_cached` and `first_segment_tokens_evaluated` to analyze TTFB impact. A high ratio (>90%) indicates the system prompt and conversation history were successfully retrieved from cache [pipecat_bots/llama_cpp_buffered_llm.py:112-119]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:78-131](), [pipecat_bots/llama_cpp_buffered_llm.py:540-578](), [docs/buffered-chunked-llm-implementation-plan.md:104-134]()

---

## Interruption Handling

Interruption is handled by incrementing a `_generation_id` and clearing the buffer [pipecat_bots/llama_cpp_buffered_llm.py:313-328]().

1. **State Reset:** `_handle_interruption()` sets `self._cancelled = True` and `self._generating = False` [pipecat_bots/llama_cpp_buffered_llm.py:315-317]().
2. **Buffer Clear:** `self._buffer.clear()` discards any pending text [pipecat_bots/llama_cpp_buffered_llm.py:318]().
3. **Staleness Check:** In-flight HTTP requests check if the `generation_id` has changed since the request started [pipecat_bots/llama_cpp_buffered_llm.py:638-639]().
4. **Graceful Exit:** If a new context arrives while the old one is still exiting, it waits up to 500ms for the previous generation task to complete [pipecat_bots/llama_cpp_buffered_llm.py:401-412]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:313-328](), [pipecat_bots/llama_cpp_buffered_llm.py:401-412](), [pipecat_bots/llama_cpp_buffered_llm.py:638-639]()

---

## Server Configuration Requirements

The buffered LLM service requires `llama-server` to be configured in single-slot mode [docs/buffered-chunked-llm-implementation-plan.md:75-99]().

```bash
llama-server \
    -m /models/nemotron-3-nano-30b-instruct-q8_0.gguf \
    --host 0.0.0.0 \
    --port 8000 \
    --parallel 1 \
    --ctx-size 16384 \
    --flash-attn on \
    --n-gpu-layers 99
```

**GPU Memory Savings:** Using `--parallel 1` instead of `--parallel 2` saves approximately 50% of KV cache memory, which is roughly 1-2GB for a 16K context with Q8 quantization [docs/buffered-chunked-llm-implementation-plan.md:101-102]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:228-259](), [docs/buffered-chunked-llm-implementation-plan.md:75-102]()

---

