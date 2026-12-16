<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 5 LLM Integration · fetched 2026-11-17 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [demo/demo_rms_norm.py](demo/demo_rms_norm.py)
- [demo/qwen2.5/demo.py](demo/qwen2.5/demo.py)
- [demo/qwen2.5/models/modeling_qwen2.py](demo/qwen2.5/models/modeling_qwen2.py)
- [demo/qwen2.5/models/rope.py](demo/qwen2.5/models/rope.py)
- [demo/qwen3/demo.py](demo/qwen3/demo.py)
- [demo/qwen3/models/modeling_qwen3.py](demo/qwen3/models/modeling_qwen3.py)
- [demo/reference_mugraphs/qwen_mlp_part2.py](demo/reference_mugraphs/qwen_mlp_part2.py)
- [python/mirage/global_config.py](python/mirage/global_config.py)
- [python/mirage/graph_dataset.py](python/mirage/graph_dataset.py)
- [python/mirage/mpk/__init__.py](python/mirage/mpk/__init__.py)
- [python/mirage/mpk/models/qwen3/builder.py](python/mirage/mpk/models/qwen3/builder.py)
- [python/mirage/mpk/models/utils.py](python/mirage/mpk/models/utils.py)
- [python/mirage/mpk/mpk.py](python/mirage/mpk/mpk.py)
- [python/mirage/utils.py](python/mirage/utils.py)
- [python/mirage/version.py](python/mirage/version.py)

</details>



This document provides an overview of how to integrate Mirage with large language models (LLMs) for optimized inference. Mirage offers two primary approaches: (1) the **Persistent Kernel** approach that compiles entire LLM inference workloads into a single megakernel, and (2) the **Selective Optimization** approach that optimizes individual operations as drop-in replacements for PyTorch kernels.

