<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page LoRA Support · fetched 2026-11-22 -->

# LoRA Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the Low-Rank Adaptation (LoRA) support in TensorRT-Edge-LLM, enabling dynamic fine-tuning and weight adaptation of deployed models without rebuilding TensorRT engines. LoRA allows parameter-efficient adaptation by injecting trainable low-rank matrices into specific attention and feed-forward layers while keeping the underlying base model weights frozen.

As of version 0.3.0, TensorRT-Edge-LLM exclusively supports dynamic LoRA adaptation at runtime. Static and merged LoRA workflows are deprecated. This page covers the architectural mapping, `LLMBuilder` integration, optimization profile configuration, and memory-mapped file I/O operations used for weight management.

Sources: [cpp/builder/llmBuilder.cpp:65-74](), [cpp/builder/llmBuilder.cpp:1200-1277]()

---

## LoRA Architecture and Data Flow

LoRA decomposes weight updates into low-rank matrices. For a given pre-trained weight matrix $W$, the adapted forward pass is defined as:

$$output = (W + \alpha \cdot A \cdot B) \cdot input$$

Where:
- **W**: Frozen pre-trained base weight matrix.
- **A**: LoRA down-projection matrix matching shape `[gemm_k, lora_rank]`.
- **B**: LoRA up-projection matrix matching shape `[lora_rank, gemm_n]`.
- **$\alpha$**: Scaling factor.
- **lora_rank**: Rank constraint where $lora\_rank \ll \min(gemm_k, gemm_n)$.

### Code Entity Mapping

The following diagram maps the mathematical formulation of LoRA directly to code entities, binding variables, and tensor structures within `edgellmBuilder`.

**LoRA Tensor Mapping Diagram**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N_INPUT["HiddenStatesInput"]
        N_BASE["FrozenBaseWeight"]
        N_LORA_A["DownProjectionA"]
        N_LORA_B["UpProjectionB"]
    end
    
    subgraph "CodeEntitySpace"
        INPUT["Tensor hidden_states<br/>[batch, seq, gemm_k]"]
        BASE_WEIGHT["Base Model Weight W<br/>(Embedded in TensorRT Engine)"]
        LORA_A["binding_names::kLoraAPrefix<br/>Shape: [gemm_k, lora_rank]"]
        LORA_B["binding_names::kLoraBPrefix<br/>Shape: [lora_rank, gemm_n]"]
        SCALE["Scaling Factor α"]
        ADD["Element-wise Add Operation"]
        FINAL["Final Adapted Output"]
    end
    
    N_INPUT --> INPUT
    N_BASE --> BASE_WEIGHT
    N_LORA_A --> LORA_A
    N_LORA_B --> LORA_B
    
    INPUT --> BASE_WEIGHT
    BASE_WEIGHT --> BASE_OUT["Base Output"]
    
    INPUT --> LORA_A
    LORA_A --> LORA_B
    LORA_B --> LORA_OUT["LoRA Delta"]
    LORA_OUT --> SCALE
    
    BASE_OUT --> ADD
    SCALE --> ADD
    ADD --> FINAL
```

Sources: [cpp/builder/llmBuilder.cpp:1200-1277]()

---

## LoRA Configuration and Engine Building

### LLMBuilderConfig Parameters

LoRA support is governed by the `maxLoraRank` field inside the `LLMBuilderConfig` data structure utilized by `LLMBuilder`.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `maxLoraRank` | `int32_t` | Maximum allowable LoRA rank for optimization profiles. Set to `0` to disable LoRA. | `0` |

When `maxLoraRank > 0`, `LLMBuilder` alters its execution paths:
1. It targets `lora_model.onnx` instead of standard `model.onnx` during model parsing [cpp/builder/llmBuilder.cpp:65-74]().
2. It invokes `setupLoraProfiles()` to bind dynamic shapes for all detected adapter inputs [cpp/builder/llmBuilder.cpp:1200-1205]().

**ONNX Selection Flow**
```mermaid
graph LR
    START["LLMBuilder::build()"]
    CHECK{"mBuilderConfig.maxLoraRank > 0?"}
    LORA_ONNX["onnxFilePath = lora_model.onnx"]
    STD_ONNX["onnxFilePath = model.onnx"]
    PARSE["parseOnnxModel()"]

    START --> CHECK
    CHECK -->|Yes| LORA_ONNX
    CHECK -->|No| STD_ONNX
    LORA_ONNX --> PARSE
    STD_ONNX --> PARSE
