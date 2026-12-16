<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 4 Model Implementations · fetched 2026-11-18 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/user-guide.md](docs/user-guide.md)
- [pithtrain/dualpipe/overlap.py](pithtrain/dualpipe/overlap.py)
- [pithtrain/models/__init__.py](pithtrain/models/__init__.py)
- [pithtrain/models/interface.py](pithtrain/models/interface.py)

</details>



PithTrain supports several Mixture-of-Experts (MoE) model families, all designed around a unified 5-stage execution contract. This architecture allows the [DualPipeV Pipeline Engine](#2) to interleave computation and communication seamlessly across different hardware configurations (Hopper/Blackwell).

## The 5-Stage Decoder Layer Abstraction

The central design principle of PithTrain is the decomposition of a transformer decoder layer into five distinct stages. This split is strategically placed at expert-parallel (EP) communication boundaries to maximize overlap between the compute stream and the communication stream.

| # | Stage | Responsibility | Execution Stream |
|---|---|---|---|
| 1 | **Attention** | LayerNorm → Attention → LayerNorm → Expert Routing | Compute |
| 2 | **Dispatch** | All-to-all: Send tokens to ranks holding their assigned experts | **Communication** |
| 3 | **MLP** | Expert / MLP computation on received tokens | Compute |
| 4 | **Combine** | All-to-all: Gather expert outputs back to originating ranks | **Communication** |
| 5 | **Aggregate** | Weighted sum of expert outputs + Residual connection | Compute |

For a detailed breakdown of the interface and the `factory.py` mechanism that handles BF16 vs. FP8 linear layers, see **[Model Protocol and Layer Interface](#4.1)**.

Sources: [docs/architecture.md:61-78](), [pithtrain/dualpipe/overlap.py:4-7]()

## Code Entity Mapping: Model Interface

The following diagram bridges the natural language stages to the specific code entities defined in the `ModelProtocol` and `DecoderLayerProtocol`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Stage 1: Attention & Routing"]
        S2["Stage 2: Dispatch (All-to-All)"]
        S3["Stage 3: MLP / Expert Kernels"]
        S4["Stage 4: Combine (All-to-All)"]
        S5["Stage 5: Aggregate & Residual"]
    end

    subgraph "Code Entity Space: DecoderLayerProtocol"
        direction LR
        S1_C["forward_attn()"]
        S3_C["forward_mlp()"]
        S5_C["forward_aggregate()"]
        REF_C["reference_forward()"]
    end

    subgraph "Code Entity Space: DualPipeV Engine"
        S2_C["stage2_f (overlap.py)"]
        S4_C["stage4_f (overlap.py)"]
    end

    S1 --> S1_C
    S2 --> S2_C
    S3 --> S3_C
    S4 --> S4_C
    S5 --> S5_C
    
    style S2_C stroke-dasharray: 5 5
    style S4_C stroke-dasharray: 5 5
```
Sources: [pithtrain/models/interface.py:33-68](), [pithtrain/dualpipe/overlap.py:121-141](), [docs/architecture.md:84-93]()

## Supported Model Families

PithTrain provides self-contained implementations for several major MoE architectures. Each model implements the `ModelProtocol` [pithtrain/models/interface.py:69-76](), allowing them to be swapped into the training task with minimal configuration changes.

### [GPT-OSS Model (20B and 120B)](#4.2)
A robust MoE architecture featuring Grouped Query Attention (GQA) with attention sinks, YaRN rotary embeddings, and clamped SwiGLU activations. It utilizes a token scatter pipeline for efficient grouped GEMMs and supports massive scaling up to 120B parameters.
*   **Key Files:** `pithtrain/models/gpt_oss.py`

### [DeepSeek-V2-Lite Model](#4.3)
Implements Multi-head Latent Attention (MLA) to compress KV latents, significantly reducing memory overhead during inference and training. It integrates with DualPipeV via `IntermediateTensors` and uses a mix of dense and MoE layers.
*   **Key Files:** `pithtrain/models/deepseek_v2_lite.py`

### [Qwen3 MoE Model](#4.4)
The Qwen3 implementation demonstrates a clean application of the 5-stage protocol. It includes a specific 30B-A3B variant optimized for high-memory nodes (H200/B200) and showcases the default parallelism mesh for 8-GPU setups.
*   **Key Files:** `pithtrain/models/qwen3_moe.py`

Sources: [docs/user-guide.md:35-50](), [docs/architecture.md:113-114]()

## Implementation Contract

All models must satisfy the `ModelProtocol`, which ensures they provide the necessary components for the pipeline engine to function across different `PP` (Pipeline Parallel) ranks.

```mermaid
classDiagram
    class ModelProtocol {
        <<interface>>
        +embed_tokens: Optional[nn.Module]
        +norm: Optional[nn.Module]
        +lm_head: Optional[nn.Module]
        +layers: Dict[str, DecoderLayerProtocol]
    }
    class DecoderLayerProtocol {
        <<interface>>
        +idx: int
        +mlp: DecoderLayerMlpProtocol
        +forward_attn(hidden_states) ForwardAttnOutput
        +forward_mlp(gathered_tokens, expert_idxs, expand_idx) Tensor
        +forward_aggregate(moe_outs, moe_local_idxs, topk_weight, residual) Tensor
        +reference_forward(hidden_states) Tensor
    }
    ModelProtocol "1" *-- "many" DecoderLayerProtocol
```
Sources: [pithtrain/models/interface.py:33-76]()

### Reference Forward
Every layer must implement `reference_forward` [pithtrain/models/interface.py:39-43](). This is a standard, non-decomposed forward pass used by the `validate-correctness` tool to ensure that the optimized 5-stage execution produces results identical to a vanilla implementation.

### Layer Factory
Models do not instantiate `nn.Linear` directly. Instead, they use the `LayerFactory` in `pithtrain/layers/factory.py` to toggle between standard BF16 linear layers and optimized FP8 kernels (DeepGEMM) based on the `TrainingCfg`.

Sources: [docs/architecture.md:108-111]()

---

