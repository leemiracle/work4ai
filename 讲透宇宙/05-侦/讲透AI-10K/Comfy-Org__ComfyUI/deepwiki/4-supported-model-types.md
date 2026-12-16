<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 4 Supported Model Types · fetched 2026-11-19 -->

# Supported Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)

</details>



## Purpose and scope

This page provides a high-level map of model families supported by ComfyUI and points to child pages for architecture-specific details. The codebase includes model configuration and sampling abstractions, model-family implementations, and latent formats for image, video, audio, and other modalities. [comfy/model_base.py:19-87](), [comfy/latent_formats.py:4-20](), [comfy/sd.py:8-29]()

For details on model loading and runtime patching, see [Model Management System](#2.5). For details on sampling algorithms, see [Sampling System](#3.2). [comfy/model_base.py:102-159]()

**Sources:** [comfy/model_base.py:19-87](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-20](), [comfy/sd.py:8-29]()

## Overview of Model Architecture System

ComfyUI represents model families with configuration classes and architecture implementations. For example, `comfy/supported_models.py` defines configuration classes such as `SD15` and `SD20`, while `comfy/model_base.py` imports a range of image, video, audio, and specialized model implementations. [comfy/supported_models.py:54-142](), [comfy/model_base.py:19-87]()

The model type and latent format are separate but related concepts: `ModelType` identifies sampling parameterizations, while `LatentFormat` provides latent properties and conversion methods. [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23]()

**Sources:** [comfy/supported_models.py:54-142](), [comfy/model_base.py:19-87](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23]()

### Model Type Enumeration

`ModelType` includes categories such as `EPS`, `V_PREDICTION`, `EDM`, `STABLE_CASCADE`, `FLOW`, `FLUX`, `FLOW_COSMOS`, and `FLOW_AV`. The `model_sampling()` function maps these categories to sampling implementations. [comfy/model_base.py:102-159]()

**Sources:** [comfy/model_base.py:102-159]()

### Model Detection and Initialization Pipeline

`detect_unet_config()` uses checkpoint state-dictionary keys to identify architecture signatures and derive configuration data. The visible detection logic includes branches for MMDiT-style joint blocks and Stable Cascade. This section is a high-level description of detection; model-family matching and loading details belong on [Model Management System](#2.5). [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

**Sources:** [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

#### Model Detection Flow Diagram

```mermaid
flowchart TD
    A["Checkpoint state_dict"] --> B["detect_unet_config"]
    B --> C{"Architecture signature"}
    C -->|"joint_blocks.0.context_block.attn.qkv.weight"| D["MMDiT configuration"]
    C -->|"clf.1.weight"| E["Stable Cascade configuration"]
    D --> F["unet_config"]
    E --> F
    F --> G["Supported model configuration"]
```

The diagram shows the architecture-signature branches visible in `detect_unet_config()`; it is not a complete account of every detection path. [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

**Sources:** [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

## Model Configuration Classes

Configuration classes describe model-family traits, including architecture settings and latent formats. For example, `SD15` and `SD20` declare UNet configuration values and latent formats, and provide text-encoder targets. [comfy/supported_models.py:54-98](), [comfy/supported_models.py:100-142]()

**Sources:** [comfy/supported_models.py:54-98](), [comfy/supported_models.py:100-142]()

### Supported Model Configuration Class Hierarchy

The excerpted configuration definitions include `SD15`, `SD20`, and the `SD20`-derived `SD21UnclipL` and `SD21UnclipH` classes, alongside `SDXLRefiner`. [comfy/supported_models.py:54-177]()

**Sources:** [comfy/supported_models.py:54-177]()

## Stable Diffusion Family (#4.1)

The Stable Diffusion family includes configuration classes for `SD15`, `SD20`, and SD 2.1 unCLIP variants, as well as `SDXLRefiner`. The broader sampling abstraction includes `EPS`, `V_PREDICTION`, and `EDM` parameterizations, and latent formats include `SD15`, `SDXL`, and `SD3`. [comfy/supported_models.py:54-177](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:123-153]()

For details, see [Stable Diffusion Family](#4.1).

**Sources:** [comfy/supported_models.py:54-177](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:123-153]()

## Flux and Flow Matching Models (#4.2)

`ModelType` distinguishes `FLOW` and `FLUX`, and maps them to their respective sampling implementations. The model implementation imports include Flux, Flux 3, Aura, Chroma, and Chroma Radiance modules. [comfy/model_base.py:36-59](), [comfy/model_base.py:102-159]()

For details, see [Flux and Flow Matching Models](#4.2).

**Sources:** [comfy/model_base.py:36-59](), [comfy/model_base.py:102-159]()

## Video Generation Models (#4.3)

The model implementation imports include Wan, Hunyuan Video, Cosmos, Lightricks, and CogVideo. The latent-format abstraction also has spatial and temporal downscale properties, and the `WanImageToVideo` node creates a video-shaped latent and can add start-image conditioning. [comfy/model_base.py:23-53](), [comfy/model_base.py:76-77](), [comfy/latent_formats.py:4-14](), [comfy_extras/nodes_wan.py:18-67]()

For details, see [Video Generation Models](#4.3).

**Sources:** [comfy/model_base.py:23-53](), [comfy/model_base.py:76-77](), [comfy/latent_formats.py:4-14](), [comfy_extras/nodes_wan.py:18-67]()

## 3D and Specialized Models (#4.4)

The model implementation imports cover specialized families including Hunyuan3D, TripoSplat, RT-DETR, SAM3, and Depth Anything 3. `comfy/sd.py` also imports audio, video, 3D, and other VAE implementations; latent formats include audio formats such as `StableAudio1` and `StableAudio3`. [comfy/model_base.py:19-29](), [comfy/model_base.py:55-87](), [comfy/sd.py:8-29](), [comfy/latent_formats.py:155-163]()

For details, see [3D and Specialized Models](#4.4).

**Sources:** [comfy/model_base.py:19-29](), [comfy/model_base.py:55-87](), [comfy/sd.py:8-29](), [comfy/latent_formats.py:155-163]()

## Latent Format System

`LatentFormat` defines latent channel and dimension defaults, spatial and temporal downscale ratios, and input/output conversion methods. Concrete formats include SD, Flux, Stable Cascade, and audio variants. [comfy/latent_formats.py:4-23](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:88-123](), [comfy/latent_formats.py:155-169]()

| Format examples | Modality or family | Code reference |
|---|---|---|
| `SD15`, `SDXL`, `SD3` | Image latent formats | [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:123-153]() |
| `SC_Prior`, `SC_B` | Stable Cascade | [comfy/latent_formats.py:88-121]() |
| `Flux` | Flux | [comfy/latent_formats.py:165-169]() |
| `StableAudio1`, `StableAudio3` | Audio | [comfy/latent_formats.py:155-163]() |

**Sources:** [comfy/latent_formats.py:4-23](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:88-121](), [comfy/latent_formats.py:123-169]()

## Bridging Natural Language Terms to Code Entities

This diagram maps model-family terms to representative code identifiers: `SD15` is a configuration class, `ModelType` carries sampling categories, and `LatentFormat` subclasses describe latent representations. [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-50]()

```mermaid
flowchart LR
    A["Stable Diffusion 1.5"] --> B["SD15"]
    B --> C["supported_models_base.BASE"]
    B --> D["latent_formats.SD15"]
    A --> E["ModelType.EPS"]
    E --> F["model_sampling"]
    G["Flux"] --> H["ModelType.FLUX"]
    G --> I["latent_formats.Flux"]
    H --> F
```

**Sources:** [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-35](), [comfy/latent_formats.py:165-193]()

## Model Families and Implementation Modules

This diagram links broad modality names to code entities that appear in the implementation imports and model-specific node definitions. It is an index, not a statement that all listed entities share the same architecture. [comfy/model_base.py:23-87](), [comfy/sd.py:8-29](), [comfy_extras/nodes_wan.py:18-45]()

```mermaid
flowchart TD
    A["Image generation"] --> B["comfy.ldm.flux.model"]
    A --> C["comfy.ldm.chroma.model"]
    A --> D["comfy.ldm.lumina.model"]
    E["Video generation"] --> F["comfy.ldm.wan.model"]
    E --> G["comfy.ldm.hunyuan_video.model"]
    E --> H["WanImageToVideo"]
    I["3D and specialized"] --> J["comfy.ldm.hunyuan3d.model"]
    I --> K["comfy.ldm.triposplat.model"]
    I --> L["comfy.ldm.rt_detr.rtdetr_v4"]
    M["Audio"] --> N["comfy.ldm.audio.dit"]
    M --> O["comfy.ldm.ace.model"]
```

**Sources:** [comfy/model_base.py:23-87](), [comfy/sd.py:8-29](), [comfy_extras/nodes_wan.py:18-45]()

## Summary

ComfyUI’s model code spans Stable Diffusion configurations, flow-based models, video architectures, and specialized audio and 3D systems. `ModelType` groups sampling parameterizations, while `LatentFormat` provides modality- and family-specific latent handling. [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23](), [comfy/model_base.py:19-87]()

For details on each family, see [Stable Diffusion Family](#4.1), [Flux and Flow Matching Models](#4.2), [Video Generation Models](#4.3), and [3D and Specialized Models](#4.4).

**Sources:** [comfy/model_base.py:19-87](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23)()

---

