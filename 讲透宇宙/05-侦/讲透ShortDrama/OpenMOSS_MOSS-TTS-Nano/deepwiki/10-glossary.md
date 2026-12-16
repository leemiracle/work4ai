<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- app.py
- infer.py
- moss_tts_nano/cli.py
- moss_tts_nano_runtime.py
- onnx/export_hf_to_tts_onnx.py
- onnx/export_moss_tts_browser_onnx.py
- ort_cpu_runtime.py
- text_normalization_pipeline.py
- tts_robust_normalizer_single_script.py

</details>



This page defines the core technical terms, domain-specific concepts, and architectural components of the MOSS-TTS-Nano codebase. It serves as a reference for onboarding engineers to understand how the 0.1B parameter model and its surrounding infrastructure are implemented.

## 1. Domain Concepts & Terminology

### 1.1. Audio Tokenizer (Cat Architecture)
MOSS-TTS-Nano uses a specialized audio tokenizer that converts continuous waveforms into discrete tokens. The "Cat" architecture refers to the underlying model structure used in `MOSS-Audio-Tokenizer-Nano` [moss_tts_nano_runtime.py:24-24](). It utilizes Residual Vector Quantization (RVQ) to compress audio into multiple layers of codebooks.

### 1.2. Residual Vector Quantization (RVQ)
A quantization technique where audio is represented by multiple layers of tokens. Each successive layer quantizes the residual error of the previous layers.
*   **Code Reference:** The `nq` (number of quantizers) parameter in the CLI and inference scripts controls how many RVQ layers are used for encoding and decoding [infer.py:92-96]().
*   **Implementation:** The tokenizer is loaded via `AutoModel.from_pretrained` and is expected to support a `forward` or `encode`/`decode` interface compatible with the MOSS architecture [moss_tts_nano_runtime.py:246-261]().

### 1.3. Inference Modes
The system supports two distinct modes for generating speech:
*   **Voice Clone:** Zero-shot speaker mimicry. It takes a reference audio (prompt speech) and a target text. The model extracts the speaker characteristics from the prompt to synthesize the target text in that voice [infer.py:67-71]().
*   **Continuation:** Extending an existing audio-text pair. It takes a reference audio and its corresponding transcript, then "continues" the speech based on new text [infer.py:70-71]().

### 1.4. Text Normalization (TN)
The process of cleaning and converting raw text into a format suitable for TTS. MOSS-TTS-Nano uses a two-stage pipeline:
1.  **Robust Normalizer:** A non-semantic cleaner that handles Markdown, URLs, and punctuation [tts_robust_normalizer_single_script.py:9-28]().
2.  **WeTextProcessing:** A semantic normalizer that handles language-specific rules (e.g., numbers, dates) [text_normalization_pipeline.py:115-127]().

---

## 2. Code Entity Glossary

### 2.1. Core Runtime Entities

| Entity | File Path | Description |
| :--- | :--- | :--- |
| `NanoTTSService` | [moss_tts_nano_runtime.py:130-130]() | The primary high-level API for loading models and performing synthesis. |
| `VoicePreset` | [moss_tts_nano_runtime.py:49-53]() | Dataclass representing a pre-defined voice (name, audio path, description). |
| `waveform_to_numpy` | [moss_tts_nano_runtime.py:88-99]() | Utility to convert torch tensors to normalized 48kHz stereo numpy arrays. |
| `resolve_device` | [moss_tts_nano_runtime.py:68-71]() | Logic for mapping "auto" or strings to `torch.device`. |
| `OnnxTtsRuntime` | [ort_cpu_runtime.py:11-11]() | The ONNX-equivalent runtime for CPU-optimized inference. |

### 2.2. Web & API Entities

| Entity | File Path | Description |
| :--- | :--- | :--- |
| `WarmupManager` | [app.py:156-166]() | Manages the background thread that pre-loads and warms up models on server start. |
| `StreamingJob` | [app.py:343-360]() | Tracks the state of a single streaming synthesis request, including audio queues. |
| `audio_chunk_ranges` | [app.py:356-356]() | Metadata used to synchronize text highlighting with audio playback in the UI. |
| `WeTextProcessingManager` | [text_normalization_pipeline.py:29-39]() | Orchestrates the lifecycle and loading of WeText Normalizers for zh and en. |

