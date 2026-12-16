<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page Attention Operations · fetched 2026-11-19 -->

# Attention Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Expr.cpp](express/Expr.cpp)
- [express/RuntimeAttr.hpp](express/RuntimeAttr.hpp)
- [express/Utils.cpp](express/Utils.cpp)
- [express/module/Module.cpp](express/module/Module.cpp)
- [express/module/PipelineModule.cpp](express/module/PipelineModule.cpp)
- [express/module/StaticModule.cpp](express/module/StaticModule.cpp)
- [include/MNN/expr/Expr.hpp](include/MNN/expr/Expr.hpp)
- [source/backend/arm82/asm/arm64/MNNRankOneUpdateFp16.S](source/backend/arm82/asm/arm64/MNNRankOneUpdateFp16.S)
- [source/backend/cpu/CPUAttention.cpp](source/backend/cpu/CPUAttention.cpp)
- [source/backend/cpu/CPUAttention.hpp](source/backend/cpu/CPUAttention.hpp)
- [source/backend/cpu/CPUKVCacheManager.cpp](source/backend/cpu/CPUKVCacheManager.cpp)
- [source/backend/cpu/CPUKVCacheManager.hpp](source/backend/cpu/CPUKVCacheManager.hpp)
- [source/backend/cpu/CPULinearAttention.cpp](source/backend/cpu/CPULinearAttention.cpp)
- [source/backend/cpu/CPULinearAttention.hpp](source/backend/cpu/CPULinearAttention.hpp)
- [source/backend/cpu/arm/arm64/MNNRankOneUpdate.S](source/backend/cpu/arm/arm64/MNNRankOneUpdate.S)
- [source/backend/cpu/compute/TurboQuant.hpp](source/backend/cpu/compute/TurboQuant.hpp)
- [source/backend/metal/MetalKVCacheManager.mm](source/backend/metal/MetalKVCacheManager.mm)
- [source/core/KVMeta.hpp](source/core/KVMeta.hpp)
- [source/core/Tensor.cpp](source/core/Tensor.cpp)
- [source/shape/ShapeAttention.cpp](source/shape/ShapeAttention.cpp)
- [test/op/LinearAttentionTest.cpp](test/op/LinearAttentionTest.cpp)
- [test/speed/LinearAttentionSpeed.cpp](test/speed/LinearAttentionSpeed.cpp)
- [tools/cpp/ExprDebug.hpp](tools/cpp/ExprDebug.hpp)
- [transformers/llm/benchmark/llm_nightly.sh](transformers/llm/benchmark/llm_nightly.sh)
- [transformers/llm/engine/demo/rollback_demo.cpp](transformers/llm/engine/demo/rollback_demo.cpp)
- [transformers/llm/engine/tools/CMakeLists.txt](transformers/llm/engine/tools/CMakeLists.txt)
- [transformers/llm/engine/tools/llm_bench.cpp](transformers/llm/engine/tools/llm_bench.cpp)
- [transformers/llm/engine/tools/ppl_eval.cpp](transformers/llm/engine/tools/ppl_eval.cpp)
- [transformers/llm/eval/evaluate_perplexity.py](transformers/llm/eval/evaluate_perplexity.py)
- [transformers/llm/eval/llm_eval.py](transformers/llm/eval/llm_eval.py)
- [transformers/llm/export/utils/lora.py](transformers/llm/export/utils/lora.py)

</details>



## Overview

Attention Operations in MNN provide optimized implementations of the attention mechanism used in transformer models. MNN supports multiple attention variants including standard attention, Flash Attention for memory-efficient computation, and Linear Attention (such as Gated Delta Rule) for efficient long-context processing. These operations are critical for LLM inference and are available across CPU and GPU backends.

