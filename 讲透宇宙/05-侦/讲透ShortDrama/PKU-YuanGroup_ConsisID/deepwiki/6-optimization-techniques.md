<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 6 Optimization Techniques · fetched 2026-11-12 -->

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/cache_inference/README.md
- tools/cache_inference/teacache_inference_consisid.py
- tools/parallel_inference/README.md
- tools/parallel_inference/README_zh.md
- tools/parallel_inference/parallel_inference_xdit.py
- tools/parallel_inference/parallel_inference_xdit_usp.py

</details>



## Purpose and Scope

This document details the optimization techniques implemented in ConsisID to accelerate inference speed without significant loss of generation quality. Two primary optimization approaches are covered: TeaCache, a single-GPU caching mechanism, and xDiT parallel inference, a multi-GPU parallelization framework. These techniques can dramatically reduce video generation time for ConsisID's identity-preserving text-to-video generation.

## Overview of Optimization Approaches

ConsisID provides two distinct optimization strategies that can be applied based on available hardware resources and performance requirements:

```mermaid
graph LR
    A["ConsisID Base Pipeline"] --> B{"Optimization Strategy"}
    
    B --> C["TeaCache"]
    B --> D["xDiT Parallel Inference"]
    
    C --> E["Single-GPU Optimization"]
    C --> F["Caches Intermediate Results"]
    C --> G["1.6x-2.7x Speedup"]
    
    D --> H["Multi-GPU Distribution"]
    D --> I["Distributes Computation Across GPUs"]
    D --> J["Up to 3.2x Speedup"]
```

Sources: `tools/cache_inference/README.md`, `tools/parallel_inference/README.md`

## TeaCache Inference

TeaCache is a training-free optimization technique that caches intermediate results during the diffusion process, skipping unnecessary computations when the change between diffusion steps is minimal.

### How TeaCache Works

TeaCache implements a modified forward pass in the ConsisIDTransformer3DModel that monitors the relative L1 distance between consecutive timestep embeddings. When this distance falls below a configurable threshold, the system reuses previous residual computations instead of recalculating them, significantly reducing inference time.

```mermaid
flowchart TD
    A["Input: latents, text_embeddings, timestep"] --> B["Calculate timestep embedding"]
    B --> C{"Is first or last step?"}
    C -->|"Yes"| D["Process normally, reset accumulated distance"]
    C -->|"No"| E["Calculate relative L1 distance between current and previous embeddings"]
    E --> F{"Is accumulated distance < threshold?"}
    F -->|"Yes"| G["Reuse previous residual computations"]
    F -->|"No"| H["Process normally, reset accumulated distance"]
    G --> I["Return denoised latents"]
    D --> I
    H --> I
```

Sources: `tools/cache_inference/teacache_inference_consisid.py:18-196`

The core of the TeaCache implementation lies in the modified `teacache_forward` function, which adds a caching mechanism to the transformer's forward pass. The method tracks changes between consecutive diffusion steps using a polynomial rescaling function that estimates the importance of each step's computation.

### Configuration and Performance

TeaCache offers configurable performance through the `rel_l1_thresh` parameter, allowing users to balance speed and quality according to their needs:

| Configuration          | Speedup | Latency (H100) | Quality Impact |
|------------------------|:-------:|:--------------:|:--------------:|
| Original ConsisID      |   1.0x  |     ~110s      |      None      |
| TeaCache (0.1)         |   1.6x  |     ~70s       |      Low       |
| TeaCache (0.15)        |   2.1x  |     ~53s       |    Moderate    |
| TeaCache (0.20)        |   2.7x  |     ~41s       |    Noticeable  |

Usage of TeaCache is straightforward through the provided script:

```
python3 tools/cache_inference/teacache_inference_consisid.py --rel_l1_thresh 0.1
```

Sources: `tools/cache_inference/README.md:8-12`, `tools/cache_inference/teacache_inference_consisid.py:202-205`

## xDiT Parallel Inference

xDiT offers multi-GPU parallelization strategies for ConsisID, distributing the workload across multiple GPUs to accelerate inference significantly.

### Parallelization Strategies

xDiT implements several parallel computation approaches:

```mermaid
graph TD
    A["xDiT Parallel Inference"] --> B["Ulysses Attention"]
    A --> C["Ring Attention"]
    A --> D["CFG Parallelism"]
    
    B --> B1["Distributes attention computation across GPUs"]
    C --> C1["Optimizes communication pattern for sequence parallel"]
    D --> D1["Distributes classifier-free guidance computation"]
    
    B1 --> E["Parallel Processing"]
    C1 --> E
    D1 --> E
    
    E --> F["Reduced Inference Time"]
```

