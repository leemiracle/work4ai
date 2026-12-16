<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 6 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_typos.toml](_typos.toml)
- [assets/js/iframeResizer.contentWindow.min.js](assets/js/iframeResizer.contentWindow.min.js)
- [kohya_gui/anima_lllite_gui.py](kohya_gui/anima_lllite_gui.py)
- [kohya_gui/class_anima.py](kohya_gui/class_anima.py)
- [kohya_gui/class_hunyuan_image.py](kohya_gui/class_hunyuan_image.py)
- [kohya_gui/class_lumina.py](kohya_gui/class_lumina.py)
- [kohya_gui/class_sd3.py](kohya_gui/class_sd3.py)
- [kohya_gui/leco_gui.py](kohya_gui/leco_gui.py)
- [presets/dreambooth/sd3_bdsqlsz_v1.json](presets/dreambooth/sd3_bdsqlsz_v1.json)
- [test/config/leco_prompts.toml](test/config/leco_prompts.toml)
- [tests/test_anima_lllite_gui.py](tests/test_anima_lllite_gui.py)
- [tests/test_anima_lora_gui.py](tests/test_anima_lora_gui.py)
- [tests/test_get_executable_path.py](tests/test_get_executable_path.py)
- [tests/test_hunyuan_image_lora_gui.py](tests/test_hunyuan_image_lora_gui.py)
- [tests/test_leco_gui.py](tests/test_leco_gui.py)
- [tests/test_lumina_lora_gui.py](tests/test_lumina_lora_gui.py)
- [tests/test_training_setup_errors.py](tests/test_training_setup_errors.py)

</details>



This page covers advanced training methodologies and specialized model types that extend beyond standard LoRA, DreamBooth, and Fine-tuning approaches. These features provide sophisticated capabilities for specific use cases, including concept erasure, lightweight control mechanisms, and state-of-the-art architectures like SD3, Flux.1, and HunyuanImage-2.1.

