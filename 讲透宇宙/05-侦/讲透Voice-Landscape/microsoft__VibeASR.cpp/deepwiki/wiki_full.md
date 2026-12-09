# Page: VibeASR.cpp Overview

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

# Page: System Architecture and Design Principles

# System Architecture and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



VibeASR.cpp is designed to provide high-performance, real-time multilingual speech recognition on commodity CPUs. It achieves this by combining a dual-encoder VAE architecture with a BitNet-based language model, utilizing a heterogeneous quantization strategy to balance accuracy and inference speed.

## Heterogeneous Quantization Strategy

The system employs different quantization schemes for its two primary components to optimize for their specific computational characteristics and sensitivity to precision loss.

| Component | Quantization Type | Rationale |
| :--- | :--- | :--- |
| **VAE Encoder** | `I8_S` (8-bit Signed) | Preserves high-fidelity acoustic and semantic features necessary for downstream decoding. |
| **LM Decoder** | `I2_S` (2-bit Ternary) | Minimizes memory footprint and maximizes throughput for the autoregressive bottleneck. |
| **LM Embeddings** | `Q6_K` (6-bit) | Prevents semantic collapse in the input layer while keeping the backbone highly compressed. |

### VAE: I8_S Quantization
The Variational Autoencoder (VAE) is quantized to 8-bit signed integers (`I8_S`). This strategy targets the ConvNeXt-based blocks within the VAE, using custom SIMD kernels for Multiply-Accumulate (MAD) operations [src/ggml-vae-i8_s-mad.cpp:1-10](). The `I8_S` path is optimized for both AVX2/VNNI (x86) and ARM NEON/DotProd (ARM) architectures [src/vae.cpp:385-400]().

### LM: I2_S + Q6_K Quantization
The Language Model (LM), based on Qwen2.5-1.5B with BitNet weights, uses a ternary `I2_S` quantization (values mapped to -1, 0, 1). This reduces the LM decoder size from ~3.32 GB in FP16 to ~0.92 GB [README.md:33-37](). Token embeddings are kept at `Q6_K` to maintain accuracy [README.md:195-199]().

**Sources:** [README.md:11-13](), [README.md:33-37](), [src/vae.cpp:385-400](), [src/ggml-vae-i8_s-mad.cpp:1-10]().

## Dual-Encoder Pipeline

The inference pipeline is split into two distinct stages: feature extraction via the VAE and autoregressive decoding via the LM.

### Data Flow Architecture
1.  **Audio Processing**: Raw audio is resampled to 24kHz and normalized [utils/audio_io.h:1-20]().
2.  **Acoustic/Semantic Encoding**: The `AudioVAEEncoder` processes audio chunks to produce dual embeddings.
3.  **Prompt Construction**: The `prompt_builder` fuses acoustic and semantic embeddings into a format compatible with the LM [utils/prompt_builder.h:1-10]().
4.  **Segmented Prefill**: Embeddings are injected into the LM KV-cache in segments (text prompt -> speech embeddings -> suffix) [utils/prompt_builder.h:15-25]().
5.  **Autoregressive Decoding**: The LM generates text tokens using the `llama.cpp` backend.

### System Entity Mapping (Pipeline)
The following diagram maps high-level stages to specific code entities and files.

```mermaid
graph TD
    subgraph "Audio_Input"
        WAV["dr_wav / audio_io.h"]
    end

    subgraph "VAE_Stage"
        VAE_ENC["AudioVAEEncoder (src/vae.cpp)"]
        VAE_I8["ggml_vec_dot_i8_i8 (src/ggml-vae-i8_s-mad.cpp)"]
    end

    subgraph "Bridge"
        PB["prompt_builder (utils/prompt_builder.h)"]
        SEG["prefill_segmented"]
    end

    subgraph "LM_Stage"
        LLAMA["llama_context (3rdparty/llama.cpp)"]
        I2_MAD["ggml_vec_dot_i2_i8_s (src/ggml-lm-mad.cpp)"]
    end

    WAV --> VAE_ENC
    VAE_ENC --> VAE_I8
    VAE_I8 --> PB
    PB --> SEG
    SEG --> LLAMA
    LLAMA --> I2_MAD
```

**Sources:** [src/vae.cpp:1-50](), [utils/prompt_builder.h:1-30](), [src/ggml-vae-i8_s-mad.cpp:1-10](), [src/ggml-lm-mad.cpp:1-10]().

## Tensor Backend and SIMD Optimization

VibeASR.cpp leverages the `ggml` tensor library but extends it with custom kernels specifically for BitNet and VAE operations.

### Custom Kernels
Unlike standard `llama.cpp` which may use Lookup Tables (LUT) for certain quantizations, VibeASR.cpp implements "MAD" (Multiply-Add) kernels. 
- **VAE Kernels**: Specialized for 1x1, 1xN, and Nx1 parallelization to handle the convolution-heavy VAE architecture efficiently [src/ggml-vae-i8_s-mad.cpp:15-30]().
- **LM Kernels**: Implements ternary bit-unpacking logic for `I2_S` weights [src/ggml-lm-mad.cpp:1-20]().

### Hardware Acceleration
The system targets commodity CPUs by optimizing for:
- **x86**: AVX2, FMA, and VNNI instructions.
- **ARM**: NEON and DotProd instructions.
- **BitNet Stubs**: Uses `src/ggml-bitnet-stub.cpp` to interface with the BitNet-specific logic within the `ggml` graph.

**Sources:** [src/CMakeLists.txt:1-11](), [src/ggml-vae-i8_s-mad.cpp:1-50](), [src/ggml-lm-mad.cpp:1-50]().

## Design Goals and Constraints

### Performance Targets (RTF)
The primary goal is a Real-Time Factor (RTF) < 1.0 on modern quad-core CPUs.
- **AMD EPYC**: RTF ~0.77 (3 threads) [README.md:49]().
- **Apple M4**: RTF ~0.68 (2 threads) [README.md:56]().
- **Intel i7-13700**: RTF ~0.97 (2 threads) [README.md:62]().

### Memory Footprint
By using `I2_S` for the 1.5B parameter LM, the total memory footprint is kept under 2 GB, making it suitable for edge devices with limited RAM [README.md:37]().

### Platform Constraints
- **Compiler**: Exclusively supports **GCC** or **Clang**. MSVC is explicitly rejected in the build configuration [src/CMakeLists.txt:7-10]().
- **Windows**: Supported via **MinGW-w64** to maintain compatibility with POSIX-like SIMD intrinsics and timing functions [README.md:154-164]().
- **Timing**: Uses a custom `vibeasr_clock_gettime` shim for Windows to ensure accurate RTF measurement [include/time_compat.h:1-15]().

### Implementation Mapping (Constraints)
```mermaid
graph LR
    subgraph "Build_System"
        CM["CMakeLists.txt"]
        GCC["GCC/Clang Only"]
        MINGW["MinGW (Windows)"]
    end

    subgraph "Portability_Layer"
        TIME["time_compat.h"]
        STUB["ggml-bitnet-stub.cpp"]
    end

    subgraph "Execution"
        RTF["RTF Goals (< 1.0)"]
        MEM["Memory (< 2GB)"]
    end

    CM --> GCC
    GCC --> MINGW
    MINGW --> TIME
    TIME --> RTF
    STUB --> MEM
```

**Sources:** [README.md:45-66](), [src/CMakeLists.txt:7-10](), [include/time_compat.h:1-15](), [src/ggml-bitnet-stub.cpp:1-10]().

---

# Page: Getting Started: Build and Setup

# Getting Started: Build and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [requirements.txt](requirements.txt)
- [setup_env.py](setup_env.py)

</details>



This page provides a comprehensive guide to building VibeASR.cpp from source and setting up the necessary model files. The build process leverages a unified Python orchestrator (`setup_env.py`) that manages environment preparation, submodule handling, model acquisition from HuggingFace, and the CMake build lifecycle.

## Prerequisites and Environment Preparation

VibeASR.cpp is designed for commodity CPUs and requires a modern C++ compiler. The build system prioritizes `clang`/`clang++` if available, falling back to the system default (GCC or MSVC via MinGW) if necessary [setup_env.py:89-106]().

### 1. Clone the Repository
The project depends on a specific fork of `llama.cpp` located in the `3rdparty/` directory. You must initialize submodules during or after cloning [.gitmodules:1-5]().

```bash
git clone --recursive https://github.com/microsoft/VibeASR.cpp.git
cd VibeASR.cpp
```

### 2. Python Dependencies
The setup and conversion scripts require several Python packages. These are defined in `requirements.txt`, which also pulls in dependencies from the `llama.cpp` submodule [requirements.txt:1-13]().

```bash
pip install -r requirements.txt
```

### 3. The `setup_env.py` Orchestrator
The `setup_env.py` script automates the transition from a fresh clone to a runnable binary. It performs three primary roles:
1.  **Environment Setup**: Installs the `gguf` Python package from the submodule [setup_env.py:65-78]().
2.  **Model Acquisition**: Downloads pre-quantized GGUF models from the `microsoft/VibeVoice-ASR-BitNet` HuggingFace repository [setup_env.py:122-147]().
3.  **Compilation**: Invokes CMake to build the C++ binaries [setup_env.py:80-120]().

**Build Logic Flow**
The following diagram illustrates how `setup_env.py` coordinates the build environment and associates high-level setup steps with internal function calls.

**Title: setup_env.py Execution Flow**
```mermaid
graph TD
    "START"["Main Entry"] --> "INIT"["signal_handler() Setup"]
    "INIT" --> "CHECK_BUILD"{"--skip-build?"}
    
    subgraph "Environment_and_Build"
        "CHECK_BUILD" -- "No" --> "SETUP_GGUF"["setup_gguf()"]
        "SETUP_GGUF" --> "RUN_CMAKE"["compile_project()"]
        "RUN_CMAKE" --> "CMAKE_B"["cmake -B build"]
        "CMAKE_B" --> "CMAKE_BUILD"["cmake --build build"]
    end
    
    "CHECK_BUILD" -- "Yes" --> "CHECK_DL"{"--skip-download?"}
    "CMAKE_BUILD" --> "CHECK_DL"
    
    subgraph "Model_Acquisition"
        "CHECK_DL" -- "No" --> "DL_MODEL"["download_model()"]
        "DL_MODEL" --> "HF_SNAP"["snapshot_download()"]
    end
    
    "HF_SNAP" --> "END"["Display Usage Instructions"]
    "CHECK_DL" -- "Yes" --> "END"
```
**Sources:** [setup_env.py:154-182](), [setup_env.py:65-78](), [setup_env.py:80-120](), [setup_env.py:122-147]()

---

## Build System Configuration

VibeASR.cpp uses CMake (minimum version 3.14) [CMakeLists.txt:1](). The project disables standard `ggml` hardware acceleration backends like Metal and BLAS by default to ensure the optimized SIMD kernels for I8_S and I2_S are utilized [CMakeLists.txt:41-42]().

### Key Build Options
The following options can be passed to CMake via `-D<OPTION>=ON/OFF`:

| Option | Description | File Reference |
| :--- | :--- | :--- |
| `BITNET_ARM_TL1` | Enables TL1 optimization for BitNet on ARM platforms. | [CMakeLists.txt:15]() |
| `BITNET_X86_TL2` | Enables TL2 optimization for BitNet on x86 platforms. | [CMakeLists.txt:16]() |
| `CMAKE_BUILD_TYPE` | Defaults to `Release` for performance. | [CMakeLists.txt:8]() |

### Target Layout
The build produces two primary executables in the `build/bin/` directory [CMakeLists.txt:12]():

1.  `asr_infer`: A standalone CLI tool for batch inference [CMakeLists.txt:48-52]().
2.  `asr_stream_server`: A persistent server process for token-level streaming [CMakeLists.txt:76-80]().

**Title: Code-to-Binary Mapping**
```mermaid
graph LR
    subgraph "Source Entities"
        "VAECPP"["src/vae.cpp"]
        "ASR_INF_CPP"["demo/asr_infer.cpp"]
        "ASR_SRV_CPP"["src/asr_server.cpp"]
        "LLAMA_LIB"["llama.cpp (libllama)"]
    end

    subgraph "CMake Targets"
        "TARGET_INF"["add_executable(asr_infer)"]
        "TARGET_SRV"["add_executable(asr_stream_server)"]
    end

    subgraph "Output Binaries"
        "BIN_INF"["build/bin/asr_infer"]
        "BIN_SRV"["build/bin/asr_stream_server"]
    end

    "VAECPP" --> "TARGET_INF"
    "ASR_INF_CPP" --> "TARGET_INF"
    "LLAMA_LIB" --> "TARGET_INF"
    "TARGET_INF" --> "BIN_INF"

    "VAECPP" --> "TARGET_SRV"
    "ASR_SRV_CPP" --> "TARGET_SRV"
    "LLAMA_LIB" --> "TARGET_SRV"
    "TARGET_SRV" --> "BIN_SRV"
```
**Sources:** [CMakeLists.txt:48-72](), [CMakeLists.txt:76-101]()

---

## Model Acquisition

The system requires two specific GGUF models to function. These are downloaded by `setup_env.py` into the `models/vibeasr/` directory [setup_env.py:136-137]().

1.  **VAE Encoder**: `vibeasr-vae-encoder-i8_s.gguf`
    *   Contains the acoustic and semantic encoders quantized to INT8.
2.  **Language Model**: `vibeasr-lm-i2_s-embed-q6_k.gguf`
    *   Contains the BitNet 1.5B backbone with I2_S (2-bit) weights and Q6_K embeddings/output head.

The `download_model()` function uses `huggingface_hub.snapshot_download` to fetch these files while ignoring non-GGUF formats like `.safetensors` or `.pt` to save bandwidth [setup_env.py:140-145]().

---

## Verifying the Setup

Once the build is complete and models are downloaded, you can verify the installation by running the batch inference demo.

```bash
./build/bin/asr_infer \
    --vae-model models/vibeasr/vibeasr-vae-encoder-i8_s.gguf \
    --lm-model models/vibeasr/vibeasr-lm-i2_s-embed-q6_k.gguf \
    --audio samples/test_audio.wav \
    -t 4
```

### Build Log Locations
If the build fails, `setup_env.py` redirects output to specific log files in the `logs/` directory for debugging [setup_env.py:48-56]():
*   `logs/install_gguf.log`: Issues with the `gguf-py` package installation.
*   `logs/cmake_configure.log`: Errors during CMake project generation.
*   `logs/cmake_build.log`: Errors during the C++ compilation phase.

**Sources:** [setup_env.py:177-181](), [setup_env.py:45-63]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/asr_infer.cpp](demo/asr_infer.cpp)
- [src/asr_server.cpp](src/asr_server.cpp)
- [src/vae.cpp](src/vae.cpp)

</details>



The VibeASR.cpp inference pipeline is a multimodal system that transforms raw audio waveforms into text by bridging a Variational Autoencoder (VAE) and a Large Language Model (LM). The pipeline is designed for high efficiency on commodity CPUs, utilizing a heterogeneous quantization strategy where the VAE operates with `I8_S` (signed 8-bit integer) precision and the LM utilizes `I2_S` (2-bit BitNet) weights.

### End-to-End Flow

The pipeline follows a multi-stage process to align audio features with the language model's embedding space:

1.  **Audio Pre-processing**: Loading and resampling of WAV files to 24kHz [demo/asr_infer.cpp:171-175]().
2.  **Dual-Path VAE Encoding**: Simultaneous extraction of acoustic and semantic features using the `AudioVAEEncoder` [src/vae.cpp:240-246]().
3.  **Prompt Construction**: Building a multimodal sequence including text tokens (system prompts, context) and speech placeholders [demo/asr_infer.cpp:244-248]().
4.  **Segmented Prefill**: Injecting VAE embeddings directly into the LM's KV-cache via a specialized prefill mechanism that handles text and speech segments separately [demo/asr_infer.cpp:273-280]().
5.  **Autoregressive Decoding**: Generating text tokens using a sampler chain until an end-of-sequence token is reached [demo/asr_infer.cpp:315-350]().

### Pipeline Architecture: Code to System Mapping

The following diagram illustrates the relationship between the high-level inference steps and the specific code entities responsible for them.

**Inference Flow and Code Entities**
```mermaid
graph TD
    subgraph AudioIO ["Audio Input (audio_io.h)"]
        A["load_wav()"] --> B["normalize_audio()"]
    end

    subgraph VAE_Encoder ["VAE Subsystem (vae.cpp)"]
        C["vae_encode_acoustic()"]
        D["vae_encode_semantic()"]
    end

    subgraph Bridge ["Multimodal Bridge (prompt_builder.h)"]
        E["build_prompt()"]
        F["build_speech_embeddings()"]
        G["prefill_segmented()"]
    end

    subgraph LM_Decoder ["LM Subsystem (llama.cpp / BitNet)"]
        H["llama_decode()"]
        I["llama_sample_token()"]
    end

    B --> C
    B --> D
    C --> F
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I -- "Autoregressive Loop" --> H
```
**Sources:** [src/vae.cpp:240-246](), [demo/asr_infer.cpp:171-350](), [src/asr_server.cpp:134-220]().

### Runtime Modes

VibeASR.cpp supports two primary runtime modes to cater to different deployment scenarios:

#### 1. Batch Inference (`asr_infer`)
The `asr_infer` binary is a standalone utility for processing individual audio files. It handles the entire lifecycle from model loading to final transcription in a single execution. It is primarily used for evaluation and offline processing.