Sources: `tools/parallel_inference/parallel_inference_xdit.py`, `tools/parallel_inference/parallel_inference_xdit_usp.py`

The key components include:

1. **CFG Parallelism**: Distributes the conditional and unconditional inference across different GPUs
2. **Ulysses Attention**: Partitions the attention computation across GPUs
3. **Ring Attention**: Optimizes the communication pattern for sequence-parallel computation

The implementation modifies the transformer forward pass to split computation along different dimensions depending on the parallelization strategy:

```mermaid
flowchart TD
    A["ConsisIDTransformer3DModel"] --> B["parallelize_transformer()"]
    B --> C["Split hidden states by CFG degree"]
    B --> D["Split hidden states by sequence parallel degree"]
    B --> E["Split rotary embeddings"]
    B --> F["Apply xFuserConsisIDAttnProcessor2_0"]
    
    C & D & E & F --> G["Execute forward pass"]
    G --> H["All-gather results across GPUs"]
    H --> I["Return combined output"]
```

Sources: `tools/parallel_inference/parallel_inference_xdit_usp.py:31-124`

### Performance Analysis

The performance of xDiT parallel inference varies with the number of GPUs and the specific parallelization configuration:

| GPUs | Ulysses Degree | Ring Degree | CFG Parallel | Inference Time |
|:----:|:--------------:|:-----------:|:------------:|:--------------:|
|  1   |       1        |      1      |      1       |    114.87s     |
|  2   |       1        |      1      |      2       |     59.72s     |
|  4   |       1        |      2      |      2       |     40.68s     |
|  6   |       1        |      3      |      2       |     35.78s     |

The optimal configuration (6 GPUs with 1 Ulysses degree, 3 Ring degree, and 2 CFG parallel) provides a 3.21x speedup compared to single-GPU inference, reducing the generation time for a 49-frame video from ~115s to ~36s.

Sources: `tools/parallel_inference/README.md:9-23`

### Usage

To use xDiT parallel inference with ConsisID, a multi-GPU environment is required. The xDiT framework provides a command-line interface with various configuration options:

```
python tools/parallel_inference/parallel_inference_xdit.py --data_parallel_degree 1 --ulysses_degree 1 --ring_degree 3 --cfg_degree 2
```

For more advanced configurations with USP (Unified Sequence Parallelism):

```
python tools/parallel_inference/parallel_inference_xdit_usp.py --data_parallel_degree 1 --ulysses_degree 1 --ring_degree 3 --cfg_degree 2
```

Sources: `tools/parallel_inference/parallel_inference_xdit.py:20-116`, `tools/parallel_inference/parallel_inference_xdit_usp.py:125-252`

## Comparison and Recommendations

Based on hardware availability and performance requirements, the following recommendations can guide your optimization choice:

```mermaid
flowchart TD
    A["Choose Optimization Strategy"] --> B{"Multiple GPUs Available?"}
    
    B -->|"No"| C["Use TeaCache"]
    B -->|"Yes"| D["Use xDiT Parallel Inference"]
    
    C --> E{"Quality Priority?"}
    E -->|"High"| F["TeaCache (0.1): 1.6x speedup"]
    E -->|"Medium"| G["TeaCache (0.15): 2.1x speedup"]
    E -->|"Low"| H["TeaCache (0.2): 2.7x speedup"]
    
    D --> I{"Number of GPUs?"}
    I -->|"2"| J["2 GPUs: up to 1.9x speedup"]
    I -->|"4"| K["4 GPUs: up to 2.8x speedup"]
    I -->|"6+"| L["6+ GPUs: up to 3.2x speedup"]
```

Sources: `tools/cache_inference/README.md`, `tools/parallel_inference/README.md`

## Summary

ConsisID offers two powerful optimization techniques that significantly reduce inference time for identity-preserving video generation:

1. **TeaCache**: A single-GPU optimization providing up to 2.7x speedup through efficient caching of intermediate results
2. **xDiT Parallel Inference**: A multi-GPU optimization offering up to 3.2x speedup through advanced parallelization strategies

These optimizations make ConsisID more practical for real-world applications by reducing generation time without significantly compromising output quality.

---

