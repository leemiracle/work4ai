<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Sentence Aggregation · fetched 2026-11-25 -->

# Sentence Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.bot](Dockerfile.bot)
- [pipecat_bots/sentence_aggregator.py](pipecat_bots/sentence_aggregator.py)
- [pipecat_bots/sentence_buffer.py](pipecat_bots/sentence_buffer.py)

</details>



This document explains the sentence aggregation mechanism used in the bot pipeline to extract complete sentences from LLM output for delivery to TTS services. It covers the distinction between `SentenceBuffer` (used with buffered llama.cpp) and `SentenceAggregator` (used with vLLM), and details the custom `SentenceAggregator` implementation that fixes a critical buffering issue.

For information about the broader pipeline architecture, see [Bot Architecture Overview](). For details on specific bot implementations using these components, see [bot_interleaved_streaming]() and [bot_vllm]().

## Purpose and Role in the Pipeline

Sentence aggregation processors sit between the LLM service and TTS service in the bot pipeline. Their purpose is to accumulate text output from the LLM and emit complete sentences at appropriate boundaries, ensuring that TTS receives properly punctuated text segments that can be synthesized as natural-sounding speech units.

The choice between `SentenceBuffer` and `SentenceAggregator` depends on the LLM service architecture:

| Component | LLM Service | Streaming Pattern | Primary Use Case |
|-----------|-------------|-------------------|------------------|
| `SentenceBuffer` | `LlamaCppBufferedLLMService` | Sentence-boundary chunking | Single-GPU local deployment with buffered output |
| `SentenceAggregator` | `OpenAILLMService` (vLLM) | Token-by-token streaming | Multi-GPU cloud deployment with full response generation |

**Sources:** [pipecat_bots/sentence_aggregator.py:1-7](), [pipecat_bots/sentence_buffer.py:1-5]()

## Architecture Comparison

```mermaid
graph TB
    subgraph "Buffered_LLM_Path_(bot_interleaved_streaming)"
        LLM1["LlamaCppBufferedLLMService"]
        SB["SentenceBuffer"]
        LLM1 -->|"Pre-segmented chunks<br/>24/32 tokens at boundaries"| SB
        SB -->|"TextFrame per sentence"| TTS1["MagpieWebSocketTTSService<br/>(adaptive mode)"]
    end
    
    subgraph "vLLM_Path_(bot_vllm)"
        LLM2["OpenAILLMService<br/>(vLLM backend)"]
        SA["SentenceAggregator<br/>(Custom implementation)"]
        LLM2 -->|"Token-by-token stream<br/>Full response"| SA
        SA -->|"TextFrame per sentence<br/>LLMFullResponseEndFrame"| TTS2["MagpieWebSocketTTSService<br/>(batch mode)"]
    end
    
    subgraph "Key_Difference"
        Note1["SentenceBuffer: Internal logic for<br/>LlamaCppBufferedLLMService"]
        Note2["SentenceAggregator: Pipeline processor<br/>for token-by-token streams"]
    end
```

**Diagram:** Sentence aggregation paths in different bot architectures

**Sources:** [pipecat_bots/sentence_aggregator.py:19-25](), [pipecat_bots/sentence_buffer.py:11-28]()

## SentenceBuffer (Buffered LLM)

The `SentenceBuffer` class is a specialized utility used by `LlamaCppBufferedLLMService` to manage text accumulation and sentence-boundary extraction. Unlike the `SentenceAggregator` which is a Pipecat `FrameProcessor`, `SentenceBuffer` is a helper class that tracks both accumulated text and token counts to determine when to force extraction.

### Key Behaviors
- **extract_complete_sentences()**: Uses a regex pattern `[.!?]["\'\)]*\s` to find the last sentence boundary, returning complete sentences while keeping the incomplete tail in the buffer. [pipecat_bots/sentence_buffer.py:62-98]()
- **extract_at_boundary()**: A fallback mechanism used when the buffer exceeds token limits. It attempts to break at the best possible point in order of priority: sentence boundary, clause boundary (`, `, `; `, or `\n`), or word boundary (space). [pipecat_bots/sentence_buffer.py:100-159]()
- **Token Tracking**: Resets `token_count` to zero on every emit to simplify tracking across generation segments. [pipecat_bots/sentence_buffer.py:50-56]()

This approach enables interleaved streaming where TTS can begin synthesizing the first sentence while the LLM continues generating subsequent sentences, minimizing voice-to-voice latency.

**Sources:** [pipecat_bots/sentence_buffer.py:11-160]()

## Custom SentenceAggregator Implementation

The custom `SentenceAggregator` in `pipecat_bots/sentence_aggregator.py` addresses a critical bug in Pipecat's built-in aggregator where text without trailing punctuation would remain buffered when `LLMFullResponseEndFrame` arrived, causing the final sentence to never be sent to TTS.

### Class Structure

```mermaid
graph TB
    subgraph "SentenceAggregator_Class"
        Init["__init__()<br/>Initializes empty _aggregation buffer"]
        Process["process_frame(frame, direction)<br/>Main frame processing logic"]
        Buffer["self._aggregation: str<br/>Accumulates text fragments"]
    end
    
    subgraph "Frame_Type_Handling"
        Text["TextFrame<br/>Accumulate text<br/>Flush on sentence boundary"]
        Interim["InterimTranscriptionFrame<br/>Ignore (from STT)"]
        End["LLMFullResponseEndFrame<br/>Flush buffer and pass through"]
        Session["EndFrame<br/>Flush buffer and pass through"]
    end
    
    Process --> Text
    Process --> Interim
    Process --> End
    Process --> Session
    
    Text --> Buffer
    End --> Buffer
```