For general transformer model export and configuration, see [LLM Model Export Pipeline](#5.4). For KV cache lifecycle management in the LLM runtime, see [KV Cache Management](#7.3).

## Attention Variants

MNN implements four main attention computation strategies on the CPU:

| Variant | Description | Use Case | Memory Pattern |
|---------|-------------|----------|----------------|
| **Standard Attention** | Full $Q \times K^T$ followed by softmax and scores $\times V$ | Small sequences, full context | $O(L^2)$ memory |
| **Flash Attention** | Block-wise computation with online softmax updates | Long sequences, memory-constrained | $O(L \times \text{block\_size})$ |
| **Quantized Attention** | Int8/TQ quantization of K, V tensors [source/backend/cpu/CPUAttention.cpp:156-180]() | Extreme memory constraints | 4x memory reduction |
| **Linear Attention** | Recurrent/Convolutional attention (e.g., Gated Delta Rule) [source/backend/cpu/CPULinearAttention.cpp:88-92]() | Recurrent transformers (Mamba/Sana) | $O(L)$ or $O(1)$ state |

The attention variant is selected at runtime based on the `attentionOption` hint configured in the backend runtime [source/backend/cpu/CPUAttention.cpp:151-153]().

**Diagram: Attention Execution Flow**

```mermaid
graph TB
    Input["Query/Key/Value<br/>Tensors"]
    Config["Runtime Config<br/>attentionOption"]
    
    subgraph "Variant Selection"
        SelectFlash["Check Flash Flag<br/>attentionOption/8==1"]
        SelectQuant["Check Quant Flags<br/>attentionOption%8"]
    end
    
    subgraph "Standard Attention"
        StdQK["Q @ K^T<br/>MNNPackedMatMul"]
        StdMask["Apply Mask<br/>_maskQK"]
        StdSoftmax["Softmax<br/>MNNSoftmax"]
        StdQKV["QK @ V<br/>MNNPackedMatMul"]
    end
    
    subgraph "Flash Attention"
        FlashBlock["Block Loop<br/>mBlockKV chunks"]
        FlashQK["Block Q @ K^T<br/>Per block"]
        FlashSoftmax["Online Softmax<br/>Running max/sum"]
        FlashQKV["Block QK @ V"]
        FlashUpdate["Update Output<br/>MNNFlashAttentionUpdateBlockOutput"]
    end
    
    subgraph "Quantized Path"
        QuantQ["Quantize Q<br/>MNNFloat2Int8"]
        Int8Gemm["Int8 GEMM<br/>Int8GemmKernel"]
        DequantOut["Dequantize Output"]
    end
    
    Input --> Config
    Config --> SelectFlash
    Config --> SelectQuant
    
    SelectFlash -->|"False"| SelectQuant
    SelectFlash -->|"True"| FlashBlock
    
    SelectQuant -->|"Standard"| StdQK
    SelectQuant -->|"Quantized"| QuantQ
    
    StdQK --> StdMask
    StdMask --> StdSoftmax
    StdSoftmax --> StdQKV
    
    FlashBlock --> FlashQK
    FlashQK --> FlashSoftmax
    FlashSoftmax --> FlashQKV
    FlashQKV --> FlashUpdate
    FlashUpdate -->|"Next block"| FlashBlock
    
    QuantQ --> Int8Gemm
    Int8Gemm --> DequantOut
```

Sources: [source/backend/cpu/CPUAttention.cpp:144-188](), [source/backend/cpu/CPUAttention.cpp:32-142]()

## CPU Implementation Architecture

The `CPUAttention` execution class implements the attention operation on the CPU backend with extensive SIMD optimizations.

**Class Structure**

```mermaid
graph TB
    CPUAttention["CPUAttention<br/>Execution"]
    Backend["CPUBackend"]
    KVMgr["CPUKVCacheManager"]
    
    subgraph "Core Functions"
        onResize["onResize()<br/>Memory allocation"]
        onExecute["onExecute()<br/>Compute attention"]
        onClone["onClone()<br/>Session cloning"]
    end
    
    subgraph "Helper Functions"
        maskQK["_maskQK&lt;T&gt;()<br/>Apply causal/custom mask"]
    end
    
    subgraph "Memory Buffers"
        PackQ["mPackQ<br/>Packed query tensor"]
        PackQKV["mPackQKV<br/>Packed output"]
        TempQK["mTempQKBlock<br/>QK scores buffer"]
        RunningMax["mRunningMax<br/>Flash attention state"]
        RunningSum["mRunningSum<br/>Flash attention state"]
    end
    
    CPUAttention --> Backend
    CPUAttention --> KVMgr
    
    CPUAttention --> onResize
    CPUAttention --> onExecute
    CPUAttention --> onClone
    
    onResize --> PackQ
    onResize --> PackQKV
    onResize --> TempQK
    onResize --> RunningMax
    onResize --> RunningSum
    
    onExecute --> maskQK
```

Sources: [source/backend/cpu/CPUAttention.cpp:144-154](), [source/backend/cpu/CPUAttention.cpp:191-205](), [source/backend/cpu/CPUAttention.hpp:1-50]()

### Key Implementation Details

The `onResize()` method [source/backend/cpu/CPUAttention.cpp:144-205]() performs the following initialization:

1.  **Backend Configuration Retrieval**: Queries `CPUBackend` for core function pointers and thread count (`mThreadNum`) [source/backend/cpu/CPUAttention.cpp:145-148]().
2.  **Attention Mode Selection**: Reads `attentionOption` hint to determine Flash Attention (`mUseFlashAttention`) and quantization modes (`mKeyQuantMode`, `mValueQuantMode`) [source/backend/cpu/CPUAttention.cpp:151-160]().
3.  **Quantization Configuration**: Maps `quantMode` (0-6) to specific `KVQuantMode` types like `Int8`, `TQ3`, or `TQ4` [source/backend/cpu/CPUAttention.cpp:161-184]().
4.  **KV Cache Setup**: Configures the `CPUKVCacheManager` with the determined quantization and Flash Attention modes [source/backend/cpu/CPUAttention.cpp:199-199]().

## Masking Support

The `_maskQK` template function [source/backend/cpu/CPUAttention.cpp:33-142]() applies attention masks to QK scores with two distinct behaviors:

**Figure 1: Full Context Masking (Prefill)**
Context: Cross Attention or Prefill stage. The mask tensor dimensions match the logical QK matrix exactly. `mask[row * stride + col]` is applied directly [source/backend/cpu/CPUAttention.cpp:36-54]().

**Figure 2: Decoding Stage Masking (KV Cache Reuse)**
Context: Self-Attention Inference. `gapLen` represents the History KV Cache, which is implicitly visible. The Mask Tensor only covers the current sequence window [source/backend/cpu/CPUAttention.cpp:58-88]().

**Lower Triangular Optimization**: When `isLowerTriangular` is true and keys are quantized, the masking logic is optimized to avoid redundant calculations [source/backend/cpu/CPUAttention.cpp:90-92]().

Sources: [source/backend/cpu/CPUAttention.cpp:33-142]()

## Linear Attention (Gated Delta Rule)

MNN supports linear attention mechanisms like the **Gated Delta Rule** (used in models like Sana) via the `CPULinearAttention` class [source/backend/cpu/CPULinearAttention.cpp:27]().

### State Management
Linear attention maintains persistent states in the `StateCache` [source/backend/cpu/CPULinearAttention.hpp:24-37]():
- `mConvState`: Stores the padding state for 1D convolutions [source/backend/cpu/CPULinearAttention.hpp:25-25]().
- `mRecurrentState`: Stores the recurrent state matrix $S$ of size $[B, H, d_k, d_v]$ [source/backend/cpu/CPULinearAttention.hpp:26-26]().
- **Snapshots**: Captures post-prefix states (`mConvStateSnapshot`, `mRecurrentStateSnapshot`) to support efficient history erasure/rollback [source/backend/cpu/CPULinearAttention.hpp:29-31]().

### Implementation Logic
The `onResize` logic handles state initialization and restoration [source/backend/cpu/CPULinearAttention.cpp:74-150]():
- **Fresh Prefill**: Zeroes out states and invalidates snapshots [source/backend/cpu/CPULinearAttention.cpp:140-147]().
- **Rollback**: Restores states from snapshots if `mMeta->remove > 0` [source/backend/cpu/CPULinearAttention.cpp:123-139]().
- **Prefix Loading**: Supports loading prefix states directly from disk via memory mapping [source/backend/cpu/CPULinearAttention.cpp:112-121]().

Sources: [source/backend/cpu/CPULinearAttention.cpp:74-150](), [source/backend/cpu/CPULinearAttention.hpp:24-37]()

## KV Cache Management

The `CPUKVCacheManager` handles the lifecycle of Key and Value tensors, including memory expansion and disk offloading.

**Cache Management Operations**

| Function | Description |
|----------|-------------|
| `expandKVCacheInMem` | Expands the cache size in RAM and copies old data when sequence length exceeds allocation [source/backend/cpu/CPUKVCacheManager.cpp:20-96](). |
| `moveKVCacheFromMemToDisk` | Moves cache data to memory-mapped files on disk to save RAM [source/backend/cpu/CPUKVCacheManager.cpp:102-142](). |
| `setKVQuantMode` | Configures Int8 or TQ quantization for the cache [source/backend/cpu/CPUAttention.cpp:199-199](). |

**Diagram: Code Entity Space - KV Cache Interaction**

```mermaid
classDiagram
    class CPUAttention {
        -CPUKVCacheManager* mKVCacheManager
        +onExecute(inputs, outputs)
    }
    class CPUKVCacheManager {
        -std::shared_ptr~Tensor~ mPastKey
        -std::shared_ptr~Tensor~ mPastValue
        +expandKVCacheInMem(oldMaxLength)
        +moveKVCacheFromMemToDisk(oldMaxLength)
    }
    class Tensor {
        +host~T~()
        +stride(axis)
    }
    CPUAttention --> CPUKVCacheManager : manages
    CPUKVCacheManager --> Tensor : owns key/value
```

Sources: [source/backend/cpu/CPUKVCacheManager.cpp:20-142](), [source/backend/cpu/CPUAttention.cpp:191-205]()

## Performance and Evaluation

MNN provides tools to benchmark and evaluate attention performance and model accuracy.

### llm_bench
A C++ tool to measure prefill and decode speeds [transformers/llm/engine/tools/llm_bench.cpp:1-67](). It supports configuring `attentionOption` (0-10) to test different variants and quantization schemes [transformers/llm/engine/tools/llm_bench.cpp:81-81]().

### Perplexity Evaluation
The `evaluate_perplexity.py` script measures model quality using Cross Entropy loss [transformers/llm/eval/evaluate_perplexity.py:36-56](). It allows users to toggle `attention_mode` to verify that optimizations like Flash Attention or 8-bit quantization maintain acceptable perplexity [transformers/llm/eval/evaluate_perplexity.py:75-86]().

Sources: [transformers/llm/engine/tools/llm_bench.cpp:25-67](), [transformers/llm/eval/evaluate_perplexity.py:1-90]()

---

