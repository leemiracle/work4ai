<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 7 Model Packages · fetched 2026-11-13 -->

# Model Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/models/qwen3/ar.py](unirl/models/qwen3/ar.py)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)

</details>



Model packages in UniRL provide the unified interface for multimodal models, ensuring that the same weights and logic are used across rollout (sampling) and training (replay). Each package adheres to a shared contract involving a **Bundle**, a **Pipeline**, and multiple **Stages**.

### The Shared Contract: Bundle, Pipeline, and Stage

To ensure weight consistency between the rollout engine and the training stack, UniRL uses a tiered abstraction model. This is critical for Reinforcement Learning, where the policy being optimized must be the same policy that generated the trajectories.

*   **Bundle**: The owner of the model weights and configuration. It handles loading (often via `from_meta_config` to support FSDP sharding) and ensures that all sub-components share the same underlying `nn.Module` instances [unirl/models/hunyuan_image3/bundle.py:51-51]().
*   **Pipeline**: A high-level orchestrator that composes multiple stages (e.g., text encoder, transformer, VAE) to perform end-to-end tasks like image generation or autoregressive text completion [unirl/models/hunyuan_image3/pipeline.py:69-70]().
*   **Stage**: A modular component representing a single functional unit (e.g., `DiffusionStage` or `ARStage`). Stages implement the `diffuse`/`replay` or `autoregress`/`replay` interfaces required by RL algorithms [unirl/models/qwen3/ar.py:10-15]().

#### System Architecture: Model Component Hierarchy

The following diagram illustrates how these entities relate in the "Code Entity Space":

| Entity | Role in Codebase |
| :--- | :--- |
| `Bundle` | Weight management and initialization (e.g., `HunyuanImage3Bundle`). |
| `Pipeline` | Task orchestration (e.g., `HunyuanImage3Pipeline`). |
| `Stage` | Algorithmic interface (e.g., `Qwen3ARStage`, `DiffusionStage`). |
| `Segment` | Data container for trajectories (e.g., `TextSegment`, `LatentSegment`). |

**Model Component Relationship**
```mermaid
graph TD
    subgraph "Code Entity Space"
        B["Bundle (e.g. HunyuanImage3Bundle)"]
        P["Pipeline (e.g. HunyuanImage3Pipeline)"]
        S1["Stage 1 (e.g. ARStage)"]
        S2["Stage 2 (e.g. DiffusionStage)"]
        Seg["Segment (e.g. TextSegment)"]
    end

    B -->|Provides Weights| P
    P -->|Orchestrates| S1
    P -->|Orchestrates| S2
    S1 -->|Produces/Consumes| Seg
    S2 -->|Produces/Consumes| Seg
```
Sources: [unirl/models/hunyuan_image3/bundle.py:51-51](), [unirl/models/hunyuan_image3/pipeline.py:69-70](), [unirl/models/qwen3/ar.py:10-15]()

### Weight Consistency and Synchronization

In a **Colocated** setup, the `Trainer` instantiates a single `Bundle` that is shared by both the `RolloutEngine` and the `TrainStack`. This ensures that any gradient updates applied by the optimizer are immediately visible to the next rollout phase without explicit copying [unirl/trainer/pe.py:107-119]().

In a **Separate** setup (e.g., using `vLLM-Omni`), weights are synchronized from the training ranks to the engine ranks via a `WeightSync` bridge. The `Bundle` config defines the `param_prefix` used to route these updates correctly [examples/unified_model/hi3_vllmomni.yaml:17-19]().

### Autoregressive (AR) Model Packages
AR packages (such as Qwen3, QwenVL, and QwenImage) focus on token-by-token generation. They implement a `_replay_aware_forward` patch that allows the model to compute log-probabilities for an entire sequence in a single teacher-forced pass during training, while using a KV-cache optimized loop during rollout [unirl/models/qwen3/ar.py:39-57]().

*   **Key Entity**: `TextSegment` (stores tokens and log-probs).
*   **Sampling**: Controlled by `ARSamplingParams` (temperature, top-p, top-k).

For details, see [Autoregressive Model Packages (Qwen3, QwenVL, QwenImage)](#7.1).

### Diffusion Model Packages
Diffusion packages (SD3, Flux, WAN, HunyuanVideo) manage the denoising process. They utilize a `DiffusionStage` that supports `diffuse` (adding noise), `predict_noise_at_step` (for NFT algorithms), and `replay` (recomputing scores for FlowGRPO/DPPO) [unirl/models/hunyuan_image3/pipeline.py:71-72]().

*   **Key Entity**: `LatentSegment` (stores $x_t$ trajectories and sigmas).
*   **SDE Integration**: Uses `FlowSDEStrategy` or `DanceSDEStrategy` for the sampling math.

For details, see [Diffusion Model Packages (SD3, Flux2-Klein, WAN, HunyuanVideo, Bagel)](#7.2).

### Unified Model Packages (HunyuanImage3)
The HunyuanImage3 (HI3) package represents a unified MoE transformer that can operate in both AR and Diffusion modes. It uses a single backbone and a single LoRA adapter to handle "think/recaption" (AR) and "image generation" (Diffusion) tasks simultaneously [examples/unified_model/hi3_vllmomni.yaml:4-9]().

**Unified Model Data Flow**
```mermaid
graph LR
    subgraph "Trainer Logic"
        UT["UnifiedModelTrainer"]
        TS["UnifiedModelTrainStack"]
    end

    subgraph "Model Components"
        HIB["HunyuanImage3Bundle"]
        HIP["HunyuanImage3Pipeline"]
        MOE["MoE Transformer Backbone"]
    end

    UT -->|Uses| TS
    TS -->|Updates| MOE
    HIB -->|Loads| MOE
    HIP -->|Wraps| MOE
    HIP -->|AR Mode| AR["gen_text"]
    HIP -->|DiT Mode| DiT["gen_image"]
```
Sources: [examples/unified_model/hi3_vllmomni.yaml:4-13](), [unirl/trainer/pe.py:47-47]()

For details, see [HunyuanImage3 Unified Model Package](#7.3).

### Model-Specific Configurations
Each model package includes a `PipelineConfig` that defines precision (e.g., `bf16` for weights, `fp32` for log-probs) and architectural constants like the `shift` for Flow Matching schedules [examples/unified_model/hi3_vllmomni.yaml:52-60]().

| Feature | AR Models | Diffusion Models |
| :--- | :--- | :--- |
| **Output Type** | `TextSegment` | `LatentSegment` |
| **Core Kernel** | `ARStep` (Sampling) | `SDEStrategy` (Denoising) |
| **Training Loss** | GRPO (Log-prob ratio) | FlowGRPO / NFT (MSE/Score) |
| **Weight Loading** | `from_pretrained` | `from_meta_config` + `materialize` |

Sources: [unirl/types/rollout_req.py:16-21](), [unirl/types/rollout_resp.py:31-40](), [unirl/models/qwen3/ar.py:117-125]()

---

