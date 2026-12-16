<!-- source: DeepWiki mcp.deepwiki.com · repo black-forest-labs/flux · page 3 Model Variants and Capabilities · fetched 2026-11-19 -->

# Model Variants and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the FLUX model family, including all available model variants, their capabilities, licensing terms, and selection criteria. It covers the ten open-weight models offered by Black Forest Labs and explains the architectural differences between base models, adapters, and specialized variants.

For detailed usage instructions for specific model types:
- Text-to-image generation: see [3.1](#3.1)
- Structural conditioning (Canny/Depth): see [3.2](#3.2)  
- Inpainting and outpainting: see [3.3](#3.3)
- Image editing: see [3.4](#3.4)
- Image variation generation: see [3.5](#3.5)

For licensing details and commercial usage requirements: see [5](#5)

---

## Model Family Overview

The FLUX model family consists of **12 billion parameter rectified flow transformers** capable of generating and manipulating images. All models share a common architectural foundation implemented in [src/flux/model.py]() but differ in their training objectives, conditioning mechanisms, and licensing terms.

The family can be categorized into three types:

1. **Base Models**: Standalone models that can generate images independently
2. **Adapters**: Lightweight modifications that must be loaded with a base model
3. **Specialized Models**: Full models trained for specific tasks (inpainting, editing)

### Architecture Foundation

All FLUX models are built on the `Flux` class defined in [src/flux/model.py](), which implements a hybrid transformer architecture with:
- `DoubleStreamBlock`: Processes image and text embeddings in parallel streams
- `SingleStreamBlock`: Processes concatenated embeddings in a unified stream
- 19 double-stream blocks followed by 38 single-stream blocks

Sources: [README.md:1-111](), [model_cards/FLUX.1-dev.md:1-47]()

---

## Complete Model Variants

The following table summarizes all ten open-weight FLUX models:

| Model Name | Type | Primary Capability | Steps | License | HuggingFace Repo |
|------------|------|-------------------|-------|---------|------------------|
| FLUX.1 schnell | Base | Text-to-Image | 4 (fast) | Apache 2.0 | black-forest-labs/FLUX.1-schnell |
| FLUX.1 dev | Base | Text-to-Image | ~50 (high quality) | Non-Commercial | black-forest-labs/FLUX.1-dev |
| FLUX.1 Krea dev | Base | Text-to-Image (aesthetic) | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Krea-dev |
| FLUX.1 Canny dev | Specialized | Edge-based conditioning | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Canny-dev |
| FLUX.1 Depth dev | Specialized | Depth-based conditioning | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Depth-dev |
| FLUX.1 Canny dev LoRA | Adapter | Edge conditioning (lightweight) | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Canny-dev-lora |
| FLUX.1 Depth dev LoRA | Adapter | Depth conditioning (lightweight) | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Depth-dev-lora |
| FLUX.1 Fill dev | Specialized | Inpainting/Outpainting | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Fill-dev |
| FLUX.1 Kontext dev | Specialized | Context-aware editing | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Kontext-dev |
| FLUX.1 Redux dev | Adapter | Image-to-image variation | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Redux-dev |

**Note**: FLUX.1 pro is also available but exclusively through the BFL API at [docs.bfl.ai](https://docs.bfl.ai). It is not included in this repository.

Sources: [README.md:33-48]()

---

## Model Variant Taxonomy with Code Mappings

```mermaid
graph TB
    subgraph BaseModels["Base Models - Standalone Operation"]
        Schnell["FLUX.1 schnell<br/>configs['flux-schnell']<br/>ModelSpec: 4 steps"]
        Dev["FLUX.1 dev<br/>configs['flux-dev']<br/>ModelSpec: ~50 steps"]
        Krea["FLUX.1 Krea dev<br/>configs['flux-krea']<br/>Aesthetic specialization"]
    end
    
    subgraph Adapters["Adapters - Require Base Model"]
        CannyLoRA["FLUX.1 Canny dev LoRA<br/>FluxLoraWrapper<br/>lora_paths parameter"]
        DepthLoRA["FLUX.1 Depth dev LoRA<br/>FluxLoraWrapper<br/>lora_paths parameter"]
        Redux["FLUX.1 Redux dev<br/>prepare_redux()<br/>Sequence concatenation"]
    end
    
    subgraph Specialized["Specialized Models - Task-Specific"]
        CannyFull["FLUX.1 Canny dev<br/>prepare_control()<br/>control_mode='canny'"]
        DepthFull["FLUX.1 Depth dev<br/>prepare_control()<br/>control_mode='depth'"]
        Fill["FLUX.1 Fill dev<br/>prepare_fill()<br/>384 input channels"]
        Kontext["FLUX.1 Kontext dev<br/>prepare_kontext()<br/>Image editing"]
    end
    
    subgraph CoreFunctions["Core Sampling Functions"]
        Prepare["prepare()<br/>Base preparation"]
        PrepareControl["prepare_control()<br/>Channel concatenation"]
        PrepareFill["prepare_fill()<br/>Masked conditioning"]
        PrepareRedux["prepare_redux()<br/>Text concatenation"]
        PrepareKontext["prepare_kontext()<br/>Context encoding"]
    end
    
    Schnell --> Prepare
    Dev --> Prepare
    Krea --> Prepare
    
    CannyLoRA -.loads onto.-> Dev
    DepthLoRA -.loads onto.-> Dev
    Redux -.loads onto.-> Dev
    Redux -.loads onto.-> Schnell
    
    CannyFull --> PrepareControl
    DepthFull --> PrepareControl
    Fill --> PrepareFill
    Redux --> PrepareRedux
    Kontext --> PrepareKontext
```

**Key Code Entities**:
- `configs`: Dictionary mapping model names to `ModelSpec` objects in [src/flux/util.py]()
- `prepare()`: Base preparation function in [src/flux/sampling.py]()
- `prepare_control()`: Handles Canny/Depth conditioning in [src/flux/sampling.py]()
- `prepare_fill()`: Handles inpainting/outpainting in [src/flux/sampling.py]()
- `prepare_redux()`: Handles image variation in [src/flux/sampling.py]()
- `prepare_kontext()`: Handles image editing in [src/flux/sampling.py]()
- `FluxLoraWrapper`: LoRA adapter wrapper in [src/flux/model.py]()

Sources: [README.md:33-48]()

---

## Licensing Structure

```mermaid
graph TB
    subgraph Apache["Apache 2.0 License<br/>Commercial Use Permitted"]
        SchnellLic["FLUX.1 schnell<br/>✓ Commercial allowed<br/>✓ No tracking required<br/>✓ 4-step generation"]
    end
    
    subgraph NonCommercial["FLUX.1-dev Non-Commercial License<br/>Commercial Use Requires Agreement"]
        DevBase["FLUX.1 dev<br/>✗ Commercial requires license<br/>✓ track_usage=True<br/>✓ BFL_API_KEY required"]
        
        DevVariants["All other dev models<br/>Canny, Depth, Fill<br/>Kontext, Redux, Krea<br/>Same license as dev"]
    end
    
    subgraph ProTier["Pro Tier - API Only"]
        ProModel["FLUX.1 pro<br/>docs.bfl.ai<br/>Highest quality<br/>Commercial API access"]
    end
    
    UsageTracking["track_usage_via_api()<br/>src/flux/util.py<br/>Monthly usage reporting"]
    
    DevBase --> UsageTracking
    DevVariants --> UsageTracking
    
    UsageTracking --> BFLPortal["bfl.ai/pricing/licensing<br/>Commercial contracts"]
```

**Commercial Usage Requirements**:

For Apache 2.0 models (schnell):
- No restrictions on commercial use
- No tracking required
- No API key needed

For Non-Commercial models (all dev variants):
- Personal and research use: free without restrictions
- Commercial use: requires licensing agreement from [bfl.ai/pricing/licensing](https://bfl.ai/pricing/licensing)
- Usage tracking: must call `track_usage_via_api()` function with `BFL_API_KEY` environment variable set
- CLI flag: `--track_usage` must be enabled for commercial deployments
- Reporting: automatically tracks generation count and model type

Sources: [README.md:56-86]()

---

## Model Selection Guide

### When to Use Each Variant

#### Base Text-to-Image Models

**FLUX.1 schnell** - Use when:
- Rapid prototyping or real-time generation needed
- Commercial deployment without licensing overhead
- Quality requirements are moderate (4-step distilled model)
- Inference speed is critical

**FLUX.1 dev** - Use when:
- Highest quality from open-weight models required
- Non-commercial or licensed commercial use
- Willing to accept slower generation (~50 steps)
- Base for applying LoRA adapters

**FLUX.1 Krea dev** - Use when:
- Aesthetic photography style preferred
- Same considerations as FLUX.1 dev apply

#### Structural Conditioning Models

**Full Models (Canny/Depth dev)** - Use when:
- Need structural conditioning as primary workflow
- Don't need base text-to-image model
- Can accommodate full model size (~23GB per model)

**LoRA Adapters (Canny/Depth dev LoRA)** - Use when:
- Already using FLUX.1 dev for text-to-image
- Want to add structural conditioning capability
- Memory constrained (LoRA ~1-2GB additional)
- Need flexibility to enable/disable conditioning

#### Specialized Task Models

**FLUX.1 Fill dev** - Use when:
- Inpainting or outpainting is primary task
- Need to edit specific regions of images
- Require seamless blending at mask boundaries

**FLUX.1 Kontext dev** - Use when:
- Image editing with text instructions required
- Need context-aware modifications
- Want to preserve unedited regions precisely

**FLUX.1 Redux dev** - Use when:
- Generating variations of existing images
- Need image-to-image translation
- Want to maintain visual style consistency
- Can be combined with schnell or dev base models

Sources: [README.md:33-48]()

---

## Conditioning Mechanisms and Input Channels

Different model variants use different strategies for incorporating conditioning information:

```mermaid
graph LR
    subgraph TextOnly["Text-Only Models"]
        T2I["schnell, dev, Krea<br/>Text embeddings only<br/>T5 + CLIP inputs"]
    end
    
    subgraph ChannelConcat["Channel Concatenation"]
        CannyModel["Canny models<br/>64 + canny_channels<br/>Edge maps added"]
        DepthModel["Depth models<br/>64 + depth_channels<br/>Depth maps added"]
        FillModel["Fill model<br/>384 input channels<br/>Image + mask concat"]
    end
    
    subgraph SeqConcat["Sequence Concatenation"]
        KontextModel["Kontext model<br/>Image patches<br/>Added to sequence"]
    end
    
    subgraph TextConcat["Text Concatenation"]
        ReduxModel["Redux adapter<br/>Image embeddings<br/>Concatenated to text"]
    end
    
    T2I --> PrepareFunc["prepare()"]
    CannyModel --> PrepareControlFunc["prepare_control()"]
    DepthModel --> PrepareControlFunc
    FillModel --> PrepareFillFunc["prepare_fill()"]
    KontextModel --> PrepareKontextFunc["prepare_kontext()"]
    ReduxModel --> PrepareReduxFunc["prepare_redux()"]
```

### Input Channel Specifications

| Model Type | Input Channels | Conditioning Method | Code Reference |
|------------|----------------|---------------------|----------------|
| Base (schnell, dev, Krea) | 64 | Text embeddings only | `prepare()` |
| Canny | 64 + edge channels | Channel concatenation | `prepare_control(control_mode='canny')` |
| Depth | 64 + depth channels | Channel concatenation | `prepare_control(control_mode='depth')` |
| Fill | 384 | Image + mask concatenation | `prepare_fill()` |
| Kontext | 64 | Sequence concatenation | `prepare_kontext()` |
| Redux | 64 | Text concatenation | `prepare_redux()` |

**Note**: The base latent dimension is 64 channels. Control models concatenate additional channels for conditioning images, while Fill increases to 384 channels to accommodate the masked image input.

Sources: [README.md:33-48]()

---

## Adapter Architecture: LoRA and Redux

### LoRA Adapters

LoRA (Low-Rank Adaptation) adapters modify the behavior of base models through small weight updates without replacing the entire model:

```mermaid
graph TB
    BaseModel["Base Model: FLUX.1 dev<br/>12B parameters<br/>~23GB checkpoint"]
    
    LoRAWeights["LoRA Weights<br/>Low-rank matrices<br/>~1-2GB per adapter"]
    
    Wrapper["FluxLoraWrapper<br/>src/flux/model.py<br/>Combines base + LoRA"]
    
    LoadFunc["load_from_checkpoint()<br/>lora_paths parameter<br/>Loads multiple LoRAs"]
    
    Output["Modified Model<br/>Structural conditioning<br/>Original + adapter behavior"]
    
    BaseModel --> Wrapper
    LoRAWeights --> LoadFunc
    LoadFunc --> Wrapper
    Wrapper --> Output
```

**LoRA Implementation Details**:
- Wraps base `Flux` model with `FluxLoraWrapper` class
- Supports loading multiple LoRA weights simultaneously via `lora_paths` parameter
- LoRA weights stored separately from base model
- Can be enabled/disabled by including/excluding from `lora_paths`
- Canny and Depth LoRA adapters available for FLUX.1 dev

### Redux Adapter

Redux differs from LoRA in that it operates by augmenting text embeddings rather than modifying model weights:

**Redux Operation**:
1. Encodes input image through specialized image encoder
2. Produces image embedding vector
3. Concatenates image embedding to text embedding via `prepare_redux()`
4. Passes combined embedding to base model (dev or schnell)
5. Base model generates variation guided by image embedding

**Key Difference**: Redux is a conditioning adapter, not a weight adapter. It requires the base model checkpoint but adds its own image encoder component.

Sources: [README.md:46]()

---

## Model Loading and Configuration

All model variants are defined in the `configs` dictionary in [src/flux/util.py](). Each configuration is a `ModelSpec` object specifying:

```mermaid
graph TB
    ConfigDict["configs: dict<br/>src/flux/util.py<br/>Model specifications"]
    
    ModelSpec["ModelSpec dataclass<br/>- repo_id: HuggingFace path<br/>- repo_flow: Model checkpoint<br/>- repo_ae: Autoencoder<br/>- ckpt_path: Local override"]
    
    LoadFunc["load_from_checkpoint()<br/>Downloads from HF<br/>Caches locally"]
    
    FluxModel["Flux model instance<br/>or FluxLoraWrapper<br/>Ready for inference"]
    
    ConfigDict --> ModelSpec
    ModelSpec --> LoadFunc
    LoadFunc --> FluxModel
    
    EnvVars["Environment Variables<br/>FLUX_MODEL<br/>FLUX_AE<br/>FLUX_LORA<br/>FLUX_REDUX"]
    
    EnvVars -.overrides.-> ModelSpec
```

### Available Model Configurations

The `configs` dictionary contains entries for:
- `"flux-schnell"`: Apache 2.0 base model
- `"flux-dev"`: Non-commercial base model  
- `"flux-krea"`: Aesthetic-focused variant
- Additional keys for control, fill, kontext, and redux variants

### Loading Flow

1. CLI or Python code requests model by name (e.g., `"flux-dev"`)
2. `configs` dictionary provides `ModelSpec` with HuggingFace repository paths
3. `load_from_checkpoint()` downloads weights to local `checkpoints/` directory
4. Environment variables (`FLUX_MODEL`, `FLUX_AE`, etc.) can override default paths
5. Model instantiated as `Flux` or `FluxLoraWrapper` based on variant type

Sources: [README.md:33-48]()

---

## Performance Characteristics

| Model | Parameters | Checkpoint Size | Steps | Relative Speed | Quality Tier |
|-------|-----------|----------------|-------|----------------|--------------|
| schnell | 12B | ~23GB | 4 | Fastest (baseline) | Good |
| dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent |
| Krea dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (aesthetic) |
| Canny dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Depth dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Canny LoRA | +LoRA | +1-2GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Depth LoRA | +LoRA | +1-2GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Fill dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (inpainting) |
| Kontext dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (editing) |
| Redux dev | +adapter | +adapter size | ~50 | 1/12.5× schnell | Excellent (variation) |

**Performance Notes**:
- Schnell achieves 4-step generation through distillation, trading quality for speed
- All dev models use ~50 steps by default (configurable)
- LoRA adapters add minimal memory overhead compared to full models
- TensorRT optimization can significantly improve inference speed across all variants (see [4.5](#4.5))
- CPU offloading (`--offload` flag) enables running on lower-memory systems at cost of speed

Sources: [model_cards/FLUX.1-dev.md:1-47]()

---

## Command Line Interface for Model Variants

Each model variant has a corresponding CLI subcommand:

| Model Type | CLI Subcommand | Example |
|-----------|----------------|---------|
| Base T2I | `python -m flux t2i` | `python -m flux t2i --prompt "astronaut"` |
| Canny control | `python -m flux control` | `python -m flux control --control-image edges.jpg` |
| Depth control | `python -m flux control` | `python -m flux control --control-image depth.jpg` |
| Fill | `python -m flux fill` | `python -m flux fill --image input.jpg --mask mask.jpg` |
| Kontext | `python -m flux kontext` | `python -m flux kontext --image input.jpg --prompt "edit instructions"` |
| Redux | `python -m flux redux` | `python -m flux redux --image ref.jpg --prompt "variation"` |

**Model Selection Flags**:
- `--name`: Specifies model variant (e.g., `flux-dev`, `flux-schnell`)
- `--lora`: Path(s) to LoRA adapter weights for combining with base model
- `--track_usage`: Enables commercial usage tracking (required for licensed use)

For detailed CLI usage: see [2.1](#2.1)

Sources: [README.md:62-82]()

---

## Architectural Differences Between Variants

While all models share the base `Flux` transformer architecture, they differ in:

### 1. Input Processing
- **Base models**: Process text embeddings only
- **Control models**: Concatenate control image channels to latent input
- **Fill model**: Uses 384 input channels (vs 64 for base) to accommodate masked image
- **Kontext**: Adds image patches to transformer sequence
- **Redux**: Concatenates image embeddings to text embeddings

### 2. Training Objectives
- **schnell**: Trained with guidance distillation for 4-step generation
- **dev**: Trained with standard diffusion objective for 50-step generation
- **Krea**: Fine-tuned for aesthetic photography outputs
- **Control models**: Trained to respect structural conditioning
- **Fill**: Trained specifically for masked region generation
- **Kontext**: Trained for context-aware editing
- **Redux**: Trained for image-guided variation generation

### 3. Model Weights
- **Base models**: Standalone checkpoint files
- **LoRA adapters**: Small weight matrices applied to base model
- **Redux**: Additional image encoder + adapter weights

### 4. Preparation Functions

Different `prepare_*()` functions in [src/flux/sampling.py]() handle variant-specific input processing:

| Function | Models | Purpose |
|----------|--------|---------|
| `prepare()` | schnell, dev, Krea | Base text-to-image preparation |
| `prepare_control()` | Canny, Depth (full) | Structural conditioning setup |
| `prepare_fill()` | Fill | Masked image preparation |
| `prepare_kontext()` | Kontext | Image editing preparation |
| `prepare_redux()` | Redux | Image variation preparation |

Sources: [README.md:33-48]()

---

## Summary

The FLUX model family provides ten open-weight variants spanning three architectural patterns:

1. **Base Models** (schnell, dev, Krea): Standalone text-to-image generation
2. **Adapters** (Canny/Depth LoRA, Redux): Lightweight additions to base models  
3. **Specialized Models** (Canny/Depth full, Fill, Kontext): Task-specific architectures

All models share a 12B parameter rectified flow transformer core but differ in:
- Licensing (Apache 2.0 for schnell, non-commercial for dev variants)
- Speed/quality trade-offs (4 steps for schnell vs ~50 for dev models)
- Conditioning mechanisms (channel/sequence/text concatenation)
- Task specialization (generation, conditioning, inpainting, editing, variation)

Model selection depends on use case requirements, licensing constraints, computational resources, and quality/speed priorities. See child pages [3.1](#3.1) through [3.5](#3.5) for detailed usage instructions for each model type.

Sources: [README.md:1-111](), [model_cards/FLUX.1-dev.md:1-47]()

---

