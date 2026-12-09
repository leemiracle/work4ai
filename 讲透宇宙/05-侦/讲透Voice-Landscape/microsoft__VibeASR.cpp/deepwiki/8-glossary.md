<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 8 Glossary · fetched 2026-12-09 -->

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