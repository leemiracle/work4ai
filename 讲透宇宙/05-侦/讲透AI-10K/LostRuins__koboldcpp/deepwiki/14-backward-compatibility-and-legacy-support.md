<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 14 Backward Compatibility and Legacy Support · fetched 2026-11-19 -->

# Backward Compatibility and Legacy Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [otherarch/ggml_v2-cuda-legacy.cu](otherarch/ggml_v2-cuda-legacy.cu)
- [otherarch/ggml_v2-cuda.cu](otherarch/ggml_v2-cuda.cu)
- [otherarch/ggml_v3-cuda.cu](otherarch/ggml_v3-cuda.cu)
- [otherarch/ggml_v3-cuda.h](otherarch/ggml_v3-cuda.h)
- [otherarch/ggml_v3.c](otherarch/ggml_v3.c)
- [otherarch/ggml_v3.h](otherarch/ggml_v3.h)
- [otherarch/gpt2_v1.cpp](otherarch/gpt2_v1.cpp)
- [otherarch/gpt2_v2.cpp](otherarch/gpt2_v2.cpp)
- [otherarch/gpt2_v3.cpp](otherarch/gpt2_v3.cpp)
- [otherarch/gptj_v1.cpp](otherarch/gptj_v1.cpp)
- [otherarch/gptj_v2.cpp](otherarch/gptj_v2.cpp)
- [otherarch/gptj_v3.cpp](otherarch/gptj_v3.cpp)
- [otherarch/llama_v2.cpp](otherarch/llama_v2.cpp)
- [otherarch/llama_v2.h](otherarch/llama_v2.h)
- [otherarch/llama_v3.cpp](otherarch/llama_v3.cpp)
- [otherarch/mpt_v3.cpp](otherarch/mpt_v3.cpp)
- [otherarch/neox_v2.cpp](otherarch/neox_v2.cpp)
- [otherarch/neox_v3.cpp](otherarch/neox_v3.cpp)
- [otherarch/rwkv_v2.cpp](otherarch/rwkv_v2.cpp)
- [otherarch/rwkv_v2.h](otherarch/rwkv_v2.h)
- [otherarch/rwkv_v3.cpp](otherarch/rwkv_v3.cpp)
- [otherarch/rwkv_v3.h](otherarch/rwkv_v3.h)
- [otherarch/tools/convert_pt_rwkv.py](otherarch/tools/convert_pt_rwkv.py)

</details>



## Purpose and Scope

This page documents KoboldCpp's extensive backward compatibility mechanisms that enable loading and running models across multiple generations of file formats, model architectures, and hardware platforms. KoboldCpp maintains support for legacy GGML formats (GGJT, GPTJ, GPT-2, RWKV v2/v3, etc.) by integrating versioned GGML libraries and specialized architecture adapters. This ensures that models created during the early stages of the ecosystem remain functional alongside modern GGUF releases.

---

## Legacy File Format Evolution

### Format Timeline and Support

KoboldCpp supports multiple generations of model file formats, each representing different stages in the `llama.cpp` and `ggml` ecosystem's evolution:

```mermaid
graph LR
    subgraph "Legacy Formats"
        V1["GGML v1<br/>(Early 2023)<br/>.bin files"]
        V2["GGML v2<br/>(Mid 2023)<br/>.bin files"]
        V3["GGML v3<br/>(Late 2023)<br/>.bin files"]
        GGJT["GGJT Format<br/>(Transitional)<br/>.bin files"]
    end
    
    subgraph "Modern Format"
        GGUF["GGUF v3<br/>(2024+)<br/>.gguf files"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> GGJT
    GGJT --> GGUF
    
    V1 -.->|"Still Supported"| Runtime["Runtime Detection<br/>& Loading"]
    V2 -.->|"Still Supported"| Runtime
    V3 -.->|"Still Supported"| Runtime
    GGJT -.->|"Still Supported"| Runtime
    GGUF -->|"Primary Format"| Runtime
```

Sources: [otherarch/gpt2_v2.cpp:33-37](), [otherarch/gptj_v3.cpp:40-44]()

### Legacy GGML Version Implementations

KoboldCpp maintains separate implementations for each GGML generation to handle their distinct tensor layouts and operation semantics. These are housed primarily in the `otherarch/` directory:

