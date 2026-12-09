<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 4 Language Model Decoder · fetched 2026-12-09 -->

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

