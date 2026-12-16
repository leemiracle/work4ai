<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 9 Performance & Optimization · fetched 2026-11-12 -->

# Performance & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/quantization.py
- longcat_video/pipeline_longcat_video.py

</details>



This document covers techniques and configurations for optimizing inference speed and memory usage in LongCat-Video. It focuses on strategies for handling large videos, reducing VRAM footprint via quantization, and accelerating execution through PyTorch compilation and efficient attention kernels.

## Overview

LongCat-Video employs multiple optimization strategies to enable efficient generation of high-resolution, long-duration videos:

| Optimization Category | Key Techniques | Primary Benefit |
|----------------------|----------------|-----------------|
| **Memory Management** | VAE tiling/slicing, KV caching, explicit GC | Reduces VRAM usage for large videos |
| **INT8 Quantization** | Weight-only symmetric quantization | ~50% reduction in DiT VRAM footprint |
| **Compilation** | PyTorch 2.x `torch.compile` | 10-30% speedup in inference |
| **Kernel Optimization** | FlashAttention & BSA backends | Optimized attention computation |
| **Multi-GPU** | Context parallelism | Linear scaling across GPUs |

For details on memory cleanup and caching, see [Memory Management](#9.1). For details on compilation, see [Compilation & JIT](#9.2). For details on VRAM reduction, see [INT8 Quantization](#9.3).

**Sources:** [README.md:29-30](), [README.md:89-123]()

## Memory Optimization Flow

```mermaid
graph TB
    Input["Input Video/Image"] --> Choice["Video Size"]
    
    Choice -->|"Large Video"| VAETile["VAE Tiling<br/>Process in Chunks"]
    Choice -->|"Standard Video"| VAEDirect["Direct VAE<br/>Encoding"]
    
    VAETile --> Latent["Latent Space<br/>(16 channels)"]
    VAEDirect --> Latent
    
    Latent --> Norm["normalize_latents()<br/>longcat_video/pipeline_longcat_video.py"]
    Norm --> Storage["VRAM Storage"]
    
    Storage --> KVCheck{"Video-Continuation?"}
    KVCheck -->|Yes| KVCache["_cache_clean_latents()<br/>Reuse KV for cond frames"]
    KVCheck -->|No| Diffusion["DiT Diffusion Loop"]
    
    KVCache --> Offload{"Offload to CPU?"}
    Offload -->|Yes| CPU["CPU Memory<br/>offload_kv_cache=True"]
    Offload -->|No| GPU["GPU Memory"]
    
    CPU --> Diffusion
    GPU --> Diffusion
    
    Diffusion --> GC["torch_gc()<br/>torch.cuda.empty_cache()"]
    GC --> Decode["VAE Decode"]
    Decode --> Output["Output Video"]
```

**Sources:** [longcat_video/pipeline_longcat_video.py:26-28](), [longcat_video/pipeline_longcat_video.py:330-342](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Memory Management

The pipeline manages VRAM aggressively to support long video generation. Key techniques include:

*   **Latent Normalization:** The `normalize_latents` [longcat_video/pipeline_longcat_video.py:379-388]() and `denormalize_latents` [longcat_video/pipeline_longcat_video.py:390-399]() functions ensure numerical stability in latent space.
*   **Garbage Collection:** The `torch_gc` utility [longcat_video/pipeline_longcat_video.py:26-29]() explicitly empties the CUDA cache and collects IPC.
*   **KV Caching:** Reuses attention keys and values for conditioning frames during video continuation via `_cache_clean_latents` [longcat_video/pipeline_longcat_video.py:330-342]().

For details, see [Memory Management](#9.1).

**Sources:** [longcat_video/pipeline_longcat_video.py:26-29](), [longcat_video/pipeline_longcat_video.py:330-342](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Compilation & JIT

The system leverages PyTorch's `torch.compile` to optimize the `LongCatVideoTransformer3DModel`. This is enabled via the `--enable_compile` flag in demo scripts.

*   **Benefit:** Provides a 10-30% speedup after an initial one-time compilation overhead (typically 30-60 seconds).
*   **Usage:** Recommended for production environments or when generating multiple videos in a single session.

For details, see [Compilation & JIT](#9.2).

**Sources:** [README.md:89-123]()

## INT8 Quantization

To support deployment on consumer hardware with limited VRAM (e.g., 24GB GPUs), LongCat-Video provides an INT8 weight-only quantization scheme.

```mermaid
graph LR
    subgraph "Quantization Space"
        Linear["nn.Linear<br/>(BF16 Weights)"] -- "Quantize" --> QLinear["QuantizedLinear<br/>longcat_video/modules/quantization.py"]
        QLinear -- "Storage" --> Int8W["weight_int8<br/>(torch.int8)"]
        QLinear -- "Storage" --> Scale["weight_scale<br/>(torch.float32)"]
    end
    
    subgraph "Inference Space"
        Input["Input X<br/>(BF16)"] --> Forward["Forward Pass"]
        Int8W --> Dequant["Dequantize to BF16"]
        Scale --> Dequant
        Dequant --> MatMul["F.linear(X, W_bf16)"]
        Input --> MatMul
    end
```

*   **Implementation:** Uses `QuantizedLinear` [longcat_video/modules/quantization.py:12-31]() which implements per-channel symmetric quantization.
*   **Loading:** Quantized models are loaded via `load_quantized_dit` [longcat_video/modules/quantization.py:158-188](), which replaces standard layers while skipping sensitive modules like the `final_layer` [longcat_video/modules/quantization.py:54-57]().

For details, see [INT8 Quantization](#9.3).

**Sources:** [longcat_video/modules/quantization.py:12-57](), [longcat_video/modules/quantization.py:158-188]()

## Multi-GPU Memory Distribution

When using context parallelism, memory is distributed across GPUs to reduce per-device requirements. Rank 0 handles the initial text encoding [longcat_video/pipeline_longcat_video.py:493-507](), and the resulting embeddings are broadcasted to other ranks [longcat_video/pipeline_longcat_video.py:508-524](). Latents are then split across the temporal/spatial dimensions depending on the `context_parallel_size` [longcat_video/pipeline_longcat_video.py:549-550]().

**Sources:** [longcat_video/pipeline_longcat_video.py:493-550]()

---