| GGML Version | Implementation Files | CUDA Support | Key Differences |
|--------------|---------------------|--------------|-----------------|
| **v1** | `otherarch/ggml_v1.c`, `otherarch/ggml_v1.h` | No | Original GGML format, basic quantization. |
| **v2** | `otherarch/ggml_v2.c`, `otherarch/ggml_v2-cuda.cu` | Yes (legacy) | Improved quantization, initial CUDA support. |
| **v3** | `otherarch/ggml_v3.c`, `otherarch/ggml_v3-cuda.cu` | Yes | Extended quantization types (K-Quants), optimized ops. [otherarch/ggml_v3.c:1-50]() |
| **Current** | `ggml/src/ggml.c` | Yes (modern) | Full GGUF support, advanced backends (Vulkan/Metal). |

Sources: [otherarch/ggml_v3.c:1-50]()

---

## Model Architecture Versioning

### Multi-Generation Architecture Support

KoboldCpp maintains backward compatibility for different generations of the same model architecture family. The system dispatches requests to the correct versioned logic based on the detected file magic and header parameters.

```mermaid
graph TB
    subgraph "Entry Logic"
        Load["Model Loading Entry"]
    end
    
    subgraph "Legacy Architecture Implementations"
        GPTJ["GPT-J Family<br/>gptj_v1.cpp<br/>gptj_v2.cpp<br/>gptj_v3.cpp"]
        GPT2["GPT-2 Family<br/>gpt2_v1.cpp<br/>gpt2_v2.cpp<br/>gpt2_v3.cpp"]
        RWKV["RWKV Family<br/>rwkv_v2.cpp<br/>rwkv_v3.cpp"]
        NEOX["GPT-NeoX<br/>neox_v3.cpp"]
        MPT["MPT<br/>mpt_v3.cpp"]
        LLAMA_V2["LLaMA v2<br/>llama_v2.cpp"]
    end
    
    subgraph "Modern Implementations"
        LLAMA_V3["LLaMA v3<br/>llama_v3.cpp"]
    end
    
    Load --> GPTJ
    Load --> GPT2
    Load --> RWKV
    Load --> NEOX
    Load --> MPT
    Load --> LLAMA_V2
    Load --> LLAMA_V3
```

Sources: [otherarch/gptj_v2.cpp:21-40](), [otherarch/gpt2_v2.cpp:20-38](), [otherarch/rwkv_v3.cpp:148-160](), [otherarch/llama_v2.cpp:1-2991](), [otherarch/llama_v3.cpp:1-4394]()

### Version-Specific Implementations

The `otherarch/` directory contains version-specific implementations that handle differences in:

1.  **Hyperparameters**: Reading legacy structs from binary files. For example, `gpt2_v2_model_load` reads `n_vocab`, `n_ctx`, `n_embd`, `n_head`, and `n_layer` directly from the stream [otherarch/gpt2_v2.cpp:43-47]().
2.  **Quantization Factors**: Legacy GGML used a version factor for quantization types. `qntvr` is calculated as `hparams.ftype / GGML_V2_QNT_VERSION_FACTOR` [otherarch/gpt2_v2.cpp:50-51]().
3.  **Context Management**: Legacy versions like `llama_v2` utilized a fixed scratch buffer system (`LLAMA_V2_MAX_SCRATCH_BUFFERS`) [otherarch/llama_v2.cpp:42]().

**Key architecture version files:**

| Architecture | Version Files | Implementation Detail |
| :--- | :--- | :--- |
| **GPT-J** | `otherarch/gptj_v1.cpp`, `otherarch/gptj_v2.cpp`, `otherarch/gptj_v3.cpp` | Loads `n_rot` (rotary dimension) from header [otherarch/gptj_v2.cpp:49](). |
| **GPT-2** | `otherarch/gpt2_v1.cpp`, `otherarch/gpt2_v2.cpp`, `otherarch/gpt2_v3.cpp` | Maps tensors like `model/wte` and `model/wpe` [otherarch/gpt2_v2.cpp:184-185](). |
| **RWKV** | `otherarch/rwkv_v2.cpp`, `otherarch/rwkv_v3.cpp` | Uses a specialized `rwkv_context` and `rwkv_type` system [otherarch/rwkv_v3.cpp:87-195](). |
| **MPT** | `otherarch/mpt_v3.cpp` | Handles `alibi_bias_max` and `clip_qkv` parameters [otherarch/mpt_v3.cpp:55-56](). |
| **LLaMA** | `otherarch/llama_v2.cpp`, `otherarch/llama_v3.cpp` | `llama_v2_hparams` [otherarch/llama_v2.cpp:105-113]() and `llama_v3_hparams` [otherarch/llama_v3.cpp:192-201]() define model-specific hyperparameters. |

Sources: [otherarch/gptj_v2.cpp:49-51](), [otherarch/gpt2_v2.cpp:180-186](), [otherarch/mpt_v3.cpp:50-58](), [otherarch/llama_v2.cpp:42](), [otherarch/llama_v3.cpp:192-201]()