---

## 3. System Diagrams

### 3.1. Text Normalization Data Flow
This diagram illustrates how raw input text is transformed by the `prepare_tts_request_texts` function before being fed into the LLM.

**Text Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw User Text"]
    end

    subgraph "Code Entity Space: text_normalization_pipeline.py"
        PRE["normalize_tts_text (Robust Pre)"]
        WETEXT["WeTextProcessingManager.normalize"]
        POST["normalize_tts_text (Robust Post)"]
        RESOLVE["resolve_text_normalization_language"]
        HYPHEN["_rewrite_hyphens_before_zh_wetext"]
    end

    Input --> PRE
    PRE --> RESOLVE
    RESOLVE --> HYPHEN
    HYPHEN --> WETEXT
    WETEXT --> POST
    POST --> Output["Normalized Tokens"]

    style Input stroke-dasharray: 5 5
    style Output stroke-dasharray: 5 5
```
**Sources:** [text_normalization_pipeline.py:141-201](), [tts_robust_normalizer_single_script.py:98-113]()

### 3.2. Runtime Model Orchestration
This diagram maps the logical synthesis process to the internal methods of `NanoTTSService`.

**Synthesis Lifecycle**
```mermaid
sequenceDiagram
    participant User as "CLI / App"
    participant Svc as "NanoTTSService"
    participant Model as "AutoModelForCausalLM"
    participant Tok as "AudioTokenizer"

    User->>Svc: synthesize(text, prompt_speech)
    Svc->>Svc: get_model()
    Svc->>Tok: encode(prompt_speech)
    Svc->>Model: generate(text_tokens + audio_tokens)
    Model-->>Svc: new_audio_tokens
    Svc->>Tok: decode(new_audio_tokens)
    Svc-->>User: waveform (numpy/wav)
```
**Sources:** [moss_tts_nano_runtime.py:130-153](), [moss_tts_nano_runtime.py:216-218](), [moss_tts_nano_runtime.py:246-261]()

---

## 4. Key Implementation Details

### 4.1. Attention Backends
The `NanoTTSService` resolves the optimal attention implementation based on hardware and data type [moss_tts_nano_runtime.py:170-188]():
*   **`flash_attention_2`**: Used on CUDA with `float16` or `bfloat16` if the `flash_attn` package is installed [moss_tts_nano_runtime.py:164-165]().
*   **`sdpa`**: Scaled Dot Product Attention, the default for most modern PyTorch environments [moss_tts_nano_runtime.py:168-168]().
*   **`eager`**: The standard manual implementation, used as a fallback [moss_tts_nano_runtime.py:174-175]().

### 4.2. Chunked Voice Cloning
For long input texts, the system performs "chunked voice cloning" [README.md:95-95](). This splits the text into smaller segments (controlled by `--voice-clone-max-text-tokens`) and processes them in a way that maintains speaker consistency across chunks [infer.py:99-106]().

### 4.3. ONNX Optimization
The ONNX backend provides a high-performance CPU path. It involves exporting the model into multiple sub-graphs like `prefill` and `decode_step` [onnx/export_hf_to_tts_onnx.py:151-155](). It uses shared external data files (`moss_tts_global_shared.data`) to minimize memory footprint [onnx/export_hf_to_tts_onnx.py:151-152]().

### 4.4. Streaming Logic
The server uses a background thread within a `StreamingJob` to generate audio frames [app.py:11-13](). It implements a "ramp-up" strategy where the first few chunks are smaller to minimize First Byte Latency (FBL), while subsequent chunks are larger to improve throughput efficiency [ort_cpu_runtime.py:115-116]().

**Sources:**
*   `NanoTTSService`: [moss_tts_nano_runtime.py:130-130]()
*   `Text Normalization`: [text_normalization_pipeline.py:193-201]()
*   `CLI Handler`: [moss_tts_nano/cli.py:13-18]()
*   `ONNX Export`: [onnx/export_hf_to_tts_onnx.py:147-166]()
*   `Model Loading`: [moss_tts_nano_runtime.py:246-261]()