```

Sources: [cpp/builder/llmBuilder.cpp:37-43](), [cpp/builder/llmBuilder.cpp:65-74]()

---

## Optimization Profile Setup

The `LLMBuilder::setupLoraProfiles` function configures optimization profiles for both the context phase and generation phase to accommodate dynamic rank adaptation.

### Profile Dimension Bounds
For inputs matching `binding_names::kLoraAPrefix` (`[gemm_k, lora_rank]`):
- **Min Rank**: `[gemm_k, 0]` (permits execution with LoRA deactivated) [cpp/builder/llmBuilder.cpp:1225]().
- **Opt Rank**: `[gemm_k, maxLoraRank / 2]` [cpp/builder/llmBuilder.cpp:1226]().
- **Max Rank**: `[gemm_k, maxLoraRank]` [cpp/builder/llmBuilder.cpp:1227]().

For inputs matching `binding_names::kLoraBPrefix` (`[lora_rank, gemm_n]`):
- **Min Rank**: `[0, gemm_n]` [cpp/builder/llmBuilder.cpp:1252]().
- **Opt Rank**: `[maxLoraRank / 2, gemm_n]` [cpp/builder/llmBuilder.cpp:1253]().
- **Max Rank**: `[maxLoraRank, gemm_n]` [cpp/builder/llmBuilder.cpp:1254]().

**Optimization Profile Flow**
```mermaid
graph TB
    subgraph "LLMBuilder::setupLoraProfiles"
        SCAN["Scan Network Inputs"]
        MATCH_A["Match kLoraAPrefix"]
        MATCH_B["Match kLoraBPrefix"]
        SET_PROFILE["setSensorProfileDims()"]
    end

    SCAN --> MATCH_A
    SCAN --> MATCH_B
    MATCH_A --> SET_PROFILE
    MATCH_B --> SET_PROFILE
    SET_PROFILE -->|"Context Profile"| CTX["Profile 0"]
    SET_PROFILE -->|"Generation Profile"| GEN["Profile 1"]
```

Sources: [cpp/builder/llmBuilder.cpp:1212-1271]()

---

## Runtime Weight Management and File I/O

The runtime environment within `edgellmCore` handles adapter weights using efficient memory mapping and file utility operations.

### File Operations and MmapReader
- **`file_io::copyFile`**: Provides filesystem operations for adapter weights, wrapping `std::filesystem::copy_options::overwrite_existing` and catching `std::filesystem::filesystem_error` exceptions [cpp/common/fileUtils.cpp:29-62]().
- **`MmapReader`**: Encapsulates POSIX `mmap` calls for zero-copy file inspection.
  - `loadFile()` opens files via `open(..., O_RDONLY)` and maps them using `mmap(..., PROT_READ, MAP_SHARED, ...)` [cpp/common/mmapReader.cpp:73-97]().
  - The destructor calls `release()`, invoking `munmap` to clean up resources [cpp/common/mmapReader.cpp:52-65]().
  - Provides pointer access via `getData()` and `getByteData()` [cpp/common/mmapReader.cpp:111-119]().

### Plugin Integration and Binding
`LLMBuilder` loads custom layers via `loadEdgellmPluginLib()` to ensure TensorRT registers specialized LoRA execution kernels [cpp/builder/llmBuilder.cpp:48](), [cpp/common/trtUtils.h:56-86](). At inference time, weights are bound dynamically to the execution context, defaulting to rank-0 tensors if an adapter is omitted [cpp/builder/llmBuilder.cpp:1225]().

Sources: [cpp/common/fileUtils.cpp:29-62](), [cpp/common/fileUtils.h:27-35](), [cpp/common/mmapReader.h:35-82](), [cpp/common/mmapReader.cpp:18-125](), [cpp/builder/llmBuilder.cpp:48]()

---

