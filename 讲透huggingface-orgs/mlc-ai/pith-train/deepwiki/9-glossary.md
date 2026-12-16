<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 9 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/estimate-memory/SKILL.md](.claude/skills/estimate-memory/SKILL.md)
- [README.md](README.md)
- [examples/convert_checkpoint/README.md](examples/convert_checkpoint/README.md)
- [pithtrain/dualpipe/dualpipev.py](pithtrain/dualpipe/dualpipev.py)
- [pithtrain/dualpipe/execution.py](pithtrain/dualpipe/execution.py)
- [pithtrain/layers/deepgemm_fp8_linear.py](pithtrain/layers/deepgemm_fp8_linear.py)
- [pithtrain/layers/factory.py](pithtrain/layers/factory.py)
- [pithtrain/layers/group_linear.py](pithtrain/layers/group_linear.py)
- [pithtrain/models/deepseek_v2_lite.py](pithtrain/models/deepseek_v2_lite.py)
- [pithtrain/models/gpt_oss.py](pithtrain/models/gpt_oss.py)
- [pithtrain/modules/distributed.py](pithtrain/modules/distributed.py)
- [pithtrain/modules/load_balance.py](pithtrain/modules/load_balance.py)
- [pithtrain/operators/all_to_all.py](pithtrain/operators/all_to_all.py)
- [pithtrain/operators/deepgemm_fp8_quantize.py](pithtrain/operators/deepgemm_fp8_quantize.py)
- [pithtrain/operators/ep_dispatch.py](pithtrain/operators/ep_dispatch.py)
- [pithtrain/operators/ring_attention.py](pithtrain/operators/ring_attention.py)
- [pithtrain/operators/token_scatter.py](pithtrain/operators/token_scatter.py)
- [pyproject.toml](pyproject.toml)
- [tests/operators/test_ring_attention.py](tests/operators/test_ring_attention.py)
- [tests/test_fsdp.sh](tests/test_fsdp.sh)
- [tests/test_grouped_linear_correctness.py](tests/test_grouped_linear_correctness.py)
- [tools/memory_estimator/__main__.py](tools/memory_estimator/__main__.py)
- [tools/tests/test_memory_estimator.py](tools/tests/test_memory_estimator.py)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and abbreviations used throughout PithTrain. It serves as a technical reference for onboarding engineers to understand the mapping between domain concepts and their implementation in the code.

## Distributed Parallelism (4D Mesh)

PithTrain utilizes a 4D parallelism strategy, sharding the model and data across four distinct dimensions. This is managed by the `DistributedCtx` and `DistributedCfg` classes.

| Term | Abbreviation | Description | Implementation Pointer |
| :--- | :--- | :--- | :--- |
| **Pipeline Parallelism** | **PP** | Sharding model layers across different ranks. | `DualPipeV` in [pithtrain/dualpipe/dualpipev.py:39-62]() |
| **Data Parallelism** | **DP** | Replicating the model (or shards) across ranks to process different data samples. | `dp_size` in [pithtrain/modules/distributed.py:180-186]() |
| **Context Parallelism** | **CP** | Sharding the sequence dimension (context) across ranks. | `zigzag_forward` in [pithtrain/operators/ring_attention.py:141-147]() |
| **Expert Parallelism** | **EP** | Distributing MoE experts across different ranks. | `expert_parallel_size` in [pithtrain/modules/distributed.py:42-48]() |

### Device Mesh Axis Ordering
The 4D mesh is initialized with a specific order: `(PP, DP, CP, EP)`. This ordering ensures that the most communication-intensive axes (**CP** for Ring Attention and **EP** for MoE All-to-All) are the innermost dimensions, typically residing within the same NVLink domain to maximize throughput [pithtrain/modules/distributed.py:165-186]().

## Pipeline Engine Concepts

### DualPipeV
A V-shaped bidirectional pipeline parallelism scheduler. Unlike traditional 1F1B schedules, DualPipeV splits the model into two halves (forming a 'V') to overlap the forward and backward passes of different micro-batches [pithtrain/dualpipe/dualpipev.py:40-55]().

### 5-Stage Decomposition
PithTrain decomposes a standard Transformer layer into five discrete stages to enable fine-grained computation-communication overlap [pithtrain/dualpipe/dualpipev.py:17-23]():

1.  **Stage 1 (Attention):** Includes LayerNorm, Attention, and Expert selection [pithtrain/dualpipe/execution.py:75-97]().
2.  **Stage 2 (Dispatch):** The All-to-All communication to send tokens to their assigned experts [pithtrain/dualpipe/execution.py:131-160]().
3.  **Stage 3 (MLP):** The actual computation of the Expert/MLP layers [pithtrain/dualpipe/execution.py:216-248]().
4.  **Stage 4 (Combine):** The All-to-All communication to bring tokens back from experts [pithtrain/dualpipe/execution.py:280-305]().
5.  **Stage 5 (Aggregate):** Final weighted sum and residual connection [pithtrain/dualpipe/execution.py:348-375]().

### IntermediateTensors
A pre-allocated data structure used to store activations and gradients between the 5 stages. This avoids the overhead of dynamic memory allocation during the training loop [pithtrain/dualpipe/dualpipev.py:90-112]().

