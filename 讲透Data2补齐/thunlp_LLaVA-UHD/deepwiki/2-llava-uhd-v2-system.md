<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · page 2 LLaVA-UHD v2 System · fetched 2026-11-22 -->

# LLaVA-UHD v2 System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the **LLaVA-UHD v2** multimodal large language model (MLLM), explaining its core architecture, key innovations, and improvements over the previous version. LLaVA-UHD v2 is designed to achieve superior high-resolution image understanding through two novel components: the Visual Detail Injection Module (VDIM) and the Hierarchical Window (Hiwin) transformer.

**Scope of this document:**
- High-level system architecture and component relationships
- Key innovations that differentiate v2 from v1
- Model variants and configuration options
- Data flow through the system

**For detailed information, see:**
- [Architecture Overview](#2.1) - Deep dive into component architecture
- [Visual Detail Injection Module](#2.2) - VDIM implementation details
- [Hierarchical Window Transformer](#2.3) - Hiwin transformer mechanics
- [Training Pipeline](#2.4) - Three-stage training process
- [Evaluation and Benchmarks](#2.5) - Performance metrics and evaluation methods

Sources: [README.md:1-143]()

---

## What is LLaVA-UHD v2?

LLaVA-UHD v2 is a multimodal large language model that integrates high-resolution semantic pyramids via a Hierarchical Window Transformer. Accepted at AAAI-26, it represents a significant advancement in vision-language understanding, achieving an **average performance boost of 3.7% across 14 benchmarks** compared to LLaVA-UHD v1, with notable improvements such as **9.3% on DocVQA**.

The system processes high-resolution images through a carefully designed vision-language pipeline that preserves both fine-grained visual details and high-level semantic information. Unlike traditional approaches that compress visual features uniformly, LLaVA-UHD v2 constructs a multi-scale semantic representation that enables the model to answer questions requiring diverse levels of visual granularity.

### Key Capabilities

| Capability | Description | Performance Gain |
|------------|-------------|------------------|
| **Document Understanding** | OCR, table recognition, chart interpretation | +9.3% on DocVQA |
| **Multi-scale Reasoning** | Reasoning across different visual scales | +3.7% average across 14 benchmarks |
| **High-resolution Processing** | Processing images at resolutions up to 1008×672 | Maintains detail at high resolutions |
| **General VQA** | Visual question answering on diverse tasks | Consistent improvements across MME, AI2D, TextVQA, etc. |

Sources: [README.md:29-48]()

---

## Key Innovations

LLaVA-UHD v2 introduces two fundamental innovations that enable superior high-resolution image understanding:

### Visual Detail Injection Module (VDIM)

The VDIM progressively injects low-level visual details into high-level language-aligned semantic features, forming an **Inverse Semantic Pyramid (ISP)**. This approach reverses the traditional feature pyramid by starting with semantically-rich features and progressively adding fine-grained visual details at multiple scales.

**Key characteristics:**
- Pre-trained separately on MS-COCO stuff 2017 segmentation data
- Operates on CLIP-ViT-L/14-336 visual encoder features
- Creates multi-scale features: from high-level semantics to low-level details
- Checkpoint available: `clip-large-vdim.ckpt`

### Hierarchical Window (Hiwin) Transformer

The Hiwin transformer leverages **cross-scale window attention** to condense multi-level semantics from the ISP into a compact, information-rich representation. It processes features hierarchically, allowing the model to capture both local details and global context efficiently.

**Key characteristics:**
- Uses cross-scale windows for attention computation
- Constructs a high-resolution semantic pyramid
- Serves as the vision-language projector
- Trained as part of the main model (not separately)

Sources: [README.md:44-59]()

---

## System Architecture

### High-Level Component Diagram

```mermaid
graph TB
    INPUT["High-Resolution Image<br/>(e.g., 1008×672)"]
    
    subgraph VISUAL["Visual Processing"]
        CLIP["CLIP-ViT-L/14-336<br/>Visual Encoder<br/>(pretrained_models/)"]
        VDIM["Visual Detail Injection Module<br/>clip-large-vdim.ckpt<br/>(vdim/configs/vdim_upsampler.yaml)"]
        ISP["Inverse Semantic Pyramid<br/>(Multi-scale Features)"]
    end
    
    subgraph PROJECTION["Vision-Language Projection"]
        HIWIN["Hierarchical Window Transformer<br/>mm_projector.bin<br/>(--mm_projector_type adapt_spatial_resampler_v2)"]
        PYRAMID["High-Resolution Semantic Pyramid"]
    end
    
    subgraph LLM_BLOCK["Language Generation"]
        LLM["Language Model<br/>Vicuna-7B-v1.5 or Qwen2.0-7B<br/>(pretrained_models/)"]
        OUTPUT["Text Response"]
    end
    
    INPUT --> CLIP
    CLIP --> VDIM
    VDIM --> ISP
    ISP --> HIWIN
    HIWIN --> PYRAMID
    PYRAMID --> LLM
    LLM --> OUTPUT
```

Sources: [README.md:44-59](), [README.md:68]()

### Component Mapping to Codebase

```mermaid
graph LR
    subgraph CODE["Codebase Structure"]
        VDIM_CODE["vdim/<br/>VDIM Implementation"]
        VDIM_CONFIG["vdim/configs/vdim_upsampler.yaml<br/>VDIM Hyperparameters"]
        TRAIN_VDIM["vdim-pretrain.sh<br/>VDIM Training Script"]
        
        MODEL_CODE["llava/<br/>Model Implementation"]
        TRAIN_MODEL["model-train.sh<br/>Model Training Script"]
        
        PRETRAINED["pretrained_models/<br/>CLIP-ViT-L/14-336<br/>Vicuna-7B-v1.5"]
        
        CHECKPOINTS["checkpoints_new/<br/>Trained Model Checkpoints"]
        
        DATA["playground/data/<br/>Training Data"]
        
        EVAL["eval.sh<br/>Evaluation Scripts"]
    end
    
    VDIM_CONFIG --> TRAIN_VDIM
    PRETRAINED --> TRAIN_VDIM
    TRAIN_VDIM --> CHECKPOINTS
    
    TRAIN_VDIM --> TRAIN_MODEL
    DATA --> TRAIN_MODEL
    TRAIN_MODEL --> CHECKPOINTS
    
    CHECKPOINTS --> EVAL
```

Sources: [README.md:60-96]()

---

## System Components Overview

The LLaVA-UHD v2 system consists of five major components, each serving a specific role in the vision-language pipeline:

### 1. Visual Encoder (CLIP-ViT-L/14-336)

The visual encoder is a pre-trained CLIP vision transformer that processes input images and generates initial feature representations. It operates at 336×336 resolution patches.

**Location:** `./pretrained_models/clip-vit-large-patch14-336`

**Configuration:** Downloaded from HuggingFace (openai/clip-vit-large-patch14-336)

### 2. Visual Detail Injection Module (VDIM)

VDIM progressively enhances visual features by injecting fine-grained details into semantic representations, creating the Inverse Semantic Pyramid.

**Configuration file:** `vdim/configs/vdim_upsampler.yaml`

**Pre-training script:** `vdim-pretrain.sh`

**Checkpoint:** `clip-large-vdim.ckpt` (available on HuggingFace)

### 3. Hierarchical Window Transformer

The core innovation that serves as the vision-language projector, condensing multi-scale features into a format suitable for the language model.

**Configured via:** `--mm_projector_type adapt_spatial_resampler_v2` flag

**Checkpoint:** `mm_projector.bin` (included in model checkpoints)

### 4. Language Model

The text generation backbone that processes visual features and generates responses.

**Supported variants:**
- Vicuna-7B-v1.5
- Vicuna-13B
- Qwen2.0-7B-instruct

**Location:** `./pretrained_models/vicuna-7b-v1.5/` or similar

### 5. Training and Evaluation Infrastructure

Scripts and configurations for training the model and evaluating its performance.

**Training scripts:** `vdim-pretrain.sh`, `model-train.sh`

**Evaluation scripts:** `eval.sh`, `VLMEvalKit/eval.sh`

Sources: [README.md:68](), [README.md:83-95](), [README.md:118-123]()

---

## Relationship to LLaVA-UHD v1

LLaVA-UHD v2 is built upon LLaVA-UHD v1 but introduces significant architectural improvements:

### Comparison Table

| Aspect | LLaVA-UHD v1 | LLaVA-UHD v2 |
|--------|--------------|--------------|
| **Vision-Language Projector** | Spatially Constrained Resampler | Hierarchical Window Transformer |
| **Feature Construction** | Single-scale compressed features | Multi-scale semantic pyramid (ISP + High-res pyramid) |
| **Visual Processing** | Direct feature compression | Two-stage: VDIM → Hiwin transformer |
| **Configuration Flag** | `--mm_projector_type adapt_spatial_resampler_v1`<br/>`--feature_mode uhd_v1` | `--mm_projector_type adapt_spatial_resampler_v2`<br/>`--feature_mode uhd_v2` (default) |
| **Performance (14 benchmarks avg)** | Baseline | +3.7% improvement |
| **DocVQA Performance** | Baseline | +9.3% improvement |

### Backward Compatibility

LLaVA-UHD v1 mode can still be used by setting specific flags in the training script:

```bash
--mm_projector_type adapt_spatial_resampler_v1
--feature_mode uhd_v1
```

This allows researchers to compare both versions within the same codebase.

Sources: [README.md:29-48](), [README.md:117-123]()

---

## Data Flow Through the System

### Processing Pipeline Diagram

```mermaid
flowchart TB
    INPUT["Input Image<br/>Variable resolution"]
    
    subgraph ENCODE["Stage 1: Visual Encoding"]
        RESIZE["Resize/Pad to<br/>compatible dimensions"]
        CLIP_PATCH["CLIP patch extraction<br/>336×336 patches"]
        CLIP_FEAT["CLIP feature maps<br/>(high-level semantics)"]
    end
    
    subgraph VDIM_STAGE["Stage 2: Detail Injection"]
        VDIM_PROC["VDIM processing"]
        MULTI_SCALE["Multi-scale features<br/>(Inverse Semantic Pyramid)"]
        DETAIL_INJECT["Low-level details<br/>progressively injected"]
    end
    
    subgraph HIWIN_STAGE["Stage 3: Hierarchical Condensation"]
        WINDOW_ATT["Cross-scale window attention"]
        PYRAMID_BUILD["High-resolution semantic<br/>pyramid construction"]
        COMPRESSED["Compressed visual tokens"]
    end
    
    subgraph LLM_STAGE["Stage 4: Language Generation"]
        CONCAT["Concatenate with<br/>text prompt tokens"]
        AUTOREGRESS["Autoregressive generation"]
        RESPONSE["Generated text response"]
    end
    
    INPUT --> RESIZE
    RESIZE --> CLIP_PATCH
    CLIP_PATCH --> CLIP_FEAT
    
    CLIP_FEAT --> VDIM_PROC
    VDIM_PROC --> MULTI_SCALE
    MULTI_SCALE --> DETAIL_INJECT
    
    DETAIL_INJECT --> WINDOW_ATT
    WINDOW_ATT --> PYRAMID_BUILD
    PYRAMID_BUILD --> COMPRESSED
    
    COMPRESSED --> CONCAT
    CONCAT --> AUTOREGRESS
    AUTOREGRESS --> RESPONSE
```

Sources: [README.md:44-59]()

### Training Data Flow

```mermaid
flowchart LR
    subgraph STAGE1["Stage 1: VDIM Pre-training"]
        COCO["MS-COCO Stuff 2017<br/>Segmentation data<br/>(playground/data/)"]
        VDIM_TRAIN["vdim-pretrain.sh<br/>vdim/configs/vdim_upsampler.yaml"]
        VDIM_CKPT["clip-large-vdim.ckpt<br/>(Output checkpoint)"]
    end
    
    subgraph STAGE2["Stage 2: Model Pre-training"]
        LAION["LAION-CC-SBU 558K<br/>BLIP captions<br/>(playground/data/)"]
        PRETRAIN["model-train.sh<br/>(pretrain mode)"]
        PROJ_CKPT["mm_projector.bin<br/>(Output checkpoint)"]
    end
    
    subgraph STAGE3["Stage 3: Fine-tuning"]
        SFT["LLaVA-UHD-v2-SFT-Data<br/>llava-uhd-v2-sft-data.json<br/>(playground/data/)"]
        FINETUNE["model-train.sh<br/>(finetune mode)"]
        FINAL["Final Model<br/>(checkpoints_new/)"]
    end
    
    COCO --> VDIM_TRAIN
    VDIM_TRAIN --> VDIM_CKPT
    
    VDIM_CKPT --> PRETRAIN
    LAION --> PRETRAIN
    PRETRAIN --> PROJ_CKPT
    
    PROJ_CKPT --> FINETUNE
    SFT --> FINETUNE
    FINETUNE --> FINAL
```

Sources: [README.md:73-95]()

---

## Model Variants

LLaVA-UHD v2 is available in multiple configurations, differing primarily in the language model backbone:

### Available Checkpoints

| Model Name | Language Model | Parameters | HuggingFace Link |
|------------|----------------|------------|------------------|
| `LLaVA-UHD-v2` | Vicuna-7B-v1.5 | 7B | [YipengZhang/LLaVA-UHD-v2](https://huggingface.co/YipengZhang/LLaVA-UHD-v2) |
| `LLaVA-UHD-v2-Qwen2.0-7B` | Qwen2.0-7B-instruct | 7B | [YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B](https://huggingface.co/YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B) |
| `LLaVA-UHD-v2-Vicuna-13B` | Vicuna-13B | 13B | [YipengZhang/LLaVA-UHD-v2-Vicuna-13B](https://huggingface.co/YipengZhang/LLaVA-UHD-v2-Vicuna-13B) |

### Shared Components

All model variants share:
- **Visual Encoder:** CLIP-ViT-L/14-336
- **VDIM Module:** `clip-large-vdim.ckpt`
- **Architecture:** Hierarchical Window Transformer projector
- **Resolution Support:** Up to 1008×672 (336px base)

### Model Selection Guidelines

- **For research/development:** Use 7B variants for faster iteration
- **For production/best performance:** Use 13B variant for maximum accuracy
- **For Chinese language tasks:** Use Qwen2.0-7B variant for better multilingual support

Sources: [README.md:14-18](), [README.md:27-28](), [README.md:68]()

---

## Configuration and Feature Modes

### Key Training Flags

The system behavior is controlled through command-line arguments in the training scripts:

| Flag | Purpose | Values |
|------|---------|--------|
| `--mm_projector_type` | Specifies the vision-language projector | `adapt_spatial_resampler_v2` (v2)<br/>`adapt_spatial_resampler_v1` (v1) |
| `--feature_mode` | Specifies feature extraction mode | `uhd_v2` (default, v2 mode)<br/>`uhd_v1` (v1 mode) |
| `--model_name_or_path` | Path to language model | `./pretrained_models/vicuna-7b-v1.5` |
| `--vision_tower` | Path to CLIP encoder | `./pretrained_models/clip-vit-large-patch14-336` |

### Important Note on Vicuna Configuration

When using Vicuna-7B-v1.5, a configuration change is required:

> "In the checkpoint path of vicuna-7b-v1.5, set 'do_sample' in 'generation_config.json' as 'True', otherwise there is an error when saving training checkpoint."

**File to modify:** `pretrained_models/vicuna-7b-v1.5/generation_config.json`

**Required change:** Set `"do_sample": true`

Sources: [README.md:68](), [README.md:118-123]()

---

## Integration Points

### VLMEvalKit Integration

LLaVA-UHD v2 integrates with VLMEvalKit for standardized evaluation across multiple benchmarks. The model is registered as a supported VLM and can be evaluated using:

```bash
sh VLMEvalKit/eval.sh
```

**Evaluated benchmarks via VLMEvalKit:**
- OCR-Bench
- MMMU-val
- SEED-Image
- MMB (MMBench)
- RealWorldQA
- HR-Bench

For details on VLMEvalKit integration, see [VLMEvalKit Framework](#3).

### Custom Evaluation Scripts

The system also provides custom evaluation scripts for specific benchmarks:

```bash
sh eval.sh llava-uhd-144-7b
```

**Evaluated benchmarks via custom scripts:**
- MME
- AI2D
- DocVQA
- ChartVQA
- TextVQA
- GQA
- SciQA-IMG

Sources: [README.md:97-114]()

---

## Performance Characteristics

### Benchmark Performance Summary

LLaVA-UHD v2 demonstrates consistent improvements across diverse evaluation benchmarks:

| Benchmark Category | Performance Gain |
|-------------------|------------------|
| **Overall (14 benchmarks)** | +3.7% average |
| **Document Understanding (DocVQA)** | +9.3% |
| **Chart/Table Understanding** | Significant improvements |
| **General VQA** | Consistent gains |
| **High-Resolution Tasks** | Superior detail preservation |

### Key Strengths

1. **Multi-scale Reasoning:** The hierarchical semantic pyramid enables reasoning at multiple levels of visual granularity
2. **Detail Preservation:** VDIM ensures fine-grained visual details are not lost during compression
3. **Efficiency:** Despite processing high-resolution images, the model maintains reasonable computational costs
4. **Versatility:** Strong performance across document understanding, general VQA, and specialized tasks

Sources: [README.md:29-48]()

---

## Next Steps

For detailed information about specific subsystems:

- **[Architecture Overview](#2.1)** - Detailed component architecture and interactions
- **[Visual Detail Injection Module](#2.2)** - VDIM implementation and pre-training
- **[Hierarchical Window Transformer](#2.3)** - Hiwin transformer mechanics and attention mechanisms
- **[Training Pipeline](#2.4)** - Three-stage training process with scripts and data
- **[Evaluation and Benchmarks](#2.5)** - Evaluation methodology and benchmark results

For configuration and deployment:

- **[Environment Setup](#4.1)** - Python environment and dependencies
- **[Model Configuration](#4.3)** - Model paths and settings

For evaluation infrastructure:

- **[VLMEvalKit Framework](#3)** - Standardized evaluation toolkit
- **[Supported Benchmarks](#3.4)** - Available benchmarks and datasets

Sources: [README.md:1-143]()

---