**Diagram:** SentenceAggregator class structure and frame routing

**Sources:** [pipecat_bots/sentence_aggregator.py:19-56]()

### Text Accumulation Logic

The aggregator maintains an internal `_aggregation` string buffer that accumulates text from `TextFrame` instances:

```python
if isinstance(frame, TextFrame):
    self._aggregation += frame.text
    if match_endofsentence(self._aggregation):
        await self.push_frame(TextFrame(self._aggregation))
        self._aggregation = ""
```

Each incoming `TextFrame` appends its text to the buffer. The `match_endofsentence()` function (from Pipecat utilities) checks for sentence-ending punctuation patterns. When a sentence boundary is detected, the accumulated text is emitted as a new `TextFrame` and the buffer is cleared. [pipecat_bots/sentence_aggregator.py:38-42]()

### LLM Response End Handling (Bug Fix)

The critical fix addresses the case where an LLM response ends without trailing punctuation:

```python
elif isinstance(frame, LLMFullResponseEndFrame):
    # Flush any remaining text when LLM response ends
    if self._aggregation:
        await self.push_frame(TextFrame(self._aggregation))
        self._aggregation = ""
    await self.push_frame(frame, direction)
```

When `LLMFullResponseEndFrame` arrives, the aggregator checks if any text remains in the buffer. If present, it immediately flushes the buffer as a `TextFrame`, ensuring the final text fragment is sent to TTS even without punctuation. The frame is then passed downstream to signal response completion. [pipecat_bots/sentence_aggregator.py:43-48]()

**Sources:** [pipecat_bots/sentence_aggregator.py:1-7](), [pipecat_bots/sentence_aggregator.py:43-48]()

## Frame Flow Sequence

```mermaid
sequenceDiagram
    participant LLM as "OpenAILLMService"
    participant SA as "SentenceAggregator"
    participant TTS as "MagpieWebSocketTTSService"
    
    Note over LLM,TTS: LLM begins streaming response
    
    LLM->>SA: TextFrame("Hello")
    SA->>SA: _aggregation = "Hello"
    Note over SA: No sentence boundary
    
    LLM->>SA: TextFrame(" there.")
    SA->>SA: _aggregation = "Hello there."
    SA->>SA: match_endofsentence() = True
    SA->>TTS: TextFrame("Hello there.")
    SA->>SA: _aggregation = ""
    
    LLM->>SA: TextFrame(" How can")
    SA->>SA: _aggregation = " How can"
    
    LLM->>SA: TextFrame(" I help?")
    SA->>SA: _aggregation = " How can I help?"
    SA->>SA: match_endofsentence() = True
    SA->>TTS: TextFrame(" How can I help?")
    SA->>SA: _aggregation = ""
    
    LLM->>SA: TextFrame(" Let me")
    SA->>SA: _aggregation = " Let me"
    
    Note over LLM: Response ends without punctuation
    LLM->>SA: LLMFullResponseEndFrame
    SA->>SA: Buffer contains " Let me"
    SA->>TTS: TextFrame(" Let me")
    Note over SA: CRITICAL: Flush before end frame
    SA->>SA: _aggregation = ""
    SA->>TTS: LLMFullResponseEndFrame
```

**Diagram:** Complete frame processing sequence showing bug fix in action

**Sources:** [pipecat_bots/sentence_aggregator.py:31-56]()

## Comparison Table

| Aspect | SentenceBuffer | SentenceAggregator |
|--------|----------------|-------------------|
| **Class Type** | Utility Class | Pipecat `FrameProcessor` |
| **LLM Service** | `LlamaCppBufferedLLMService` | `OpenAILLMService` (vLLM) |
| **Input Pattern** | Pre-segmented at boundaries | Token-by-token stream |
| **Boundary Logic** | Regex + Word/Clause fallback | `match_endofsentence()` |
| **Buffer Flushing** | Manual via LLM Service | Automatic on `LLMFullResponseEndFrame` |
| **TTS Mode** | Adaptive (streaming + batch) | Batch only |
| **Implementation** | `pipecat_bots/sentence_buffer.py` | `pipecat_bots/sentence_aggregator.py` |

**Sources:** [pipecat_bots/sentence_aggregator.py:1-56](), [pipecat_bots/sentence_buffer.py:1-160]()

## Key Design Decisions

### Why Custom Aggregator?

The custom `SentenceAggregator` was necessary because Pipecat's built-in version had a critical bug where text without trailing punctuation at the end of an LLM response would remain buffered indefinitely. This manifested as truncated bot responses where the final sentence or phrase would never be spoken. The fix adds explicit handling for `LLMFullResponseEndFrame` and `EndFrame`. [pipecat_bots/sentence_aggregator.py:4-6](), [pipecat_bots/sentence_aggregator.py:43-53]()

### SentenceBuffer Fallbacks

The `SentenceBuffer` is designed to be more robust for local inference where token generation might be slower. By including `extract_at_boundary()`, it ensures that even if the LLM fails to produce a full sentence, text is still emitted to TTS at clause or word boundaries to prevent long silences. [pipecat_bots/sentence_buffer.py:100-114]()

**Sources:** [pipecat_bots/sentence_aggregator.py:1-56](), [pipecat_bots/sentence_buffer.py:1-160]()

---

