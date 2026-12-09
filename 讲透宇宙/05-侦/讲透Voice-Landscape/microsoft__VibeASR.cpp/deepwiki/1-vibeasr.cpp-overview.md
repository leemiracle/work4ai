<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 1 VibeASR.cpp Overview · fetched 2026-12-09 -->

# VibeASR.cpp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [media/report_overview.png](media/report_overview.png)
- [utils/convert_lm_to_gguf.py](utils/convert_lm_to_gguf.py)

</details>



**VibeASR.cpp** is a high-performance C++ inference runtime designed for the **VibeVoice-ASR-BitNet** model. It enables real-time, multilingual speech recognition on commodity CPUs by leveraging heterogeneous quantization and SIMD-optimized kernels within the `ggml` framework [README.md:11-13]().

The project targets efficient edge deployment by utilizing a Qwen2.5-1.5B language model backbone, achieving significant reductions in model size (from 4.62 GB to 1.58 GB) with minimal accuracy loss [README.md:13-37](). It is engineered to outperform existing solutions like Whisper.cpp by 1.6–2.3× on standard hardware [README.md:13-13]().

## Key Design Goals

*   **Heterogeneous Quantization:** The system uses different quantization strategies for its two primary stages: **I8_S** (INT8) for the VAE audio encoder and **I2_S** (2-bit) for the Language Model (LM) decoder [README.md:11-11]().
*   **Real-Time Performance:** A primary goal is achieving a Real-Time Factor (RTF) < 1 on low-resource CPUs, including mobile ARM processors and standard Intel/AMD desktop chips [README.md:13-13](), [README.md:45-66]().
*   **Portability:** The codebase is designed for cross-platform compatibility, supporting Linux, macOS (ARM NEON), and Windows (via MinGW/GCC) [README.md:103-103](), [README.md:156-164]().
*   **Low Memory Footprint:** By using BitNet-style quantization, the total model footprint is compressed by ~2.9× compared to FP16 versions [README.md:37-37]().

For a deep dive into the engineering decisions and hardware targets, see **[System Architecture and Design Principles](#1.1)**.

## Subsystem Architecture

The VibeASR.cpp pipeline bridges raw audio input to text output through three major stages:

1.  **Audio Processing:** Raw WAV files are loaded, resampled to 24kHz, and normalized.
2.  **VAE Encoder:** Converts audio features into acoustic and semantic embeddings using specialized INT8 SIMD kernels.
3.  **LM Decoder:** A BitNet-optimized Qwen2.5-1.5B model performs autoregressive decoding to generate text tokens.

### System Data Flow

The following diagram illustrates how the high-level subsystems map to specific code entities and data structures.

**VibeASR Inference Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Audio Processing"
        A["audio_io::load_wav"] --> B["AudioData struct"]
        B --> C["audio_io::normalize_audio"]
    end

    subgraph "VAE Encoding (src/vae.cpp)"
        C --> D["vae_encode_acoustic"]
        C --> E["vae_encode_semantic"]
        D --> F["Acoustic Embeddings"]
        E --> G["Semantic Embeddings"]
    end

    subgraph "LM Decoding (3rdparty/llama.cpp)"
        F & G --> H["prompt_builder::build_speech_embeddings"]
        H --> I["prefill_segmented"]
        I --> J["llama_decode"]
    end

    J --> K["Text Output"]
```
Sources: [CMakeLists.txt:48-52](), [README.md:136-140](), [utils/convert_lm_to_gguf.py:53-82]()

## Code Organization

The repository is structured to separate core inference logic from platform-specific utilities and third-party dependencies.

| Directory | Purpose |
| :--- | :--- |
| `src/` | Core ASR logic, VAE implementation, and server infrastructure. |
| `include/` | Public headers and platform compatibility shims (e.g., `time_compat.h`). |
| `utils/` | Model conversion scripts, prompt builders, and audio I/O utilities. |
| `demo/` | CLI (`asr_infer.cpp`) and Web (`gradio_asr_demo.py`) entry points. |
| `3rdparty/` | External dependencies including `llama.cpp` for the GGUF/LM backend. |

### Major Executables

The build process generates two primary binaries:
*   `asr_infer`: A standalone CLI tool for batch processing of audio files [CMakeLists.txt:48-52]().
*   `asr_stream_server`: A persistent process designed for token-level streaming via a stdin/stdout protocol [CMakeLists.txt:76-80]().

For instructions on building these binaries, see **[Getting Started: Build and Setup](#1.2)**.

## Model Preparation Pipeline

VibeASR.cpp uses the GGUF format for all model weights. The conversion pipeline involves a two-step process to transform SafeTensors into quantized GGUF files.

**Model Conversion Logic**
```mermaid
graph LR
    subgraph "Conversion (utils/)"
        S["SafeTensors"] --> C1["convert_lm_to_gguf.py"]
        S --> C2["convert_vae_to_gguf.py"]
    end

    subgraph "Quantization (bin/)"
        C1 --> Q1["llama-quantize (I2_S)"]
        C2 --> Q2["llama-quantize (I8_S)"]
    end

    Q1 --> F1["vibeasr-lm-i2_s.gguf"]
    Q2 --> F2["vibeasr-vae-i8_s.gguf"]
```
Sources: [README.md:172-200](), [utils/convert_lm_to_gguf.py:1-18]()

1.  **Preprocessing:** BitNet weights are quantized to ternary FP32 and tensor names are normalized (e.g., stripping prefixes) [utils/convert_lm_to_gguf.py:53-82]().
2.  **Quantization:** The `llama-quantize` tool applies the final `I2_S` or `I8_S` formats required by the SIMD kernels [README.md:189-200]().

For detailed conversion steps, see **[Model Conversion and Quantization Pipeline](#5)**.

---

