<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 6 Evaluation and Benchmarking · fetched 2026-12-14 -->

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of VTP's evaluation system, which tests the model's three core capabilities: zero-shot classification, linear probing, and image reconstruction. The evaluation framework demonstrates VTP's multi-paradigm learning approach by measuring performance across understanding (CLIP-style and SSL) and reconstruction tasks.

For detailed instructions on running specific evaluations, see:
- [Zero-Shot Evaluation](#6.1) for CLIP-style classification
- [Linear Probing Evaluation](#6.2) for SSL feature quality
- [Reconstruction Evaluation](#6.3) for pixel-level accuracy
- [Evaluation Tools](#6.4) for the underlying tools package

For information about using VTP for inference rather than evaluation, see [VTP Model Usage](#4).

## Overview

VTP's evaluation system is designed to verify the three learning paradigms used during pre-training:

| Evaluation Task | Measured Capability | VTP API Used | Metric | VTP-L Performance |
|----------------|---------------------|--------------|--------|-------------------|
| Zero-Shot Classification | Contrastive learning (CLIP-style) | `get_clip_image_feature`, `get_clip_text_feature` | ImageNet accuracy | 78.2% |
| Linear Probing | Self-supervised learning (SSL) | `get_last_layer_feature`, `get_intermediate_layers_feature` | ImageNet accuracy | 85.7% |
| Reconstruction | Pixel-level reconstruction | `get_reconstruction_latents`, `get_latents_decoded_images` | rFID | 0.36 |

Each evaluation task validates a different aspect of VTP's latent space quality, demonstrating that joint optimization produces a unified representation suitable for both understanding and generation tasks.

Sources: [README.md:136-163]()

## Evaluation System Architecture

The evaluation system consists of three layers: shell scripts for distributed execution, Python evaluation scripts that handle data loading and metrics, and the tools package that provides reusable evaluation utilities.

```mermaid
graph TB
    subgraph "Shell Scripts Layer"
        ZS_SH["test_zero_shot_hf.sh"]
        LP_SH["test_linear_probing_hf.sh"]
        RC_SH["test_reconstruction_hf.sh"]
    end
    
    subgraph "Python Evaluation Scripts"
        ZS_PY["tools/test_zero_shot_hf.py"]
        LP_PY["tools/test_linear_probing_hf.py"]
        RC_PY["tools/test_reconstruction_hf.py"]
    end
    
    subgraph "Tools Package"
        TOOLS_INIT["tools/__init__.py"]
        ZS_TOOLS["zero_shot module"]
        LP_TOOLS["linear_probing module"]
        RC_TOOLS["reconstruction module"]
        
        TOOLS_INIT --> ZS_TOOLS
        TOOLS_INIT --> LP_TOOLS
        TOOLS_INIT --> RC_TOOLS
    end
    
    subgraph "VTP Model APIs"
        MODEL["VTPModel"]
        CLIP_API["get_clip_image_feature<br/>get_clip_text_feature"]
        SSL_API["get_last_layer_feature<br/>get_intermediate_layers_feature"]
        RECON_API["get_reconstruction_latents<br/>get_latents_decoded_images"]
        
        MODEL --> CLIP_API
        MODEL --> SSL_API
        MODEL --> RECON_API
    end
    
    subgraph "Data Sources"
        IMAGENET["ImageNet Dataset"]
        CLASSNAMES["ImageNet Class Names"]
    end
    
    ZS_SH --> ZS_PY
    LP_SH --> LP_PY
    RC_SH --> RC_PY
    
    ZS_PY --> ZS_TOOLS
    LP_PY --> LP_TOOLS
    RC_PY --> RC_TOOLS
    
    ZS_TOOLS --> CLIP_API
    LP_TOOLS --> SSL_API
    RC_TOOLS --> RECON_API
    
    IMAGENET --> ZS_PY
    IMAGENET --> LP_PY
    IMAGENET --> RC_PY
    CLASSNAMES --> ZS_PY
```

Sources: [README.md:178-208](), Diagram 4 from high-level architecture

## Evaluation Tasks

### Zero-Shot Classification

Zero-shot classification evaluates VTP's contrastive learning capability by testing its CLIP-style understanding of images and text. The evaluation computes cosine similarity between image features and text features for ImageNet class names, measuring top-1 accuracy without any fine-tuning.

**Key components:**
- Shell script: `scripts/test_zero_shot_hf.sh`
- Python script: `tools/test_zero_shot_hf.py`
- VTP methods: `get_clip_image_feature()`, `get_clip_text_feature()`

See [Zero-Shot Evaluation](#6.1) for detailed usage.

### Linear Probing

Linear probing evaluates the quality of VTP's self-supervised features by training a linear classifier on frozen features. This tests whether the learned representations contain semantic information useful for downstream classification tasks.

**Key components:**
- Shell script: `scripts/test_linear_probing_hf.sh`
- Python script: `tools/test_linear_probing_hf.py`
- VTP methods: `get_last_layer_feature()`, `get_intermediate_layers_feature()`

See [Linear Probing Evaluation](#6.2) for detailed usage.

### Reconstruction

Reconstruction evaluation measures VTP's ability to encode and decode images with minimal loss of visual information. The metric used is rFID (reconstruction FID), which compares reconstructed images to originals in feature space.

**Key components:**
- Shell script: `scripts/test_reconstruction_hf.sh`
- Python script: `tools/test_reconstruction_hf.py`
- VTP methods: `get_reconstruction_latents()`, `get_latents_decoded_images()`

See [Reconstruction Evaluation](#6.3) for detailed usage.

Sources: [README.md:189-208]()

## Performance Benchmarks

VTP achieves competitive performance across all three evaluation tasks, demonstrating the effectiveness of joint multi-paradigm learning. The following table compares VTP against specialized models:

### Comparison with State-of-the-Art Models

| Model | Zero-shot Acc. | Linear Probing | rFID | Generation FID |
|-------|----------------|----------------|------|----------------|
| **Understanding-focused** | | | | |
| OpenCLIP | 74.0 | - | - | - |
| CLIP | 75.5 | - | - | - |
| SigLIP | **80.5** | - | - | - |
| MAE | - | 85.9 | - | - |
| DINOv2 | - | **86.7** | - | - |
| **Reconstruction-focused** | | | | |
| UniTok | 70.8 | - | 0.41 | - |
| VILA-U | 73.3 | - | 1.80 | - |
| VA-VAE-f16d32 | - | - | 0.28 | 4.29 |
| VA-VAE-f16d64 | - | - | **0.15** | - |
| RAE-f16d768 | - | 84.5 | 0.57 | 4.28 |
| **Multi-paradigm (VTP)** | | | | |
| VTP-S-f16d64 | 66.7 | 77.5 | 0.98 | 5.46 |
| VTP-B-f16d64 | 73.2 | 81.0 | 0.74 | 3.88 |
| VTP-L-f16d64 | 78.2 | 85.7 | 0.36 | **2.81** |

**Key observations:**
- VTP-L achieves 78.2% zero-shot accuracy, approaching specialized CLIP models (75.5%)
- VTP-L achieves 85.7% linear probing accuracy, approaching specialized DINOv2 (86.7%)
- VTP-L achieves 0.36 rFID, balancing reconstruction quality with semantic understanding
- VTP-L achieves the best generation FID (2.81), demonstrating that multi-paradigm learning creates latent spaces more suitable for generation than reconstruction-only approaches

Sources: [README.md:137-163]()

## Evaluation Workflow

The following diagram illustrates the complete workflow for running evaluations, from script invocation to metric computation:

```mermaid
graph LR
    subgraph "User Actions"
        USER_ZS["bash scripts/<br/>test_zero_shot_hf.sh"]
        USER_LP["bash scripts/<br/>test_linear_probing_hf.sh"]
        USER_RC["bash scripts/<br/>test_reconstruction_hf.sh"]
    end
    
    subgraph "Script Processing"
        PARSE["Parse config:<br/>- model_path<br/>- data_path<br/>- num_workers<br/>- batch_size"]
        LAUNCH["Launch torchrun<br/>for distributed eval"]
    end
    
    subgraph "Data Pipeline"
        LOAD["Load ImageNet<br/>validation set"]
        PREP["Image preprocessing:<br/>resize to 256x256<br/>normalize"]
        BATCH["Create batches<br/>with DistributedSampler"]
    end
    
    subgraph "Model Inference"
        LOAD_MODEL["Load VTPModel<br/>from HuggingFace"]
        FORWARD["Forward pass:<br/>extract features<br/>or reconstruct"]
        GATHER["Gather results<br/>across GPUs"]
    end
    
    subgraph "Metric Computation"
        COMPUTE["Compute metrics:<br/>- Accuracy (top-1/top-5)<br/>- rFID<br/>- Linear probe loss"]
        REPORT["Report final<br/>performance"]
    end
    
    USER_ZS --> PARSE
    USER_LP --> PARSE
    USER_RC --> PARSE
    
    PARSE --> LAUNCH
    LAUNCH --> LOAD
    LOAD --> PREP
    PREP --> BATCH
    BATCH --> LOAD_MODEL
    LOAD_MODEL --> FORWARD
    FORWARD --> GATHER
    GATHER --> COMPUTE
    COMPUTE --> REPORT
```

Sources: [README.md:189-208]()

## Script Execution

All evaluation scripts follow a common pattern for distributed execution:

### Basic Usage Pattern

Each evaluation task is invoked through its shell script, which must be modified to set the appropriate paths:

**For zero-shot classification:**
```bash
bash scripts/test_zero_shot_hf.sh
```

**For linear probing:**
```bash
bash scripts/test_linear_probing_hf.sh
```

**For reconstruction:**
```bash
bash scripts/test_reconstruction_hf.sh
```

### Required Path Modifications

Before running any evaluation script, modify the following paths within the shell script:
- `model_path`: Path to VTP model on HuggingFace (e.g., `MiniMaxAI/VTP-Large-f16d64`)
- `data_path`: Path to ImageNet validation set
- `num_workers`: Number of data loading workers (default: 8)
- `batch_size`: Batch size per GPU (default: 256)

### Distributed Execution

The shell scripts use `torchrun` for multi-GPU evaluation, automatically distributing the workload across available GPUs. The scripts handle:
- Distributed data loading with `DistributedSampler`
- Feature gathering across GPUs with `torch.distributed.all_gather`
- Synchronized metric computation on rank 0

Sources: [README.md:189-208]()

## Model API Methods

VTP exposes specific methods for each evaluation task. The following table maps evaluation tasks to their corresponding model methods:

| Evaluation Task | VTPModel Methods | Input | Output |
|----------------|------------------|-------|--------|
| Zero-Shot | `get_clip_image_feature(image, normalize=True)` | `(B, 3, 256, 256)` | `(B, embed_dim)` |
| | `get_clip_text_feature(text, normalize=True)` | `(B, context_length)` | `(B, embed_dim)` |
| Linear Probing | `get_last_layer_feature(image)` | `(B, 3, 256, 256)` | dict with `cls_token`, `patch_tokens` |
| | `get_intermediate_layers_feature(image, n=4)` | `(B, 3, 256, 256)` | list of `(patch_tokens, cls_token)` tuples |
| Reconstruction | `get_reconstruction_latents(image)` | `(B, 3, 256, 256)` | `(B, 64, 16, 16)` |
| | `get_latents_decoded_images(latents)` | `(B, 64, 16, 16)` | `(B, 3, 256, 256)` |

**Common parameters:**
- All methods support automatic mixed precision with `torch.autocast("cuda")`
- Image inputs should be normalized with ImageNet mean/std: `[0.485, 0.456, 0.406]` / `[0.229, 0.224, 0.225]`
- Text inputs require tokenization using `get_tokenizer()` from `vtp.tokenizers`

Sources: [README.md:89-131]()

## Tools Package Structure

The evaluation system relies on a modular tools package that provides reusable components:

```mermaid
graph TB
    subgraph "tools/__init__.py"
        INIT["Package initialization"]
    end
    
    subgraph "Zero-Shot Module"
        ZS_UTILS["Classification utilities"]
        ZS_PROMPT["Prompt templates"]
        ZS_METRIC["Accuracy computation"]
    end
    
    subgraph "Linear Probing Module"
        LP_TRAIN["Linear classifier training"]
        LP_EVAL["Feature extraction"]
        LP_METRIC["Validation accuracy"]
    end
    
    subgraph "Reconstruction Module"
        RC_ENCODE["Batch encoding"]
        RC_DECODE["Batch decoding"]
        RC_FID["rFID computation"]
    end
    
    subgraph "Common Utilities"
        DATA["ImageNet data loading"]
        DIST["Distributed helpers"]
        METRICS["Metric aggregation"]
    end
    
    INIT --> ZS_UTILS
    INIT --> LP_TRAIN
    INIT --> RC_ENCODE
    
    ZS_UTILS --> DATA
    ZS_UTILS --> DIST
    ZS_UTILS --> METRICS
    
    LP_TRAIN --> DATA
    LP_TRAIN --> DIST
    LP_TRAIN --> METRICS
    
    RC_ENCODE --> DATA
    RC_ENCODE --> DIST
    RC_FID --> METRICS
```

The tools package is organized to support:
- **Modularity**: Each evaluation task has dedicated utilities
- **Reusability**: Common functions (data loading, distributed training) are shared
- **Extensibility**: New evaluation tasks can easily integrate with existing infrastructure

For detailed documentation of the tools package API, see [Evaluation Tools](#6.4).

Sources: Diagram 4 from high-level architecture

## Integration with VTP Model

The evaluation system directly interfaces with VTP's three main components:

1. **Vision Encoder (trunk)**: Provides features for linear probing and reconstruction latents
2. **Text Encoder (text_transformer)**: Provides text embeddings for zero-shot classification
3. **Pixel Decoder (pixel_decoder)**: Reconstructs images from latents for reconstruction evaluation

This architecture ensures that each evaluation task tests a specific component while leveraging the shared vision encoder, validating VTP's unified multi-paradigm approach.

Sources: [README.md:76-80](), Diagram 2 from high-level architecture

---