The Persistent Kernel approach is the recommended method for production LLM serving, as it achieves the lowest possible latency by eliminating kernel launch overhead and CPU-GPU synchronization. For full details on the Persistent Kernel system, see [Persistent Kernel System](#3). For selective optimization techniques, see [Graph API System](#2) and [Superoptimization](#2.4). For implementation examples, see [Integration Patterns](#5.1), [Qwen Model Example](#5.2), and [Demo Examples and Use Cases](#5.3).

## Integration Approaches

Mirage provides two complementary strategies for optimizing LLM inference:

**Diagram: Two Approaches to LLM Integration**

```mermaid
graph TB
    subgraph APPROACH1["Approach 1: Persistent Kernel (Recommended)"]
        PK_MODEL["LLM Model Weights<br/>(HuggingFace)"]
        PK_API["mpk = mi.PersistentKernel(...)"]
        PK_ATTACH["mpk.attach_input(torch_tensor)"]
        PK_LAYERS["Layer Definitions:<br/>mpk.embed_layer()<br/>mpk.rmsnorm_layer()<br/>mpk.linear_layer()<br/>mpk.paged_attention_layer()<br/>mpk.silu_mul_layer()"]
        PK_COMPILE["mpk.compile()"]
        PK_EXEC["mpk() - Single Kernel"]
        
        PK_MODEL --> PK_API
        PK_API --> PK_ATTACH
        PK_ATTACH --> PK_LAYERS
        PK_LAYERS --> PK_COMPILE
        PK_COMPILE --> PK_EXEC
    end
    
    subgraph APPROACH2["Approach 2: Selective Optimization (Alternative)"]
        KN_MODEL["Existing PyTorch Model"]
        KN_GRAPH["graph = mi.new_kernel_graph()"]
        KN_OPS["graph.new_input()<br/>graph.rms_norm()<br/>graph.matmul()<br/>graph.mul()"]
        KN_SUPER["graph.superoptimize()"]
        KN_CALL["optimized_graph(inputs=...)"]
        
        KN_MODEL --> KN_GRAPH
        KN_GRAPH --> KN_OPS
        KN_OPS --> KN_SUPER
        KN_SUPER --> KN_CALL
    end
    
    PK_EXEC -.-> BENEFIT1["✓ Lowest latency (sub-ms)<br/>✓ Single kernel launch<br/>✓ Zero CPU intervention<br/>✓ Task-graph scheduling"]
    KN_CALL -.-> BENEFIT2["✓ Drop-in replacement<br/>✓ Gradual integration<br/>✓ Mix with existing code<br/>✓ Operation-level optimization"]
```

### Approach 1: Persistent Kernel (Recommended)

The Persistent Kernel approach compiles the entire LLM inference workflow into a single GPU megakernel. The kernel remains resident on the device and uses internal task-graph scheduling to execute all operations. This eliminates kernel launch overhead and CPU-GPU synchronization, achieving the lowest possible latency [README.md:14-14]().

**Key Classes**: `mi.PersistentKernel` [python/mirage/mpk/mpk.py](), `mi.mpk.spec_decode_class` [demo/qwen3/demo.py:82-88]()

**Layer APIs**: `mpk.embed_layer()`, `mpk.rmsnorm_layer()`, `mpk.linear_layer()`, `mpk.paged_attention_layer()`, `mpk.silu_mul_layer()`, `mpk.allreduce_layer()` [README.md:84-94]().

This approach is demonstrated in [demo/qwen3/demo.py]() and detailed in [Persistent Kernel System](#3). For a structured way to register these models, Mirage uses a `GraphBuilder` pattern [python/mirage/mpk/models/qwen3/builder.py:13-13]().

### Approach 2: Selective Optimization (Alternative)

The Selective Optimization approach uses `KNGraph` to superoptimize individual operations or fused operation sequences. The resulting optimized kernels can be used as drop-in replacements for PyTorch operations within existing model implementations.

**Key Classes**: `mi.kernel.Graph` (KNGraph), `mi.threadblock.Graph` (TBGraph) [demo/demo_rms_norm.py:10-18]().

**Graph Operations**: `graph.new_input()`, `graph.rms_norm()`, `graph.matmul()`, `graph.mul()`, `graph.silu()`, `graph.mark_output()`, `graph.superoptimize()` [demo/qwen2.5/models/modeling_qwen2.py:140-157]().

This approach is demonstrated in [demo/qwen2.5/models/modeling_qwen2.py:138-157]() and detailed in [Graph API System](#2).

Sources: [README.md:12-29](), [demo/qwen3/demo.py:82-105](), [demo/qwen2.5/models/modeling_qwen2.py:133-172](), [python/mirage/mpk/models/qwen3/builder.py:1-13]()

## Key Components of LLM Integration

The following diagram maps high-level LLM operations to their Mirage implementations across both approaches:

**Diagram: LLM Operations to Mirage Components**

```mermaid
graph TB
    subgraph LLM_OPS["Common LLM Operations"]
        EMB["Token Embedding"]
        NORM["RMSNorm"]
        LINEAR["Linear Projection"]
        ATTN["Attention (QKV)"]
        MLP["MLP (Gate + Up + Down)"]
        RESIDUAL["Residual Connection"]
        FINAL["LM Head + Argmax"]
        ALLRED["Multi-GPU AllReduce"]
    end
    
    subgraph MPK_IMPL["Persistent Kernel APIs"]
        MPK_EMB["mpk.embed_layer()"]
        MPK_NORM["mpk.rmsnorm_layer()"]
        MPK_LINEAR["mpk.linear_layer()"]
        MPK_ATTN["mpk.paged_attention_layer()"]
        MPK_SILU["mpk.silu_mul_layer()"]
        MPK_RESIDUAL["mpk.linear_with_residual_layer()"]
        MPK_ARGMAX["mpk.argmax_partial_layer()<br/>mpk.argmax_reduce_layer()"]
        MPK_ALLRED["mpk.allreduce_layer()"]
    end
    
    subgraph KN_IMPL["KNGraph APIs"]
        KN_NORM["graph.rms_norm()"]
        KN_MM["graph.matmul()"]
        KN_MUL["graph.mul()"]
        KN_SILU["graph.silu()"]
        KN_DIV["graph.div()"]
        KN_EXP["graph.exp()"]
        KN_RED["graph.reduction()"]
    end
    
    EMB --> MPK_EMB
    NORM --> MPK_NORM
    NORM --> KN_NORM
    LINEAR --> MPK_LINEAR
    LINEAR --> KN_MM
    ATTN --> MPK_ATTN
    ATTN --> KN_MM
    MLP --> MPK_SILU
    MLP --> KN_SILU
    MLP --> KN_MUL
    RESIDUAL --> MPK_RESIDUAL
    FINAL --> MPK_ARGMAX
    ALLRED --> MPK_ALLRED
```

### Operation Mapping Table

| LLM Operation | Persistent Kernel Layer | KNGraph Operations | Notes |
|--------------|-------------------------|-------------------|-------|
| Token Embedding | `mpk.embed_layer()` | N/A | [python/mirage/mpk/models/qwen3/builder.py:122]() |
| RMSNorm | `mpk.rmsnorm_layer()` | `graph.rms_norm()` | [demo/demo_rms_norm.py:14]() |
| Linear (QKV, Gate/Up, Down) | `mpk.linear_layer()` | `graph.matmul()` | [demo/qwen3/demo.py:22]() |
| Linear + Residual | `mpk.linear_with_residual_layer()` | `graph.matmul()` + fusion | [python/mirage/mpk/models/qwen3/builder.py:137]() |
| Paged Attention | `mpk.paged_attention_layer()` | `graph.matmul()` + `graph.exp()` | [demo/demo_group_query_attention.py:11-12]() |
| SiLU + Multiply | `mpk.silu_mul_layer()` | `graph.silu()` + `graph.mul()` | [demo/qwen2.5/models/modeling_qwen2.py:154-155]() |
| AllReduce | `mpk.allreduce_layer()` | N/A | [demo/qwen3/demo.py:168]() |

Sources: [demo/qwen3/demo.py:14-30](), [demo/qwen2.5/models/modeling_qwen2.py:138-157](), [python/mirage/mpk/models/qwen3/builder.py:120-140]()

## Persistent Kernel Integration Workflow

The Persistent Kernel approach follows a structured workflow to compile LLM inference into a megakernel:

**Diagram: Persistent Kernel Compilation Flow**

```mermaid
graph TB
    LOAD["Load Model Weights<br/>from HuggingFace"]
    INIT["mpk = mi.PersistentKernel(...)<br/>Configure workers, schedulers, buffers"]
    ATTACH["Attach Input Tensors<br/>mpk.attach_input(torch_tensor)"]
    DEFINE["Define Layer Graph<br/>mpk.embed_layer()<br/>mpk.rmsnorm_layer()<br/>mpk.linear_layer()<br/>mpk.paged_attention_layer()"]
    TASK["Generate Task Graph<br/>mpk.kn_graph.generate_task_graph()"]
    COMPILE["Compile to CUDA<br/>mpk.compile()"]
    EXEC["Execute Megakernel<br/>mpk()"]
    
    LOAD --> INIT
    INIT --> ATTACH
    ATTACH --> DEFINE
    DEFINE --> TASK
    TASK --> COMPILE
    COMPILE --> EXEC
```

### PersistentKernel Initialization

The `mi.PersistentKernel` class is instantiated with configuration parameters that define the execution environment:

**Key Parameters**:
- `world_size`, `mpi_rank`: Multi-GPU configuration [README.md:51-52]()
- `num_workers`, `num_local_schedulers`: CTA allocation [README.md:53-54]()
- `meta_tensors`: Dictionary of control tensors (`step`, `tokens`) [README.md:62-63]()

Sources: [README.md:47-63](), [python/mirage/utils.py:33-53]()

### Layer Definition Pattern

Layers are defined by chaining `mpk.*_layer()` calls. The system automatically infers dependencies and constructs the task graph [README.md:84-98]().

```python
# Example: RMSNorm followed by Linear projection [README.md:86-93]
mpk.rmsnorm_linear_layer(
    input=x,
    weight_norm=w_norm,
    weight_linear=w_qkv,
    output=attn_in,
    grid_dim=(96, 1, 1),
    block_dim=(128, 1, 1),
)
```

Sources: [README.md:86-93](), [python/mirage/mpk/models/qwen3/builder.py:120-150]()

### Task Graph Generation and Compilation

After defining all layers, the task graph is generated and compiled [README.md:100-106]().

```python
# Compile to CUDA kernel
mpk.compile()

# Execute the megakernel
mpk()
```

Sources: [README.md:100-106]()

## Code Entity Reference

### Persistent Kernel Code Entities

**Diagram: Persistent Kernel Class Relationships**

```mermaid
graph TB
    subgraph DEMO["Demo Script"]
        DEMO_PY["demo/qwen3/demo.py"]
    end
    
    subgraph BUILDER["Model Builder"]
        Q3B["Qwen3Builder<br/>python/mirage/mpk/models/qwen3/builder.py"]
        REG["register_model_builder()"]
    end
    
    subgraph MPK["Mirage Persistent Kernel"]
        PK["mi.PersistentKernel<br/>python/mirage/mpk/mpk.py"]
        LAYERS["Layer APIs:<br/>embed_layer()<br/>rmsnorm_layer()<br/>linear_layer()<br/>paged_attention_layer()"]
    end
    
    subgraph UTILS["Utilities"]
        GET_CONFIG["mi.get_configurations_from_gpu()<br/>python/mirage/utils.py:33"]
        SHUFFLE["mpk.shuffle_tensors()<br/>python/mirage/mpk/models/utils.py:50"]
    end
    
    DEMO_PY --> PK
    DEMO_PY --> Q3B
    Q3B --> REG
    
    PK --> LAYERS
    DEMO_PY --> GET_CONFIG
    Q3B --> SHUFFLE
```

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `mi.PersistentKernel` | [README.md:50]() | Main MPK class, manages task graph and compilation |
| `Qwen3Builder` | [python/mirage/mpk/models/qwen3/builder.py:13]() | Handles weight loading and MPK graph construction for Qwen3 |
| `mpk.shuffle_tensors()` | [python/mirage/mpk/models/utils.py:50]() | Interleave weight tensors for task balance |
| `mi.get_configurations_from_gpu()` | [python/mirage/utils.py:33]() | Auto-detect worker/scheduler counts based on GPU SM count |
| `grid_for_rmsnorm_linear_layer` | [python/mirage/mpk/models/utils.py:3]() | Logic to determine optimal grid size for fused layers |

### Selective Optimization Code Entities

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `Qwen2MLP.superoptimize_kernels()` | [demo/qwen2.5/models/modeling_qwen2.py:138]() | Create optimized kernels for MLP via KNGraph |
| `mi.new_kernel_graph()` | [demo/demo_rms_norm.py:10]() | Create new KNGraph for optimization |
| `graph.superoptimize()` | [demo/demo_rms_norm.py:18]() | Search for optimal implementation for a kernel graph |

Sources: [demo/qwen3/demo.py:1-100](), [demo/qwen2.5/models/modeling_qwen2.py:1-200](), [python/mirage/utils.py:33-53](), [python/mirage/mpk/models/utils.py:1-130]()

## Choosing an Integration Approach

| Criteria | Persistent Kernel | Selective Optimization |
|----------|-------------------|------------------------|
| **Latency Goal** | Sub-millisecond per-token | Moderate improvement over PyTorch |
| **Integration Effort** | Moderate (define full layer graph) | Low (drop-in replacements) |
| **Multi-GPU** | Native support via NVSHMEM | Requires manual synchronization |
| **Speculative Decoding** | Built-in support | Not supported |
| **Compilation Time** | Minutes (CUDA compile) | Seconds (superoptimize search) |

### When to Use Persistent Kernel

Use the Persistent Kernel approach when:
- **Latency is critical**: The megakernel approach achieves 1.2x to 6.7x speedup [README.md:14]().
- **Multi-GPU execution**: Tensor parallelism is integrated into the megakernel [demo/qwen3/demo.py:168]().
- **Speculative decoding**: Built-in support for `promptlookup` and `lookahead` strategies [demo/qwen3/demo.py:82-87]().

### When to Use Selective Optimization

Use Selective Optimization when:
- **Incremental adoption**: You want to optimize specific hotspots like `RMSNorm` or `MLP` [demo/qwen2.5/models/modeling_qwen2.py:138-157]().
- **Mixed execution**: Need to mix Mirage kernels with existing PyTorch/FlashInfer kernels [demo/qwen2.5/models/modeling_qwen2.py:35-37]().

Sources: [README.md:12-15](), [demo/qwen3/demo.py:82-105](), [demo/qwen2.5/models/modeling_qwen2.py:138-171]()

## Advanced Features

### Speculative Decoding

The Persistent Kernel approach supports speculative decoding strategies to accelerate token generation [demo/qwen3/demo.py:82-107](). Configuration is handled during the model building phase [python/mirage/mpk/models/qwen3/builder.py:115-120]().

### Multi-GPU Execution

Multi-GPU execution uses NVSHMEM for zero-copy remote GPU access during operations like AllReduce [README.md:81-82](). The number of workers and schedulers must be tuned based on the physical SM count [python/mirage/utils.py:25-53]().

### Weight Shuffling for Load Balancing

To balance workload across CTAs, Mirage provides `shuffle_tensors` [python/mirage/mpk/models/utils.py:50](). This is used to interleave Q, K, and V weights so that each worker CTA processes a balanced set of attention heads [python/mirage/mpk/models/utils.py:51-55]().

Sources: [demo/qwen3/demo.py:82-107](), [python/mirage/utils.py:25-53](), [python/mirage/mpk/models/utils.py:50-130]()

---

