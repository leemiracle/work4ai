<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/float.py](comfy/float.py)
- [comfy/lora.py](comfy/lora.py)
- [comfy/model_patcher.py](comfy/model_patcher.py)
- [comfy/ops.py](comfy/ops.py)
- [comfy/quant_ops.py](comfy/quant_ops.py)
- [comfy/utils.py](comfy/utils.py)
- [requirements.txt](requirements.txt)
- [tests-unit/comfy_quant/test_mixed_precision.py](tests-unit/comfy_quant/test_mixed_precision.py)

</details>



This parent page maps ComfyUI’s advanced feature areas and how they relate to model patching, weight adaptation, and quantized operations. It is an overview; follow the child-page links for implementation details.

Sources: [comfy/model_patcher.py:34-47](), [comfy/lora.py:19-24](), [comfy/quant_ops.py:1-20]()

## Feature Categories Overview

| Category | Focus | Code landmarks |
|---|---|---|
| LoRA and Weight Adapters | Apply adapter-based weight changes | `load_lora`, `weight_adapter.adapters` [comfy/lora.py:41-62]() |
| ControlNet and Spatial Control | Explore spatial guidance workflows | See [ControlNet and Spatial Control](#5.2) for details. |
| Mixed Precision and Quantization | Represent and use quantized weights | `QuantizedTensor`, quantization layouts [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:90-122]() |
| Hooks and Dynamic Modifications | Extend model behavior and patching | `comfy.hooks`, `PatcherInjection`, `WrappersMP` [comfy/model_patcher.py:34-47]() |
| Conditioning Techniques | Manipulate conditioning and guidance | See [Conditioning Techniques](#5.5) for details. |
| Image and Video Processing | Explore image, video, and related processing workflows | See [Image and Video Processing](#5.6) for details. |

Sources: [comfy/lora.py:19-62](), [comfy/model_patcher.py:34-47](), [comfy/quant_ops.py:7-20]()

## System Integration and Flow

The code landmarks available here show several distinct extension points: `load_lora` resolves adapter data into patches, `ModelPatcher` exposes model-option patch helpers and imports hook and patcher-extension components, and `comfy.quant_ops` provides quantized tensor and layout support. The child pages cover these topics alongside spatial control, conditioning, and image/video processing. [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131](), [comfy/quant_ops.py:7-20]()

Sources: [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131](), [comfy/quant_ops.py:7-20]()

### Diagram: Natural Language Terms to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        LoRA["LoRA and weight adapters"]
        Quant["Mixed precision and quantization"]
        Hooks["Hooks and dynamic modifications"]
        Control["ControlNet and spatial control"]
        Cond["Conditioning techniques"]
        Media["Image and video processing"]
    end

    subgraph "Code Entity Space"
        Load["load_lora"]
        Adapter["weight_adapter.adapters"]
        Patcher["ModelPatcher"]
        HookImport["comfy.hooks"]
        PatchTypes["PatcherInjection and WrappersMP"]
        QTensor["QuantizedTensor"]
        Layout["TensorCoreFP8Layout and TensorCoreNVFP4Layout"]
    end

    LoRA --> Load
    Load --> Adapter
    LoRA --> Patcher
    Hooks --> HookImport
    Hooks --> PatchTypes
    Quant --> QTensor
    Quant --> Layout
```

Sources: [comfy/lora.py:19-24](), [comfy/lora.py:41-62](), [comfy/model_patcher.py:34-47](), [comfy/quant_ops.py:7-20]()

### Diagram: Feature Areas and Model-Related Code

```mermaid
graph TD
    ModelPatcher["ModelPatcher"]
    ModelOptions["set_model_options_patch_replace"]
    PreCfg["set_model_options_pre_cfg_function"]
    PostCfg["set_model_options_post_cfg_function"]
    LoRA["load_lora"]
    Adapters["weight_adapter.adapters"]
    QuantizedTensor["QuantizedTensor"]
    FP8["TensorCoreFP8Layout"]
    NVFP4["TensorCoreNVFP4Layout"]
    Spatial["ControlNet and spatial control"]
    Processing["Image and video processing"]

    ModelPatcher --> ModelOptions
    ModelPatcher --> PreCfg
    ModelPatcher --> PostCfg
    LoRA --> Adapters
    ModelPatcher --> LoRA
    QuantizedTensor --> FP8
    QuantizedTensor --> NVFP4
    Spatial -.-> ModelPatcher
    Processing -.-> ModelPatcher
```

Sources: [comfy/model_patcher.py:97-131](), [comfy/lora.py:41-62](), [comfy/quant_ops.py:7-20]()

## LoRA and Weight Adapters

`load_lora` checks adapter keys and delegates recognition to classes in `weight_adapter.adapters`; it also handles several patch forms, including differences and direct weight setting. `ModelPatcher` imports `comfy.lora` and contains patching-related helpers. For details, see [LoRA and Weight Adapters](#5.1). [comfy/lora.py:19-24](), [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47]()

Sources: [comfy/lora.py:19-24](), [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47]()

## ControlNet and Spatial Control

This child page covers spatial control workflows, including ControlNet, hint processing, multi-ControlNet, T2I-Adapter, and model-specific variants. For details, see [ControlNet and Spatial Control](#5.2).

Sources: [comfy/model_patcher.py:34-47]()

## Mixed Precision and Quantization

`comfy.quant_ops` imports `QuantizedTensor` and quantization layout classes from `comfy_kitchen` when available, and defines quantization support for layouts including FP8, NVFP4, and MXFP8. `comfy.ops` also contains operation-level handling such as input casting and attention dispatch. For details, see [Mixed Precision and Quantization](#5.3). [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:90-147](), [comfy/ops.py:58-64](), [comfy/ops.py:122-125]()

Sources: [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:90-147](), [comfy/ops.py:58-64](), [comfy/ops.py:122-125]()

## Hooks and Dynamic Modifications

`ModelPatcher` imports `comfy.hooks` and patcher-extension types, and provides helpers for replacing transformer patches and adding pre- or post-CFG functions to model options. For details, see [Hooks and Dynamic Modifications](#5.4). [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131]()

Sources: [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131]()

## Conditioning Techniques

This child page covers conditioning manipulation, regional prompting, inpainting, and guidance techniques. These topics complement the model-adaptation and patching areas described above. For details, see [Conditioning Techniques](#5.5).

Sources: [comfy/model_patcher.py:118-128]()

## Image and Video Processing

This child page covers image and video operations, including post-processing, compositing, masks, upscaling, frame interpolation, and related utilities. For details, see [Image and Video Processing](#5.6).

Sources: [requirements.txt:23-25]()

---

---

