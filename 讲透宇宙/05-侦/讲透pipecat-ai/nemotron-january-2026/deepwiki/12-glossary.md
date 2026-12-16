<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 12 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.unified](Dockerfile.unified)
- [README.md](README.md)
- [patches/apply-vllm-pr31607.py](patches/apply-vllm-pr31607.py)
- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)
- [vllm_plugins/nano_v3_reasoning_parser.py](vllm_plugins/nano_v3_reasoning_parser.py)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the Nemotron Voice Agent codebase. It serves as a reference for engineers to understand the underlying implementation of the streaming pipeline.

## Core Architectural Concepts

### Unified Container
A single Docker image (`Dockerfile.unified`) that encapsulates the entire ASR, LLM, and TTS stack. It is specifically compiled from source to support **CUDA 13.1** and **NVIDIA Blackwell** (sm_120/sm_121) architectures [Dockerfile.unified:1-24](). It includes custom builds of PyTorch, NeMo, vLLM, and llama.cpp to ensure compatibility with the latest hardware [Dockerfile.unified:153-163]().

### Pipecat Pipeline
The orchestration framework used to connect asynchronous services. Data flows through the pipeline in the form of `Frames` (e.g., `TTSAudioRawFrame`, `LLMTextFrame`) [pipecat_bots/magpie_websocket_tts.py:28-39]().

---

## ASR (Automatic Speech Recognition)

### True Incremental Streaming
The ASR service does not wait for silence to process audio. It uses a sliding window approach where audio is processed in small chunks (typically 160ms) [src/nemotron_speech/server.py:1-4]().

### Soft vs. Hard Reset
*   **Soft Reset:** Triggered when the VAD detects a brief pause or when the system needs to clear the decoder state without losing audio continuity. It preserves an `overlap_buffer` (approx. 90ms) to provide left-context for the next chunk [src/nemotron_speech/server.py:67-71]().
*   **Hard Reset:** Triggered at the end of an utterance. It involves appending silence padding (approx. 320ms) to the audio buffer to allow the model's lookahead (right-context) to finalize the last few phonemes [src/nemotron_speech/server.py:170-175]().

### Right Context
The number of future frames the ASR model "looks at" to improve accuracy. In this system, `right_context=1` is recommended for a balance of ~160ms latency and high accuracy [src/nemotron_speech/server.py:29-35]().

**Sources:** [src/nemotron_speech/server.py:29-188](), [README.md:6-13]()

---

## LLM (Large Language Model)

### Single-Slot Operation
A strategy used in the `LlamaCppBufferedLLMService` where only one KV cache slot is maintained. This ensures **100% KV cache reuse** because the system prompt and conversation history never need to be recomputed or alternated between slots, which also prevents race conditions during cancellations [pipecat_bots/llama_cpp_buffered_llm.py:22-26]().

### Sentence Buffer
A utility (`SentenceBuffer`) used by the LLM service to accumulate token streams and emit text only when a complete sentence boundary is detected (e.g., `.`, `!`, `?`). This prevents the TTS from attempting to synthesize incomplete, nonsensical fragments [pipecat_bots/llama_cpp_buffered_llm.py:133-145]().

### Thinking Mode (Reasoning)
Specific to Nemotron-3-Nano, this refers to the model's ability to emit `<think>` tags. The `NanoV3ReasoningParser` handles the extraction of this content, allowing the system to either display or suppress internal reasoning based on the `enable_thinking` flag [vllm_plugins/nano_v3_reasoning_parser.py:6-15]().

**Sources:** [pipecat_bots/llama_cpp_buffered_llm.py:1-26](), [vllm_plugins/nano_v3_reasoning_parser.py:1-15]()

---

## TTS (Text-to-Speech)

