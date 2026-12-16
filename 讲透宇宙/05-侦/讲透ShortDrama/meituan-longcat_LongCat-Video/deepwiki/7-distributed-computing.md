<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 7 Distributed Computing · fetched 2026-11-12 -->

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/context_parallel/ulysses_wrapper.py

</details>



## Purpose and Scope

This document describes LongCat-Video's distributed computing infrastructure, which enables efficient multi-GPU inference through context parallelism (CP). The system partitions the spatial-temporal dimensions of video latents across multiple GPUs, allowing for the generation of high-resolution, long-duration videos that exceed the VRAM capacity of a single device.

This page provides a high-level overview of the distributed architecture and 2D device mesh organization. For deep technical details on specific implementations, see:
- [Context Parallelism](#7.1) — Details on 2D mesh topology, spatial splitting logic, and `GatherFunction2D`/`SplitFunction2D` autograd operations.
- [Multi-GPU Inference Setup](#7.2) — Practical guide to initializing the distributed environment and configuring `context_parallel_size`.

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:1-219](), [README.md:88-123]()

---

## Context Parallelism Overview

Context parallelism is the primary distributed strategy in LongCat-Video. Unlike standard data parallelism, CP splits the input sequence (video tokens) along spatial dimensions while keeping a full copy of the model weights on each GPU.

### System Architecture to Code Mapping

The following diagram bridges the high-level distributed concepts to the specific code entities in the `context_parallel` module.

**Distributed System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Distributed Environment"
        Init["init_context_parallel()"]
        Mesh["Device Mesh (dp x cp)"]
        Util["context_parallel_util.py"]
    end

    subgraph "Communication Logic"
        A2A["all_to_all()"]
        UlyWrap["ulysses_wrapper()"]
        UlyUtil["ulysses_wrapper.py"]
    end

    subgraph "Tensor Operations"
        Split2D["split_tensor_in_cp_2d()"]
        Gather2D["GatherFunction2D"]
        SplitF2D["SplitFunction2D"]
    end

    Init -- "creates" --> Mesh
    Mesh -- "managed by" --> Util
    Util -- "implements" --> Split2D
    Util -- "implements" --> Gather2D
    Util -- "implements" --> SplitF2D

    UlyUtil -- "uses" --> A2A
    UlyWrap -- "calls" --> A2A
    A2A -- "queries" --> Util
```
**Sources:** [longcat_video/context_parallel/context_parallel_util.py:13-38](), [longcat_video/context_parallel/ulysses_wrapper.py:7-116]()

---

## 2D Device Mesh Architecture

LongCat-Video organizes GPUs into a 2D mesh structure defined by `(dp_size, cp_size)`. This allows for a hybrid approach where multiple context-parallel groups can operate as data-parallel replicas.

| Entity | Code Reference | Role |
| :--- | :--- | :--- |
| **DP Group** | `get_dp_group()` | Handles data parallelism (replicated models). |
| **CP Group** | `get_cp_group()` | Handles context parallelism (split spatial dimensions). |
| **Mesh Initialization** | `init_device_mesh` | Creates the 2D topology in `init_context_parallel`. |

The mesh is initialized in `longcat_video/context_parallel/context_parallel_util.py` [26-34](). For details on rank management and topology, see [Context Parallelism](#7.1).

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:26-34](), [longcat_video/context_parallel/context_parallel_util.py:57-74]()

---

## Distributed Communication Primitives

The system provides specialized communication functions to handle the movement of video latents between GPUs during inference.

### Ulysses All-to-All
The system utilizes a "Ulysses" style attention mechanism where sequence dimensions and head dimensions are swapped via all-to-all communication. This is implemented in `ulysses_wrapper.py` and allows the attention mechanism to compute global context while tokens are distributed.

**Ulysses Communication Flow**
```mermaid
graph LR
    subgraph "Input State"
        Q1["Query (Split Seq)"]
        K1["Key (Split Seq)"]
        V1["Value (Split Seq)"]
    end

    subgraph "ulysses_a2a_in"
        A2A_In["all_to_all()"]
    end

    subgraph "Attention Computation"
        Attn["Local Attention<br/>(Full Seq, Split Heads)"]
    end

    subgraph "ulysses_a2a_out"
        A2A_Out["all_to_all()"]
    end

    Q1 & K1 & V1 --> A2A_In
    A2A_In --> Attn
    Attn --> A2A_Out
    A2A_Out --> Final["Output (Split Seq)"]
```
**Sources:** [longcat_video/context_parallel/ulysses_wrapper.py:87-116]()

### Spatial Splitting and Gathering
Tensors are partitioned spatially using `split_tensor_in_cp_2d` [91-121](). This function ensures that the height and width dimensions are divisible by the context parallel factors. Conversely, `GatherFunction2D` [142-173]() reconstructs the full video latent from the distributed chunks before final VAE decoding.

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:91-121](), [longcat_video/context_parallel/context_parallel_util.py:142-173]()

---

## Performance and Constraints

- **Divisibility**: The `world_size` must be a multiple of `context_parallel_size` [19-20]().
- **Spatial Constraints**: Sequence dimensions $H$ and $W$ must be divisible by the respective split factors [103-106]().
- **Communication Stream**: The system uses a dedicated CUDA stream (`cp_stream`) for distributed operations to overlap communication with computation where possible [50-54]().

For instructions on how to launch multi-GPU sessions and configure these parameters, see [Multi-GPU Inference Setup](#7.2).

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:19-20](), [longcat_video/context_parallel/context_parallel_util.py:50-54](), [longcat_video/context_parallel/context_parallel_util.py:103-106]()

---

