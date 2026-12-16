<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page EAGLE3 and DFlash Speculative Decoding · fetched 2026-11-22 -->

# EAGLE3 and DFlash Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



## Purpose and Scope

This document provides a technical deep dive into the speculative decoding implementations within the TensorRT-Edge-LLM codebase, specifically focusing on **EAGLE3** (Extrapolation Algorithm for Greater Language-model Efficiency 3) and **DFlash** with **DDTree**. These strategies accelerate inference by using draft models to generate candidate tokens that are verified in parallel by a base model using specialized tree attention mechanisms.

The implementation leverages high-performance C++ execution, specialized TensorRT optimization profiles, and custom CUDA kernels for tree-based KV cache management and attention. A key component is the integration of **CuTe DSL** for generating highly optimized Flash Attention (FMHA) kernels, alongside configuration parsing utilities in `cpp/common/specDecodeConfigUtils.h`.

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/builder/llmBuilder.cpp:123-134](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:38-50]()

---

## Speculative Decoding Configuration Detection

The runtime and engine building pipelines identify speculative decoding engines and hybrid architectures by inspecting configuration metadata. The utility function `configRevealsSpecDecode` scans top-level JSON configuration fields as well as builder configurations to detect flags such as `eagle_base`, `is_eagle3_draft`, `mtp_base`, `dflash_base`, and `shares_target_kv`.

```cpp
// Configuration detection utility checks top-level spec-decode flags
inline bool configRevealsSpecDecode(nlohmann::json const& config)
{
    // Evaluates flags like eagle_base, is_eagle3_draft, dflash_base, etc.
}
```

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44]()

---

## EAGLE3 Speculative Decoding

EAGLE3 accelerates inference by executing two models in tandem:
1. **Draft Model**: A smaller model that generates multiple speculative token candidates organized in a tree structure (`is_eagle3_draft`).
2. **Base Model**: The primary model that verifies candidates from the draft model in parallel using tree attention (`eagle_base`).

### EAGLE3 Workflow and Code Mapping

Title: EAGLE3 Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        INPUT["Input Tokens"]
        DRAFT["Draft Model Forward"]
        TREE["Tree Construction"]
        BASE["Base Model Verification"]
    end

    subgraph "Code Entity Space"
        CONFIG["configRevealsSpecDecode<br/>cpp/common/specDecodeConfigUtils.h"]
        BUILDER["LLMBuilder::build<br/>cpp/builder/llmBuilder.cpp"]
        DECODER["EagleDecoder<br/>DecodingStrategy"]
        FMHA["CuteDslFMHARunner<br/>cuteDslFMHARunner.h"]
    end

    INPUT --> CONFIG
    CONFIG --> BUILDER
    BUILDER --> DRAFT
    DRAFT --> TREE
    TREE --> BASE
    BASE --> DECODER
    DECODER --> FMHA

    style CONFIG fill:#ffffff
    style BUILDER fill:#ffffff
    style DECODER fill:#ffffff
    style FMHA fill:#ffffff