For details, see [Batch Inference: asr_infer](#2.1).

#### 2. Streaming Server (`asr_stream_server`)
The `asr_stream_server` is a persistent process designed for integration with larger applications (like the Gradio web demo). It loads models into memory once and communicates via a specialized stdin/stdout protocol to process multiple audio chunks sequentially. This significantly reduces latency for subsequent requests by eliminating model reload time.

For details, see [Streaming Server: asr_stream_server](#2.2).

### Component Interaction

The pipeline coordinates between the VAE and LM using the `llama_context` and `vae_context_t` structures. The VAE output dimensions are retrieved dynamically to ensure the `build_speech_embeddings` function correctly aligns the features for the LM.

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Input Space"
        WAV["Audio Samples (float*)"]
    end

    subgraph "Feature Space (VAE)"
        AC["Acoustic Tensors"]
        SE["Semantic Tensors"]
    end

    subgraph "KV-Cache Space (LM)"
        TX1["Text Prefix Tokens"]
        SP["Speech Embeddings (Fused)"]
        TX2["Text Suffix Tokens"]
    end

    WAV --> AC
    WAV --> SE
    AC & SE --> SP
    TX1 --> TX2
    SP --> TX2
```
**Sources:** [demo/asr_infer.cpp:244-280](), [src/asr_server.cpp:152-185]().

### Child Pages
*   [Batch Inference: asr_infer](#2.1) — Detailed walkthrough of the standalone inference binary.
*   [Streaming Server: asr_stream_server](#2.2) — Documentation of the persistent server and its communication protocol.
*   [Gradio Web Demo](#2.3) — Overview of the Python-based web interface and chunked streaming logic.

---

# Page: Batch Inference: asr_infer

# Batch Inference: asr_infer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/asr_infer.cpp](demo/asr_infer.cpp)
- [src/vae.cpp](src/vae.cpp)

</details>



The `asr_infer` binary, defined in [demo/asr_infer.cpp:1-400](), is the primary entry point for offline, batch-mode speech recognition. It integrates the VAE audio encoder and the Qwen2.5-1.5B BitNet language model into a unified pipeline to transform raw WAV files into text or JSON output.

## CLI Arguments and Configuration

The binary uses the `asr_params` struct [demo/asr_infer.cpp:33-51]() to manage configuration. Key arguments include:

| Argument | Description | Default |
| :--- | :--- | :--- |
| `--vae-model` | Path to the VAE GGUF model file (Acoustic + Semantic). | Required |
| `--lm-model` | Path to the Language Model GGUF file (BitNet). | Required |
| `--audio` | Path to the input WAV file. | Required |
| `-t` | Number of CPU threads for compute-intensive kernels. | 4 |
| `--greedy` | Enables greedy decoding; otherwise uses Top-P sampling. | False |
| `--context` | String containing "hotwords" or metadata to bias recognition. | "" |
| `--prompt-format` | Output format: `text` (plain) or `json` (structured). | `text` |

**Sources:** [demo/asr_infer.cpp:33-127]()

## The Nine-Step Inference Pipeline

The `asr_infer` execution flow is divided into nine distinct stages to manage memory, compute, and multimodal data injection.

### Pipeline Overview Diagram

"Natural Language Space" to "Code Entity Space" mapping:

```mermaid
graph TD
    subgraph "Input Processing"
        A["WAV File"] --> B["audio_io::load_wav"]
        B --> C["audio_io::AudioData"]
    end

    subgraph "Feature Extraction (VAE)"
        C --> D["vae_encode_acoustic"]
        C --> E["vae_encode_semantic"]
        D --> F["Acoustic Embeddings"]
        E --> G["Semantic Embeddings"]
    end

    subgraph "LM Decoding (llama.cpp)"
        F & G --> H["prompt_builder::build_speech_embeddings"]
        H --> I["prefill_segmented"]
        I --> J["llama_decode"]
        J --> K["llama_sampler_chain"]
    end

    subgraph "Output"
        K --> L["Post-processing"]
        L --> M["Final Text/JSON"]
    end
```
**Sources:** [demo/asr_infer.cpp:143-395](), [utils/prompt_builder.h:120-150]()

### Detailed Pipeline Walkthrough

1.  **WAV Load & Resample**: Uses `audio_io::load_wav` [utils/audio_io.h:40-100]() to decode audio, downmix to mono, and resample to 24kHz. Optional RMS normalization is applied via `audio_io::normalize_audio` [utils/audio_io.h:102-115]().
2.  **VAE Model Initialization**: Loads the dual-path VAE using `vae_load_model_from_file` [src/vae.cpp:523-650]().
3.  **VAE Encoding**: 
    *   **Acoustic Path**: Generates 512-dim features via `vae_encode_acoustic` [src/vae.cpp:1150-1175]().
    *   **Semantic Path**: Generates 1024-dim features via `vae_encode_semantic` [src/vae.cpp:1177-1200]().
4.  **LM Initialization**: Initializes the `llama_model` and `llama_context` using the llama.cpp backend [demo/asr_infer.cpp:244-278]().
5.  **Prompt Construction**: Invokes `prompt_builder::build_prompt` [utils/prompt_builder.h:35-70]() to generate the Qwen2.5 chat template tokens, incorporating the `--context` string if provided.
6.  **Multimodal Embedding Fusion**: Combines acoustic and semantic tensors into a single embedding sequence using `build_speech_embeddings` [utils/prompt_builder.h:72-118]().
7.  **Segmented KV-Cache Prefill**: To handle the large speech embedding block, `prefill_segmented` [utils/prompt_builder.h:120-165]() performs the prefill in three segments:
    *   **Segment 1**: System prompt and `<|speech_start|>` tokens.
    *   **Segment 2**: The fused VAE embeddings (injected via `llama_batch_add` with custom embeddings).
    *   **Segment 3**: `<|speech_end|>` and assistant response header.
8.  **Autoregressive Decoding**: Enters a loop calling `llama_decode` [demo/asr_infer.cpp:330-365](). It uses a `llama_sampler_chain` [demo/asr_infer.cpp:280-300]() which applies `top_p`, `temp`, and `dist` sampling.
9.  **Post-processing**: Cleans up the generated string (e.g., removing leading whitespace or control characters) and reports the Real-Time Factor (RTF).

**Sources:** [demo/asr_infer.cpp:165-395](), [utils/prompt_builder.h:120-165]()

## Data Flow: VAE to LM Bridge

This diagram illustrates how VAE output tensors are transformed into LM-compatible input batches within `asr_infer`.

```mermaid
sequenceDiagram
    participant V as AudioVAEEncoder
    participant P as prompt_builder
    participant L as llama_context
    
    V->>P: Acoustic Tensors (512-dim)
    V->>P: Semantic Tensors (1024-dim)
    Note over P: build_speech_embeddings()
    P->>P: Concat(Acoustic, Semantic)
    P->>P: Linear Projection (1536 -> 1536)
    P->>L: llama_batch (type: EMBEDDINGS)
    Note over L: KV-Cache Prefill
```
**Sources:** [utils/prompt_builder.h:72-118](), [demo/asr_infer.cpp:310-325]()

## Output Formats and RTF Reporting

### JSON vs Text
The `--prompt-format` flag changes the underlying chat template used in `build_prompt` [utils/prompt_builder.h:40-65]():
*   **text**: Requests the model to "Transcribe the following speech into text."
*   **json**: Requests the model to "Transcribe the following speech into JSON format with 'text' and 'language' keys."

### RTF (Real-Time Factor)
At the end of inference, `asr_infer` calculates the RTF to measure performance [demo/asr_infer.cpp:385-395]():
$$\text{RTF} = \frac{\text{Total Inference Time (seconds)}}{\text{Audio Duration (seconds)}}$$
A value of < 1.0 indicates faster-than-real-time performance. The timing uses `vibeasr_clock_gettime` [include/time_compat.h:20-40]() for cross-platform precision.

**Sources:** [demo/asr_infer.cpp:385-400](), [include/time_compat.h:10-45]()

---

# Page: Streaming Server: asr_stream_server

# Streaming Server: asr_stream_server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/time_compat.h](include/time_compat.h)
- [src/asr_server.cpp](src/asr_server.cpp)

</details>



The `asr_stream_server` (implemented in `src/asr_server.cpp`) is a persistent execution environment designed for high-throughput and low-latency ASR tasks. Unlike the batch inference tool, the server loads the VAE and LM models once and remains resident in memory, communicating via a line-based `stdin`/`stdout` protocol. This architecture minimizes the overhead of model initialization and allows for token-level streaming of transcription results.

## Protocol and Lifecycle

The server follows a strict signal-based protocol to synchronize with a parent process (e.g., a Python Gradio backend). It manages the model lifecycle from initial loading to graceful termination.

### Signal Sequence
1.  **Startup**: The server loads the GGUF models and initializes the `vae_context_t` and `llama_context`.
2.  **READY**: Once initialization is complete, the server prints `---READY---` to `stdout` [src/asr_server.cpp:322-323]().
3.  **Command Loop**: The server enters a blocking loop, reading from `stdin`.
4.  **Processing**: Upon receiving a file path, the server processes the audio and streams tokens.
5.  **END**: Every successful or failed processing attempt concludes with `---END---` on `stdout` [src/asr_server.cpp:147,258]().
6.  **EXIT**: Receiving the string `EXIT` triggers a clean shutdown [src/asr_server.cpp:333-335]().

### Command Set
| Command | Action |
| :--- | :--- |
| `CONTEXT:<text>` | Updates the `params.context_info` used for hotword/contextual biasing [src/asr_server.cpp:341-343](). |
| `FORMAT:<text\|json>` | Toggles the `params.prompt_format` for the output stream [src/asr_server.cpp:345-347](). |
| `EXIT` | Breaks the main loop and terminates the process [src/asr_server.cpp:333-335](). |
| `<path_to_wav>` | Any other string is treated as a filesystem path to a WAV file for transcription [src/asr_server.cpp:350](). |

**Sources:** [src/asr_server.cpp:7-11](), [src/asr_server.cpp:322-355]()

## System Architecture and Data Flow

The server orchestrates the flow between `audio_io`, the `vae_context`, and the `llama_context`. It utilizes a segmented prefill strategy to inject VAE embeddings into the LM KV cache.

### Code Entity Relationship Diagram
This diagram maps the high-level streaming logic to the specific functions and structures in the codebase.

```mermaid
graph TD
    subgraph "Input Handling"
        STDIN["stdin (Main Loop)"]
        CMD_PROC["Command Processor"]
    end

    subgraph "Inference Pipeline (process_chunk)"
        LOAD["audio_io::load_wav"]
        VAE_A["vae_encode_acoustic_with_timing"]
        VAE_S["vae_encode_semantic_with_timing"]
        PROMPT["build_prompt"]
        EMBED["build_speech_embeddings"]
        PREFILL["prefill_segmented"]
        DECODE["llama_decode (Autoregressive)"]
    end

    STDIN -->|"File Path"| CMD_PROC
    CMD_PROC -->|"process_chunk()"| LOAD
    LOAD --> VAE_A
    LOAD --> VAE_S
    VAE_A --> EMBED
    VAE_S --> EMBED
    PROMPT --> PREFILL
    EMBED --> PREFILL
    PREFILL --> DECODE
    DECODE -->|"Token Stream"| STDOUT["stdout"]
```
**Sources:** [src/asr_server.cpp:134-261](), [utils/audio_io.h:12-25](), [utils/prompt_builder.h:114-140]()

## Implementation Details

### Token-Level Streaming
The server implements real-time feedback by decoding one token at a time. After the `prefill_segmented` phase, the server enters a loop where it:
1.  Samples a token using `llama_sample_token` (supporting both greedy and Top-P/Temp sampling) [src/asr_server.cpp:226-237]().
2.  Converts the token ID to a string via `llama_token_to_piece` [src/asr_server.cpp:241]().
3.  Immediately prints the string to `stdout` and calls `fflush(stdout)` to ensure the parent process receives it without buffering [src/asr_server.cpp:244-245]().

### Model Lifecycle and Memory
*   **Initialization**: The `llama_model` and `vae_model` are loaded into memory once [src/asr_server.cpp:298-316]().
*   **Windows mmap Workaround**: On Windows, the server handles potential memory mapping issues by providing a fallback or specific flags in the `llama_context_params` [src/asr_server.cpp:305-310]().
*   **KV Cache Management**: Before every new audio chunk, the KV cache is cleared via `llama_kv_cache_clear(lm_ctx)` to prevent context leakage between different audio files [src/asr_server.cpp:197]().

### Performance Monitoring (RTF)
The server calculates and reports Real-Time Factor (RTF) metrics to `stderr` after every chunk. This ensures that performance logging does not interfere with the `stdout` data stream.
*   **VAE RTF**: `(acoustic_ms + semantic_ms) / audio_duration_ms` [src/asr_server.cpp:266]().
*   **LM RTF**: `decode_ms / audio_duration_ms` [src/asr_server.cpp:267]().
*   **Total RTF**: `(total_chunk_ms) / audio_duration_ms` [src/asr_server.cpp:268]().

**Sources:** [src/asr_server.cpp:197-270](), [include/time_compat.h:17-26]()

## Internal Data Flow: asr_server.cpp

The following diagram illustrates the internal logic of the `process_chunk` function, specifically how it interacts with the `vae_context_t` and `llama_context`.

```mermaid
sequenceDiagram
    participant S as asr_server.cpp
    participant V as vae.cpp (vae_context_t)
    participant L as llama.cpp (llama_context)
    participant U as prompt_builder.h

    S->>V: vae_encode_acoustic_with_timing()
    V-->>S: acoustic_features (float vector)
    S->>V: vae_encode_semantic_with_timing()
    V-->>S: semantic_features (float vector)
    
    S->>U: build_prompt(context_info, format)
    U-->>S: tokens_prefix, tokens_suffix
    
    S->>U: build_speech_embeddings(acoustic, semantic)
    U-->>S: speech_embeddings (f32 tensor)

    S->>L: llama_kv_cache_clear()
    S->>U: prefill_segmented(lm_ctx, tokens_prefix, speech_embeddings, tokens_suffix)
    
    loop Autoregressive Generation
        S->>L: llama_decode()
        L-->>S: logits
        S->>S: llama_sample_token()
        S->>S: Print token to stdout
    end
    S->>S: Print ---END---
```
**Sources:** [src/asr_server.cpp:134-261](), [utils/prompt_builder.h:142-195]()

## Platform Compatibility: time_compat.h
To ensure accurate RTF reporting on Windows (MinGW), the server uses a portability shim for `clock_gettime`. 
*   If `_WIN32` is defined and `CLOCK_MONOTONIC` is missing, `vibeasr_clock_gettime` is implemented using `std::chrono::steady_clock` [include/time_compat.h:9-24]().
*   This provides the millisecond-precision timing required for the `get_time_ms()` function in the server [src/asr_server.cpp:128-132]().

**Sources:** [include/time_compat.h:1-30](), [src/asr_server.cpp:128-132]()

---

# Page: Gradio Web Demo

# Gradio Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/gradio_asr_demo.py](demo/gradio_asr_demo.py)
- [src/asr_server.cpp](src/asr_server.cpp)

</details>



The Gradio Web Demo provides a high-level graphical interface for interacting with the VibeASR.cpp inference engine. It supports real-time streaming and batch processing of audio, offering a comparison between the native C++ CPU implementation and standard GPU-based backends like Whisper and Parakeet.

## Overview and Purpose

The demo script `demo/gradio_asr_demo.py` acts as an orchestration layer. It manages the lifecycle of the underlying C++ server, handles audio preprocessing (VAD, chunking), and implements post-processing logic to ensure smooth text output during streaming.

### Key Features
*   **Dual Modes**: Supports "Online" (chunk-based streaming) and "Offline" (full file) inference [demo/gradio_asr_demo.py:440-441]().
*   **Multi-Backend**: Supports native VibeASR CPU inference via `asr_stream_server` alongside Nvidia Parakeet and OpenAI Whisper [demo/gradio_asr_demo.py:187-202]().
*   **Intelligent Chunking**: Uses Voice Activity Detection (VAD) to find silence points for splitting long audio [demo/gradio_asr_demo.py:35-36]().
*   **LCS Deduplication**: Employs Longest Common Subsequence (LCS) logic to merge overlapping transcriptions from sequential chunks [demo/gradio_asr_demo.py:321-356]().

**Sources:** [demo/gradio_asr_demo.py:1-40](), [demo/gradio_asr_demo.py:187-202]()

---

## ASR Server Process Management

The demo communicates with the C++ backend using the `ASRServerProcess` class. This class wraps the `asr_stream_server` binary and manages a persistent subprocess to avoid the overhead of reloading models for every audio chunk.

### Communication Protocol
The manager uses a simple `stdin`/`stdout` protocol defined in `src/asr_server.cpp`:
1.  **Startup**: The server prints `---READY---` to `stdout` once models are loaded [src/asr_server.cpp:10-11](), [demo/gradio_asr_demo.py:122-125]().
2.  **Inference**: The Python manager writes the absolute path of a temporary WAV file to the server's `stdin` [demo/gradio_asr_demo.py:143-144]().
3.  **Streaming**: The server outputs tokens line-by-line to `stdout` [src/asr_server.cpp:9]().
4.  **Completion**: The server prints `---END---` to signal the chunk is finished [src/asr_server.cpp:9](), [demo/gradio_asr_demo.py:151-152]().

### Process Lifecycle Diagram

This diagram illustrates how `ASRServerProcess` manages the native `asr_stream_server` entity.

| Entity in Diagram | Code Entity |
| :--- | :--- |
| `ProcessManager` | `ASRServerProcess` class [demo/gradio_asr_demo.py:61]() |
| `NativeServer` | `asr_stream_server` binary [src/asr_server.cpp]() |
| `ModelConfig` | `MODEL_CONFIGS` dictionary [demo/gradio_asr_demo.py:187]() |

```mermaid
sequenceDiagram
    participant U as User/Gradio
    participant PM as [ProcessManager]
    participant NS as [NativeServer]

    U->>PM: start(model_name, n_threads)
    PM->>NS: Popen(asr_stream_server --vae-model ... --lm-model ...)
    NS-->>PM: "---READY---"
    PM-->>U: Server Ready

    U->>PM: process_chunk_streaming(audio_path)
    PM->>NS: Write audio_path to stdin
    loop Token Streaming
        NS-->>PM: token_text
        PM-->>U: yield token_text
    end
    NS-->>PM: "---END---"
    
    U->>PM: stop()
    PM->>NS: Write "EXIT" to stdin
    NS->>NS: vae_free(), llama_free()
    NS-->>PM: Process Terminated
```

**Sources:** [src/asr_server.cpp:1-11](), [demo/gradio_asr_demo.py:61-182]()

---

## Streaming Logic and Deduplication

For "Online" mode, the demo implements a sliding window approach to handle continuous audio input.

### Chunking with VAD
To prevent cutting off words, the `get_next_chunk` function (and its internal logic) searches for silence using `SILENCE_THRESHOLD` and `MIN_SILENCE_MS` [demo/gradio_asr_demo.py:35-36](). If silence is found within the overlap window, the chunk is split there; otherwise, a hard cut is performed at the maximum duration.

### LCS Deduplication
When processing overlapping chunks, the system uses the `merge_transcriptions` function [demo/gradio_asr_demo.py:321](). It uses `difflib.SequenceMatcher` to find the Longest Common Subsequence (LCS) between the end of the previous transcription and the beginning of the new one.

| Component | Code Implementation |
| :--- | :--- |
| **Similarity Search** | `SequenceMatcher(None, prev_words, curr_words)` [demo/gradio_asr_demo.py:333]() |
| **Matching Block** | `matcher.find_longest_match()` [demo/gradio_asr_demo.py:334]() |
| **Merging** | `prev_text + " " + " ".join(curr_words[j + size:])` [demo/gradio_asr_demo.py:347]() |

**Sources:** [demo/gradio_asr_demo.py:321-356]()

---

## GPU Backend Integration

The demo provides a comparison framework by wrapping popular GPU ASR models.

### Whisper and Parakeet Implementation
*   **Whisper**: Uses `transformers.AutoModelForSpeechSeq2Seq` and `AutoProcessor`. It leverages the `pipeline` API for inference [demo/gradio_asr_demo.py:218-249]().
*   **Parakeet**: Uses Nvidia's `nemo_asr` collection. Specifically, it loads `EncDecRNNTBPEModel` for TDT (Token-and-Duration Transducer) models [demo/gradio_asr_demo.py:252-272]().

### Backend Data Flow

This diagram shows how different backends are dispatched within the `transcribe_audio` flow.

| Entity in Diagram | Code Entity |
| :--- | :--- |
| `TranscribeTask` | `transcribe_audio` function [demo/gradio_asr_demo.py:359]() |
| `CPU_Backend` | `ASRServerProcess.process_chunk_streaming` [demo/gradio_asr_demo.py:138]() |
| `GPU_Whisper` | `_run_whisper_inference` [demo/gradio_asr_demo.py:236]() |
| `GPU_Parakeet` | `_run_parakeet_inference` [demo/gradio_asr_demo.py:265]() |

```mermaid
graph TD
    A["[TranscribeTask]"] --> B{"Check Backend"}
    B -- "cpu" --> C["[CPU_Backend]"]
    B -- "whisper" --> D["[GPU_Whisper]"]
    B -- "parakeet" --> E["[GPU_Parakeet]"]
    
    C --> F["Communicate via stdin/stdout"]
    D --> G["PyTorch / Transformers"]
    E --> H["NeMo / RNNT"]
    
    F & G & H --> I["Yield Text to Gradio UI"]
```

**Sources:** [demo/gradio_asr_demo.py:187-202](), [demo/gradio_asr_demo.py:218-272](), [demo/gradio_asr_demo.py:359-430]()

---

## Configuration and Constants

The demo uses specific constants to match the VibeASR model requirements:
*   **Sample Rate**: 24,000 Hz (Target for VAE) [demo/gradio_asr_demo.py:29]().
*   **Compression Ratio**: 3200 (Matches VAE downsampling) [demo/gradio_asr_demo.py:28]().
*   **Max Tokens**: 4096 [demo/gradio_asr_demo.py:30]().
*   **Default Overlap**: 2.5 seconds [demo/gradio_asr_demo.py:34]().

**Sources:** [demo/gradio_asr_demo.py:24-37]()

---

# Page: VAE Audio Encoder

# VAE Audio Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vae-config.h](include/vae-config.h)
- [src/vae.cpp](src/vae.cpp)

</details>



The VAE (Variational Autoencoder) subsystem is a critical component of the VibeASR.cpp pipeline. It is responsible for transforming raw 24kHz audio waveforms into two distinct latent representations: **acoustic embeddings** and **semantic embeddings**. These embeddings serve as the primary input for the Language Model decoder to generate text.

The VAE is designed for extreme efficiency on commodity CPUs, utilizing a heterogeneous quantization strategy where the majority of weights and activations are processed using a specialized `I8_S` (signed 8-bit integer) format.

### System Overview

The VAE subsystem is encapsulated within the `AudioVAEEncoder` structure [src/vae.cpp:240-246](). It processes audio through a series of downsampling stages and residual blocks to compress the temporal resolution while extracting rich feature vectors.

The following diagram illustrates the high-level data flow from raw audio to the feature space used by the inference pipeline.

**Diagram: Audio Feature Extraction Flow**
```mermaid
graph TD
    subgraph "Input Space"
        WAV["Raw Audio (24kHz Mono)"]
    end

    subgraph "AudioVAEEncoder (Code Space)"
        DS["Downsampling Stages (7 stages)"]
        CNX["ConvNeXtBlock Mixer + FFN"]
        CONN["Connector (Linear Layers)"]
    end

    subgraph "Embedding Space"
        AC["Acoustic Embeddings (I8_S/F32)"]
        SEM["Semantic Embeddings (I8_S/F32)"]
    end

    WAV --> DS
    DS --> CNX
    CNX --> CONN
    CONN --> AC
    CONN --> SEM
```
**Sources:** [src/vae.cpp:240-246](), [src/vae.cpp:172-234](), [src/vae.h:38-55]()

---

### Core Components

The VAE subsystem is divided into the model logic (graph construction) and the low-level compute kernels.

#### 1. VAE Model Architecture and C++ API
The model architecture consists of 7 downsampling stages followed by `ConvNeXtBlock` layers [src/vae.cpp:242-246](). Each block implements a depthwise convolution mixer and a Feed-Forward Network (FFN) [src/vae.cpp:172-234](). The subsystem provides a C-style public API for loading models and executing inference:
*   `vae_load_model_from_file`: Handles GGUF weight loading and tensor mapping [src/vae.h:43]().
*   `vae_encode_acoustic` / `vae_encode_semantic`: High-level entry points for generating embeddings [src/vae.h:49-50]().

The VAE supports dual-path execution. It can run in a high-precision `F32` mode or a performance-optimized `I8_S` mode, where weights are quantized to 8-bit integers to leverage SIMD acceleration.

For details, see [VAE Model Architecture and C++ API](#3.1).

**Sources:** [src/vae.cpp:172-246](), [src/vae.h:38-55]()

#### 2. VAE SIMD Kernels (I8_S MAD)
To achieve real-time performance on CPUs, the VAE relies on specialized Multiply-Add (MAD) kernels defined in `src/ggml-vae-i8_s-mad.cpp`. These kernels are optimized for `I8_S` (INT8) dot products using modern CPU instructions such as **AVX2/VNNI** for x86 and **NEON/DotProd** for ARM.

The kernels utilize specific block sizes (defined in `include/vae-config.h`) to maximize cache locality and register pressure:
*   `VAE_ROW_BLOCK_SIZE`: Typically 4 or 16 [include/vae-config.h:4-9]().
*   `VAE_COL_BLOCK_SIZE`: Typically 16 or 4 [include/vae-config.h:5-10]().

These kernels are dispatched via `ggml_vec_dot_i8_i8` and support parallel activation processing via the `VAE_ACT_PARALLEL` configuration [include/vae-config.h:1]().

For details, see [VAE SIMD Kernels (I8_S MAD)](#3.2).

**Sources:** [include/vae-config.h:1-22](), [src/vae.cpp:6-8]()

---

### Implementation Mapping

The following diagram maps the logical components of the VAE subsystem to the specific C++ entities and files in the codebase.

**Diagram: VAE Entity Mapping**
```mermaid
graph LR
    subgraph "API & Lifecycle"
        V_H["vae.h"]
        V_CPP["vae.cpp"]
        V_LOAD["vae_load_model_from_file()"]
        V_ENC["vae_encode_acoustic()"]
    end

    subgraph "Computation Engine"
        MAD_H["ggml-vae-i8_s-mad.h"]
        MAD_CPP["ggml-vae-i8_s-mad.cpp"]
        SIMD["SIMD Kernels (AVX2/NEON)"]
    end

    subgraph "Data Structures"
        AVAE["struct AudioVAEEncoder"]
        CNXB["struct ConvNeXtBlock"]
        GGUF["GGUF Tensors"]
    end

    V_H -- defines --> AVAE
    V_CPP -- implements --> CNXB
    V_ENC -- uses --> MAD_H
    MAD_H -- declares --> SIMD
    MAD_CPP -- implements --> SIMD
    V_LOAD -- reads --> GGUF
```
**Sources:** [src/vae.cpp:1-246](), [src/vae.h:1-55](), [include/vae-config.h:1-22]()

### Key Metadata and Configuration
The VAE's behavior is governed by metadata stored within the GGUF model file, including:
*   **Downsample Strides:** Dictates the temporal compression ratio [src/vae.cpp:243]().
*   **Output Dimensions:** Defines the size of the acoustic and semantic embedding vectors.
*   **Parallelism Settings:** Controlled by `VAE_ACT_PARALLEL` to toggle between row-major and column-major SIMD optimization strategies [include/vae-config.h:1-13]().

**Sources:** [src/vae.cpp:242-246](), [include/vae-config.h:1-13]()

---

# Page: VAE Model Architecture and C++ API

# VAE Model Architecture and C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vae-config.h](include/vae-config.h)
- [src/vae.cpp](src/vae.cpp)
- [src/vae.h](src/vae.h)

</details>



This page provides a technical deep dive into the Variational Autoencoder (VAE) subsystem within VibeASR.cpp. The VAE is responsible for transforming raw 24kHz audio waveforms into two distinct latent representations: **Acoustic** embeddings (capturing fine-grained audio detail) and **Semantic** embeddings (capturing high-level linguistic content). The implementation is contained within `src/vae.cpp` and `src/vae.h`, leveraging the `ggml` tensor library for high-performance inference.

## AudioVAEEncoder Architecture

The `AudioVAEEncoder` is a hierarchical neural network optimized for CPU inference. It utilizes a combination of 1D convolutions for downsampling and ConvNeXt blocks for feature mixing.

### Model Structure and Downsampling
The encoder consists of 7 downsampling stages and 7 corresponding processing stages [src/vae.cpp:242-246](). 
*   **Downsampling**: Each stage reduces the temporal resolution using 1D convolutions with specific strides [src/vae.cpp:243]().
*   **ConvNeXt Blocks**: These blocks serve as the primary mixer and Feed-Forward Network (FFN) components. Each block consists of a depthwise convolution (Mixer), RMS normalization, and a two-layer linear FFN with GELU (or ReLU in I8_S mode) activation [src/vae.cpp:172-234]().

### Connector and Dual Outputs
The model branches at the end through a "connector" layer to produce two outputs:
1.  **Acoustic Output**: High-dimensional features representing the acoustic signal.
2.  **Semantic Output**: Features representing the semantic content, typically passed to the Language Model [src/vae.cpp:323-333]().

### Architectural Mapping: Code to Logic
The following diagram bridges the conceptual VAE architecture with the C++ implementation entities.

**VAE Architecture to Code Entity Map**
```mermaid
graph TD
    subgraph "Logic Space"
        Input["Raw Audio (24kHz)"]
        Down["Temporal Downsampling (7 Stages)"]
        Mix["Feature Mixing (ConvNeXt)"]
        Split["Output Connector"]
    end

    subgraph "Code Entity Space (src/vae.cpp)"
        AVAE["struct AudioVAEEncoder"]
        CXB["struct ConvNeXtBlock"]
        GConv["ggml_nn_conv_1d"]
        GLinear["ggml_nn_linear"]
        GDown["AudioVAEEncoder::downsample_strides"]
    end

    Input --> AVAE
    AVAE --> GDown
    GDown --> Down
    Down --> CXB
    CXB --> Mix
    Mix --> GConv
    Mix --> GLinear
    Split --> AVAE
```
Sources: [src/vae.cpp:172-234](), [src/vae.cpp:240-246](), [src/vae.cpp:323-333]()

---

## C-Style Public API

The VAE subsystem exposes a stable C-style API in `vae.h` to facilitate integration with the ASR inference pipeline and potential foreign function interfaces (FFI).

### Lifecycle Management
*   `vae_load_model_from_file`: Loads the GGUF model file into memory and initializes the `vae_model_t` handle [src/vae.h:35-37]().
*   `vae_new_context_with_model`: Creates an execution context (`vae_context_t`) for a specific model, allowing for thread-safe inference [src/vae.h:43-45]().
*   `vae_free`: Releases context and model resources [src/vae.h:48]().

### Inference Functions
The API provides dedicated functions for acoustic and semantic encoding, with optional timing metrics:
*   `vae_encode_acoustic`: Encodes audio into acoustic features [src/vae.h:59-63]().
*   `vae_encode_semantic`: Encodes audio into semantic features [src/vae.h:70-74]().
*   `vae_encode_semantic_with_timing`: Same as above but populates an `inference_time_ms` parameter [src/vae.h:95-100]().

Sources: [src/vae.h:12-100]()

---

## Dual-Path Execution: I8_S vs. F32

VibeASR.cpp implements a dual-path execution strategy within `src/vae.cpp`. The engine dynamically switches logic based on whether the loaded tensors are `GGML_TYPE_I8_S` (quantized INT8) or `GGML_TYPE_F32` (floating point).

| Component | I8_S Path (Quantized) | F32 Path (Standard) |
| :--- | :--- | :--- |
| **Normalization** | `ggml_rms_norm_scaled` (fused) | `ggml_rms_norm` + `ggml_mul` |
| **Linear Layer** | `ggml_mul_mat_add` (fused bias) | `ggml_mul_mat` + `ggml_add` |
| **Activation** | `ReLU` (fused in linear) | `GELU` |
| **Convolution** | `ggml_im2col_asym` + `ggml_mul_mat_add` | `ggml_conv_1d` |
| **Residuals** | `ggml_add_scaled` | `ggml_mul` + `ggml_add` |

Sources: [src/vae.cpp:25-32](), [src/vae.cpp:50-58](), [src/vae.cpp:80-88](), [src/vae.cpp:106-124](), [src/vae.cpp:204-210]()

---

## GGUF Weight Loading and Graph Construction

The VAE implementation uses the GGUF format to load model weights. Tensors are identified by specific naming conventions (e.g., `acoustic.encoder.stages.0.0.mixer.norm.weight`).

### Weight Loading Process
1.  **Context Initialization**: A `ggml_context` is created to hold tensor metadata [src/vae.cpp:430]().
2.  **Tensor Mapping**: The loader iterates through the GGUF file, mapping tensor names to the internal `AudioVAEEncoder` structure [src/vae.cpp:440-500]().
3.  **Metadata Extraction**: Parameters like `vae.acoustic.output_dim` and `vae.semantic.output_dim` are read from GGUF metadata [src/vae.cpp:410-420]().

### Inference Graph Execution
When an encoding function is called, the system constructs a `ggml_cgraph` (computation graph).

**Inference Execution Flow**
```mermaid
graph LR
    subgraph "API Entry"
        E["vae_encode_semantic"]
    end

    subgraph "Graph Construction (src/vae.cpp)"
        INIT["ggml_new_graph"]
        PREP["AudioVAEEncoder::forward"]
        OP1["ggml_nn_conv_1d"]
        OP2["ConvNeXtBlock::forward"]
        CONN["AudioVAEEncoder::connector"]
    end

    subgraph "GGML Backend"
        ALLOC["ggml_allocr_alloc_graph"]
        EXEC["ggml_backend_graph_compute"]
    end

    E --> INIT
    INIT --> PREP
    PREP --> OP1
    OP1 --> OP2
    OP2 --> CONN
    CONN --> ALLOC
    ALLOC --> EXEC
```

### SIMD Optimization
The I8_S path is specifically designed to trigger optimized SIMD kernels. For example, in `ggml_nn_conv_1d`, the operation is transformed into a matrix multiplication via `im2col` to utilize the `I8_S MAD` (Multiply-Add) kernels defined in `ggml-vae-i8_s-mad.h` [src/vae.cpp:106-114](). Parallelization is controlled via `VAE_ACT_PARALLEL` and block size definitions in `include/vae-config.h` [include/vae-config.h:1-22]().

Sources: [src/vae.cpp:106-114](), [src/vae.cpp:340-360](), [src/vae.cpp:410-500](), [include/vae-config.h:1-22]()

---

# Page: VAE SIMD Kernels (I8_S MAD)

# VAE SIMD Kernels (I8_S MAD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-vae-i8_s-mad.h](include/ggml-vae-i8_s-mad.h)
- [include/vae-config.h](include/vae-config.h)
- [src/ggml-vae-i8_s-mad.cpp](src/ggml-vae-i8_s-mad.cpp)

</details>



The **VAE SIMD Kernels** subsystem provides high-performance `INT8 × INT8` dot-product implementations specifically optimized for the Variational Autoencoder (VAE) component of VibeASR.cpp. These kernels are declared in `include/ggml-vae-i8_s-mad.h` and implemented in `src/ggml-vae-i8_s-mad.cpp`. They utilize specialized SIMD instructions (AVX2/VNNI on x86, NEON/DotProd on ARM) to achieve high-throughput matrix-vector and matrix-matrix multiplications required for real-time acoustic and semantic encoding.

## Implementation Strategy and Block Sizes

The kernels operate on quantized `int8_t` data. The block size `QK_I8_S` defines the granularity of SIMD processing and varies by architecture to match native register widths.

| Architecture | `QK_I8_S` | Rationale |
| :--- | :--- | :--- |
| **x86 (AVX/AVX2)** | 32 | Matches the 256-bit width of YMM registers (32 bytes). |
| **ARM (NEON)** | 8 | Optimized for 64-bit/128-bit vector loads and `vdot` instructions. |
| **Fallback** | 32 | Default block size for generic implementations. |

Sources: [src/ggml-vae-i8_s-mad.cpp:11-17](), [include/ggml-vae-i8_s-mad.h:12-13]()

### Parallelization Configurations
The system employs two primary parallelization strategies controlled by `VAE_ACT_PARALLEL` in `include/vae-config.h`. This configuration determines how the matrix multiplication is tiled to maximize cache locality and register reuse.

*   **VAE_ACT_PARALLEL (Defined):** Optimized for wide activation matrices (processing 16 columns simultaneously).
*   **Default:** Optimized for tall activation matrices (processing 16 rows simultaneously).

Sources: [include/vae-config.h:1-22]()

## Data Flow and Code Entity Mapping

The following diagrams illustrate how the high-level VAE encoding process interacts with the low-level SIMD kernels.

### VAE Kernel Dispatch Logic
This diagram shows how `ggml_vec_dot_i8_i8` acts as a dispatcher to specialized kernels based on matrix dimensions and architecture.

```mermaid
graph TD
    subgraph "Public API (include/ggml-vae-i8_s-mad.h)"
        DISPATCH["ggml_vec_dot_i8_i8"]
    end

    subgraph "Internal Dispatch Logic (src/ggml-vae-i8_s-mad.cpp)"
        DISPATCH --> COND{Matrix Shape?}
        COND -- "1x1 / Generic" --> K1X1["ggml_vec_dot_i8_i8_1x1"]
        COND -- "1xN Parallel" --> K1XN["ggml_vec_dot_i8_i8_1xN"]
        COND -- "Nx1 Parallel" --> KNX1["ggml_vec_dot_i8_i8_Nx1"]
        
        COND -- "Small Matrix n=4, col=8" --> K_N4C8["ggml_vec_dot_i8_i8_n4_col8"]
        COND -- "Small Matrix n=8, col=4" --> K_N8C4["ggml_vec_dot_i8_i8_n8_col4"]
    end

    subgraph "Hardware SIMD Path"
        K1X1 --> AVX["AVX2: _mm256_maddubs_epi16"]
        K1X1 --> NEON["NEON: vdot_s32 / vmlal_s8"]
    end
```
Sources: [src/ggml-vae-i8_s-mad.cpp:30-171](), [src/ggml-vae-i8_s-mad.cpp:1063-1110]()

### SIMD Data Processing Flow (AVX2 Path)
This diagram maps the natural language concept of "Multiply-Accumulate" to specific SIMD intrinsics used in the `1x1` kernel.

```mermaid
graph LR
    subgraph "Input Buffers"
        VX["vx (int8_t weight)"]
        VY["vy (int8_t input)"]
    end

    subgraph "Processing (src/ggml-vae-i8_s-mad.cpp)"
        LOAD["_mm256_loadu_si256"]
        SIGN["_mm256_sign_epi8"]
        MADD["_mm256_maddubs_epi16"]
        ACCUM["_mm256_add_epi32"]
    end

    VX --> LOAD
    VY --> LOAD
    LOAD --> SIGN
    SIGN --> MADD
    MADD --> ACCUM
    ACCUM --> RESULT["s (int32_t output)"]
```
Sources: [src/ggml-vae-i8_s-mad.cpp:53-65]()

## Key Kernel Variants

### 1. General Dispatcher: `ggml_vec_dot_i8_i8`
The primary entry point for INT8 dot products. It calculates `s = vx · vy`. To prevent overflow, the accumulation is performed in `int32_t`.
*   **Function:** `ggml_vec_dot_i8_i8(int n, int32_t * s, size_t bs, const void * vx, size_t bx, const void * vy, size_t by, int nrc)`
*   **Logic:** It checks the number of rows `nrc` and the parallel configuration to decide between `1xN`, `Nx1`, or `1x1` variants.

Sources: [include/ggml-vae-i8_s-mad.h:13](), [src/ggml-vae-i8_s-mad.cpp:1063-1110]()

### 2. Specialized Small-Matrix Kernels
The VAE architecture contains specific convolution layers with small channel counts. The library provides hand-optimized kernels for these specific shapes to avoid loop overhead and maximize register usage.

| Function | n (Width) | Columns | Optimization |
| :--- | :--- | :--- | :--- |
| `ggml_vec_dot_i8_i8_n4_col8` | 4 | 8 | Processes 8 columns of width 4 simultaneously. |
| `ggml_vec_dot_i8_i8_n8_col4` | 8 | 4 | Processes 4 columns of width 8 simultaneously. |
| `ggml_vec_dot_i8_i8_n16_col2`| 16 | 2 | Processes 2 columns of width 16 simultaneously. |
| `ggml_vec_dot_i8_i8_batch_n8`| 8 | Variable | Depthwise convolution kernel for `n=8`. |

Sources: [include/ggml-vae-i8_s-mad.h:15-69](), [src/ggml-vae-i8_s-mad.cpp:663-718]()

### 3. Parallel Kernel Variants
These kernels are used when `nrc > 1`, allowing the CPU to process multiple rows or columns of the matrix in a single pass, reducing the number of loads from the shared vector.

*   **`ggml_vec_dot_i8_i8_1xN`**: Processes one weight row against `N` input columns.
*   **`ggml_vec_dot_i8_i8_Nx1`**: Processes `N` weight rows against one input column.

Sources: [src/ggml-vae-i8_s-mad.cpp:173-195](), [src/ggml-vae-i8_s-mad.cpp:419-440]()

## Hardware-Specific Implementations

### x86_64 (AVX2 / SSSE3)
The x86 path uses `_mm256_maddubs_epi16` for the core multiply-add operation. This instruction is particularly efficient as it handles signed/unsigned byte multiplication and horizontal addition into 16-bit integers in one step.
*   **Overflow Protection**: Intermediate 16-bit sums are periodically accumulated into 32-bit registers using `_mm256_madd_epi16` with a constant `1` vector.
*   **Horizontal Sum**: Uses `hsum_i32_8` to extract the final scalar result from the 256-bit accumulator.

Sources: [src/ggml-vae-i8_s-mad.cpp:21-27](), [src/ggml-vae-i8_s-mad.cpp:58-65]()

### ARM NEON
The ARM path utilizes the `DotProd` extension if available (`__ARM_FEATURE_DOTPROD`).
*   **With DotProd**: Uses `vdot_s32` to perform four byte-multiplications and accumulate into a 32-bit lane in a single cycle.
*   **Without DotProd**: Falls back to `vmlal_s8` (Multiply-Accumulate Long), which promotes `int8` to `int16` before accumulation.

Sources: [src/ggml-vae-i8_s-mad.cpp:108-128]()

## Configuration and Tuning

The `VAE_ACT_PARALLEL` macro in `vae-config.h` is the primary tuning knob for these kernels.

```cpp
#define VAE_ACT_PARALLEL
#if defined(VAE_ACT_PARALLEL)
    #define VAE_ROW_BLOCK_SIZE 4
    #define VAE_COL_BLOCK_SIZE 16
    #define VAE_PARALLEL_SIZE 4
#else
    #define VAE_ROW_BLOCK_SIZE 16
    #define VAE_COL_BLOCK_SIZE 4
    #define VAE_PARALLEL_SIZE 4
#endif
```
*   **`VAE_ROW_BLOCK_SIZE`**: Number of rows processed in a single SIMD tile.
*   **`VAE_COL_BLOCK_SIZE`**: Number of columns processed in a single SIMD tile.
*   **`VAE_PARALLEL_SIZE`**: The unrolling factor for the main loop in `1xN` and `Nx1` kernels.

Sources: [include/vae-config.h:1-11]()

---

# Page: Language Model Decoder

# Language Model Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/asr_infer.cpp](demo/asr_infer.cpp)
- [include/lm-config.h](include/lm-config.h)
- [src/ggml-lm-mad.cpp](src/ggml-lm-mad.cpp)

</details>



The Language Model (LM) decoder subsystem serves as the autoregressive engine of VibeASR.cpp, responsible for translating fused multimodal embeddings into natural language text. It utilizes a **Qwen2.5-1.5B** backbone optimized with **BitNet** ternary quantization (1.58-bit). This subsystem is built upon a customized fork of `llama.cpp`, specifically extended with specialized SIMD kernels to handle ternary weights without the overhead of lookup tables.

### Architecture Overview

The LM decoder integrates into the broader inference pipeline by receiving a sequence of fused embeddings (acoustic + semantic) from the VAE and generating text tokens. The integration is characterized by a segmented prefill strategy that allows raw float32 embeddings to be injected directly into the KV cache alongside standard text tokens.

#### Multimodal Logic Flow
The following diagram illustrates how the LM decoder bridges the gap between the raw tensor operations and the high-level ASR task.

**LM Integration Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["asr_params (demo/asr_infer.cpp)"] -- "Configuration" --> B["llama_context"]
        C["Prompt Templates (utils/prompt_builder.h)"] -- "im_start/speech_start" --> D["llama_batch"]
    end

    subgraph "Code Entity Space"
        D -- "prefill_segmented()" --> E["llama_decode()"]
        E -- "ggml_graph_compute()" --> F["ggml_vec_dot_i2_i8_s (src/ggml-lm-mad.cpp)"]
        F -- "Ternary Weights (0, 1, 2)" --> G["BitNet Linear Layers"]
    end

    subgraph "Hardware Execution"
        G -- "AVX2/NEON SIMD" --> H["CPU Registers"]
    end
```
Sources: [demo/asr_infer.cpp:33-51](), [utils/prompt_builder.h:132-150](), [src/ggml-lm-mad.cpp:186-200]()

---

### Core Subcomponents

The LM decoder subsystem is divided into three primary functional areas, each detailed in its respective child page.

#### 1. SIMD Optimization (I2_S MAD)
To achieve high Real-Time Factor (RTF) on commodity CPUs, VibeASR.cpp implements a custom quantization type `GGML_TYPE_I2_S`. Unlike standard `llama.cpp` quants, this is designed for BitNet's ternary weights $\{-1, 0, 1\}$, mapped to internal values $\{0, 1, 2\}$ [src/ggml-lm-mad.cpp:107-113](). The subsystem features high-performance Multiply-Accumulate (MAD) kernels that unpack 2-bit weights into 8-bit registers for SIMD processing.

*   **Key Features**: AVX2 and ARM NEON implementations, `QK_I2_S` block sizes (64 or 128), and parallelized row/column block processing [src/ggml-lm-mad.cpp:10-18]().
*   **For details, see: [LM SIMD Kernels (I2_S MAD)](#4.1)**

#### 2. Prompt Construction and Embedding Bridge
The LM does not process audio directly; instead, it consumes a "speech prompt" where acoustic and semantic features from the VAE are fused and wrapped in Qwen2.5 chat tokens (e.g., `<|im_start|>`, `<|speech_start|>`) [utils/prompt_builder.h:18-25](). A specialized `prefill_segmented` function handles the injection of these non-textual embeddings into the `llama_batch` structure [utils/prompt_builder.h:132-140]().

*   **Key Features**: Chat-template formatting, acoustic-semantic fusion logic, and KV-cache management for multimodal sequences.
*   **For details, see: [Prompt Construction and Multimodal Prefill](#4.2)**

#### 3. llama.cpp Backend Integration
VibeASR.cpp leverages a modified `llama.cpp` backend. It disables heavy dependencies like Metal or CUDA by default to maintain a small footprint, focusing on the BitNet-specific CPU path. The integration includes a `ggml-bitnet-stub.cpp` to interface the specialized kernels with the standard GGML graph execution [src/ggml-lm-mad.cpp:5-6]().

*   **Key Features**: `BITNET_ARM_TL1` / `BITNET_X86_TL2` build flags, GGUF metadata handling for BitNet models, and thread-pool configuration via `n_threads` [demo/asr_infer.cpp:40-42]().
*   **For details, see: [BitNet Integration and llama.cpp Backend](#4.3)**

---

### Data Layout and Quantization

The LM weights are stored in a hybrid format within the GGUF file. While the majority of the transformer blocks use the 2-bit `I2_S` format, critical layers (like the output head) may use higher precision (e.g., `Q6_K`) to maintain accuracy.

**Ternary Mapping Table**
| Weight Value | Internal Encoding | `quantize_i2_s` Logic |
| :--- | :--- | :--- |
| -1 | 0 | `(src[i] * scale) < 0` |
| 0 | 1 | `fabs(src[i]) < 1e-6` |
| 1 | 2 | `(src[i] * scale) > 0` |

Sources: [src/ggml-lm-mad.cpp:107-113](), [src/ggml-lm-mad.cpp:133-134]()

### System Interaction
The following diagram maps the code entities involved in the transition from the VAE output to the LM input.

**Multimodal Prefill Entity Mapping**
```mermaid
graph LR
    subgraph "VAE Output"
        VA["vae_encode_acoustic()"]
        VS["vae_encode_semantic()"]
    end

    subgraph "Bridge (utils/prompt_builder.h)"
        FE["build_speech_embeddings()"]
        BP["build_prompt()"]
    end

    subgraph "LM Input (llama.h)"
        LB["llama_batch"]
        LD["llama_decode()"]
    end

    VA --> FE
    VS --> FE
    FE -- "float* embeddings" --> LB
    BP -- "token_id* tokens" --> LB
    LB --> LD
```
Sources: [demo/asr_infer.cpp:210-245](), [utils/prompt_builder.h:100-130](), [utils/prompt_builder.h:150-180]()

---

# Page: LM SIMD Kernels (I2_S MAD)

# LM SIMD Kernels (I2_S MAD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/lm-config.h](include/lm-config.h)
- [src/ggml-lm-mad.cpp](src/ggml-lm-mad.cpp)

</details>



This page documents the high-performance SIMD kernels implemented in `src/ggml-lm-mad.cpp` for the Language Model (LM) decoder. These kernels are specifically designed for **2-bit quantized weights** (I2_S) interacting with **8-bit quantized activations** (I8_S). This architecture is optimized for the BitNet 1.58b backbone used in VibeASR.cpp, focusing on minimizing memory bandwidth and maximizing Multiply-Accumulate (MAD) throughput on commodity CPUs.

## Quantization and Encoding Strategy

The I2_S format utilizes a ternary weight encoding system. Instead of traditional linear quantization, it maps weights to three possible states, which are then packed into 2-bit representations.

### Ternary Weight Mapping
The `quantize_i2_s` function converts floating-point source tensors into this 2-bit format. The mapping follows a simple threshold logic:
*   **Value ~0**: Mapped to `1`.
*   **Value > 0**: Mapped to `2`.
*   **Value < 0**: Mapped to `0`.

This mapping is implemented in `quantize_i2_s` [src/ggml-lm-mad.cpp:67-73](). The routine also calculates a global scale factor `i2_scale` based on the maximum absolute value in the row [src/ggml-lm-mad.cpp:60-64]().

### Data Packing and Block Sizes
The packing layout varies by hardware architecture to align with SIMD register widths:
*   **x86 (AVX2/AVX512)**: Uses a block size `QK_I2_S` of **128** [src/ggml-lm-mad.cpp:11]().
*   **ARM NEON**: Uses a block size `QK_I2_S` of **64** [src/ggml-lm-mad.cpp:13]().

In the packed format, four 2-bit values are stored within a single byte. The `quantize_i2_s` routine handles this bit-shifting and OR-masking to ensure optimal memory alignment for subsequent dot-product operations [src/ggml-lm-mad.cpp:79-86]().

**Sources:** [src/ggml-lm-mad.cpp:53-93](), [src/ggml-lm-mad.cpp:10-14]()

---

## Dot-Product Dispatcher: `ggml_vec_dot_i2_i8_s`

The primary entry point for matrix-vector and matrix-matrix operations is the `ggml_vec_dot_i2_i8_s` dispatcher. It selects the most efficient kernel variant based on the shape of the input tensors (1x1, 1xN, or Nx1).

### Kernel Variants
| Variant | Function Name | Usage Scenario |
| :--- | :--- | :--- |
| **1x1** | `ggml_vec_dot_i2_i8_s_1x1` | Standard vector-vector dot product. |
| **1xN** | `ggml_vec_dot_i2_i8_s_1xn` | Single row of weights against multiple activation columns (Prefill). |
| **Nx1** | `ggml_vec_dot_i2_i8_s_nx1` | Multiple weight rows against a single activation column (Decoding). |

### Data Flow: Natural Language to Code Entities
The following diagram illustrates how the logical dot-product operation maps to specific SIMD implementations and configuration constants.

**Logical Dot-Product Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["2-bit Weights"] 
        B["8-bit Activations"]
        C["Dot Product"]
    end

    subgraph "Code Entities (src/ggml-lm-mad.cpp)"
        A --> I2S["GGML_TYPE_I2_S"]
        B --> I8S["GGML_TYPE_I8_S"]
        C --> DISPATCH["ggml_vec_dot_i2_i8_s"]
        
        DISPATCH --> K1["ggml_vec_dot_i2_i8_s_1x1"]
        DISPATCH --> K2["ggml_vec_dot_i2_i8_s_1xn"]
        DISPATCH --> K3["ggml_vec_dot_i2_i8_s_nx1"]
    end

    subgraph "Hardware Acceleration"
        K1 --> AVX["AVX2 Bit-Unpacking"]
        K1 --> NEON["ARM NEON Fallback"]
    end
```

**Sources:** [src/ggml-lm-mad.cpp:186-187](), [src/ggml-lm-mad.cpp:468-470](), [src/ggml-lm-mad.cpp:848-850]()

---

## SIMD Implementation Details

### AVX2 Bit-Unpacking Logic
For x86 architectures, the kernels utilize AVX2 intrinsics to unpack 2-bit weights into 8-bit integers for multiplication. The process involves:
1.  Loading 256-bit vectors of packed weights.
2.  Using `_mm256_srli_epi16` to shift bits into position [src/ggml-lm-mad.cpp:211-214]().
3.  Applying a mask `0x03` via `_mm256_and_si256` to isolate the 2-bit values [src/ggml-lm-mad.cpp:215-218]().
4.  Subtracting a bias (typically `1`) to transform the `0, 1, 2` encoding back to `-1, 0, 1` for the MAD operation [src/ggml-lm-mad.cpp:226-229]().

### ARM NEON Fallback
On ARM platforms, the implementation uses NEON intrinsics. Due to the lack of a native 2-bit dot product, the code performs manual bit extraction and uses `vaddq_s32` to accumulate results. The `I2S_Y_BASE` macro is used to calculate the memory offset for the Y-tensor groups [src/ggml-lm-mad.cpp:17-18]().

### Horizontal Summation
After the SIMD accumulation, the kernels perform a horizontal sum to produce the final scalar result. On AVX2, this is handled by `hsum_i32_8`, which uses a sequence of extracts and adds to reduce a `__m256i` vector to a single integer [src/ggml-lm-mad.cpp:23-29]().

**Sources:** [src/ggml-lm-mad.cpp:21-29](), [src/ggml-lm-mad.cpp:210-230](), [src/ggml-lm-mad.cpp:16-19]()

---

## Parallelization Configuration

The behavior of the kernels is heavily influenced by the `ACT_PARALLEL` macro defined in `include/lm-config.h`.

### Parallel Execution Flow
The system employs a block-based parallelization strategy to maximize cache locality.

**Parallel Execution Strategy**
```mermaid
graph LR
    subgraph "Configuration (include/lm-config.h)"
        CONF["ACT_PARALLEL"]
        RS["ROW_BLOCK_SIZE: 4"]
        CS["COL_BLOCK_SIZE: 32"]
        PS["PARALLEL_SIZE: 4"]
    end

    subgraph "Execution Path"
        direction TB
        START["quantize_i2_s"] --> |"if ACT_PARALLEL"| P_PATH["Parallel Row Packing"]
        START --> |"else"| S_PATH["Serial 1x4 Packing"]
    end

    CONF --> RS
    CONF --> CS
    CONF --> PS
```

### Configuration Parameters
| Parameter | Value (AVX2/NEON) | Description |
| :--- | :--- | :--- |
| `ROW_BLOCK_SIZE` | 4 | Number of rows processed in a single SIMD block when `ACT_PARALLEL` is enabled [include/lm-config.h:4](). |
| `COL_BLOCK_SIZE` | 32 | Number of columns processed per block [include/lm-config.h:5](). |
| `PARALLEL_SIZE` | 4 | Degree of loop unrolling/parallelism within the kernel [include/lm-config.h:6](). |

When `ACT_PARALLEL` is active, `quantize_i2_s` switches to a specific memory layout optimized for multi-threaded activation processing [src/ggml-lm-mad.cpp:55-93](). If disabled, it defaults to a `1x4` row-major packing [src/ggml-lm-mad.cpp:95-143]().

**Sources:** [include/lm-config.h:1-11](), [src/ggml-lm-mad.cpp:55-144]()

---

# Page: Prompt Construction and Multimodal Prefill

# Prompt Construction and Multimodal Prefill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/asr_infer.cpp](demo/asr_infer.cpp)
- [src/asr_server.cpp](src/asr_server.cpp)
- [utils/prompt_builder.h](utils/prompt_builder.h)

</details>



This page documents the multimodal integration layer of VibeASR.cpp, primarily implemented in `utils/prompt_builder.h`. It details how raw audio features from the VAE are fused with text tokens to form a coherent input for the Qwen2.5-BitNet language model.

## Multimodal Prompt Layout

VibeASR.cpp utilizes a specific chat-template structure to communicate audio data to the LLM. The prompt follows the Qwen2.5 chat format but injects a sequence of `<|speech_pad|>` tokens as placeholders for the actual acoustic and semantic embeddings.

### Token ID Mapping
Because GGUF conversion can sometimes alter special token IDs, `prompt_builder::build_prompt` uses the canonical token IDs from the VibeVoice training configuration to ensure the embeddings align with the trained weights [utils/prompt_builder.h:124-140]():

| Token | ID | Role |
| :--- | :--- | :--- |
| `<|im_start|>` | 151644 | Starts a chat role block (system/user/assistant). |
| `<|im_end|>` | 151645 | Ends a chat role block. |
| `<|speech_start|>` | 151646 | Marks the beginning of audio features. |
| `<|speech_end|>` | 151647 | Marks the end of audio features. |
| `<|speech_pad|>` | 151648 | Placeholder token replaced by VAE embeddings. |

### Template Structure
The constructed sequence mimics the Python `apply_chat_template` logic [utils/prompt_builder.h:7-17]():

1.  **System Block**: `<|im_start|>system\nYou are a helpful assistant...<|im_end|>\n`
2.  **User Block**: `<|im_start|>user\n<|speech_start|>` + **N** x `<|speech_pad|>` + `<|speech_end|>\n{Instruction}<|im_end|>\n`
3.  **Assistant Start**: `<|im_start|>assistant\n` (Note: In inference, the model generates this via the `assistant_prefix` [utils/prompt_builder.h:207-210]()).

Sources: [utils/prompt_builder.h:7-17](), [utils/prompt_builder.h:124-140](), [utils/prompt_builder.h:207-210]()

## Embedding Fusion

The `prompt_builder::build_speech_embeddings` function is responsible for merging the two streams of data produced by the VAE (Acoustic and Semantic) into a single feature vector that the Language Model can process.

### Fusion Logic
The fusion is a simple concatenation of the two feature vectors at each time step. If the VAE produces $N$ frames of audio features:
- **Acoustic Features**: $N \times D_{acoustic}$ (typically 512)
- **Semantic Features**: $N \times D_{semantic}$ (typically 1024)
- **Fused Embeddings**: $N \times (D_{acoustic} + D_{semantic})$ (total 1536)

The code iterates through the frames and copies the semantic features followed by the acoustic features into a flat buffer [utils/prompt_builder.h:234-245]().

### Diagram: VAE to LM Data Flow
This diagram illustrates how the `prompt_builder` bridges the `vae_context` and the `llama_context`.

```mermaid
graph TD
    subgraph "Audio Encoding (vae.cpp)"
        A["audio_samples"] --> B["vae_encode_acoustic"]
        A --> C["vae_encode_semantic"]
        B --> D["acoustic_features (std::vector<float>)"]
        C --> E["semantic_features (std::vector<float>)"]
    end

    subgraph "Embedding Fusion (prompt_builder.h)"
        D --> F["build_speech_embeddings"]
        E --> F
        F --> G["fused_speech_embeddings (N x 1536)"]
    end

    subgraph "LM Prefill (asr_infer.cpp / prompt_builder.h)"
        H["build_prompt"] --> I["PromptTokens.tokens"]
        G --> J["prefill_segmented"]
        I --> J
        J --> K["llama_decode (KV Cache)"]
    end

    style F stroke-width:2px
    style J stroke-width:2px
```
Sources: [utils/prompt_builder.h:234-245](), [demo/asr_infer.cpp:249-278](), [src/asr_server.cpp:157-185]()

## Segmented Prefill

Standard LLM inference involves passing token IDs to `llama_decode`. However, VibeASR.cpp must inject continuous floating-point embeddings (the fused VAE features) directly into the model's sequence. This is achieved via `prompt_builder::prefill_segmented`.

### Prefill Strategy
The prefill is split into three distinct segments to handle the multimodal nature of the input [utils/prompt_builder.h:255-320]():

1.  **Segment 1 (Prefix Tokens)**: Tokens from the start of the prompt up to the first `<|speech_pad|>`. These are processed using standard token embeddings via `llama_batch_add` [utils/prompt_builder.h:284-290]().
2.  **Segment 2 (Speech Embeddings)**: The fused VAE embeddings are injected. Instead of token IDs, the raw `float*` pointer is passed to the batch, and `batch.token` is set to `-1` to indicate custom embeddings [utils/prompt_builder.h:293-305]().
3.  **Segment 3 (Suffix Tokens)**: The remaining text tokens (instructions, context, assistant header) are processed as standard tokens [utils/prompt_builder.h:308-316]().

### Implementation Details
The `prefill_segmented` function manages the `llama_batch` lifecycle, ensuring that the `n_past` (KV cache offset) is correctly incremented across the three segments [utils/prompt_builder.h:276-320]().

| Function | File | Description |
| :--- | :--- | :--- |
| `build_prompt` | `utils/prompt_builder.h` | Calculates `vae_tok_len` and assembles the `PromptTokens` struct [utils/prompt_builder.h:111-215](). |
| `build_speech_embeddings` | `utils/prompt_builder.h` | Concatenates acoustic and semantic vectors [utils/prompt_builder.h:225-247](). |
| `prefill_segmented` | `utils/prompt_builder.h` | Orchestrates the 3-part `llama_decode` sequence [utils/prompt_builder.h:255-320](). |

### Diagram: Segmented Prefill Logic
This diagram associates the logical segments with the `llama_batch` entity used in the code.

```mermaid
sequenceDiagram
    participant PB as prompt_builder::prefill_segmented
    participant LB as llama_batch (Entity)
    participant LC as llama_decode (Function)

    Note over PB, LC: Segment 1: Text Prefix
    PB->>LB: llama_batch_add(tokens[0...speech_pad_start])
    PB->>LC: llama_decode(ctx, batch)
    
    Note over PB, LC: Segment 2: Multimodal VAE Features
    PB->>LB: batch.embd = fused_speech_embeddings
    PB->>LB: batch.token = -1
    PB->>LC: llama_decode(ctx, batch)

    Note over PB, LC: Segment 3: Text Suffix
    PB->>LB: llama_batch_add(tokens[speech_pad_end...])
    PB->>LC: llama_decode(ctx, batch)
```
Sources: [utils/prompt_builder.h:255-320](), [demo/asr_infer.cpp:305-316]()

## Prompt Customization
The `build_prompt` function supports two output formats via the `prompt_format` argument [utils/prompt_builder.h:159-173]():

-   **"text"**: Optimized for the 1.5B BitNet model. It produces plain text transcriptions and includes audio duration in the user prompt [utils/prompt_builder.h:169-170]().
-   **"json"**: Used for models that output structured data. It appends instructions to include specific keys: `Start`, `End`, `Speaker`, and `Content` [utils/prompt_builder.h:167-168]().

Additionally, `context_info` can be passed to inject "hotwords" or domain-specific terminology into the prompt to bias the model toward correct transcriptions of technical terms [utils/prompt_builder.h:176-184]().

Sources: [utils/prompt_builder.h:116-117](), [utils/prompt_builder.h:159-184]()

---

# Page: BitNet Integration and llama.cpp Backend

# BitNet Integration and llama.cpp Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/ggml-bitnet.h](include/ggml-bitnet.h)
- [src/ggml-bitnet-stub.cpp](src/ggml-bitnet-stub.cpp)

</details>



This page details how VibeASR.cpp integrates with the `llama.cpp` ecosystem to support BitNet-based Language Model (LM) inference. The system leverages a customized backend within the `3rdparty/llama.cpp` submodule, specifically optimized for 2-bit (I2_S) ternary quantization using Multiply-Accumulate (MAD) paths rather than Look-Up Table (LUT) transformations.

## Integration Architecture

VibeASR.cpp utilizes `llama.cpp` as its primary engine for autoregressive decoding. The integration is managed through CMake, which links the `asr_infer` and `asr_stream_server` targets against the `llama` and `common` libraries provided by the submodule [CMakeLists.txt:62-66](), [CMakeLists.txt:90-94]().

### Backend Configuration

The build system explicitly disables hardware acceleration backends that are incompatible with the custom I2_S kernels or unnecessary for the target CPU-only commodity hardware profile:
*   **GGML_METAL**: Disabled [CMakeLists.txt:41]().
*   **GGML_BLAS**: Disabled [CMakeLists.txt:42]().

This ensures that the `ggml` graph execution defaults to the optimized SIMD kernels implemented in `src/ggml-lm-mad.cpp`.

### BitNet Build Flags

The project provides specific flags to toggle BitNet-specific optimization paths within the `ggml` infrastructure:
*   `BITNET_ARM_TL1`: Enables optimizations for ARM platforms [CMakeLists.txt:15]().
*   `BITNET_X86_TL2`: Enables optimizations for x86 platforms [CMakeLists.txt:16]().

These flags are propagated to the compiler as `GGML_BITNET_ARM_TL1` and `GGML_BITNET_X86_TL2` [CMakeLists.txt:28-33]().

## BitNet Stub and LUT Path Avoidance

A key architectural decision in VibeASR.cpp is the preference for the **I2_S MAD (Multiply-Accumulate)** path over the traditional BitNet **LUT (Look-Up Table)** path. 

### Implementation Logic
The file `src/ggml-bitnet-stub.cpp` provides a stub implementation for the BitNet interface required by some variants of the `llama.cpp` backend.

*   **Function**: `ggml_bitnet_transform_tensor` [src/ggml-bitnet-stub.cpp:8-11]().
*   **Behavior**: This function is a `no-op`. It exists to satisfy the linker when `GGML_BITNET_ARM_TL1` or `GGML_BITNET_X86_TL2` are enabled, but it performs no data transformation [src/ggml-bitnet-stub.cpp:1-3]().
*   **Rationale**: VibeASR.cpp relies on direct SIMD dot-product kernels (MAD) for I2_S quantized tensors. The LUT transform path, which typically pre-computes results for ternary weights, is bypassed to maintain a leaner memory profile and utilize the highly optimized MAD kernels described in section 4.1.

### Bridge Diagram: Integration Interface

The following diagram illustrates how the VibeASR.cpp source interacts with the `llama.cpp` submodule and the BitNet interface.

"BitNet Integration and Backend Bridge"
```mermaid
graph TD
    subgraph "VibeASR.cpp (src/)"
        A["asr_infer.cpp"] -- "calls" --> B["llama.h API"]
        C["ggml-bitnet-stub.cpp"] -- "implements" --> D["ggml_bitnet_transform_tensor"]
    end

    subgraph "llama.cpp Submodule (3rdparty/llama.cpp)"
        B -- "executes graph" --> E["ggml.c"]
        E -- "optional hook" --> D
    end

    subgraph "Interface (include/)"
        F["ggml-bitnet.h"] -- "declares" --> D
    end

    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
Sources: [src/ggml-bitnet-stub.cpp:1-12](), [include/ggml-bitnet.h:1-17](), [CMakeLists.txt:47-66]()

## Data Flow: VAE to llama.cpp Backend

The LM inference process begins after the VAE has generated embeddings. These embeddings are injected into the `llama.cpp` context through a segmented prefill mechanism.

### Prefill and Decoding Flow

1.  **Context Initialization**: The `asr_infer` or `asr_server` initializes a `llama_context` using weights loaded from a GGUF file.
2.  **Tensor Injection**: VAE embeddings (Acoustic + Semantic) are converted into a format compatible with `ggml_tensor`.
3.  **Graph Construction**: `llama.cpp` constructs a computation graph where the `I2_S` quantized weights of the Qwen2.5 backbone are multiplied by the incoming embeddings.
4.  **MAD Kernel Execution**: The `ggml` backend dispatches the `ggml_vec_dot_i2_i8_s` kernels to perform the linear projections within the Transformer layers.

"LM Inference Data Flow"
```mermaid
graph LR
    subgraph "Input Processing"
        VA["VAE Embeddings"] --> PB["prompt_builder.h"]
    end

    subgraph "llama.cpp Backend"
        PB -- "prefill_segmented" --> LC["llama_context"]
        LC -- "Graph Eval" --> GE["ggml_graph_compute"]
    end

    subgraph "BitNet Optimized Kernels"
        GE -- "dispatch" --> MK["ggml_vec_dot_i2_i8_s"]
        MK -- "Ternary Weights" --> W["I2_S Quantized Weights"]
    end

    W -- "result" --> GE
    GE -- "logits" --> TS["Token Sampler"]
```
Sources: [demo/asr_infer.cpp:48-52](), [src/ggml-bitnet-stub.cpp:1-3](), [CMakeLists.txt:24-33]()

## Key Files and Components

| Component | File Path | Description |
| :--- | :--- | :--- |
| **BitNet Interface** | [include/ggml-bitnet.h]() | C-style header declaring the `ggml_bitnet_transform_tensor` function [include/ggml-bitnet.h:12](). |
| **BitNet Stub** | [src/ggml-bitnet-stub.cpp]() | Provides the `no-op` implementation of the BitNet transform to bypass LUT paths [src/ggml-bitnet-stub.cpp:8-11](). |
| **Build Configuration** | [CMakeLists.txt]() | Manages submodule linking, backend disabling (Metal/BLAS), and BitNet platform flags [CMakeLists.txt:14-46](). |
| **Inference Entry** | [demo/asr_infer.cpp]() | The main binary that orchestrates the `llama.cpp` lifecycle [demo/asr_infer.cpp:48-52](). |

Sources: [include/ggml-bitnet.h:1-17](), [src/ggml-bitnet-stub.cpp:1-12](), [CMakeLists.txt:1-137]()

---

# Page: Model Conversion and Quantization Pipeline

# Model Conversion and Quantization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/report_overview.png](media/report_overview.png)
- [utils/convert-ms-to-gguf-bitnet.py](utils/convert-ms-to-gguf-bitnet.py)
- [utils/convert_lm_to_gguf.py](utils/convert_lm_to_gguf.py)
- [utils/convert_vae_to_gguf.py](utils/convert_vae_to_gguf.py)

</details>



The **VibeASR.cpp** model preparation pipeline is responsible for transforming high-precision SafeTensors weights from the VibeVoice-ASR training output into highly optimized GGUF files. This process is bifurcated into two distinct workflows: one for the **VAE Audio Encoder** and another for the **Language Model (LM) Decoder**.

The pipeline ensures that tensors are correctly renamed, padded for SIMD alignment, and quantized to specialized formats (I8_S for VAE and I2_S/Q6_K for LM) that the C++ inference engine can execute efficiently.

### Pipeline Overview

The conversion process involves extracting the dual-tokenizer system (acoustic and semantic) and the Qwen2.5-based BitNet backbone. Because these components use different quantization strategies and architectural constraints, they are handled by separate scripts.

#### Data Flow Diagram
This diagram illustrates how raw SafeTensors are processed through the conversion utilities to produce the final GGUF artifacts used by the inference engine.

```mermaid
graph TD
    subgraph "Natural Language / Training Space"
        ST["SafeTensors (BF16/FP16)"]
        CFG["config.json (Nested)"]
    end

    subgraph "Code Entity Space: Conversion Pipeline"
        CV_VAE["convert_vae_to_gguf.py"]
        CV_LM_WRAP["convert_lm_to_gguf.py"]
        CV_LM_CORE["convert-ms-to-gguf-bitnet.py"]
        
        ST -- "mmap & filter" --> CV_VAE
        ST -- "quant_weight_fp16" --> CV_LM_WRAP
        CFG -- "Flatten decoder_config" --> CV_LM_WRAP
        CV_LM_WRAP -- "Orchestrate" --> CV_LM_CORE
    end

    subgraph "GGUF Output Space"
        VAE_GGUF["vibeasr-vae.gguf (I8_S/F32)"]
        LM_GGUF["vibeasr-lm.gguf (I2_S/Q6_K)"]
    end

    CV_VAE --> VAE_GGUF
    CV_LM_CORE --> LM_GGUF
```
**Sources:** [utils/convert_vae_to_gguf.py:3-12](), [utils/convert_lm_to_gguf.py:2-9]()

---

### VAE Conversion: I8_S Optimization

The VAE conversion script extracts the acoustic and semantic tokenizer encoders from the base model. A critical step in this pipeline is the preparation of weights for the custom **I8_S** (8-bit signed integer) SIMD kernels.

- **SIMD Alignment:** The script uses `pad_conv_weight_for_simd` and `pad_depthwise_conv_weight_for_simd` to ensure convolution kernels are padded to 4, 8, or 16 elements [utils/convert_vae_to_gguf.py:90-178]().
- **Metadata Injection:** It populates GGUF metadata keys such as `vae.acoustic.output_dim` and `vae.semantic.downsample_strides` which are required by the C++ `AudioVAEEncoder` to build the computation graph [utils/convert_vae_to_gguf.py:246-268]().
- **Tensor Renaming:** Tensors are prefixed with `acoustic.` or `semantic.` to allow the VAE loader to distinguish between the two tokenizer paths [utils/convert_vae_to_gguf.py:181-199]().

For detailed documentation on VAE weight processing, see **[VAE Conversion: convert_vae_to_gguf.py](#5.1)**.

**Sources:** [utils/convert_vae_to_gguf.py:181-206](), [utils/convert_vae_to_gguf.py:246-268]()

---

### LM Conversion: BitNet and 2-Bit Quantization

The LM conversion pipeline handles the Qwen2.5-1.5B BitNet model. This is a multi-stage process that involves ternary weight preprocessing followed by GGUF serialization and final quantization.

- **Ternary Preprocessing:** The `quant_weight_fp16` function in `convert_lm_to_gguf.py` scales and rounds BitNet projection weights to the ternary set `{-1, 0, 1}` before they are written to a temporary SafeTensors file [utils/convert_lm_to_gguf.py:45-50]().
- **Config Flattening:** The script extracts the `decoder_config` from the multimodal `config.json` to create a standard LLM configuration that `convert-ms-to-gguf-bitnet.py` can interpret [utils/convert_lm_to_gguf.py:139-151]().
- **Quantization Orchestration:** The pipeline utilizes `llama-quantize` (from the llama.cpp ecosystem) to perform the final conversion into `I2_S` for projection weights and `Q6_K` for other tensors.

For detailed documentation on the LM conversion steps and the BitNet-specific GGUF logic, see **[LM Conversion: convert_lm_to_gguf.py and convert-ms-to-gguf-bitnet.py](#5.2)**.

**Sources:** [utils/convert_lm_to_gguf.py:34-50](), [utils/convert-ms-to-gguf-bitnet.py:179-195]()

---

### Quantization Mapping
The following table summarizes the target quantization types for the different model components:

| Component | Weight Type | Quantization | Code Identifier |
| :--- | :--- | :--- | :--- |
| **VAE Convolutions** | Weights | I8_S | `GGML_TYPE_I8` |
| **VAE Normalization** | Gamma/Bias | F32 | `GGML_TYPE_F32` |
| **LM Projections** | Weights | I2_S | `GGML_TYPE_I2` |
| **LM Embeddings** | Weights | Q6_K / F32 | `GGML_TYPE_Q6_K` |
| **LM Norms** | Weights | F32 | `GGML_TYPE_F32` |

**Sources:** [utils/convert_vae_to_gguf.py:228-244](), [utils/convert-ms-to-gguf-bitnet.py:74-78](), [utils/convert-ms-to-gguf-bitnet.py:185-194]()

---

# Page: VAE Conversion: convert_vae_to_gguf.py

# VAE Conversion: convert_vae_to_gguf.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/convert_vae_to_gguf.py](utils/convert_vae_to_gguf.py)

</details>



The `utils/convert_vae_to_gguf.py` script is a specialized utility designed to extract, transform, and package the Variational Autoencoder (VAE) components from VibeVoice-ASR SafeTensors checkpoints into the GGUF format. It focuses exclusively on the acoustic and semantic encoders, applying SIMD-specific optimizations such as kernel padding and tensor reshaping to ensure high-performance inference within the `ggml` backend.

## Overview and Purpose

The script serves as the bridge between PyTorch-trained SafeTensors and the C++ inference engine. Its primary responsibilities include:
*   **Selective Extraction**: Filtering out decoder and language model weights to keep the VAE GGUF file lightweight.
*   **SIMD Optimization**: Padding convolution kernels to power-of-two boundaries (4, 8, 16) to satisfy SIMD alignment requirements in `src/ggml-vae-i8_s-mad.cpp`.
*   **Format Normalization**: Converting `BF16` tensors to `FP32` and ensuring normalization parameters (RMSNorm) remain in `F32` for numerical stability.
*   **Metadata Injection**: Embedding architectural constants like downsampling strides and output dimensions directly into the GGUF header.

### System Name to Code Entity Mapping (Conversion Logic)

The following diagram illustrates how the conversion script maps high-level VAE components to specific code entities and GGUF tensor naming conventions.

**VAE Tensor Mapping Logic**
```mermaid
graph TD
    subgraph "PyTorch SafeTensors Space"
        A["model.acoustic_tokenizer.encoder.*"]
        B["model.semantic_tokenizer.encoder.*"]
        C["model.acoustic_connector.*"]
        D["model.semantic_connector.*"]
    end

    subgraph "convert_vae_to_gguf.py Logic"
        E["filter_vae_encoder_tensors()"]
        F["pad_conv_weight_for_simd()"]
        G["bf16_to_fp32()"]
    end

    subgraph "GGUF Output Space"
        H["acoustic.*"]
        I["semantic.*"]
        J["acoustic_connector.*"]
        K["semantic_connector.*"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E -- "Renaming" --> F
    F -- "Padding/Reshaping" --> G
    G --> H
    G --> I
    G --> J
    G --> K
```
**Sources:** [utils/convert_vae_to_gguf.py:181-220](), [utils/convert_vae_to_gguf.py:90-134]()

---

## Implementation Details

### SafeTensors Loading via mmap
To handle large model files efficiently, the script uses `mmap` to map the SafeTensors file into memory [utils/convert_vae_to_gguf.py:45-47](). It parses the JSON header to extract tensor offsets and shapes, then creates `numpy` arrays that view the memory-mapped buffer.

### Tensor Filtering and Renaming
The function `filter_vae_encoder_tensors` acts as a whitelist [utils/convert_vae_to_gguf.py:181-210]().
*   **Prefix Stripping**: The long PyTorch prefixes (e.g., `model.acoustic_tokenizer.encoder.`) are replaced with shorter prefixes like `acoustic.` to comply with the `GGML_MAX_NAME` limit of 64 characters.
*   **Connector Inclusion**: It specifically includes the `acoustic_connector` and `semantic_connector` weights which are essential for projecting VAE outputs into the LM embedding space.

### SIMD Padding of Convolution Kernels
A critical optimization for the `ggml` backend is the padding of convolution weights to align with SIMD register widths.
*   **pad_conv_weight_for_simd**: Targets regular convolutions. If the kernel size (last dimension) is not 4, 8, or 16, it pads the beginning of the tensor with zeros to reach the next power-of-two boundary [utils/convert_vae_to_gguf.py:90-134]().
*   **pad_depthwise_conv_weight_for_simd**: Specifically handles depthwise convolutions, which typically have a shape of `[out_channels, 1, kernel_size]` [utils/convert_vae_to_gguf.py:136-179]().

### Data Flow and Transformation
The conversion process follows a strict data flow to ensure compatibility with the C++ `AudioVAEEncoder` implementation.

**VAE Data Flow Diagram**
```mermaid
sequenceDiagram
    participant ST as SafeTensors (Disk)
    participant NP as NumPy (Memory)
    participant PROC as Transformation Logic
    participant GGUF as GGUF Writer

    ST->>NP: load_safetensors_file() (mmap)
    Note over NP: Handles BF16 -> FP32 conversion
    NP->>PROC: filter_vae_encoder_tensors()
    PROC->>PROC: pad_conv_weight_for_simd()
    PROC->>PROC: Reshape bias to (1, 1, C, 1)
    PROC->>GGUF: write_header() (Metadata)
    PROC->>GGUF: add_tensor() (F32/F16)
    GGUF->>ST: write to .gguf
```
**Sources:** [utils/convert_vae_to_gguf.py:34-80](), [utils/convert_vae_to_gguf.py:215-240]()

---

## GGUF Metadata Schema

The script populates the GGUF file with specific metadata keys that the C++ `vae_load_model_from_file` function uses to initialize the neural network graph.

| Metadata Key | Value Source | Description |
|:---|:---|:---|
| `vae.acoustic.output_dim` | `config['acoustic_encoder']['output_dim']` | Dimension of the acoustic embedding (e.g., 512). |
| `vae.semantic.output_dim` | `config['semantic_encoder']['output_dim']` | Dimension of the semantic embedding (e.g., 1024). |
| `vae.downsample_strides` | `[2, 2, 2, 2, 1, 1, 1]` | List of strides for the 7 downsampling stages. |
| `vae.rms_norm_eps` | `config['rms_norm_eps']` | Epsilon value for RMSNorm layers. |

**Sources:** [utils/convert_vae_to_gguf.py:270-295]()

---

## Key Functions

### `bf16_to_fp32(bf16_arr)`
Since `numpy` does not natively support `bfloat16` for arithmetic, this function manually converts `BF16` (stored as `uint16`) to `FP32` by shifting bits:
1.  Cast `uint16` to `uint32`.
2.  Left shift by 16 bits.
3.  View the result as `float32`.
[utils/convert_vae_to_gguf.py:83-88]()

### `pad_conv_weight_for_simd(tensor, name)`
Pads the kernel dimension to improve `ggml` vectorization.
*   **Logic**: If `kernel_size < 4`, pads to 4. If `< 8`, pads to 8. If `< 16`, pads to 16.
*   **Alignment**: Padding is added at the beginning (`pad_width = [(0, 0)] * (tensor.ndim - 1) + [(pad_amount, 0)]`) to maintain alignment for memory access [utils/convert_vae_to_gguf.py:128-129]().

### Bias Reshaping
For `ggml` to correctly broadcast bias tensors during element-wise addition, the script reshapes 1D bias vectors (size `C`) into 4D tensors with shape `(1, 1, C, 1)`. This ensures compatibility with the `ggml_add` operation when applied to convolution outputs.
[utils/convert_vae_to_gguf.py:225-235]()

### F32 Enforcement
The script enforces `F32` precision for specific tensors regardless of the `--outtype` flag:
*   **Norm Tensors**: Any tensor containing `.norm.` or `.gamma` (RMSNorm scales) is kept in `F32` to prevent precision loss in normalization layers.
*   **Bias Tensors**: Bias tensors are kept in `F32` to maintain accumulation accuracy.
[utils/convert_vae_to_gguf.py:240-255]()

---
**Sources:**
*   `utils/convert_vae_to_gguf.py:1-300`

---

# Page: LM Conversion: convert_lm_to_gguf.py and convert-ms-to-gguf-bitnet.py

# LM Conversion: convert_lm_to_gguf.py and convert-ms-to-gguf-bitnet.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/report_overview.png](media/report_overview.png)
- [utils/convert-ms-to-gguf-bitnet.py](utils/convert-ms-to-gguf-bitnet.py)
- [utils/convert_lm_to_gguf.py](utils/convert_lm_to_gguf.py)

</details>



The Language Model (LM) conversion pipeline transforms BitNet-trained Qwen2.5-1.5B weights from SafeTensors format into GGUF files compatible with the VibeASR.cpp inference engine. This process involves ternary quantization preprocessing, tensor renaming, and parallelized GGUF serialization.

## Conversion Pipeline Overview

The pipeline consists of a high-level orchestrator (`convert_lm_to_gguf.py`) that prepares the model for a modified version of the standard llama.cpp conversion script (`convert-ms-to-gguf-bitnet.py`).

### Data Flow: Natural Language to Code Entities

The following diagram maps the logical stages of model conversion to the specific Python classes and functions responsible for execution.

**LM Conversion Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["1. Weight Preprocessing"]
        B["2. GGUF Metadata Mapping"]
        C["3. Parallel Serialization"]
    end

    subgraph "Code Entity Space (convert_lm_to_gguf.py)"
        A1["quant_weight_fp16()"]
        A2["preprocess_bitnet_safetensors()"]
    end

    subgraph "Code Entity Space (convert-ms-to-gguf-bitnet.py)"
        B1["Params class"]
        B2["VocabFactory class"]
        C1["LazyTensor class"]
        C2["OutputFile class"]
        C3["bounded_parallel_map()"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    C --> C3
```
**Sources:** [utils/convert_lm_to_gguf.py:34-82](), [utils/convert-ms-to-gguf-bitnet.py:199-238](), [utils/convert-ms-to-gguf-bitnet.py:465-490](), [utils/convert-ms-to-gguf-bitnet.py:734-758]()

---

## 1. Preprocessing (convert_lm_to_gguf.py)

The `convert_lm_to_gguf.py` script acts as a wrapper to handle the specific requirements of the BitNet-trained ASR model.

### Ternary Quantization
BitNet weights are stored in SafeTensors as floating-point values but are mathematically constrained to ternary values $\{-1, 0, 1\}$. The function `quant_weight_fp16` enforces this by:
1. Calculating a scale $s = 1.0 / \text{mean}(|w|)$ [utils/convert_lm_to_gguf.py:48-48]().
2. Rounding and clamping the scaled weights: $\text{round}(w \cdot s). \text{clamp}(-1, 1) / s$ [utils/convert_lm_to_gguf.py:49-49]().

### Tensor Filtering and Renaming
The script cleans the SafeTensors files to ensure compatibility with the downstream GGUF converter:
*   **Prefix Stripping:** Renames `model.language_model.*` to `model.*` [utils/convert_lm_to_gguf.py:67-68]().
*   **Filtering:** Removes non-LM tensors such as VAE components or tokenizer connectors that are handled by separate conversion paths [utils/convert_lm_to_gguf.py:69-71]().
*   **Targeting:** Only tensors matching `BITNET_WEIGHT_KEYWORDS` (e.g., `q_proj`, `up_proj`, `down_proj`) undergo ternary quantization [utils/convert_lm_to_gguf.py:34-42](), [utils/convert_lm_to_gguf.py:73-75]().

**Sources:** [utils/convert_lm_to_gguf.py:32-82]()

---

## 2. GGUF Orchestration (convert-ms-to-gguf-bitnet.py)

This script is a specialized version of the HuggingFace-to-GGUF converter, optimized for BitNet architectures and parallel processing.

### Key Implementation Classes

| Class | Responsibility |
| :--- | :--- |
| `Params` | Parses `config.json` to extract architecture hyper-parameters (e.g., `n_heads`, `n_embd`) [utils/convert-ms-to-gguf-bitnet.py:199-238](). |
| `VocabFactory` | Detects and loads the tokenizer (BPE or SentencePiece) to populate GGUF vocabulary metadata [utils/convert-ms-to-gguf-bitnet.py:465-490](). |
| `LazyTensor` | Encapsulates tensor metadata without loading raw bytes into memory immediately, supporting lazy loading from SafeTensors [utils/convert-ms-to-gguf-bitnet.py:734-758](). |
| `OutputFile` | Manages the `gguf.GGUFWriter` instance, handling the sequential writing of metadata followed by aligned tensor data [utils/convert-ms-to-gguf-bitnet.py:840-870](). |

### Parallel Serialization Logic
To accelerate conversion of large models, the script uses `bounded_parallel_map` to process tensors across multiple CPU cores.

**Parallel Tensor Processing Flow**
```mermaid
sequenceDiagram
    participant M as Main Process
    participant L as LazyTensor
    participant P as ProcessPoolExecutor
    participant O as OutputFile

    M->>L: Initialize (Name, Shape, Path)
    M->>P: Dispatch bounded_parallel_map(write_tensor)
    activate P
    P->>L: load_data() (mmap read)
    P->>P: quantize() / convert_type()
    P-->>M: Return Processed Bytes
    deactivate P
    M->>O: write_tensor_data() to Disk
```
**Sources:** [utils/convert-ms-to-gguf-bitnet.py:734-758](), [utils/convert-ms-to-gguf-bitnet.py:900-925]()

---

## 3. Quantization Strategy

The pipeline supports multiple output types, but VibeASR.cpp is optimized for a heterogeneous quantization strategy defined during the `llama-quantize` step or via the `--outtype` flag.

### Quantization Mapping
The converter maps internal `GGMLFileType` enums to specific `DataType` implementations:
*   **MostlyI2:** Used for the BitNet projection weights (linear layers). These are stored in GGUF and eventually processed by the `I2_S` kernels in `ggml-lm-mad.cpp` [utils/convert-ms-to-gguf-bitnet.py:182-182]().
*   **F32 Enforcement:** 1D tensors (biases, norms) and specific critical weights like `token_embd.weight` and `output.weight` are forced to `F32` to maintain precision [utils/convert-ms-to-gguf-bitnet.py:189-194]().

### Quantization Process
The script implements a Python-based `Q8_0QuantizedDataType` for `MostlyQ8_0` outputs, using block-based scaling:
1. Reshapes the array into blocks of 32 elements [utils/convert-ms-to-gguf-bitnet.py:100-101]().
2. Calculates the absolute maximum per block to determine the scale `d` [utils/convert-ms-to-gguf-bitnet.py:105-105]().
3. Rounds the values to 8-bit integers [utils/convert-ms-to-gguf-bitnet.py:107-107]().

**Sources:** [utils/convert-ms-to-gguf-bitnet.py:94-110](), [utils/convert-ms-to-gguf-bitnet.py:179-195]()

---

# Page: Utilities and Platform Portability

# Utilities and Platform Portability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/time_compat.h](include/time_compat.h)
- [utils/audio_io.h](utils/audio_io.h)
- [utils/dr_wav.h](utils/dr_wav.h)

</details>



This section provides an overview of the shared utility headers and platform compatibility shims that facilitate audio processing and cross-platform timing within the VibeASR.cpp codebase. These utilities ensure that the core inference engine can operate consistently across Windows (MinGW) and POSIX-compliant systems while handling the specific audio requirements of the VAE encoder.

### Audio Processing and I/O

The codebase utilizes a streamlined audio pipeline designed to ingest standard WAV files and prepare them for the VAE model. This involves decoding various WAV formats, downmixing multi-channel audio to mono, and ensuring the sample rate matches the model's requirements (typically 24kHz).

Key components include:
*   **WAV Decoding**: Powered by the `dr_wav.h` single-header library [utils/dr_wav.h:1-136]().
*   **Audio Normalization**: An RMS-based normalization routine that targets -25 dBFS to match the training distribution [utils/audio_io.h:57-79]().
*   **Resampling**: A linear interpolation resampler used when the input file's sample rate differs from the target rate [utils/audio_io.h:24-53]().

For details, see [Audio I/O: audio_io.h and dr_wav.h](#6.1).

### Platform Timing Compatibility

Accurate performance measurement, specifically the Real-Time Factor (RTF), requires high-resolution monotonic timers. Since standard POSIX `clock_gettime` is not natively available on all Windows environments (such as certain MinGW distributions), the codebase includes a portability shim.

The shim leverages `std::chrono::steady_clock` to provide a consistent `CLOCK_MONOTONIC` interface [include/time_compat.h:17-26](). This ensures that inference latency and RTF metrics are reported accurately regardless of the host operating system.

For details, see [Platform Compatibility: time_compat.h](#6.2).

### Utility Architecture Overview

The following diagram illustrates how these utilities bridge the gap between raw system resources (files, system clocks) and the high-level inference pipeline.

**Utility Dependency and Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["WAV Audio File"]
        B["Execution Time"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "Audio Utilities"
            C["drwav (dr_wav.h)"]
            D["audio_io::load_wav"]
            E["audio_io::AudioData"]
            F["audio_io::normalize_audio"]
        end

        subgraph "Timing Utilities"
            G["vibeasr_clock_gettime"]
            H["CLOCK_MONOTONIC"]
        end
    end

    A --> C
    C --> D
    D --> F
    F --> E
    B --> G
    G --> H
```

**Sources:**
* [utils/audio_io.h:21-151]()
* [include/time_compat.h:1-30]()

### Entity Mapping: Audio and Timing

The table below maps conceptual system requirements to the specific C++ entities implemented in the utility layer.

| System Requirement | Code Entity | Implementation File |
| :--- | :--- | :--- |
| WAV File Decoding | `drwav` struct / `drwav_init_file` | [utils/dr_wav.h:95-108]() |
| Audio Representation | `struct AudioData` | [utils/audio_io.h:81-85]() |
| Linear Resampling | `audio_io::resample_linear` | [utils/audio_io.h:24-53]() |
| POSIX Clock Shim | `vibeasr_clock_gettime` | [include/time_compat.h:17-24]() |
| Target Sample Rate | `target_sample_rate` (param) | [utils/audio_io.h:91-91]() |

**Relationship of Utilities to Core Inference**

```mermaid
graph LR
    subgraph "External Input"
        File[".wav File"]
        SysClock["System Clock"]
    end

    subgraph "utils/audio_io.h"
        DR["dr_wav.h"]
        Load["load_wav()"]
        Norm["normalize_audio()"]
    end

    subgraph "include/time_compat.h"
        Shim["vibeasr_clock_gettime()"]
    end

    subgraph "Core Inference"
        VAE["VAE Encoder"]
        RTF["RTF Calculator"]
    end

    File --> DR
    DR --> Load
    Load --> Norm
    Norm --> VAE
    SysClock --> Shim
    Shim --> RTF
```

**Sources:**
* [utils/audio_io.h:89-149]()
* [include/time_compat.h:9-28]()
* [utils/dr_wav.h:1-136]()

---

# Page: Audio I/O: audio_io.h and dr_wav.h

# Audio I/O: audio_io.h and dr_wav.h

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/audio_io.h](utils/audio_io.h)
- [utils/dr_wav.h](utils/dr_wav.h)

</details>



The Audio I/O subsystem provides the essential bridge between external audio files and the VibeASR.cpp inference pipeline. It handles the decoding of WAV files, channel downmixing, resampling to the model's required sample rate (typically 24kHz), and RMS-based volume normalization. This functionality is encapsulated within the `audio_io` namespace defined in `utils/audio_io.h` and relies on the `dr_wav` single-header library for robust WAV parsing.

## The audio_io Namespace

The `audio_io` namespace contains the core data structures and functions for managing audio buffers before they are passed to the VAE encoder.

### AudioData Struct
The `AudioData` struct is the primary container for processed audio data [utils/audio_io.h:81-85]().
*   `samples`: A `std::vector<float>` containing mono, 32-bit floating point PCM data.
*   `sample_rate`: The sample rate of the contained samples (usually the `target_sample_rate`).
*   `duration_sec`: The calculated duration of the audio in seconds.

### Core Functions

| Function | Purpose |
| :--- | :--- |
| `load_wav` | High-level entry point that opens a file, decodes, downmixes, resamples, and optionally normalizes. |
| `resample_linear` | Performs linear interpolation to change the sample rate. |
| `normalize_audio` | Adjusts the gain of the audio buffer to a target RMS level. |

**Sources:** [utils/audio_io.h:21-151]()

## Audio Processing Pipeline

The `load_wav` function implements a sequential pipeline to transform raw disk data into a format suitable for the VAE.

### 1. Decoding and Downmixing
The function uses `drwav_init_file` to open the target path [utils/audio_io.h:96](). It reads all frames as 32-bit floats using `drwav_read_pcm_frames_f32` [utils/audio_io.h:107](). If the input is multi-channel, it is automatically downmixed to mono by averaging all channels for each frame [utils/audio_io.h:120-126]().

### 2. Linear Resampling
If the source file's sample rate differs from the `target_sample_rate`, the `resample_linear` function is invoked [utils/audio_io.h:130-132](). It uses linear interpolation between adjacent samples to calculate the values at the new sample positions [utils/audio_io.h:38-50](). While simple, this is sufficient for the 16kHz to 24kHz conversions common in ASR tasks [utils/audio_io.h:23]().

### 3. RMS Normalization
To ensure consistent feature extraction, `normalize_audio` applies gain adjustment [utils/audio_io.h:57](). It calculates the Root Mean Square (RMS) of the buffer [utils/audio_io.h:63-67]() and scales the audio to a default target of -25 dBFS [utils/audio_io.h:57](). The scalar is calculated as:
`scalar = 10^(target_dB_FS/20) / (rms + eps)` [utils/audio_io.h:72-73]().

### Audio Loading Data Flow
This diagram traces the transformation of data from the file system to the `AudioData` structure.

"Audio Loading Pipeline"
```mermaid
graph TD
    subgraph "File System"
        WAV["WAV File"]
    end

    subgraph "audio_io::load_wav"
        DRWAV["drwav_read_pcm_frames_f32"]
        MIX["Channel Downmix (Average)"]
        RES["resample_linear"]
        NORM["normalize_audio"]
    end

    WAV --> DRWAV
    DRWAV -->|"Interleaved Float32"| MIX
    MIX -->|"Mono Float32"| RES
    RES -->|"Target SR Float32"| NORM
    NORM -->|"Final Samples"| OUT["audio_io::AudioData"]
```
**Sources:** [utils/audio_io.h:89-149]()

## dr_wav Integration

VibeASR.cpp utilizes `dr_wav.h`, a single-header library by David Reid, for WAV decoding [utils/dr_wav.h:1-8](). The implementation is instantiated in `utils/audio_io.h` by defining `DR_WAV_IMPLEMENTATION` before the include [utils/audio_io.h:18-19]().

### Supported Formats
`dr_wav` provides support for a wide variety of WAV variants and encodings, ensuring compatibility with most user-provided audio:
*   **Encapsulations**: RIFF, RIFX, AIFF, RF64, and W64 [utils/dr_wav.h:101-105]().
*   **Encodings**: 8/16/24/32-bit PCM, IEEE 32/64-bit float, A-law, u-law, and ADPCM [utils/dr_wav.h:112-123]().

### Integration Mapping
The following diagram bridges the high-level `audio_io` functions to the underlying `dr_wav` C API.

"Audio I/O to dr_wav Mapping"
```mermaid
graph LR
    subgraph "audio_io Namespace"
        LW["load_wav()"]
    end

    subgraph "dr_wav API"
        INIT["drwav_init_file()"]
        READ["drwav_read_pcm_frames_f32()"]
        UNINIT["drwav_uninit()"]
    end

    LW -->|"Initialize Handle"| INIT
    LW -->|"Read/Convert to F32"| READ
    LW -->|"Cleanup"| UNINIT
```
**Sources:** [utils/audio_io.h:95-108](), [utils/dr_wav.h:23-33]()

## Summary of Constants and Defaults
*   **Normalization Target**: -25.0 dBFS [utils/audio_io.h:57]().
*   **Epsilon**: 1e-6f (used to prevent division by zero during normalization) [utils/audio_io.h:60]().
*   **Resampling Method**: Linear Interpolation [utils/audio_io.h:23]().

**Sources:** [utils/audio_io.h:23-73]()

---

# Page: Platform Compatibility: time_compat.h

# Platform Compatibility: time_compat.h

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/time_compat.h](include/time_compat.h)

</details>



The `include/time_compat.h` header serves as a portability layer to ensure consistent high-resolution timing across different operating systems. Its primary purpose is to provide a POSIX-compliant `clock_gettime` interface on Windows environments (specifically MinGW) where `CLOCK_MONOTONIC` may not be natively defined or available in the standard C library [include/time_compat.h:1-5]().

## Purpose and Scope

In VibeASR.cpp, accurate timing is essential for calculating the **Real-Time Factor (RTF)**—the ratio of processing time to audio duration. Because the inference pipeline involves multiple stages (VAE encoding, KV-cache prefill, and autoregressive decoding), the system requires a monotonic clock that is immune to system time adjustments (like NTP syncs) to measure execution duration accurately.

While Linux and macOS provide `clock_gettime(CLOCK_MONOTONIC, ...)` natively, Windows requires an abstraction. `time_compat.h` bridges this gap by wrapping C++11 `std::chrono` utilities into a C-style POSIX interface [include/time_compat.h:9-26]().

## Implementation Details

The shim is conditionally compiled. It only activates if the target platform is Windows (`_WIN32`) and the `CLOCK_MONOTONIC` macro is missing [include/time_compat.h:9]().

### The `vibeasr_clock_gettime` Function

This static inline function replicates the behavior of the POSIX `clock_gettime` using the C++ `std::chrono::steady_clock` [include/time_compat.h:17-18]().

1.  **Epoch Acquisition**: It retrieves the current time since the epoch from `std::chrono::steady_clock`, which is guaranteed to be monotonic [include/time_compat.h:18]().
2.  **Unit Conversion**: It splits the duration into whole seconds and remaining nanoseconds using `std::chrono::duration_cast` [include/time_compat.h:19-20]().
3.  **Struct Population**: It populates the standard `struct timespec` fields: `tv_sec` and `tv_nsec` [include/time_compat.h:21-22]().

### Macro Redirection

To maintain a unified API across the codebase, the standard `clock_gettime` symbol is redefined as a macro pointing to the shim when on Windows [include/time_compat.h:26]().

| Entity | Type | Description |
| :--- | :--- | :--- |
| `CLOCK_MONOTONIC` | Macro | Defined as `1` if not present, acting as a dummy ID for the shim [include/time_compat.h:14](). |
| `vibeasr_clock_gettime` | Function | Internal implementation using `std::chrono::steady_clock` [include/time_compat.h:17](). |
| `clock_gettime` | Macro | Global alias that maps to the internal shim on Windows [include/time_compat.h:26](). |

**Sources:**
- [include/time_compat.h:1-31]()

## Timing Abstraction Flow

The following diagram illustrates how the ASR system interacts with the timing shim to obtain high-resolution timestamps regardless of the underlying OS.

**Diagram: Timing Interface Abstraction**
```mermaid
graph TD
    subgraph "Application Space"
        A["Inference Loop"] -- "Calls clock_gettime()" --> B{"time_compat.h Dispatcher"}
    end

    subgraph "Platform Logic (time_compat.h)"
        B -- "#ifdef _WIN32" --> C["vibeasr_clock_gettime"]
        B -- "#else (POSIX)" --> D["Native libc clock_gettime"]
    end

    subgraph "Windows Implementation"
        C --> E["std::chrono::steady_clock"]
        E --> F["QueryPerformanceCounter (Underlying)"]
        F --> G["struct timespec (Output)"]
    end

    subgraph "Linux/macOS Implementation"
        D --> H["System Monotonic Clock"]
        H --> G
    end
```
**Sources:**
- [include/time_compat.h:9-28]()

## Criticality for RTF Measurement

The use of a monotonic clock is critical for the performance metrics reported by the ASR binaries. If the system used a wall-clock (like `std::chrono::system_clock` or `gettimeofday`), a system time update during a long-running transcription could result in negative RTF values or massive spikes.

By forcing the use of `std::chrono::steady_clock` through the `vibeasr_clock_gettime` shim, the project ensures that:
1.  **Interval Consistency**: The time between two calls to `clock_gettime` always represents actual elapsed CPU/wall time [include/time_compat.h:18]().
2.  **Precision**: Nanosecond resolution is maintained via `std::chrono::nanoseconds` [include/time_compat.h:20]().
3.  **Code Portability**: The core inference logic in `src/` can use standard POSIX timing calls without `#ifdef` blocks scattered throughout the performance-critical paths.

**Diagram: Data Flow from Chrono to POSIX Struct**
```mermaid
graph LR
    subgraph "std::chrono (C++11)"
        SC["steady_clock::now()"] --> DUR["duration_since_epoch"]
    end

    subgraph "vibeasr_clock_gettime Conversion"
        DUR -- "duration_cast<seconds>" --> SEC["secs.count()"]
        DUR -- "remainder" --> NSEC["nsecs.count()"]
    end

    subgraph "POSIX Output"
        SEC --> TS_S["timespec.tv_sec"]
        NSEC --> TS_NS["timespec.tv_nsec"]
    end
```
**Sources:**
- [include/time_compat.h:17-23]()

---

# Page: Project Governance and Community

# Project Governance and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)

</details>



The VibeASR.cpp project is managed as an open-source Microsoft project. This page provides a high-level overview of the policies governing community interaction, security reporting, and software licensing. It serves as a central hub for users and contributors to understand how to engage with the project and the legal frameworks protecting its distribution.

## Community and Support

The project relies on GitHub for all community interactions. Users are encouraged to utilize the standard issue tracking system for technical support, bug reports, and feature requests. As a Microsoft-sponsored project, it adheres to specific standards regarding professional conduct and community health.

For detailed information on how to engage with the developers and the expected standards of behavior, see [Contributing and Support](#7.1).

### Governance Workflow

The following diagram illustrates the relationship between the community and the project's governance documents:

**Community Interaction Flow**
```mermaid
graph TD
    User["Community User"]
    
    subgraph "Governance Framework"
        COC["CODE_OF_CONDUCT.md"]
        SEC["SECURITY.md"]
        SUP["SUPPORT.md"]
    end
    
    subgraph "Action Channels"
        GH_Issues["GitHub Issues"]
        MSRC["Microsoft Security Response Center"]
        Email["opencode@microsoft.com"]
    end

    User -->|General Help/Bugs| GH_Issues
    GH_Issues -.->|Guided by| SUP
    
    User -->|Vulnerability Report| MSRC
    MSRC -.->|Guided by| SEC
    
    User -->|Conduct Concerns| Email
    Email -.->|Guided by| COC
```

Sources: [SUPPORT.md:3-9](), [CODE_OF_CONDUCT.md:1-10](), [SECURITY.md:9-17]()

## Security Policy

Microsoft takes the security of VibeASR.cpp seriously. Security vulnerabilities should never be reported through public GitHub issues to prevent premature disclosure. Instead, the project follows the principle of Coordinated Vulnerability Disclosure (CVD) through established Microsoft channels.

For details on how to report a vulnerability and the information required for a report, see [Contributing and Support](#7.1).

Sources: [SECURITY.md:3-13](), [SECURITY.md:39-40]()

## Licensing

VibeASR.cpp is released under the **MIT License**, allowing for broad use, modification, and distribution. However, as the project integrates external components like `llama.cpp` and `dr_wav.h`, users must be aware of the collective licensing obligations.

For a full breakdown of the license text and third-party obligations, see [License](#7.2).

### Project Components and Licensing
| Component | Role | License |
| :--- | :--- | :--- |
| **VibeASR.cpp Core** | VAE Inference & Logic | MIT |
| **llama.cpp** | LM Backend Submodule | MIT |
| **dr_wav.h** | Audio Decoding | MIT / Public Domain |

**Legal and Attribution Mapping**
```mermaid
graph LR
    subgraph "Project Root"
        LICENSE["LICENSE (MIT)"]
    end

    subgraph "Third Party Dependencies"
        DRWAV["dr_wav.h (MIT/Unlicense)"]
        LLAMA["3rdparty/llama.cpp (MIT)"]
    end

    subgraph "Code Entities"
        VibeCore["src/vae.cpp"]
        VibeKernels["src/ggml-vae-i8_s-mad.cpp"]
    end

    LICENSE --> VibeCore
    LICENSE --> VibeKernels
    DRWAV --> VibeCore
    LLAMA --> VibeKernels
```

Sources: [LICENSE:1-21](), [SUPPORT.md:11-13]()

---

## Sub-pages

*   **[Contributing and Support](#7.1)**: Detailed procedures for GitHub Issues, the Microsoft Open Source Code of Conduct, and the MSRC security reporting process.
*   **[License](#7.2)**: The full MIT license text and information regarding third-party software included in the repository.

---

# Page: Contributing and Support

# Contributing and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)

</details>



This page outlines the governance, support, and security protocols for the VibeASR.cpp project. As an open-source initiative by Microsoft, it follows standard procedures for issue tracking, community conduct, and vulnerability disclosure.

## Support and Issue Tracking

The primary mechanism for technical support and project feedback is through the GitHub repository's issue tracking system [SUPPORT.md:3-7](). 

### Issue Management Workflow

The project utilizes GitHub Issues for three main categories of interaction:
1.  **Bug Reporting**: Identifying defects in the inference pipeline, SIMD kernels, or model conversion scripts.
2.  **Feature Requests**: Proposing enhancements to the `asr_infer` or `asr_stream_server` implementations.
3.  **General Help**: Technical questions regarding the build system or runtime configuration [SUPPORT.md:9-9]().

Users are encouraged to search existing issues to avoid duplicates before filing new reports [SUPPORT.md:5-7]().

### Support Policy
Microsoft provides support for this project exclusively through the GitHub issue tracker. There are no formal SLA-backed support channels for this repository [SUPPORT.md:11-13]().

**Sources:**
- [SUPPORT.md:3-14]()

## Security and Vulnerability Disclosure

Microsoft treats the security of VibeASR.cpp seriously. Security vulnerabilities are handled through a dedicated process separate from standard bug reports to ensure coordinated disclosure and minimize risk to users.

### Reporting Vulnerabilities
**Important: Do not report security vulnerabilities through public GitHub issues [SECURITY.md:11-11]().**

If a potential security flaw is identified (e.g., buffer overflows in the `ggml` kernels or vulnerabilities in the WAV decoding logic), it should be reported to the **Microsoft Security Response Center (MSRC)** [SECURITY.md:13-13]().

#### Disclosure Channels
| Method | Contact Detail |
| :--- | :--- |
| **Web Portal** | [MSRC Create Report](https://msrc.microsoft.com/create-report) |
| **Email** | [secure@microsoft.com](mailto:secure@microsoft.com) |
| **Encryption** | PGP Key available via MSRC PGP Key page |

#### Submission Requirements
To facilitate rapid triage, reports should include:
*   **Issue Type**: (e.g., buffer overflow, exploit primitive) [SECURITY.md:21-21]().
*   **Affected Components**: Specific file paths and line numbers [SECURITY.md:22-22]().
*   **Version Info**: Tag, branch, or commit hash [SECURITY.md:23-23]().
*   **Reproduction**: Step-by-step instructions and proof-of-concept code [SECURITY.md:25-26]().

### Vulnerability Disclosure Flow
The following diagram illustrates the data flow between a researcher discovering a flaw and the internal Microsoft response entities.

**MSRC Vulnerability Disclosure Process**
```mermaid
graph TD
    subgraph "Researcher Space"
        A["[Researcher]"] -- "Identifies Vulnerability" --> B["[Security Issue]"]
    end

    subgraph "Code Entity Space"
        B -- "Analyzes" --> C["src/ggml-vae-i8_s-mad.cpp"]
        B -- "Analyzes" --> D["src/ggml-lm-mad.cpp"]
        B -- "Analyzes" --> E["utils/audio_io.h"]
    end

    subgraph "Microsoft Security Space"
        B -- "Report via secure@microsoft.com" --> F["[MSRC]"]
        F -- "Triage & Response" --> G["[Coordinated Vulnerability Disclosure]"]
        G -- "Patch Deployment" --> H["[GitHub Repository]"]
    end
```

**Sources:**
- [SECURITY.md:1-42]()

## Code of Conduct

VibeASR.cpp follows the **Microsoft Open Source Code of Conduct** [CODE_OF_CONDUCT.md:3-3](). This policy establishes expectations for professional and respectful interaction within the project's community.

### Resources and Enforcement
*   **Full Policy**: [Microsoft Code of Conduct](https://opensource.microsoft.com/codeofconduct/) [CODE_OF_CONDUCT.md:7-7]().
*   **FAQ**: [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) [CODE_OF_CONDUCT.md:8-8]().
*   **Reporting Concerns**: Contact the Microsoft Open Source Programs Office at [opencode@microsoft.com](mailto:opencode@microsoft.com) [CODE_OF_CONDUCT.md:9-9]().

**Sources:**
- [CODE_OF_CONDUCT.md:1-10]()

## Contribution and Feedback Loop

The relationship between the community and the codebase is mediated by the documentation and the issue tracker.

**Community Engagement Logic**
```mermaid
graph LR
    subgraph "User / Contributor"
        U["[Community Member]"]
    end

    subgraph "Governance Entities"
        S["SUPPORT.md"]
        C["CODE_OF_CONDUCT.md"]
        SEC["SECURITY.md"]
    end

    subgraph "Project Resources"
        ISS["GitHub Issues"]
        MSRC["MSRC Portal"]
        REPO["VibeASR.cpp Source"]
    end

    U -- "Read Guidelines" --> S
    U -- "Behavioral Standards" --> C
    U -- "Technical Feedback" --> ISS
    U -- "Security Reports" --> SEC
    SEC -- "Redirects to" --> MSRC
    ISS -- "Updates" --> REPO
```

**Sources:**
- [SUPPORT.md:1-14]()
- [CODE_OF_CONDUCT.md:1-10]()
- [SECURITY.md:1-42]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [utils/dr_wav.h](utils/dr_wav.h)

</details>



The VibeASR.cpp project is distributed under the **MIT License**. As a high-performance inference engine, it integrates several third-party components with their own licensing requirements, notably `llama.cpp` for the Language Model (LM) backend and `dr_wav.h` for audio decoding.

## 1. Project License (VibeASR.cpp)

The core codebase, including the VAE inference implementation in `src/vae.cpp`, the custom SIMD kernels in `src/ggml-vae-i8_s-mad.cpp` and `src/ggml-lm-mad.cpp`, and the utility wrappers, is licensed under the Microsoft MIT License [LICENSE:1-21]().

| Attribute | Description |
| :--- | :--- |
| **License Type** | MIT |
| **Copyright** | Copyright (c) Microsoft Corporation |
| **Permissions** | Commercial use, modification, distribution, and private use. |
| **Conditions** | The copyright notice and permission notice must be included in all copies or substantial portions of the software [LICENSE:12-13](). |

## 2. Third-Party Dependencies

VibeASR.cpp relies on external libraries to handle tensor operations, transformer decoding, and media I/O. The following diagram illustrates how these licensed entities map to the system architecture.

### Dependency Entity Mapping
"Natural Language Space" to "Code Entity Space"

```mermaid
graph TD
    subgraph "VibeASR.cpp (MIT)"
        A["src/vae.cpp"]
        B["src/ggml-lm-mad.cpp"]
    end

    subgraph "3rdparty/llama.cpp (MIT)"
        C["llama.cpp Submodule"]
        D["ggml Backend"]
    end

    subgraph "utils/dr_wav.h (Public Domain / MIT-0)"
        E["dr_wav.h Single-Header"]
    end

    A -- "Uses" --> D
    B -- "Hooks into" --> D
    C -- "Provides LM Logic" --> A
    E -- "Provides Audio I/O" --> A
```
**Sources:** [LICENSE:1-3](), [utils/dr_wav.h:1-8](), [src/vae.cpp:1-10]()

### 2.1. llama.cpp Submodule
VibeASR.cpp includes `llama.cpp` as a submodule located in `3rdparty/llama.cpp`. This dependency provides the underlying `ggml` tensor library and the transformer architecture implementation for the Qwen2.5-1.5B BitNet backbone.

*   **License:** MIT License.
*   **Integration:** The `ggml` headers are used extensively for defining the computation graph in the VAE [src/vae.cpp:445-450]() and the LM prompt prefill logic [utils/prompt_builder.h:120-130]().

### 2.2. dr_wav.h
Audio file decoding is handled by the `dr_wav` library, a single-header utility created by David Reid [utils/dr_wav.h:1-8]().

*   **License:** Choice of **Public Domain (Unlicense)** or **MIT-0**.
*   **Role:** It provides the primary mechanism for reading WAV files into the `AudioData` structure used by the inference pipeline [utils/audio_io.h:40-50]().
*   **Implementation:** The library is integrated by defining `DR_WAV_IMPLEMENTATION` in a source file to include the function definitions [utils/dr_wav.h:13-18]().

## 3. License Compliance Data Flow

The following diagram traces how licensed components interact during a typical inference execution in `asr_infer.cpp`.

### Inference Execution and License Boundary
```mermaid
sequenceDiagram
    participant App as "demo/asr_infer.cpp"
    participant DR as "utils/dr_wav.h (Public Domain/MIT-0)"
    participant VAE as "src/vae.cpp (MIT)"
    participant GG as "3rdparty/llama.cpp/ggml (MIT)"

    App->>DR: drwav_init_file() / drwav_read_pcm_frames_f32()
    Note over DR: Decodes RIFF/WAV data
    DR-->>App: float* pSampleData

    App->>VAE: vae_encode_acoustic()
    VAE->>GG: ggml_new_graph()
    VAE->>GG: ggml_graph_compute_with_ctx()
    Note over GG: SIMD Accelerated Tensors
    GG-->>VAE: Acoustic Embeddings

    App->>GG: llama_decode()
    Note over GG: Autoregressive LM Sampling
```
**Sources:** [utils/dr_wav.h:23-42](), [src/vae.cpp:460-480](), [demo/asr_infer.cpp:150-200]()

## 4. Summary Table of Obligations

| Component | Path | License | Obligation |
| :--- | :--- | :--- | :--- |
| **VibeASR.cpp** | `/` | MIT | Include Copyright/License in distributions. |
| **llama.cpp** | `3rdparty/llama.cpp` | MIT | Maintain submodule license file. |
| **dr_wav.h** | `utils/dr_wav.h` | MIT-0 / PD | None (Attribution optional but recommended). |
| **BitNet Kernels** | `src/ggml-lm-mad.cpp` | MIT | Part of core VibeASR.cpp project. |

**Sources:** [LICENSE:1-21](), [utils/dr_wav.h:1-8]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/asr_infer.cpp](demo/asr_infer.cpp)
- [include/time_compat.h](include/time_compat.h)
- [src/asr_server.cpp](src/asr_server.cpp)
- [src/ggml-lm-mad.cpp](src/ggml-lm-mad.cpp)
- [src/ggml-vae-i8_s-mad.cpp](src/ggml-vae-i8_s-mad.cpp)
- [src/vae.cpp](src/vae.cpp)
- [utils/convert-ms-to-gguf-bitnet.py](utils/convert-ms-to-gguf-bitnet.py)
- [utils/convert_vae_to_gguf.py](utils/convert_vae_to_gguf.py)
- [utils/prompt_builder.h](utils/prompt_builder.h)

</details>



This page defines the technical terminology, architectural concepts, and specific code entities used within the **VibeASR.cpp** codebase. It serves as a reference for onboarding engineers to bridge the gap between ASR domain concepts and their specific C++ implementations.

## 1. System Architecture Concepts

VibeASR.cpp is built upon a multimodal architecture that combines a Variational Autoencoder (VAE) for audio feature extraction and a Large Language Model (LM) for decoding.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Heterogeneous Quantization** | The strategy of using different quantization schemes for different subsystems: `I8_S` (signed 8-bit) for the VAE and `I2_S` (2-bit BitNet) for the LM. | [README.md:11-13]() |
| **RTF (Real-Time Factor)** | A metric of inference speed. $RTF = \frac{\text{Inference Time}}{\text{Audio Duration}}$. $RTF < 1$ indicates real-time performance. | [README.md:49-66]() |
| **VAE Encoder** | The component that downsamples raw audio (24kHz) into acoustic and semantic embeddings. | [src/vae.h:43-52]() |
| **BitNet (I2_S)** | A 2-bit quantization format where weights are restricted to $\{-1, 0, 1\}$. In code, this is implemented via the `I2_S` type. | [src/ggml-lm-mad.cpp:53-184]() |
| **GGUF** | The binary file format used to store model weights and metadata, compatible with the `ggml` ecosystem. | [utils/convert_vae_to_gguf.py:31-35]() |

**Sources:** [README.md:11-66](), [src/vae.h:43-52](), [src/ggml-lm-mad.cpp:53-184](), [utils/convert_vae_to_gguf.py:31-35]()

---

## 2. VAE (Audio Encoder) Domain

The VAE subsystem converts raw 1D audio waveforms into high-dimensional feature representations.

### Key Components
*   **Acoustic Features**: Low-level audio representations capturing phonetic and prosodic details.
*   **Semantic Features**: High-level representations capturing linguistic content.
*   **Downsampling**: The process of reducing the temporal resolution of audio. The VAE uses a total compression ratio of 3200 (e.g., 24,000 samples/sec becomes 7.5 frames/sec).

### Code Entities Space Mapping
The following diagram maps VAE architectural concepts to specific C++ structures and functions.

**VAE Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Feature Extraction"]
        B["SIMD Dot Product"]
        C["Weight Padding"]
    end

    subgraph "Code Entity Space"
        A --> A1["AudioVAEEncoder (struct)"]
        A1 --> A2["vae_encode_acoustic (func)"]
        A1 --> A3["vae_encode_semantic (func)"]
        
        B --> B1["ggml_vec_dot_i8_i8_1x1 (func)"]
        B --> B2["QK_I8_S (macro)"]
        
        C --> C1["pad_conv_weight_for_simd (python)"]
    end

    style A1 stroke-width:2px
    style B1 stroke-width:2px
```

| Entity | Description | Code Pointer |
|:---|:---|:---|
| `AudioVAEEncoder` | The primary C++ structure holding VAE model weights and graph configuration. | [src/vae.cpp:240-246]() |
| `vae_load_model_from_file` | API function to initialize the VAE from a GGUF file. | [src/vae.h:60-63]() |
| `QK_I8_S` | Macro defining the block size for INT8 quantization (usually 32 for AVX2). | [src/ggml-vae-i8_s-mad.cpp:12-17]() |
| `ConvNeXtBlock` | The fundamental building block of the VAE, containing a mixer (depthwise conv) and an FFN. | [src/vae.cpp:172-192]() |
| `ggml_nn_conv_1d_dw` | Optimized depthwise 1D convolution supporting `I8_S` fused paths. | [src/vae.cpp:129-159]() |

**Sources:** [src/vae.h:43-63](), [src/vae.cpp:129-246](), [src/ggml-vae-i8_s-mad.cpp:12-17](), [utils/convert_vae_to_gguf.py:90-101]()

---

## 3. LM (Language Model) & BitNet Domain

The LM acts as the decoder, taking VAE embeddings as input to generate text.

### BitNet Quantization (`I2_S`)
The `I2_S` format is a specialized 2-bit quantization for BitNet models. Weights are packed into bytes where each weight occupies 2 bits, representing a ternary value.

**LM Inference Data Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        A["Raw Tokens"] --> B["PromptBuilder"]
        C["VAE Embeds"] --> B
    end

    subgraph "LM Backend (llama.cpp)"
        B --> D["prefill_segmented"]
        D --> E["llama_decode"]
        E --> F["Sampling Chain"]
    end

    subgraph "BitNet SIMD Kernels"
        E --> G["ggml_vec_dot_i2_i8_s"]
        G --> H["AVX2/NEON Unpacking"]
    end
```

| Entity | Description | Code Pointer |
|:---|:---|:---|
| `quantize_i2_s` | Function that converts FP32 weights to the 2-bit `I2_S` format. | [src/ggml-lm-mad.cpp:53-184]() |
| `ggml_vec_dot_i2_i8_s_1x1` | The core SIMD kernel for multiplying 2-bit weights by 8-bit activations. | [src/ggml-lm-mad.cpp:186-220]() |
| `QK_I2_S` | Block size for 2-bit quantization (128 for x86, 64 for ARM). | [src/ggml-lm-mad.cpp:10-14]() |
| `prefill_segmented` | Function that handles injecting VAE embeddings into the LM KV cache in three segments: text prefix, speech embeddings, and text suffix. | [utils/prompt_builder.h:210-230]() |
| `build_speech_embeddings` | Fuses acoustic and semantic VAE features into a single embedding vector for the LM. | [utils/prompt_builder.h:180-205]() |

**Sources:** [src/ggml-lm-mad.cpp:10-220](), [utils/prompt_builder.h:180-230]()

---

## 4. Prompting & Tokenization

VibeASR.cpp uses a specific chat template derived from Qwen2.5 to handle multimodal inputs.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| `<|speech_start|>` | Special token (ID 151646) marking the beginning of audio embeddings. | [utils/prompt_builder.h:138-140]() |
| `<|speech_pad|>` | Placeholder token (ID 151648) in the text sequence that is replaced by actual VAE embeddings during prefill. | [utils/prompt_builder.h:140-142]() |
| `im_start_id` | Token ID for `<|im_start|>` (151644), used to delimit chat roles (system/user/assistant). | [utils/prompt_builder.h:136-137]() |
| `SYSTEM_PROMPT` | The default instruction: "You are a helpful assistant that transcribes audio input into text output in JSON format." | [utils/prompt_builder.h:32-33]() |

**Sources:** [utils/prompt_builder.h:32-142]()

---

## 5. Utility & Platform Terms

| Term | Definition | Code Pointer |
|:---|:---|:---|
| `AudioData` | Struct containing a vector of float samples and the audio duration in seconds. | [utils/audio_io.h:20-25]() |
| `load_wav` | Utility to load, resample (to 24kHz), and downmix audio to mono. | [demo/asr_infer.cpp:172-175]() |
| `vibeasr_clock_gettime` | A portability shim providing monotonic timing on Windows/MinGW. | [include/time_compat.h:17-24]() |
| `CLOCK_MONOTONIC` | Defined as `1` in the Windows shim to ensure compatibility with POSIX timing code. | [include/time_compat.h:13-15]() |

**Sources:** [demo/asr_infer.cpp:172-175](), [include/time_compat.h:13-24]()