### Adaptive Streaming Modes
The Magpie TTS service switches behavior dynamically to optimize for latency:
*   **Streaming Mode:** Used for the *first* segment of a response to achieve ultra-fast Time-to-First-Byte (TTFB) (~370ms) [pipecat_bots/magpie_websocket_tts.py:157-159]().
*   **Batch Mode:** Used for subsequent segments to provide higher audio quality once the initial response has started [pipecat_bots/magpie_websocket_tts.py:159-160]().

### Overlap-Add (OLA)
A digital signal processing technique used to join audio chunks. Since the Magpie vocoder (HiFi-GAN) can produce artifacts at the very beginning or end of a generated segment, the system overlaps the edges of consecutive chunks and cross-fades them to ensure smooth, click-free speech.

**Sources:** [pipecat_bots/magpie_websocket_tts.py:147-168](), [README.md:191-193]()

---

## Mapping: Natural Language to Code Space

The following diagrams map conceptual system components to their specific implementations in the codebase.

### Service Orchestration Map
This diagram shows how conceptual roles (ASR, LLM, TTS) map to the specific Python classes and server implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Listen to User'"]
        B["'Think and Respond'"]
        C["'Speak to User'"]
    end

    subgraph "Code Entity Space"
        A --> ASR_S["ASRServer (src/nemotron_speech/server.py)"]
        B --> LLM_S["LlamaCppBufferedLLMService (pipecat_bots/llama_cpp_buffered_llm.py)"]
        B --> VLLM_S["vLLM (src/nemotron_speech/modal/vllm_modal.py)"]
        C --> TTS_S["MagpieWebSocketTTSService (pipecat_bots/magpie_websocket_tts.py)"]
    end

    ASR_S -.->|"WS Protocol"| LLM_S
    LLM_S -.->|"WS Protocol"| TTS_S
```
**Sources:** [src/nemotron_speech/server.py:73-82](), [pipecat_bots/llama_cpp_buffered_llm.py:133-145](), [pipecat_bots/magpie_websocket_tts.py:147-156]()

### Data Flow & Frame Logic
This diagram associates logical data transitions with the Pipecat `Frame` objects used in the code.

```mermaid
graph LR
    subgraph "Audio Input"
        Input["User Audio"]
    end

    subgraph "Processing Pipeline"
        VAD["SileroVADAnalyzer"]
        ASR["ASRServer"]
        LLM["LlamaCppBufferedLLMService"]
        TTS["MagpieWebSocketTTSService"]
    end

    Input -->|"Binary PCM"| VAD
    VAD -->|"VADStateFrame"| ASR
    ASR -->|"LLMTextFrame"| LLM
    LLM -->|"ChunkedLLMContinueGenerationFrame"| TTS
    TTS -->|"TTSAudioRawFrame"| Output["Speaker/WebRTC"]
```
**Sources:** [pipecat_bots/magpie_websocket_tts.py:28-39](), [pipecat_bots/llama_cpp_buffered_llm.py:42-54](), [src/nemotron_speech/server.py:1-15]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context in Codebase |
| :--- | :--- | :--- |
| **TTFB** | Time to First Byte | Measured in `V2VMetricsProcessor` to track TTS latency [pipecat_bots/magpie_websocket_tts.py:158](). |
| **V2V** | Voice-to-Voice | The total latency from user finishing speech to bot starting speech [README.md:191](). |
| **GGUF** | GPT-Generated Unified Format | The file format used by `llama.cpp` for quantized models [Dockerfile.unified:13](). |
| **KV Cache** | Key-Value Cache | Stored attention states in the LLM to speed up inference [pipecat_bots/llama_cpp_buffered_llm.py:6](). |
| **VAD** | Voice Activity Detection | Logic used to determine when a user starts/stops speaking [README.md:192](). |
| **OLA** | Overlap-Add | Technique for seamless audio segment stitching. |

**Sources:** [README.md:1-20](), [pipecat_bots/llama_cpp_buffered_llm.py:1-10](), [pipecat_bots/magpie_websocket_tts.py:147-160]()