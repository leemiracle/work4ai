<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 5 Operator Library · fetched 2026-11-18 -->

# Operator Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pithtrain/operators/__init__.py](pithtrain/operators/__init__.py)

</details>



The `pithtrain/operators/` layer is the foundation of the framework's performance, containing fused Triton kernels and library-backed operators for compute- and communication-critical paths [docs/architecture.md:33-33]().

## Design Philosophy: The Reference Rule

A strict architectural rule in PithTrain is that **every operator must ship with a PyTorch reference implementation** [docs/architecture.md:52-52](). This allows for:
1.  **Correctness Validation**: Optimized kernels can be compared against the reference in single-GPU unit tests (e.g., `test_clamped_swiglu.py`) [docs/architecture.md:108-111]().
2.  **Debugging**: If a fused kernel is suspected of causing instability, the engine can fall back to the reference implementation to isolate the issue.
3.  **Readability**: The reference implementation serves as executable documentation for the mathematical operation being performed.

## Operator Categories

The library is categorized into four main functional areas, each optimized for the specific demands of MoE and transformer training.

### Expert Parallelism (EP) Pipeline
The EP operators handle the complex task of routing tokens to experts across different GPUs. This pipeline is highly optimized to replace dozens of standard PyTorch launches with a few fused kernels.
*   **Key Entities**: `moe_ep_prepare_dispatch`, `direct_all_to_all`, `scatter_for_grouped_gemm`.
*   **Role**: Manages token deduplication, cross-rank communication with padding alignment, and preparing jagged tensors for expert computation.
*   For details, see [Expert Parallelism Operators (Dispatch, All-to-All, Token Scatter)](#5.1).

### FP8 Training Path
PithTrain provides first-class support for FP8 training using DeepGEMM-backed kernels and custom Triton quantization logic.
*   **Key Entities**: `deepgemm_fp8_quantize.py`, `FP8Linear`, `FP8WeightCacheControl`.
*   **Role**: Handles rowwise/blockwise quantization and manages weight caching across micro-batches to maximize throughput on Hopper and Blackwell architectures.
*   For details, see [FP8 Training: Quantization and Linear Layers](#5.2).

### Grouped GEMM
To efficiently process tokens assigned to different experts, PithTrain uses Grouped GEMM operators that operate on "jagged" or "packed" tensor formats.
*   **Key Entities**: `GroupLinear`, `GroupLinearFunc`, `WeightGradStore`.
*   **Role**: Executes multiple independent matrix multiplications in a single kernel launch and manages deferred weight gradient accumulation for zero-bubble pipeline scheduling.
*   For details, see [GroupLinear and Grouped GEMM](#5.3).

### Attention and Activations
Fused kernels for the standard transformer block components, including state-of-the-art attention and specialized MoE activations.
*   **Key Entities**: `flash_attn_v4.py`, `clamped_swiglu.py`, `indexed_bias_add.py`.
*   **Role**: Provides optimized forward and backward passes for SWIGLU (with alpha=1.702), attention sinks, and high-performance attention via FlashAttention-4.
*   For details, see [Attention and Activation Operators](#5.4).

## System-to-Code Mapping

The following diagrams illustrate how natural language concepts in the operator library map to specific code entities and how they interact during a training step.

### Operator Execution Flow
This diagram shows how operators are invoked during the 5-stage decoder layer execution.

```mermaid
graph TD
    subgraph "Compute Stream"
        S1["Stage 1: forward_attn"] --> OP1["flash_attn_v4.py"]
        S1 --> OP2["moe_ep_prepare_dispatch"]
        S3["Stage 3: forward_mlp"] --> OP3["GroupLinear / FP8GroupLinear"]
        S5["Stage 5: forward_aggregate"] --> OP4["clamped_swiglu.py"]
    end

    subgraph "Communication Stream"
        S2["Stage 2: Dispatch"] --> OP5["direct_all_to_all"]
        S4["Stage 4: Combine"] --> OP6["direct_all_to_all"]
    end

    S1 -.->|"Routing Metadata"| S2
    S2 -.->|"Gathered Tokens"| S3
    S3 -.->|"Expert Outputs"| S4
    S4 -.->|"MoE Outs"| S5
```
**Sources:** [docs/architecture.md:68-78](), [pithtrain/models/interface.py:90-93]()

### FP8 Operator Infrastructure
This diagram maps the FP8 training concepts to the specific classes and files implementing them.

```mermaid
graph BT
    subgraph "pithtrain/operators/deepgemm_fp8_quantize.py"
        Q1["Rowwise Quant"]
        Q2["Blockwise Quant"]
    end

    subgraph "pithtrain/layers/factory.py"
        F1["Linear Factory"]
    end

    subgraph "pithtrain/layers/deepgemm_fp8_linear.py"
        L1["FP8Linear"]
        L2["FP8GroupLinear"]
    end

    Q1 --> L1
    Q2 --> L2
    L1 --> F1
    L2 --> F1
```
**Sources:** [docs/architecture.md:108-111](), [pithtrain/layers/factory.py:1-20]()

## Summary Table

| Category | Primary Files | Key Optimization |
| :--- | :--- | :--- |
| **MoE Routing** | `moe_ep_prepare_dispatch.py`, `direct_all_to_all.py` | Fused token deduplication and padded comms |
| **FP8** | `deepgemm_fp8_quantize.py`, `deepgemm_fp8_linear.py` | Architecture-specific scaling (e8m0/fp32) |
| **GEMM** | `group_linear.py`, `weight_grad_store.py` | Over-allocation safety and deferred Wgrad |
| **Core Ops** | `flash_attn_v4.py`, `clamped_swiglu.py` | Fused activation + gate kernels |

**Sources:** [docs/architecture.md:29-33](), [docs/architecture.md:45-54]()

---