For basic training configuration, see [Basic Training Options](#4.1) and [Advanced Training Options](#4.2). For standard training methods, see [GUI Framework](#3).

## Overview

The advanced features system provides specialized training implementations that require deeper technical configuration and understanding of the underlying model architectures. These include lightweight control mechanisms, advanced network architectures, and specialized training pipelines.

```mermaid
graph TB
    subgraph "Advanced Training System"
        AdvancedFeatures["Advanced Features Controller"]
        ControlNetLLLite["ControlNet-LLLite Training<br/>anima_train_control_net_lllite.py"]
        LyCORIS["LyCORIS Training<br/>Advanced LoRA Variants"]
        LECO["LECO Concept Erasure<br/>train_leco.py / sdxl_train_leco.py"]
        NewArchs["Modern Architectures<br/>SD3, Flux.1, HunyuanImage, Anima, Lumina"]
    end
    
    subgraph "Core Training System"
        MainGUI["kohya_gui.py"]
        BasicTraining["Basic Training Options"]
        SDScripts["sd-scripts Integration"]
    end
    
    subgraph "Data Processing"
        ConditioningData["Conditioning Data<br/>conditioning_data_dir"]
        RegularData["Regular Training Data<br/>image_dir"]
        PromptsFile["Prompts File<br/>leco_prompts.toml"]
    end
    
    MainGUI --> AdvancedFeatures
    AdvancedFeatures --> ControlNetLLLite
    AdvancedFeatures --> LyCORIS
    AdvancedFeatures --> LECO
    AdvancedFeatures --> NewArchs
    
    ControlNetLLLite --> SDScripts
    BasicTraining --> ControlNetLLLite
    
    ConditioningData --> ControlNetLLLite
    PromptsFile --> LECO
    
    style ControlNetLLLite fill:#e1f5fe
    style NewArchs fill:#fff3e0
    style ConditioningData fill:#e8f5e8
```

Sources: [docs/train_lllite_README.md:1-25](), [kohya_gui/leco_gui.py:126-135](), [kohya_gui/anima_lllite_gui.py:1-7]()

## Specialized Architectures

The GUI includes dedicated modules for managing the complex requirements of modern DiT (Diffusion Transformer) models. These architectures often require multiple text encoders (e.g., T5-XXL, CLIP-G, Qwen2.5-VL) and specialized flow-matching parameters.

### System Mapping: GUI to Code Entities

```mermaid
graph LR
    subgraph "GUI Classes"
        SD3Class["sd3Training<br/>class_sd3.py"]
        HunyuanClass["hunyuanImageTraining<br/>class_hunyuan_image.py"]
        AnimaClass["animaTraining<br/>class_anima.py"]
        LuminaClass["luminaTraining<br/>class_lumina.py"]
    end

    subgraph "Code Parameters"
        SD3Args["logit_mean<br/>mode_scale<br/>t5xxl_device"]
        HunyuanArgs["discrete_flow_shift<br/>byt5<br/>fp8_vl"]
        AnimaArgs["qwen3<br/>llm_adapter_path<br/>timestep_sampling"]
    end

    SD3Class --> SD3Args
    HunyuanClass --> HunyuanArgs
    AnimaClass --> AnimaArgs

    subgraph "Scripts"
        SD3Script["sd3_train_network.py"]
        HunyuanScript["hunyuan_image_train_network.py"]
        AnimaScript["anima_train_network.py"]
    end

    SD3Args -.-> SD3Script
    HunyuanArgs -.-> HunyuanScript
    AnimaArgs -.-> AnimaScript
```

Sources: [kohya_gui/class_sd3.py:13-175](), [kohya_gui/class_hunyuan_image.py:8-163](), [kohya_gui/class_anima.py:9-162](), [tests/test_hunyuan_image_lora_gui.py:170-188]()

## ControlNet-LLLite

ControlNet-LLLite is a lightweight alternative to standard ControlNet, specifically optimized for SDXL and Anima models. It uses a LoRA-like module to inject control signals into the U-Net or DiT blocks.

- **Architecture**: Integrates conditioning image embeddings into CrossAttention layers [docs/train_lllite_README.md:19-24]().
- **Implementation**: Managed via `anima_lllite_gui.py` which wraps `anima_train_control_net_lllite.py` [kohya_gui/anima_lllite_gui.py:1-7]().
- **Key Parameters**: `cond_emb_dim` (conditioning embedding dimension) and `lllite_target_layers` (e.g., `self_attn_qkv`) [kohya_gui/anima_lllite_gui.py:73-84]().

For details, see [ControlNet-LLLite](#6.1).

## LyCORIS Training

LyCORIS (LoRA-like Convolutional Networks) provides a variety of algorithms that offer different trade-offs between parameter efficiency and model expressiveness.

- **Supported Algorithms**: LoCon, LoHa, LoKr, DyLoRA, IA3, GLoRA, and BOFT.
- **Analysis Tools**: Includes `analyse_loha.py` and `lycoris_locon_extract.py` for model inspection and conversion [kohya_gui/lora_gui.py:1-50]().

For details, see [LyCORIS Training](#6.2).

## LECO (Low-rank Erasing)

LECO is used for concept erasure (e.g., removing specific artistic styles or objects) from a model without full fine-tuning.

- **Logic**: Uses a prompts file (`leco_prompts.toml`) to define the concepts to be erased and the guidance scale for denoising [kohya_gui/leco_gui.py:80-103]().
- **Scripts**: Routes to `train_leco.py` for SD1.5/2.1 and `sdxl_train_leco.py` for SDXL [kohya_gui/leco_gui.py:126-135]().

For details, see [Additional Model Architectures](#6.3).

## Training Data and Memory Flow

Advanced features often demand higher VRAM. The system implements several strategies to mitigate this:

| Feature | Code Implementation | Description |
|-----------|-----------|-------------|
| **FP8 Training** | `fp8_scaled`, `fp8_vl` | Uses 8-bit floating point for DiT and VLM encoders [kohya_gui/class_hunyuan_image.py:134-145](). |
| **CPU Offloading** | `text_encoder_cpu` | Runs heavy encoders (like T5-XXL or Qwen2.5-VL) on CPU [kohya_gui/class_hunyuan_image.py:148-153](). |
| **Memory Caching** | `cache_text_encoder_outputs` | Saves encoder outputs to RAM or disk to avoid redundant computation [kohya_gui/class_hunyuan_image.py:163-165](). |
| **Block Swapping** | `blocks_to_swap` | (Flux/SD3) Swaps transformer blocks in/out of VRAM during the forward/backward pass. |

```mermaid
graph TB
    subgraph "Data Preparation"
        BaseModel["Base Model<br/>pretrained_model_name_or_path"]
        ImageProcessing["Image Processing<br/>Canny, Depth, etc."]
    end
    
    subgraph "Dataset Structure"
        TrainingImages["Training Images<br/>image_dir"]
        ConditioningImages["Conditioning Images<br/>conditioning_data_dir"]
        DatasetConfig["Dataset Configuration<br/>dataset.toml"]
    end
    
    subgraph "Memory Optimization"
        FP8["FP8 Scaling<br/>--fp8_base"]
        CPUExt["CPU Text Encoder<br/>--text_encoder_cpu"]
        LatentCache["Latent Caching<br/>--cache_latents"]
    end
    
    BaseModel --> TrainingImages
    TrainingImages --> ImageProcessing
    ImageProcessing --> ConditioningImages
    ConditioningImages --> DatasetConfig
    
    DatasetConfig --> LatentCache
    CPUExt --> FP8
    FP8 --> TrainingProcess["Advanced Training Script"]
    
    style TrainingProcess fill:#e1f5fe
    style ConditioningImages fill:#e8f5e8
```

Sources: [kohya_gui/class_hunyuan_image.py:134-165](), [docs/train_lllite_README.md:27-42](), [kohya_gui/anima_lllite_gui.py:110-113]()

## Configuration Summary

Advanced features require specialized configuration management:

| Configuration Section | Required Parameters | Source File |
|----------------------|-------------------|-------------|
| **SD3** | `clip_l`, `clip_g`, `t5xxl`, `logit_mean` | [kohya_gui/class_sd3.py]() |
| **HunyuanImage** | `text_encoder`, `byt5`, `vae`, `discrete_flow_shift` | [kohya_gui/class_hunyuan_image.py]() |
| **Anima** | `qwen3`, `vae`, `llm_adapter_path` | [kohya_gui/class_anima.py]() |
| **LECO** | `prompts_file`, `leco_denoise_guidance_scale` | [kohya_gui/leco_gui.py]() |

Sources: [kohya_gui/class_sd3.py:74-149](), [kohya_gui/class_hunyuan_image.py:31-94](), [kohya_gui/class_anima.py:36-90](), [kohya_gui/leco_gui.py:81-103]()

---

