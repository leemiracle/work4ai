<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Model Configuration · fetched 2026-11-19 -->

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/model_loader.py](packages/ltx-trainer/src/ltx_trainer/model_loader.py)

</details>



This document describes the `ModelConfig` component of the LTX-2 trainer configuration system, which controls base model paths, training mode selection, and checkpoint loading. It explains how the trainer resolves components from both monolithic and split checkpoint packs, including the transformer, VAEs, and text encoders.

## Purpose and Scope

The `ModelConfig` class defines the foundational model settings required to initialize a training session. It specifies:

1.  **Model checkpoint path**: Location of the LTX-2 transformer weights (monolith or split).
2.  **Text encoder path**: Location of the Gemma text encoder model (directory or packed safetensors).
3.  **VAE and Upsampler paths**: Optional paths to override components in split-pack scenarios.
4.  **Training mode**: Whether to use LoRA adapters or full fine-tuning.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:50-73](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:4-14]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "LtxTrainerConfig Root"
        Root["LtxTrainerConfig"]
    end
    
    subgraph "ModelConfig Section"
        MC["ModelConfig"]
        MP["model_path: str"]
        TEP["text_encoder_path: str"]
        VVP["video_vae_path: Optional[str]"]
        AVP["audio_vae_path: Optional[str]"]
        USP["upsampler_path: Optional[str]"]
        TM["training_mode: Literal['lora', 'full']"]
    end
    
    subgraph "Code Entity Space: Model Loading"
        ML["ltx_trainer.model_loader.load_model"]
        SGMB["ltx_core.loader.SingleGPUModelBuilder"]
        SSMDL["ltx_core.loader.SafetensorsModelStateDictLoader"]
    end
    
    Root --> MC
    MC --> MP
    MC --> TEP
    MC --> VVP
    MC --> AVP
    MC --> USP
    
    MC -- "configures" --> ML
    ML -- "uses" --> SGMB
    ML -- "queries metadata via" --> SSMDL
```

**Diagram: ModelConfig position within LtxTrainerConfig and its association with loading classes.**

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:8-21](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:57-61]()

## Configuration Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `model_path` | `str` | Yes | Path to the LTX-2 transformer checkpoint. |
| `text_encoder_path` | `str` | Yes | Path to Gemma directory or packed `.safetensors` file. |
| `video_vae_path` | `Optional[str]` | No | Path to standalone video VAE (required if using split transformer). |
| `audio_vae_path` | `Optional[str]` | No | Path to standalone audio VAE/Vocoder. |
| `upsampler_path` | `Optional[str]` | No | Path to standalone spatial upsampler. |
| `training_mode` | `Literal["lora", "full"]` | Yes | `"lora"` for adapters, `"full"` for full-rank fine-tuning. |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:54-69](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-115]()

## Component Resolution Logic

LTX-2 supports two checkpoint layouts: **Monoliths** (all components in one file) and **Split Packs** (individual files for transformer, VAE, etc.). The `model_loader` identifies the layout by inspecting SafeTensors metadata.

### Split vs. Monolith Detection
The function `is_split_transformer` checks if the `model_path` metadata contains a `transformer` section but lacks `vae`, `audio_vae`, or `vocoder` sections. If a split pack is detected, the trainer requires explicit paths for the other components.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:64-83]()

### Text Encoder and Projections
LTX-2.5 split packs move text projection weights (connectors) into the packed text-encoder safetensors. The `embedding_weight_paths` function handles this by returning a tuple of paths (transformer and text encoder) if the text encoder is a safetensors file.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-115]()

### Video Scale Factors
During training, video latents are often precomputed. However, the transformer needs to know the compression factors (e.g., 32x32x8) to correctly calculate RoPE positions. The `read_video_scale_factors` function extracts this from the `model_path` metadata using `SpatioTemporalScaleFactors.from_model_config`.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:46-61]()

## Model Loading Implementation

The trainer uses `SingleGPUModelBuilder` from `ltx-core` to instantiate components.

```mermaid
graph LR
    subgraph "ltx_trainer.model_loader"
        LM["load_model()"]
        RVVP["resolve_video_vae_path()"]
        RAVP["resolve_audio_vae_path()"]
    end

    subgraph "ltx_core.loader.SingleGPUModelBuilder"
        SGMB["SingleGPUModelBuilder.build()"]
        TC["LTXModelConfigurator"]
        VC["VideoEncoderConfigurator"]
        AC["AudioEncoderConfigurator"]
    end

    subgraph "Model Instances"
        LTXM["LTXModel"]
        VE["VideoEncoder/Decoder"]
        AE["AudioEncoder/Decoder"]
    end

    LM -- "resolves paths" --> RVVP
    LM -- "resolves paths" --> RAVP
    LM -- "calls build()" --> SGMB
    SGMB -- "configures" --> TC
    SGMB -- "configures" --> VC
    SGMB -- "configures" --> AC
    TC --> LTXM
    VC --> VE
    AC --> AE
```

**Diagram: Path resolution and component building flow.**

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-138](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-158]()

### Key Functions
*   **`load_transformer`**: Instantiates the `LTXModel` using `SingleGPUModelBuilder`. [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-158]()
*   **`load_text_encoder`**: Loads the `LTXGemmaTextEncoder`. Supports `load_in_8bit` for VRAM efficiency. [packages/ltx-trainer/src/ltx_trainer/model_loader.py:190-213]()
*   **`load_video_vae_encoder` / `decoder`**: Loads VAE components for latent processing or validation. [packages/ltx-trainer/src/ltx_trainer/model_loader.py:75-119]()

## Memory Optimization: Blockwise Quantization

For low-VRAM training (e.g., 24GB-32GB GPUs), the trainer applies blockwise quantization to the transformer.

```mermaid
graph TD
    subgraph "ltx_trainer.quantization.quantize_model"
        QM["quantize_model()"]
        BQ["_quantize_blockwise()"]
    end

    subgraph "Quantization Loop"
        Move["block.to(device)"]
        Quant["optimum.quanto.quantize()"]
        Freeze["optimum.quanto.freeze()"]
        Return["block.to('cpu')"]
    end

    QM --> BQ
    BQ -- "for each transformer block" --> Move
    Move --> Quant --> Freeze --> Return
```

**Diagram: Memory-efficient block-by-block quantization process.**

The `_quantize_blockwise` function minimizes peak VRAM by moving only one transformer block to the GPU at a time during the quantization process. Specific sensitive layers like `adaln` and `patchify_proj` are excluded to preserve quality.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]()

## YAML Configuration Examples

### Standard Monolith LoRA
```yaml
model:
  model_path: "checkpoints/ltx-video-2b-v0.9.safetensors"
  text_encoder_path: "models/gemma-2-2b-it"
  training_mode: "lora"
```

### Split Pack Configuration
When using a split pack where the transformer is separate from the VAE:
```yaml
model:
  model_path: "checkpoints/split/transformer.safetensors"
  video_vae_path: "checkpoints/split/vae.safetensors"
  text_encoder_path: "checkpoints/split/gemma_packed.safetensors"
  training_mode: "lora"
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:106-115](), [packages/ltx-trainer/docs/configuration-reference.md:54-69]()

---

