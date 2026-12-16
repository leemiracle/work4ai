<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 8 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This document describes how LTX-2 integrates with external tools and platforms. The primary external integrations are **ComfyUI** for node-based visual workflows and **HuggingFace Model Hub** for model distribution and weight management.

## Integration Overview

LTX-2 connects to external systems to provide alternative user interfaces and distribute pre-trained model weights. These integrations enable users to access LTX-2 capabilities through visual workflows and automatically download required components during setup.

```mermaid
graph TB
    subgraph "LTX-2 Core System"
        CORE["ltx-core Package<br/>(packages/ltx-core/)"]
        PIPELINES["ltx-pipelines Package<br/>(packages/ltx-pipelines/)"]
        LOADER["SingleGPUModelBuilder<br/>(packages/ltx-core/src/ltx_core/loader/builder.py)"]
    end
    
    subgraph "External Platforms"
        COMFY["ComfyUI-LTXVideo<br/>Visual Node System"]
        HF_HUB["HuggingFace Hub<br/>Model Distribution"]
        GEMMA_HUB["Google Gemma Hub<br/>Text Encoder Assets"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI Scripts<br/>ltx_pipelines.distilled"]
        UI["ComfyUI Nodes<br/>Visual Workflow"]
    end
    
    HF_HUB -->|"downloads .safetensors"| LOADER
    GEMMA_HUB -->|"downloads config/weights"| LOADER
    
    LOADER --> CORE
    CORE --> PIPELINES
    
    PIPELINES --> CLI
    PIPELINES --> UI
    
    COMFY -->|"wraps"| PIPELINES
```

**Sources:** [packages/ltx-pipelines/README.md:1-15](), [packages/ltx-core/README.md:1-14](), [packages/ltx-core/README.md:62-76]()

---

## ComfyUI Integration

ComfyUI is a node-based interface for video generation workflows. LTX-2 provides a dedicated ComfyUI integration that enables visual workflow construction for all pipeline types, including two-stage generation, distilled inference, and IC-LoRA control.

For details, see [ComfyUI Integration](#8.1).

### Integration Architecture

The ComfyUI integration exposes LTX-2 components as nodes. It utilizes specific mapping logic to bridge ComfyUI's internal key structures with LTX-2's model weights, particularly for the asymmetric dual-stream transformer. The `SDOps` utility in `ltx-core` handles the remapping of keys during the loading process [packages/ltx-core/src/ltx_core/loader/sd_ops.py:10-10]().

```mermaid
graph LR
    subgraph "ComfyUI Node Space"
        CN_TRANS["LTX-2 Transformer Node"]
        CN_VAE["LTX-2 VAE Node"]
        CN_LORA["LTX-2 LoRA Stack"]
    end
    
    subgraph "Code Entity Space (ltx-core)"
        LTX_MOD["LTXModel<br/>(packages/ltx_core/src/ltx_core/model/transformer/model.py)"]
        MAP["LTXV_MODEL_COMFY_RENAMING_MAP"]
        VAE_ENC["VideoEncoder<br/>(packages/ltx_core/src/ltx_core/model/video_vae/encoder.py)"]
        VAE_DEC["VideoDecoder<br/>(packages/ltx_core/src/ltx_core/model/video_vae/decoder.py)"]
    end
    
    CN_TRANS -- "uses" --> MAP
    MAP -- "initializes" --> LTX_MOD
    CN_VAE -- "wraps" --> VAE_ENC
    CN_VAE -- "wraps" --> VAE_DEC
```

**Sources:** [packages/ltx-core/README.md:57-61](), [packages/ltx-core/src/ltx_core/loader/sd_ops.py:6-10](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:11-11]()

---

## HuggingFace Model Hub

The HuggingFace Model Hub serves as the primary distribution platform for LTX-2 model weights. This includes the base checkpoints (dev and distilled), spatial upscalers, various control LoRAs, and the required Gemma 3 text encoder assets.

For details, see [HuggingFace Model Hub](#8.2).

### Repository Structure and Assets

LTX-2 model assets are distributed across multiple HuggingFace repositories, organized by component type and purpose. All weights are provided in `safetensors` format for secure and fast loading [packages/ltx-core/README.md:57-61]().

| Component | HuggingFace Repository | Key Assets |
|-----------|------------------------|------------|
| **Base Model** | `Lightricks/LTX-2` | `ltx-2-22b-dev.safetensors`, `ltx-2-22b-distilled.safetensors` |
| **Upscalers** | `Lightricks/LTX-2` | `ltx-2-spatial-upscaler-x2.safetensors` |
| **Text Encoder** | `google/gemma-3-12b` | `model.safetensors`, `tokenizer.json` |
| **Control LoRAs** | `Lightricks/LTX-2-LoRAs` | `ltx-2-22b-ic-lora-union-control.safetensors` |

**Sources:** [packages/ltx-pipelines/README.md:23-31](), [packages/ltx-core/README.md:57-61]()

### Loading Workflow

The loading system bridges the downloaded files into the LTX-2 code entities. The `SingleGPUModelBuilder` uses `SDOps` to handle weight remapping and LoRA fusion during the instantiation process [packages/ltx-core/README.md:62-76]().

```mermaid
graph TB
    subgraph "HuggingFace Space"
        HF_FILE["ltx-2-22b-dev.safetensors"]
        GEMMA_DIR["Gemma 3 Directory"]
    end
    
    subgraph "Code Entity Space (ltx-core/ltx-pipelines)"
        UTILS["hf_hub_utils"]
        BUILDER["SingleGPUModelBuilder<br/>(packages/ltx_core/src/ltx_core/loader/builder.py)"]
        SD_OPS["SDOps<br/>(packages/ltx_core/src/ltx_core/loader/sd_ops.py)"]
        GEMMA_ENC["GemmaTextEncoder<br/>(packages/ltx_core/src/ltx_core/text_encoders/gemma/model.py)"]
    end
    
    HF_FILE -- "downloaded via" --> UTILS
    UTILS -- "path provided to" --> BUILDER
    BUILDER -- "uses" --> SD_OPS
    GEMMA_DIR -- "loaded by" --> GEMMA_ENC
```

**Sources:** [packages/ltx-core/README.md:62-97](), [packages/ltx-core/src/ltx_core/loader/sd_ops.py:6-10](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:6-12]()

---

