<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/diffusers · page 6 Extensions and Adapters · fetched 2026-11-19 -->

# Extensions and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dreambooth/README_bria_fibo2.md](examples/dreambooth/README_bria_fibo2.md)
- [examples/dreambooth/requirements_bria_fibo2.txt](examples/dreambooth/requirements_bria_fibo2.txt)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2.py)
- [examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py](examples/dreambooth/test_dreambooth_lora_bria_fibo2_img2img.py)
- [src/diffusers/loaders/__init__.py](src/diffusers/loaders/__init__.py)
- [src/diffusers/loaders/lora_pipeline.py](src/diffusers/loaders/lora_pipeline.py)
- [src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py](src/diffusers/pipelines/bria_fibo2/pipeline_bria_fibo2.py)
- [tests/pipelines/marigold/test_marigold_intrinsics.py](tests/pipelines/marigold/test_marigold_intrinsics.py)

</details>



This document covers the adapter and extension systems in Diffusers that enable parameter-efficient fine-tuning and model customization. These systems allow users to modify model behavior by loading small adapter weights (typically <200MB) instead of full model checkpoints (typically multiple GBs).

**Purpose**: Document the various extension mechanisms for customizing and adapting pretrained models without full retraining, linking to child pages for each adapter type.

---

## Overview

Extensions and adapters in Diffusers provide infrastructure for customizing pretrained models efficiently and flexibly, avoiding the computational cost of full retraining. The key mechanisms currently supported include:

