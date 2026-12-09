<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 3 VAE Audio Encoder · fetched 2026-12-09 -->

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

