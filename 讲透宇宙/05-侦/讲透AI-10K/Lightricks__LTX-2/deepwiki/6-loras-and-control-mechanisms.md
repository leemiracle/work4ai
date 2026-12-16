<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 6 LoRAs and Control Mechanisms · fetched 2026-11-19 -->

# LoRAs and Control Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py](packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py)
- [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py](packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py)

</details>



## Purpose and Scope

This document provides an overview of the Low-Rank Adaptation (LoRA) system in LTX-2, explaining the available LoRA types, their purposes, and how they integrate with the model architecture. LoRAs enable efficient fine-tuning and control mechanisms without modifying the full model weights.

For detailed information about specific LoRA types, see:
- [Distilled LoRA](#6.1) — Fast Stage 2 refinement and distilled sigma schedules.
- [IC-LoRAs for Control](#6.2) — Union control, inpainting, and reference conditioning.
- [Camera Control LoRAs](#6.3) — Cinematic movement adapters (dolly, jib, static).

For information about training custom LoRAs, see [Video Generation Modes](#5.5.1). For details on the LoRA fusion implementation, see [Inference Optimization](#4.13).

## LoRA Overview

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning technique that adds trainable low-rank matrices to existing model weights. In LTX-2, LoRAs serve three primary purposes:

1. **Model Distillation** - The Distilled LoRA adapts the base model for faster inference.
2. **Image/Video Control** - IC-LoRAs enable conditioning on reference signals by appending reference tokens to the input stream via `VideoConditionByReferenceLatent` [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:162-170]().
3. **Camera Control** - Camera LoRAs add cinematic motion control to generated videos.

### LoRA Weight Structure

Each LoRA consists of two low-rank matrices that are multiplied together to form a delta that modifies the base model weights.

**LoRA Fusion Formula**: `fused_weight = original_weight + (lora_B @ lora_A) * strength`

Sources: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:44-60]()

## LoRA Categories

### 1. Distilled LoRA

The Distilled LoRA is used with the base (non-distilled) checkpoint to achieve faster inference while maintaining quality. It adapts the model for reduced-step generation, specifically for Stage 2 refinement using fixed sigma schedules like `STAGE_2_DISTILLED_SIGMAS` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:35-37]().

| Property | Value |
|----------|-------|
| **Filename** | `ltx-2.3-22b-distilled-lora-384-1.1.safetensors` |
| **Required For** | `TI2VidTwoStagesPipeline`, `TI2VidOneStagePipeline` |
| **Not Required For** | `DistilledPipeline`, `ICLoraPipeline` |
| **Purpose** | Enable faster inference with fewer steps (e.g., 8 steps) |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:35-37](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:65-67]()

### 2. IC-LoRAs (In-Context LoRA)

IC-LoRAs enable control-based generation by conditioning on reference signals. These models are often trained with specific downscale factors, which the `ICLoraPipeline` reads from metadata using `read_lora_reference_downscale_factor` to ensure the reference video matches training conditions [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-38]().

| LoRA Type | Filename | Control Signal |
|-----------|----------|----------------|
| **Union Control** | `ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors` | Multi-modal control (edges, depth, etc.) |
| **Motion Track** | `ltx-2.3-22b-ic-lora-motion-track-control-ref0.5.safetensors` | Trajectory/Motion control |
| **Detailer** | `ltx-2-19b-ic-lora-detailer.safetensors` | High-frequency detail enhancement |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-50](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:152-172]()

### 3. Camera Control LoRAs

Camera Control LoRAs add cinematic camera movements to generation. They are applied as optional adapters during the model loading or inference phase.

| LoRA Type | Examples | Camera Movement |
|-----------|----------|-----------------|
| **Dolly** | Dolly In, Dolly Out | Forward/Backward movement |
| **Jib** | Jib Up, Jib Down | Vertical movement |
| **Static** | Static | Locked camera/No motion |

## Pipeline Integration

Different pipelines have different LoRA requirements and support:

### Pipeline-LoRA Compatibility Matrix

| Pipeline | Distilled LoRA | IC-LoRAs | Camera LoRAs |
|----------|----------------|----------|--------------|
| `TI2VidTwoStagesPipeline` | Required | Not used | Optional |
| `TI2VidOneStagePipeline` | Required | Not used | Optional |
| `DistilledPipeline` | Not used | Not used | Optional |
| `ICLoraPipeline` | Not used | Required (one) | Not used |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:59-68](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:103-124]()

## LoRA Fusion Implementation

LoRAs are applied to the base model through a fusion process that computes and adds weight deltas.

### Fusion Logic Flow
The following diagram illustrates how the `apply_loras` function in `fuse_loras.py` bridges the abstract concept of LoRA weights into the actual model state dict.

```mermaid
graph TB
    subgraph "Input Space"
        MODEL_SD["Model StateDict"]
        LORA_SDS["list[LoraStateDictWithStrength]"]
    end
    
    subgraph "ltx_core.loader.fuse_loras"
        ITER["apply_loras() loop"]
        PREP["_prepare_deltas()"]
        FUSE_OP["calculate_weight_float8_()"]
        BF16_OP["Standard bf16 add"]
    end
    
    subgraph "Model Weight Space"
        WEIGHT["transformer.blocks.N.attn.to_q"]
        LORA_A["prefix.lora_A.weight"]
        LORA_B["prefix.lora_B.weight"]
    end
    
    MODEL_SD --> ITER
    LORA_SDS --> ITER
    ITER --> PREP
    PREP --> LORA_A
    PREP --> LORA_B
    ITER --> BF16_OP
    BF16_OP --> WEIGHT
    ITER --> FUSE_OP
    FUSE_OP --> WEIGHT
```

### Key Functions

**`apply_loras`**: Main fusion function.
- Location: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:63-100]()
- Process: Iterates over model weights, computes LoRA deltas, and adds them to weights.

**`_prepare_deltas`**: Compute LoRA delta for a single weight.
- Location: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:44-60]()
- Extracts `lora_A.weight` and `lora_B.weight` for a given key prefix.
- Computes delta: `torch.matmul(lora_B * strength, lora_A)`.

**`calculate_weight_float8_`**: Special fusion for float8 weights.
- Location: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:38-41]()
- Uses custom kernels for efficient float8 operations.

Sources: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:1-101]()

## LoRA Storage and Identification

LoRAs are distributed as `.safetensors` files. The system identifies target layers by matching the prefix in the LoRA state dict to the model's weight keys. IC-LoRAs specifically include metadata about their spatial and temporal scaling.

### Entity Mapping Diagram

```mermaid
graph LR
    subgraph "LoRA File Entity (.safetensors)"
        LA["'transformer.blocks.0.attn.to_q.lora_A.weight'"]
        LB["'transformer.blocks.0.attn.to_q.lora_B.weight'"]
        META_DS["metadata: reference_downscale_factor"]
    end

    subgraph "LTXModel Entity"
        TQ["LTXModel.transformer.blocks[0].attn.to_q"]
    end

    subgraph "Code Logic (ltx_pipelines.iclora_utils)"
        FIND["_prepare_deltas()"]
        ADD["apply_loras()"]
        READ_META["read_lora_reference_downscale_factor()"]
        APPEND_COND["append_ic_lora_reference_video_conditionings()"]
    end

    LA --> FIND
    LB --> FIND
    FIND --> ADD
    ADD --> TQ
    META_DS --> READ_META
    READ_META --> APPEND_COND
```

Sources: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:48-50](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-49](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:93-111]()

---