```

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/builder/llmBuilder.cpp:45-190]()

### Engine Building for EAGLE3
The `LLMBuilder` class handles the creation of these specialized engines. For EAGLE3, the draft model often outputs an expanded hidden state dimension to provide richer information for base model verification.

* **Draft Model**: `mTargetModelOutputHiddenDim` is set to `mHiddenSize * 3`. [cpp/builder/llmBuilder.cpp:206-208]()
* **Base Model**: `mTargetModelOutputHiddenDim` is set to standard `mHiddenSize`. [cpp/builder/llmBuilder.cpp:129-131]()
* **Artifacts**: The `copyEagleFiles()` method ensures the `d2t.safetensors` (Draft-to-Target mapping) is bundled with the engine. [cpp/builder/llmBuilder.cpp:174-177]()

**Sources:** [cpp/builder/llmBuilder.cpp:123-134](), [cpp/builder/llmBuilder.cpp:206-208]()

---

## DFlash and DDTree Decoding

DFlash is a speculative decoding strategy optimized for hybrid models like **Qwen3/Qwen3.5**. It utilizes a **DDTree** (Dynamic Decoding Tree) structure to manage speculative candidates (`dflash_base`, `dflash_tree_base`, `is_dflash_draft`).

### DFlash Specific Components
DFlash introduces specific architectural requirements, particularly regarding Rotary Positional Embeddings (RoPE) and KV cache management.

#### Rotary Dimension and Scaling
DFlash and Qwen3 models often utilize complex RoPE configurations, such as "proportional" RoPE. The `getRotaryDim` function determines the width of the `rope_rotary_cos_sin` cache.
* For `proportional` RoPE, `rotaryDim` equals the full `headDim`. [cpp/common/ropeUtils.h:56-59]()
* Other variants use a `partial_rotary_factor` to shrink the rotated prefix. [cpp/common/ropeUtils.h:61-62]()

#### Optimized FMHA Kernels (CuTe DSL)
DFlash and speculative decoding paths benefit from the `CuteDslFMHARunner`, which provides Blackwell-optimized kernels for LLM prefill and paged KV cache attention.

* **Skip-Softmax (BLASST)**: The runner supports a `skipSoftmaxThresholdLog2` parameter. This dispatches a kernel variant that skips the $P \times V$ GEMM for KV tiles whose contribution is negligible, significantly accelerating speculative verification on long sequences. [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-98]()
* **Paged KV Cache**: The `runPaged` method handles logical descriptors of `[numPages, H_kv, tokensPerPage, D]` mapping to physical `NHD` layouts, optimized for 128-token tile widths. [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:104-115]()

**Sources:** [cpp/common/ropeUtils.h:50-63](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-115]()

---

## C++ Implementation and Data Flow

The `EagleDecoder` and `DFlashDecoder` (implementations of the `DecodingStrategy` interface) manage the runtime execution loop.

### Code Entity Association

Title: Runtime Decoding Strategy Component Architecture

```mermaid
graph LR
    subgraph "C++ Core Space"
        E_EXEC["EngineExecutor"]
        DEC_STRAT["DecodingStrategy<br/>(Interface)"]
        EAGLE_DEC["EagleDecoder"]
        DFLASH_DEC["DFlashDecoder"]
        CUTE_RUNNER["CuteDslFMHARunner"]
    end

    subgraph "Builder Space"
        LLM_BUILD["LLMBuilder"]
        OPT_PROF["OptimizationProfile"]
    end

    LLM_BUILD -->|builds| E_EXEC
    E_EXEC -->|uses| DEC_STRAT
    DEC_STRAT <|-- EAGLE_DEC
    DEC_STRAT <|-- DFLASH_DEC
    
    DFLASH_DEC -->|invokes| CUTE_RUNNER
    
    LLM_BUILD -->|configures| OPT_PROF
    OPT_PROF -->|defines| TREE_SHAPES["Tree Attention Shapes<br/>(max_batch, max_tree_size)"]

    style E_EXEC fill:#ffffff
    style DEC_STRAT fill:#ffffff
    style EAGLE_DEC fill:#ffffff
    style DFLASH_DEC fill:#ffffff
    style CUTE_RUNNER fill:#ffffff
    style LLM_BUILD fill:#ffffff
```

**Sources:** [cpp/builder/llmBuilder.cpp:45-135](), [cpp/builder/llmBuilder.cpp:105-108](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-55]()

### Hidden State Mapping
Speculative decoding involves a "Draft-to-Target" transformation. This is managed via hash utilities to track and cache mapping weights or state transitions.

```cpp
// Example of hash utility usage for composite keys in speculative decoding
template <typename K, typename V>
using HashMap = std::unordered_map<K, V, Hash<K>>;
```
**Sources:** [cpp/common/hashUtils.h:75-76]()

---

## Key Functions and Classes

| Component | File Path | Role / Description |
| :--- | :--- | :--- |
| `configRevealsSpecDecode` | `cpp/common/specDecodeConfigUtils.h` | Scans engine configuration JSON for speculative decoding markers and draft flags. |
| `LLMBuilder` | `cpp/builder/llmBuilder.cpp` | Orchestrates engine serialization, optimization profiles, and draft/base separation. |
| `CuteDslFMHARunner` | `cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h` | Executes optimized CuTe DSL Flash Attention kernels for tree attention and paged KV cache. |
| `getRotaryDim()` | `cpp/common/ropeUtils.h` | Computes RoPE dimensions, supporting proportional scaling for Qwen3/DFlash models. |
| `hashCombine()` | `cpp/common/hashUtils.h` | Generates composite hash keys for draft-to-target mapping structures. |

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/builder/llmBuilder.cpp:45-190](), [cpp/common/ropeUtils.h:50-63](), [cpp/common/hashUtils.h:40-45](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:68-115]()

---