---

## Hardware Compatibility Strategies

### CPU Instruction Set Variants

KoboldCpp provides multiple library variants to support CPUs across different generations. The `ggml` legacy files (v1, v2, v3) include manual implementations of FP16 to FP32 conversion for hardware lacking native `F16C` support.

**Manual FP16 Conversion Example:**
In `otherarch/ggml_v3.c`, the system defines `ggml_v3_compute_fp16_to_fp32` using bit manipulation for non-NEON/non-F16C platforms [otherarch/ggml_v3.c:154-175]().

### CUDA Version Compatibility

KoboldCpp maintains legacy CUDA support via `otherarch/ggml_v2-cuda.cu` and `otherarch/ggml_v3-cuda.cu`. These files include compatibility wrappers for AMD's HIP/ROCm platform, allowing legacy GGML models to run on AMD hardware by aliasing CUDA functions to HIP equivalents.

**HIP Abstraction Example:**
```cpp
#if defined(GGML_USE_HIP)
#define cudaMalloc hipMalloc
#define cudaMemcpy hipMemcpy
#define cublasHandle_t hipblasHandle_t
#define cublasSgemm hipblasSgemm
#endif
```
Sources: [otherarch/ggml_v3-cuda.cu:78-81](), [otherarch/ggml_v3-cuda.cu:47-55]()

### MMQ (Manual Matrix-Vector) Kernels
For legacy CUDA support, KoboldCpp can force the use of MMQ kernels instead of cuBLAS. This is particularly useful for older architectures where cuBLAS might lack optimized kernels for specific quantization types [otherarch/ggml_v3-cuda.cu:147-153]().

Sources: [otherarch/ggml_v3-cuda.cu:147-153]()

---

## Tensor Name Mapping System

Legacy models often used varying naming conventions for weights. KoboldCpp's architecture adapters perform manual mapping during the load process to associate file tensors with the internal model structure.

**GPT-J Mapping Example:**
In `gptj_model_load`, tensors are mapped from strings like `transformer.wte.weight` to the internal `model.wte` tensor object [otherarch/gptj_v3.cpp:181]().

**GPT-NeoX Mapping Example:**
The loader looks for `gpt_neox.embed_in.weight` to initialize the embedding layer [otherarch/neox_v3.cpp:185]().

| Canonical Component | Legacy Variant (GPT-2) | Legacy Variant (NeoX) |
| :--- | :--- | :--- |
| Token Embedding | `model/wte` [otherarch/gpt2_v2.cpp:176]() | `gpt_neox.embed_in.weight` [otherarch/neox_v3.cpp:185]() |
| Final Norm | `model/ln_f/g` [otherarch/gpt2_v2.cpp:173]() | `gpt_neox.final_layer_norm.weight` [otherarch/neox_v3.cpp:186]() |
| Layer Norm 1 | `model/h%d/ln_1/g` [otherarch/gpt2_v1.cpp:178]() | `gpt_neox.layers.%d.input_layernorm.weight` [otherarch/neox_v3.cpp:190]() |

Sources: [otherarch/gpt2_v2.cpp:181-185](), [otherarch/neox_v3.cpp:185-195](), [otherarch/gptj_v3.cpp:181]()

---

## Format Detection and Runtime Loading

The loading process follows a strict sequence to identify the model version:
1.  **Magic Number Check**: The first 4 bytes are read. Legacy GGML models typically use magic `0x67676d6c` [otherarch/gpt2_v2.cpp:33]().
2.  **Hyperparameter Reading**: The size of the vocabulary and other dimensions are read to determine if they match the expected architecture [otherarch/gptj_v2.cpp:44-50]().
3.  **Context Initialization**: A version-specific `ggml_init` (e.g., `ggml_v3_init`) is called with a calculated `ctx_size` [otherarch/gptj_v3.cpp:165]().

```mermaid
graph TD
    File["Model File"] --> ReadMagic["Read Magic (4 bytes)"]
    ReadMagic -->|0x67676d6c| Legacy["Legacy GGML"]
    ReadMagic -->|0x46554747| GGUF["Modern GGUF"]
    
    Legacy --> HParams["Read HParams (n_vocab, n_ctx, etc.)"]
    HParams --> VSelect["Select GGML Version (v1/v2/v3)"]
    VSelect --> CtxInit["ggml_vN_init()"]
    CtxInit --> TensorLoad["Load Tensors into model.tensors map"]
```

Sources: [otherarch/gpt2_v2.cpp:31-37](), [otherarch/gptj_v2.cpp:149-159](), [otherarch/gptj_v3.cpp:165-170]()

---