**Sources:** [pithtrain/dualpipe/dualpipev.py:1-112](), [pithtrain/dualpipe/execution.py:1-375](), [pithtrain/modules/distributed.py:1-204]()

## Operator and Layer Terms

### Grouped GEMM
A technique where multiple independent Matrix Multiplications (GEMMs) with different M-dimensions (but same N and K) are launched in a single kernel. In PithTrain, this is used for MoE expert computation where each expert receives a different number of tokens [pithtrain/layers/group_linear.py:1-19]().

### Token Scatter / Gather
The process of reordering tokens into a packed format suitable for Grouped GEMM.
*   **Scatter:** Reorders tokens by expert assignment and adds zero-padding for alignment [pithtrain/operators/token_scatter.py:153-161]().
*   **Gather:** The reverse operation, returning tokens to their original sequence order.

### Zigzag Ring Attention
A context parallelism implementation where the sequence is split into `2 * cp_size` chunks. Chunks are assigned to ranks in a "zigzag" pattern (e.g., for `cp_size=4`, rank 0 gets chunks 0 and 7) to balance the causal workload across all ranks [pithtrain/operators/ring_attention.py:1-26]().

### MLA (Multi-head Latent Attention)
An attention mechanism that uses a compressed latent vector for Key and Value, significantly reducing KV cache size. PithTrain implements a "pass the latent" optimization for CP, where the compressed latent is rotated around the ring instead of the full KV heads [pithtrain/operators/ring_attention.py:200-220]().

### YaRN (Yet another RoPE extensioN)
A positional embedding scaling technique used to extend the context length of models like DeepSeek and GPT-OSS [pithtrain/models/gpt_oss.py:72-96](), [pithtrain/models/deepseek_v2_lite.py:98-118]().

**Sources:** [pithtrain/operators/token_scatter.py:1-161](), [pithtrain/operators/ring_attention.py:1-220](), [pithtrain/models/gpt_oss.py:1-160](), [pithtrain/models/deepseek_v2_lite.py:1-118]()

## System Architecture Diagrams

### From Natural Language Space to Code Entities (Pipeline)

This diagram maps the conceptual 5-stage pipeline to the specific execution functions and data structures.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Attention Stage"]
        B["EP Dispatch"]
        C["Expert Computation"]
        D["EP Combine"]
        E["Residual Aggregate"]
    end

    subgraph "Code Entity Space (execution.py)"
        A --> S1["stage1_f() / stage1_b()"]
        B --> S2["stage2_f() / stage2_b()"]
        C --> S3["stage3_f() / stage3_b()"]
        D --> S4["stage4_f() / stage4_b()"]
        E --> S5["stage5_f() / stage5_b()"]
    end

    subgraph "State Management"
        S1 & S2 & S3 & S4 & S5 --> IT["IntermediateTensors"]
        S3 --> WGS["WeightGradStore"]
    end
```
**Sources:** [pithtrain/dualpipe/execution.py:5-9](), [pithtrain/dualpipe/dualpipev.py:115-116](), [pithtrain/dualpipe/dualpipev.py:34-36]()

### From Natural Language Space to Code Entities (MoE Dispatch)

This diagram maps the MoE routing logic to the Triton-accelerated operators.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Router["Expert Selection"]
        Prep["Dispatch Preparation"]
        Scatter["Token Reordering"]
        GEMM["Expert MatMul"]
    end

    subgraph "Code Entity Space (operators/)"
        Router --> EP_PREP["moe_ep_prepare_dispatch()"]
        Prep --> CGO["_compute_group_offsets_kernel"]
        Scatter --> SFGG["ScatterForGroupedGemm"]
        GEMM --> GL["GroupLinear / GroupLinearFunc"]
    end
    
    subgraph "Files"
        EP_PREP --- F1["ep_dispatch.py"]
        CGO & SFGG --- F2["token_scatter.py"]
        GL --- F3["layers/group_linear.py"]
    end
```
**Sources:** [pithtrain/operators/ep_dispatch.py:20-24](), [pithtrain/operators/token_scatter.py:35-47](), [pithtrain/operators/token_scatter.py:153-161](), [pithtrain/layers/group_linear.py:13-19]()

## Training Infrastructure Terms

### Load Balance Loss
A penalty term added to the MoE router to ensure tokens are distributed evenly across experts. PithTrain supports three levels:
*   **Micro-batch:** Calculated locally per micro-batch [pithtrain/modules/load_balance.py:37-45]().
*   **Global-batch:** Synchronized across DP/EP ranks via all-reduce [pithtrain/modules/load_balance.py:70-82]().
*   **Sequence-level:** Normalized by full sequence length across CP ranks [pithtrain/modules/load_balance.py:135-147]().

### Fail-fast Excepthook
A custom exception handler that uses `os._exit(1)` to bypass the default NCCL drain. This prevents the training process from hanging indefinitely when one rank crashes while others are waiting for a collective [pithtrain/modules/distributed.py:139-163]().

### SlottedDefault
A base class for configuration objects that uses Python `__slots__` for memory efficiency and provides default value handling [pithtrain/modules/distributed.py:18-24]().

**Sources:** [pithtrain/modules/load_balance.py:1-147](), [pithtrain/modules/distributed.py:139-163](), [pithtrain/modules/distributed.py:18-24]()