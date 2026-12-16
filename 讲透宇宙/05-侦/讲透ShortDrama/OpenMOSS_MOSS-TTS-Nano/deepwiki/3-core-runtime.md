<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 3 Core Runtime · fetched 2026-11-12 -->

# Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The Core Runtime layer of MOSS-TTS-Nano provides the orchestration logic necessary to transform high-level synthesis requests into audio waveforms. It manages the lifecycle of the underlying Transformer models, abstracts hardware-specific configurations (CPU/GPU/DType), and implements the high-level synthesis modes like voice cloning and streaming.

At the heart of this layer is the `NanoTTSService` class, which serves as the primary entry point for both the CLI and the Web API.

## Runtime Architecture

The runtime bridges the gap between raw model weights and usable TTS features. It handles lazy loading to conserve memory, thread-safety for concurrent requests, and hardware optimization to ensure real-time performance.

### System-to-Code Mapping

The following diagram illustrates how high-level runtime concepts map to specific classes and methods within the codebase.

**Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Orchestrator"]
        B["Hardware Backend"]
        C["Synthesis Modes"]
        D["Audio Output"]
    end

    subgraph "Code Entity Space"
        A1["class NanoTTSService"]
        B1["resolve_device()"]
        B2["resolve_dtype()"]
        C1["NanoTTSService.synthesize()"]
        C2["NanoTTSService.synthesize_stream()"]
        D1["waveform_to_numpy()"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1

    A1 --> C1
    A1 --> C2
    C1 --> D1
```
Sources: [moss_tts_nano_runtime.py:130-141](), [moss_tts_nano_runtime.py:68-85](), [moss_tts_nano_runtime.py:88-99]()

## Component Overview

### NanoTTSService
The `NanoTTSService` class [moss_tts_nano_runtime.py:130-141]() manages the `AutoModelForCausalLM` and the Audio Tokenizer. It implements a thread-safe `_lock` [moss_tts_nano_runtime.py:154]() to prevent race conditions during model initialization or inference. It also maintains `VoicePreset` objects [moss_tts_nano_runtime.py:49-54]() which define the reference audio used for zero-shot cloning. It provides a `warmup()` method [app.py:218]() to pre-load weights and initialize CUDA kernels.

For details, see [NanoTTSService](#3.1).

### Inference Modes
The runtime supports two primary modes of operation via the `synthesize()` method:
1.  **Voice Clone**: Uses a short reference audio clip to mimic a speaker's voice for new text [infer.py:71]().
2.  **Continuation**: Extends an existing audio-text pair, maintaining the prosody and environment of the prompt [infer.py:70]().

The runtime handles complex logic such as "Chunked Voice Cloning" [infer.py:103-104]() to process long input texts by breaking them into manageable segments based on a token budget.

For details, see [Inference Modes: Voice Clone & Continuation](#3.2).

### Streaming Inference
For real-time applications, `synthesize_stream()` [app.py:26]() provides an iterator that yields audio chunks as they are generated. This implementation includes a "ramp-up" logic that yields smaller initial chunks (e.g., 4 or 6 frames) to reduce First-Byte Latency (FBL) before transitioning to larger chunks for efficiency. It also tracks `lead_seconds` to prevent browser playback underruns.

For details, see [Streaming Inference](#3.3).

### Hardware & Attention Backends
The runtime automatically detects the best available hardware. It resolves the `torch.device` [moss_tts_nano_runtime.py:68-71]() and `torch.dtype` [moss_tts_nano_runtime.py:74-85](), favoring `bfloat16` on supported NVIDIA GPUs [moss_tts_nano_runtime.py:82-83](). It also manages three attention implementations:
*   `flash_attention_2`: High-performance kernels for supported GPUs [moss_tts_nano_runtime.py:178]().
*   `sdpa`: Scaled Dot Product Attention (PyTorch native) [moss_tts_nano_runtime.py:187]().
*   `eager`: Standard implementation for maximum compatibility [moss_tts_nano_runtime.py:174]().

For details, see [Hardware & Attention Backends](#3.4).

## Data Flow

The following diagram demonstrates the data flow from a synthesis request through the runtime components to the final waveform.

**Synthesis Data Flow**
```mermaid
sequenceDiagram
    participant API as "Web API / CLI"
    participant Svc as "NanoTTSService"
    participant Model as "LLM (Transformers)"
    participant Tk as "Audio Tokenizer"

    API->>Svc: synthesize(text, voice_preset)
    Svc->>Svc: get_model()
    Svc->>Model: generate(input_ids, ...)
    Model-->>Svc: audio_tokens
    Svc->>Tk: decode(audio_tokens)
    Tk-->>Svc: raw_waveform
    Svc->>Svc: waveform_to_numpy()
    Svc-->>API: float32_ndarray
```
Sources: [moss_tts_nano_runtime.py:216](), [infer.py:9-15](), [moss_tts_nano_runtime.py:88-99]()

## Related Pages
- [NanoTTSService](#3.1)
- [Inference Modes: Voice Clone & Continuation](#3.2)
- [Streaming Inference](#3.3)
- [Hardware & Attention Backends](#3.4)

---

