<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeVoice · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/web/index.html](demo/web/index.html)
- [docs/vibevoice-asr-streaming.md](docs/vibevoice-asr-streaming.md)
- [docs/vibevoice-vllm-asr-streaming.md](docs/vibevoice-vllm-asr-streaming.md)
- [vibevoice/modular/modeling_vibevoice_asr.py](vibevoice/modular/modeling_vibevoice_asr.py)
- [vibevoice/modular/modular_vibevoice_text_tokenizer.py](vibevoice/modular/modular_vibevoice_text_tokenizer.py)
- [vibevoice/processor/vibevoice_asr_processor.py](vibevoice/processor/vibevoice_asr_processor.py)
- [vllm_plugin/model.py](vllm_plugin/model.py)
- [vllm_plugin/scripts/start_streaming_server.py](vllm_plugin/scripts/start_streaming_server.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used across the VibeVoice project. It covers the shared architectural foundation and the specific implementations for the ASR, TTS, and Realtime model variants, including the new streaming capabilities.

## Core Domain Concepts

### Continuous Speech Tokenizers
VibeVoice utilizes continuous speech tokenizers rather than discrete ones. These operate at an ultra-low frame rate of **7.5 Hz** [README.md:55-58]().
*   **Acoustic Tokenizer**: Captures high-fidelity acoustic details. Defined in `VibeVoiceAcousticTokenizerModel` [vllm_plugin/model.py:124-124]().
*   **Semantic Tokenizer**: Captures linguistic and semantic content. Defined in `VibeVoiceSemanticTokenizerModel` [vllm_plugin/model.py:125-125]().

### Next-Token Diffusion
A framework that leverages a Large Language Model (LLM) to understand context and a diffusion head to generate acoustic details [README.md:55-58](). In VibeVoice-Realtime, this uses specialized schedulers for efficient inference [vibevoice/modular/modeling_vibevoice_streaming_inference.py:18-18]().

### SpeechConnector
A projection layer that maps speech features from the tokenizer space to the hidden dimension of the language model backbone [vllm_plugin/model.py:135-140]().
*   **Implementation**: Consists of a linear layer (`fc1`), followed by `LlamaRMSNorm`, and a second linear layer (`fc2`) [vllm_plugin/model.py:141-150]().

### Rich Transcription
A specific ASR output format that combines three elements: **Who** (Speaker Diarization), **When** (Timestamps), and **What** (Content) [README.md:35-36]().

---

## Codebase Terminology

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **Composition Config** | A configuration pattern where a main config (e.g., `VibeVoiceConfig`) contains instances of sub-configs for tokenizers and heads. | [vibevoice/modular/configuration_vibevoice.py:129-132]() |
| **Customized Hotwords** | User-provided terms (names, technical jargon) used to bias the ASR process for higher accuracy. | [docs/vibevoice-asr-streaming.md:49-50]() |
| **Streaming Cache** | A specialized cache for audio tokenization to support long-form processing without re-encoding previous chunks. | [vllm_plugin/model.py:126-126]() |
| **ChunkGeometry** | Defines the `chunk_len` and `lookahead_len` for streaming ASR, determining how many audio frames are processed in one step. | [vllm_plugin/scripts/start_streaming_server.py:36-36]() |
| **Prefix-Cached Sessions** | A vLLM-based optimization where each chunk reuses the KV cache of previous chunks in a session to keep computational costs flat. | [docs/vibevoice-vllm-asr-streaming.md:12-12]() |
| **text_chunk_end** | A special token (`<|text_chunk_end|>`) used in streaming ASR to signal the end of a transcription segment for a specific audio chunk. | [vllm_plugin/scripts/start_streaming_server.py:63-63]() |

---

## Architectural Diagrams

### Natural Language to Code Entity Mapping: ASR Path
This diagram bridges the conceptual "Speech-to-Text" flow with the specific classes and files implementing the ASR pipeline.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Audio Input (WAV/MP3)"]
        B["Rich Transcription Output"]
    end

    subgraph "Code Entity Space"
        C["load_audio_use_ffmpeg"]
        D["VibeVoiceASRProcessor"]
        E["VibeVoiceASRForConditionalGeneration"]
        F["VibeVoiceTextTokenizer"]
    end

    A -->|"FFmpeg Decoding"| C
    C -->|"Preprocessing"| D
    D -->|"Forward Pass"| E
    E -->|"Decoding Tokens"| F
    F --> B

    style C stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [vllm_plugin/model.py:23-46](), [vibevoice/processor/vibevoice_asr_processor.py:45-60](), [vibevoice/modular/modeling_vibevoice_asr.py:154-158](), [vibevoice/modular/modular_vibevoice_text_tokenizer.py:12-14]()

### Natural Language to Code Entity Mapping: Streaming ASR Pipeline
This diagram maps the streaming concepts to the specific implementation components used in the FastAPI demo and vLLM plugin.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Audio["Live Audio Stream"]
        Transcript["Real-time Transcript"]
    end

    subgraph "Code Entity Space"
        WS["/v1/stream (WebSocket)"]
        CG["ChunkGeometry"]
        VSP["VibeVoiceASRProcessor"]
        TCE["text_chunk_end token"]
    end

    Audio --> WS
    WS --> CG
    CG --> VSP
    VSP --> TCE
    TCE --> Transcript
```
**Sources:** [docs/vibevoice-vllm-asr-streaming.md:11-13](), [vllm_plugin/scripts/start_streaming_server.py:80-84](), [vibevoice/processor/vibevoice_asr_processor.py:153-158]()

---

## Model Variants Comparison

| Variant | Backbone | Parameters | Purpose | Tokenizers Used |
| :--- | :--- | :--- | :--- | :--- |
| **VibeVoice-ASR-7B** | Qwen2.5-7B | 7B | Long-form (60m) ASR + Diarization | Acoustic & Semantic |
| **VibeVoice-ASR-Streaming** | Qwen2.5-7B | 7B | Real-time Streaming Transcription | Acoustic & Semantic |
| **VibeVoice-TTS-1.5B** | Qwen2.5-1.5B | 1.5B | Long-form Multi-speaker Synthesis | Acoustic & Semantic |
| **VibeVoice-Realtime-0.5B**| Qwen2.5-0.5B | 0.5B | Low-latency (~200ms) Streaming TTS | Acoustic Only |

**Sources:** [README.md:65-71](), [docs/vibevoice-asr-streaming.md:3-6](), [vibevoice/processor/vibevoice_asr_processor.py:160-162]()

---

## Infrastructure and Utilities

### FFmpeg Integration
VibeVoice strictly uses FFmpeg for audio decoding to ensure consistency across formats [vllm_plugin/model.py:19-20]().
*   **VIBEVOICE_FFMPEG_MAX_CONCURRENCY**: An environment variable used to limit concurrent FFmpeg processes to prevent CPU exhaustion [docs/vibevoice-vllm-asr-streaming.md:32-32]().
*   **Implementation**: `load_audio_bytes_use_ffmpeg` handles stdin-pipe decoding for memory efficiency [vllm_plugin/model.py:26-35]().

### vLLM Plugin Registration
The project integrates with vLLM via a native multimodal registry integration for speech-to-text inference [vllm_plugin/model.py:2-5]().
*   **Server Entry Point**: `start_streaming_server.py` launches the `vllm_plugin.asr_streaming_server` which adds WebSocket support for live audio [vllm_plugin/scripts/start_streaming_server.py:13-17]().

### Configuration Hierarchy
The configuration uses a composition pattern where `VibeVoiceASRConfig` (or similar) acts as a container for component configs [vibevoice/modular/modeling_vibevoice_asr.py:32-33]().
*   **Pre-processor Config**: `preprocessor_config.json` stores critical parameters like `speech_tok_compress_ratio` and `target_sample_rate` [vibevoice/processor/vibevoice_asr_processor.py:128-150]().
*   **Tokenizer Management**: `_ships_tokenizer` checks if a checkpoint carries its own `tokenizer_config.json` to avoid vocabulary mismatches with base LLMs [vibevoice/processor/vibevoice_asr_processor.py:30-42]().

**Sources:** [vllm_plugin/model.py:2-46](), [vibevoice/processor/vibevoice_asr_processor.py:1-170](), [vllm_plugin/scripts/start_streaming_server.py:1-40]()