<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 8 Weight Quantization · fetched 2026-11-22 -->

# Weight Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/common.hpp](kt-kernel/operators/common.hpp)
- [kt-kernel/operators/moe_kernel/moe.hpp](kt-kernel/operators/moe_kernel/moe.hpp)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/scripts/convert_cpu_weights.py](kt-kernel/scripts/convert_cpu_weights.py)

</details>



Weight quantization is the process of reducing the precision of model parameters from higher-bit representations (FP16, BF16, FP32) to lower-bit formats (INT4, INT8, FP8) to reduce memory footprint and accelerate inference. KTransformers supports multiple quantization methods optimized for different CPU instruction sets and use cases, particularly focusing on heterogeneous expert placement where "hot" experts reside on GPU and "cold" experts on CPU.

**Scope**: This document covers quantization methods, weight formats, conversion tools, and backend-specific requirements.
- For details on supported methods, see [Quantization Overview](#8.1).
- For using conversion tools, see [CPU Weight Conversion](#8.2).
- For format technicalities, see [Supported Weight Formats](#8.3).
- For the loading mechanism, see [Weight Loading Pipeline](#8.4).

---

## Supported Quantization Methods

KTransformers supports multiple quantization schemes, each optimized for different hardware backends (AMX, AVX512, AVX2) and accuracy requirements. The framework provides specialized wrappers like `AMXMoEWrapper`, `LlamafileMoEWrapper`, and `GeneralMoEWrapper` to handle these methods [kt-kernel/python/experts.py:28-30]().

| Method | Precision | Backend | Use Case | Memory Savings |
|--------|-----------|---------|----------|----------------|
| **AMXINT4** | 4-bit integer | Intel AMX | Maximum memory efficiency on Sapphire Rapids+ [kt-kernel/python/utils/amx.py:18-31]() | ~8x vs BF16 |
| **AMXINT8** | 8-bit integer | Intel AMX | Balanced compression and accuracy [kt-kernel/python/utils/amx.py:19-32]() | ~4x vs BF16 |
| **FP8** | 8-bit float | AVX512/AMX | High accuracy with compression [kt-kernel/python/utils/amx.py:21-34]() | ~4x vs BF16 |
| **RAWINT4** | 4-bit integer | AVX512/AVX2 | Native INT4 weights (e.g., Kimi-K2) [kt-kernel/python/utils/amx.py:20-33]() | ~8x vs BF16 |
| **GGUF** | Various | LLAMAFILE | Universal CPU compatibility (AVX2+) [kt-kernel/python/utils/loader.py:19-50]() | 4-8x vs BF16 |
| **GPTQ_INT4**| 4-bit integer | AVX-VNNI/AVX2 | Optimized for standard x86 CPUs [kt-kernel/python/utils/amx.py:26-39]() | ~8x vs BF16 |

### Quantization Decision Flow

The following diagram illustrates how quantization methods map to specific code entities and hardware:

```mermaid
graph TD
    Start["Model Weights<br/>(FP16/BF16/FP8)"] --> Backend{"Hardware Backend?"}
    
    Backend -->|"Intel AMX CPU"| AMXChoice{"Precision?"}
    Backend -->|"Standard x86"| GPTQChoice{"ISA Support?"}
    Backend -->|"Universal"| GGUF["GGUF Format<br/>LlamafileMoEWrapper"]
    
    AMXChoice -->|"INT4"| AMXINT4["AMXInt4_MOE<br/>(AMXMoEWrapper)"]
    AMXChoice -->|"INT8"| AMXINT8["AMXInt8_MOE<br/>(AMXMoEWrapper)"]
    
    GPTQChoice -->|"AVX-VNNI"| VNNI["AVXVNNI256GPTQInt4_MOE"]
    GPTQChoice -->|"AVX2"| AVX2["AVX2GPTQInt4_MOE"]
    
    AMXINT4 --> CPUWeights["CPU-resident<br/>'Cold' Experts"]
    AMXINT8 --> CPUWeights
    VNNI --> CPUWeights
    GGUF --> GGUFWeights["GGUF Files<br/>(GGML Types)"]
```
**Sources**: [kt-kernel/python/utils/amx.py:18-42](), [kt-kernel/python/experts.py:34-47](), [kt-kernel/python/utils/loader.py:19-50]()

---

## Weight Conversion Pipeline

KTransformers provides tools for preparing weights for heterogeneous inference. The primary tool for CPU-optimized weights is `convert_cpu_weights.py` [kt-kernel/scripts/convert_cpu_weights.py:1-19]().

### CPU Weight Conversion (`convert_cpu_weights.py`)

This tool converts weights to formats optimized for AMX and AVX inference. It supports input formats like FP8, FP16, and BF16 [kt-kernel/scripts/convert_cpu_weights.py:58-67](). For FP8 inputs, it uses a Triton-based dequantization kernel to handle block-wise scaling before re-quantizing for the CPU backend [kt-kernel/scripts/convert_cpu_weights.py:34-55]().

**Key Features**:
- **AWQ Interleaving Reversal**: Handles AWQ-specific weight interleaving to restore original row-major order for CPU kernels [kt-kernel/scripts/convert_cpu_weights.py:166-188]().
- **Packing/Unpacking**: Provides utilities to pack 4-bit integers into 32-bit storage formats for efficient memory transfer [kt-kernel/scripts/convert_cpu_weights.py:122-141]().
- **Config Validation**: Automatically detects model parameters like `num_experts` and `moe_intermediate_size` from `config.json` [kt-kernel/scripts/convert_cpu_weights.py:81-86]().

For details, see [CPU Weight Conversion](#8.2).

**Sources**: [kt-kernel/scripts/convert_cpu_weights.py:24-30](), [kt-kernel/scripts/convert_cpu_weights.py:122-141](), [kt-kernel/scripts/convert_cpu_weights.py:178-203]()

---

## Supported Weight Formats

KTransformers identifies and loads weights through a hierarchy of loaders defined in `loader.py` and `amx.py`.

### Format Mapping to Code Entities

The system uses specific loader classes to handle different file structures and quantization schemes:

```mermaid
graph LR
    subgraph "Storage Formats"
        ST[".safetensors"]
        GGUF[".gguf"]
        KT[".kt"]
    end
    
    subgraph "Code Loaders"
        STLoader["SafeTensorLoader<br/>(AMX/Native)"]
        GGUFLoader["GGUFReader<br/>(llama.cpp/GGML)"]
        CSTLoader["CompressedSafeTensorLoader"]
        FP8Loader["FP8SafeTensorLoader"]
        GPTQLoader["GPTQSafeTensorLoader"]
    end
    
    ST --> STLoader
    ST --> CSTLoader
    ST --> FP8Loader
    ST --> GPTQLoader
    GGUF --> GGUFLoader
    KT --> CSTLoader
```

| Format | Code Implementation | Description |
|--------|---------------------|-------------|
| **SafeTensor** | `SafeTensorLoader` | Standard format for AMX/Native quantized weights [kt-kernel/python/utils/loader.py:102-107](). |
| **GGUF** | `GGUFReader` | Used by `LlamafileMoEWrapper` for GGML-style quantization [kt-kernel/python/utils/loader.py:16-17](). |
| **CompressedSafeTensor** | `CompressedSafeTensorLoader` | Specialized loader for RAWINT4 and K-Group layouts [kt-kernel/python/utils/amx.py:10](). |
| **FP8SafeTensor** | `FP8SafeTensorLoader` | Loader for FP8 weights with block-wise or per-channel scales [kt-kernel/python/utils/amx.py:11](). |
| **GPTQSafeTensor** | `GPTQSafeTensorLoader` | Loader for GPTQ-style 4-bit quantized weights [kt-kernel/python/utils/amx.py:13](). |

For details, see [Supported Weight Formats](#8.3).

**Sources**: [kt-kernel/python/utils/loader.py:102-107](), [kt-kernel/python/utils/amx.py:8-14](), [kt-kernel/python/experts.py:21-30]()

---

## Weight Loading Pipeline

The loading pipeline is managed by the `KTMoEWrapper` factory, which instantiates the correct backend wrapper based on the `method` parameter [kt-kernel/python/experts.py:118-145]().

### Execution Flow

1.  **Initialization**: `KTMoEWrapper` selects a backend (e.g., `AMXMoEWrapper` or `LlamafileMoEWrapper`) [kt-kernel/python/experts.py:186-210]().
2.  **Loader Binding**: The backend initializes a specific loader (e.g., `SafeTensorLoader`) as a singleton or instance [kt-kernel/python/utils/amx.py:145-147]().
3.  **Expert Loading**: `load_experts` (or `load_weights`) is called to fetch weights and scales for specific layers and NUMA nodes [kt-kernel/python/utils/loader.py:175-189]().
4.  **C++ Binding**: Weights are passed to the C++ backend (e.g., `TP_MOE<T>::load_weights`) via `pybind11` bindings [kt-kernel/ext_bindings.cpp:190-201]().

For details, see [Weight Loading Pipeline](#8.4).

**Sources**: [kt-kernel/python/experts.py:68-116](), [kt-kernel/python/utils/amx.py:139-163](), [kt-kernel/ext_bindings.cpp:190-201](), [kt-kernel/operators/moe_kernel/moe.hpp:87-112]()

---