- **LoRA (Low-Rank Adaptation):** Allows loading and managing low-rank weight matrices that adapt pretrained models, targeting UNet, transformer denoisers, and text encoders. This system supports multi-adapter fusion, unloading, and hotswapping across an extensive array of architectures (Stable Diffusion, SDXL, SD3, Flux, Bria Fibo2, HunyuanVideo, etc.).  
  _For details, see [LoRA System](#6.1)._

- **IP-Adapter:** Implements image-based prompt conditioning by injecting specialized image projection layers and corresponding attention processors into model architectures (`IPAdapterMixin`, `FluxIPAdapterMixin`, `SD3IPAdapterMixin`, `ModularIPAdapterMixin`).  
  _For details, see [IP-Adapter System](#6.2)._

- **Format Conversion:** Supports seamless conversion between Diffusers native adapter formats and popular community formats (Kohya-ss, Fal, ComfyUI, etc.) via dedicated conversion utilities.  
  _For details, see [Checkpoint Conversion](#6.3)._

- **PEFT Integration:** Leverages the external PEFT library for parameter-efficient fine-tuning by integrating via `PeftAdapterMixin`, managing adapter activation and hotswapping.  
  _For details, see [PEFT Integration](#6.4)._

- **Single File Loading:** Enables loading of models and adapters directly from single checkpoint files (`.ckpt`, `.safetensors`), auto-detecting formats via `FromSingleFileMixin` and `FromOriginalModelMixin`.  
  _For details, see [Single File Loading](#6.5)._

- **Memory and Device Management:** Provides strategies for memory optimization during loading and inference, including quantization support (GGUF, bitsandbytes), CPU/disk offloading, and group offloading.  
  _For details, see [Memory and Device Management](#6.6)._

```mermaid
graph TB
    subgraph "User Interface"
        Pipeline["Pipeline (e.g., BriaFibo2Pipeline, StableDiffusionPipeline)"]
        LoadLoRAWeights["load_lora_weights()"]
        UnloadLoRAWeights["unload_lora_weights()"]
        FuseLora["fuse_lora()"]
        SetAdapters["set_adapters()"]
    end
    
    subgraph "LoRA Loader Mixins"
        LoraBaseMixin["LoraBaseMixin<br/>lora_base.py"]
        SDLoraLoader["StableDiffusionLoraLoaderMixin"]
        SDXLLoraLoader["StableDiffusionXLLoraLoaderMixin"]
        FluxLoraLoader["FluxLoraLoaderMixin"]
        BriaLoraLoader["BriaFibo2LoraLoaderMixin"]
    end
    
    subgraph "PEFT Integration"
        PeftAdapterMixin["PeftAdapterMixin"]
        LoadLoraAdapter["load_lora_adapter()"]
    end
    
    subgraph "Format Conversion"
        FetchStateDict["_fetch_state_dict()"]
        ConvertNonDiffusers["_convert_non_diffusers_lora_to_diffusers()"]
        ConvertKohya["_convert_kohya_flux_lora_to_diffusers()"]
    end
    
    subgraph "Target Models"
        UNet["UNet2DConditionModel"]
        Transformer["Transformer2DModel variants"]
        TextEncoder["Text Encoders (CLIP, T5, Qwen3-VL)"]
    end
    
    Pipeline --> LoadLoRAWeights
    LoadLoRAWeights --> SDLoraLoader
    SDLoraLoader --> LoraBaseMixin
    SDXLLoraLoader --> LoraBaseMixin
    FluxLoraLoader --> LoraBaseMixin
    BriaLoraLoader --> LoraBaseMixin
    
    LoraBaseMixin --> FetchStateDict
    FetchStateDict --> ConvertNonDiffusers
    FetchStateDict --> ConvertKohya
    
    SDLoraLoader --> PeftAdapterMixin
    PeftAdapterMixin --> LoadLoraAdapter
    
    LoadLoraAdapter --> UNet
    LoadLoraAdapter --> Transformer
    LoadLoraAdapter --> TextEncoder
```

**Diagram: High-level adapter system architecture**

Sources: [src/diffusers/loaders/__init__.py:1-63](), [src/diffusers/loaders/lora_pipeline.py:138-166](), [src/diffusers/loaders/lora_base.py:37-48]()

---

## LoRA Loading System Architecture

The core extension mechanism in Diffusers for adapting pretrained models is the LoRA system. LoRA allows inserting and fine-tuning low-rank matrices that modify key model modules, enabling lightweight and efficient adaptations.

### Base Mixin Hierarchy

The foundational class is `LoraBaseMixin` [src/diffusers/loaders/lora_base.py:37-48](), which provides common methods for loading weights, fusing and unfusing layers, managing multiple adapters, and hotswapping. Specialized loader mixins extend this base to handle specific model architectures and pipeline variants, including `StableDiffusionLoraLoaderMixin`, `StableDiffusionXLLoraLoaderMixin`, `FluxLoraLoaderMixin`, `SD3LoraLoaderMixin`, and `BriaFibo2LoraLoaderMixin` [src/diffusers/loaders/__init__.py:18-52]().

```mermaid
graph TB
    LoraBaseMixin["LoraBaseMixin<br/>lora_base.py"]
    
    SDLoraLoader["StableDiffusionLoraLoaderMixin<br/>lora_pipeline.py"]
    SDXLLoraLoader["StableDiffusionXLLoraLoaderMixin<br/>lora_pipeline.py"]
    FluxLoraLoader["FluxLoraLoaderMixin<br/>lora_pipeline.py"]
    BriaLoraLoader["BriaFibo2LoraLoaderMixin<br/>lora_pipeline.py"]
    
    LoraBaseMixin --> SDLoraLoader
    LoraBaseMixin --> SDXLLoraLoader
    LoraBaseMixin --> FluxLoraLoader
    LoraBaseMixin --> BriaLoraLoader
    
    subgraph "Common Methods (LoraBaseMixin)"
        FuseMethod["fuse_lora()"]
        UnfuseMethod["unfuse_lora()"]
        UnloadMethod["unload_lora_weights()"]
        SetAdaptersMethod["set_adapters()"]
    end
    
    LoraBaseMixin -.-> FuseMethod
    LoraBaseMixin -.-> UnfuseMethod
    LoraBaseMixin -.-> UnloadMethod
    LoraBaseMixin -.-> SetAdaptersMethod
```

**Diagram: LoRA mixin class hierarchy**

Sources: [src/diffusers/loaders/__init__.py:18-52](), [src/diffusers/loaders/lora_base.py:37-48](), [src/diffusers/loaders/lora_pipeline.py:138-147]()

---

## Format Conversion and Checkpoint Loading

Diffusers supports loading LoRA weights from various community formats through a comprehensive format conversion system:

- Conversion utilities automatically transform non-Diffusers LoRA checkpoints (such as Kohya, Fal, X-Labs, Musubi, and numerous architecture-specific variants) to the Diffusers format [src/diffusers/loaders/lora_pipeline.py:42-69]().
- The single-file loading mechanism (`FromSingleFileMixin`, `FromOriginalModelMixin`) supports loading weights directly from `.ckpt` or `.safetensors` files [src/diffusers/loaders/__init__.py:11-17]().

Sources: [src/diffusers/loaders/__init__.py:11-17](), [src/diffusers/loaders/lora_pipeline.py:42-69]()

---

## PEFT Integration

The PEFT library is integrated into Diffusers via `PeftAdapterMixin` [src/diffusers/loaders/__init__.py:61](), providing utilities to load LoRA adapters saved or trained with PEFT, manage multiple adapters, and handle low-memory loading and scale adjustments.

Sources: [src/diffusers/loaders/__init__.py:61-61]()

---

## Image Conditioning and IP-Adapter

IP-Adapter provides an alternative extension mechanism focused on image-based prompt conditioning:

- `IPAdapterMixin`, `FluxIPAdapterMixin`, `SD3IPAdapterMixin`, and `ModularIPAdapterMixin` encapsulate methods to load multiple IP-Adapters [src/diffusers/loaders/__init__.py:54-59]().
- These adapters inject learnable image projection embeddings and specialized attention processors into model layers to incorporate image conditioning signals.

Sources: [src/diffusers/loaders/__init__.py:54-59]()

---

## Memory and Device Management

Efficient memory and device resource management is essential when loading and using adapters. Diffusers includes features such as:

- **Quantization-Aware Loading:** Automatic detection and dequantization of weights quantized with bitsandbytes (4-bit, 8-bit) or GGUF formats during LoRA loading [src/diffusers/loaders/lora_pipeline.py:89-135]().
- **Low CPU Memory Usage Mode:** Optimizes loading by initializing adapter weights without unnecessary random parameter creation.
- **Group and Offloading Strategies:** Distributes model components and adapters across devices or memory hierarchies to balance resource utilization.

Sources: [src/diffusers/loaders/lora_pipeline.py:89-135]()

---

This page serves as the top-level overview of extensions and adapters in Diffusers. Each major extension mechanism has its dedicated child page covering technical details, usage patterns, and API documentation:

- [LoRA System](#6.1) — Deep dive into LoRA loading, fusion, multi-adapter support, format conversion, and PEFT integration  
- [IP-Adapter System](#6.2) — Document IP-Adapter for image-based prompt conditioning and its integration with pipelines  
- [Checkpoint Conversion](#6.3) — Explain conversion utilities and the scripts/ directory for transforming between model formats  
- [PEFT Integration](#6.4) — Document PEFT library integration, PeftAdapterMixin, and parameter-efficient fine-tuning patterns  
- [Single File Loading](#6.5) — Explain loading models from single checkpoint files (.ckpt, .safetensors) and format detection  
- [Memory and Device Management](#6.6) — Document group offloading, CPU/disk offloading, quantization (GGUF, BitsAndBytes, TorchAO), and memory optimization strategies

Please refer to these child pages for all implementation specifics and user guides.

---

# End of Extensions and Adapters

---

