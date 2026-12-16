# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VLMEvalKit/README.md](VLMEvalKit/README.md)

</details>



## Purpose and Scope

This document provides an overview of the LLaVA-UHD repository, which contains two independent but complementary systems:

1. **LLaVA-UHD v2**: A multimodal large language model (MLLM) with advanced high-resolution image understanding capabilities
2. **VLMEvalKit**: A general-purpose evaluation framework for Large Vision-Language Models

This overview explains the purpose of each system, their relationship, and the high-level architecture of the repository. For detailed information about specific components:
- For LLaVA-UHD v2 architecture and training, see [LLaVA-UHD v2 System](#2)
- For VLMEvalKit evaluation framework, see [VLMEvalKit Framework](#3)
- For environment setup and configuration, see [Configuration and Setup](#4)

**Sources:** [README.md:1-143](), [VLMEvalKit/README.md:1-218]()

---

## Repository Structure

The LLaVA-UHD repository is organized around two major systems with minimal coupling. The systems can be used independently or together.

### Directory Organization

```mermaid
graph TB
    ROOT["Repository Root"]
    
    subgraph "LLaVA-UHD v2"
        LLAVA_CODE["llava/<br/>Model Implementation"]
        VDIM["vdim/<br/>Visual Detail Injection Module"]
        SCRIPTS["*.sh<br/>Training Scripts"]
        PLAYGROUND["playground/<br/>Training Data"]
    end
    
    subgraph "VLMEvalKit"
        VLMEVAL["VLMEvalKit/<br/>Evaluation Framework"]
        VLMEVAL_CODE["VLMEvalKit/vlmeval/<br/>Core Evaluation Code"]
    end
    
    subgraph "Documentation"
        DOCS["doc/<br/>English/Chinese/Japanese"]
    end
    
    subgraph "Configuration"
        PRETRAINED["pretrained_models/<br/>Base Model Checkpoints"]
        CHECKPOINTS["checkpoints_new/<br/>Trained Models"]
    end
    
    ROOT --> LLAVA_CODE
    ROOT --> VDIM
    ROOT --> SCRIPTS
    ROOT --> PLAYGROUND
    ROOT --> VLMEVAL
    ROOT --> DOCS
    ROOT --> PRETRAINED
    ROOT --> CHECKPOINTS
    
    VLMEVAL --> VLMEVAL_CODE
```

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `llava/` | LLaVA-UHD v2 model implementation | `model/`, `train/`, `eval/` |
| `vdim/` | Visual Detail Injection Module | `configs/vdim_upsampler.yaml`, training code |
| `VLMEvalKit/` | Evaluation framework | `run.py`, `vlmeval/config.py` |
| `playground/data/` | Training and evaluation datasets | Image annotations, captions |
| `pretrained_models/` | Base checkpoints | CLIP-ViT-L/14-336, Vicuna models |
| `checkpoints_new/` | Trained model outputs | Fine-tuned model weights |

**Sources:** [README.md:60-115]()

---

## System Architecture Overview

The repository implements two independent systems that share a common evaluation interface.

```mermaid
graph TB
    subgraph "LLaVA-UHD v2 System"
        CLIP["CLIP-ViT-L/14-336<br/>clip_vit_large_patch14_336"]
        VDIM_MOD["Visual Detail Injection Module<br/>vdim/"]
        HIWIN["Hierarchical Window Transformer<br/>llava/model/projector/"]
        LLM["Language Model<br/>Vicuna/Qwen2"]
        
        CLIP --> VDIM_MOD
        VDIM_MOD --> HIWIN
        HIWIN --> LLM
    end
    
    subgraph "Training Pipeline"
        VDIM_TRAIN["vdim-pretrain.sh"]
        MODEL_TRAIN["model-train.sh"]
        PRETRAIN_DATA["LAION-CC-SBU 558K"]
        SFT_DATA["LLaVA-UHD-v2-SFT-Data"]
        
        PRETRAIN_DATA --> MODEL_TRAIN
        SFT_DATA --> MODEL_TRAIN
    end
    
    subgraph "VLMEvalKit System"
        RUN["run.py<br/>Main Entry Point"]
        CONFIG["vlmeval/config.py<br/>supported_VLM"]
        MODELS["vlmeval/vlm/<br/>Model Implementations"]
        DATASET["vlmeval/dataset/<br/>Benchmark Datasets"]
        EVALUATE["vlmeval/evaluate/<br/>Metric Calculation"]
        
        RUN --> CONFIG
        CONFIG --> MODELS
        RUN --> DATASET
        RUN --> EVALUATE
    end
    
    subgraph "Evaluation Scripts"
        EVAL_SH["eval.sh"]
        VLMEVAL_SH["VLMEvalKit/eval.sh"]
    end
    
    VDIM_TRAIN -.trains.-> VDIM_MOD
    MODEL_TRAIN -.trains.-> HIWIN
    MODEL_TRAIN -.trains.-> LLM
    
    LLM --> EVAL_SH
    LLM --> VLMEVAL_SH
    EVAL_SH --> RUN
    VLMEVAL_SH --> RUN
```

**Sources:** [README.md:43-59](), [README.md:82-115](), [VLMEvalKit/README.md:24-25]()

---

## LLaVA-UHD v2: Multimodal Language Model

LLaVA-UHD v2 is an MLLM that processes high-resolution images by constructing a high-resolution semantic pyramid. The model achieves a 3.7% average improvement across 14 benchmarks compared to LLaVA-UHD v1, with a 9.3% improvement on DocVQA.

### Key Innovations

**1. Visual Detail Injection Module (VDIM)**
- Progressively injects low-level visual details into high-level semantic features
- Forms an Inverse Semantic Pyramid (ISP)
- Trained using MS-COCO segmentation data
- Configuration: [vdim/configs/vdim_upsampler.yaml]()
- Training script: [vdim-pretrain.sh]()

**2. Hierarchical Window Transformer**
- Cross-scale window attention mechanism
- Condenses multi-level semantics from the ISP
- Produces high-resolution semantic pyramid for the language model
- Implementation: `llava/model/projector/` directory

### Training Pipeline

```mermaid
graph LR
    STAGE1["Stage 1: VDIM Pre-training<br/>vdim-pretrain.sh<br/>MS-COCO Data"]
    STAGE2["Stage 2: Model Pre-training<br/>model-train.sh<br/>LAION-CC-SBU 558K"]
    STAGE3["Stage 3: Fine-tuning<br/>model-train.sh<br/>LLaVA-UHD-v2-SFT-Data"]
    
    CKPT1["clip-large-vdim.ckpt"]
    CKPT2["mm_projector.bin"]
    CKPT3["Final Model<br/>checkpoints_new/"]
    
    STAGE1 --> CKPT1
    CKPT1 --> STAGE2
    STAGE2 --> CKPT2
    CKPT2 --> STAGE3
    STAGE3 --> CKPT3
```

### Model Variants

| Model | Base LLM | HuggingFace Path |
|-------|----------|------------------|
| LLaVA-UHD-v2-7B | Qwen2.0-7B-instruct | `YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B` |
| LLaVA-UHD-v2-13B | Vicuna-13B | `YipengZhang/LLaVA-UHD-v2-Vicuna-13B` |

**Sources:** [README.md:43-59](), [README.md:73-95](), [README.md:27-34]()

---

## VLMEvalKit: Evaluation Framework

VLMEvalKit is an open-source toolkit for evaluating Large Vision-Language Models. It provides one-command evaluation across 60+ benchmarks and supports 80+ models through a unified interface.

### Core Design Principles

**1. Unified Model Interface**
- All VLMs implement `generate_inner()` function
- Model registry in `vlmeval/config.py` using `supported_VLM` dictionary
- Automatic data preprocessing and metric calculation

**2. Generation-Based Evaluation**
- All models use text generation for predictions
- Answer extraction via exact matching or LLM-based judges
- Supports MCQ, VQA, Yes/No, and Caption tasks

**3. Modular Architecture**

```mermaid
graph TB
    USER["User Command<br/>sh VLMEvalKit/eval.sh"]
    
    RUN["run.py<br/>Main Orchestrator"]
    
    CONFIG["config.py<br/>supported_VLM registry"]
    
    subgraph "Model Layer"
        VLM_INTERFACE["generate_inner<br/>Unified Interface"]
        API["API Models<br/>GPT-4v, Gemini, Claude"]
        LOCAL["Local Models<br/>LLaVA, InternVL, Qwen"]
    end
    
    subgraph "Dataset Layer"
        LOADER["Dataset Loader"]
        IMG_BENCH["Image Benchmarks<br/>MMBench, MMMU, DocVQA"]
        VIDEO_BENCH["Video Benchmarks<br/>MMBench-Video, Video-MME"]
    end
    
    subgraph "Evaluation Layer"
        INFERENCE["Inference Engine"]
        EXTRACTION["Answer Extraction"]
        EXACT["Exact Matching"]
        LLM_JUDGE["LLM-based Judge"]
    end
    
    subgraph "Output Layer"
        RESULTS["Results CSV"]
        LEADERBOARD["OpenVLM Leaderboard"]
    end
    
    USER --> RUN
    RUN --> CONFIG
    CONFIG --> VLM_INTERFACE
    VLM_INTERFACE --> API
    VLM_INTERFACE --> LOCAL
    
    RUN --> LOADER
    LOADER --> IMG_BENCH
    LOADER --> VIDEO_BENCH
    
    VLM_INTERFACE --> INFERENCE
    LOADER --> INFERENCE
    INFERENCE --> EXTRACTION
    EXTRACTION --> EXACT
    EXTRACTION --> LLM_JUDGE
    
    EXACT --> RESULTS
    LLM_JUDGE --> RESULTS
    RESULTS --> LEADERBOARD
```

### Evaluation Capabilities

**Supported Benchmark Categories:**
- **MCQ (Multi-Choice Questions):** MMBench, MMMU, MMStar, AI2D
- **VQA (Visual Question Answering):** TextVQA, DocVQA, ChartQA, OCRBench
- **Y/N (Yes/No Questions):** MME, HallusionBench, POPE
- **Caption:** COCO Caption
- **Video Understanding:** MMBench-Video, Video-MME, MVBench

**Supported Model Types:**
- **API Models:** GPT-4v, Gemini, Claude3, Qwen-VL-Plus/Max
- **PyTorch/HF Models:** LLaVA series, InternVL, Qwen-VL, MiniCPM, CogVLM

**Sources:** [VLMEvalKit/README.md:24-25](), [VLMEvalKit/README.md:45-98](), [VLMEvalKit/README.md:99-105]()

---

## Integration Between Systems

LLaVA-UHD v2 integrates with VLMEvalKit as one of the supported VLMs. The integration occurs at the model interface level.

### Integration Architecture

```mermaid
sequenceDiagram
    participant USER as "User"
    participant EVAL_SCRIPT as "VLMEvalKit/eval.sh"
    participant RUN as "run.py"
    participant CONFIG as "vlmeval/config.py<br/>supported_VLM"
    participant LLAVA as "LLaVA-UHD v2<br/>Model Instance"
    participant DATASET as "Dataset Loader"
    participant METRICS as "Metric Calculator"
    
    USER->>EVAL_SCRIPT: Execute evaluation
    EVAL_SCRIPT->>RUN: Launch with model name
    RUN->>CONFIG: Lookup model in registry
    CONFIG->>LLAVA: Instantiate model
    RUN->>DATASET: Load benchmark data
    DATASET-->>RUN: Return test samples
    
    loop For each sample
        RUN->>LLAVA: Call generate_inner()
        LLAVA-->>RUN: Return prediction
    end
    
    RUN->>METRICS: Calculate metrics
    METRICS-->>RUN: Return scores
    RUN-->>USER: Output results
```

### Evaluation Workflow

**Step 1: Model Training**
```bash
# Train VDIM
sh vdim-pretrain.sh

# Train Model (pre-training + fine-tuning)
sh model-train.sh
```

**Step 2: Custom Benchmark Evaluation**
```bash
# Evaluate on MME, AI2D, DocVQA, ChartQA, TextVQA, GQA, SciQA-IMG
sh eval.sh llava-uhd-144-7b
```

**Step 3: VLMEvalKit Evaluation**
```bash
# Evaluate on OCR-Bench, MMMU-val, SEED-Image, MMB, RealWorldQA, HR-Bench
sh VLMEvalKit/eval.sh
```

### Performance Results

LLaVA-UHD v2 achieves the following improvements over LLaVA-UHD v1:

| Metric | Improvement |
|--------|-------------|
| Average (14 benchmarks) | +3.7% |
| DocVQA | +9.3% |
| General Benchmarks | Superior performance on 15 popular benchmarks |

**Sources:** [README.md:97-114](), [README.md:29-33]()

---

## Key File Locations

### LLaVA-UHD v2 Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| VDIM Configuration | `vdim/configs/vdim_upsampler.yaml` | Hyperparameters for VDIM pre-training |
| VDIM Training | `vdim-pretrain.sh` | Script to pre-train Visual Detail Injection Module |
| Model Training | `model-train.sh` | Script for pre-training and fine-tuning |
| Evaluation | `eval.sh` | Script for custom benchmark evaluation |
| Model Implementation | `llava/model/` | Core model architecture |
| Projector | `llava/model/projector/` | Hierarchical Window Transformer |

### VLMEvalKit Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Main Entry | `VLMEvalKit/run.py` | Orchestrates evaluation pipeline |
| Model Registry | `VLMEvalKit/vlmeval/config.py` | `supported_VLM` dictionary |
| Model Implementations | `VLMEvalKit/vlmeval/vlm/` | VLM wrappers implementing `generate_inner()` |
| Datasets | `VLMEvalKit/vlmeval/dataset/` | Benchmark dataset loaders |
| Evaluation Logic | `VLMEvalKit/vlmeval/evaluate/` | Metric calculation |
| Evaluation Script | `VLMEvalKit/eval.sh` | Script to run VLMEvalKit evaluations |

### Configuration Files

| File | Purpose |
|------|---------|
| `install.sh` | Environment setup script |
| `vdim/configs/vdim_upsampler.yaml` | VDIM hyperparameters |
| `VLMEvalKit/vlmeval/config.py` | Model and dataset registry |
| `.env` | API keys for proprietary VLMs and judge LLMs |

**Sources:** [README.md:60-95](), [VLMEvalKit/README.md:156-162]()

---

## System Independence and Modularity

Both systems are designed to function independently:

### LLaVA-UHD v2 Standalone Use
- Can be trained and deployed without VLMEvalKit
- Provides inference capabilities through `llava/eval/` scripts
- Can be evaluated using custom benchmarks via `eval.sh`
- Model checkpoints available on HuggingFace for direct use

### VLMEvalKit Standalone Use
- Evaluates 80+ VLMs beyond LLaVA-UHD v2
- Used as a general-purpose evaluation toolkit
- Can be integrated into other repositories
- Provides standardized benchmarking for VLM research community

### Integration Benefits
- LLaVA-UHD v2 gains access to 60+ standardized benchmarks
- VLMEvalKit includes LLaVA-UHD v2 as a supported model
- Reproducible evaluation results on common benchmarks
- Shared infrastructure reduces duplication

**Sources:** [README.md:1-143](), [VLMEvalKit/README.md:173-185]()

---

## Next Steps

- For detailed LLaVA-UHD v2 architecture and training procedures, see [LLaVA-UHD v2 System](#2)
- For VLMEvalKit evaluation framework details, see [VLMEvalKit Framework](#3)
- For environment setup instructions, see [Configuration and Setup](#4)
- For documentation infrastructure, see [Documentation System](#5)

**Sources:** [README.md:1-143](), [VLMEvalKit/README.md:1-218]()

---

# Page: LLaVA-UHD v2 System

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the LLaVA-UHD v2 architecture, focusing on its high-level components and how they work together to achieve advanced high-resolution image understanding. We cover the visual processing pipeline, vision-language projection mechanism, and language generation components. For detailed information about specific components, see [Visual Detail Injection Module (VDIM)](#2.2) and [Hierarchical Window Transformer](#2.3). For training procedures, see [Training Pipeline](#2.4).

**Sources:** [README.md:1-143]()

---

## System Overview

LLaVA-UHD v2 is a Multimodal Large Language Model (MLLM) designed to process high-resolution images with any aspect ratio while maintaining both fine-grained visual details and global semantic understanding. The system achieves this through a novel architecture that constructs semantic pyramids at multiple granularities and integrates them through hierarchical attention mechanisms.

The architecture consists of four primary stages:

| Stage | Component | Function | Key Innovation |
|-------|-----------|----------|----------------|
| 1 | Visual Encoder | Extract visual features from high-resolution images | CLIP-ViT-L/14-336 |
| 2 | Visual Detail Injection Module (VDIM) | Form Inverse Semantic Pyramid (ISP) | Progressive detail injection |
| 3 | Hierarchical Window Transformer | Construct High-Resolution Semantic Pyramid | Cross-scale window attention |
| 4 | Language Model | Generate text responses | Vicuna/Qwen2 base models |

**Sources:** [README.md:44-59]()

---

## High-Level Architecture Diagram

```mermaid
graph TB
    Input["High-Resolution<br/>Image Input"]
    
    subgraph "Visual Processing Pipeline"
        CLIP["CLIP-ViT-L/14-336<br/>Visual Encoder<br/>(openai/clip-vit-large-patch14-336)"]
        VDIM["Visual Detail Injection Module<br/>VDIM<br/>(vdim_upsampler.yaml)"]
        ISP["Inverse Semantic<br/>Pyramid (ISP)"]
    end
    
    subgraph "Vision-Language Projection"
        HiWin["Hierarchical Window Transformer<br/>(mm_projector)"]
        HWA["Hierarchical Window<br/>Attention"]
        HSP["High-Resolution<br/>Semantic Pyramid"]
    end
    
    subgraph "Language Generation"
        LLM["Language Model<br/>Vicuna-7B-v1.5 or<br/>Qwen2.0-7B-instruct"]
        Output["Text Response"]
    end
    
    Input --> CLIP
    CLIP --> VDIM
    VDIM --> ISP
    ISP --> HiWin
    HiWin --> HWA
    HWA --> HSP
    HSP --> LLM
    LLM --> Output
```

**Sources:** [README.md:50-59](), [README.md:68]()

---

## Component Breakdown

### Visual Encoder: CLIP-ViT-L/14-336

The system uses a pre-trained CLIP Vision Transformer as the foundation for visual feature extraction. This encoder processes images at 336×336 resolution and outputs language-aligned semantic features.

**Model Specifications:**
- **Architecture:** Vision Transformer Large (ViT-L)
- **Patch Size:** 14×14 pixels
- **Input Resolution:** 336×336
- **Checkpoint Location:** `./pretrained_models/clip-vit-large-patch14-336`

The CLIP encoder provides high-level semantic features that are language-aligned, making them suitable as input to the vision-language projection module.

**Sources:** [README.md:68]()

---

### Visual Detail Injection Module (VDIM)

The VDIM is the first key innovation in LLaVA-UHD v2. It progressively injects low-level visual details into high-level semantic features to form an **Inverse Semantic Pyramid (ISP)**. This pyramid structure reverses the traditional semantic pyramid by placing detailed features at higher levels and abstract features at lower levels.

**Configuration and Training:**
- **Config File:** [vdim/configs/vdim_upsampler.yaml:1-end]()
- **Training Script:** `vdim-pretrain.sh`
- **Training Data:** MS-COCO Stuff 2017 segmentation dataset
- **Checkpoint:** `clip-large-vdim.ckpt`

```mermaid
graph LR
    HighLevel["High-Level<br/>Semantic Features<br/>(from CLIP)"]
    VDIM_Module["VDIM Module<br/>(vdim_upsampler.yaml)"]
    ISP1["ISP Level 1<br/>(Abstract)"]
    ISP2["ISP Level 2"]
    ISP3["ISP Level 3<br/>(Detailed)"]
    
    HighLevel --> VDIM_Module
    VDIM_Module --> ISP1
    VDIM_Module --> ISP2
    VDIM_Module --> ISP3
```

The VDIM progressively upsamples and injects low-level details, creating a multi-scale representation where each level captures different granularities of visual information. For detailed information about VDIM's internal mechanisms, see [Visual Detail Injection Module (VDIM)](#2.2).

**Sources:** [README.md:54-56](), [README.md:74-87]()

---

### Hierarchical Window Transformer

The Hierarchical Window (HiWin) transformer is the second key innovation. It serves as the vision-language projector (`mm_projector`) and uses cross-scale window attention to condense multi-level semantics from the Inverse Semantic Pyramid into a High-Resolution Semantic Pyramid.

**Key Features:**
- **Component Name:** `mm_projector` (multimodal projector)
- **Mechanism:** Hierarchical Window Attention
- **Function:** Condense ISP into High-Resolution Semantic Pyramid
- **Checkpoint:** `mm_projector.bin`

```mermaid
graph TB
    subgraph "Inverse Semantic Pyramid (Input)"
        ISP_L1["ISP Level 1<br/>(Abstract Semantics)"]
        ISP_L2["ISP Level 2<br/>(Mid-level Details)"]
        ISP_L3["ISP Level 3<br/>(Fine Details)"]
    end
    
    subgraph "Hierarchical Window Transformer"
        HWA["Hierarchical Window<br/>Attention<br/>(Cross-scale windows)"]
    end
    
    subgraph "High-Resolution Semantic Pyramid (Output)"
        HSP_L1["HSP Level 1"]
        HSP_L2["HSP Level 2"]
        HSP_L3["HSP Level 3"]
    end
    
    ISP_L1 --> HWA
    ISP_L2 --> HWA
    ISP_L3 --> HWA
    
    HWA --> HSP_L1
    HWA --> HSP_L2
    HWA --> HSP_L3
    
    HSP_L1 --> LLM["Language Model"]
    HSP_L2 --> LLM
    HSP_L3 --> LLM
```

The hierarchical window attention mechanism enables the model to attend to different spatial scales simultaneously, effectively integrating multi-granularity visual information. For detailed information about the attention mechanism and window structure, see [Hierarchical Window Transformer](#2.3).

**Sources:** [README.md:58-59](), [README.md:91]()

---

### Language Model

The language generation component uses either Vicuna or Qwen2 as the base language model. The model receives the High-Resolution Semantic Pyramid as visual tokens and generates text responses.

**Supported Base Models:**

| Model | Version | Checkpoint Location | Configuration |
|-------|---------|---------------------|---------------|
| Vicuna | 7B-v1.5 | `./pretrained_models/vicuna-7b-v1.5` | `generation_config.json` with `do_sample: true` |
| Vicuna | 13B | HuggingFace: `YipengZhang/LLaVA-UHD-v2-Vicuna-13B` | - |
| Qwen2 | 7B-instruct | HuggingFace: `YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B` | - |

**Important Configuration Note:** The `generation_config.json` file in the Vicuna checkpoint must have `do_sample` set to `true` to avoid errors during training checkpoint saving.

**Sources:** [README.md:68](), [README.md:27]()

---

## Data Flow Pipeline

The following diagram illustrates the complete data flow from input image to output text, mapping each stage to its corresponding training artifacts and configuration files.

```mermaid
flowchart TB
    Input["High-Resolution Image<br/>(any aspect ratio)"]
    
    subgraph Stage1["Stage 1: Visual Feature Extraction"]
        CLIP_Process["CLIP-ViT-L/14-336<br/>Feature Extraction"]
        CLIP_Ckpt["Checkpoint:<br/>clip-vit-large-patch14-336/"]
    end
    
    subgraph Stage2["Stage 2: Detail Injection"]
        VDIM_Process["VDIM Processing<br/>(vdim_upsampler.yaml)"]
        ISP_Out["Output: Inverse<br/>Semantic Pyramid"]
        VDIM_Ckpt["Checkpoint:<br/>clip-large-vdim.ckpt"]
    end
    
    subgraph Stage3["Stage 3: Hierarchical Projection"]
        HiWin_Process["Hierarchical Window<br/>Transformer"]
        HSP_Out["Output: High-Resolution<br/>Semantic Pyramid"]
        Proj_Ckpt["Checkpoint:<br/>mm_projector.bin"]
    end
    
    subgraph Stage4["Stage 4: Text Generation"]
        LLM_Process["Language Model<br/>(Vicuna/Qwen2)"]
        Text_Out["Text Response"]
        LLM_Ckpt["Checkpoint:<br/>vicuna-7b-v1.5/"]
    end
    
    Input --> CLIP_Process
    CLIP_Ckpt -.loads.-> CLIP_Process
    CLIP_Process --> VDIM_Process
    VDIM_Ckpt -.loads.-> VDIM_Process
    VDIM_Process --> ISP_Out
    ISP_Out --> HiWin_Process
    Proj_Ckpt -.loads.-> HiWin_Process
    HiWin_Process --> HSP_Out
    HSP_Out --> LLM_Process
    LLM_Ckpt -.loads.-> LLM_Process
    LLM_Process --> Text_Out
```

**Sources:** [README.md:50-59](), [README.md:68](), [README.md:84-95]()

---

## Training Configuration Mapping

The architecture supports two operational modes through training script parameters: LLaVA-UHD v2 (default) and LLaVA-UHD v1 (compatibility mode).

### LLaVA-UHD v2 Mode (Default)

The v2 mode implements the full architecture with VDIM and Hierarchical Window Transformer:

**Training Scripts:**
- [vdim-pretrain.sh:1-end]() - VDIM component pre-training
- [model-train.sh:1-end]() - Model pre-training and fine-tuning

**Key Parameters:**
- `--mm_projector_type`: Uses Hierarchical Window Transformer (default)
- `--feature_mode`: Uses v2 feature extraction mode (default)

### LLaVA-UHD v1 Compatibility Mode

For compatibility with the original LLaVA-UHD architecture, the system can be configured to use the spatially constrained resampler:

**Configuration Parameters:**
```bash
--mm_projector_type adapt_spatial_resampler_v1
--feature_mode uhd_v1
```

This mode uses the original v1 projector design instead of the Hierarchical Window Transformer.

**Sources:** [README.md:117-123]()

---

## Training Stage Dependencies

The architecture components are trained in a specific sequence, with each stage building on the previous one:

```mermaid
graph TD
    subgraph "Stage 1: VDIM Pre-training"
        COCO["MS-COCO Stuff 2017<br/>Segmentation Data"]
        VDIM_Train["vdim-pretrain.sh<br/>(vdim_upsampler.yaml)"]
        VDIM_Out["clip-large-vdim.ckpt"]
    end
    
    subgraph "Stage 2: Model Pre-training"
        LAION["LAION-CC-SBU 558K<br/>Caption Data"]
        Pretrain_Script["model-train.sh<br/>(pretraining mode)"]
        Proj_Out["mm_projector.bin"]
    end
    
    subgraph "Stage 3: Fine-tuning"
        SFT["LLaVA-UHD-v2-SFT-Data<br/>Instruction Data"]
        Finetune_Script["model-train.sh<br/>(fine-tuning mode)"]
        Final_Model["Final Model<br/>(e.g., llava-uhd-144-7b)"]
    end
    
    COCO --> VDIM_Train
    VDIM_Train --> VDIM_Out
    
    VDIM_Out --> Pretrain_Script
    LAION --> Pretrain_Script
    Pretrain_Script --> Proj_Out
    
    Proj_Out --> Finetune_Script
    SFT --> Finetune_Script
    Finetune_Script --> Final_Model
```

**Stage Descriptions:**

1. **VDIM Pre-training:** Trains the Visual Detail Injection Module on MS-COCO segmentation data to learn detail injection capabilities
2. **Model Pre-training:** Trains the Hierarchical Window Transformer (mm_projector) on image-caption pairs to learn vision-language alignment
3. **Fine-tuning:** Fine-tunes the complete model on instruction-following data to enable interactive capabilities

**Sources:** [README.md:74-95]()

---

## Component File Organization

The following table maps architectural components to their corresponding files and directories in the codebase:

| Component | Configuration | Scripts | Checkpoints | Data |
|-----------|---------------|---------|-------------|------|
| CLIP Encoder | - | - | `pretrained_models/clip-vit-large-patch14-336/` | - |
| VDIM | `vdim/configs/vdim_upsampler.yaml` | `vdim-pretrain.sh` | `clip-large-vdim.ckpt` | `playground/data/` (MS-COCO) |
| Hiwin Transformer | In training scripts | `model-train.sh` | `mm_projector.bin` | `playground/data/` (LAION) |
| Language Model | `generation_config.json` | `model-train.sh` | `pretrained_models/vicuna-7b-v1.5/` | `playground/data/` (SFT) |
| Full Model | - | - | `checkpoints_new/llava-uhd-144-7b/` | - |

**Sources:** [README.md:68](), [README.md:74-95]()

---

## Inference Pipeline

During inference, the trained model processes images through all stages to generate responses:

```mermaid
sequenceDiagram
    participant User
    participant Model["LLaVA-UHD v2<br/>(checkpoints_new/)"]
    participant CLIP["CLIP Encoder"]
    participant VDIM["VDIM<br/>(clip-large-vdim.ckpt)"]
    participant HiWin["Hiwin Transformer<br/>(mm_projector.bin)"]
    participant LLM["Language Model"]
    
    User->>Model: "Input: Image + Text Query"
    Model->>CLIP: "Process high-res image"
    CLIP-->>Model: "Visual features (336x336 patches)"
    
    Model->>VDIM: "Inject visual details"
    VDIM-->>Model: "Inverse Semantic Pyramid"
    
    Model->>HiWin: "Apply hierarchical attention"
    HiWin-->>Model: "High-Resolution Semantic Pyramid"
    
    Model->>LLM: "Visual tokens + text query"
    LLM-->>Model: "Generated response"
    
    Model-->>User: "Output: Text response"
```

**Sources:** [README.md:50-59]()

---

## Performance Impact of Architecture

The hierarchical architecture design directly contributes to LLaVA-UHD v2's performance improvements over the baseline LLaVA-UHD v1:

| Metric | Improvement | Key Architectural Component |
|--------|-------------|---------------------------|
| Average across 14 benchmarks | +3.7% | Combined VDIM + Hiwin Transformer |
| DocVQA (document understanding) | +9.3% | Detail preservation through ISP |
| Overall high-resolution tasks | Superior | Hierarchical semantic pyramid integration |

The significant improvement on DocVQA (+9.3%) demonstrates the effectiveness of the VDIM in preserving fine-grained textual details, while the consistent average improvement (+3.7%) shows that the Hierarchical Window Transformer successfully integrates multi-scale semantic information without losing global context.

**Sources:** [README.md:29-34](), [README.md:46-47]()

---

## Summary

LLaVA-UHD v2's architecture achieves advanced high-resolution image understanding through a novel two-stage visual processing pipeline:

1. **Visual Detail Injection Module (VDIM)** creates an Inverse Semantic Pyramid by progressively injecting low-level details into high-level features
2. **Hierarchical Window Transformer** condenses multi-level semantics through cross-scale attention, forming a High-Resolution Semantic Pyramid

This design enables the model to maintain both fine-grained visual details and global semantic understanding, resulting in significant performance improvements across diverse vision-language tasks. The architecture is modular and supports both v2 (Hierarchical Window Transformer) and v1 (Spatially Constrained Resampler) modes through training script parameters.

For detailed component implementations, see [Visual Detail Injection Module (VDIM)](#2.2) and [Hierarchical Window Transformer](#2.3). For training procedures, see [Training Pipeline](#2.4).

**Sources:** [README.md:44-59]()

---

# Page: Visual Detail Injection Module (VDIM)

# Visual Detail Injection Module (VDIM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Visual Detail Injection Module (VDIM) is a core component of LLaVA-UHD v2 responsible for progressively injecting low-level visual details into high-level language-aligned semantic features extracted by the CLIP visual encoder. VDIM constructs an **Inverse Semantic Pyramid (ISP)**, which provides multi-scale visual representations that preserve both fine-grained details and high-level semantics.

This document covers:
- VDIM's architectural design and functionality
- The inverse semantic pyramid formation process
- Pre-training methodology using MS-COCO segmentation data
- Configuration and integration with the broader LLaVA-UHD v2 system

For information about how VDIM's output is consumed, see the Hierarchical Window Transformer ([#2.3](#2.3)). For the complete training pipeline including VDIM pre-training, see Training Pipeline ([#2.4](#2.4)).

Sources: [README.md:1-143]()

---

## Conceptual Overview

VDIM addresses a fundamental challenge in multimodal large language models: **how to preserve fine-grained visual details while maintaining semantic understanding**. Traditional approaches lose low-level visual information as features pass through deep visual encoders optimized for high-level semantic understanding.

VDIM inverts this paradigm by:
1. Taking high-level semantic features from CLIP-ViT-L/14-336
2. Progressively upsampling and injecting low-level visual details
3. Forming a multi-scale representation (Inverse Semantic Pyramid)
4. Preserving both fine details and semantic coherence

This inverse pyramid structure contrasts with traditional feature pyramids that downsample from high resolution to low resolution. Instead, VDIM starts with semantically-rich features and progressively adds spatial detail.

### VDIM in the LLaVA-UHD v2 Pipeline

```mermaid
flowchart TB
    Input["High-Resolution Image<br/>(e.g., 1008×672)"]
    
    subgraph CLIP["CLIP-ViT-L/14-336 Visual Encoder"]
        Patches["Image Patches<br/>(336×336 regions)"]
        ViT["Vision Transformer<br/>24 layers"]
        HighLevel["High-Level Semantic Features<br/>(low spatial resolution)"]
    end
    
    subgraph VDIM["Visual Detail Injection Module"]
        Upsample1["Upsample Layer 1<br/>Inject Level-1 Details"]
        Upsample2["Upsample Layer 2<br/>Inject Level-2 Details"]
        Upsample3["Upsample Layer 3<br/>Inject Level-3 Details"]
        ISP["Inverse Semantic Pyramid<br/>(Multi-scale features)"]
    end
    
    subgraph HiWin["Hierarchical Window Transformer"]
        HWA["Hierarchical Window Attention<br/>Cross-scale condensation"]
    end
    
    Input --> Patches
    Patches --> ViT
    ViT --> HighLevel
    HighLevel --> Upsample1
    Upsample1 --> Upsample2
    Upsample2 --> Upsample3
    Upsample3 --> ISP
    ISP --> HWA
```

**VDIM Position in Processing Pipeline**: VDIM bridges the CLIP encoder and Hierarchical Window Transformer

Sources: [README.md:50-58]()

---

## Architecture and Design

### Component Architecture

VDIM operates as a learnable upsampling module that processes CLIP encoder outputs. The module consists of multiple upsampling stages, each responsible for injecting a different level of visual detail.

```mermaid
graph TB
    subgraph Input["Input from CLIP-ViT-L/14-336"]
        ClipFeatures["CLIP Features<br/>Shape: [B, N, D]<br/>N=num_patches, D=1024"]
    end
    
    subgraph VDIMModule["VDIM Module Architecture"]
        Config["vdim_upsampler.yaml<br/>Configuration"]
        
        Stage1["Upsampling Stage 1<br/>Detail Injection Level 1"]
        Stage2["Upsampling Stage 2<br/>Detail Injection Level 2"]
        Stage3["Upsampling Stage 3<br/>Detail Injection Level 3"]
        
        DetailExtractor1["Low-Level Feature Extractor 1"]
        DetailExtractor2["Low-Level Feature Extractor 2"]
        DetailExtractor3["Low-Level Feature Extractor 3"]
        
        Fusion1["Feature Fusion Layer 1"]
        Fusion2["Feature Fusion Layer 2"]
        Fusion3["Feature Fusion Layer 3"]
    end
    
    subgraph Output["Inverse Semantic Pyramid"]
        Level1["Pyramid Level 1<br/>(Highest semantics)"]
        Level2["Pyramid Level 2"]
        Level3["Pyramid Level 3"]
        Level4["Pyramid Level 4<br/>(Finest details)"]
    end
    
    ClipFeatures --> Stage1
    Config --> Stage1
    Config --> Stage2
    Config --> Stage3
    
    Stage1 --> DetailExtractor1
    DetailExtractor1 --> Fusion1
    Fusion1 --> Level1
    Fusion1 --> Stage2
    
    Stage2 --> DetailExtractor2
    DetailExtractor2 --> Fusion2
    Fusion2 --> Level2
    Fusion2 --> Stage3
    
    Stage3 --> DetailExtractor3
    DetailExtractor3 --> Fusion3
    Fusion3 --> Level3
    Fusion3 --> Level4
```

**VDIM Internal Architecture**: Multi-stage upsampling with progressive detail injection

### File Organization

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Pre-training Script | `vdim-pretrain.sh` | Launches VDIM pre-training |
| Configuration | `./vdim/configs/vdim_upsampler.yaml` | Hyperparameters and architecture settings |
| Checkpoint | `clip-large-vdim.ckpt` | Pre-trained VDIM weights |
| Training Data | MS-COCO stuff 2017 | Segmentation dataset for pre-training |

Sources: [README.md:74-87]()

---

## Inverse Semantic Pyramid Formation

The Inverse Semantic Pyramid (ISP) is the key output of VDIM, providing multi-scale visual representations that differ fundamentally from traditional feature pyramids.

### Traditional vs. Inverse Pyramid

```mermaid
graph TB
    subgraph Traditional["Traditional Feature Pyramid<br/>(e.g., FPN, ResNet)"]
        T1["Input Image<br/>High Resolution<br/>Low Semantics"]
        T2["Downsample Layer 1<br/>↓ Resolution"]
        T3["Downsample Layer 2<br/>↓ Resolution"]
        T4["Deep Features<br/>Low Resolution<br/>High Semantics"]
        
        T1 --> T2 --> T3 --> T4
    end
    
    subgraph Inverse["Inverse Semantic Pyramid<br/>(VDIM)"]
        I1["CLIP Features<br/>Low Resolution<br/>High Semantics"]
        I2["Upsample + Inject Details<br/>↑ Resolution<br/>↑ Details"]
        I3["Upsample + Inject Details<br/>↑ Resolution<br/>↑ Details"]
        I4["ISP Output<br/>High Resolution<br/>High Semantics + Details"]
        
        I1 --> I2 --> I3 --> I4
    end
```

**Pyramid Comparison**: Traditional pyramids lose details through downsampling; VDIM's ISP adds details through upsampling

### Multi-Scale Feature Characteristics

The Inverse Semantic Pyramid provides four levels of features with distinct characteristics:

| Pyramid Level | Spatial Resolution | Semantic Strength | Detail Richness | Primary Use Case |
|---------------|-------------------|-------------------|-----------------|------------------|
| Level 1 (Base) | Lowest | Highest | Lowest | Global understanding, object categories |
| Level 2 | Medium-Low | High | Medium-Low | Object relationships, scene structure |
| Level 3 | Medium-High | Medium | Medium-High | Fine object boundaries, text regions |
| Level 4 (Top) | Highest | Medium | Highest | OCR, dense text, fine textures |

### Detail Injection Process

```mermaid
sequenceDiagram
    participant CLIP as "CLIP Encoder"
    participant VDIM as "VDIM Module"
    participant Stage1 as "Upsampling Stage 1"
    participant Stage2 as "Upsampling Stage 2"
    participant Stage3 as "Upsampling Stage 3"
    participant ISP as "Inverse Semantic Pyramid"
    
    CLIP->>VDIM: High-level features<br/>[B, N_low, 1024]
    VDIM->>Stage1: Process base features
    
    Note over Stage1: Extract low-level details<br/>from intermediate layers
    Stage1->>Stage1: Upsample spatial dimension
    Stage1->>Stage1: Inject Level-1 details
    Stage1->>ISP: Store Level-1 features
    
    Stage1->>Stage2: Upsampled features
    Note over Stage2: Extract finer details
    Stage2->>Stage2: Upsample spatial dimension
    Stage2->>Stage2: Inject Level-2 details
    Stage2->>ISP: Store Level-2 features
    
    Stage2->>Stage3: Upsampled features
    Note over Stage3: Extract finest details
    Stage3->>Stage3: Upsample spatial dimension
    Stage3->>Stage3: Inject Level-3 details
    Stage3->>ISP: Store Level-3 and Level-4 features
    
    ISP-->>VDIM: Complete multi-scale pyramid
```

**VDIM Processing Sequence**: Progressive upsampling and detail injection

Sources: [README.md:54-56]()

---

## Pre-training Process

VDIM requires separate pre-training before being integrated into the full LLaVA-UHD v2 model. This pre-training stage learns to effectively inject visual details while maintaining semantic coherence.

### Pre-training Pipeline

```mermaid
flowchart TB
    subgraph Data["Training Data"]
        COCO["MS-COCO stuff 2017<br/>Segmentation Dataset"]
        Images["164K Images"]
        Masks["Semantic Segmentation Masks<br/>171 Categories"]
    end
    
    subgraph Training["VDIM Pre-training"]
        Config["vdim_upsampler.yaml<br/>Hyperparameters"]
        Script["vdim-pretrain.sh<br/>Training Script"]
        
        Encoder["CLIP-ViT-L/14-336<br/>(Frozen)"]
        VDIMTrain["VDIM Module<br/>(Trainable)"]
        
        Loss["Training Objectives:<br/>- Reconstruction Loss<br/>- Detail Preservation Loss<br/>- Semantic Consistency Loss"]
    end
    
    subgraph Output["Training Output"]
        Checkpoint["clip-large-vdim.ckpt<br/>Pre-trained Weights"]
    end
    
    COCO --> Images
    COCO --> Masks
    
    Images --> Encoder
    Config --> Script
    Script --> VDIMTrain
    
    Encoder --> VDIMTrain
    Masks --> Loss
    VDIMTrain --> Loss
    
    Loss --> Checkpoint
```

**VDIM Pre-training Pipeline**: Standalone training phase using MS-COCO segmentation data

### Training Script Usage

The pre-training process is initiated via the `vdim-pretrain.sh` script:

```bash
sh vdim-pretrain.sh
```

Configuration parameters are specified in `./vdim/configs/vdim_upsampler.yaml`, which controls:
- Number of upsampling stages
- Feature dimensions at each pyramid level
- Learning rate and optimization parameters
- Loss function weights
- Batch size and training epochs

### Pre-trained Model

A pre-trained VDIM checkpoint is available and can be used directly:

| Resource | Location | Size | Purpose |
|----------|----------|------|---------|
| Pre-trained VDIM | [HuggingFace: clip-large-vdim.ckpt](https://huggingface.co/YipengZhang/LLaVA-UHD-v2/clip-large-vdim.ckpt) | - | Skip Stage 1 training |
| Config File | `./vdim/configs/vdim_upsampler.yaml` | - | Define architecture |
| Training Script | `vdim-pretrain.sh` | - | Run pre-training |

Sources: [README.md:74-87]()

---

## Configuration

VDIM behavior is controlled through the configuration file located at `./vdim/configs/vdim_upsampler.yaml`. This file defines the module's architecture, training hyperparameters, and detail injection strategy.

### Configuration Structure

```mermaid
graph TB
    subgraph ConfigFile["vdim_upsampler.yaml"]
        Architecture["Architecture Parameters"]
        Training["Training Parameters"]
        DataConfig["Data Configuration"]
        Loss["Loss Function Settings"]
    end
    
    subgraph Architecture
        NumStages["num_upsampling_stages<br/>Number of detail injection levels"]
        Features["feature_dimensions<br/>Channel sizes per level"]
        Activation["activation_functions<br/>Non-linearities"]
    end
    
    subgraph Training
        LR["learning_rate<br/>Optimization step size"]
        BatchSize["batch_size<br/>Samples per iteration"]
        Epochs["num_epochs<br/>Training duration"]
        Optimizer["optimizer_type<br/>Adam, SGD, etc."]
    end
    
    subgraph DataConfig
        Dataset["dataset_path<br/>MS-COCO location"]
        Augmentation["augmentation_config<br/>Data preprocessing"]
        Split["train_val_split<br/>Dataset partitioning"]
    end
    
    subgraph Loss
        ReconWeight["reconstruction_weight<br/>Pixel-level loss"]
        DetailWeight["detail_weight<br/>Fine-grained feature loss"]
        SemanticWeight["semantic_weight<br/>High-level consistency"]
    end
    
    ConfigFile --> Architecture
    ConfigFile --> Training
    ConfigFile --> DataConfig
    ConfigFile --> Loss
```

**VDIM Configuration Hierarchy**: Key parameters in vdim_upsampler.yaml

### Integration Configuration

When integrating VDIM into the full LLaVA-UHD v2 pipeline, the following parameters must be specified in the main training scripts ([model-train.sh](), see [#2.4](#2.4)):

- Path to pre-trained VDIM checkpoint: `clip-large-vdim.ckpt`
- CLIP encoder checkpoint: CLIP-ViT-L/14-336
- Feature mode: `uhd_v2` (distinguishes from LLaVA-UHD v1)
- Whether to freeze VDIM during fine-tuning

Sources: [README.md:84-86]()

---

## Integration with LLaVA-UHD v2

VDIM serves as the foundation for LLaVA-UHD v2's advanced visual perception capabilities. After pre-training, VDIM is integrated into the complete model architecture and participates in subsequent training stages.

### Three-Stage Training Integration

```mermaid
flowchart LR
    subgraph Stage1["Stage 1:<br/>VDIM Pre-training"]
        S1Data["MS-COCO<br/>Segmentation"]
        S1Script["vdim-pretrain.sh"]
        S1Output["clip-large-vdim.ckpt"]
        
        S1Data --> S1Script --> S1Output
    end
    
    subgraph Stage2["Stage 2:<br/>Projector Pre-training"]
        S2Data["LAION-CC-SBU<br/>558K captions"]
        S2VDIM["VDIM<br/>(Frozen)"]
        S2Proj["Hierarchical Window<br/>Transformer<br/>(Trainable)"]
        S2Output["mm_projector.bin"]
        
        S1Output --> S2VDIM
        S2Data --> S2Proj
        S2VDIM --> S2Proj
        S2Proj --> S2Output
    end
    
    subgraph Stage3["Stage 3:<br/>Fine-tuning"]
        S3Data["LLaVA-UHD-v2-SFT<br/>Instruction Data"]
        S3VDIM["VDIM<br/>(Frozen/Trainable)"]
        S3Model["Full Model<br/>(End-to-End)"]
        S3Output["Final Model<br/>llava-uhd-144-7b"]
        
        S1Output --> S3VDIM
        S2Output --> S3Model
        S3Data --> S3Model
        S3VDIM --> S3Model
        S3Model --> S3Output
    end
    
    Stage1 --> Stage2 --> Stage3
```

**VDIM Through Training Stages**: VDIM's role across the three-stage training pipeline

### Data Flow at Inference

During inference, VDIM processes visual inputs as follows:

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Preprocess as "Image Preprocessor"
    participant CLIP as "CLIP-ViT-L/14-336"
    participant VDIM as "VDIM Module"
    participant HiWin as "Hierarchical Window<br/>Transformer"
    participant LLM as "Language Model"
    
    User->>Preprocess: High-res image<br/>(e.g., 1008×672)
    Preprocess->>Preprocess: Divide into 336×336 patches
    Preprocess->>CLIP: Multiple image patches
    
    CLIP->>CLIP: Extract features<br/>per patch
    CLIP->>VDIM: High-level semantic<br/>features [B, N, 1024]
    
    VDIM->>VDIM: Load checkpoint<br/>clip-large-vdim.ckpt
    VDIM->>VDIM: Progressive upsampling<br/>Stage 1 → Stage 2 → Stage 3
    VDIM->>VDIM: Inject visual details<br/>at each stage
    
    VDIM->>HiWin: Inverse Semantic Pyramid<br/>[Level1, Level2, Level3, Level4]
    
    Note over HiWin: Cross-scale attention<br/>condenses multi-level semantics
    
    HiWin->>LLM: Condensed visual tokens
    LLM->>User: Generated text response
```

**Inference Data Flow**: VDIM processing during model inference

### Performance Impact

VDIM's contribution to LLaVA-UHD v2's performance improvements:

| Benchmark Category | Improvement | VDIM Contribution |
|-------------------|-------------|-------------------|
| **Document Understanding** | +9.3% (DocVQA) | Fine text detail preservation |
| **Chart/Diagram Analysis** | +5-8% | Structural detail injection |
| **OCR Tasks** | +7% average | High-resolution text region features |
| **General VQA** | +3.7% average | Balanced semantic + detail representation |

The Inverse Semantic Pyramid enables the Hierarchical Window Transformer (see [#2.3](#2.3)) to effectively condense multi-scale information, which is crucial for the model's strong performance on tasks requiring fine-grained visual understanding.

Sources: [README.md:29-48]()

---

## Summary

The Visual Detail Injection Module (VDIM) is a foundational component of LLaVA-UHD v2 that:

1. **Inverts the traditional feature pyramid paradigm** by progressively adding visual details to semantic features
2. **Generates the Inverse Semantic Pyramid (ISP)** with four levels of multi-scale representations
3. **Pre-trains independently** on MS-COCO segmentation data before model integration
4. **Bridges semantic and spatial understanding** enabling superior performance on detail-intensive tasks

VDIM is configured through `./vdim/configs/vdim_upsampler.yaml`, pre-trained via `vdim-pretrain.sh`, and produces the checkpoint `clip-large-vdim.ckpt`. This checkpoint is then integrated into the full LLaVA-UHD v2 pipeline, working in conjunction with the Hierarchical Window Transformer to achieve state-of-the-art multimodal understanding.

For implementation of the downstream processing of VDIM's output, see Hierarchical Window Transformer ([#2.3](#2.3)). For complete training procedures including VDIM, see Training Pipeline ([#2.4](#2.4)).

Sources: [README.md:1-143]()

---

# Page: Hierarchical Window Transformer

# Hierarchical Window Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **Hierarchical Window (Hiwin) Transformer**, a core component of LLaVA-UHD v2 that serves as the vision-language projector. The Hiwin Transformer takes the Inverse Semantic Pyramid (ISP) produced by the Visual Detail Injection Module and constructs a high-resolution semantic pyramid suitable for language model processing. It achieves this through a novel hierarchical window attention mechanism that condenses multi-level visual semantics across scales.

For information about the input to this component (the ISP), see [Visual Detail Injection Module](#2.2). For the overall architecture context, see [Architecture Overview](#2.1). For training procedures specific to the projector, see [Training Pipeline](#2.4).

**Sources:** [README.md:44-58]()

---

## Conceptual Overview

The Hierarchical Window Transformer addresses a fundamental challenge in multimodal learning: how to effectively integrate multi-scale visual features from high-resolution images into a compact representation suitable for large language models. Unlike traditional vision-language projectors that operate on single-scale features, the Hiwin Transformer processes the multi-level Inverse Semantic Pyramid to create a **high-resolution semantic pyramid** that preserves both fine-grained details and global context.

### Role in the Pipeline

```mermaid
graph LR
    VDIM["Visual Detail<br/>Injection Module"]
    ISP["Inverse Semantic<br/>Pyramid (ISP)"]
    HIWIN["Hierarchical Window<br/>Transformer"]
    HWA["Hierarchical Window<br/>Attention Mechanism"]
    HSP["High-Resolution<br/>Semantic Pyramid"]
    LLM["Language Model<br/>(Vicuna/Qwen2)"]
    
    VDIM --> ISP
    ISP --> HIWIN
    HIWIN --> HWA
    HWA --> HSP
    HSP --> LLM
    
    style HIWIN stroke-width:3px
```

**Diagram: Hiwin Transformer Position in Processing Pipeline**

The Hiwin Transformer operates between the visual encoder (with VDIM) and the language model, performing the critical translation from visual feature hierarchies to language-aligned semantic representations.

**Sources:** [README.md:44-58]()

---

## Hierarchical Window Attention Mechanism

The core innovation of the Hiwin Transformer is its **hierarchical window attention (HWA)** mechanism, which uses cross-scale windows to aggregate information from multiple pyramid levels simultaneously.

### Cross-Scale Window Design

```mermaid
graph TB
    subgraph ISP["Inverse Semantic Pyramid (Input)"]
        L1["Level 1: High-level<br/>Language-aligned<br/>Features"]
        L2["Level 2: Mid-level<br/>Features with<br/>Injected Details"]
        L3["Level 3: Low-level<br/>Fine-grained<br/>Features"]
    end
    
    subgraph HWA["Hierarchical Window Attention"]
        W1["Window Set 1<br/>Cross-scale Query"]
        W2["Window Set 2<br/>Multi-level KV"]
        ATTN["Cross-scale<br/>Attention<br/>Computation"]
    end
    
    subgraph HSP["High-Resolution Semantic Pyramid (Output)"]
        O1["Condensed<br/>Multi-level<br/>Semantics"]
        O2["Language-aligned<br/>Visual Tokens"]
    end
    
    L1 --> W1
    L2 --> W1
    L3 --> W1
    
    W1 --> ATTN
    W2 --> ATTN
    
    ATTN --> O1
    O1 --> O2
```

**Diagram: Hierarchical Window Attention Architecture**

The hierarchical window attention mechanism operates by:

1. **Window Partitioning**: Dividing features at each pyramid level into spatial windows
2. **Cross-scale Querying**: Using windows at one scale to query information from windows at other scales
3. **Multi-level Key-Value Extraction**: Extracting keys and values from all pyramid levels
4. **Attention Aggregation**: Computing attention weights across scales to condense semantics

This design allows the transformer to capture relationships between:
- **Intra-level patterns**: Spatial relationships within the same feature level
- **Inter-level correspondences**: Semantic connections across different scales
- **Global-local interactions**: Both broad context and fine details simultaneously

**Sources:** [README.md:58]()

---

## High-Resolution Semantic Pyramid Construction

The output of the Hiwin Transformer is a **high-resolution semantic pyramid** that differs fundamentally from the input ISP:

| Aspect | Inverse Semantic Pyramid (Input) | High-Resolution Semantic Pyramid (Output) |
|--------|----------------------------------|-------------------------------------------|
| **Construction** | Bottom-up detail injection | Top-down semantic condensation |
| **Purpose** | Preserve multi-scale visual details | Create language-aligned representations |
| **Feature Type** | Raw visual features with varying detail levels | Condensed multi-level semantics |
| **Granularity** | Multiple independent scales | Integrated cross-scale representations |
| **Downstream Use** | Input to projector | Input to language model |

### Semantic Pyramid Properties

The high-resolution semantic pyramid produced by the Hiwin Transformer has several key properties:

1. **Language Alignment**: Features are projected into the language model's embedding space
2. **Multi-granularity**: Preserves information at different visual scales
3. **Compactness**: Condensed representation suitable for efficient LLM processing
4. **Contextual Richness**: Integrates both local details and global context through cross-scale attention

**Sources:** [README.md:44-48]()

---

## Pipeline Integration and Data Flow

### Complete Processing Flow

```mermaid
flowchart TB
    subgraph Input["Input Stage"]
        IMG["High-Resolution<br/>Image"]
        CLIP["CLIP-ViT-L/14-336<br/>Visual Encoder"]
    end
    
    subgraph VDIM_Stage["VDIM Processing"]
        VDIM["Visual Detail<br/>Injection Module"]
        ISP_OUT["Inverse Semantic<br/>Pyramid<br/>(Multi-level Features)"]
    end
    
    subgraph Hiwin_Stage["Hiwin Transformer Processing"]
        HIWIN_INPUT["ISP Input<br/>Receiver"]
        HWA_COMP["Hierarchical Window<br/>Attention<br/>Computation"]
        PYRAMID_BUILD["Semantic Pyramid<br/>Constructor"]
        HSP_OUT["High-Resolution<br/>Semantic Pyramid"]
    end
    
    subgraph LLM_Stage["Language Model"]
        TOKEN_EMB["Token Embeddings"]
        LLM_PROC["Language Model<br/>Processing"]
        OUTPUT["Text Response"]
    end
    
    IMG --> CLIP
    CLIP --> VDIM
    VDIM --> ISP_OUT
    
    ISP_OUT --> HIWIN_INPUT
    HIWIN_INPUT --> HWA_COMP
    HWA_COMP --> PYRAMID_BUILD
    PYRAMID_BUILD --> HSP_OUT
    
    HSP_OUT --> TOKEN_EMB
    TOKEN_EMB --> LLM_PROC
    LLM_PROC --> OUTPUT
    
    style Hiwin_Stage stroke-width:3px
```

**Diagram: Complete Data Flow Through Hiwin Transformer**

**Sources:** [README.md:50-58]()

---

## Configuration and Training Parameters

### Projector Type Configuration

The Hiwin Transformer is configured through the `mm_projector_type` parameter in the training scripts. Different projector types enable different model versions:

| Configuration | Projector Type | Feature Mode | Model Version |
|---------------|---------------|--------------|---------------|
| LLaVA-UHD v2 (Default) | `adapt_spatial_resampler_v2` (inferred) | `uhd_v2` (inferred) | Latest Hiwin-based model |
| LLaVA-UHD v1 | `adapt_spatial_resampler_v1` | `uhd_v1` | Original spatially constrained resampler |

To switch to v1 mode without the Hiwin Transformer, the following parameters are used:

```bash
--mm_projector_type adapt_spatial_resampler_v1
--feature_mode uhd_v1
```

**Sources:** [README.md:118-123]()

### Training Integration

```mermaid
graph TB
    subgraph Training_Stages["Training Pipeline"]
        VDIM_TRAIN["Stage 1:<br/>VDIM Pre-training<br/>(vdim-pretrain.sh)"]
        PROJ_TRAIN["Stage 2:<br/>Projector Pre-training<br/>(model-train.sh)"]
        FINETUNE["Stage 3:<br/>End-to-end Fine-tuning<br/>(model-train.sh)"]
    end
    
    subgraph Checkpoints["Model Checkpoints"]
        VDIM_CKPT["clip-large-vdim.ckpt"]
        PROJ_CKPT["mm_projector.bin"]
        FINAL_MODEL["Final Model<br/>(e.g., llava-uhd-144-7b)"]
    end
    
    subgraph Scripts["Training Scripts"]
        VDIM_SCRIPT["vdim-pretrain.sh"]
        MODEL_SCRIPT["model-train.sh"]
        CONFIG["Training Configuration<br/>(--mm_projector_type)"]
    end
    
    VDIM_TRAIN --> VDIM_CKPT
    VDIM_CKPT --> PROJ_TRAIN
    PROJ_TRAIN --> PROJ_CKPT
    PROJ_CKPT --> FINETUNE
    FINETUNE --> FINAL_MODEL
    
    VDIM_SCRIPT --> VDIM_TRAIN
    MODEL_SCRIPT --> PROJ_TRAIN
    MODEL_SCRIPT --> FINETUNE
    CONFIG --> MODEL_SCRIPT
    
    style PROJ_TRAIN stroke-width:3px
```

**Diagram: Training Pipeline with Hiwin Transformer**

The Hiwin Transformer (multimodal projector) is trained in two stages:

1. **Stage 2 - Projector Pre-training**: The projector is trained on 558K image-caption pairs from LAION-CC-SBU dataset while the VDIM and language model are frozen
2. **Stage 3 - End-to-end Fine-tuning**: The entire model including the Hiwin Transformer is fine-tuned on instruction-following data

The pre-trained projector checkpoint `mm_projector.bin` is available for direct use, bypassing Stage 2 if desired.

**Sources:** [README.md:82-95]()

---

## Model Checkpoints and Assets

### Available Checkpoints

The following pre-trained components are available:

| Component | Checkpoint | HuggingFace Path | Usage |
|-----------|-----------|------------------|-------|
| VDIM Module | `clip-large-vdim.ckpt` | YipengZhang/LLaVA-UHD-v2 | Input to Hiwin Transformer |
| Hiwin Projector | `mm_projector.bin` | YipengZhang/LLaVA-UHD-v2 | Skip Stage 2 training |
| Full Model (Qwen2-7B) | Complete checkpoint | YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B | Direct inference |
| Full Model (Vicuna-13B) | Complete checkpoint | YipengZhang/LLaVA-UHD-v2-Vicuna-13B | Direct inference |

**Sources:** [README.md:27-38](), [README.md:84-91]()

---

## Performance Impact

The introduction of the Hierarchical Window Transformer in LLaVA-UHD v2 delivers significant performance improvements over the baseline (LLaVA-UHD v1):

### Benchmark Results

| Metric | Improvement |
|--------|------------|
| **Average across 14 benchmarks** | +3.7% |
| **DocVQA** | +9.3% |
| **General multi-modal understanding** | Superior performance on 15 popular benchmarks |

The particularly strong improvement on DocVQA (+9.3%) demonstrates the Hiwin Transformer's effectiveness at handling high-resolution documents where both fine-grained text recognition and global document structure understanding are critical.

**Sources:** [README.md:29-47]()

---

## Code References and Training Scripts

### Training Script Structure

```mermaid
graph LR
    subgraph User_Commands["User Commands"]
        VDIM_CMD["sh vdim-pretrain.sh"]
        TRAIN_CMD["sh model-train.sh"]
        EVAL_CMD["sh eval.sh"]
    end
    
    subgraph Script_Files["Script Files"]
        VDIM_SH["vdim-pretrain.sh"]
        TRAIN_SH["model-train.sh"]
        EVAL_SH["eval.sh"]
    end
    
    subgraph Config_Files["Configuration"]
        VDIM_YAML["vdim/configs/<br/>vdim_upsampler.yaml"]
        TRAIN_PARAMS["--mm_projector_type<br/>--feature_mode<br/>(in train.sh comments)"]
    end
    
    subgraph Checkpoints_Dir["./checkpoints_new/"]
        MODEL_DIR["llava-uhd-144-7b/"]
    end
    
    VDIM_CMD --> VDIM_SH
    TRAIN_CMD --> TRAIN_SH
    EVAL_CMD --> EVAL_SH
    
    VDIM_SH --> VDIM_YAML
    TRAIN_SH --> TRAIN_PARAMS
    
    TRAIN_SH --> MODEL_DIR
    EVAL_SH --> MODEL_DIR
```

**Diagram: Script and Configuration Structure**

### Key File Paths

- **VDIM Pre-training Script**: [vdim-pretrain.sh]()
- **Model Training Script**: [model-train.sh]()
- **VDIM Configuration**: [vdim/configs/vdim_upsampler.yaml]()
- **Evaluation Script**: [eval.sh]()
- **Checkpoint Directory**: `./checkpoints_new/`
- **Pre-trained Models**: `./pretrained_models/`

**Sources:** [README.md:83-95](), [README.md:98-114]()

---

## Relationship to LLaVA-UHD v1

The Hierarchical Window Transformer represents a significant architectural departure from LLaVA-UHD v1's **spatially constrained resampler**:

### Architectural Comparison

| Aspect | LLaVA-UHD v1 | LLaVA-UHD v2 (Hiwin) |
|--------|--------------|----------------------|
| **Projector Design** | Spatially constrained resampler | Hierarchical Window Transformer |
| **Feature Processing** | Single-scale compression | Multi-scale cross-attention |
| **Pyramid Type** | Not explicitly constructed | High-resolution semantic pyramid |
| **Attention Mechanism** | Spatial constraints | Hierarchical window attention |
| **Configuration Flag** | `adapt_spatial_resampler_v1` | Default (v2 mode) |
| **Feature Mode** | `uhd_v1` | Default (v2 mode) |

To use v1 architecture instead of the Hiwin Transformer, configure the training script with:
```bash
--mm_projector_type adapt_spatial_resampler_v1
--feature_mode uhd_v1
```

**Sources:** [README.md:36-39](), [README.md:117-123]()

---

## Summary

The **Hierarchical Window Transformer** is the vision-language projector in LLaVA-UHD v2 that:

1. **Receives** the Inverse Semantic Pyramid from VDIM containing multi-level visual features
2. **Applies** hierarchical window attention to aggregate cross-scale information
3. **Constructs** a high-resolution semantic pyramid with condensed multi-level semantics
4. **Outputs** language-aligned visual representations to the language model
5. **Achieves** +3.7% average improvement across 14 benchmarks compared to v1

The component is configured via `--mm_projector_type` parameter, trained in two stages (pre-training and fine-tuning), and is available as a standalone checkpoint (`mm_projector.bin`) for efficient training workflows.

**Sources:** [README.md:44-58](), [README.md:29-33]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the three-stage training pipeline for LLaVA-UHD v2, including dataset requirements, training scripts, hyperparameter configurations, and checkpoint outputs for each stage. The pipeline consists of: (1) Visual Detail Injection Module (VDIM) pre-training, (2) multimodal projector pre-training, and (3) full model fine-tuning.

For information about the VDIM architecture, see [Visual Detail Injection Module (VDIM)](#2.2). For details about the Hierarchical Window Transformer, see [Hierarchical Window Transformer](#2.3). For evaluation procedures after training, see [Evaluation and Benchmarks](#2.5).

## Training Pipeline Overview

LLaVA-UHD v2 employs a progressive three-stage training strategy where each stage produces a checkpoint that serves as input to the next stage. This modular approach allows researchers to skip earlier stages by using provided pre-trained checkpoints.

### Three-Stage Training Flow

```mermaid
flowchart TB
    subgraph "Stage 1: VDIM Pre-training"
        A1["MS-COCO Stuff 2017<br/>Segmentation Data"]
        A2["vdim-pretrain.sh"]
        A3["vdim/configs/vdim_upsampler.yaml"]
        A4["clip-large-vdim.ckpt"]
        
        A1 --> A2
        A3 --> A2
        A2 --> A4
    end
    
    subgraph "Stage 2: Model Pre-training"
        B1["LAION-CC-SBU 558K<br/>BLIP Captions"]
        B2["model-train.sh<br/>(pretraining mode)"]
        B3["Vicuna-7B-v1.5 or<br/>Qwen2.0-7B"]
        B4["CLIP-ViT-L/14-336"]
        B5["mm_projector.bin"]
        
        A4 --> B2
        B1 --> B2
        B3 --> B2
        B4 --> B2
        B2 --> B5
    end
    
    subgraph "Stage 3: Fine-tuning"
        C1["llava-uhd-v2-sft-data.json<br/>LLaVA-UHD-v2-SFT-Data"]
        C2["model-train.sh<br/>(fine-tuning mode)"]
        C3["llava-uhd-144-7b<br/>Final Model"]
        
        B5 --> C2
        B3 --> C2
        C1 --> C2
        C2 --> C3
    end
```

**Sources:** [README.md:82-95]()

### Training Stage Summary

| Stage | Script | Input Data | Input Checkpoints | Output Checkpoint | Training Duration |
|-------|--------|-----------|------------------|------------------|-------------------|
| 1. VDIM Pre-training | `vdim-pretrain.sh` | MS-COCO Stuff 2017 | CLIP-ViT-L/14-336 | `clip-large-vdim.ckpt` | Varies |
| 2. Model Pre-training | `model-train.sh` | LAION-CC-SBU 558K | VDIM checkpoint, Base LLM | `mm_projector.bin` | ~1 epoch |
| 3. Fine-tuning | `model-train.sh` | LLaVA-UHD-v2-SFT | Projector checkpoint, Base LLM | Full model | ~1 epoch |

**Sources:** [README.md:73-95]()

## Stage 1: VDIM Pre-training

The Visual Detail Injection Module (VDIM) is pre-trained separately to learn progressive injection of low-level visual details into high-level semantic features. This stage trains only the VDIM component while keeping the CLIP encoder frozen.

### Dataset Requirements

**MS-COCO Stuff 2017** segmentation dataset is required for VDIM pre-training:

| Dataset Component | Source | Purpose |
|------------------|--------|---------|
| MS-COCO Stuff 2017 | [cocostuff GitHub](https://github.com/nightrome/cocostuff) | Provides pixel-level segmentation masks for learning multi-scale visual detail injection |

The dataset should be placed in a location accessible to the training script. The exact path is configured in the VDIM configuration file.

**Sources:** [README.md:74-75]()

### Configuration and Hyperparameters

VDIM training hyperparameters are defined in the configuration file at [vdim/configs/vdim_upsampler.yaml](). This YAML file controls:

- Network architecture parameters (number of layers, hidden dimensions)
- Training parameters (learning rate, batch size, number of epochs)
- Data augmentation settings
- Loss function weights
- Checkpoint saving frequency

**Sources:** [README.md:84]()

### Training Script

Execute VDIM pre-training using:

```bash
sh vdim-pretrain.sh
```

This script:
1. Loads the CLIP-ViT-L/14-336 encoder from `./pretrained_models/`
2. Initializes the VDIM module according to `vdim_upsampler.yaml`
3. Trains on MS-COCO Stuff 2017 segmentation data
4. Saves checkpoints periodically

**Sources:** [README.md:83-87]()

### Output Checkpoint

The trained VDIM checkpoint is saved as `clip-large-vdim.ckpt`. This checkpoint contains the learned parameters for progressive detail injection and is required for Stage 2.

**Pre-trained Checkpoint:** Researchers can skip this stage by downloading the pre-trained VDIM checkpoint from [HuggingFace](https://huggingface.co/YipengZhang/LLaVA-UHD-v2/clip-large-vdim.ckpt).

**Sources:** [README.md:84]()

## Stage 2: Model Pre-training

This stage trains the multimodal projector (Hierarchical Window Transformer) to align visual features from the inverse semantic pyramid with the language model's input space. The VDIM and base language model remain frozen during this stage.

### Dataset Requirements

**LAION-CC-SBU 558K Subset** with BLIP captions:

| Dataset Component | Source | Size | Purpose |
|------------------|--------|------|---------|
| LAION-CC-SBU subset | [HuggingFace LLaVA-Pretrain](https://huggingface.co/datasets/liuhaotian/LLaVA-Pretrain) | 558K image-caption pairs | Vision-language alignment pre-training |

The dataset should be organized in `./playground/data/` following the LLaVA data organization structure.

**Sources:** [README.md:76-77]()

### Training Script Configuration

```mermaid
graph TB
    subgraph "model-train.sh Configuration"
        A["Script Entry Point<br/>model-train.sh"]
        B["Pretraining Mode<br/>(see comments in script)"]
        C["Fine-tuning Mode<br/>(see comments in script)"]
        
        A --> B
        A --> C
    end
    
    subgraph "Input Dependencies"
        D1["clip-large-vdim.ckpt"]
        D2["Vicuna-7B-v1.5 or<br/>Qwen2.0-7B"]
        D3["CLIP-ViT-L/14-336"]
        D4["LAION-CC-SBU 558K"]
    end
    
    subgraph "Training Arguments"
        E1["--mm_projector_type"]
        E2["--feature_mode"]
        E3["--vision_tower"]
        E4["--model_name_or_path"]
        E5["--data_path"]
    end
    
    B --> E1
    B --> E2
    B --> E3
    B --> E4
    B --> E5
    
    D1 --> B
    D2 --> B
    D3 --> B
    D4 --> B
    
    B --> F["mm_projector.bin"]
```

**Sources:** [README.md:88-95]()

### Key Training Parameters

The pre-training mode uses specific hyperparameters to train the Hierarchical Window Transformer:

- `--mm_projector_type`: Specifies the projector architecture (for LLaVA-UHD v2)
- `--feature_mode`: Controls feature extraction mode (should not be `uhd_v1` for v2)
- `--vision_tower`: Path to CLIP encoder with VDIM checkpoint
- `--model_name_or_path`: Path to base language model (Vicuna or Qwen2)

**Sources:** [README.md:118-123]()

### Training Execution

Execute model pre-training using:

```bash
sh model-train.sh
```

Ensure the script is configured for pre-training mode (not fine-tuning mode) by checking the comments in the file. The script will:
1. Load the VDIM-enhanced CLIP encoder
2. Initialize the Hierarchical Window Transformer
3. Freeze all parameters except the projector
4. Train on caption data for vision-language alignment
5. Save the trained projector checkpoint

**Sources:** [README.md:88-95]()

### Output Checkpoint

The trained multimodal projector is saved as `mm_projector.bin`. This checkpoint contains only the Hierarchical Window Transformer parameters and is required for Stage 3.

**Pre-trained Checkpoint:** Researchers can skip this stage by downloading the pre-trained projector from [HuggingFace](https://huggingface.co/YipengZhang/LLaVA-UHD-v2/mm_projector.bin).

**Sources:** [README.md:91]()

## Stage 3: Fine-tuning

The final stage performs instruction-tuning on the complete model, training both the multimodal projector and the language model while keeping the visual encoder (CLIP + VDIM) frozen. This stage adapts the model to follow multi-modal instructions.

### Dataset Requirements

**LLaVA-UHD-v2-SFT-Data** instruction-tuning dataset:

| Dataset Component | Source | Format | Purpose |
|------------------|--------|--------|---------|
| Images | [HuggingFace LLaVA-UHD-v2-SFT-Data](https://huggingface.co/datasets/YipengZhang/LLaVA-UHD-v2-SFT-Data) | Various formats | Visual inputs for instruction tasks |
| Annotations | `llava-uhd-v2-sft-data.json` | JSON | Instruction-response pairs |

Both components should be placed in `./playground/data/`. The JSON file contains structured instruction-tuning data with image paths, instructions, and target responses.

**Sources:** [README.md:78-80]()

### Training Script Configuration

The same `model-train.sh` script is used, but configured for fine-tuning mode (see comments in the script). The fine-tuning configuration differs from pre-training in:

- Unfreezes the language model parameters
- Uses the instruction-tuning dataset instead of caption data
- Loads the pre-trained projector checkpoint
- Applies a different learning rate schedule (typically lower)

**Sources:** [README.md:88-95]()

### Training Execution

Execute fine-tuning using:

```bash
sh model-train.sh
```

Ensure the script is configured for fine-tuning mode by checking the comments. The script will:
1. Load the base language model (Vicuna or Qwen2)
2. Load the pre-trained multimodal projector (`mm_projector.bin`)
3. Load the VDIM-enhanced CLIP encoder (frozen)
4. Train on instruction-tuning data
5. Save the complete model checkpoint

For end-to-end training (all three stages), the script can be executed once if properly configured.

**Sources:** [README.md:88-95]()

### Output Model

The final model checkpoint is saved in `./checkpoints_new/` with a directory name like `llava-uhd-144-7b`. This checkpoint contains:

- The complete language model (Vicuna or Qwen2) with fine-tuned parameters
- The trained Hierarchical Window Transformer (multimodal projector)
- The VDIM-enhanced CLIP encoder (frozen, included for inference)

**Pre-trained Models:** Complete fine-tuned models are available on HuggingFace:
- [LLaVA-UHD-v2-Qwen2.0-7B](https://huggingface.co/YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B)
- [LLaVA-UHD-v2-Vicuna-13B](https://huggingface.co/YipengZhang/LLaVA-UHD-v2-Vicuna-13B)

**Sources:** [README.md:27-34]()

## Training Dependencies

### Required Pre-trained Models

Before starting the training pipeline, download the following base models:

| Model | Source | Destination | Purpose | Special Configuration |
|-------|--------|-------------|---------|----------------------|
| CLIP-ViT-L/14-336 | [HuggingFace](https://huggingface.co/openai/clip-vit-large-patch14-336) | `./pretrained_models/` | Visual encoder | None |
| Vicuna-7B-v1.5 | [HuggingFace](https://huggingface.co/lmsys/vicuna-7b-v1.5) | `./pretrained_models/` | Language model | Set `do_sample: true` in `generation_config.json` |
| Qwen2.0-7B (alternative) | HuggingFace | `./pretrained_models/` | Language model | None |

**Important Configuration Note:** For Vicuna-7B-v1.5, modify `generation_config.json` in the checkpoint directory:

```json
{
  "do_sample": true,
  ...
}
```

This prevents errors when saving training checkpoints. The default value may be `false`, which causes compatibility issues with the training script.

**Sources:** [README.md:68]()

### Environment Setup

The training pipeline requires a specific Python environment. See [Environment Setup](#4.1) for detailed instructions. Key requirements:

- Python 3.10
- PyTorch with CUDA support
- Transformers library
- Custom dependencies specified in installation script

Execute environment setup:

```bash
conda create -n llava-uhd python=3.10
conda activate llava-uhd
sh install.sh
```

**Sources:** [README.md:62-66]()

### Data Organization

All datasets should follow the LLaVA data organization structure. The expected directory layout:

```
./playground/data/
├── coco/                          # MS-COCO Stuff 2017 (Stage 1)
├── blip_laion_cc_sbu_558k/       # LAION-CC-SBU subset (Stage 2)
│   ├── images/
│   └── annotations.json
└── llava-uhd-v2-sft/             # Fine-tuning data (Stage 3)
    ├── [various image directories]
    └── llava-uhd-v2-sft-data.json
```

For detailed data organization, refer to the [official LLaVA documentation](https://github.com/haotian-liu/LLaVA).

**Sources:** [README.md:80]()

## Complete Training Workflow

### Training Script Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant VDIM as "vdim-pretrain.sh"
    participant Model as "model-train.sh"
    participant Eval as "eval.sh"
    participant HF as "HuggingFace<br/>(optional skip)"
    
    Note over User,HF: Stage 1: VDIM Pre-training
    User->>VDIM: Execute vdim-pretrain.sh
    VDIM->>VDIM: Train on MS-COCO Stuff 2017
    VDIM-->>User: clip-large-vdim.ckpt
    
    Note over User,HF: Alternative: Skip Stage 1
    User->>HF: Download pre-trained VDIM
    HF-->>User: clip-large-vdim.ckpt
    
    Note over User,HF: Stage 2: Model Pre-training
    User->>Model: Execute model-train.sh<br/>(pretraining mode)
    Model->>Model: Train projector on<br/>LAION-CC-SBU 558K
    Model-->>User: mm_projector.bin
    
    Note over User,HF: Alternative: Skip Stage 2
    User->>HF: Download pre-trained projector
    HF-->>User: mm_projector.bin
    
    Note over User,HF: Stage 3: Fine-tuning
    User->>Model: Execute model-train.sh<br/>(fine-tuning mode)
    Model->>Model: Fine-tune on<br/>LLaVA-UHD-v2-SFT-Data
    Model-->>User: llava-uhd-144-7b
    
    Note over User,HF: Evaluation
    User->>Eval: Execute eval.sh
    Eval-->>User: Benchmark results
```

**Sources:** [README.md:82-114]()

### End-to-End Training Command

For complete end-to-end training including all three stages, execute:

```bash
# Stage 1: VDIM pre-training
sh vdim-pretrain.sh

# Stages 2 & 3: Model pre-training and fine-tuning
sh model-train.sh

# Evaluation
sh eval.sh llava-uhd-144-7b
```

The `model-train.sh` script can be configured to perform both pre-training and fine-tuning sequentially. Refer to the comments within the script for mode selection.

**Sources:** [README.md:88-95]()

## Training Mode Variants

### LLaVA-UHD v1 Training Mode

To train LLaVA-UHD v1 instead of v2, modify the training hyperparameters in `model-train.sh`:

```bash
--mm_projector_type adapt_spatial_resampler_v1
--feature_mode uhd_v1
```

These parameters switch the model architecture to use the spatially constrained resampler from v1 instead of the Hierarchical Window Transformer from v2.

**Sources:** [README.md:117-123]()

### Training Mode Comparison

| Parameter | LLaVA-UHD v1 | LLaVA-UHD v2 |
|-----------|--------------|--------------|
| `--mm_projector_type` | `adapt_spatial_resampler_v1` | Default (Hiwin Transformer) |
| `--feature_mode` | `uhd_v1` | Default (ISP mode) |
| Visual Processing | Spatial resampler | Inverse Semantic Pyramid + Hiwin |
| Performance Gain | Baseline | +3.7% average, +9.3% DocVQA |

**Sources:** [README.md:29-33, 118-123]()

## Checkpoint Management

### Checkpoint Directory Structure

```mermaid
graph TB
    subgraph "Checkpoint Storage"
        A["./pretrained_models/"]
        B["./checkpoints_new/"]
        C["HuggingFace Repository"]
    end
    
    subgraph "Base Models"
        D1["clip-vit-large-patch14-336/"]
        D2["vicuna-7b-v1.5/ or qwen2-7b/"]
    end
    
    subgraph "Intermediate Checkpoints"
        E1["clip-large-vdim.ckpt"]
        E2["mm_projector.bin"]
    end
    
    subgraph "Final Models"
        F1["llava-uhd-144-7b/"]
        F2["llava-uhd-144-13b/"]
    end
    
    A --> D1
    A --> D2
    
    D1 --> E1
    E1 --> E2
    E2 --> F1
    E2 --> F2
    
    B --> F1
    B --> F2
    
    C -.download.-> E1
    C -.download.-> E2
    C -.download.-> F1
    C -.download.-> F2
    
    E1 -.stage 1 output.-> E1
    E2 -.stage 2 output.-> E2
    F1 -.stage 3 output.-> F1
```

**Sources:** [README.md:68, 84, 91]()

### Checkpoint Locations and Usage

| Checkpoint Type | Default Path | Size (approx) | Used By |
|----------------|--------------|---------------|---------|
| VDIM checkpoint | `clip-large-vdim.ckpt` | ~1.7 GB | Stage 2 training |
| Projector checkpoint | `mm_projector.bin` | ~150 MB | Stage 3 training |
| Final model | `./checkpoints_new/llava-uhd-144-7b/` | ~13 GB (7B model) | Inference and evaluation |

**Sources:** [README.md:84, 91, 102-104]()

## Troubleshooting

### Common Training Issues

**Issue: Checkpoint Saving Error**
- **Symptom:** Error when saving training checkpoints during Stage 2 or 3
- **Cause:** `do_sample` parameter in `generation_config.json` is set to `false`
- **Solution:** Set `"do_sample": true` in the Vicuna model's `generation_config.json`

**Issue: Out of Memory**
- **Symptom:** CUDA out of memory errors during training
- **Solution:** Reduce batch size in training scripts or use gradient accumulation
- **Location:** Hyperparameters in `model-train.sh` and `vdim_upsampler.yaml`

**Issue: Data Loading Errors**
- **Symptom:** FileNotFoundError or dataset loading failures
- **Solution:** Verify data organization follows LLaVA structure; check paths in configuration files
- **Reference:** See [LLaVA documentation](https://github.com/haotian-liu/LLaVA/issues) for data organization issues

**Sources:** [README.md:68, 70-71]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the evaluation methodology and benchmarking infrastructure for LLaVA-UHD v2. It covers the dual-track evaluation approach using custom scripts and VLMEvalKit integration, the 15 benchmarks used to validate model performance, and the reported improvements over LLaVA-UHD v1. For information about the VLMEvalKit framework itself, see [VLMEvalKit Framework](#3). For training pipelines that precede evaluation, see [Training Pipeline](#2.4).

Sources: [README.md:97-114]()

---

## Evaluation Architecture Overview

LLaVA-UHD v2 employs a dual-track evaluation strategy to comprehensively assess model performance across diverse tasks. The architecture separates custom evaluation scripts for specific high-priority benchmarks from standardized VLMEvalKit-based evaluation for broader benchmark coverage.

### Dual-Track Evaluation System

```mermaid
graph TB
    MODEL["LLaVA-UHD v2<br/>Trained Model"]
    
    subgraph "Evaluation Entry Point"
        EVAL_SH["eval.sh<br/>Main Evaluation Script"]
    end
    
    subgraph "Track 1: Custom Evaluation Scripts"
        CUSTOM["Custom Evaluation<br/>Pipeline"]
        MME["MME<br/>Perception & Cognition"]
        AI2D["AI2D<br/>Scientific Diagrams"]
        DOCVQA["DocVQA<br/>Document Understanding"]
        CHARTVQA["ChartVQA<br/>Chart Understanding"]
        TEXTVQA["TextVQA<br/>Text Reading"]
        GQA["GQA<br/>Visual Reasoning"]
        SCIVQA["SciQA-IMG<br/>Science Questions"]
    end
    
    subgraph "Track 2: VLMEvalKit Integration"
        VLMEVAL["VLMEvalKit/eval.sh<br/>Evaluation Script"]
        OCRBENCH["OCR-Bench<br/>OCR Capabilities"]
        MMMU["MMMU-val<br/>Multimodal Understanding"]
        SEED["SEED-Image<br/>Comprehensive"]
        MMB["MMB<br/>Multi-task Benchmark"]
        RWQA["RealWorldQA<br/>Real-world Scenarios"]
        HRBENCH["HR-Bench<br/>High-Resolution"]
    end
    
    subgraph "Results Aggregation"
        RESULTS["Performance Metrics<br/>Accuracy, Scores"]
        COMPARISON["v1 vs v2<br/>Comparison Analysis"]
    end
    
    MODEL --> EVAL_SH
    EVAL_SH --> CUSTOM
    EVAL_SH --> VLMEVAL
    
    CUSTOM --> MME
    CUSTOM --> AI2D
    CUSTOM --> DOCVQA
    CUSTOM --> CHARTVQA
    CUSTOM --> TEXTVQA
    CUSTOM --> GQA
    CUSTOM --> SCIVQA
    
    VLMEVAL --> OCRBENCH
    VLMEVAL --> MMMU
    VLMEVAL --> SEED
    VLMEVAL --> MMB
    VLMEVAL --> RWQA
    VLMEVAL --> HRBENCH
    
    MME --> RESULTS
    AI2D --> RESULTS
    DOCVQA --> RESULTS
    CHARTVQA --> RESULTS
    TEXTVQA --> RESULTS
    GQA --> RESULTS
    SCIVQA --> RESULTS
    
    OCRBENCH --> RESULTS
    MMMU --> RESULTS
    SEED --> RESULTS
    MMB --> RESULTS
    RWQA --> RESULTS
    HRBENCH --> RESULTS
    
    RESULTS --> COMPARISON
```

**Figure 1: Dual-Track Evaluation Architecture**

The evaluation system processes the trained model through two independent pipelines. Track 1 uses custom scripts for benchmarks requiring specialized data handling (DocVQA, ChartVQA), while Track 2 leverages VLMEvalKit's standardized infrastructure for broader coverage. Both tracks feed into a unified results aggregation system for cross-benchmark analysis.

Sources: [README.md:97-114]()

---

## Custom Evaluation Scripts

### Supported Benchmarks

The custom evaluation track focuses on seven benchmarks that are critical for validating high-resolution image understanding and document-centric tasks:

| Benchmark | Task Type | Focus Area | Key Metric |
|-----------|-----------|------------|------------|
| **MME** | Multi-task | Perception & Cognition | Total Score |
| **AI2D** | VQA | Scientific Diagram Understanding | Accuracy |
| **DocVQA** | VQA | Document Question Answering | ANLS |
| **ChartVQA** | VQA | Chart & Graph Understanding | Accuracy |
| **TextVQA** | VQA | Text Reading in Natural Images | Accuracy |
| **GQA** | VQA | Compositional Visual Reasoning | Accuracy |
| **SciQA-IMG** | Multiple Choice | Science Question Answering | Accuracy |

Sources: [README.md:99]()

### Evaluation Execution

The custom evaluation pipeline is invoked through the `eval.sh` script, which accepts the model checkpoint directory name as a parameter:

```bash
sh eval.sh dir_name_in_checkpoints_new
# Example: sh eval.sh llava-uhd-144-7b
# where llava-uhd-144-7b is stored in ./checkpoints_new/
```

The script expects the model checkpoint to be located in `./checkpoints_new/<dir_name>/` and executes evaluation sequentially across all seven benchmarks.

Sources: [README.md:100-105]()

### Data Organization Requirements

Custom evaluation requires specific data organization patterns for each benchmark:

#### General Benchmarks (MME, AI2D, TextVQA, GQA, SciQA-IMG)

For these benchmarks, follow the data organization specified in the [LLaVA evaluation documentation](https://github.com/haotian-liu/LLaVA/blob/main/docs/Evaluation.md). The evaluation scripts are compatible with the standard LLaVA data structure.

#### Document-Centric Benchmarks (DocVQA, ChartVQA)

These benchmarks require special handling:

1. **Images**: Download from [ureader-instruction-1.0](https://huggingface.co/datasets/Mizukiluke/ureader-instruction-1.0)
2. **Annotations**: Download from [LLaVA-UHD-v2-Evaluation](https://huggingface.co/datasets/YipengZhang/LLaVA-UHD-v2-Evaluation)
   - These annotations are constructed from the ureader dataset but formatted for LLaVA-UHD v2 evaluation
3. **Organization**: Place images and annotations in `./playground/data/` following the directory structure:

```
playground/data/
├── docvqa/
│   ├── images/
│   └── annotations/
└── chartqa/
    ├── images/
    └── annotations/
```

Sources: [README.md:106-109]()

---

## VLMEvalKit Integration

### Setup and Configuration

VLMEvalKit is integrated directly into the repository for reproducibility. The evaluation pipeline is accessible through a dedicated script:

```bash
sh VLMEvalKit/eval.sh
```

This integration eliminates the need for separate VLMEvalKit installation while providing access to its comprehensive benchmark suite. Setup instructions align with the [VLMEvalKit documentation](https://github.com/open-compass/VLMEvalKit).

Sources: [README.md:110-114]()

### VLMEvalKit Benchmark Coverage

The VLMEvalKit track evaluates six additional benchmarks that complement the custom evaluation suite:

| Benchmark | Task Type | Description | Key Metric |
|-----------|-----------|-------------|------------|
| **OCR-Bench** | OCR | Text recognition and extraction | Accuracy |
| **MMMU-val** | Multi-task | Massive Multi-discipline Multimodal Understanding | Accuracy |
| **SEED-Image** | Multi-task | Comprehensive multimodal evaluation | Overall Score |
| **MMB** | Multi-task | MMBench comprehensive assessment | Accuracy |
| **RealWorldQA** | VQA | Real-world scenario understanding | Accuracy |
| **HR-Bench** | Multi-task | High-resolution image understanding | Score |

The HR-Bench benchmark is particularly relevant for validating LLaVA-UHD v2's core innovation in high-resolution image processing.

Sources: [README.md:111]()

### Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant eval_sh as "VLMEvalKit/eval.sh"
    participant VLMEval as "VLMEvalKit Framework"
    participant Model as "LLaVA-UHD v2 Model"
    participant Benchmarks as "Benchmark Datasets"
    participant Results as "Results Files"
    
    User->>eval_sh: "Execute evaluation script"
    eval_sh->>VLMEval: "Initialize evaluation pipeline"
    
    loop For each benchmark
        VLMEval->>Benchmarks: "Load benchmark data"
        Benchmarks-->>VLMEval: "Return test samples"
        
        VLMEval->>Model: "Call generate_inner()<br/>with batch samples"
        Model-->>VLMEval: "Return predictions"
        
        VLMEval->>VLMEval: "Extract answers<br/>(exact match or LLM judge)"
        VLMEval->>VLMEval: "Calculate metrics"
    end
    
    VLMEval->>Results: "Write results to .csv/.xlsx"
    Results-->>User: "Evaluation complete"
```

**Figure 2: VLMEvalKit Evaluation Workflow**

The VLMEvalKit integration follows a standardized pipeline where the model implements the `generate_inner()` interface, allowing VLMEvalKit to handle data loading, preprocessing, answer extraction, and metric computation automatically. This design enables consistent evaluation across diverse benchmarks without custom scoring logic.

Sources: [README.md:110-114]()

---

## Performance Results

### Comparison with LLaVA-UHD v1

LLaVA-UHD v2 demonstrates substantial improvements over its predecessor across the evaluation suite. The architectural innovations—Visual Detail Injection Module (VDIM) and Hierarchical Window Transformer—yield measurable performance gains.

#### Aggregate Performance

**Overall Improvement**: +3.7% average across 14 benchmarks compared to LLaVA-UHD v1

This average improvement represents consistent gains across diverse task types, from perception-heavy benchmarks (MME) to document understanding tasks (DocVQA, ChartVQA).

Sources: [README.md:29-33](), [README.md:46-47]()

#### Benchmark-Specific Results

##### Document Understanding: DocVQA

**Performance Gain**: +9.3%

DocVQA represents the largest improvement, validating the core hypothesis that hierarchical semantic pyramids and detail injection significantly enhance document comprehension capabilities. This benchmark requires precise text localization and reading in complex document layouts—tasks that directly benefit from high-resolution feature processing.

Sources: [README.md:33](), [README.md:47]()

### Performance Characteristics by Task Type

The evaluation results reveal performance patterns aligned with LLaVA-UHD v2's architectural strengths:

```mermaid
graph LR
    subgraph "High-Impact Benchmarks"
        DOC["DocVQA<br/>+9.3%<br/>Document QA"]
        CHART["ChartVQA<br/>Strong Gains<br/>Chart Understanding"]
        HR["HR-Bench<br/>Strong Gains<br/>High-Resolution"]
    end
    
    subgraph "Moderate-Impact Benchmarks"
        MME["MME<br/>Moderate Gains<br/>Perception"]
        TEXT["TextVQA<br/>Moderate Gains<br/>Text Reading"]
        OCR["OCR-Bench<br/>Moderate Gains<br/>OCR"]
    end
    
    subgraph "Consistent-Impact Benchmarks"
        GQA["GQA<br/>Consistent Gains<br/>Reasoning"]
        SCI["SciQA-IMG<br/>Consistent Gains<br/>Science"]
        MMMU["MMMU-val<br/>Consistent Gains<br/>Multi-discipline"]
    end
    
    subgraph "Architectural Components"
        VDIM["Visual Detail<br/>Injection Module"]
        HIWIN["Hierarchical Window<br/>Transformer"]
    end
    
    VDIM -.strongest benefit.-> DOC
    VDIM -.strongest benefit.-> CHART
    HIWIN -.strongest benefit.-> HR
    
    VDIM -.moderate benefit.-> MME
    HIWIN -.moderate benefit.-> TEXT
    VDIM -.moderate benefit.-> OCR
    
    HIWIN -.consistent benefit.-> GQA
    VDIM -.consistent benefit.-> SCI
    HIWIN -.consistent benefit.-> MMMU
```

**Figure 3: Performance Improvement Patterns by Benchmark Category**

**Key Observations**:

1. **Document-centric tasks** (DocVQA, ChartVQA) show the highest gains, where low-level visual details are critical for text recognition and layout understanding
2. **High-resolution benchmarks** (HR-Bench) benefit significantly from the hierarchical semantic pyramid construction
3. **Reasoning tasks** (GQA, SciQA-IMG) show consistent but moderate improvements, as these tasks balance detail preservation with semantic understanding

Sources: [README.md:29-33]()

---

## Evaluation Data Preparation

### Data Organization Structure

The complete evaluation setup requires organizing multiple datasets. The expected directory structure:

```
playground/data/
├── llava_pretrain/          # Pre-training data (not used in eval)
├── llava_uhd_sft/           # Fine-tuning data (not used in eval)
├── eval/                     # Evaluation datasets
│   ├── mme/
│   ├── ai2d/
│   ├── textvqa/
│   ├── gqa/
│   ├── sciqa/
│   ├── docvqa/
│   │   ├── images/
│   │   └── annotations/
│   ├── chartqa/
│   │   ├── images/
│   │   └── annotations/
│   ├── seed_bench/
│   ├── mmbench/
│   ├── mmmu/
│   ├── ocr_bench/
│   ├── realworldqa/
│   └── hr_bench/
```

Sources: [README.md:73-80](), [README.md:106-109]()

### Dataset Sources

#### Custom Evaluation Datasets

| Dataset | Source | Notes |
|---------|--------|-------|
| MME, AI2D, TextVQA, GQA, SciQA-IMG | [LLaVA Evaluation Docs](https://github.com/haotian-liu/LLaVA/blob/main/docs/Evaluation.md) | Follow standard LLaVA organization |
| DocVQA, ChartVQA (images) | [ureader-instruction-1.0](https://huggingface.co/datasets/Mizukiluke/ureader-instruction-1.0) | Original image sources |
| DocVQA, ChartVQA (annotations) | [LLaVA-UHD-v2-Evaluation](https://huggingface.co/datasets/YipengZhang/LLaVA-UHD-v2-Evaluation) | LLaVA-UHD v2 formatted annotations |

#### VLMEvalKit Datasets

VLMEvalKit automatically handles dataset downloading and caching. Dataset preparation is managed through the VLMEvalKit framework's built-in mechanisms.

Sources: [README.md:106-109]()

---

## Complete Evaluation Pipeline

### End-to-End Execution Flow

```mermaid
flowchart TB
    START["Start Evaluation"]
    
    subgraph "Prerequisites"
        MODEL_READY["Trained Model<br/>in ./checkpoints_new/"]
        DATA_READY["Evaluation Data<br/>in ./playground/data/"]
        ENV_READY["Environment Setup<br/>llava-uhd conda env"]
    end
    
    subgraph "Track 1: Custom Scripts"
        CUSTOM_START["Execute eval.sh"]
        
        EVAL_MME["Evaluate MME"]
        EVAL_AI2D["Evaluate AI2D"]
        EVAL_DOC["Evaluate DocVQA"]
        EVAL_CHART["Evaluate ChartVQA"]
        EVAL_TEXT["Evaluate TextVQA"]
        EVAL_GQA["Evaluate GQA"]
        EVAL_SCI["Evaluate SciQA-IMG"]
        
        CUSTOM_RESULTS["Custom Results<br/>7 benchmark scores"]
    end
    
    subgraph "Track 2: VLMEvalKit"
        VLM_START["Execute VLMEvalKit/eval.sh"]
        
        EVAL_OCR["Evaluate OCR-Bench"]
        EVAL_MMMU["Evaluate MMMU-val"]
        EVAL_SEED["Evaluate SEED-Image"]
        EVAL_MMB["Evaluate MMB"]
        EVAL_RWQA["Evaluate RealWorldQA"]
        EVAL_HR["Evaluate HR-Bench"]
        
        VLM_RESULTS["VLMEvalKit Results<br/>6 benchmark scores"]
    end
    
    subgraph "Analysis"
        AGGREGATE["Aggregate Results<br/>14+ benchmark metrics"]
        COMPARE["Compare with v1<br/>Calculate improvements"]
        REPORT["Generate Report<br/>Performance summary"]
    end
    
    START --> MODEL_READY
    START --> DATA_READY
    START --> ENV_READY
    
    MODEL_READY --> CUSTOM_START
    DATA_READY --> CUSTOM_START
    ENV_READY --> CUSTOM_START
    
    CUSTOM_START --> EVAL_MME
    EVAL_MME --> EVAL_AI2D
    EVAL_AI2D --> EVAL_DOC
    EVAL_DOC --> EVAL_CHART
    EVAL_CHART --> EVAL_TEXT
    EVAL_TEXT --> EVAL_GQA
    EVAL_GQA --> EVAL_SCI
    EVAL_SCI --> CUSTOM_RESULTS
    
    MODEL_READY --> VLM_START
    DATA_READY --> VLM_START
    ENV_READY --> VLM_START
    
    VLM_START --> EVAL_OCR
    EVAL_OCR --> EVAL_MMMU
    EVAL_MMMU --> EVAL_SEED
    EVAL_SEED --> EVAL_MMB
    EVAL_MMB --> EVAL_RWQA
    EVAL_RWQA --> EVAL_HR
    EVAL_HR --> VLM_RESULTS
    
    CUSTOM_RESULTS --> AGGREGATE
    VLM_RESULTS --> AGGREGATE
    
    AGGREGATE --> COMPARE
    COMPARE --> REPORT
```

**Figure 4: Complete Evaluation Pipeline Flow**

The evaluation pipeline can be executed in parallel (Track 1 and Track 2 simultaneously) or sequentially. Both tracks are independent and can be run separately if needed. The final aggregation step combines results from both tracks to compute overall performance metrics and v1-to-v2 improvements.

Sources: [README.md:97-114]()

---

## Model Checkpoint Requirements

### Checkpoint Structure

Evaluation scripts expect model checkpoints to follow this structure:

```
checkpoints_new/
└── <model_dir_name>/          # e.g., llava-uhd-144-7b
    ├── config.json
    ├── generation_config.json
    ├── pytorch_model.bin (or .safetensors)
    ├── tokenizer.json
    ├── tokenizer_config.json
    ├── special_tokens_map.json
    └── mm_projector.bin        # Multimodal projector weights
```

### Available Checkpoints

Official pre-trained checkpoints are available on HuggingFace:

| Model | Base LLM | Link |
|-------|----------|------|
| **LLaVA-UHD-v2-Qwen2.0-7B** | Qwen2.0-7B-instruct | [HuggingFace](https://huggingface.co/YipengZhang/LLaVA-UHD-v2-Qwen2.0-7B) |
| **LLaVA-UHD-v2-Vicuna-13B** | Vicuna-13B | [HuggingFace](https://huggingface.co/YipengZhang/LLaVA-UHD-v2-Vicuna-13B) |
| **LLaVA-UHD-v2** (original) | Vicuna-7B-v1.5 | [HuggingFace](https://huggingface.co/YipengZhang/LLaVA-UHD-v2) |

All checkpoints include both the fine-tuned language model and the trained multimodal projector (`mm_projector.bin`).

Sources: [README.md:14-15](), [README.md:27]()

---

## Benchmark Capabilities Summary

### Task Type Distribution

The 15-benchmark evaluation suite comprehensively covers major multimodal capabilities:

| Capability Category | Benchmarks | Count |
|---------------------|------------|-------|
| **Document Understanding** | DocVQA, ChartVQA, OCR-Bench | 3 |
| **Visual Reasoning** | GQA, SciQA-IMG, AI2D | 3 |
| **Text Recognition** | TextVQA, OCR-Bench | 2 |
| **High-Resolution Processing** | HR-Bench, DocVQA | 2 |
| **Comprehensive Multi-task** | MME, MMMU-val, SEED-Image, MMB | 4 |
| **Real-world Understanding** | RealWorldQA | 1 |

This distribution ensures that improvements are validated across the full spectrum of multimodal understanding tasks, from low-level OCR to high-level reasoning.

Sources: [README.md:29-30](), [README.md:99](), [README.md:111]()

---

# Page: VLMEvalKit Framework

# VLMEvalKit Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)

</details>



VLMEvalKit is an open-source evaluation toolkit for Large Vision-Language Models (LVLMs/VLMs) that enables standardized, reproducible evaluation across 60+ benchmarks and 80+ models. The framework provides a unified interface for VLM evaluation through generation-based testing, supporting both exact matching and LLM-based answer extraction. As part of the LLaVA-UHD repository, VLMEvalKit serves as the evaluation infrastructure for assessing LLaVA-UHD v2's performance, though it functions as an independent, general-purpose evaluation system.

For detailed information about:
- Setting up and running evaluations, see [Getting Started](#3.1)
- Internal architecture and design patterns, see [Architecture and Design](#3.2)
- Integrating custom models, see [Integrating New VLMs](#3.5.2)
- Implementing custom benchmarks, see [Implementing Custom Benchmarks](#3.5.1)
- Information about the LLaVA-UHD v2 model being evaluated, see [LLaVA-UHD v2 System](#2)

## Overview

VLMEvalKit addresses a critical challenge in multimodal AI research: the complexity of evaluating vision-language models across diverse benchmarks. Rather than requiring researchers to navigate multiple repositories with different data formats and evaluation protocols, VLMEvalKit provides a centralized, one-command evaluation system.

### Design Philosophy

The framework is built on two core principles [VLMEvalKit/README.md:175-184]():

1. **Easy reproduction**: Provide an easy-to-use toolkit that makes evaluation results reproducible for researchers and developers
2. **Minimal integration overhead**: VLM developers only need to implement a single `generate_inner()` function; all other tasks (data downloading, preprocessing, inference, metric calculation) are automated

The system explicitly uses generation-based evaluation for all models, with optional LLM-based answer extraction, ensuring consistency across different model architectures [VLMEvalKit/README.md:24]().

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Model Support** | 80+ models including API-based (GPT-4V, Gemini, Claude) and open-source (LLaVA, InternVL, Qwen-VL) |
| **Benchmark Coverage** | 60+ benchmarks for image understanding, 4+ for video understanding |
| **Task Types** | MCQ, VQA, Yes/No, Caption, Multi-turn, Multi-image inputs |
| **Evaluation Methods** | Exact matching for structured tasks, LLM-based extraction for open-ended responses |
| **Integration** | Single-function interface, centralized model registry |
| **Output** | Results published to OpenVLM Leaderboard and HuggingFace Records |

Sources: [VLMEvalKit/README.md:1-89]()

## System Architecture

The following diagram illustrates VLMEvalKit's high-level architecture, showing how the main components interact during the evaluation process:

**VLMEvalKit High-Level Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        RUNPY["run.py<br/>Main evaluation script"]
    end
    
    subgraph "Model Layer"
        CONFIG["vlmeval/config.py<br/>supported_VLM registry"]
        API_MODELS["API Models<br/>GPT-4V, Gemini, Claude<br/>vlmeval/vlm/"]
        LOCAL_MODELS["PyTorch Models<br/>LLaVA, InternVL, Qwen<br/>vlmeval/vlm/"]
        INTERFACE["generate_inner()<br/>Unified inference interface"]
    end
    
    subgraph "Dataset Layer"
        DATASET_UTILS["vlmeval/dataset/<br/>Dataset implementations"]
        BUILD_PROMPT["build_prompt()<br/>Format inputs"]
        LOAD_DATA["load_dataset()<br/>Data loader"]
    end
    
    subgraph "Evaluation Engine"
        INFERENCE["Inference Loop<br/>Call generate_inner()"]
        EXTRACT["Answer Extraction<br/>vlmeval/smp/vlm.py"]
        EXACT["Exact Matching<br/>Pattern matching"]
        LLM_JUDGE["LLM-based Judge<br/>GPT/Claude extraction"]
    end
    
    subgraph "Metrics & Output"
        EVALUATE["evaluate()<br/>Metric calculation"]
        RESULTS["Results Output<br/>.csv, .xlsx files"]
        LEADERBOARD["OpenVLM Leaderboard<br/>Published metrics"]
    end
    
    RUNPY --> CONFIG
    CONFIG --> API_MODELS
    CONFIG --> LOCAL_MODELS
    API_MODELS --> INTERFACE
    LOCAL_MODELS --> INTERFACE
    
    RUNPY --> DATASET_UTILS
    DATASET_UTILS --> BUILD_PROMPT
    DATASET_UTILS --> LOAD_DATA
    
    BUILD_PROMPT --> INFERENCE
    INTERFACE --> INFERENCE
    LOAD_DATA --> INFERENCE
    
    INFERENCE --> EXTRACT
    EXTRACT --> EXACT
    EXTRACT --> LLM_JUDGE
    
    EXACT --> EVALUATE
    LLM_JUDGE --> EVALUATE
    
    DATASET_UTILS --> EVALUATE
    EVALUATE --> RESULTS
    RESULTS --> LEADERBOARD
```

Sources: [VLMEvalKit/README.md:24-89](), [VLMEvalKit/README.md:156-162]()

## Core Components

### Model Registry Pattern

VLMEvalKit uses a centralized registry pattern to manage supported models. The `supported_VLM` dictionary in [vlmeval/config.py]() maps model identifiers to their implementation classes:

```python
# Example usage from README
from vlmeval.config import supported_VLM
model = supported_VLM['idefics_9b_instruct']()
ret = model.generate(['assets/apple.jpg', 'What is in this image?'])
```

This design enables:
- **Dynamic model loading**: Models are instantiated on-demand by name
- **Version management**: Different model versions are registered as separate entries
- **Easy extension**: New models are added by implementing the interface and registering in the dictionary

Sources: [VLMEvalKit/README.md:144-154]()

### Unified Model Interface

All VLMs, whether API-based or locally hosted, implement a common interface centered on the `generate_inner()` function. This abstraction handles the complexity of different model architectures, input formats, and inference methods:

**Model Interface Pattern**

```mermaid
graph LR
    subgraph "API Models"
        GPT4V["GPT-4V"]
        GEMINI["Gemini"]
        CLAUDE["Claude"]
    end
    
    subgraph "PyTorch Models"
        LLAVA["LLaVA"]
        INTERNVL["InternVL"]
        QWEN["Qwen-VL"]
    end
    
    subgraph "Unified Interface"
        GEN_INNER["generate_inner()<br/>Args: message, dataset<br/>Returns: prediction"]
        OPTIONAL["Optional:<br/>use_custom_prompt()<br/>chat_inner()"]
    end
    
    GPT4V --> GEN_INNER
    GEMINI --> GEN_INNER
    CLAUDE --> GEN_INNER
    LLAVA --> GEN_INNER
    INTERNVL --> GEN_INNER
    QWEN --> GEN_INNER
    
    GEN_INNER --> OPTIONAL
```

The interface allows models to:
- Accept single or multiple images as input [VLMEvalKit/README.md:148-153]()
- Support video inputs for capable models [VLMEvalKit/README.md:92-97]()
- Handle multi-turn conversations
- Apply custom prompt templates through `use_custom_prompt()` [VLMEvalKit/README.md:178-184]()

Sources: [VLMEvalKit/README.md:144-154](), [VLMEvalKit/README.md:178-184]()

### Dataset Management

VLMEvalKit organizes benchmarks in the `vlmeval/dataset/` directory. Each benchmark implements two key methods:

1. **`build_prompt(line)`**: Formats raw data into model inputs
2. **`evaluate(eval_file, **kwargs)`**: Calculates metrics from predictions

Supported dataset categories [VLMEvalKit/README.md:51-89]():

| Category | Task Types | Example Benchmarks |
|----------|------------|-------------------|
| **Multi-Choice** | MCQ | MMBench, MMStar, MMMU, AI2D |
| **Yes/No** | Binary classification | MME, HallusionBench, POPE |
| **VQA** | Open-ended QA | MM-Vet, TextVQA, DocVQA, ChartQA |
| **Caption** | Image description | COCO Caption |
| **Multi-Image** | MTI tasks | Core-MM, BLINK, MMT-Bench |
| **Multi-Turn** | Conversation | MMDU, MMT-Bench |
| **Video** | Temporal understanding | MMBench-Video, Video-MME |

The system uses special markers in dataset names [VLMEvalKit/README.md:54]():
- `MCQ`: Multi-choice question
- `Y/N`: Yes-or-No questions
- `MTT`: Multi-turn conversations
- `MTI`: Multi-image inputs

Sources: [VLMEvalKit/README.md:51-89]()

## Evaluation Pipeline

The following sequence diagram shows how VLMEvalKit processes an evaluation request from start to finish:

**Evaluation Execution Flow**

```mermaid
sequenceDiagram
    participant USER as "User/Script"
    participant RUN as "run.py"
    participant CONFIG as "vlmeval/config.py"
    participant DATASET as "Dataset Class"
    participant MODEL as "VLM Instance"
    participant EXTRACT as "Answer Extractor"
    participant EVAL as "evaluate()"
    participant OUTPUT as "Results"
    
    USER->>RUN: "python run.py --model llava --data MMBench"
    RUN->>CONFIG: "Load supported_VLM['llava']"
    CONFIG-->>RUN: "Return model class"
    RUN->>MODEL: "Instantiate model()"
    
    RUN->>DATASET: "Load benchmark data"
    DATASET-->>RUN: "Return test samples"
    
    loop For each sample
        RUN->>DATASET: "build_prompt(sample)"
        DATASET-->>RUN: "Formatted prompt"
        RUN->>MODEL: "generate_inner(prompt)"
        MODEL-->>RUN: "Raw prediction"
        RUN->>EXTRACT: "Extract answer"
        alt Exact Matching
            EXTRACT->>EXTRACT: "Pattern match: A/B/C/D/Yes/No"
        else LLM-based Judge
            EXTRACT->>EXTRACT: "Call judge LLM (GPT/Claude)"
        end
        EXTRACT-->>RUN: "Extracted answer"
    end
    
    RUN->>EVAL: "evaluate(predictions)"
    EVAL->>EVAL: "Calculate metrics"
    EVAL-->>OUTPUT: "Write .csv/.xlsx"
    OUTPUT-->>USER: "Return results"
```

Sources: [VLMEvalKit/README.md:24](), [VLMEvalKit/README.md:90]()

### Answer Extraction Methods

VLMEvalKit provides two extraction approaches [VLMEvalKit/README.md:90]():

1. **Exact Matching**: Pattern-based extraction for structured outputs
   - Searches for keywords: "Yes", "No", "A", "B", "C", "D", etc.
   - Applicable to binary questions and multiple-choice tasks
   - Fast and deterministic

2. **LLM-based Judge**: Uses language models to extract answers from free-form text
   - Configurable judge models (GPT, Claude, etc.)
   - Handles open-ended VQA and caption tasks
   - Requires API key configuration

The extraction method is selected based on:
- Task type (MCQ/Y/N uses exact matching by default)
- API key availability (enables LLM judge when configured)
- Dataset requirements (some benchmarks require specific extractors)

Sources: [VLMEvalKit/README.md:90]()

## Model Support Categories

VLMEvalKit distinguishes between API-based and locally-hosted models:

**Model Support Structure**

```mermaid
graph TB
    subgraph "API Models - vlmeval/vlm/"
        API_GPT["GPT-4V, GPT-4o<br/>OpenAI API"]
        API_GEM["Gemini 1.0/1.5<br/>Google API"]
        API_CLA["Claude 3/3.5<br/>Anthropic API"]
        API_QW["Qwen-VL Plus/Max<br/>Alibaba API"]
        API_OTHER["Step-1V, GLM-4v<br/>BlueLM-V, etc."]
    end
    
    subgraph "PyTorch/HF Models - vlmeval/vlm/"
        LOCAL_LLAVA["LLaVA variants<br/>v1, v1.5, NeXT"]
        LOCAL_INTERN["InternVL series<br/>Chat V1/V2"]
        LOCAL_QWEN["Qwen-VL<br/>Open-source"]
        LOCAL_MINI["MiniCPM-V<br/>V1/V2/2.5/2.6"]
        LOCAL_OTHER["80+ models<br/>See registry"]
    end
    
    subgraph "Special Capabilities"
        CAP_VIDEO["Video Support 🎬<br/>Video-LLaVA, Chat-UniVi"]
        CAP_MULTI["Multi-Image 🎞️<br/>InternVL, Qwen2-VL"]
        CAP_EASY["Zero-config 🚅<br/>Most recent models"]
    end
    
    API_GPT -.-> CAP_MULTI
    API_GEM -.-> CAP_MULTI
    LOCAL_INTERN -.-> CAP_MULTI
    LOCAL_QWEN -.-> CAP_MULTI
    LOCAL_OTHER -.-> CAP_VIDEO
```

Model capability markers [VLMEvalKit/README.md:124-128]():
- 🎞️: Supports multiple images as inputs
- 🚅: Can be used without additional configuration
- 🎬: Supports video as inputs

### Transformer Version Requirements

Different models require specific `transformers` library versions [VLMEvalKit/README.md:130-139]():

| Transformers Version | Supported Models |
|---------------------|------------------|
| `4.33.0` | Qwen series, Monkey, InternLM-XComposer, mPLUG-Owl2 |
| `4.37.0` | LLaVA series, CogVLM, EMU2, Yi-VL, DeepSeek-VL |
| `4.40.0` | Bunny-Llama3, MiniCPM-Llama3-V2.5, Phi-3-Vision |
| `latest` | LLaVA-Next, PaliGemma, Qwen2-VL, Llama-3.2 |

Sources: [VLMEvalKit/README.md:99-143]()

## Integration with LLaVA-UHD v2

VLMEvalKit evaluates LLaVA-UHD v2 as one of many supported VLMs. The integration follows the standard pattern:

**LLaVA-UHD v2 Evaluation Integration**

```mermaid
graph LR
    subgraph "LLaVA-UHD v2 System"
        LLAVA_MODEL["LLaVA-UHD v2<br/>llava-uhd-144-7b"]
        VDIM["VDIM Component"]
        HIWIN["Hiwin Transformer"]
    end
    
    subgraph "VLMEvalKit Integration"
        REGISTRY["supported_VLM registry<br/>Register as 'llava-uhd-144-7b'"]
        INTERFACE_IMPL["Implement generate_inner()<br/>Handle inference"]
    end
    
    subgraph "Evaluation"
        BENCHMARKS["Run on benchmarks<br/>MME, DocVQA, etc."]
        RESULTS["Performance metrics<br/>+3.7% avg improvement"]
    end
    
    LLAVA_MODEL --> REGISTRY
    VDIM -.part of.-> LLAVA_MODEL
    HIWIN -.part of.-> LLAVA_MODEL
    
    REGISTRY --> INTERFACE_IMPL
    INTERFACE_IMPL --> BENCHMARKS
    BENCHMARKS --> RESULTS
```

The evaluation demonstrates LLaVA-UHD v2's improvements:
- +3.7% average across 14 benchmarks
- +9.3% on DocVQA specifically
- Strong performance on high-resolution tasks

Sources: [VLMEvalKit/README.md:1-24](), Referenced from main README diagrams

## Results and Publishing

VLMEvalKit outputs evaluation results in multiple formats:

1. **Local Files**: `.csv` and `.xlsx` files containing detailed predictions and metrics
2. **OpenVLM Leaderboard**: Published to [OpenCompass Leaderboard](https://rank.opencompass.org.cn/leaderboard-multimodal) [VLMEvalKit/README.md:11]()
3. **HuggingFace Records**: Archived in [VLMEval/OpenVLMRecords](https://huggingface.co/datasets/VLMEval/OpenVLMRecords) dataset [VLMEvalKit/README.md:19]()

The results enable:
- **Reproducibility**: All evaluation records are publicly accessible
- **Comparison**: Standardized metrics across different models
- **Verification**: Community can validate results against published data

Sources: [VLMEvalKit/README.md:18-21](), [VLMEvalKit/README.md:47-49]()

## Community and Ecosystem

VLMEvalKit is maintained as an open-source project with active community contributions:

- **Contributors**: 20+ active contributors implementing models and benchmarks [VLMEvalKit/README.md:43]()
- **Discord**: Community support channel at discord.gg/evDT4GZmxN [VLMEvalKit/README.md:20]()
- **Documentation**: Multi-language support (English, Chinese, Japanese) [VLMEvalKit/README.md:9]()
- **Citation**: Technical report available at [arXiv:2407.11691](https://arxiv.org/abs/2407.11691) [VLMEvalKit/README.md:21]()

Contributors with 3+ major contributions (implementing models, benchmarks, or features) can join the author list of the technical report [VLMEvalKit/README.md:166-171]().

Sources: [VLMEvalKit/README.md:164-172](), [VLMEvalKit/README.md:186-204]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)
- [VLMEvalKit/docs/en/get_started/Quickstart.md](VLMEvalKit/docs/en/get_started/Quickstart.md)

</details>



This page provides quickstart instructions for setting up VLMEvalKit, configuring models, and running your first evaluations. VLMEvalKit enables one-command evaluation of Large Vision-Language Models (LVLMs) across 60+ benchmarks without manual data preparation.

For information about VLMEvalKit's internal architecture and design patterns, see [Architecture and Design](#3.2). For integrating custom VLMs or benchmarks, see [Development Guide](#3.5).

## Prerequisites and Installation

VLMEvalKit requires Python 3.x and can be installed directly from the repository. The installation process creates the `vlmeval` package and prepares all necessary dependencies.

**Installation Steps:**

```bash
git clone https://github.com/open-compass/VLMEvalKit.git
cd VLMEvalKit
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing you to modify the codebase and see changes immediately without reinstalling. This is referenced in [VLMEvalKit/docs/en/get_started/Quickstart.md:9-15]().

**Transformer Version Considerations:**

Different VLMs require specific `transformers` library versions. VLMEvalKit provides version recommendations to ensure compatibility:

| Transformers Version | Supported VLMs |
|---------------------|----------------|
| `4.33.0` | Qwen series, Monkey series, InternLM-XComposer, mPLUG-Owl2, OpenFlamingo v2, IDEFICS series, VisualGLM, MMAlaya, ShareCaptioner, MiniGPT-4 series, InstructBLIP series, PandaGPT, VXVERSE |
| `4.36.2` | Moondream1 |
| `4.37.0` | LLaVA series, ShareGPT4V series, TransCore-M, LLaVA (XTuner), CogVLM Series, EMU2 Series, Yi-VL Series, MiniCPM-[V1/V2], OmniLMM-12B, DeepSeek-VL series, InternVL series, Cambrian Series, VILA Series |
| `4.40.0` | IDEFICS2, Bunny-Llama3, MiniCPM-Llama3-V2.5, 360VL-70B, Phi-3-Vision, WeMM |
| `latest` | LLaVA-Next series, PaliGemma-3B, Chameleon series, Video-LLaVA-7B-HF, Ovis series, Mantis series, MiniCPM-V2.6, OmChat-v2.0-13B, Idefics-3, GLM-4v-9B, VideoChat2-HD, RBDash_72b, Llama-3.2 series |
| `torchvision>=0.16` | Moondream series (torchvision requirement) |

Sources: [VLMEvalKit/README.md:130-143](), [VLMEvalKit/docs/en/get_started/Quickstart.md:1-15]()

## Environment Setup: API Keys and Credentials

VLMEvalKit supports two types of models: **API-based models** (GPT-4v, Gemini, Claude) and **local PyTorch/HuggingFace models**. API keys are required for proprietary VLMs and optionally for LLM-based answer extraction.

### Configuration via .env File

Create a `.env` file in the `$VLMEvalKit` directory root with the following structure:

```
VLMEvalKit/
├── .env                  # API keys configuration
├── run.py                # Main evaluation script
├── vlmeval/
│   ├── config.py         # Model registry
│   └── ...
```

The `.env` file should contain API credentials for the models you plan to evaluate. VLMEvalKit automatically loads these keys during inference and evaluation as documented in [VLMEvalKit/docs/en/get_started/Quickstart.md:20-51]().

**Required Keys by Model Type:**

| Model Category | Environment Variable | Purpose |
|---------------|---------------------|---------|
| **OpenAI Models** | `OPENAI_API_KEY`<br>`OPENAI_API_BASE` | GPT-4v, GPT-4o inference and LLM-based answer extraction |
| **Google Models** | `GOOGLE_API_KEY` | Gemini-1.0-Pro, Gemini-1.5-Pro |
| **Anthropic Models** | - | Claude3 series (configured separately) |
| **Chinese VLMs** | `DASHSCOPE_API_KEY` (QwenVL)<br>`GLMV_API_KEY` (GLM-4v)<br>`HUNYUAN_SECRET_KEY`<br>`HUNYUAN_SECRET_ID` | Chinese proprietary VLMs |
| **Other APIs** | `STEPAI_API_KEY`<br>`REKA_API_KEY`<br>`SENSECHAT_AK`/`SK`<br>`CW_API_BASE`/`KEY` | Step-1V, Reka, SenseChat, CongRong |
| **Proxy** | `EVAL_PROXY` | Optional HTTP proxy for API calls |

### Answer Extraction Modes

VLMEvalKit uses two methods to extract answers from VLM outputs:

1. **Exact Matching Mode** (default): Searches for "Yes", "No", "A", "B", "C", etc. in output strings. Only applicable to Yes/No and Multi-Choice questions.
2. **LLM-based Extraction Mode**: Uses a judge LLM (typically GPT-based) to extract answers from open-ended responses. Activated when `OPENAI_API_KEY` is set.

This dual-mode approach is documented in [VLMEvalKit/README.md:90]() and [VLMEvalKit/docs/en/get_started/Quickstart.md:19]().

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:17-51](), [VLMEvalKit/README.md:24]()

## VLMEvalKit Evaluation Workflow

The following diagram illustrates how VLMEvalKit orchestrates the evaluation process from configuration to results:

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        ENV[".env file<br/>API Keys"]
        CONFIG["vlmeval/config.py<br/>supported_VLM registry"]
        DATASET_CONFIG["vlmeval/utils/dataset_config.py<br/>Dataset definitions"]
    end
    
    subgraph "Execution Layer"
        RUN_PY["run.py<br/>Main entry point"]
        ARGS["Command Arguments<br/>--data, --model, --mode"]
    end
    
    subgraph "Inference Pipeline"
        MODEL_INIT["Model Initialization<br/>from supported_VLM"]
        DATA_LOAD["Dataset Loading<br/>TSV files, images"]
        GENERATE["generate_inner()<br/>VLM prediction"]
        OUTPUT["Raw Predictions<br/>.xlsx files"]
    end
    
    subgraph "Evaluation Pipeline"
        EXTRACT["Answer Extraction<br/>Exact match or LLM judge"]
        METRIC["Metric Calculation<br/>Accuracy, VQA scores"]
        RESULTS["Result Files<br/>.csv metrics"]
    end
    
    ENV --> RUN_PY
    CONFIG --> RUN_PY
    DATASET_CONFIG --> RUN_PY
    ARGS --> RUN_PY
    
    RUN_PY --> MODEL_INIT
    RUN_PY --> DATA_LOAD
    
    MODEL_INIT --> GENERATE
    DATA_LOAD --> GENERATE
    GENERATE --> OUTPUT
    
    OUTPUT --> EXTRACT
    EXTRACT --> METRIC
    METRIC --> RESULTS
```

**Workflow Stages:**

1. **Configuration Loading**: `run.py` reads API keys from `.env`, loads model registry from `vlmeval/config.py`, and dataset definitions from `vlmeval/utils/dataset_config.py`
2. **Model Initialization**: Instantiates VLM from `supported_VLM` dictionary based on `--model` argument
3. **Data Loading**: Automatically downloads and prepares benchmark data in TSV format with image references
4. **Inference**: Calls `generate_inner()` method for each VLM to produce predictions, saved as `.xlsx` files
5. **Evaluation**: Extracts answers (exact match or LLM-based) and calculates metrics, outputting `.csv` result files

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:64-111](), [VLMEvalKit/README.md:24]()

## Model Configuration

Before running evaluations, certain VLMs require additional configuration. All model configurations are centralized in `vlmeval/config.py` through the `supported_VLM` dictionary.

### Configuration Requirements by VLM Type

```mermaid
flowchart LR
    subgraph "No Configuration Required"
        API_MODELS["API Models<br/>GPT-4v, Gemini, Claude<br/>Qwen-VL-Plus/Max"]
        DIRECT_HF["Direct HF Models<br/>InternVL, Qwen2-VL<br/>MiniCPM-V, Ovis<br/>Phi-3-Vision"]
    end
    
    subgraph "Code Preparation Required"
        CODE_MODELS["InstructBLIP<br/>LLaVA<br/>MiniGPT-4<br/>mPLUG-Owl2<br/>OpenFlamingo-v2<br/>PandaGPT-13B<br/>TransCore-M"]
        REPOS["External Repositories<br/>LAVIS, LLaVA repo<br/>MiniGPT-4 repo, etc."]
    end
    
    subgraph "Weight Configuration Required"
        WEIGHT_MODELS["InstructBLIP<br/>LLaVA-v1-7B<br/>MiniGPT-4<br/>PandaGPT-13B"]
        WEIGHT_FILES["vlmeval/vlm/misc/<br/>Config files<br/>LLM paths, ckpt paths"]
    end
    
    API_MODELS --> RUN["run.py<br/>Ready to use"]
    DIRECT_HF --> RUN
    
    CODE_MODELS --> REPOS
    REPOS --> RUN
    
    WEIGHT_MODELS --> WEIGHT_FILES
    WEIGHT_FILES --> RUN
```

**Configuration Categories:**

1. **No Configuration (Direct Use)**: API models and most HuggingFace models marked with 🚅 in the README can be used immediately
2. **Code Preparation**: Models requiring external repository cloning and installation (InstructBLIP, LLaVA, MiniGPT-4, mPLUG-Owl2, OpenFlamingo-v2, PandaGPT-13B, TransCore-M)
3. **Manual Weight Configuration**: Models requiring weight paths in `vlmeval/vlm/misc` config files (InstructBLIP, LLaVA-v1-7B, MiniGPT-4, PandaGPT-13B)

The `supported_VLM` dictionary in `vlmeval/config.py` maps model names to their implementation classes. When running evaluations, use these exact model names as arguments to `run.py --model`.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:52-61](), [VLMEvalKit/README.md:54-55](), [VLMEvalKit/README.md:106-123]()

## Running Your First Evaluation

VLMEvalKit provides a unified script `run.py` for all evaluations. The script supports both single-GPU and multi-GPU execution patterns.

### run.py Command Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data` | `list[str]` | Required | Dataset names from `vlmeval/utils/dataset_config.py` |
| `--model` | `list[str]` | Required | VLM names from `supported_VLM` in `vlmeval/config.py` |
| `--mode` | `str` | `'all'` | `'all'` (infer + eval) or `'infer'` (inference only) |
| `--nproc` | `int` | `4` | Number of threads for OpenAI API calling |
| `--work-dir` | `str` | `'.'` | Directory to save evaluation results |
| `--nframe` | `int` | `8` | Number of frames to sample from videos (video benchmarks only) |
| `--pack` | `bool` | `False` | Ask all questions for a video in a single query |

### Execution Patterns

**Single-GPU Execution (Large Models):**

For very large VLMs (e.g., IDEFICS-80B-Instruct), use `python run.py` to instantiate a single VLM instance that may utilize multiple GPUs:

```bash
# Inference and evaluation on multiple benchmarks
python run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model idefics_80b_instruct --verbose

# Inference only (skip evaluation)
python run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model idefics_80b_instruct --verbose --mode infer
```

**Multi-GPU Execution (Parallel Inference):**

For smaller VLMs that fit in single GPU memory, use `torchrun` to instantiate one VLM instance per GPU for parallel inference:

```bash
# 8 GPU node: evaluate 3 models on 3 benchmarks
torchrun --nproc-per-node=8 run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model idefics_9b_instruct qwen_chat mPLUG-Owl2 --verbose

# 2 GPU node: evaluate single model
torchrun --nproc-per-node=2 run.py --data MME --model qwen_chat --verbose
```

**Video Benchmark Evaluation:**

Video benchmarks require additional parameters for frame sampling:

```bash
# Multi-GPU evaluation with 8 frames per video
torchrun --nproc-per-node=8 run.py --data MMBench-Video --model idefics2_8b --nframe 8

# API model with packed queries (all questions per video in one call)
python run.py --data MMBench-Video --model GPT4o --nframe 16 --pack
```

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:64-111]()

## Understanding Evaluation Results

VLMEvalKit generates structured output files in the working directory organized by model name. The evaluation process produces intermediate and final result files.

### Output Directory Structure

```
$YOUR_WORKING_DIRECTORY/
├── {model_name}/
│   ├── {dataset_name}_prediction.xlsx    # Raw VLM predictions
│   ├── {dataset_name}_extracted.xlsx     # Extracted answers
│   ├── {dataset_name}.csv                # Final metrics
│   └── ...
```

### File Types and Contents

| File Pattern | Content | Purpose |
|-------------|---------|---------|
| `*_prediction.xlsx` | Raw VLM output strings | Stores complete model responses before answer extraction |
| `*_extracted.xlsx` | Extracted answers | Parsed answers using exact matching or LLM judge |
| `*.csv` | Evaluation metrics | Final accuracy, VQA scores, and benchmark-specific metrics |

**Metrics in CSV Files:**

- **Multi-Choice Questions (MCQ)**: Accuracy percentage
- **Yes/No Questions**: Binary accuracy
- **VQA Tasks**: Task-specific metrics (e.g., ANLS for DocVQA, CIDEr for COCO Caption)
- **Caption Tasks**: LLM-based quality scores

Results are also printed to console as logs during evaluation. Final metrics from all evaluated models are automatically submitted to the [OpenVLM Leaderboard](https://huggingface.co/spaces/opencompass/open_vlm_leaderboard) if configured.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:110-111](), [VLMEvalKit/README.md:49]()

## Advanced: Deploying a Local Judge LLM

By default, VLMEvalKit uses OpenAI's GPT models as judge LLMs for answer extraction. You can deploy a local judge LLM using [LMDeploy](https://github.com/InternLM/lmdeploy) to reduce API costs and improve privacy.

### Local Judge LLM Deployment Process

```mermaid
flowchart TB
    subgraph "Deployment Setup"
        INSTALL["pip install lmdeploy openai"]
        DEPLOY["lmdeploy serve api_server<br/>internlm/internlm2-chat-1_8b<br/>--server-port 23333"]
        GET_NAME["Get model name<br/>via OpenAI client"]
    end
    
    subgraph "Environment Configuration"
        SET_ENV["Set environment variables:<br/>OPENAI_API_KEY=sk-123456<br/>OPENAI_API_BASE=http://0.0.0.0:23333/v1/chat/completions<br/>LOCAL_LLM=model_name"]
    end
    
    subgraph "Evaluation with Local Judge"
        RUN_EVAL["run.py<br/>--data --model"]
        JUDGE_CALL["Answer extraction<br/>calls local LLM"]
        RESULTS["Evaluation results<br/>using local judge"]
    end
    
    INSTALL --> DEPLOY
    DEPLOY --> GET_NAME
    GET_NAME --> SET_ENV
    SET_ENV --> RUN_EVAL
    RUN_EVAL --> JUDGE_CALL
    JUDGE_CALL --> RESULTS
```

**Step-by-Step Configuration:**

1. **Install Dependencies:**
   ```bash
   pip install lmdeploy openai
   ```

2. **Deploy Local Judge LLM:**
   ```bash
   lmdeploy serve api_server internlm/internlm2-chat-1_8b --server-port 23333
   ```
   LMDeploy automatically downloads the model from HuggingFace.

3. **Retrieve Model Name:**
   The registered model name must be obtained programmatically:
   ```python
   from openai import OpenAI
   client = OpenAI(api_key='sk-123456', base_url="http://0.0.0.0:23333/v1")
   model_name = client.models.list().data[0].id
   ```

4. **Configure Environment Variables:**
   Add to `.env` file or set as environment variables:
   ```bash
   OPENAI_API_KEY=sk-123456
   OPENAI_API_BASE=http://0.0.0.0:23333/v1/chat/completions
   LOCAL_LLM=<model_name_from_step_3>
   ```

5. **Run Evaluation with Local Judge:**
   Use standard `run.py` commands; VLMEvalKit will automatically use the local judge LLM.

### GPU Isolation for Judge and Evaluation

To separate judge LLM and evaluation VLM on different GPUs:

```bash
# Judge LLM on GPU 0
CUDA_VISIBLE_DEVICES=0 lmdeploy serve api_server internlm/internlm2-chat-1_8b --server-port 23333

# Evaluation VLM on GPUs 1-3
CUDA_VISIBLE_DEVICES=1,2,3 torchrun --nproc-per-node=3 run.py --data HallusionBench --model qwen_chat --verbose
```

**Important Considerations:**

- Local judge LLMs must be capable of following extraction instructions accurately; failures may occur with weaker models
- Any OpenAI-compatible API deployment framework can be used (not limited to LMDeploy)
- Quantized models and private models are supported via LMDeploy configuration

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:112-153]()

## Demo: Programmatic VLM Usage

VLMEvalKit models can be used programmatically outside the evaluation framework. All VLMs registered in `supported_VLM` expose a unified `generate()` interface:

```python
from vlmeval.config import supported_VLM

# Initialize model from registry
model = supported_VLM['idefics_9b_instruct']()

# Single image inference
ret = model.generate(['assets/apple.jpg', 'What is in this image?'])
print(ret)  # Output: "The image features a red apple with a leaf on it."

# Multiple image inference (models marked with 🎞️)
ret = model.generate(['assets/apple.jpg', 'assets/apple.jpg', 
                      'How many apples are there in the provided images?'])
print(ret)  # Output: "There are two apples in the provided images."
```

This programmatic interface is documented in [VLMEvalKit/README.md:144-154]() and demonstrates the `generate()` method that accepts a list containing image paths followed by a text prompt.

Sources: [VLMEvalKit/README.md:144-154]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)
- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)

</details>



## Purpose and Scope

This page documents the internal architecture of the VLMEvalKit framework, explaining its core design patterns, component interfaces, and evaluation pipeline. VLMEvalKit is structured around a **factory pattern with a unified model interface**, enabling one-command evaluation of diverse Vision-Language Models (VLMs) across multiple benchmarks.

For getting started with VLMEvalKit, see [Getting Started](#3.1). For information about specific supported models and benchmarks, see [Supported Models](#3.3) and [Supported Benchmarks](#3.4). For implementation details of custom models or benchmarks, see [Development Guide](#3.5).

**Sources:** [VLMEvalKit/README.md:24](), [VLMEvalKit/docs/en/advanced_guides/Development.md:1-11]()

---

## Core Design Philosophy

VLMEvalKit implements three fundamental design principles:

1. **Factory Pattern with Centralized Registry**: All VLMs are registered in a central `supported_VLM` dictionary, enabling dynamic model instantiation without code modification.

2. **Unified Model Interface**: All VLMs implement a single required method `generate_inner()`, abstracting away model-specific implementation details.

3. **Generation-Based Evaluation**: All models are evaluated using text generation (rather than probability-based methods), with optional LLM-based answer extraction for open-ended responses.

**Sources:** [VLMEvalKit/README.md:24](), [VLMEvalKit/README.md:175-184]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Entry Point"
        RUNPY["run.py<br/>Main Orchestrator"]
    end
    
    subgraph "Model Layer"
        CONFIG["vlmeval/config.py<br/>supported_VLM Registry"]
        API["API Models<br/>(GPT-4v, Gemini, Claude)"]
        LOCAL["PyTorch Models<br/>(LLaVA, Qwen, InternVL)"]
        INTERFACE["generate_inner()<br/>Unified Interface"]
    end
    
    subgraph "Dataset Layer"
        IMAGEBASE["ImageBaseDataset<br/>vlmeval/dataset/image_base.py"]
        DATASETS["Concrete Datasets<br/>(MMBench, MMMU, etc.)"]
        TSV["TSV Files<br/>$LMUData"]
    end
    
    subgraph "Evaluation Pipeline"
        LOADER["Data Loader<br/>build_prompt()"]
        INFERENCE["Inference Engine<br/>Model Predictions"]
        EXTRACTOR["Answer Extractor<br/>Exact Match / LLM Judge"]
        METRICS["Metric Calculator<br/>evaluate()"]
    end
    
    subgraph "Output"
        XLSX["Results XLSX Files"]
        RESULTS["Metrics Dict / DataFrame"]
    end
    
    RUNPY --> CONFIG
    CONFIG --> API
    CONFIG --> LOCAL
    API --> INTERFACE
    LOCAL --> INTERFACE
    
    RUNPY --> DATASETS
    DATASETS --> IMAGEBASE
    IMAGEBASE --> TSV
    
    DATASETS --> LOADER
    LOADER --> INFERENCE
    INTERFACE --> INFERENCE
    INFERENCE --> EXTRACTOR
    EXTRACTOR --> METRICS
    
    METRICS --> XLSX
    METRICS --> RESULTS
```

**Diagram: VLMEvalKit High-Level Architecture**

The architecture separates concerns into distinct layers: model abstraction, dataset management, and evaluation pipeline. The `run.py` script orchestrates the entire flow by coordinating between the model registry and dataset classes.

**Sources:** [VLMEvalKit/README.md:24](), [VLMEvalKit/docs/en/advanced_guides/Development.md:1-11]()

---

## Model Registry and Factory Pattern

VLMEvalKit uses a **centralized registry pattern** to manage all supported models through the `supported_VLM` dictionary defined in `vlmeval/config.py`.

```mermaid
graph LR
    subgraph "Model Registration"
        CONFIG["vlmeval/config.py<br/>supported_VLM = {}"]
    end
    
    subgraph "Model Classes"
        IDEFICS["IDEFICS<br/>vlmeval/vlm/idefics.py"]
        LLAVA["LLaVA<br/>vlmeval/vlm/llava.py"]
        QWEN["Qwen-VL<br/>vlmeval/vlm/qwen_vl.py"]
        GPT4V["GPT4V<br/>vlmeval/vlm/gpt.py"]
        GEMINI["Gemini<br/>vlmeval/vlm/gemini.py"]
    end
    
    subgraph "Runtime Usage"
        RUNPY["run.py"]
        INSTANTIATE["model = supported_VLM[name]()"]
        INFERENCE["model.generate()"]
    end
    
    IDEFICS --> CONFIG
    LLAVA --> CONFIG
    QWEN --> CONFIG
    GPT4V --> CONFIG
    GEMINI --> CONFIG
    
    CONFIG --> RUNPY
    RUNPY --> INSTANTIATE
    INSTANTIATE --> INFERENCE
```

**Diagram: Model Registry Pattern Flow**

### Registry Usage

The registry enables dynamic model instantiation without modifying the core evaluation code:

```python
# Example from VLMEvalKit/README.md:144-154
from vlmeval.config import supported_VLM
model = supported_VLM['idefics_9b_instruct']()
# Forward Single Image
ret = model.generate(['assets/apple.jpg', 'What is in this image?'])
# Forward Multiple Images
ret = model.generate(['assets/apple.jpg', 'assets/apple.jpg', 'How many apples are there?'])
```

### Model Categories

VLMEvalKit supports two primary model categories:

| Category | Description | Examples | Location |
|----------|-------------|----------|----------|
| **API Models** | Proprietary models accessed via REST APIs | GPT-4v, Gemini, Claude | `vlmeval/vlm/gpt.py`, `vlmeval/vlm/gemini.py` |
| **PyTorch Models** | Open-source models loaded locally | LLaVA, Qwen-VL, InternVL | `vlmeval/vlm/llava.py`, `vlmeval/vlm/qwen_vl.py` |

**Sources:** [VLMEvalKit/README.md:99-122](), [VLMEvalKit/README.md:144-154]()

---

## Unified Model Interface

All VLMs in VLMEvalKit implement a standardized interface centered around the `generate_inner()` method.

### Core Interface Specification

```mermaid
graph TB
    subgraph "Required Method"
        GEN["generate_inner(msgs, dataset=None)<br/>Returns: str"]
    end
    
    subgraph "Optional Methods"
        CUSTOM["use_custom_prompt(dataset)<br/>Returns: bool"]
        BUILD["build_prompt(line, dataset=None)<br/>Returns: list[dict]"]
        CHAT["chat_inner(message, dataset)<br/>Returns: str"]
    end
    
    subgraph "Message Format"
        MSG["msgs = [<br/>  {type: 'image', value: path},<br/>  {type: 'text', value: prompt}<br/>]"]
    end
    
    MSG --> GEN
    GEN --> CUSTOM
    CUSTOM --> BUILD
    GEN --> CHAT
```

**Diagram: Unified Model Interface Structure**

### Message Format Specification

The `generate_inner()` method accepts multi-modal messages as a list of dictionaries:

| Field | Type | Values | Description |
|-------|------|--------|-------------|
| `type` | string | `"image"` or `"text"` | Message type identifier |
| `value` | string | Image path/URL or text content | Message content |

**Examples of message formats:**

```python
# Single image with question
msg1 = [
    dict(type='image', value='assets/apple.jpg'),
    dict(type='text', value='What is in this image?')
]

# Multiple images (interleaved)
msg2 = [
    dict(type='image', value='https://example.com/img1.jpg'),
    dict(type='image', value='https://example.com/img2.jpg'),
    dict(type='text', value='How many apples are there in these images?')
]

# Simplified string format (auto-converted)
msg3 = ['assets/apple.jpg', 'What is in this image?']
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:62-97]()

### Optional Methods

#### Custom Prompt Support

Models can implement custom prompt building for specific benchmarks:

- **`use_custom_prompt(dataset)`**: Returns `True` if the model uses custom prompts for the given dataset.
- **`build_prompt(line, dataset=None)`**: Constructs a custom multi-modal message from a data sample `line`.

#### Multi-Turn Chat Support

Models can support conversational evaluation by implementing:

- **`chat_inner(message, dataset)`**: Processes a chat history and returns the assistant's response.

**Chat message format:**

```python
message = [
    dict(role='user', content=msg1),
    dict(role='assistant', content=msg2),
    dict(role='user', content=msg3),
    # ... alternating roles, ending with 'user'
]
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:99-126]()

### Interleave Support

Models declare their interleave capability via the `INTERLEAVE` class attribute:

- **`INTERLEAVE = True`**: Model supports arbitrarily interleaved images and texts.
- **`INTERLEAVE = False`**: Model only processes the first image with concatenated text. Uses `self.message_to_promptimg(message, dataset=dataset)` to extract prompt and first image.

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:70]()

---

## Dataset Architecture

VLMEvalKit organizes benchmarks as dataset classes inheriting from `ImageBaseDataset` in `vlmeval/dataset/image_base.py`.

```mermaid
graph TB
    subgraph "Base Class"
        IMAGEBASE["ImageBaseDataset<br/>vlmeval/dataset/image_base.py"]
        BASEMETHODS["TYPE<br/>DATASET_URL<br/>DATASET_MD5<br/>build_prompt(line)<br/>evaluate(eval_file, **kwargs)"]
    end
    
    subgraph "Concrete Dataset Classes"
        MCQ["ImageMCQDataset<br/>Multi-Choice Questions"]
        VQA["ImageVQADataset<br/>Visual Question Answering"]
        YN["ImageYNDataset<br/>Yes/No Questions"]
        CUSTOM["Custom Datasets<br/>(MMBench, MMMU, etc.)"]
    end
    
    subgraph "Data Storage"
        TSV["TSV Files<br/>$LMUData directory"]
        FIELDS["index, image, question,<br/>answer, category, etc."]
    end
    
    IMAGEBASE --> BASEMETHODS
    BASEMETHODS --> MCQ
    BASEMETHODS --> VQA
    BASEMETHODS --> YN
    BASEMETHODS --> CUSTOM
    
    MCQ --> TSV
    VQA --> TSV
    YN --> TSV
    CUSTOM --> TSV
    TSV --> FIELDS
```

**Diagram: Dataset Class Hierarchy**

### Required Methods

Each dataset class must implement two core methods:

#### 1. `build_prompt(self, line)`

**Purpose**: Constructs a multi-modal message from a data sample.

**Input**: `line` - either an integer (sample index) or `pd.Series` (raw sample data)

**Output**: Multi-modal message list in format `[dict(type='image', value=path), dict(type='text', value=prompt)]`

**Example implementation pattern:**

```python
def build_prompt(self, line):
    if isinstance(line, int):
        line = self.data.iloc[line]
    
    image_path = decode_base64_to_image_file(line['image'])
    question = line['question']
    
    return [
        dict(type='image', value=image_path),
        dict(type='text', value=question)
    ]
```

#### 2. `evaluate(self, eval_file, **judge_kwargs)`

**Purpose**: Calculates benchmark metrics from model predictions.

**Input**: 
- `eval_file` - path to XLSX file with model predictions (format: `{model_name}_{dataset}.xlsx`)
- `judge_kwargs` - dictionary of evaluation parameters (judge model name, API threads, etc.)

**Output**: `dict` or `pd.DataFrame` containing calculated metrics

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:7-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:49-56]()

### TSV File Structure

All benchmarks are stored as TSV files with the following mandatory fields:

| Field | Type | Description |
|-------|------|-------------|
| `index` | Integer | Unique sample identifier |
| `image` | Base64 string | Encoded image data |
| `question` | String | Question text |
| `answer` | String | Ground truth answer (not required for test split) |

**Optional fields**: `hint`, `multi-choice options`, `category`, `l2-category`, `split`, `image_path`

**Data location**: TSV files are automatically downloaded to `$LMUData` (default: `$HOME/LMUData`) from `DATASET_URL`.

**Encoding/Decoding APIs** (from `vlmeval/smp/vlm.py`):
- Encoding: `encode_image_to_base64()`, `encode_image_file_to_base64()`
- Decoding: `decode_base64_to_image()`, `decode_base64_to_image_file()`

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:14-45]()

---

## Evaluation Pipeline

The evaluation pipeline orchestrates the flow from data loading through inference to metric calculation.

```mermaid
sequenceDiagram
    participant RUNPY as run.py
    participant CONFIG as supported_VLM
    participant MODEL as VLM Instance
    participant DATASET as Dataset Class
    participant TSV as TSV Data
    participant EXTRACTOR as Answer Extractor
    participant JUDGE as Judge LLM
    participant METRICS as evaluate()
    
    RUNPY->>CONFIG: Load model registry
    RUNPY->>CONFIG: model = supported_VLM[name]()
    CONFIG->>MODEL: Instantiate VLM
    
    RUNPY->>DATASET: Initialize dataset
    DATASET->>TSV: Load from $LMUData
    
    loop For each sample
        DATASET->>DATASET: line = data.iloc[i]
        DATASET->>DATASET: msg = build_prompt(line)
        RUNPY->>MODEL: prediction = generate_inner(msg)
        RUNPY->>RUNPY: Save to XLSX
    end
    
    RUNPY->>EXTRACTOR: Process predictions
    
    alt Exact Matching
        EXTRACTOR->>EXTRACTOR: Find "A", "B", "Yes", "No"
    else LLM-based Extraction
        EXTRACTOR->>JUDGE: Extract answer with LLM
        JUDGE->>EXTRACTOR: Extracted answer
    end
    
    RUNPY->>DATASET: evaluate(eval_file, **judge_kwargs)
    DATASET->>METRICS: Calculate metrics
    METRICS->>RUNPY: Return results (dict/DataFrame)
```

**Diagram: Complete Evaluation Pipeline Sequence**

### Pipeline Stages

#### Stage 1: Model Initialization

The pipeline begins by instantiating the VLM from the registry:

```python
from vlmeval.config import supported_VLM
model = supported_VLM[model_name]()
```

#### Stage 2: Data Loading

Dataset classes automatically download and load TSV files:

1. Check if file exists in `$LMUData` directory
2. If not present, download from `DATASET_URL`
3. Verify MD5 checksum using `DATASET_MD5`
4. Load into `pd.DataFrame`

#### Stage 3: Inference Loop

For each sample in the dataset:

1. Call `dataset.build_prompt(line)` to construct multi-modal message
2. Pass message to `model.generate_inner(msgs, dataset=dataset_name)`
3. Store prediction with sample index, question, answer, category
4. Write to XLSX file: `{model_name}_{dataset}.xlsx`

#### Stage 4: Answer Extraction

VLMEvalKit supports two extraction methods (configured via judge LLM key presence):

**Exact Matching** (default, no judge LLM):
- Search for specific patterns: "Yes", "No", "A", "B", "C", "D", etc.
- Applicable only to Yes/No and Multi-Choice questions

**LLM-based Extraction** (when judge LLM configured):
- Use GPT or other LLM to parse open-ended responses
- Extract structured answers from free-form text
- Applicable to VQA, caption, and other generative tasks

#### Stage 5: Metric Calculation

Dataset's `evaluate()` method computes final metrics:

1. Load predictions from XLSX file using `load(eval_file)`
2. Compare predictions with ground truth answers
3. Calculate accuracy, scores, or other metrics
4. Return results as `dict` or `pd.DataFrame`

**Sources:** [VLMEvalKit/README.md:24](), [VLMEvalKit/README.md:90](), [VLMEvalKit/docs/en/advanced_guides/Development.md:54-56]()

---

## Answer Extraction Methods

VLMEvalKit provides two complementary answer extraction strategies to handle different question types.

```mermaid
graph TB
    subgraph "Raw Model Output"
        OUTPUT["VLM Prediction String"]
    end
    
    subgraph "Extraction Strategy Selection"
        JUDGE_CHECK{Judge LLM<br/>Configured?}
    end
    
    subgraph "Exact Matching Mode"
        EXACT["Pattern Matching"]
        PATTERNS["Search for:<br/>- 'Yes', 'No'<br/>- 'A', 'B', 'C', 'D'<br/>- Specific keywords"]
        EXACT_RESULT["Extracted Answer"]
    end
    
    subgraph "LLM-based Extraction"
        LLM_JUDGE["Judge LLM<br/>(GPT-4, etc.)"]
        LLM_PROMPT["Extraction Prompt"]
        LLM_RESULT["Parsed Answer"]
    end
    
    OUTPUT --> JUDGE_CHECK
    
    JUDGE_CHECK -->|No| EXACT
    EXACT --> PATTERNS
    PATTERNS --> EXACT_RESULT
    
    JUDGE_CHECK -->|Yes| LLM_JUDGE
    LLM_JUDGE --> LLM_PROMPT
    LLM_PROMPT --> LLM_RESULT
```

**Diagram: Answer Extraction Strategy Selection**

### Exact Matching Mode

**Applicability**: Multi-Choice Questions (MCQ) and Yes/No Questions

**Algorithm**:
1. Search prediction string for exact matches: `"Yes"`, `"No"`, `"A"`, `"B"`, `"C"`, `"D"`
2. Return first match found
3. If no match, mark as incorrect or unanswered

**Advantages**:
- No external API dependency
- Deterministic results
- Zero cost
- Fast processing

**Limitations**:
- Cannot handle VQA or caption tasks
- Requires structured responses from VLM
- May miss valid answers with different formatting

### LLM-Based Extraction

**Applicability**: All question types (VQA, Caption, Open-ended)

**Algorithm**:
1. Construct extraction prompt including:
   - Original question
   - Ground truth format/examples
   - VLM prediction
2. Send to judge LLM (configured via `judge_kwargs`)
3. Parse LLM's extracted answer
4. Compare with ground truth

**Configuration via `judge_kwargs`**:

| Parameter | Description |
|-----------|-------------|
| `judge` | Judge LLM model name (e.g., `"gpt-4-turbo"`) |
| `nproc` | Number of parallel API threads |
| Other | Model-specific parameters |

**Advantages**:
- Handles open-ended responses
- Flexible parsing of free-form text
- Captures semantic equivalence

**Limitations**:
- Requires API access (cost, rate limits)
- Non-deterministic results
- Slower than exact matching

**Sources:** [VLMEvalKit/README.md:90](), [VLMEvalKit/docs/en/advanced_guides/Development.md:10-11]()

---

## Integration Points

### Model Integration

To integrate a new VLM into VLMEvalKit, developers must:

1. **Create model class** in `vlmeval/vlm/` directory
2. **Implement `generate_inner()`** method (mandatory)
3. **Register in `supported_VLM`** dictionary in `vlmeval/config.py`
4. **Optionally implement**:
   - `use_custom_prompt(dataset)` and `build_prompt(line, dataset)`
   - `chat_inner(message, dataset)` for multi-turn support
   - Set `INTERLEAVE = True/False` attribute

**Example model registration pattern:**

```python
# In vlmeval/config.py
from vlmeval.vlm.my_model import MyModel

supported_VLM = {
    'my_model_7b': lambda: MyModel(model_path='path/to/7b'),
    'my_model_13b': lambda: MyModel(model_path='path/to/13b'),
    # ... other models
}
```

For detailed implementation guidance, see [Integrating New VLMs](#3.5.2).

### Benchmark Integration

To add a new benchmark:

1. **Prepare TSV file** with mandatory fields (`index`, `image`, `question`, `answer`)
2. **Create dataset class** inheriting from `ImageBaseDataset`
3. **Define class attributes**: `TYPE`, `DATASET_URL`, `DATASET_MD5`
4. **Implement `build_prompt()`** to construct multi-modal messages
5. **Implement `evaluate()`** to calculate metrics
6. **Register dataset** for use with `run.py`

For detailed implementation guidance, see [Implementing Custom Benchmarks](#3.5.1).

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:1-145]()

---

## Configuration Management

### Model Configuration

Model-specific settings are managed in two locations:

| Location | Purpose |
|----------|---------|
| `vlmeval/config.py` | Model registry and instantiation parameters |
| `vlmeval/vlm/misc/` | Model-specific configurations (paths, hyperparameters) |

### Dataset Configuration

Dataset settings are defined within dataset classes:

- `TYPE`: Dataset category (e.g., `"MCQ"`, `"VQA"`)
- `DATASET_URL`: Download URL for TSV file
- `DATASET_MD5`: Checksum for data integrity verification

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LMUData` | `$HOME/LMUData` | Directory for dataset storage |

For API key configuration, see [API Keys and Credentials](#4.2).

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:14-17](), [VLMEvalKit/docs/en/advanced_guides/Development.md:54]()

---

## Design Trade-offs

### Generation-Based Evaluation

**Decision**: All models use generation rather than probability-based evaluation.

**Rationale**:
- Unified evaluation across all model types (API and local)
- Matches real-world deployment scenarios
- Simplifies implementation for model developers

**Trade-off**: May not reproduce exact scores from papers that use perplexity-based evaluation (e.g., SEEDBench).

### Unified Prompt Template

**Decision**: Use same prompt template across all VLMs by default for a given benchmark.

**Rationale**:
- Fair comparison across models
- Simplified evaluation workflow
- Reproducible results

**Trade-off**: May not optimize for model-specific prompt engineering. Mitigated by supporting custom prompts via `use_custom_prompt()` and `build_prompt()`.

**Sources:** [VLMEvalKit/README.md:180-185]()

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)

</details>



This page documents the 80+ vision-language models (VLMs) supported by VLMEvalKit for evaluation. It covers model categories, capabilities, version requirements, and the model registry system that enables one-command evaluation across diverse architectures.

For information about integrating new VLMs into the framework, see [Integrating New VLMs](#3.5.2). For details on how models are evaluated on benchmarks, see [Evaluation Methods](#3.6).

## Model Categories

VLMEvalKit supports two primary categories of models based on their deployment method: proprietary API-based models and open-source PyTorch/HuggingFace models. The framework abstracts these differences through a unified interface, allowing identical evaluation workflows regardless of model type.

### API Models

API models are proprietary vision-language models accessed through vendor APIs. These models require API credentials but do not need local GPU resources for inference. VLMEvalKit currently supports 20+ API models.

| Provider | Models | Capabilities |
|----------|--------|--------------|
| OpenAI | GPT-4v (20231106, 20240409), GPT-4o, GPT-4o-Mini | 🎞️🚅 |
| Google | Gemini-1.0-Pro, Gemini-1.5-Pro | 🎞️🚅 |
| Anthropic | Claude3-[Haiku/Sonnet/Opus], Claude3.5-Sonnet | 🎞️🚅 |
| Alibaba | Qwen-VL-Plus, Qwen-VL-Max | 🎞️🚅 |
| Reka AI | Reka-[Edge/Flash/Core] | 🚅 |
| Zhipu AI | GLM-4v | 🚅 |
| StepFun | Step-1V | 🎞️🚅 |
| Tencent | Hunyuan-Vision | 🎞️🚅 |
| 01.AI | Yi-Vision | 🎞️🚅 |
| CloudWalk | CongRong | 🎞️🚅 |
| vivo | BlueLM-V | 🎞️🚅 |

**Legend:**
- 🎞️: Supports multiple images as inputs
- 🚅: Works without additional configuration
- 🎬: Supports video as inputs

API models are registered in the model registry and accessed identically to local models, with the framework handling API authentication and rate limiting internally.

Sources: [VLMEvalKit/README.md:99-105]()

### PyTorch and HuggingFace Models

PyTorch/HuggingFace models are open-source implementations that run locally on GPU hardware. VLMEvalKit supports 60+ models from this category, spanning various architectures and parameter scales.

**Major Model Families:**

| Family | Models | Capabilities |
|--------|--------|--------------|
| LLaVA Series | LLaVA-[v1-7B/v1.5-7B/v1.5-13B], LLaVA-NeXT, LLaVA-Next-Qwen-32B | 🚅🎞️ |
| InternVL Series | InternVL-Chat-[V1-1/V1-2/V1-5/V2], Mini-InternVL-Chat-[2B/4B]-V1-5 | 🚅🎞️ |
| Qwen Series | Qwen-VL, Qwen-VL-Chat, Qwen2-VL-[2B/7B] | 🚅🎞️ |
| MiniCPM Series | MiniCPM-[V1/V2/V2.5/V2.6] | 🚅🎞️ |
| CogVLM Series | CogVLM-Chat, CogVLM-Llama3, CogVLM-Grounding-Generalist | 🚅 |
| IDEFICS Series | IDEFICS-[9B/80B/v2-8B/v3-8B]-Instruct | 🚅🎞️ |
| InstructBLIP | InstructBLIP-[7B/13B] | - |
| MiniGPT-4 | MiniGPT-4-[v1-7B/v1-13B/v2-7B] | - |
| mPLUG-Owl | mPLUG-Owl[2/3] | 🎞️ |
| DeepSeek | DeepSeek-VL | 🎞️ |
| Yi-VL | Yi-VL-[6B/34B] | - |
| Phi-3 | Phi-3-Vision, Phi-3.5-Vision | 🚅🎞️ |
| GLM | GLM-4v-9B | 🚅 |
| Cambrian | Cambrian-[8B/13B/34B] | - |
| VILA | VILA1.5-[3B/8B/13B/40B] | 🎞️ |
| Ovis | Ovis[1.5-Llama3-8B/1.5-Gemma2-9B/1.6-Gemma2-9B] | 🚅🎞️ |
| Mantis | Mantis-8B-[siglip-llama3/clip-llama3/Idefics2/Fuyu] | 🎞️ |
| Llama-3.2 | Llama-3.2-[11B/90B]-Vision-Instruct | 🚅 |

**Video Understanding Models:**

| Model | Capabilities |
|-------|--------------|
| Video-LLaVA-7B-HF | 🎬 |
| Video-ChatGPT | 🎬 |
| Chat-UniVi-7B[-v1.5] | 🎬 |
| LLaMA-VID-7B | 🎬 |
| VideoChat2-HD | 🎬 |
| PLLaVA-[7B/13B/34B] | 🎬 |

**Additional Supported Models:**

The framework also supports: OpenFlamingo-v2, PandaGPT-13B, VisualGLM-6B, InternLM-XComposer-[1/2/2.5], ShareGPT4V-[7B/13B], TransCore-M, ShareCaptioner, Monkey/Monkey-Chat, EMU2-Chat, MMAlaya, OmniLMM-12B, Bunny-Llama3, XVERSE-V-13B, PaliGemma-3B, 360VL-70B, WeMM, Chameleon-[7B/30B], Llama-3-MixSenseV1_1, Parrot-7B, OmChat-v2.0-13B, RBDash_72b, xgen-mm-phi3-[interleave/dpo]-r-v1.5, SliME-[7b/8b/13b], Eagle-X4-[8B/13B], Eagle-X5-[7B/13B/34B], Moondream[1/2]-1.8B, XinYuan-VL-2B-Instruct.

Sources: [VLMEvalKit/README.md:106-123]()

## Model Registry System

VLMEvalKit uses a centralized model registry pattern to manage model instantiation and provide a unified access interface.

```mermaid
graph TB
    subgraph "Model Registry System"
        CONFIG["vlmeval/config.py<br/>supported_VLM dict"]
        
        subgraph "API Model Implementations"
            GPT4["GPT4Wrapper"]
            GEMINI["GeminiWrapper"]
            CLAUDE["ClaudeWrapper"]
            QWEN["QwenVLAPI"]
        end
        
        subgraph "PyTorch Model Implementations"
            LLAVA["LLaVA"]
            INTERNVL["InternVLChat"]
            QWEN_LOCAL["QwenVL"]
            MINICPM["MiniCPM_V"]
        end
        
        subgraph "Unified Interface"
            GENERATE["generate_inner()<br/>method"]
        end
        
        USER["User Code"]
    end
    
    CONFIG -->|"registers"| GPT4
    CONFIG -->|"registers"| GEMINI
    CONFIG -->|"registers"| CLAUDE
    CONFIG -->|"registers"| QWEN
    CONFIG -->|"registers"| LLAVA
    CONFIG -->|"registers"| INTERNVL
    CONFIG -->|"registers"| QWEN_LOCAL
    CONFIG -->|"registers"| MINICPM
    
    GPT4 -->|"implements"| GENERATE
    GEMINI -->|"implements"| GENERATE
    CLAUDE -->|"implements"| GENERATE
    QWEN -->|"implements"| GENERATE
    LLAVA -->|"implements"| GENERATE
    INTERNVL -->|"implements"| GENERATE
    QWEN_LOCAL -->|"implements"| GENERATE
    MINICPM -->|"implements"| GENERATE
    
    USER -->|"imports"| CONFIG
    USER -->|"calls"| GENERATE
```

**Model Registration and Access**

Models are accessed through the `supported_VLM` dictionary imported from `vlmeval/config.py`. Each model is registered with a string identifier that maps to its implementation class.

**Example Usage:**

```python
from vlmeval.config import supported_VLM

# Instantiate a model by its registry key
model = supported_VLM['idefics_9b_instruct']()

# Forward single image
ret = model.generate(['assets/apple.jpg', 'What is in this image?'])
print(ret)  # The image features a red apple with a leaf on it.

# Forward multiple images (for models with 🎞️ capability)
ret = model.generate(['assets/apple.jpg', 'assets/apple.jpg', 
                      'How many apples are there in the provided images?'])
print(ret)  # There are two apples in the provided images.
```

The `generate()` method internally calls `generate_inner()`, which each model implementation must provide. This design allows VLMEvalKit to treat all models uniformly during evaluation, regardless of their underlying architecture or deployment method.

Sources: [VLMEvalKit/README.md:144-154]()

## Version Compatibility Requirements

Different VLMs require specific versions of the `transformers` library due to API changes and model-specific dependencies. VLMEvalKit provides detailed compatibility matrices to ensure successful model execution.

### Transformers Version Requirements

| Transformers Version | Compatible Models |
|---------------------|-------------------|
| `4.33.0` | Qwen series, Monkey series, InternLM-XComposer Series, mPLUG-Owl2, OpenFlamingo v2, IDEFICS series, VisualGLM, MMAlaya, ShareCaptioner, MiniGPT-4 series, InstructBLIP series, PandaGPT, VXVERSE |
| `4.36.2` | Moondream1 |
| `4.37.0` | LLaVA series, ShareGPT4V series, TransCore-M, LLaVA (XTuner), CogVLM Series, EMU2 Series, Yi-VL Series, MiniCPM-[V1/V2], OmniLMM-12B, DeepSeek-VL series, InternVL series, Cambrian Series, VILA Series, Llama-3-MixSenseV1_1, Parrot-7B, PLLaVA Series |
| `4.40.0` | IDEFICS2, Bunny-Llama3, MiniCPM-Llama3-V2.5, 360VL-70B, Phi-3-Vision, WeMM |
| `4.44.0` | Moondream2 |
| `latest` | LLaVA-Next series, PaliGemma-3B, Chameleon series, Video-LLaVA-7B-HF, Ovis series, Mantis series, MiniCPM-V2.6, OmChat-v2.0-13B-sinlge-beta, Idefics-3, GLM-4v-9B, VideoChat2-HD, RBDash_72b, Llama-3.2 series |

### TorchVision Version Requirements

| TorchVision Version | Compatible Models |
|--------------------|-------------------|
| `>=0.16` | Moondream series |

**Version Management Strategy:**

The recommended approach for managing multiple transformers versions is to create separate conda environments for each version group:

```bash
# Environment for transformers 4.33.0 models
conda create -n vlm_env_433 python=3.10
conda activate vlm_env_433
pip install transformers==4.33.0

# Environment for transformers 4.40.0 models
conda create -n vlm_env_440 python=3.10
conda activate vlm_env_440
pip install transformers==4.40.0
```

Sources: [VLMEvalKit/README.md:130-143]()

## Model Capability Matrix

Models in VLMEvalKit have varying capabilities that affect which benchmarks they can be evaluated on and how inputs are processed.

```mermaid
graph LR
    subgraph "Input Modalities"
        SINGLE["Single Image"]
        MULTI["Multiple Images 🎞️"]
        VIDEO["Video 🎬"]
    end
    
    subgraph "Model Categories"
        NO_CONFIG["Zero-Config 🚅"]
        NEED_CONFIG["Requires Config"]
    end
    
    subgraph "API Models"
        API_MULTI["20+ models<br/>Most support 🎞️🚅"]
    end
    
    subgraph "PyTorch Models"
        PY_SINGLE["Basic models<br/>Single image only"]
        PY_MULTI["Advanced models<br/>🎞️ support"]
        PY_VIDEO["Video models<br/>🎬 support"]
    end
    
    SINGLE --> PY_SINGLE
    SINGLE --> PY_MULTI
    SINGLE --> PY_VIDEO
    SINGLE --> API_MULTI
    
    MULTI --> PY_MULTI
    MULTI --> PY_VIDEO
    MULTI --> API_MULTI
    
    VIDEO --> PY_VIDEO
    
    NO_CONFIG -.->|"60+ models"| API_MULTI
    NO_CONFIG -.->|"40+ models"| PY_MULTI
    NO_CONFIG -.->|"Some"| PY_VIDEO
    
    NEED_CONFIG -.->|"20+ models"| PY_SINGLE
```

**Capability Symbols:**

- **🚅 Zero-Configuration**: Models that work without additional configuration or manual setup. These can be instantiated and used immediately after environment setup.

- **🎞️ Multi-Image Support**: Models that can process multiple images in a single forward pass. This is required for benchmarks like MMT-Bench, BLINK, CORE_MM, and others marked with MTI (Multiple Images).

- **🎬 Video Support**: Models that can process video inputs. Required for video understanding benchmarks like MMBench-Video, Video-MME, and MVBench.

**Model Selection Criteria:**

When selecting a model for evaluation, consider:

1. **Benchmark Requirements**: Multi-image benchmarks require 🎞️ models; video benchmarks require 🎬 models
2. **Configuration Overhead**: 🚅 models require minimal setup for quick experimentation
3. **Transformers Compatibility**: Ensure the model's required transformers version is compatible with your environment
4. **Hardware Requirements**: Local PyTorch models require GPU resources; API models do not

Sources: [VLMEvalKit/README.md:124-128]()

## Model Implementation Interface

All models in VLMEvalKit, regardless of category, implement a common interface centered around the `generate_inner()` method. This abstraction allows the evaluation framework to treat all models uniformly.

```mermaid
graph TB
    subgraph "Model Base Classes"
        BASE["BaseModel<br/>Abstract Class"]
    end
    
    subgraph "Core Interface"
        GENERATE_INNER["generate_inner(message, dataset)<br/>Required Method"]
        GENERATE["generate(message)<br/>Public Method"]
        BUILD_PROMPT["build_prompt(line, dataset)<br/>Optional Override"]
    end
    
    subgraph "Model Implementations"
        API_IMPL["API Model Implementation"]
        LOCAL_IMPL["PyTorch Model Implementation"]
    end
    
    subgraph "Evaluation Pipeline"
        LOADER["Dataset Loader"]
        INFERENCE["Inference Engine"]
        EXTRACT["Answer Extraction"]
    end
    
    BASE -->|"defines"| GENERATE_INNER
    BASE -->|"defines"| GENERATE
    BASE -->|"defines"| BUILD_PROMPT
    
    API_IMPL -->|"implements"| GENERATE_INNER
    LOCAL_IMPL -->|"implements"| GENERATE_INNER
    
    LOADER -->|"loads data"| INFERENCE
    INFERENCE -->|"calls"| GENERATE
    GENERATE -->|"calls"| GENERATE_INNER
    GENERATE_INNER -->|"returns prediction"| EXTRACT
```

**Core Methods:**

1. **`generate_inner(message, dataset=None)`** (Required)
   - Primary inference method that all models must implement
   - `message`: List containing image paths and text prompt
   - `dataset`: Optional dataset identifier for prompt customization
   - Returns: String containing model's response

2. **`generate(message)`** (Provided by Base)
   - Public-facing method that wraps `generate_inner()`
   - Handles common preprocessing and postprocessing
   - Typically not overridden by model implementations

3. **`build_prompt(line, dataset=None)`** (Optional)
   - Constructs model-specific prompts from dataset samples
   - Can be overridden for custom prompt templates
   - Falls back to default implementation if not provided

**Integration Example:**

To add a new model to VLMEvalKit, developers need to:

1. Create a model class that inherits from the base model class
2. Implement the `generate_inner()` method
3. Register the model in `vlmeval/config.py` with a unique identifier
4. Optionally override `build_prompt()` for custom prompt formatting

This minimal interface requirement makes it straightforward to add new models to the framework. For detailed implementation guidance, see [Integrating New VLMs](#3.5.2).

Sources: [VLMEvalKit/README.md:162](), [VLMEvalKit/README.md:178]()

## Model-Specific Configurations

While many models support zero-configuration operation (🚅), some require additional setup or have specific configuration options.

**Configuration Locations:**

- **Model Registry**: `vlmeval/config.py` - Contains the `supported_VLM` dictionary mapping model identifiers to classes
- **Model Implementations**: `vlmeval/vlm/` - Individual model implementation files
- **Model-Specific Settings**: `vlmeval/vlm/misc` - Additional configuration files for specific models

**Common Configuration Patterns:**

1. **Model Path Configuration**: Local models may require specifying checkpoint paths
2. **API Authentication**: API models require credentials configured via environment variables (see [API Keys and Credentials](#4.2))
3. **Prompt Templates**: Some models benefit from dataset-specific prompt engineering
4. **Multi-Turn Chat**: Advanced models may support conversation history

For detailed configuration instructions, see [Model Configuration](#4.3).

Sources: [VLMEvalKit/README.md:161-162]()

---

# Page: Supported Benchmarks

# Supported Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)

</details>



This document catalogs the 60+ evaluation benchmarks supported by VLMEvalKit for assessing Large Vision-Language Models (LVLMs). It covers benchmark categories, task types, dataset naming conventions, and evaluation methods. For information about integrating new benchmarks, see [Implementing Custom Benchmarks](#3.5.1). For supported models, see [Supported Models](#3.3).

## Overview

VLMEvalKit supports two primary benchmark categories:

- **Image Understanding Benchmarks**: 60+ datasets covering multiple-choice questions, visual question answering, yes/no questions, caption generation, and multi-image/multi-turn tasks
- **Video Understanding Benchmarks**: 4+ datasets for video-based question answering and multiple-choice evaluation

All benchmarks use generation-based evaluation with optional LLM-based answer extraction or exact matching for structured tasks.

**Sources**: [VLMEvalKit/README.md:24-90]()

## Benchmark Architecture

### Task Type Classification

```mermaid
graph TB
    subgraph "VLMEvalKit Benchmark System"
        BENCHMARKS["Benchmark Registry"]
        
        subgraph "Image Understanding"
            MCQ["MCQ Tasks<br/>Multiple Choice Questions"]
            VQA["VQA Tasks<br/>Visual Question Answering"]
            YN["Y/N Tasks<br/>Yes/No Questions"]
            CAP["Caption Tasks<br/>Image Captioning"]
        end
        
        subgraph "Video Understanding"
            VIDEO_MCQ["Video MCQ"]
            VIDEO_VQA["Video VQA"]
        end
        
        subgraph "Special Modalities"
            MTI["MTI Benchmarks<br/>Multi-Image Input"]
            MTT["MTT Benchmarks<br/>Multi-Turn Conversations"]
        end
        
        subgraph "Evaluation Methods"
            EXACT["Exact Matching<br/>For MCQ and Y/N"]
            LLM_JUDGE["LLM-based Extraction<br/>For VQA and Caption"]
        end
    end
    
    BENCHMARKS --> MCQ
    BENCHMARKS --> VQA
    BENCHMARKS --> YN
    BENCHMARKS --> CAP
    BENCHMARKS --> VIDEO_MCQ
    BENCHMARKS --> VIDEO_VQA
    
    MCQ --> MTI
    VQA --> MTI
    VQA --> MTT
    
    MCQ --> EXACT
    YN --> EXACT
    VQA --> LLM_JUDGE
    CAP --> LLM_JUDGE
    VIDEO_MCQ --> EXACT
    VIDEO_VQA --> LLM_JUDGE
```

**Diagram**: VLMEvalKit benchmark classification by task type and evaluation method

**Sources**: [VLMEvalKit/README.md:51-97]()

### Benchmark Integration Pipeline

```mermaid
graph LR
    subgraph "Benchmark Selection"
        DATASET_NAME["Dataset Name String<br/>e.g., 'MMBench_DEV_EN'"]
        RUNPY["run.py<br/>Main Entry Point"]
    end
    
    subgraph "Dataset Loading"
        LOADER["Dataset Loader"]
        TSV["TSV Files<br/>Benchmark Data"]
        BUILD_PROMPT["build_prompt Method"]
    end
    
    subgraph "Inference"
        MODEL_INTERFACE["generate_inner<br/>Unified VLM Interface"]
        PREDICTIONS["Model Predictions"]
    end
    
    subgraph "Evaluation"
        EXTRACT["Answer Extraction"]
        EVALUATE["evaluate Method"]
        METRICS["Metric Calculation"]
    end
    
    DATASET_NAME --> RUNPY
    RUNPY --> LOADER
    LOADER --> TSV
    TSV --> BUILD_PROMPT
    BUILD_PROMPT --> MODEL_INTERFACE
    MODEL_INTERFACE --> PREDICTIONS
    PREDICTIONS --> EXTRACT
    EXTRACT --> EVALUATE
    EVALUATE --> METRICS
```

**Diagram**: Data flow from benchmark selection through evaluation

**Sources**: [VLMEvalKit/README.md:24-90](), [VLMEvalKit/README.md:156-162]()

## Image Understanding Benchmarks

### Benchmark Status Indicators

The benchmark tables use the following status indicators:

- **No marker**: Standard benchmark with full evaluation support
- **`*`**: VLMEvalKit is integrated in the benchmark's official repository
- **`+`**: Evaluation results are not yet available
- **`-`**: Only inference is supported (no automatic metric calculation)

**Sources**: [VLMEvalKit/README.md:82-88]()

### Multiple-Choice Question (MCQ) Benchmarks

MCQ benchmarks evaluate model performance on structured selection tasks where the model must choose from predefined answer options.

| Benchmark | Dataset Names | Features | Status |
|-----------|--------------|----------|--------|
| **MMBench Series** | `MMBench_DEV_EN`, `MMBench_DEV_CN`, `MMBench_TEST_EN`, `MMBench_TEST_CN`, `MMBench_DEV_EN_V11`, `MMBench_TEST_EN_V11`, `MMBench_DEV_CN_V11`, `MMBench_TEST_CN_V11`, `CCBench` | Multi-lingual support, perception & cognition evaluation | Standard |
| **MMStar** | `MMStar` | Challenging multi-modal reasoning | Standard |
| **SEEDBench Series** | `SEEDBench_IMG`, `SEEDBench2`, `SEEDBench2_Plus` | Comprehensive multi-modal understanding | Standard |
| **MMMU** | `MMMU_DEV_VAL`, `MMMU_TEST` | College-level subject knowledge | Standard |
| **ScienceQA** | `ScienceQA_VAL`, `ScienceQA_TEST` | Science question answering | Standard |
| **AI2D** | `AI2D_TEST`, `AI2D_TEST_NO_MASK` | Diagram understanding | Standard |
| **RealWorldQA** | `RealWorldQA` | Real-world scenarios | Standard |
| **MMT-Bench** | `MMT-Bench_VAL`, `MMT-Bench_ALL`, `MMT-Bench_VAL_MI`, `MMT-Bench_ALL_MI` | Multi-image input (MTI) | Standard |
| **AesBench** | `AesBench_VAL`, `AesBench_TEST` | Aesthetic evaluation | + |
| **BLINK** | `BLINK` | Multi-image reasoning (MTI) | Standard |
| **Q-Bench1** | `Q-Bench1_VAL`, `Q-Bench1_TEST` | Image quality assessment | Standard |
| **A-Bench** | `A-Bench_VAL`, `A-Bench_TEST` | Attribute understanding | Standard |
| **TaskMeAnything** | `TaskMeAnything_v1_imageqa_random` | Random image QA tasks | + |
| **MMMB / Multilingual MMBench** | `MMMB_ar`, `MMMB_cn`, `MMMB_en`, `MMMB_pt`, `MMMB_ru`, `MMMB_tr`, `MMBench_dev_ar`, `MMBench_dev_cn`, `MMBench_dev_en`, `MMBench_dev_pt`, `MMBench_dev_ru`, `MMBench_dev_tr`, `MMMB`, `MTL_MMBench_DEV` | Multi-lingual (6 languages) | + |
| **A-OKVQA** | `A-OKVQA` | Outside knowledge VQA | + |
| **MuirBench** | `MUIRBench` | Multi-image reasoning | + |
| **GMAI-MMBench** | `GMAI-MMBench_VAL` | General multi-modal AI | + |
| **MME-RealWorld** | `MME-RealWorld`, `MME-RealWorld-CN` | Real-world scenarios | + |
| **HRBench** | `HRBench4K`, `HRBench8K` | High-resolution understanding | + |
| **Video-MME** | `Video-MME` | Video understanding | Standard |
| **MVBench** | `MVBench`, `MVBench_MP4` | Multi-view video | Standard |

**Sources**: [VLMEvalKit/README.md:56-80](), [VLMEvalKit/README.md:94-97]()

### Visual Question Answering (VQA) Benchmarks

VQA benchmarks require open-ended text generation to answer questions about visual content. These typically use LLM-based answer extraction.

| Benchmark | Dataset Names | Features | Status |
|-----------|--------------|----------|--------|
| **MM-Vet** | `MMVet` | Integrated capabilities evaluation | Standard |
| **MathVista** | `MathVista_MINI` | Mathematical reasoning | Standard |
| **OCRVQA** | `OCRVQA_TESTCORE`, `OCRVQA_TEST` | OCR-based QA | * |
| **TextVQA** | `TextVQA_VAL` | Text recognition in images | * |
| **ChartQA** | `ChartQA_TEST` | Chart understanding | * |
| **LLaVABench** | `LLaVABench` | In-the-wild question answering | Standard |
| **DocVQA** | `DocVQA_VAL`, `DocVQA_TEST` | Document understanding | + |
| **InfoVQA** | `InfoVQA_VAL`, `InfoVQA_TEST` | Infographic QA | + |
| **OCRBench** | `OCRBench` | Comprehensive OCR evaluation | Standard |
| **Core-MM** | `CORE_MM` | Multi-image core capabilities (MTI) | - |
| **MLLMGuard** | `MLLMGuard_DS` | Safety evaluation | - |
| **VCR-wiki** | `VCR_EN_EASY_ALL`, `VCR_EN_EASY_500`, `VCR_EN_EASY_100`, `VCR_EN_HARD_ALL`, `VCR_EN_HARD_500`, `VCR_EN_HARD_100`, `VCR_ZH_EASY_ALL`, `VCR_ZH_EASY_500`, `VCR_ZH_EASY_100`, `VCR_ZH_HARD_ALL`, `VCR_ZH_HARD_500`, `VCR_ZH_HARD_100` | Visual commonsense reasoning | + |
| **MMLongBench-Doc** | `MMLongBench_DOC` | Long document understanding (MTI) | + |
| **MathVision** | `MathVision`, `MathVision_MINI` | Mathematical vision | + |
| **MT-VQA** | `MTVQA_TEST` | Multi-turn VQA | Standard |
| **MMDU** | `MMDU` | Multi-turn, multi-image (MTT, MTI) | + |
| **DUDE** | `DUDE` | Document understanding (MTI) | + |
| **SlideVQA** | `SLIDEVQA`, `SLIDEVQA_MINI` | Slide/presentation QA (MTI) | + |
| **TableVQABench** | `TableVQABench` | Table understanding | + |
| **MathVerse** | `MathVerse_MINI`, `MathVerse_MINI_Vision_Only`, `MathVerse_MINI_Vision_Dominant`, `MathVerse_MINI_Vision_Intensive`, `MathVerse_MINI_Text_Lite`, `MathVerse_MINI_Text_Dominant` | Mathematical reasoning variants | + |
| **CRPE** | `CRPE_EXIST`, `CRPE_RELATION` | Compositional reasoning | + |
| **MMBench-Video** | `MMBench-Video` | Video question answering | Standard |

**Sources**: [VLMEvalKit/README.md:56-80](), [VLMEvalKit/README.md:94-97]()

### Yes/No Question Benchmarks

These benchmarks evaluate binary decision-making capabilities using exact matching evaluation.

| Benchmark | Dataset Names | Features | Status |
|-----------|--------------|----------|--------|
| **MME** | `MME` | Comprehensive perception & cognition | Standard |
| **HallusionBench** | `HallusionBench` | Hallucination detection | Standard |
| **POPE** | `POPE` | Object hallucination evaluation | Standard |
| **AMBER** | `AMBER` | Ambiguity resolution | + |

**Sources**: [VLMEvalKit/README.md:56-80]()

### Caption Generation Benchmarks

Caption benchmarks assess the model's ability to generate descriptive text for images.

| Benchmark | Dataset Names | Task | Status |
|-----------|--------------|------|--------|
| **COCO Caption** | `COCO_VAL` | Image captioning on MS-COCO validation set | Standard |

**Sources**: [VLMEvalKit/README.md:56-80]()

### Special Task Benchmarks

| Benchmark | Dataset Names | Features | Status |
|-----------|--------------|----------|--------|
| **MMSearch** | - | Multi-modal search | * |

**Sources**: [VLMEvalKit/README.md:80]()

## Video Understanding Benchmarks

Video benchmarks extend evaluation to temporal understanding and motion-based reasoning.

| Benchmark | Dataset Names | Task | Features |
|-----------|--------------|------|----------|
| **MMBench-Video** | `MMBench-Video` | VQA | Video question answering with temporal reasoning |
| **Video-MME** | `Video-MME` | MCQ | Multiple-choice video understanding |
| **MVBench** | `MVBench`, `MVBench_MP4` | MCQ | Multi-view video understanding with MP4 support |

**Sources**: [VLMEvalKit/README.md:92-97]()

## Dataset Naming Convention

### Usage in run.py

Benchmarks are referenced by their dataset names when invoking evaluation through `run.py`. The naming pattern follows:

```
BenchmarkName_SPLIT[_VARIANT][_LANGUAGE]
```

**Examples**:
- `MMBench_DEV_EN` - MMBench development set, English
- `MMMU_TEST` - MMMU test set
- `VCR_EN_HARD_500` - VCR English hard subset, 500 samples
- `MMBench_dev_cn` - Multilingual MMBench development, Chinese

**Sources**: [VLMEvalKit/README.md:56-80]()

### Split Nomenclature

Common split identifiers:

| Split | Description |
|-------|-------------|
| `DEV` / `dev` | Development/validation set |
| `TEST` | Test set |
| `VAL` | Validation set |
| `TESTCORE` | Core test subset |
| `ALL` | Complete dataset |

**Sources**: [VLMEvalKit/README.md:56-80]()

### Variant Suffixes

| Suffix | Meaning |
|--------|---------|
| `_EN` / `_CN` / `_ZH` / `_ar` / `_pt` / `_ru` / `_tr` / `_ja` | Language codes |
| `_MINI` | Reduced subset for faster evaluation |
| `_MI` | Multi-image variant |
| `_NO_MASK` | Variant without masking |
| `_Vision_Only` / `_Vision_Dominant` / `_Vision_Intensive` | Vision-focused variants |
| `_Text_Lite` / `_Text_Dominant` | Text-focused variants |
| `_MP4` | Video format specification |
| `_500` / `_100` | Sample count specifications |

**Sources**: [VLMEvalKit/README.md:56-80]()

## Evaluation Methods

### Method Selection

```mermaid
graph TB
    TASK_TYPE["Task Type"]
    
    subgraph "Exact Matching Path"
        MCQ_TASK["MCQ Task"]
        YN_TASK["Yes/No Task"]
        EXACT_MATCH["Exact Matching<br/>Find A, B, C, Yes, No in output"]
    end
    
    subgraph "LLM Judge Path"
        VQA_TASK["VQA Task"]
        CAPTION_TASK["Caption Task"]
        LLM_EXTRACT["LLM-based Extraction<br/>Judge LLM parses answer"]
    end
    
    TASK_TYPE --> MCQ_TASK
    TASK_TYPE --> YN_TASK
    TASK_TYPE --> VQA_TASK
    TASK_TYPE --> CAPTION_TASK
    
    MCQ_TASK --> EXACT_MATCH
    YN_TASK --> EXACT_MATCH
    
    VQA_TASK --> LLM_EXTRACT
    CAPTION_TASK --> LLM_EXTRACT
```

**Diagram**: Evaluation method selection based on task type

**Sources**: [VLMEvalKit/README.md:89-91]()

### Exact Matching

Applied to structured tasks where answers follow predictable patterns:
- Multiple-choice questions: Searches for option letters (A, B, C, D, etc.)
- Yes/No questions: Searches for "Yes" or "No" in model output

Used when no judge LLM API key is configured or for task types that support deterministic matching.

**Sources**: [VLMEvalKit/README.md:89-91]()

### LLM-based Answer Extraction

For open-ended VQA and caption tasks, VLMEvalKit can use a judge LLM to:
1. Parse unstructured model outputs
2. Extract the core answer content
3. Compare against ground truth using appropriate metrics

Requires configuration of a judge LLM API key (see [API Keys and Credentials](#4.2)).

**Sources**: [VLMEvalKit/README.md:89-91]()

## Multi-Modal Task Modifiers

### Multi-Image Input (MTI)

Benchmarks marked with MTI support evaluation on tasks requiring reasoning across multiple images simultaneously.

**MTI-enabled benchmarks**:
- `CORE_MM`
- `MMT-Bench_VAL_MI`, `MMT-Bench_ALL_MI`
- `MMLongBench_DOC`
- `BLINK`
- `MMDU`
- `DUDE`
- `SLIDEVQA`, `SLIDEVQA_MINI`

**Sources**: [VLMEvalKit/README.md:54](), [VLMEvalKit/README.md:68-75]()

### Multi-Turn Conversations (MTT)

Benchmarks marked with MTT evaluate models on conversational understanding across multiple dialogue turns.

**MTT-enabled benchmarks**:
- `MMDU`

**Sources**: [VLMEvalKit/README.md:54](), [VLMEvalKit/README.md:72]()

## Benchmark Implementation

### Core Components

Each benchmark implementation typically consists of:

1. **TSV Data Files**: Store questions, images, and ground truth answers
2. **`build_prompt` Method**: Constructs prompts from benchmark data
3. **`evaluate` Method**: Calculates metrics from predictions

For details on implementing custom benchmarks, see [Implementing Custom Benchmarks](#3.5.1).

**Sources**: [VLMEvalKit/README.md:160-162]()

### Benchmark Registration

Benchmarks are registered in the evaluation system and referenced by their dataset name strings. The `run.py` entry point accepts these names to select which benchmarks to evaluate.

**Sources**: [VLMEvalKit/README.md:156-162]()

## Results and Leaderboards

Evaluation results are published to:

- **OpenVLM Leaderboard**: [Hugging Face Spaces](https://huggingface.co/spaces/opencompass/open_vlm_leaderboard)
- **OpenCompass Leaderboard**: [rank.opencompass.org.cn](https://rank.opencompass.org.cn/leaderboard-multimodal)
- **Evaluation Records**: [Hugging Face Datasets](https://huggingface.co/datasets/VLMEval/OpenVLMRecords)

Detailed results can be downloaded from the leaderboard in JSON format.

**Sources**: [VLMEvalKit/README.md:11](), [VLMEvalKit/README.md:18-19](), [VLMEvalKit/README.md:47-49]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)

</details>



## Purpose and Scope

This document provides an overview of the development workflow for extending VLMEvalKit with custom benchmarks and new vision-language models. It explains the core abstractions, interfaces, and extension points that developers need to understand when contributing to the framework. 

For detailed implementation instructions, see:
- Implementing custom benchmarks: [3.5.1](#3.5.1)
- Integrating new VLMs: [3.5.2](#3.5.2)

For information about VLMEvalKit's overall architecture and design patterns, see [3.2](#3.2).

---

## Development Overview

VLMEvalKit is designed with extensibility as a core principle. The framework provides two primary extension points:

1. **Custom Benchmarks**: Add new evaluation datasets by implementing the dataset interface
2. **New VLMs**: Integrate additional vision-language models by implementing the model interface

Both extensions follow a consistent pattern: inherit from base classes, implement required methods, and register your implementation with the framework's registry system.

**Extension Points Summary**

| Extension Type | Base Class | Required Methods | Optional Methods | Registry Location |
|----------------|------------|------------------|------------------|-------------------|
| Benchmark | `ImageBaseDataset` | `build_prompt()`, `evaluate()` | Custom TSV parser | `vlmeval/dataset/` |
| VLM | Custom base | `generate_inner()` | `use_custom_prompt()`, `build_prompt()`, `chat_inner()` | `vlmeval/config.py` |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-145]()

---

## Core Abstractions

### Benchmark Architecture

VLMEvalKit organizes benchmarks as dataset classes that inherit from `ImageBaseDataset`. Each benchmark is represented by a TSV file containing standardized fields and a Python class that defines prompting and evaluation logic.

```mermaid
graph TB
    subgraph "Benchmark Extension Architecture"
        TSV["TSV Data File<br/>(Uploaded to DATASET_URL)"]
        BaseClass["ImageBaseDataset<br/>vlmeval/dataset/image_base.py"]
        CustomBench["Custom Benchmark Class<br/>(e.g., MathVisionDataset)"]
        
        subgraph "Required Methods"
            BuildPrompt["build_prompt(line)<br/>Returns: List[Dict]<br/>Format: type='image'|'text'"]
            Evaluate["evaluate(eval_file, **judge_kwargs)<br/>Returns: Dict | DataFrame"]
        end
        
        subgraph "Class Attributes"
            TYPE["TYPE: str<br/>Dataset type identifier"]
            URL["DATASET_URL: str<br/>Download link"]
            MD5["DATASET_MD5: str<br/>File checksum"]
        end
    end
    
    TSV -->|"Loaded by"| BaseClass
    BaseClass -->|"Inherited by"| CustomBench
    CustomBench -->|"Implements"| BuildPrompt
    CustomBench -->|"Implements"| Evaluate
    CustomBench -->|"Defines"| TYPE
    CustomBench -->|"Defines"| URL
    CustomBench -->|"Defines"| MD5
    
    BuildPrompt -->|"Input: pd.Series or int"| BuildPrompt
    Evaluate -->|"Input: {model}_{dataset}.xlsx"| Evaluate
```

**Key Components:**

- **TSV File**: Contains benchmark data with mandatory fields (`index`, `image`, `question`, `answer`) and optional fields (`hint`, `category`, `split`)
- **DATASET_URL**: Points to downloadable TSV location (HuggingFace, cloud storage, etc.)
- **DATASET_MD5**: Ensures data integrity through checksum validation
- **$LMUData**: Environment variable defining data storage path (default: `$HOME/LMUData`)

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:3-57]()

---

### VLM Architecture

VLMs integrate into VLMEvalKit by implementing a standardized inference interface. The framework treats all models uniformly through the `generate_inner()` method, enabling polymorphic evaluation across diverse architectures.

```mermaid
graph TB
    subgraph "VLM Integration Architecture"
        Registry["vlmeval/config.py<br/>supported_VLM Registry"]
        
        subgraph "Custom VLM Implementation"
            ModelClass["Custom VLM Class<br/>vlmeval/vlm/{model}.py"]
            
            subgraph "Required Interface"
                GenerateInner["generate_inner(msgs, dataset=None)<br/>Input: List[Dict]<br/>Output: str"]
            end
            
            subgraph "Optional Interfaces"
                UseCustom["use_custom_prompt(dataset)<br/>Returns: bool"]
                BuildPrompt["build_prompt(line, dataset)<br/>Returns: List[Dict]"]
                ChatInner["chat_inner(message, dataset)<br/>Input: List[Dict[role, content]]<br/>Output: str"]
            end
            
            subgraph "Model Attributes"
                INTERLEAVE["INTERLEAVE: bool<br/>Supports interleaved images"]
            end
        end
        
        subgraph "Multi-Modal Message Format"
            MsgFormat["[<br/>  dict(type='image', value=path|url),<br/>  dict(type='text', value=str),<br/>  ...<br/>]"]
        end
    end
    
    Registry -->|"Instantiates"| ModelClass
    ModelClass -->|"Must implement"| GenerateInner
    ModelClass -->|"May implement"| UseCustom
    ModelClass -->|"May implement"| BuildPrompt
    ModelClass -->|"May implement"| ChatInner
    ModelClass -->|"May set"| INTERLEAVE
    
    MsgFormat -->|"Input format for"| GenerateInner
    UseCustom -->|"Controls usage of"| BuildPrompt
```

**Key Components:**

- **generate_inner()**: Core inference method that processes multi-modal messages and returns predictions
- **Multi-modal Message**: Interleaved list of dictionaries with `type` (image/text) and `value` (path/URL/string)
- **INTERLEAVE**: Boolean flag indicating whether model supports multiple images in arbitrary positions
- **message_to_promptimg()**: Utility method to extract first image and concatenated text for non-interleave models

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:58-133]()

---

## Multi-Modal Message Protocol

VLMEvalKit uses a standardized multi-modal message format to communicate between benchmarks and models. Understanding this protocol is essential for both benchmark and VLM development.

### Message Structure

```mermaid
graph LR
    subgraph "Multi-Modal Message List"
        direction TB
        Msg["List[Dict]"]
        
        subgraph "Image Dictionary"
            ImgType["type: 'image'"]
            ImgValue["value: str<br/>(local path or URL)"]
        end
        
        subgraph "Text Dictionary"
            TxtType["type: 'text'"]
            TxtValue["value: str<br/>(text content)"]
        end
    end
    
    Msg -->|"Contains"| ImgType
    Msg -->|"Contains"| TxtType
    ImgType -->|"Has"| ImgValue
    TxtType -->|"Has"| TxtValue
```

**Message Examples:**

| Use Case | Message Structure | Notes |
|----------|------------------|-------|
| Single image + question | `[dict(type='image', value='path.jpg'), dict(type='text', value='What is this?')]` | Most common pattern |
| Multiple images | `[dict(type='image', value='url1'), dict(type='image', value='url2'), dict(type='text', value='Compare these')]` | Requires INTERLEAVE support |
| Shorthand notation | `['path.jpg', 'What is this?']` | Auto-converted to dict format |

**Chat History Format:**

For multi-turn evaluation via `chat_inner()`, messages are wrapped in role-based dictionaries:

```python
[
    dict(role='user', content=msg1),        # User's first message
    dict(role='assistant', content=msg2),   # Model's response
    dict(role='user', content=msg3),        # User's follow-up
    dict(role='assistant', content=msg4),   # Model's response
    dict(role='user', content=msgn),        # Final user message (odd count required)
]
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:66-126]()

---

## TSV Data Format Specification

Benchmarks in VLMEvalKit are stored as tab-separated value (TSV) files with specific field conventions. The TSV format ensures consistent data loading across different benchmark types.

### Mandatory Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `index` | Integer | Unique sample identifier | `0`, `1`, `2`, ... |
| `image` | Base64 string | Encoded image data | Result of `encode_image_to_base64()` |
| `question` | String | Question text | "What object is shown?" |
| `answer` | String | Ground truth answer (not required for test split) | "apple" |

### Optional Fields

| Field | Description | Used By |
|-------|-------------|---------|
| `image_path` | Alternative to base64 encoding | MMMU, CORE_MM |
| `hint` | Additional context or instructions | MMBench, MMMB |
| `multi-choice options` | Answer choices for MCQ datasets | MMBench, SEEDBench |
| `category` | Primary classification | Most benchmarks |
| `l2-category` | Secondary classification | MMBench, MMMU |
| `split` | Train/dev/test indicator | MMBench, MMMU, MMMB |

### Encoding/Decoding Utilities

VLMEvalKit provides helper functions in [vlmeval/smp/vlm.py]():

```
encode_image_to_base64(img: PIL.Image) -> str
encode_image_file_to_base64(image_path: str) -> str
decode_base64_to_image(base64_str: str) -> PIL.Image
decode_base64_to_image_file(base64_str: str, output_path: str) -> None
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:14-46]()

---

## Development Workflow

### Benchmark Development Workflow

```mermaid
graph TD
    Start["Start: New Benchmark"]
    
    subgraph "Phase 1: Data Preparation"
        PrepTSV["Prepare TSV file<br/>with mandatory fields"]
        UploadTSV["Upload to downloadable URL<br/>(HuggingFace, cloud storage)"]
        NoteMD5["Record MD5 checksum"]
    end
    
    subgraph "Phase 2: Class Implementation"
        CreateClass["Create benchmark class in<br/>vlmeval/dataset/"]
        InheritBase["Inherit from ImageBaseDataset<br/>or existing dataset class"]
        SetAttrs["Set TYPE, DATASET_URL,<br/>DATASET_MD5 attributes"]
        ImplBuildPrompt["Implement build_prompt(line)<br/>Return multi-modal message"]
        ImplEvaluate["Implement evaluate(eval_file)<br/>Return metrics dict/DataFrame"]
    end
    
    subgraph "Phase 3: Testing"
        TestInference["Test inference with VLMs"]
        TestMetrics["Verify metrics calculation"]
        ValidateResults["Validate against expected scores"]
    end
    
    subgraph "Phase 4: Integration"
        AddImport["Import class in<br/>vlmeval/dataset/__init__.py"]
        UpdateDocs["Document benchmark<br/>in README"]
        SubmitPR["Submit pull request"]
    end
    
    Start --> PrepTSV
    PrepTSV --> UploadTSV
    UploadTSV --> NoteMD5
    NoteMD5 --> CreateClass
    CreateClass --> InheritBase
    InheritBase --> SetAttrs
    SetAttrs --> ImplBuildPrompt
    ImplBuildPrompt --> ImplEvaluate
    ImplEvaluate --> TestInference
    TestInference --> TestMetrics
    TestMetrics --> ValidateResults
    ValidateResults --> AddImport
    AddImport --> UpdateDocs
    UpdateDocs --> SubmitPR
```

**Example PR**: Math-Vision Benchmark [#292](https://github.com/open-compass/VLMEvalKit/pull/292/files)

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:3-57]()

---

### VLM Integration Workflow

```mermaid
graph TD
    Start["Start: New VLM Integration"]
    
    subgraph "Phase 1: Model Setup"
        CreateFile["Create model file in<br/>vlmeval/vlm/{model_name}.py"]
        DefineClass["Define model class"]
        SetInterleave["Set INTERLEAVE attribute<br/>(True if supports multi-image)"]
    end
    
    subgraph "Phase 2: Core Implementation"
        ImplGenerate["Implement generate_inner()<br/>Process msgs -> str"]
        TestBasic["Test basic inference<br/>with sample messages"]
    end
    
    subgraph "Phase 3: Optional Features"
        CheckCustom{"Need custom<br/>prompts?"}
        ImplCustomPrompt["Implement:<br/>- use_custom_prompt(dataset)<br/>- build_prompt(line, dataset)"]
        
        CheckChat{"Support<br/>multi-turn?"}
        ImplChatInner["Implement:<br/>chat_inner(message, dataset)"]
    end
    
    subgraph "Phase 4: Registration"
        AddConfig["Add model to<br/>vlmeval/config.py<br/>supported_VLM dict"]
        SetModelPath["Configure model path<br/>in config.py or vlmeval/vlm/misc"]
    end
    
    subgraph "Phase 5: Validation"
        RunEval["Run evaluation on benchmarks<br/>torchrun --nproc run.py"]
        ValidateMetrics["Validate metrics match<br/>expected performance"]
        TestDifferentDatasets["Test across multiple datasets"]
    end
    
    Start --> CreateFile
    CreateFile --> DefineClass
    DefineClass --> SetInterleave
    SetInterleave --> ImplGenerate
    ImplGenerate --> TestBasic
    TestBasic --> CheckCustom
    
    CheckCustom -->|"Yes"| ImplCustomPrompt
    CheckCustom -->|"No"| CheckChat
    ImplCustomPrompt --> CheckChat
    
    CheckChat -->|"Yes"| ImplChatInner
    CheckChat -->|"No"| AddConfig
    ImplChatInner --> AddConfig
    
    AddConfig --> SetModelPath
    SetModelPath --> RunEval
    RunEval --> ValidateMetrics
    ValidateMetrics --> TestDifferentDatasets
```

**Example PRs:**
- Non-interleave model: [#221](https://github.com/open-compass/VLMEvalKit/pull/221) (glm-4v-9b)
- Interleave + custom prompts: [#205](https://github.com/open-compass/VLMEvalKit/pull/205) (MiniCPM-Llama3-V-2.5)
- API model: [#201](https://github.com/open-compass/VLMEvalKit/pull/201) (GLM-V)

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:58-133]()

---

## Method Interface Reference

### Benchmark Methods

```mermaid
graph TB
    subgraph "ImageBaseDataset Interface"
        BuildPromptMethod["build_prompt(self, line)<br/>──────────────────────<br/>Input: int | pd.Series<br/>Output: List[Dict]"]
        EvaluateMethod["evaluate(self, eval_file, **judge_kwargs)<br/>──────────────────────<br/>Input: str (path to .xlsx)<br/>Output: Dict | pd.DataFrame"]
        
        subgraph "build_prompt Details"
            LineInput["line: Sample index or<br/>pandas Series with fields:<br/>- index<br/>- image (base64)<br/>- question<br/>- answer<br/>- category<br/>- etc."]
            MsgOutput["Returns multi-modal message:<br/>[<br/>  dict(type='image', value=path),<br/>  dict(type='text', value=prompt)<br/>]"]
        end
        
        subgraph "evaluate Details"
            EvalInput["eval_file: Path to<br/>{model_name}_{dataset}.xlsx<br/><br/>judge_kwargs:<br/>- judge: Judge model name<br/>- nproc: API threads<br/>- etc."]
            MetricsOutput["Returns metrics:<br/>Dict or pd.DataFrame with:<br/>- Accuracy<br/>- Category scores<br/>- Custom metrics"]
        end
    end
    
    BuildPromptMethod -.->|"Receives"| LineInput
    BuildPromptMethod -.->|"Produces"| MsgOutput
    EvaluateMethod -.->|"Receives"| EvalInput
    EvaluateMethod -.->|"Produces"| MetricsOutput
```

**Method Signatures:**

```python
def build_prompt(self, line: Union[int, pd.Series]) -> List[Dict[str, str]]:
    """
    Build multi-modal message for a sample.
    
    Args:
        line: Sample index (int) or full sample data (pd.Series)
        
    Returns:
        Multi-modal message list with image and text dictionaries
    """
    pass

def evaluate(self, eval_file: str, **judge_kwargs) -> Union[Dict, pd.DataFrame]:
    """
    Calculate benchmark metrics from model predictions.
    
    Args:
        eval_file: Path to predictions file (.xlsx format)
        **judge_kwargs: Evaluation parameters (judge model, threads, etc.)
        
    Returns:
        Metrics dictionary or DataFrame with accuracy and category scores
    """
    pass
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:9-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:48-57]()

---

### VLM Methods

```mermaid
graph TB
    subgraph "VLM Interface"
        GenerateInnerMethod["generate_inner(self, msgs, dataset=None)<br/>──────────────────────<br/>Input: List[Dict], Optional[str]<br/>Output: str<br/>(Required)"]
        
        UseCustomMethod["use_custom_prompt(self, dataset)<br/>──────────────────────<br/>Input: str<br/>Output: bool<br/>(Optional)"]
        
        BuildPromptVLM["build_prompt(self, line, dataset=None)<br/>──────────────────────<br/>Input: Dict, Optional[str]<br/>Output: List[Dict]<br/>(Optional)"]
        
        ChatInnerMethod["chat_inner(self, message, dataset)<br/>──────────────────────<br/>Input: List[Dict], str<br/>Output: str<br/>(Optional)"]
        
        subgraph "generate_inner Flow"
            CheckInterleave{"INTERLEAVE<br/>attribute?"}
            ProcessMultiImg["Process all images<br/>in message"]
            ExtractFirst["Use message_to_promptimg()<br/>Extract 1st image + concat text"]
        end
        
        subgraph "Custom Prompt Flow"
            CheckUseCustom{"use_custom_prompt()<br/>returns True?"}
            CallBuildPrompt["Call model's<br/>build_prompt()"]
            UseDefaultPrompt["Use benchmark's<br/>build_prompt()"]
        end
    end
    
    GenerateInnerMethod -->|"Checks"| CheckInterleave
    CheckInterleave -->|"True"| ProcessMultiImg
    CheckInterleave -->|"False"| ExtractFirst
    
    UseCustomMethod -->|"Controls"| CheckUseCustom
    CheckUseCustom -->|"Yes"| CallBuildPrompt
    CheckUseCustom -->|"No"| UseDefaultPrompt
```

**Method Signatures:**

```python
def generate_inner(self, msgs: List[Dict[str, str]], dataset: Optional[str] = None) -> str:
    """
    Core inference method for VLM.
    
    Args:
        msgs: Multi-modal message (images + text)
        dataset: Optional dataset name for strategy switching
        
    Returns:
        Model prediction as string
    """
    pass

def use_custom_prompt(self, dataset: str) -> bool:
    """Check if model uses custom prompt for dataset."""
    return False

def build_prompt(self, line: Dict, dataset: Optional[str] = None) -> List[Dict[str, str]]:
    """Build custom multi-modal message for dataset."""
    pass

def chat_inner(self, message: List[Dict[str, Any]], dataset: str) -> str:
    """
    Multi-turn chat interface.
    
    Args:
        message: Chat history with role='user'/'assistant' and content
        dataset: Dataset name
        
    Returns:
        Model response as string
    """
    pass
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:64-126]()

---

## Code Quality and Contribution

### Pre-commit Checks

VLMEvalKit uses pre-commit hooks to maintain code quality standards. All contributors must run pre-commit checks before submitting pull requests.

**Setup Pre-commit:**

```bash
# Navigate to VLMEvalKit directory
cd VLMEvalKit/

# Install pre-commit package
pip install pre-commit

# Install pre-commit hook
pre-commit install

# Run checks on all files
pre-commit run --all-files
```

The pre-commit hook performs:
- Code formatting (autopep8, black)
- Linting (flake8, pylint)
- Import sorting (isort)
- Trailing whitespace removal
- YAML/JSON validation

**Commit Workflow:**

```mermaid
graph LR
    Edit["Edit code"] --> Stage["git add files"]
    Stage --> Commit["git commit"]
    Commit --> PreCommit["Pre-commit hooks<br/>run automatically"]
    PreCommit --> Check{"Checks<br/>pass?"}
    Check -->|"Yes"| Success["Commit created"]
    Check -->|"No"| Fix["Fix issues<br/>shown in output"]
    Fix --> Stage
    Success --> Push["git push"]
    Push --> PR["Create pull request"]
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:134-145]()

---

## File Organization

### Benchmark File Locations

| Component | Location | Purpose |
|-----------|----------|---------|
| Dataset classes | `vlmeval/dataset/` | Benchmark implementations |
| Base class | `vlmeval/dataset/image_base.py` | `ImageBaseDataset` parent class |
| Data files | `$LMUData/` (default: `$HOME/LMUData`) | Downloaded TSV files |
| Evaluation results | `./outputs/` | Generated `.xlsx` prediction files |

### VLM File Locations

| Component | Location | Purpose |
|-----------|----------|---------|
| Model implementations | `vlmeval/vlm/` | VLM classes |
| Model registry | `vlmeval/config.py` | `supported_VLM` dictionary |
| Model configurations | `vlmeval/vlm/misc/` | Model-specific settings |
| API implementations | `vlmeval/vlm/` | API-based models (GPT-4V, Gemini, etc.) |

### Configuration File Structure

```
VLMEvalKit/
├── vlmeval/
│   ├── config.py                    # Model registry (supported_VLM)
│   ├── dataset/
│   │   ├── __init__.py              # Export dataset classes
│   │   ├── image_base.py            # ImageBaseDataset base class
│   │   └── {benchmark_name}.py      # Custom benchmark classes
│   ├── vlm/
│   │   ├── __init__.py              # Export VLM classes
│   │   ├── {model_name}.py          # VLM implementations
│   │   └── misc/                    # Model configuration files
│   └── smp/
│       └── vlm.py                   # Utility functions (encoding/decoding)
└── run.py                           # Main evaluation script
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-145]()

---

## Next Steps

After understanding the development overview and core abstractions:

1. **To implement a custom benchmark**: See [3.5.1](#3.5.1) for step-by-step instructions on TSV preparation, prompt customization, and metrics implementation
2. **To integrate a new VLM**: See [3.5.2](#3.5.2) for detailed guidance on implementing `generate_inner()` and optional methods
3. **To understand evaluation methods**: See [3.6](#3.6) for information about exact matching and LLM-based answer extraction

For questions and support, join the Discord community or open an issue on GitHub.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-145]()

---

# Page: Implementing Custom Benchmarks

# Implementing Custom Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)

</details>



This document explains how to implement custom benchmark datasets in VLMEvalKit. A benchmark in VLMEvalKit is organized as a dataset class that defines the evaluation data structure, prompt formatting, and metric calculation logic.

For information about integrating new VLMs into the framework, see [Integrating New VLMs](#3.5.2). For an overview of VLMEvalKit's architecture, see [Architecture and Design](#3.2).

## Benchmark Architecture Overview

VLMEvalKit organizes benchmarks as dataset classes that inherit from `ImageBaseDataset`. Each benchmark must implement two core methods that define how samples are formatted for inference and how predictions are evaluated.

```mermaid
graph TB
    subgraph "VLMEvalKit Core"
        RUN["run.py<br/>Evaluation Orchestrator"]
        REGISTRY["config.py<br/>supported_VLM registry"]
    end
    
    subgraph "Dataset Base Classes"
        BASE["ImageBaseDataset<br/>vlmeval/dataset/image_base.py"]
        MCQ["ImageMCQDataset<br/>Multi-choice questions"]
        VQA["ImageVQADataset<br/>Visual QA"]
    end
    
    subgraph "Custom Benchmark Implementation"
        CUSTOM["CustomDataset<br/>Your benchmark class"]
        TSV["benchmark.tsv<br/>Data file"]
        BUILD["build_prompt(line)<br/>Format input"]
        EVAL["evaluate(eval_file)<br/>Calculate metrics"]
    end
    
    subgraph "Evaluation Pipeline"
        DOWNLOAD["Dataset Download<br/>DATASET_URL → $LMUData"]
        INFERENCE["Model Inference<br/>generate_inner()"]
        EXTRACT["Answer Extraction"]
        METRICS["Metric Calculation"]
    end
    
    RUN --> REGISTRY
    RUN --> DOWNLOAD
    
    BASE --> MCQ
    BASE --> VQA
    BASE --> CUSTOM
    
    CUSTOM --> BUILD
    CUSTOM --> EVAL
    CUSTOM --> TSV
    
    DOWNLOAD --> TSV
    TSV --> BUILD
    BUILD --> INFERENCE
    INFERENCE --> EXTRACT
    EXTRACT --> EVAL
    EVAL --> METRICS
    
    style CUSTOM fill:#e1f5ff
    style BUILD fill:#fff4e1
    style EVAL fill:#fff4e1
```

**Diagram: Custom Benchmark Integration Architecture**

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-57]()

## Dataset Class Structure

All benchmarks in VLMEvalKit inherit from `ImageBaseDataset` and must define specific class attributes and implement two mandatory methods:

```mermaid
classDiagram
    class ImageBaseDataset {
        +TYPE: str
        +DATASET_URL: dict
        +DATASET_MD5: str
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict|DataFrame
        #message_to_promptimg(message, dataset)
        #load(eval_file) DataFrame
    }
    
    class ImageMCQDataset {
        +TYPE = "MCQ"
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict
    }
    
    class ImageVQADataset {
        +TYPE = "VQA"
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict
    }
    
    class CustomBenchmark {
        +TYPE: str
        +DATASET_URL: dict
        +DATASET_MD5: str
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict
    }
    
    ImageBaseDataset <|-- ImageMCQDataset
    ImageBaseDataset <|-- ImageVQADataset
    ImageBaseDataset <|-- CustomBenchmark
```

**Diagram: Dataset Class Hierarchy**

### Required Class Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `TYPE` | `str` | Dataset type identifier (e.g., "MCQ", "VQA", "Y/N") |
| `DATASET_URL` | `dict` | Download URL for the TSV file |
| `DATASET_MD5` | `str` | MD5 checksum for dataset integrity verification |

### Required Methods

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `build_prompt(line)` | `int` or `pd.Series` | `list[dict]` | Format sample into multi-modal message |
| `evaluate(eval_file, **judge_kwargs)` | `str` (file path) | `dict` or `pd.DataFrame` | Calculate benchmark metrics |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:7-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:54-57]()

## Step 1: Preparing the TSV File

Benchmarks are organized as single TSV (tab-separated values) files. The TSV file must be uploaded to a downloadable location, and the URL is specified in the `DATASET_URL` class attribute. During inference, the file is automatically downloaded to `$LMUData` (default: `$HOME/LMUData`).

### TSV File Format

The TSV file structure varies by benchmark type. Below are the mandatory and optional fields:

#### Mandatory Fields

| Field | Type | Description |
|-------|------|-------------|
| `index` | `int` | Unique identifier for each sample |
| `image` | `str` | Base64-encoded image data |
| `question` | `str` | The question text |
| `answer` | `str` | Ground truth answer (not required for test splits) |

#### Optional Fields

| Field | Type | Use Case |
|-------|------|----------|
| `image_path` | `str` | Alternative to base64 encoding |
| `hint` | `str` | Additional context for the question |
| `multi-choice options` | `str` | Options for multiple-choice questions |
| `category` | `str` | Primary category label |
| `l2-category` | `str` | Secondary category label |
| `split` | `str` | Dataset split identifier (train/dev/test) |

### Field Requirements by Dataset Type

| Dataset Type | index | image | image_path | question | hint | options | answer | category | l2-category | split |
|--------------|-------|-------|------------|----------|------|---------|--------|----------|-------------|-------|
| **MCQ (MMBench)** | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **VQA (TextVQA)** | ✓ | ✓ | | ✓ | | | ✓ | | | |
| **Y/N (MME)** | ✓ | ✓ | | ✓ | | | ✓ | ✓ | | |
| **Caption (COCO)** | ✓ | ✓ | | | | | ✓ | | | |
| **Complex (MMMU)** | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ |

### Image Encoding Utilities

VLMEvalKit provides utilities in `vlmeval/smp/vlm.py` for handling image encoding:

```python
# Encoding methods
encode_image_to_base64()              # PIL.Image → base64 string
encode_image_file_to_base64()         # file path → base64 string

# Decoding methods
decode_base64_to_image()              # base64 string → PIL.Image
decode_base64_to_image_file()         # base64 string → file path
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:14-47]()

## Step 2: Implementing build_prompt()

The `build_prompt(line)` method converts a TSV row into a multi-modal message that VLMs can process. This method is called during inference for each sample.

### Method Signature

```python
def build_prompt(self, line):
    """
    Args:
        line: int (sample index) or pd.Series (TSV row)
    
    Returns:
        list[dict]: Multi-modal message in format:
            [
                dict(type='image', value=IMAGE_PATH),
                dict(type='text', value=PROMPT_TEXT)
            ]
    """
```

### Multi-Modal Message Format

The output must be a list of dictionaries with the following structure:

| Key | Value Options | Description |
|-----|---------------|-------------|
| `type` | `"image"` or `"text"` | Message component type |
| `value` | For `"image"`: file path or URL<br/>For `"text"`: string | Component content |

### Message Construction Flow

```mermaid
flowchart LR
    TSV["TSV Row<br/>pd.Series"]
    PARSE["Parse Fields<br/>index, question, image, etc."]
    IMAGE["Image Component<br/>type='image'<br/>value=IMAGE_PTH"]
    TEXT["Text Component<br/>type='text'<br/>value=PROMPT"]
    MSG["Multi-Modal Message<br/>list[dict]"]
    
    TSV --> PARSE
    PARSE --> IMAGE
    PARSE --> TEXT
    IMAGE --> MSG
    TEXT --> MSG
    
    style MSG fill:#e1f5ff
```

**Diagram: build_prompt() Data Flow**

### Example Implementation Patterns

#### Simple VQA Format
```python
# Input: single image + question
# Output: [image, text]
msg = [
    dict(type='image', value=image_path),
    dict(type='text', value=question)
]
```

#### Multiple Choice Format
```python
# Input: image + question + options
# Output: [image, formatted text with options]
prompt = f"{question}\nA. {opt_a}\nB. {opt_b}\nC. {opt_c}\nD. {opt_d}"
msg = [
    dict(type='image', value=image_path),
    dict(type='text', value=prompt)
]
```

#### Interleaved Format
```python
# Input: text, image1, text, image2, text
# Output: interleaved sequence
msg = [
    dict(type='text', value=context_1),
    dict(type='image', value=image_1),
    dict(type='text', value=context_2),
    dict(type='image', value=image_2),
    dict(type='text', value=question)
]
```

The default implementation in `ImageBaseDataset` can be reused for standard benchmarks. Custom implementations are only needed when the benchmark requires special prompt formatting.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:9](), [VLMEvalKit/docs/en/advanced_guides/Development.md:48-51]()

## Step 3: Implementing evaluate()

The `evaluate(eval_file, **judge_kwargs)` method calculates benchmark metrics from model predictions. This method is called after all samples have been processed by the VLM.

### Method Signature

```python
def evaluate(self, eval_file, **judge_kwargs):
    """
    Args:
        eval_file: str - Path to predictions file ({model}_{dataset}.xlsx)
        **judge_kwargs: dict - Evaluation configuration:
            - model: str - Judge model name (for LLM-based evaluation)
            - nproc: int - Number of API threads
            - verbose: bool - Logging verbosity
    
    Returns:
        dict or pd.DataFrame - Benchmark metrics
    """
```

### Evaluation Pipeline

```mermaid
flowchart TB
    PRED["Prediction File<br/>{model}_{dataset}.xlsx"]
    LOAD["Load Predictions<br/>self.load(eval_file)"]
    DF["DataFrame Columns:<br/>index, question, answer,<br/>prediction, category"]
    
    subgraph "Evaluation Methods"
        EXACT["Exact Matching<br/>MCQ, Y/N tasks"]
        JUDGE["LLM Judge<br/>Open-ended VQA"]
        CUSTOM["Custom Metrics<br/>Task-specific"]
    end
    
    RESULTS["Metrics Dictionary<br/>or DataFrame"]
    
    PRED --> LOAD
    LOAD --> DF
    
    DF --> EXACT
    DF --> JUDGE
    DF --> CUSTOM
    
    EXACT --> RESULTS
    JUDGE --> RESULTS
    CUSTOM --> RESULTS
    
    style DF fill:#fff4e1
    style RESULTS fill:#e1f5ff
```

**Diagram: evaluate() Execution Flow**

### Prediction File Structure

The `eval_file` parameter points to an Excel file containing VLM predictions. Load it using:

```python
data = self.load(eval_file)  # Returns pd.DataFrame
```

The DataFrame contains these columns:

| Column | Type | Description |
|--------|------|-------------|
| `index` | `int` | Sample identifier from TSV |
| `question` | `str` | Original question text |
| `answer` | `str` | Ground truth answer |
| `prediction` | `str` | VLM's generated response |
| `category` | `str` | Sample category (if applicable) |

### Evaluation Method Selection

The evaluation approach depends on the task type:

#### Exact Matching (Rule-Based)

Used for structured outputs like multiple-choice or yes/no questions:

```python
# Example: Multiple-choice accuracy
correct = (data['prediction'] == data['answer']).sum()
accuracy = correct / len(data) * 100
return {'Overall': accuracy}
```

#### LLM-Based Judging

Used for open-ended responses requiring semantic understanding:

```python
# Example: Using judge_kwargs for LLM evaluation
judge_model = judge_kwargs.get('model', 'gpt-4-turbo')
nproc = judge_kwargs.get('nproc', 4)

# Call judge model API to score predictions
scores = self.llm_judge(data, model=judge_model, nproc=nproc)
return {'Average_Score': scores.mean()}
```

#### Category-Wise Metrics

Return detailed breakdowns by category:

```python
# Example: Per-category accuracy
results = {}
for category in data['category'].unique():
    subset = data[data['category'] == category]
    acc = (subset['prediction'] == subset['answer']).mean() * 100
    results[category] = acc

results['Overall'] = (data['prediction'] == data['answer']).mean() * 100
return results
```

### Return Format

The method should return metrics as either:

1. **Dictionary**: `{'metric_name': value, ...}`
2. **DataFrame**: Organized results table for complex breakdowns

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:10-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:52-57]()

## Complete Implementation Example

Below is the complete workflow for implementing a custom benchmark, showing how the dataset class integrates with VLMEvalKit's evaluation pipeline:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant TSV as benchmark.tsv
    participant Class as CustomDataset
    participant Run as run.py
    participant VLM as VLM.generate_inner()
    participant Eval as evaluate()
    
    Note over Dev,Class: Implementation Phase
    Dev->>TSV: 1. Create TSV with required fields
    Dev->>Class: 2. Define DATASET_URL, DATASET_MD5
    Dev->>Class: 3. Implement build_prompt(line)
    Dev->>Class: 4. Implement evaluate(eval_file)
    
    Note over Run,Eval: Execution Phase
    Run->>TSV: 5. Download from DATASET_URL
    Run->>Class: 6. Instantiate dataset
    
    loop For each sample
        Run->>Class: 7. Call build_prompt(index)
        Class-->>Run: Return multi-modal message
        Run->>VLM: 8. Call generate_inner(message)
        VLM-->>Run: Return prediction
    end
    
    Run->>Run: 9. Save predictions to .xlsx
    Run->>Eval: 10. Call evaluate(eval_file)
    Eval-->>Run: 11. Return metrics dict
    
    Note over Run: Output results
```

**Diagram: End-to-End Custom Benchmark Execution**

### Implementation Checklist

| Step | Component | Required Actions |
|------|-----------|------------------|
| 1 | **TSV File** | Create with mandatory fields (`index`, `image`, `question`, `answer`) |
| 2 | **Class Definition** | Inherit from `ImageBaseDataset` or reuse `ImageMCQDataset`/`ImageVQADataset` |
| 3 | **Class Attributes** | Set `TYPE`, `DATASET_URL`, `DATASET_MD5` |
| 4 | **build_prompt()** | Implement or reuse from parent class |
| 5 | **evaluate()** | Implement metric calculation logic |
| 6 | **Upload** | Host TSV at downloadable URL or submit to maintainers |
| 7 | **Testing** | Run evaluation with sample VLM to verify functionality |

### Dataset Registration

After implementation, register the dataset in VLMEvalKit's configuration:

1. Add the dataset class to `vlmeval/dataset/`
2. Import in `vlmeval/dataset/__init__.py`
3. The dataset becomes available via `run.py --data CustomBenchmark`

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-57]()

## Integration with Answer Extraction

The evaluation pipeline includes an answer extraction step between inference and metric calculation. The framework supports two extraction methods:

```mermaid
graph TB
    PRED["VLM Prediction<br/>Raw text output"]
    
    subgraph "Answer Extraction"
        TYPE{"Task Type"}
        EXACT["Exact Match Extraction<br/>Extract A/B/C/D or Yes/No"]
        LLM["LLM-Based Extraction<br/>Parse free-form response"]
    end
    
    EXTRACTED["Extracted Answer"]
    EVALUATE["evaluate() Method"]
    METRICS["Benchmark Metrics"]
    
    PRED --> TYPE
    TYPE -->|"MCQ, Y/N"| EXACT
    TYPE -->|"VQA, Caption"| LLM
    
    EXACT --> EXTRACTED
    LLM --> EXTRACTED
    
    EXTRACTED --> EVALUATE
    EVALUATE --> METRICS
    
    style EXTRACTED fill:#fff4e1
    style METRICS fill:#e1f5ff
```

**Diagram: Answer Extraction Integration**

The extraction logic is handled automatically by VLMEvalKit based on the dataset `TYPE` attribute. The `evaluate()` method receives pre-extracted answers in the prediction DataFrame.

For details on answer extraction configuration, see [Evaluation Methods](#3.6).

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:10-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:56-57]()

## Example Reference Implementations

VLMEvalKit includes multiple benchmark implementations that can serve as references:

| Benchmark Type | Example Datasets | Key Features |
|----------------|------------------|--------------|
| **Multiple Choice** | MMBench, CCBench, SEEDBench | Reuses `ImageMCQDataset`, exact matching evaluation |
| **Yes/No** | MME | Binary classification, per-category metrics |
| **VQA** | TextVQA, OCRVQA | Open-ended responses, LLM-based judging |
| **Complex Multi-Image** | MMMU | Interleaved inputs, multi-field prompts |
| **Caption** | COCO_VAL | Generation task, reference-based metrics |

For a concrete example of implementing a complex benchmark, see the Math-Vision Benchmark pull request referenced in the development documentation at [VLMEvalKit/docs/en/advanced_guides/Development.md:5]().

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:5](), [VLMEvalKit/docs/en/advanced_guides/Development.md:20-35]()

---

# Page: Integrating New VLMs

# Integrating New VLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)

</details>



## Purpose and Scope

This document provides technical guidance for integrating new Vision-Language Models (VLMs) into the VLMEvalKit evaluation framework. It covers the mandatory API requirements, optional features, and implementation patterns for adding support for both locally-hosted PyTorch/HuggingFace models and API-based models.

For information about implementing custom benchmarks, see [Implementing Custom Benchmarks](#3.5.1). For general VLMEvalKit architecture, see [Architecture and Design](#3.2).

---

## Core Integration Requirements

### The `generate_inner` Method

Every VLM integrated into VLMEvalKit **must implement** the `generate_inner(msgs, dataset=None)` method. This is the unified interface that the evaluation pipeline uses to obtain predictions from any model.

**Method Signature:**
```python
def generate_inner(self, msgs, dataset=None) -> str:
    """
    Args:
        msgs: Multi-modal message in list[dict] format
        dataset: Optional dataset name for inference strategy switching
    
    Returns:
        str: The model's prediction/response
    """
```

The method receives multi-modal messages and returns a single string prediction. The optional `dataset` parameter allows models to implement dataset-specific inference strategies if needed.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:62-70]()

---

### Multi-Modal Message Format

VLMEvalKit uses a standardized multi-modal message format that supports arbitrarily interleaved images and text.

#### Message Structure

```mermaid
graph TB
    subgraph "Multi-Modal Message Structure"
        MSG["msgs: list[dict]"]
        DICT1["dict 1"]
        DICT2["dict 2"]
        DICT3["dict 3"]
        DICTN["dict N"]
        
        MSG --> DICT1
        MSG --> DICT2
        MSG --> DICT3
        MSG --> DICTN
        
        subgraph "Dictionary Format"
            TYPE["'type': str"]
            VALUE["'value': str"]
        end
        
        DICT1 -.contains.-> TYPE
        DICT1 -.contains.-> VALUE
        
        subgraph "Type Options"
            IMG_TYPE["'image'"]
            TXT_TYPE["'text'"]
        end
        
        TYPE --> IMG_TYPE
        TYPE --> TXT_TYPE
        
        subgraph "Value Options for Image"
            LOCAL["Local file path"]
            URL["Image URL"]
        end
        
        subgraph "Value Options for Text"
            PROMPT["Text prompt string"]
        end
        
        IMG_TYPE --> LOCAL
        IMG_TYPE --> URL
        TXT_TYPE --> PROMPT
    end
```

**Message Format Specification:**

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Message type: `"image"` or `"text"` |
| `value` | `str` | For `"image"`: local path or URL<br>For `"text"`: prompt string |

#### Example Messages

```python
# Single image with text prompt
IMAGE_PTH = 'assets/apple.jpg'
msg1 = [
    dict(type='image', value=IMAGE_PTH),
    dict(type='text', value='What is in this image?')
]

# Multiple images with text
IMAGE_URL = 'https://raw.githubusercontent.com/open-compass/VLMEvalKit/main/assets/apple.jpg'
msg2 = [
    dict(type='image', value=IMAGE_URL),
    dict(type='image', value=IMAGE_URL),
    dict(type='text', value='How many apples are there in these images?')
]

# Simplified string list format (auto-converted)
msg3 = [IMAGE_PTH, 'What is in this image?']
```

VLMEvalKit also accepts simplified string lists that are automatically converted to the dictionary format.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:64-97]()

---

### Model Class Structure

All VLM implementations are located in the `vlmeval/vlm` directory. A minimal model integration requires inheriting from an appropriate base class and implementing `generate_inner`.

```mermaid
flowchart TB
    subgraph "VLM Class Hierarchy"
        BASE["Base VLM Class"]
        CUSTOM["Custom VLM Implementation"]
        
        BASE --> CUSTOM
        
        subgraph "Mandatory Method"
            GEN["generate_inner(msgs, dataset)"]
        end
        
        subgraph "Optional Methods"
            USE["use_custom_prompt(dataset)"]
            BUILD["build_prompt(line, dataset)"]
            CHAT["chat_inner(message, dataset)"]
        end
        
        subgraph "Class Attributes"
            INTERLEAVE["INTERLEAVE = True/False"]
        end
        
        CUSTOM --> GEN
        CUSTOM -.optional.-> USE
        CUSTOM -.optional.-> BUILD
        CUSTOM -.optional.-> CHAT
        CUSTOM -.optional.-> INTERLEAVE
    end
    
    subgraph "Evaluation Pipeline"
        REGISTRY["Model Registry<br>vlmeval/config.py"]
        EVAL["Evaluation Script"]
        
        REGISTRY --> EVAL
        EVAL --> GEN
    end
```

**Key Class Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `INTERLEAVE` | `bool` | Set to `False` if model doesn't support interleaved images/text |

When `INTERLEAVE = False`, use `self.message_to_promptimg(message, dataset=dataset)` to extract the first image and concatenated text.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:62-70]()

---

## Handling Non-Interleaved Models

Many VLMs do not support multiple images or interleaved image-text sequences. VLMEvalKit provides helper methods for these cases.

```mermaid
sequenceDiagram
    participant EP as "Evaluation Pipeline"
    participant VLM as "VLM Class"
    participant HELPER as "message_to_promptimg"
    
    Note over VLM: INTERLEAVE = False
    
    EP->>VLM: "generate_inner(msgs, dataset)"
    activate VLM
    
    VLM->>HELPER: "message_to_promptimg(msgs, dataset)"
    activate HELPER
    
    Note over HELPER: Extract first image<br>Concatenate text messages
    
    HELPER-->>VLM: "(prompt_str, image_path)"
    deactivate HELPER
    
    VLM->>VLM: "Model-specific inference"
    
    VLM-->>EP: "prediction: str"
    deactivate VLM
```

**Implementation Pattern:**

```python
class MyVLM:
    INTERLEAVE = False  # Model doesn't support interleaving
    
    def generate_inner(self, msgs, dataset=None):
        # Extract first image and concatenated text
        prompt, image_path = self.message_to_promptimg(msgs, dataset=dataset)
        
        # Use model-specific inference
        response = self.model.generate(image_path, prompt)
        return response
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:70-71]()

---

## Optional Features

### Custom Prompt Building

Models can implement custom prompt building strategies for specific datasets by implementing two optional methods:

```mermaid
graph TB
    subgraph "Custom Prompt System"
        DATASET["dataset: str"]
        
        USE_CHECK["use_custom_prompt(dataset)"]
        BUILD["build_prompt(line, dataset)"]
        DEFAULT["Default Prompt Builder"]
        CUSTOM["Custom Prompt Builder"]
        
        DATASET --> USE_CHECK
        
        USE_CHECK -->|"returns True"| BUILD
        USE_CHECK -->|"returns False"| DEFAULT
        
        BUILD --> CUSTOM
        DEFAULT --> |"standard format"| OUTPUT1["Multi-modal Message"]
        CUSTOM --> |"dataset-specific"| OUTPUT2["Multi-modal Message"]
    end
    
    subgraph "Input Data"
        LINE["line: dict<br>sample data"]
        LINE --> BUILD
    end
```

**Method Specifications:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `use_custom_prompt(dataset)` | `bool` | Check if custom prompt should be used for this dataset |
| `build_prompt(line, dataset)` | `list[dict]` | Build custom multi-modal message for the sample |

**Implementation Example:**

```python
def use_custom_prompt(self, dataset):
    """Return True for datasets requiring custom prompts"""
    custom_datasets = ['MMBench', 'SEEDBench_IMG']
    return dataset in custom_datasets

def build_prompt(self, line, dataset=None):
    """Build dataset-specific prompt"""
    if dataset == 'MMBench':
        # Custom MMBench prompt format
        prompt = f"Question: {line['question']}\nOptions: {line['options']}"
    else:
        prompt = line['question']
    
    return [
        dict(type='image', value=line['image_path']),
        dict(type='text', value=prompt)
    ]
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:99-107]()

---

### Multi-Turn Chat Support

Models can optionally support multi-turn chat evaluation by implementing the `chat_inner(message, dataset)` method.

```mermaid
sequenceDiagram
    participant USER as "User"
    participant EVAL as "Evaluation Pipeline"
    participant VLM as "VLM.chat_inner"
    
    Note over EVAL: Build chat history
    
    EVAL->>VLM: "[{role:'user', content:msg1}]"
    VLM-->>EVAL: "response1"
    
    EVAL->>VLM: "[{role:'user', content:msg1},<br>{role:'assistant', content:response1},<br>{role:'user', content:msg2}]"
    VLM-->>EVAL: "response2"
    
    EVAL->>VLM: "[..., {role:'user', content:msg3}]"
    VLM-->>EVAL: "response3"
    
    Note over VLM: Last role must be 'user'<br>Roles alternate: user/assistant
```

**Chat Message Format:**

```python
message = [
    dict(role='user', content=msg1),
    dict(role='assistant', content=msg2),
    dict(role='user', content=msg3),
    dict(role='assistant', content=msg4),
    # ... must end with user role
    dict(role='user', content=msgn),
]

response = model.chat(message)
```

**Requirements:**
- Message list must contain an odd number of utterances
- Roles must alternate between `"user"` and `"assistant"`
- Last message must have role `"user"`
- Each `content` field is a multi-modal message in the standard format

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:108-126]()

---

## Implementation Patterns by Model Type

### Pattern 1: Non-Interleaved Local Model

For models that do not support multiple images or interleaved content.

```mermaid
graph LR
    subgraph "Example: glm-4v-9b"
        CLASS["GLM4v9BModel"]
        INTERLEAVE_FLAG["INTERLEAVE = False"]
        GEN_METHOD["generate_inner()"]
        MSG_TO_PROMPT["message_to_promptimg()"]
        
        CLASS --> INTERLEAVE_FLAG
        CLASS --> GEN_METHOD
        GEN_METHOD --> MSG_TO_PROMPT
    end
    
    subgraph "Characteristics"
        NO_MULTI["Single image only"]
        NO_INTER["No interleaving"]
        NO_CUSTOM["No custom prompts"]
    end
    
    CLASS -.exhibits.-> NO_MULTI
    CLASS -.exhibits.-> NO_INTER
    CLASS -.exhibits.-> NO_CUSTOM
```

**Example PR:** [[Model] Support glm-4v-9b](https://github.com/open-compass/VLMEvalKit/pull/221)

**Key Features:**
- Sets `INTERLEAVE = False`
- Uses `message_to_promptimg()` helper
- Implements only `generate_inner()`
- No custom prompt building

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:130]()

---

### Pattern 2: Interleaved Model with Custom Prompts

For advanced models supporting interleaved content and dataset-specific prompts.

```mermaid
graph TB
    subgraph "Example: MiniCPM-Llama3-V-2.5"
        CLASS2["MiniCPMLlama3V25"]
        INTERLEAVE_FLAG2["INTERLEAVE = True"]
        GEN_METHOD2["generate_inner()"]
        USE_CUSTOM["use_custom_prompt()"]
        BUILD_PROMPT["build_prompt()"]
        
        CLASS2 --> INTERLEAVE_FLAG2
        CLASS2 --> GEN_METHOD2
        CLASS2 --> USE_CUSTOM
        CLASS2 --> BUILD_PROMPT
        
        USE_CUSTOM -.controls.-> BUILD_PROMPT
    end
    
    subgraph "Characteristics"
        MULTI["Multiple images"]
        INTER["Interleaved support"]
        CUSTOM["Dataset-specific prompts"]
    end
    
    CLASS2 -.exhibits.-> MULTI
    CLASS2 -.exhibits.-> INTER
    CLASS2 -.exhibits.-> CUSTOM
```

**Example PR:** [Add MiniCPM-Llama3-V-2.5](https://github.com/open-compass/VLMEvalKit/pull/205)

**Key Features:**
- Sets `INTERLEAVE = True`
- Handles multiple interleaved images
- Implements `use_custom_prompt()` and `build_prompt()`
- Dataset-aware inference strategies

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:131]()

---

### Pattern 3: API-Based Models

For proprietary models accessed through API endpoints.

```mermaid
graph TB
    subgraph "Example: GLM-V API"
        API_CLASS["GLMVAPIModel"]
        API_KEY["API Key Configuration"]
        RATE_LIMIT["Rate Limiting"]
        GEN_API["generate_inner()"]
        HTTP_CLIENT["HTTP Client"]
        
        API_CLASS --> API_KEY
        API_CLASS --> RATE_LIMIT
        API_CLASS --> GEN_API
        GEN_API --> HTTP_CLIENT
    end
    
    subgraph "API Configuration"
        ENV_FILE[".env file"]
        API_ENDPOINT["API Endpoint URL"]
        AUTH["Authentication"]
        
        ENV_FILE --> API_KEY
        API_ENDPOINT --> HTTP_CLIENT
        AUTH --> HTTP_CLIENT
    end
    
    subgraph "Error Handling"
        RETRY["Retry Logic"]
        TIMEOUT["Timeout Handling"]
        FALLBACK["Fallback Strategies"]
        
        HTTP_CLIENT --> RETRY
        HTTP_CLIENT --> TIMEOUT
        HTTP_CLIENT --> FALLBACK
    end
```

**Example PR:** [Feature add glmv](https://github.com/open-compass/VLMEvalKit/pull/201)

**Key Features:**
- API authentication and key management
- HTTP request/response handling
- Rate limiting and retry logic
- Error handling and timeouts
- Cost tracking (optional)

**API Configuration Requirements:**
- Store API keys in `.env` file (see [API Keys and Credentials](#4.2))
- Configure endpoint URLs in model class
- Implement proper error handling for API failures

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:132]()

---

## Model Registration and Configuration

After implementing the VLM class, you must register it in the VLMEvalKit configuration system.

```mermaid
graph TB
    subgraph "Registration Process"
        IMPL["Implement VLM Class<br>vlmeval/vlm/your_model.py"]
        IMPORT["Import in<br>vlmeval/vlm/__init__.py"]
        REGISTER["Register in<br>vlmeval/config.py"]
        
        IMPL --> IMPORT
        IMPORT --> REGISTER
    end
    
    subgraph "Configuration Registry"
        CONFIG["vlmeval/config.py"]
        SUPPORTED["supported_VLM dict"]
        MODEL_NAME["Model identifier"]
        MODEL_CLASS["Model class reference"]
        
        CONFIG --> SUPPORTED
        SUPPORTED --> MODEL_NAME
        MODEL_NAME --> MODEL_CLASS
    end
    
    subgraph "Usage"
        CLI["Command Line"]
        RUN_SCRIPT["run.py"]
        EVAL_PIPELINE["Evaluation Pipeline"]
        
        CLI --> RUN_SCRIPT
        RUN_SCRIPT --> SUPPORTED
        SUPPORTED --> EVAL_PIPELINE
    end
    
    REGISTER --> SUPPORTED
```

**Registration Steps:**

1. **Implement VLM class** in `vlmeval/vlm/your_model.py`
2. **Import in module init** at `vlmeval/vlm/__init__.py`:
   ```python
   from .your_model import YourModel
   ```
3. **Register in config** at `vlmeval/config.py`:
   ```python
   supported_VLM = {
       'your_model': YourModel,
       'your_model_variant': partial(YourModel, config='variant'),
       # ... other models
   }
   ```

**Model Naming Conventions:**

| Pattern | Example | Purpose |
|---------|---------|---------|
| Base name | `'llava-uhd'` | Default configuration |
| Variant name | `'llava-uhd-144-7b'` | Specific size/version |
| API name | `'gpt4v'` | API-based model |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:58-60]()

---

## Implementation Checklist

Use this checklist when integrating a new VLM:

### Mandatory Requirements

- [ ] Create model class in `vlmeval/vlm/your_model.py`
- [ ] Implement `generate_inner(msgs, dataset=None)` method
- [ ] Handle multi-modal message format correctly
- [ ] Set `INTERLEAVE` attribute appropriately
- [ ] Import class in `vlmeval/vlm/__init__.py`
- [ ] Register in `vlmeval/config.py`

### Optional Features

- [ ] Implement `use_custom_prompt(dataset)` if needed
- [ ] Implement `build_prompt(line, dataset)` for custom prompts
- [ ] Implement `chat_inner(message, dataset)` for multi-turn support
- [ ] Add dataset-specific inference strategies
- [ ] Configure API keys (for API models)

### Testing and Validation

- [ ] Test on a small benchmark subset
- [ ] Verify output format is valid string
- [ ] Check handling of edge cases (empty images, long prompts)
- [ ] Validate interleaved input handling (if applicable)
- [ ] Run full evaluation on at least one benchmark
- [ ] Compare results with expected performance

### Documentation and Contribution

- [ ] Add model description to `vlmeval/config.py` comments
- [ ] Update model support list in documentation
- [ ] Run pre-commit checks before submitting PR
- [ ] Include example usage in PR description

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:134-144]()

---

## Pre-Commit Checks

Before submitting a pull request to add a new VLM, run the pre-commit checks to ensure code quality:

```bash
# Install pre-commit hook
pip install pre-commit
pre-commit install

# Run checks on all files
pre-commit run --all-files

# If checks pass, commit your changes
git add .
git commit -m "Add support for YourModel"
```

**Pre-commit checks include:**
- Code formatting (black, isort)
- Linting (flake8)
- Type checking
- Import sorting
- Trailing whitespace removal

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:134-144]()

---

## Complete Integration Example

This example shows a minimal but complete VLM integration:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Code as "vlmeval/vlm/example.py"
    participant Init as "__init__.py"
    participant Config as "config.py"
    participant Eval as "Evaluation System"
    
    Dev->>Code: "1. Implement ExampleVLM"
    Note over Code: class ExampleVLM:<br>  INTERLEAVE = True<br>  def generate_inner(...)
    
    Dev->>Init: "2. Import model"
    Note over Init: from .example import ExampleVLM
    
    Dev->>Config: "3. Register model"
    Note over Config: supported_VLM = {<br>  'example': ExampleVLM<br>}
    
    Dev->>Dev: "4. Run pre-commit"
    Note over Dev: pre-commit run --all-files
    
    Dev->>Eval: "5. Test integration"
    Note over Eval: python run.py --model example<br>  --data MMBench_DEV_EN
    
    Eval->>Code: "Call generate_inner()"
    Code-->>Eval: "Return predictions"
    
    Eval->>Dev: "Output results.xlsx"
    
    Dev->>Dev: "6. Submit PR"
    Note over Dev: Include test results<br>and example usage
```

**File Structure:**
```
vlmeval/
├── vlm/
│   ├── __init__.py          # Import your model
│   ├── example.py           # Your model implementation
│   └── ...
├── config.py                # Register your model
└── ...
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:58-144]()

---

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `KeyError: 'your_model'` | Model not registered | Add to `supported_VLM` in `config.py` |
| Multi-image support error | `INTERLEAVE = True` but not handled | Implement proper interleave logic or set `INTERLEAVE = False` |
| Custom prompt not applied | `use_custom_prompt()` not implemented | Implement both `use_custom_prompt()` and `build_prompt()` |
| API timeout | No retry logic | Add exponential backoff retry mechanism |
| Memory overflow | Large images not resized | Add image preprocessing/resizing in `generate_inner()` |
| Type error on output | Returning non-string | Ensure `generate_inner()` returns `str` type |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-144]()

---

# Page: Evaluation Methods

# Evaluation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/README.md](VLMEvalKit/README.md)
- [VLMEvalKit/docs/en/get_started/Quickstart.md](VLMEvalKit/docs/en/get_started/Quickstart.md)

</details>



## Purpose and Scope

This page documents the evaluation methods used by VLMEvalKit to assess Large Vision-Language Model (VLM) performance across various benchmarks. VLMEvalKit supports two primary evaluation approaches: **exact matching** for structured tasks and **LLM-based answer extraction** for open-ended responses. 

For information about supported benchmarks and datasets, see [Supported Benchmarks](#3.4). For details on implementing custom benchmarks, see [Implementing Custom Benchmarks](#3.5.1).

**Sources:** [VLMEvalKit/README.md:24-24](), [VLMEvalKit/docs/en/get_started/Quickstart.md:19-19]()

## Evaluation Paradigm Overview

VLMEvalKit adopts a **generation-based evaluation** approach for all VLMs, rather than perplexity-based or classification-based methods. This means that models generate free-form text responses, which are then processed to extract answers using one of two methods.

```mermaid
graph TB
    VLM["VLM Model<br/>(generate_inner function)"]
    PROMPT["Prompt + Image(s)"]
    OUTPUT["Generated Text Response"]
    DECISION{"API Keys<br/>Configured?"}
    EXACT["Exact Matching<br/>Mode"]
    LLM_JUDGE["LLM-Based<br/>Answer Extraction"]
    ANSWER["Extracted Answer"]
    METRIC["Metric Calculation"]
    
    PROMPT --> VLM
    VLM --> OUTPUT
    OUTPUT --> DECISION
    DECISION -->|No| EXACT
    DECISION -->|Yes| LLM_JUDGE
    EXACT --> ANSWER
    LLM_JUDGE --> ANSWER
    ANSWER --> METRIC
```

**Diagram: Evaluation Paradigm Decision Flow**

The system automatically selects the evaluation method based on whether API keys for a judge LLM are configured. If API keys are present in the environment, LLM-based extraction is used; otherwise, the system falls back to exact matching mode.

**Sources:** [VLMEvalKit/README.md:24-24](), [VLMEvalKit/README.md:90-90]()

## Exact Matching Mode

### When Exact Matching Is Used

Exact matching mode is the fallback evaluation method when no judge LLM API keys are configured. It searches for specific strings in the model's output to identify the answer.

**Limitations:** Exact matching can **only** be applied to:
- **Yes-or-No questions** (Y/N tasks)
- **Multiple-choice questions** (MCQ tasks)

This mode is not suitable for open-ended tasks like VQA (Visual Question Answering) or caption generation.

**Sources:** [VLMEvalKit/README.md:90-90](), [VLMEvalKit/docs/en/get_started/Quickstart.md:19-19]()

### How Exact Matching Works

```mermaid
graph LR
    OUTPUT["Model Output Text"]
    SEARCH["String Search"]
    MCQ["Find: 'A', 'B', 'C', 'D'"]
    YN["Find: 'Yes', 'No'"]
    EXTRACT["Extracted Answer"]
    FAIL["Extraction Failed"]
    
    OUTPUT --> SEARCH
    SEARCH --> MCQ
    SEARCH --> YN
    MCQ --> EXTRACT
    YN --> EXTRACT
    SEARCH -.no match.-> FAIL
```

**Diagram: Exact Matching Process**

The exact matching algorithm searches for predefined answer tokens in the generated text:
- For multiple-choice questions: searches for option letters ("A", "B", "C", "D", etc.)
- For yes-or-no questions: searches for "Yes" or "No" keywords

**Sources:** [VLMEvalKit/README.md:90-90]()

### Applicable Benchmarks

Benchmarks that support exact matching evaluation include:

| Task Type | Benchmark Examples |
|-----------|-------------------|
| MCQ | MMBench, MMStar, SEEDBench, MMMU, AI2D, RealWorldQA |
| Y/N | MME, HallusionBench, POPE |

**Sources:** [VLMEvalKit/README.md:56-80]()

## LLM-Based Answer Extraction

### When LLM-Based Extraction Is Used

LLM-based answer extraction is activated when API keys for a judge LLM are configured in the environment. This method uses a language model to parse the VLM's free-form response and extract a structured answer.

**Advantages:**
- Works with all task types, including open-ended VQA and caption generation
- More robust to variations in response format
- Can handle complex reasoning outputs

**Sources:** [VLMEvalKit/README.md:90-90](), [VLMEvalKit/docs/en/get_started/Quickstart.md:19-19]()

### LLM Judge Architecture

```mermaid
graph TB
    subgraph "VLM Response Processing"
        VLM_OUT["VLM Generated Response"]
        CONTEXT["Question + Context"]
    end
    
    subgraph "Judge LLM Options"
        API_JUDGE["API-Based Judge<br/>(GPT-4, etc.)"]
        LOCAL_JUDGE["Local Judge<br/>(via LMDeploy)"]
    end
    
    subgraph "Extraction Process"
        JUDGE_PROMPT["Judge Prompt Template"]
        PARSE["Parse Response"]
        VALIDATE["Validate Answer"]
    end
    
    EXTRACT_ANS["Extracted Answer"]
    
    VLM_OUT --> JUDGE_PROMPT
    CONTEXT --> JUDGE_PROMPT
    JUDGE_PROMPT --> API_JUDGE
    JUDGE_PROMPT --> LOCAL_JUDGE
    API_JUDGE --> PARSE
    LOCAL_JUDGE --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> EXTRACT_ANS
```

**Diagram: LLM-Based Answer Extraction Architecture**

The judge LLM receives both the original question/context and the VLM's response, then extracts a structured answer according to the task type (MCQ letter, yes/no, numerical score, etc.).

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:112-152]()

### Applicable Benchmarks

LLM-based extraction supports all benchmark types:

| Task Type | Benchmark Examples |
|-----------|-------------------|
| VQA | MM-Vet, TextVQA, DocVQA, ChartQA, OCRVQA |
| Caption | COCO Caption |
| MCQ | All MCQ benchmarks (as fallback) |
| Y/N | All Y/N benchmarks (as fallback) |

**Sources:** [VLMEvalKit/README.md:56-80]()

## Judge LLM Configuration

### API-Based Judge LLMs

To use API-based judge LLMs, configure the appropriate API keys in the `.env` file located at `$VLMEvalKit/.env`.

**Configuration File Structure:**

```bash
# OpenAI API (GPT-4, GPT-4o, etc.)
OPENAI_API_KEY=your_key_here
OPENAI_API_BASE=https://api.openai.com/v1

# Alternative API providers
DASHSCOPE_API_KEY=    # Qwen-VL APIs
GOOGLE_API_KEY=        # Gemini
GLMV_API_KEY=          # GLM
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:22-49]()

### Local Judge LLMs

VLMEvalKit supports deploying a local judge LLM using [LMDeploy](https://github.com/InternLM/lmdeploy), which provides an OpenAI-compatible API interface.

**Deployment Process:**

```mermaid
graph TB
    subgraph "Installation"
        INSTALL["pip install lmdeploy openai"]
    end
    
    subgraph "Deployment"
        DEPLOY["lmdeploy serve api_server<br/>internlm/internlm2-chat-1_8b<br/>--server-port 23333"]
        AUTO_DL["Automatic Model Download<br/>from HuggingFace"]
    end
    
    subgraph "Model Registration"
        GET_NAME["Get model name via<br/>OpenAI client API"]
        REGISTER["Register model_name"]
    end
    
    subgraph "Environment Configuration"
        ENV_KEY["OPENAI_API_KEY=sk-123456"]
        ENV_BASE["OPENAI_API_BASE=<br/>http://0.0.0.0:23333/v1/chat/completions"]
        ENV_LOCAL["LOCAL_LLM=model_name"]
    end
    
    subgraph "Evaluation"
        RUN["run.py with local judge"]
    end
    
    INSTALL --> DEPLOY
    DEPLOY --> AUTO_DL
    AUTO_DL --> GET_NAME
    GET_NAME --> REGISTER
    REGISTER --> ENV_KEY
    ENV_KEY --> ENV_BASE
    ENV_BASE --> ENV_LOCAL
    ENV_LOCAL --> RUN
```

**Diagram: Local Judge LLM Deployment Flow**

**Step-by-step Configuration:**

1. **Install Dependencies** [VLMEvalKit/docs/en/get_started/Quickstart.md:115-118]()
   ```bash
   pip install lmdeploy openai
   ```

2. **Deploy Local Judge** [VLMEvalKit/docs/en/get_started/Quickstart.md:120-123]()
   ```bash
   lmdeploy serve api_server internlm/internlm2-chat-1_8b --server-port 23333
   ```

3. **Retrieve Model Name** [VLMEvalKit/docs/en/get_started/Quickstart.md:125-133]()
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key='sk-123456',
       base_url="http://0.0.0.0:23333/v1"
   )
   model_name = client.models.list().data[0].id
   ```

4. **Configure Environment** [VLMEvalKit/docs/en/get_started/Quickstart.md:135-140]()
   ```bash
   OPENAI_API_KEY=sk-123456
   OPENAI_API_BASE=http://0.0.0.0:23333/v1/chat/completions
   LOCAL_LLM=<model_name>
   ```

**GPU Isolation:** For systems with limited GPU memory, you can deploy the judge LLM on one GPU and run VLM evaluation on others using `CUDA_VISIBLE_DEVICES`:

```bash
CUDA_VISIBLE_DEVICES=0 lmdeploy serve api_server internlm/internlm2-chat-1_8b --server-port 23333
CUDA_VISIBLE_DEVICES=1,2,3 torchrun --nproc-per-node=3 run.py --data HallusionBench --model qwen_chat --verbose
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:112-152]()

### Supported Judge LLM Models

Any model that can be deployed via LMDeploy or provides an OpenAI-compatible API can serve as a judge LLM, including:
- OpenAI models (GPT-4, GPT-4o, GPT-4o-mini)
- Open-source models (InternLM, Qwen, Llama, etc.)
- Quantized models (via LMDeploy's quantization support)
- Private/custom LLMs

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:152-153]()

## Complete Evaluation Flow

```mermaid
graph TB
    subgraph "run.py Execution"
        CLI["Command Line Args<br/>--data, --model, --mode"]
        CONFIG["Load Config<br/>vlmeval/config.py"]
    end
    
    subgraph "Model Loading"
        REGISTRY["supported_VLM Registry"]
        MODEL_INST["Instantiate VLM"]
    end
    
    subgraph "Data Loading"
        DATASET["Load Dataset<br/>dataset_config.py"]
        SAMPLES["Test Samples"]
    end
    
    subgraph "Inference"
        GEN_INNER["model.generate_inner<br/>(images, prompt)"]
        VLM_OUT["VLM Output Text"]
    end
    
    subgraph "Answer Extraction"
        CHECK_API{"Judge LLM<br/>Configured?"}
        EXACT_MATCH["Exact Matching<br/>Pattern Search"]
        LLM_EXTRACT["LLM Judge<br/>Answer Extraction"]
        ANSWER["Extracted Answer"]
    end
    
    subgraph "Evaluation"
        TASK_TYPE{"Task Type"}
        MCQ_EVAL["MCQ Accuracy"]
        YN_EVAL["Yes/No Accuracy"]
        VQA_EVAL["VQA Score"]
        CAPTION_EVAL["Caption Metrics<br/>(BLEU, CIDEr)"]
    end
    
    RESULTS["CSV Results File"]
    
    CLI --> CONFIG
    CONFIG --> REGISTRY
    REGISTRY --> MODEL_INST
    CLI --> DATASET
    DATASET --> SAMPLES
    
    MODEL_INST --> GEN_INNER
    SAMPLES --> GEN_INNER
    GEN_INNER --> VLM_OUT
    
    VLM_OUT --> CHECK_API
    CHECK_API -->|No| EXACT_MATCH
    CHECK_API -->|Yes| LLM_EXTRACT
    EXACT_MATCH --> ANSWER
    LLM_EXTRACT --> ANSWER
    
    ANSWER --> TASK_TYPE
    TASK_TYPE -->|MCQ| MCQ_EVAL
    TASK_TYPE -->|Y/N| YN_EVAL
    TASK_TYPE -->|VQA| VQA_EVAL
    TASK_TYPE -->|Caption| CAPTION_EVAL
    
    MCQ_EVAL --> RESULTS
    YN_EVAL --> RESULTS
    VQA_EVAL --> RESULTS
    CAPTION_EVAL --> RESULTS
```

**Diagram: Complete Evaluation Pipeline**

This diagram shows the end-to-end flow from command execution through `run.py` to final result generation, including the decision points for evaluation method selection.

**Sources:** [VLMEvalKit/README.md:24-90](), [VLMEvalKit/docs/en/get_started/Quickstart.md:64-111]()

## Task-Specific Evaluation Behavior

Different benchmark types have specific evaluation behaviors:

### Multiple-Choice Questions (MCQ)

| Aspect | Details |
|--------|---------|
| **Task Type** | MCQ |
| **Answer Format** | Single letter (A, B, C, D, etc.) |
| **Exact Match** | ✅ Supported - searches for option letters |
| **LLM Judge** | ✅ Supported - extracts option letter |
| **Metric** | Accuracy (correct selections / total questions) |
| **Example Benchmarks** | MMBench, MMStar, MMMU, ScienceQA |

**Sources:** [VLMEvalKit/README.md:54-80]()

### Yes-or-No Questions (Y/N)

| Aspect | Details |
|--------|---------|
| **Task Type** | Y/N |
| **Answer Format** | "Yes" or "No" |
| **Exact Match** | ✅ Supported - searches for "Yes"/"No" |
| **LLM Judge** | ✅ Supported - extracts binary decision |
| **Metric** | Accuracy (correct answers / total questions) |
| **Example Benchmarks** | MME, HallusionBench, POPE, AMBER |

**Sources:** [VLMEvalKit/README.md:54-80]()

### Visual Question Answering (VQA)

| Aspect | Details |
|--------|---------|
| **Task Type** | VQA |
| **Answer Format** | Free-form text |
| **Exact Match** | ❌ Not suitable |
| **LLM Judge** | ✅ Required |
| **Metric** | Task-dependent (accuracy, F1, etc.) |
| **Example Benchmarks** | MM-Vet, TextVQA, DocVQA, ChartQA, OCRVQA |

**Sources:** [VLMEvalKit/README.md:54-80]()

### Caption Generation

| Aspect | Details |
|--------|---------|
| **Task Type** | Caption |
| **Answer Format** | Natural language sentence |
| **Exact Match** | ❌ Not applicable |
| **LLM Judge** | ⚠️ Optional (metrics may be reference-based) |
| **Metric** | BLEU, METEOR, CIDEr, SPICE |
| **Example Benchmarks** | COCO Caption |

**Sources:** [VLMEvalKit/README.md:62-62]()

## Evaluation Mode Configuration

The `run.py` script supports different evaluation modes via the `--mode` argument:

```mermaid
graph LR
    RUN["run.py"]
    MODE_ALL["--mode all<br/>(default)"]
    MODE_INFER["--mode infer"]
    
    INFER["Inference Phase"]
    EVAL["Evaluation Phase"]
    CSV["Results CSV"]
    
    RUN --> MODE_ALL
    RUN --> MODE_INFER
    
    MODE_ALL --> INFER
    INFER --> EVAL
    EVAL --> CSV
    
    MODE_INFER --> INFER
    INFER -.stops here.-> INTERMEDIATE["Intermediate Output"]
```

**Diagram: Evaluation Mode Options**

**Mode Options:**
- `--mode all` (default): Performs both inference and evaluation in sequence
- `--mode infer`: Performs only inference, saving intermediate outputs for later evaluation

**Usage Examples:**

```bash
# Full evaluation (inference + metrics)
python run.py --data MMBench_DEV_EN --model idefics_80b_instruct --mode all

# Inference only (for later processing)
python run.py --data MMBench_DEV_EN --model idefics_80b_instruct --mode infer
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:70-88]()

## Error Handling and Limitations

### Judge LLM Quality Requirements

When using LLM-based extraction, the judge LLM must be capable of following instructions accurately. If the local judge LLM is not sufficiently capable:
- Answer extraction may fail
- Invalid answers may be produced
- Evaluation metrics may be incorrect

**Recommendation:** Use well-trained instruction-following models (e.g., InternLM2-Chat, GPT-3.5+, etc.) as judge LLMs.

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:151-151]()

### Exact Matching Limitations

Exact matching has inherent limitations:
1. **Cannot handle paraphrasing** - Model must output exact strings ("Yes" not "yes", "A" not "The answer is A")
2. **Limited to structured tasks** - Completely unsuitable for open-ended VQA or captions
3. **No reasoning validation** - Only checks for presence of answer token, not correctness of reasoning

**Sources:** [VLMEvalKit/README.md:90-90]()

### Reproducibility Considerations

VLMEvalKit prioritizes ease of use over exact reproduction of original benchmark scores. Key differences from original benchmark implementations:

1. **Evaluation Paradigm** - VLMEvalKit uses generation-based evaluation for all models, while some benchmarks (e.g., SEEDBench) use perplexity-based evaluation in their original papers
2. **Prompt Templates** - VLMEvalKit uses standardized prompts across models, while some models may have specific prompt templates that differ

For exact reproduction of published results, users may need to implement model-specific prompt templates (see [Integrating New VLMs](#3.5.2)).

**Sources:** [VLMEvalKit/README.md:182-184]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VLMEvalKit/docs/en/get_started/Quickstart.md](VLMEvalKit/docs/en/get_started/Quickstart.md)

</details>



This document provides comprehensive guidance on configuring the LLaVA-UHD repository environment, including both the LLaVA-UHD v2 model system and the VLMEvalKit evaluation framework. Configuration encompasses Python environment setup, dependency management, model checkpoint preparation, API key configuration, and model registry settings.

**Scope**: This page covers the overall configuration architecture and relationships between configuration files. For detailed setup procedures, see [Environment Setup](#4.1). For API key management, see [API Keys and Credentials](#4.2). For model-specific configurations, see [Model Configuration](#4.3).

## Configuration Architecture Overview

The LLaVA-UHD repository uses a multi-layered configuration system that separates concerns between environment setup, model paths, API credentials, and hyperparameter settings. Both LLaVA-UHD v2 and VLMEvalKit maintain their own configuration mechanisms that can operate independently or in tandem during evaluation.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ENV[".env file<br/>API Keys & Credentials"]
        CONFIG["vlmeval/config.py<br/>Model Registry"]
        YAML["vdim/configs/*.yaml<br/>Training Hyperparameters"]
        MISC["vlmeval/vlm/misc/*.py<br/>Model-Specific Configs"]
        GENCONFIG["generation_config.json<br/>LLM Generation Settings"]
    end
    
    subgraph "Dependency Layer"
        INSTALL["install.sh<br/>Package Installation"]
        CONDA["conda environment<br/>llava-uhd python=3.10"]
        REQUIREMENTS["requirements.txt<br/>Python Packages"]
    end
    
    subgraph "Model Asset Layer"
        PRETRAINED["pretrained_models/<br/>Base Models"]
        CHECKPOINTS["checkpoints_new/<br/>Trained Models"]
        VDIM_CKPT["clip-large-vdim.ckpt<br/>VDIM Module"]
        PROJECTOR["mm_projector.bin<br/>Multimodal Projector"]
    end
    
    subgraph "Data Layer"
        PLAYGROUND["playground/data/<br/>Training Data"]
        COCO["MS-COCO Stuff 2017<br/>VDIM Pre-training"]
        LAION["LAION-CC-SBU 558K<br/>Model Pre-training"]
        SFT["llava-uhd-v2-sft-data.json<br/>Fine-tuning"]
    end
    
    ENV -.loaded by.-> CONFIG
    CONFIG --> MISC
    YAML --> VDIM_CKPT
    INSTALL --> CONDA
    INSTALL --> REQUIREMENTS
    
    CONDA -.provides runtime for.-> CONFIG
    PRETRAINED -.referenced by.-> CONFIG
    CHECKPOINTS -.referenced by.-> CONFIG
    VDIM_CKPT -.referenced by.-> YAML
    PROJECTOR -.generated by.-> YAML
    
    PLAYGROUND --> COCO
    PLAYGROUND --> LAION
    PLAYGROUND --> SFT
    
    style ENV fill:#e1f5ff
    style CONFIG fill:#fff4e1
    style YAML fill:#e1f5ff
```

**Configuration Flow**: The system loads environment variables from `.env`, registers models in `vlmeval/config.py`, applies model-specific settings from `vlmeval/vlm/misc/`, and references model checkpoints from `pretrained_models/` or `checkpoints_new/`. Training hyperparameters are controlled via YAML files in `vdim/configs/`.

Sources: [README.md:60-81](), [VLMEvalKit/docs/en/get_started/Quickstart.md:7-61]()

## Configuration Workflow

The following diagram illustrates the complete configuration workflow from initial environment setup through model execution:

```mermaid
flowchart TB
    START["Repository Clone"]
    
    subgraph "Step 1: Environment Setup"
        CONDA_CREATE["conda create -n llava-uhd python=3.10<br/>conda activate llava-uhd"]
        INSTALL["sh install.sh<br/>Install dependencies"]
        VERIFY["Python 3.10 + required packages"]
    end
    
    subgraph "Step 2: Model Asset Preparation"
        DL_BASE["Download Base Models<br/>CLIP-ViT-L/14-336<br/>Vicuna-7B-v1.5 or Qwen2.0-7B"]
        PLACE_MODELS["Place in pretrained_models/"]
        EDIT_CONFIG["Edit generation_config.json<br/>Set do_sample=True"]
        DL_VDIM["Optional: Download<br/>clip-large-vdim.ckpt"]
        DL_PROJ["Optional: Download<br/>mm_projector.bin"]
    end
    
    subgraph "Step 3: Data Preparation"
        DL_COCO["Download MS-COCO Stuff 2017<br/>For VDIM pre-training"]
        DL_LAION["Download LAION-CC-SBU 558K<br/>For model pre-training"]
        DL_SFT["Download LLaVA-UHD-v2-SFT-Data<br/>llava-uhd-v2-sft-data.json + images"]
        PLACE_DATA["Place in playground/data/"]
    end
    
    subgraph "Step 4: VLMEvalKit Configuration"
        SETUP_ENV["Create VLMEvalKit/.env<br/>Add API keys"]
        CONFIG_VLM["Edit vlmeval/config.py<br/>Register model paths"]
        CONFIG_MISC["Edit vlmeval/vlm/misc/*.py<br/>Model-specific settings"]
    end
    
    subgraph "Step 5: Training Configuration"
        VDIM_YAML["Configure vdim/configs/vdim_upsampler.yaml<br/>VDIM hyperparameters"]
        TRAIN_SCRIPTS["Review vdim-pretrain.sh<br/>model-train.sh<br/>Set paths and arguments"]
    end
    
    subgraph "Ready for Execution"
        READY["System configured<br/>Ready for training/evaluation"]
    end
    
    START --> CONDA_CREATE
    CONDA_CREATE --> INSTALL
    INSTALL --> VERIFY
    
    VERIFY --> DL_BASE
    DL_BASE --> PLACE_MODELS
    PLACE_MODELS --> EDIT_CONFIG
    EDIT_CONFIG --> DL_VDIM
    DL_VDIM --> DL_PROJ
    
    VERIFY --> DL_COCO
    DL_COCO --> DL_LAION
    DL_LAION --> DL_SFT
    DL_SFT --> PLACE_DATA
    
    VERIFY --> SETUP_ENV
    SETUP_ENV --> CONFIG_VLM
    CONFIG_VLM --> CONFIG_MISC
    
    PLACE_MODELS --> VDIM_YAML
    PLACE_DATA --> TRAIN_SCRIPTS
    VDIM_YAML --> TRAIN_SCRIPTS
    
    DL_PROJ --> READY
    PLACE_DATA --> READY
    CONFIG_MISC --> READY
    TRAIN_SCRIPTS --> READY
```

**Workflow Stages**: Configuration proceeds through five stages: (1) environment initialization with conda and dependencies, (2) downloading and placing base model checkpoints, (3) preparing training datasets, (4) configuring VLMEvalKit for evaluation, and (5) setting training hyperparameters. Each stage must complete before training or evaluation can begin.

Sources: [README.md:60-81](), [VLMEvalKit/docs/en/get_started/Quickstart.md:7-61]()

## Key Configuration Files

The repository uses multiple configuration files for different purposes. Understanding their roles is essential for proper system setup:

| Configuration File | Purpose | Key Settings | Required For |
|-------------------|---------|--------------|--------------|
| `.env` | API credentials and keys | `OPENAI_API_KEY`, `DASHSCOPE_API_KEY`, `GOOGLE_API_KEY`, etc. | VLMEvalKit with API models |
| `vlmeval/config.py` | Model registry and paths | `supported_VLM` dictionary mapping model names to classes | VLMEvalKit evaluation |
| `vlmeval/vlm/misc/*.py` | Model-specific configurations | LLM paths, checkpoint paths for specific VLMs | Certain VLMs (MiniGPT-4, InstructBLIP) |
| `vdim/configs/vdim_upsampler.yaml` | VDIM training hyperparameters | Learning rate, batch size, upsampling factors | VDIM pre-training |
| `generation_config.json` | LLM generation behavior | `do_sample`, `temperature`, `top_p`, `max_new_tokens` | LLaVA-UHD v2 inference |
| `install.sh` | Dependency installation script | pip install commands for required packages | Environment setup |

### Configuration File Relationships

```mermaid
graph LR
    subgraph "Runtime Loading Sequence"
        A[".env"]
        B["vlmeval/config.py"]
        C["vlmeval/vlm/misc/*.py"]
        D["generation_config.json"]
        E["vdim/configs/vdim_upsampler.yaml"]
    end
    
    A -->|"loaded at import"| B
    B -->|"imports model classes"| C
    C -->|"loads during inference"| D
    E -->|"loaded during training"| B
    
    subgraph "Model Initialization"
        F["Model Constructor"]
        G["generate_inner method"]
    end
    
    B --> F
    C --> F
    D --> G
    F --> G
```

**Loading Order**: Environment variables from `.env` are loaded first, followed by model registration in `vlmeval/config.py`. Model-specific configurations in `vlmeval/vlm/misc/` are imported when model classes are instantiated. Generation parameters from `generation_config.json` are applied during inference. Training configurations from YAML files are loaded separately during the training phase.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:20-61]()

## Directory Structure for Configuration

The repository expects a specific directory structure for proper configuration:

```
LLaVA-UHD/
├── .env                                    # API keys (create manually)
├── install.sh                              # Dependency installation script
├── pretrained_models/                      # Base model checkpoints
│   ├── clip-vit-large-patch14-336/        # CLIP visual encoder
│   ├── vicuna-7b-v1.5/                    # Base LLM (Vicuna variant)
│   │   └── generation_config.json         # Must set do_sample=True
│   └── Qwen2.0-7B-Instruct/               # Base LLM (Qwen variant)
├── checkpoints_new/                        # Trained model outputs
│   └── llava-uhd-144-7b/                  # Example trained model
├── playground/data/                        # Training data root
│   ├── coco/                              # MS-COCO for VDIM
│   ├── blip_laion_cc_sbu_558k/           # Pre-training captions
│   └── llava-uhd-v2-sft-data.json        # Fine-tuning instructions
├── vdim/configs/                          # VDIM training configs
│   └── vdim_upsampler.yaml               # VDIM hyperparameters
├── VLMEvalKit/                            # Evaluation framework
│   ├── .env                               # VLMEvalKit API keys
│   ├── vlmeval/config.py                 # Model registry
│   └── vlmeval/vlm/misc/                 # Model-specific configs
└── scripts/                               # Training/eval scripts
    ├── vdim-pretrain.sh
    ├── model-train.sh
    └── eval.sh
```

**Path Requirements**: Base models must be placed in `pretrained_models/` with specific subdirectory names. Training data must be organized under `playground/data/`. Trained checkpoints are saved to `checkpoints_new/`. VLMEvalKit has its own `.env` file within the `VLMEvalKit/` subdirectory.

Sources: [README.md:68-78]()

## Model Path Configuration

Model paths are configured through two primary mechanisms: (1) direct path references in training scripts and (2) model registry entries in `vlmeval/config.py` for evaluation.

### LLaVA-UHD v2 Model Paths

Training scripts reference model paths via command-line arguments:

| Model Component | Configuration Method | Example Path |
|----------------|---------------------|--------------|
| Base LLM | `--model_name_or_path` | `./pretrained_models/vicuna-7b-v1.5` |
| Visual Encoder | `--vision_tower` | `./pretrained_models/clip-vit-large-patch14-336` |
| VDIM Checkpoint | `--vdim_model_path` | `./pretrained_models/clip-large-vdim.ckpt` |
| Pre-trained Projector | `--pretrain_mm_mlp_adapter` | `./checkpoints_new/projector/mm_projector.bin` |
| Output Directory | `--output_dir` | `./checkpoints_new/llava-uhd-v2-7b` |

**Path Resolution**: All paths are relative to the repository root. The `generation_config.json` file within the base LLM directory must be edited to set `"do_sample": true` to avoid checkpoint saving errors.

Sources: [README.md:68-69]()

### VLMEvalKit Model Registry

VLMEvalKit uses a centralized registry in `vlmeval/config.py` with the `supported_VLM` dictionary:

```mermaid
graph TB
    subgraph "Model Registration in vlmeval/config.py"
        REGISTRY["supported_VLM dictionary"]
        
        subgraph "API Models"
            GPT4V["'GPT4V' -> GPT4V class"]
            GEMINI["'GeminiProVision' -> GeminiProVision class"]
            CLAUDE["'Claude3V' -> Claude3V class"]
        end
        
        subgraph "PyTorch Models"
            LLAVA["'llava_v15_7b' -> LLaVA class"]
            QWEN["'qwen_chat' -> QwenVL class"]
            UHD["'llava-uhd-144-7b' -> LLaVA_UHD class"]
        end
        
        REGISTRY --> GPT4V
        REGISTRY --> GEMINI
        REGISTRY --> CLAUDE
        REGISTRY --> LLAVA
        REGISTRY --> QWEN
        REGISTRY --> UHD
    end
    
    subgraph "Model Configuration"
        PATHS["Model Paths in config.py"]
        MISC["vlmeval/vlm/misc/ configs"]
    end
    
    UHD -.requires.-> PATHS
    LLAVA -.requires.-> PATHS
    GPT4V -.requires.-> MISC
    GEMINI -.requires.-> MISC
    
    subgraph "Runtime Usage"
        RUNPY["run.py --model llava-uhd-144-7b"]
    end
    
    RUNPY --> REGISTRY
    REGISTRY -.instantiates.-> UHD
    PATHS -.loaded by.-> UHD
```

**Registry Structure**: Each model name (e.g., `'llava-uhd-144-7b'`) maps to a model class. PyTorch-based models require path configuration in `vlmeval/config.py` to locate checkpoints. API-based models require credentials in `.env`.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:52-60]()

## Environment Variables and Credentials

API credentials are managed through environment variables loaded from a `.env` file. VLMEvalKit supports two deployment modes:

### Supported API Keys

| Variable Name | Purpose | Required For |
|--------------|---------|--------------|
| `OPENAI_API_KEY` | OpenAI API authentication | GPT-4V, GPT-4o models |
| `OPENAI_API_BASE` | Custom OpenAI-compatible endpoints | Local LLM deployments |
| `DASHSCOPE_API_KEY` | Alibaba DashScope (Qwen-VL) | QwenVL API models |
| `GOOGLE_API_KEY` | Google Gemini API | Gemini-Pro-Vision models |
| `GLMV_API_KEY` | GLM-V API | GLM vision models |
| `REKA_API_KEY` | REKA API | REKA models |
| `STEPAI_API_KEY` | Step AI API | Step AI models |
| `SENSECHAT_AK`, `SENSECHAT_SK` | SenseChat authentication | SenseChat-V models |
| `HUNYUAN_SECRET_KEY`, `HUNYUAN_SECRET_ID` | Hunyuan Vision API | Hunyuan models |
| `LOCAL_LLM` | Local judge LLM model name | Local LLM-based evaluation |
| `EVAL_PROXY` | Proxy for API calls | Restricted network environments |

### Environment File Locations

```mermaid
graph TB
    subgraph "Two Separate .env Files"
        ROOT_ENV["Root .env<br/>Not currently used by default"]
        VLMEVAL_ENV["VLMEvalKit/.env<br/>Used by VLMEvalKit"]
    end
    
    subgraph "Loading Mechanism"
        PYTHON_DOTENV["python-dotenv library"]
        OS_ENVIRON["os.environ dictionary"]
    end
    
    VLMEVAL_ENV -->|"loaded by"| PYTHON_DOTENV
    PYTHON_DOTENV --> OS_ENVIRON
    
    subgraph "Consuming Code"
        CONFIG["vlmeval/config.py"]
        API_MODELS["vlmeval/vlm/*_api.py"]
    end
    
    OS_ENVIRON -->|"read by"| CONFIG
    OS_ENVIRON -->|"read by"| API_MODELS
```

**File Placement**: The `.env` file should be placed at `$VLMEvalKit/.env` (line 23 of Quickstart.md). Environment variables can alternatively be set directly in the shell before running scripts.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:17-49]()

## Training Configuration via YAML

VDIM training uses YAML configuration files located in `vdim/configs/`:

### VDIM Configuration Structure

```mermaid
graph TB
    subgraph "vdim/configs/vdim_upsampler.yaml"
        YAML["YAML Configuration File"]
        
        subgraph "Model Architecture"
            ENCODER["encoder: clip_large<br/>visual encoder type"]
            LAYERS["num_layers: 4<br/>upsampler depth"]
            DIM["hidden_dim: 1024<br/>feature dimensions"]
        end
        
        subgraph "Training Parameters"
            LR["learning_rate: 1e-4"]
            BATCH["batch_size: 32"]
            EPOCHS["epochs: 100"]
        end
        
        subgraph "Data Configuration"
            COCO_PATH["coco_root: playground/data/coco"]
            IMG_SIZE["image_size: 336"]
        end
        
        subgraph "Output Configuration"
            CKPT_DIR["checkpoint_dir: checkpoints/vdim"]
            LOG_DIR["log_dir: logs/vdim"]
        end
        
        YAML --> ENCODER
        YAML --> LAYERS
        YAML --> DIM
        YAML --> LR
        YAML --> BATCH
        YAML --> EPOCHS
        YAML --> COCO_PATH
        YAML --> IMG_SIZE
        YAML --> CKPT_DIR
        YAML --> LOG_DIR
    end
    
    subgraph "Loading in vdim-pretrain.sh"
        SCRIPT["vdim-pretrain.sh"]
        TRAINER["VDIM Trainer"]
    end
    
    YAML -->|"loaded by"| SCRIPT
    SCRIPT --> TRAINER
```

**YAML Loading**: The `vdim-pretrain.sh` script loads hyperparameters from `vdim/configs/vdim_upsampler.yaml`. All VDIM training settings including learning rate, batch size, and upsampling architecture are controlled through this file.

Sources: [README.md:83-86]()

## Generation Configuration

The `generation_config.json` file within base LLM directories controls text generation behavior during inference:

### Critical Generation Settings

| Parameter | Purpose | Required Value for LLaVA-UHD v2 | Impact |
|-----------|---------|----------------------------------|--------|
| `do_sample` | Enable sampling vs. greedy decoding | `true` | **Must be set to avoid checkpoint saving errors** |
| `temperature` | Randomness in sampling | `0.2` - `1.0` | Controls output diversity |
| `top_p` | Nucleus sampling threshold | `0.7` - `0.95` | Filters low-probability tokens |
| `max_new_tokens` | Maximum generation length | `512` - `2048` | Limits response length |

**Critical Requirement**: The README explicitly states that `do_sample` must be set to `True` in `generation_config.json` for Vicuna-7B-v1.5, otherwise checkpoint saving will fail during training.

Sources: [README.md:68-69]()

## Configuration Dependencies Between Systems

The following diagram shows how configuration settings flow between LLaVA-UHD v2 and VLMEvalKit during integrated evaluation:

```mermaid
sequenceDiagram
    participant USER as "User"
    participant SCRIPT as "eval.sh"
    participant VLMEVAL as "VLMEvalKit run.py"
    participant CONFIG as "vlmeval/config.py"
    participant MODEL as "LLaVA_UHD Model Class"
    participant CKPT as "checkpoints_new/llava-uhd-144-7b"
    participant ENV as ".env file"
    
    USER->>SCRIPT: sh eval.sh llava-uhd-144-7b
    SCRIPT->>VLMEVAL: python run.py --model llava-uhd-144-7b
    
    Note over VLMEVAL,CONFIG: Model Resolution Phase
    VLMEVAL->>CONFIG: Load supported_VLM registry
    CONFIG->>ENV: Load API keys if needed
    CONFIG->>CONFIG: Lookup 'llava-uhd-144-7b'
    CONFIG-->>VLMEVAL: Return MODEL class
    
    Note over VLMEVAL,MODEL: Model Initialization Phase
    VLMEVAL->>MODEL: Instantiate with config
    MODEL->>CONFIG: Read model_path from config
    MODEL->>CKPT: Load model weights
    CKPT-->>MODEL: Return loaded model
    MODEL-->>VLMEVAL: Ready for inference
    
    Note over VLMEVAL,MODEL: Evaluation Phase
    VLMEVAL->>MODEL: Call generate_inner with prompts
    MODEL->>MODEL: Apply generation_config.json
    MODEL-->>VLMEVAL: Return predictions
    VLMEVAL->>VLMEVAL: Extract answers using judge LLM
    
    Note over VLMEVAL,ENV: Judge LLM may use API keys from .env
```

**Integration Points**: The `eval.sh` script invokes VLMEvalKit's `run.py`, which loads the model registry from `vlmeval/config.py`. The model class reads checkpoint paths from the configuration and loads the trained model from `checkpoints_new/`. Generation parameters from `generation_config.json` are applied during inference. If LLM-based answer extraction is enabled, API keys from `.env` are used to call the judge LLM.

Sources: [README.md:98-114](), [VLMEvalKit/docs/en/get_started/Quickstart.md:62-110]()

## Configuration Summary Table

| Configuration Aspect | Primary File/Location | Secondary Files | Documented In |
|---------------------|----------------------|-----------------|---------------|
| Python Environment | `conda`, `install.sh` | `requirements.txt` | [Environment Setup](#4.1) |
| API Credentials | `VLMEvalKit/.env` | Environment variables | [API Keys and Credentials](#4.2) |
| Model Registry | `vlmeval/config.py` | - | [Model Configuration](#4.3) |
| Model Checkpoints | `pretrained_models/`, `checkpoints_new/` | - | [Model Configuration](#4.3) |
| VDIM Training | `vdim/configs/vdim_upsampler.yaml` | `vdim-pretrain.sh` | [Training Pipeline](#2.4) |
| Model Training | `model-train.sh` | Training scripts | [Training Pipeline](#2.4) |
| Generation Behavior | `generation_config.json` | LLM-specific configs | This page |
| Model-Specific Settings | `vlmeval/vlm/misc/*.py` | Model class files | [Model Configuration](#4.3) |

**Navigation**: For step-by-step setup instructions, proceed to [Environment Setup](#4.1). For API key configuration details, see [API Keys and Credentials](#4.2). For model path configuration and registry management, see [Model Configuration](#4.3).

Sources: [README.md:60-114](), [VLMEvalKit/docs/en/get_started/Quickstart.md:1-153]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [VLMEvalKit/docs/en/get_started/Quickstart.md](VLMEvalKit/docs/en/get_started/Quickstart.md)

</details>



This page describes the environment preparation and installation procedures required to run both the LLaVA-UHD v2 model training/inference pipeline and the VLMEvalKit evaluation framework. This includes Python environment configuration, dependency installation, model checkpoint preparation, and API key configuration.

For information about specific model configuration and paths, see [Model Configuration](#4.3). For API key setup details, see [API Keys and Credentials](#4.2).

---

## Overview

The LLaVA-UHD repository requires a properly configured Python environment with specific dependencies for two major systems: the LLaVA-UHD v2 model implementation and the VLMEvalKit evaluation toolkit. The setup process involves environment creation, dependency installation, model checkpoint preparation, and optional API configuration for evaluation.

---

## Python Environment Requirements

### Environment Creation Workflow

```mermaid
flowchart TB
    Start["Start Setup"]
    
    subgraph "Base Environment"
        CheckPython["Python 3.10 Required"]
        CreateConda["conda create -n llava-uhd"]
        ActivateConda["conda activate llava-uhd"]
    end
    
    subgraph "Dependency Installation"
        InstallScript["sh install.sh"]
        InstallVLMEval["pip install -e . (VLMEvalKit)"]
    end
    
    subgraph "Model Checkpoints"
        CLIPDownload["Download CLIP-ViT-L/14-336"]
        VicunaDownload["Download Vicuna-7B-v1.5"]
        PretrainedDir["Place in ./pretrained_models/"]
        ModifyConfig["Modify generation_config.json"]
    end
    
    subgraph "API Configuration"
        CreateEnv["Create .env file"]
        SetKeys["Configure API Keys"]
    end
    
    Start --> CheckPython
    CheckPython --> CreateConda
    CreateConda --> ActivateConda
    ActivateConda --> InstallScript
    InstallScript --> InstallVLMEval
    InstallVLMEval --> CLIPDownload
    CLIPDownload --> VicunaDownload
    VicunaDownload --> PretrainedDir
    PretrainedDir --> ModifyConfig
    ModifyConfig --> CreateEnv
    CreateEnv --> SetKeys
    SetKeys --> Complete["Setup Complete"]
```

**Diagram: Environment Setup Sequence**

The repository specifically requires **Python 3.10** for compatibility with dependencies. The setup follows a multi-stage process beginning with conda environment creation and culminating in API key configuration for optional evaluation features.

Sources: [README.md:60-71]()

---

## Conda Environment Setup

### Basic Installation Commands

The primary environment is created and activated using conda:

```bash
conda create -n llava-uhd python=3.10
conda activate llava-uhd
sh install.sh
```

The environment is named `llava-uhd` and must use Python 3.10. The `install.sh` script handles all dependency installation for the LLaVA-UHD v2 system.

**Key Environment Components:**

| Component | Purpose | Installation Method |
|-----------|---------|---------------------|
| Python 3.10 | Base interpreter | Specified in `conda create` |
| install.sh | LLaVA-UHD dependencies | Shell script execution |
| VLMEvalKit | Evaluation framework | `pip install -e .` in VLMEvalKit directory |

Sources: [README.md:62-66]()

---

## Dependency Management

### Installation Script Structure

```mermaid
flowchart LR
    subgraph "install.sh Execution"
        Script["install.sh"]
        
        subgraph "Core Dependencies"
            PyTorch["PyTorch + CUDA"]
            Transformers["transformers"]
            DeepSpeed["deepspeed"]
            Flash["flash-attn"]
        end
        
        subgraph "Vision Dependencies"
            OpenCV["opencv-python"]
            Pillow["Pillow"]
            Timm["timm"]
        end
        
        subgraph "Evaluation Tools"
            VLMKit["VLMEvalKit packages"]
        end
    end
    
    Script --> PyTorch
    Script --> Transformers
    Script --> DeepSpeed
    Script --> Flash
    Script --> OpenCV
    Script --> Pillow
    Script --> Timm
    Script --> VLMKit
```

**Diagram: Dependency Installation Flow**

The `install.sh` script at the repository root manages the installation of all required Python packages. This includes deep learning frameworks, vision processing libraries, and specialized attention mechanisms.

Sources: [README.md:65]()

---

## VLMEvalKit Installation

### Standalone VLMEvalKit Setup

For users who want to use VLMEvalKit independently or set it up separately:

```bash
git clone https://github.com/open-compass/VLMEvalKit.git
cd VLMEvalKit
pip install -e .
```

However, in the LLaVA-UHD repository, VLMEvalKit is already integrated. The installation is handled automatically when running the main `install.sh` script.

**Installation Modes:**

| Mode | Command | Use Case |
|------|---------|----------|
| Integrated | `sh install.sh` (root) | LLaVA-UHD v2 development and evaluation |
| Standalone | `pip install -e .` (VLMEvalKit/) | VLMEvalKit-only usage |

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:9-15]()

---

## Model Checkpoint Preparation

### Required Checkpoints

```mermaid
flowchart TB
    subgraph "Download Sources"
        HF["HuggingFace Hub"]
    end
    
    subgraph "Required Models"
        CLIP["openai/clip-vit-large-patch14-336"]
        Vicuna["lmsys/vicuna-7b-v1.5"]
    end
    
    subgraph "Local Storage"
        PretrainedDir["./pretrained_models/"]
        CLIPLocal["clip-vit-large-patch14-336/"]
        VicunaLocal["vicuna-7b-v1.5/"]
    end
    
    subgraph "Configuration Modification"
        GenConfig["generation_config.json"]
        SetDoSample["Set 'do_sample': true"]
    end
    
    HF --> CLIP
    HF --> Vicuna
    CLIP --> CLIPLocal
    Vicuna --> VicunaLocal
    CLIPLocal --> PretrainedDir
    VicunaLocal --> PretrainedDir
    VicunaLocal --> GenConfig
    GenConfig --> SetDoSample
```

**Diagram: Checkpoint Preparation Workflow**

### Checkpoint Requirements

Two pre-trained model checkpoints are required for LLaVA-UHD v2 training:

1. **CLIP-ViT-L/14-336**: Visual encoder from OpenAI
   - Source: https://huggingface.co/openai/clip-vit-large-patch14-336
   - Purpose: Base visual feature extraction

2. **Vicuna-7B-v1.5**: Language model backbone
   - Source: https://huggingface.co/lmsys/vicuna-7b-v1.5
   - Purpose: Text generation and language understanding

### Directory Structure

Both checkpoints must be placed in `./pretrained_models/`:

```
./pretrained_models/
├── clip-vit-large-patch14-336/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── ...
└── vicuna-7b-v1.5/
    ├── config.json
    ├── generation_config.json
    ├── pytorch_model.bin
    └── ...
```

### Critical Configuration Modification

In `./pretrained_models/vicuna-7b-v1.5/generation_config.json`, the `do_sample` parameter must be set to `true`:

```json
{
  "do_sample": true,
  ...
}
```

This modification prevents errors during training checkpoint saving. Without this change, the training process will fail when attempting to serialize the model configuration.

Sources: [README.md:68-69]()

---

## Environment Variables and Configuration Files

### Git Ignore Patterns

The repository's `.gitignore` file specifies which files and directories are excluded from version control:

**Environment-Related Exclusions:**

| Pattern | Purpose |
|---------|---------|
| `.env` | API keys and credentials |
| `.venv`, `venv/`, `env/` | Virtual environments |
| `__pycache__/` | Python bytecode cache |
| `*.pyc`, `*.pyo` | Compiled Python files |
| `.cache/` | Cache directories |

These patterns ensure sensitive configuration files and temporary files are not committed to the repository.

Sources: [.gitignore:1-163]()

### Environment File Structure

While not tracked in version control, the `.env` file is essential for API-based evaluation. The file should be created in the repository root:

```
$VLMEvalKit/.env
```

The environment file follows key-value format and is automatically loaded by VLMEvalKit during evaluation. See [API Keys and Credentials](#4.2) for detailed configuration.

Sources: [.gitignore:125](), [VLMEvalKit/docs/en/get_started/Quickstart.md:20-49]()

---

## Environment Verification

### Post-Installation Checks

After completing the installation, verify the environment with these checks:

**1. Python Version:**
```bash
python --version  # Should output: Python 3.10.x
```

**2. Package Installation:**
```bash
conda list | grep -E "(torch|transformers|deepspeed)"
```

**3. Directory Structure:**
```bash
ls -la ./pretrained_models/
```

**4. Configuration Files:**
```bash
cat ./pretrained_models/vicuna-7b-v1.5/generation_config.json | grep do_sample
```

**Expected Output:**
- Python 3.10.x installed
- PyTorch, transformers, and deepspeed packages present
- Both CLIP and Vicuna directories exist in `./pretrained_models/`
- `do_sample` set to `true` in generation_config.json

### Common Installation Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Wrong Python version | Import errors | Recreate conda environment with Python 3.10 |
| Missing checkpoints | FileNotFoundError during training | Download and place models in `./pretrained_models/` |
| Incorrect do_sample | Training checkpoint save failure | Edit `generation_config.json` manually |
| Flash attention build failure | Compilation errors | Check CUDA version compatibility |

For additional troubleshooting, refer to the [LLaVA issues](https://github.com/haotian-liu/LLaVA/issues) repository as mentioned in the main README.

Sources: [README.md:68-71]()

---

## Environment Persistence

### Activation Workflow

```mermaid
flowchart LR
    Start["Terminal Session"]
    Activate["conda activate llava-uhd"]
    Verify["python --version"]
    
    subgraph "Training Operations"
        VDIMTrain["sh vdim-pretrain.sh"]
        ModelTrain["sh model-train.sh"]
    end
    
    subgraph "Evaluation Operations"
        EvalScript["sh eval.sh"]
        VLMEval["sh VLMEvalKit/eval.sh"]
    end
    
    Start --> Activate
    Activate --> Verify
    Verify --> VDIMTrain
    Verify --> ModelTrain
    Verify --> EvalScript
    Verify --> VLMEval
```

**Diagram: Conda Environment Activation Flow**

The conda environment must be activated in each new terminal session before running any scripts:

```bash
conda activate llava-uhd
```

This ensures all installed dependencies are available in the Python path and that the correct Python interpreter is used.

Sources: [README.md:64]()

---

## System Requirements Summary

### Hardware and Software Prerequisites

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| Python | 3.10 | Exact version required |
| CUDA | 11.x or 12.x | For GPU acceleration |
| GPU Memory | 24GB+ recommended | For 7B model training |
| Disk Space | 100GB+ | For models, data, and checkpoints |
| Operating System | Linux (Ubuntu 20.04+) | Primary development platform |

### Package Management

The repository uses a combination of package managers:

- **conda**: Environment isolation and Python version management
- **pip**: Python package installation via `install.sh`
- **HuggingFace Hub**: Model checkpoint downloads

This hybrid approach provides environment isolation (conda) while maintaining compatibility with PyTorch ecosystem packages (pip).

Sources: [README.md:60-71](), [VLMEvalKit/docs/en/get_started/Quickstart.md:9-15]()

---

## Related Configuration

Once the base environment is set up, proceed to:

- **[API Keys and Credentials](#4.2)**: Configure API access for proprietary models and LLM judges
- **[Model Configuration](#4.3)**: Set up model paths and VLM-specific settings in `vlmeval/config.py`
- **[Training Pipeline](#2.4)**: Begin the three-stage training process
- **[VLMEvalKit Getting Started](#3.1)**: Run evaluation benchmarks

The environment setup described here is a prerequisite for all subsequent operations in the repository.

Sources: [README.md:60-71](), [VLMEvalKit/docs/en/get_started/Quickstart.md:1-153]()

---

# Page: API Keys and Credentials

# API Keys and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/get_started/Quickstart.md](VLMEvalKit/docs/en/get_started/Quickstart.md)

</details>



This document describes the configuration of API keys and credentials required for VLMEvalKit's evaluation pipeline. API keys serve two primary purposes: (1) enabling inference with proprietary API-based Vision-Language Models (VLMs), and (2) using LLM APIs as judges or choice extractors during evaluation. For general environment setup, see [Environment Setup](#4.1). For model-specific configuration beyond API keys, see [Model Configuration](#4.3).

## Overview

VLMEvalKit supports two evaluation modes that determine when API keys are required:

**Exact Matching Mode**: Pattern-based answer extraction that searches for specific strings ("Yes", "No", "A", "B", "C") in model outputs. No API keys required for evaluation, but still needed if using API-based VLMs for inference.

**LLM-based Extraction Mode**: Uses a judge LLM to parse and extract answers from free-form model outputs. Requires API keys for the judge LLM. This mode is necessary for open-ended tasks like VQA and caption evaluation.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:19-19]()

## API Key Usage Flow

The following diagram illustrates how API keys flow through the evaluation pipeline:

```mermaid
flowchart TB
    ENV[".env file or<br/>Environment Variables"]
    
    subgraph "API Key Types"
        VLM_KEYS["Proprietary VLM Keys<br/>OPENAI_API_KEY<br/>GOOGLE_API_KEY<br/>DASHSCOPE_API_KEY"]
        JUDGE_KEYS["Judge LLM Keys<br/>OPENAI_API_KEY<br/>OPENAI_API_BASE<br/>LOCAL_LLM"]
    end
    
    subgraph "run.py Evaluation Pipeline"
        INFERENCE["Model Inference<br/>vlmeval/config.py<br/>supported_VLM"]
        EXTRACTION["Answer Extraction<br/>Mode Selection"]
        
        EXACT["Exact Matching<br/>No API needed"]
        LLM_JUDGE["LLM-based Judge<br/>Requires API keys"]
    end
    
    subgraph "API Clients"
        VLM_API["API-based VLMs<br/>GPT-4v, Gemini, etc."]
        JUDGE_API["Judge LLM API<br/>GPT-3.5/4 or Local"]
    end
    
    ENV --> VLM_KEYS
    ENV --> JUDGE_KEYS
    
    VLM_KEYS --> VLM_API
    VLM_API --> INFERENCE
    
    INFERENCE --> EXTRACTION
    
    EXTRACTION --> EXACT
    EXTRACTION --> LLM_JUDGE
    
    JUDGE_KEYS --> JUDGE_API
    JUDGE_API --> LLM_JUDGE
```

**Evaluation Mode Selection**: If judge LLM API keys are configured, VLMEvalKit automatically uses LLM-based extraction. Without keys, it falls back to exact matching, which only works for Yes/No and multiple-choice tasks.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:19-19](), [VLMEvalKit/docs/en/get_started/Quickstart.md:52-54]()

## Configuration Methods

VLMEvalKit supports two methods for providing API keys:

### Method 1: .env File (Recommended)

Create a `.env` file in the `$VLMEvalKit` root directory:

```bash
# File location: $VLMEvalKit/.env
# This file is automatically loaded during inference and evaluation
```

The `.env` file is automatically loaded when running evaluation scripts. This method is preferred for persistent configuration and managing multiple keys.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:20-20]()

### Method 2: Environment Variables

Set keys directly in the shell environment:

```bash
export OPENAI_API_KEY="sk-..."
export GOOGLE_API_KEY="..."
```

This method is useful for CI/CD pipelines or temporary configurations.

## Supported API Keys

The following table lists all supported API keys for proprietary VLM services:

| Service | Environment Variable(s) | VLM Models | Notes |
|---------|------------------------|------------|-------|
| OpenAI | `OPENAI_API_KEY`<br/>`OPENAI_API_BASE` | GPT-4V, GPT-4o | Base URL configurable for proxies |
| Google Gemini | `GOOGLE_API_KEY` | Gemini-Pro-V, Gemini-1.5 | Requires Google Cloud credentials |
| Qwen/Tongyi | `DASHSCOPE_API_KEY` | QwenVL APIs | Alibaba Cloud DashScope |
| StepAI | `STEPAI_API_KEY` | Step-1V | - |
| Reka AI | `REKA_API_KEY` | Reka models | - |
| GLM | `GLMV_API_KEY` | GLMV | Zhipu AI |
| CongRong | `CW_API_BASE`<br/>`CW_API_KEY` | CongRong models | Requires both base URL and key |
| SenseChat | `SENSECHAT_AK`<br/>`SENSECHAT_SK` | SenseChat-V | Access Key and Secret Key |
| Tencent Hunyuan | `HUNYUAN_SECRET_KEY`<br/>`HUNYUAN_SECRET_ID` | Hunyuan-Vision | Tencent Cloud credentials |

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:22-49]()

### Example .env File

```bash
# API Keys of Proprietary VLMs
# QwenVL APIs
DASHSCOPE_API_KEY=your_dashscope_key_here

# Gemini w. Google Cloud Backends
GOOGLE_API_KEY=your_google_api_key_here

# OpenAI API
OPENAI_API_KEY=sk-your_openai_key_here
OPENAI_API_BASE=https://api.openai.com/v1

# StepAI API
STEPAI_API_KEY=your_stepai_key_here

# REKA API
REKA_API_KEY=your_reka_key_here

# GLMV API
GLMV_API_KEY=your_glmv_key_here

# CongRong API
CW_API_BASE=https://api.congrong.example.com
CW_API_KEY=your_congrong_key_here

# SenseChat-V API
SENSECHAT_AK=your_sensechat_access_key
SENSECHAT_SK=your_sensechat_secret_key

# Hunyuan-Vision API
HUNYUAN_SECRET_KEY=your_hunyuan_secret_key
HUNYUAN_SECRET_ID=your_hunyuan_secret_id

# Proxy for API calls during evaluation
EVAL_PROXY=http://your-proxy:port
```

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:22-49]()

## Proxy Configuration

The `EVAL_PROXY` environment variable enables routing API calls through a proxy server:

```bash
# In .env file
EVAL_PROXY=http://proxy.example.com:8080
```

This proxy is applied specifically during the evaluation stage for calling API-based models and judge LLMs.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:47-48]()

## Judge LLM Configuration

Judge LLMs extract structured answers from free-form model outputs. VLMEvalKit supports two judge LLM deployment modes:

### API-based Judge LLM (Default)

By default, VLMEvalKit uses OpenAI's GPT models as the judge. Configure with:

```bash
OPENAI_API_KEY=sk-your_key_here
OPENAI_API_BASE=https://api.openai.com/v1
```

The judge is invoked automatically when evaluating tasks that produce free-form responses (VQA, captioning, etc.).

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:112-113]()

### Local Judge LLM Deployment

For scenarios requiring reduced API costs or offline evaluation, deploy a local judge LLM using [LMDeploy](https://github.com/InternLM/lmdeploy):

```mermaid
flowchart LR
    subgraph "Local Deployment Setup"
        INSTALL["Install Dependencies<br/>pip install lmdeploy openai"]
        DEPLOY["Deploy Server<br/>lmdeploy serve api_server"]
        GET_NAME["Get Model Name<br/>OpenAI client.models.list"]
        CONFIG_ENV["Configure .env<br/>OPENAI_API_KEY<br/>OPENAI_API_BASE<br/>LOCAL_LLM"]
    end
    
    subgraph "Judge LLM Service"
        HF["HuggingFace<br/>Model Repository"]
        LMDEPLOY["LMDeploy Server<br/>Port 23333"]
        API["OpenAI-compatible<br/>API Endpoint"]
    end
    
    subgraph "VLMEvalKit Evaluation"
        RUN["run.py"]
        JUDGE["Judge LLM Client"]
    end
    
    INSTALL --> DEPLOY
    HF --> LMDEPLOY
    DEPLOY --> LMDEPLOY
    LMDEPLOY --> API
    
    DEPLOY --> GET_NAME
    GET_NAME --> CONFIG_ENV
    
    CONFIG_ENV --> JUDGE
    API --> JUDGE
    RUN --> JUDGE
```

**Step-by-step Local Judge Setup**:

1. **Install LMDeploy**:
   ```bash
   pip install lmdeploy openai
   ```

2. **Deploy the Judge Model**:
   ```bash
   # Deploy internlm2-chat-1_8b on port 23333
   lmdeploy serve api_server internlm/internlm2-chat-1_8b --server-port 23333
   ```
   
   LMDeploy automatically downloads the model from HuggingFace.

3. **Retrieve Registered Model Name**:
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key='sk-123456',
       base_url="http://0.0.0.0:23333/v1"
   )
   model_name = client.models.list().data[0].id
   ```

4. **Configure Environment**:
   ```bash
   # In .env file or environment variables
   OPENAI_API_KEY=sk-123456
   OPENAI_API_BASE=http://0.0.0.0:23333/v1/chat/completions
   LOCAL_LLM=<model_name_from_step_3>
   ```

5. **Run Evaluation**:
   ```bash
   python run.py --data MMBench_DEV_EN --model qwen_chat --verbose
   ```

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:112-142]()

## GPU Resource Management for Local Judge

When GPU memory is limited, isolate the judge LLM and evaluation workload on different GPUs:

```bash
# Terminal 1: Deploy judge on GPU 0
CUDA_VISIBLE_DEVICES=0 lmdeploy serve api_server internlm/internlm2-chat-1_8b --server-port 23333

# Terminal 2: Run evaluation on GPUs 1,2,3
CUDA_VISIBLE_DEVICES=1,2,3 torchrun --nproc-per-node=3 run.py --data HallusionBench --model qwen_chat --verbose
```

This configuration prevents GPU memory conflicts between the judge LLM and the VLM being evaluated.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:146-150]()

## API Key to Code Entity Mapping

The following diagram maps environment variables to the code entities that consume them:

```mermaid
flowchart TB
    subgraph "Environment Variables"
        OPENAI_KEY["OPENAI_API_KEY"]
        OPENAI_BASE["OPENAI_API_BASE"]
        GOOGLE_KEY["GOOGLE_API_KEY"]
        DASH_KEY["DASHSCOPE_API_KEY"]
        LOCAL_LLM["LOCAL_LLM"]
        EVAL_PROXY["EVAL_PROXY"]
    end
    
    subgraph "VLMEvalKit Code Structure"
        CONFIG["vlmeval/config.py<br/>supported_VLM dict"]
        
        subgraph "VLM Implementations"
            GPT4V["vlmeval/vlm/gpt.py<br/>GPT4V class"]
            GEMINI["vlmeval/vlm/gemini.py<br/>Gemini class"]
            QWEN["vlmeval/vlm/qwen_vl_api.py<br/>QwenVLAPI class"]
        end
        
        subgraph "Judge LLM System"
            JUDGE_UTILS["vlmeval/smp/vlm.py<br/>Judge LLM utilities"]
        end
        
        RUN["run.py<br/>Main evaluation script"]
    end
    
    OPENAI_KEY --> GPT4V
    OPENAI_BASE --> GPT4V
    OPENAI_KEY --> JUDGE_UTILS
    OPENAI_BASE --> JUDGE_UTILS
    
    GOOGLE_KEY --> GEMINI
    DASH_KEY --> QWEN
    
    LOCAL_LLM --> JUDGE_UTILS
    EVAL_PROXY --> JUDGE_UTILS
    
    CONFIG --> GPT4V
    CONFIG --> GEMINI
    CONFIG --> QWEN
    
    RUN --> CONFIG
    RUN --> JUDGE_UTILS
```

**Key Code Locations**:
- Model registry: `vlmeval/config.py` defines the `supported_VLM` dictionary
- VLM implementations: `vlmeval/vlm/*.py` files contain individual model classes
- Judge LLM logic: `vlmeval/smp/vlm.py` contains answer extraction utilities
- Main entry point: `run.py` orchestrates the evaluation pipeline

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:52-54]()

## Security Considerations

| Consideration | Recommendation |
|---------------|----------------|
| **File Permissions** | Set `.env` file to `600` (owner read/write only): `chmod 600 .env` |
| **Version Control** | Add `.env` to `.gitignore` to prevent accidental commits |
| **Key Rotation** | Rotate API keys periodically, especially after team member changes |
| **Minimal Permissions** | Use API keys with minimum required permissions (read-only for inference) |
| **Proxy Security** | Ensure `EVAL_PROXY` points to trusted proxy servers only |
| **Local Judge** | When using local judge LLMs, ensure model sources are verified |

## Troubleshooting

**Missing API Keys**: If no judge LLM keys are configured, VLMEvalKit automatically falls back to exact matching mode. This works only for Yes/No and multiple-choice questions. For VQA or caption tasks, you must configure a judge LLM.

**Invalid Model Name for Local Judge**: If the local judge LLM fails, verify the model name matches what LMDeploy registered. Use the Python snippet in the local judge setup section to retrieve the correct name.

**Evaluation Failures with Local Judge**: Weak instruction-following capability in the local judge model can cause extraction failures. Consider using a more capable model (e.g., internlm2-chat-7b or larger) or switch to API-based judges.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:151-152]()

## Advanced: Custom Judge Deployment

While LMDeploy is the documented method, any deployment framework supporting OpenAI-compatible APIs can serve as a judge LLM:

```bash
# Example with alternative frameworks
OPENAI_API_KEY=your_custom_key
OPENAI_API_BASE=https://your-custom-endpoint.com/v1/chat/completions
LOCAL_LLM=your_model_name
```

Ensure the endpoint implements the `/v1/chat/completions` API with OpenAI-compatible request/response formats.

Sources: [VLMEvalKit/docs/en/get_started/Quickstart.md:152-152]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)
- [VLMEvalKit/docs/en/get_started/Quickstart.md](VLMEvalKit/docs/en/get_started/Quickstart.md)

</details>



## Purpose and Scope

This page documents how to configure Vision-Language Models (VLMs) in VLMEvalKit for evaluation. It covers the central model registry in `vlmeval/config.py`, model-specific configuration files in `vlmeval/vlm/misc`, and the requirements for different model types. For information about setting up API keys for proprietary models, see [API Keys and Credentials](#4.2). For environment setup and dependency installation, see [Environment Setup](#4.1).

## Configuration Registry

### The `supported_VLM` Dictionary

All VLMs in VLMEvalKit are registered in a central configuration dictionary called `supported_VLM` located in [vlmeval/config.py](). This dictionary serves as the model registry that maps model names (used in command-line arguments) to their corresponding implementation classes.

**Model Registration Structure:**

```mermaid
graph TB
    CLI["run.py --model qwen_chat"]
    CONFIG["vlmeval/config.py<br/>supported_VLM dict"]
    FACTORY["Model Factory<br/>build_model()"]
    IMPL["vlmeval/vlm/<br/>Model Implementation"]
    INSTANCE["Model Instance"]
    
    CLI -->|"model name string"| CONFIG
    CONFIG -->|"lookup model class"| FACTORY
    FACTORY -->|"import and instantiate"| IMPL
    IMPL -->|"return initialized"| INSTANCE
    
    CONFIG -.contains.-> NAMES["Model Names:<br/>qwen_chat<br/>idefics_80b_instruct<br/>llava_v1_7b<br/>minigpt4<br/>..."]
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:54-54]()

### Model Naming Conventions

During evaluation, you must use the exact model name specified in `supported_VLM`. These names are used in the `--model` argument of [run.py](). The model names follow these conventions:

| Model Type | Naming Pattern | Example |
|------------|----------------|---------|
| Base models | lowercase with underscores | `qwen_chat`, `llava_v1_7b` |
| Model variants | base name + variant suffix | `idefics_80b_instruct`, `idefics_9b_instruct` |
| API models | CamelCase or service name | `GPT4V`, `GeminiProVision` |

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:54-54](), [VLMEvalKit/docs/en/get_started/Quickstart.md:69-69]()

## Model Types and Configuration Requirements

VLMs in VLMEvalKit fall into several categories based on their configuration requirements:

### Configuration Requirements by Model Type

```mermaid
graph TB
    subgraph API_MODELS["API-Based Models"]
        API_LIST["GPT-4V<br/>Gemini<br/>Claude<br/>QwenVL API"]
        API_CONFIG["Configuration:<br/>API keys in .env<br/>No local weights"]
    end
    
    subgraph HF_MODELS["HuggingFace Models"]
        HF_LIST["InternVL<br/>Qwen-VL<br/>CogVLM"]
        HF_CONFIG["Configuration:<br/>Auto-download from HF<br/>Model name/path only"]
    end
    
    subgraph WEIGHT_MODELS["Manual Weight Models"]
        WEIGHT_LIST["LLaVA-v1-7B<br/>MiniGPT-4<br/>PandaGPT-13B"]
        WEIGHT_CONFIG["Configuration:<br/>model_weight_root in config.py<br/>Manual download required"]
    end
    
    subgraph CODE_MODELS["Code Root Models"]
        CODE_LIST["InstructBLIP<br/>OpenFlamingo<br/>TransCore-M"]
        CODE_CONFIG["Configuration:<br/>code_root in config.py<br/>Additional config files<br/>in vlmeval/vlm/misc"]
    end
    
    API_LIST --> API_CONFIG
    HF_LIST --> HF_CONFIG
    WEIGHT_LIST --> WEIGHT_CONFIG
    CODE_LIST --> CODE_CONFIG
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:54-61]()

### Detailed Configuration Requirements

| Model | Config Type | Required Settings | Config File Location |
|-------|-------------|------------------|---------------------|
| GPT-4V, Gemini, Claude | API keys only | `OPENAI_API_KEY`, `GOOGLE_API_KEY`, etc. | `.env` file |
| InternVL, Qwen-VL | Auto-download | Model name or HuggingFace path | `vlmeval/config.py` |
| LLaVA-v1-7B | Weight path | `model_weight_root` variable | `vlmeval/config.py` |
| MiniGPT-4 | Weight path + config | `model_weight_root` + LLM/ckpt paths | `vlmeval/config.py` + `vlmeval/vlm/misc` |
| InstructBLIP | Code root + config | `code_root` + LLM/ckpt paths | `vlmeval/config.py` + `vlmeval/vlm/misc` |
| PandaGPT-13B | Code root + weights | `code_root` + `model_weight_root` | `vlmeval/config.py` |
| mPLUG-Owl2 | Code root | `code_root` for codebase | `vlmeval/config.py` |
| OpenFlamingo-v2 | Code root | `code_root` for codebase | `vlmeval/config.py` |
| TransCore-M | Code root | `code_root` for codebase | `vlmeval/config.py` |

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:56-60]()

## Model-Specific Configuration Files

### Configuration in `vlmeval/vlm/misc`

Some models require additional configuration files beyond the central registry. These files are located in [vlmeval/vlm/misc]() and contain model-specific settings such as:

- **LLM backbone paths**: Path to the language model component
- **Checkpoint paths**: Path to vision encoder or adapter weights
- **Model hyperparameters**: Temperature, max tokens, etc.
- **Architecture variants**: Model size, layer configurations

**Models Requiring `vlmeval/vlm/misc` Configuration:**

1. **MiniGPT-4**: Requires config file specifying LLM path and checkpoint path
2. **InstructBLIP**: Requires config file specifying LLM path and checkpoint path

**Configuration Flow:**

```mermaid
sequenceDiagram
    participant User
    participant ConfigPy as "vlmeval/config.py"
    participant MiscConfig as "vlmeval/vlm/misc/<br/>model_config.yaml"
    participant ModelClass as "Model Implementation<br/>vlmeval/vlm/minigpt4.py"
    participant Model as "Initialized Model"
    
    User->>ConfigPy: "Specify model_weight_root<br/>and code_root"
    User->>MiscConfig: "Edit config file:<br/>- llm_model path<br/>- ckpt path<br/>- hyperparameters"
    
    Note over ModelClass: Model initialization
    ModelClass->>ConfigPy: "Read model_weight_root<br/>and code_root"
    ModelClass->>MiscConfig: "Load config file"
    MiscConfig-->>ModelClass: "Return LLM path,<br/>ckpt path, settings"
    ModelClass->>Model: "Initialize with<br/>loaded settings"
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:54-54]()

## Model Implementation Interface

### Required: The `generate_inner` Method

Every VLM implementation must implement the `generate_inner(msgs, dataset=None)` method. This is the core interface that VLMEvalKit uses to obtain model predictions.

**Method Signature:**
```python
def generate_inner(self, msgs, dataset=None) -> str:
    """
    Args:
        msgs: List of dicts with 'type' and 'value' keys
              type: 'image' or 'text'
              value: image path/URL (for 'image') or text string (for 'text')
        dataset: Optional dataset name for conditional inference strategies
    
    Returns:
        str: Model prediction response
    """
```

**Multi-modal Message Format:**

```mermaid
graph LR
    MSG["msgs: list[dict]"]
    
    MSG --> IMG1["dict(<br/>type='image',<br/>value='path/to/img.jpg'<br/>)"]
    MSG --> TXT1["dict(<br/>type='text',<br/>value='Question text'<br/>)"]
    MSG --> IMG2["dict(<br/>type='image',<br/>value='http://url/img.jpg'<br/>)"]
    MSG --> TXT2["dict(<br/>type='text',<br/>value='Follow-up text'<br/>)"]
    
    style MSG fill:#f9f9f9
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:62-97]()

### Optional: Custom Prompt Building

Models can implement custom prompt building by supporting two optional methods:

**`use_custom_prompt(dataset)` Method:**
```python
def use_custom_prompt(self, dataset) -> bool:
    """
    Returns:
        bool: Whether to use custom prompt for this dataset
    """
```

**`build_prompt(line, dataset=None)` Method:**
```python
def build_prompt(self, line, dataset=None) -> list[dict]:
    """
    Args:
        line: Dictionary with sample information (index, image, question, etc.)
        dataset: Dataset name
    
    Returns:
        list[dict]: Custom multi-modal message
    """
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:99-107]()

### Optional: Multi-turn Chatting

For models supporting conversational interactions, implement the `chat_inner` method:

**`chat_inner(message, dataset)` Method:**
```python
def chat_inner(self, message, dataset=None) -> str:
    """
    Args:
        message: List of chat history dicts with 'role' and 'content' keys
                 role: 'user' or 'assistant'
                 content: multi-modal message (list[dict])
    
    Returns:
        str: Model response
    """
```

**Chat Message Format:**
```python
message = [
    dict(role='user', content=[dict(type='image', value='img1.jpg'), 
                               dict(type='text', value='Question 1')]),
    dict(role='assistant', content='Answer 1'),
    dict(role='user', content=[dict(type='text', value='Question 2')]),
    dict(role='assistant', content='Answer 2'),
    dict(role='user', content=[dict(type='text', value='Question 3')]),
]
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:108-126]()

### The `INTERLEAVE` Flag

Models should set the `INTERLEAVE` class attribute to indicate whether they support arbitrarily interleaved images and texts:

- **`INTERLEAVE = True`**: Model supports multiple images at arbitrary positions in the input
- **`INTERLEAVE = False`**: Model only supports single image + concatenated text; use `self.message_to_promptimg(message, dataset=dataset)` to extract first image and concatenated text

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:70-70]()

## Configuration Workflow

### Complete Setup and Evaluation Process

```mermaid
flowchart TB
    START["Start: New Model<br/>Evaluation"]
    
    subgraph INSTALL["Installation Phase"]
        CLONE["Clone Repository"]
        PIP["pip install -e ."]
    end
    
    subgraph ENV_CONFIG["Environment Configuration"]
        ENV_FILE[".env file"]
        API_KEYS["Set API keys for:<br/>- API models<br/>- Judge LLM"]
    end
    
    subgraph MODEL_CONFIG["Model Configuration"]
        CHECK_TYPE{"Model Type?"}
        
        API_ONLY["API Model:<br/>No config needed"]
        
        HF_MODEL["HuggingFace Model:<br/>Auto-download"]
        
        MANUAL_WEIGHT["Manual Weight Model:<br/>1. Download weights<br/>2. Set model_weight_root<br/>in vlmeval/config.py"]
        
        CODE_ROOT["Code Root Model:<br/>1. Clone model repo<br/>2. Set code_root<br/>3. Edit vlmeval/vlm/misc<br/>config files"]
    end
    
    subgraph REGISTRY["Registry Check"]
        CHECK_REG["Verify model name<br/>in supported_VLM<br/>vlmeval/config.py"]
    end
    
    subgraph RUN["Run Evaluation"]
        EXEC["python run.py<br/>--model model_name<br/>--data dataset_name"]
        BUILD["build_model() creates<br/>model instance"]
        INFER["Model.generate_inner()<br/>produces predictions"]
        EVAL["Evaluate predictions<br/>against ground truth"]
    end
    
    subgraph RESULTS["Results"]
        OUTPUT["Results saved to:<br/>model_name/dataset_name.csv"]
    end
    
    START --> INSTALL
    CLONE --> PIP
    PIP --> ENV_CONFIG
    ENV_FILE --> API_KEYS
    API_KEYS --> MODEL_CONFIG
    
    CHECK_TYPE -->|"API"| API_ONLY
    CHECK_TYPE -->|"HuggingFace"| HF_MODEL
    CHECK_TYPE -->|"Manual Weights"| MANUAL_WEIGHT
    CHECK_TYPE -->|"Code Root"| CODE_ROOT
    
    API_ONLY --> REGISTRY
    HF_MODEL --> REGISTRY
    MANUAL_WEIGHT --> REGISTRY
    CODE_ROOT --> REGISTRY
    
    CHECK_REG --> RUN
    EXEC --> BUILD
    BUILD --> INFER
    INFER --> EVAL
    EVAL --> RESULTS
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:1-61](), [VLMEvalKit/docs/en/advanced_guides/Development.md:58-133]()

## Configuration Examples

### Example 1: API Model (GPT-4V)

**Configuration Required:**
- `.env` file with `OPENAI_API_KEY` and optionally `OPENAI_API_BASE`

**No additional configuration needed in `vlmeval/config.py`**

**Usage:**
```bash
python run.py --model GPT4V --data MMBench_DEV_EN
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:20-49]()

### Example 2: HuggingFace Model (Qwen-VL-Chat)

**Configuration Required:**
- Model name is already registered in `supported_VLM`

**No weight download needed** (auto-downloads from HuggingFace)

**Usage:**
```bash
python run.py --model qwen_chat --data MME
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:94-95]()

### Example 3: Manual Weight Model (LLaVA-v1-7B)

**Configuration Required:**
1. Download model weights manually
2. Edit `vlmeval/config.py` to set `model_weight_root` variable to the directory containing weights

**Usage:**
```bash
python run.py --model llava_v1_7b --data SEEDBench_IMG
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:54-60]()

### Example 4: Code Root Model (MiniGPT-4)

**Configuration Required:**
1. Clone MiniGPT-4 repository
2. Edit `vlmeval/config.py` to set `code_root` for MiniGPT-4
3. Download model weights
4. Edit config file in `vlmeval/vlm/misc` to specify:
   - LLM model path
   - Checkpoint path

**Usage:**
```bash
python run.py --model minigpt4 --data MMBench_DEV_EN
```

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:54-60]()

## Model Implementation Reference

### Implementation Categories

VLMEvalKit provides reference implementations for different model architectures:

**Example Pull Requests:**

| Model Type | Example PR | Key Features |
|------------|-----------|--------------|
| Non-interleaved, no custom prompts | [#221](https://github.com/open-compass/VLMEvalKit/pull/221) - glm-4v-9b | Basic `generate_inner` only |
| Interleaved + custom prompts | [#205](https://github.com/open-compass/VLMEvalKit/pull/205) - MiniCPM-Llama3-V-2.5 | `INTERLEAVE=True`, custom prompt building |
| API model | [#201](https://github.com/open-compass/VLMEvalKit/pull/201) - GLMV | API integration pattern |
| LLaVA-Next-Interleave | [#294](https://github.com/open-compass/VLMEvalKit/pull/294) | Full interleave support example |

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Development.md:128-132]()

## Summary

Model configuration in VLMEvalKit follows a three-tier system:

1. **Central Registry** (`vlmeval/config.py`): All models registered in `supported_VLM` dictionary with their corresponding implementation classes
2. **Model-Specific Settings** (`vlmeval/vlm/misc`): Additional configuration files for models requiring detailed setup (MiniGPT-4, InstructBLIP)
3. **Implementation Interface**: All models must implement `generate_inner()`, with optional support for custom prompts and multi-turn chat

The configuration complexity varies by model type, from simple API key setup for proprietary models to full code repository integration for research models. Regardless of type, all models are accessed through the unified `run.py` interface using their registered name in `supported_VLM`.

**Sources:** [VLMEvalKit/docs/en/get_started/Quickstart.md:52-61](), [VLMEvalKit/docs/en/advanced_guides/Development.md:58-133]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/conf.py](VLMEvalKit/docs/en/conf.py)
- [VLMEvalKit/docs/en/index.rst](VLMEvalKit/docs/en/index.rst)

</details>



This document describes the documentation infrastructure for the VLMEvalKit component of the LLaVA-UHD repository. It covers the Sphinx-based build system, configuration files, multi-language support, asset management, and the various extensions that power the documentation site.

For information about the LLaVA-UHD v2 system itself, see [LLaVA-UHD v2 System](#2). For information about the VLMEvalKit evaluation framework, see [VLMEvalKit Framework](#3).

## Overview

The documentation system is built using **Sphinx**, a Python documentation generator, with the **pytorch_sphinx_theme** for styling. The system supports multiple output formats (HTML, LaTeX, EPUB, man pages) and multiple source formats (reStructuredText and Markdown). Documentation is organized by language, with separate directories for English (`docs/en/`), Chinese (`docs/zh-CN/`), and Japanese (`docs/ja/`) versions.

The documentation is deployed to Read the Docs for public access and includes comprehensive getting started guides, advanced tutorials, and API references.

**Sources:** [VLMEvalKit/docs/en/conf.py:1-235]()

## Documentation Build Infrastructure

### Sphinx Configuration

The core of the documentation system is defined in `conf.py` files located in each language directory. The English configuration serves as the reference implementation.

**Configuration File:** [VLMEvalKit/docs/en/conf.py:1-235]()

#### Build System Architecture

```mermaid
flowchart TB
    subgraph "Source Files"
        RST["RST Files<br/>(index.rst)"]
        MD["Markdown Files<br/>(Quickstart.md, Development.md)"]
        PY["Python Source<br/>(vlmeval/*)"]
    end
    
    subgraph "Sphinx Build System"
        CONF["conf.py<br/>Configuration"]
        SPHINX["Sphinx Builder"]
        EXTENSIONS["Extensions"]
    end
    
    subgraph "Extensions"
        AUTODOC["sphinx.ext.autodoc<br/>API docs from docstrings"]
        NAPOLEON["sphinx.ext.napoleon<br/>Google/NumPy style"]
        MYST["myst_parser<br/>Markdown support"]
        VIEWCODE["sphinx.ext.viewcode<br/>Source code links"]
        COPYBUTTON["sphinx_copybutton<br/>Copy code blocks"]
        INTERSPHINX["sphinx.ext.intersphinx<br/>Cross-project refs"]
    end
    
    subgraph "Theme System"
        THEME["pytorch_sphinx_theme"]
        STATIC["_static/<br/>CSS, JS, images"]
        TEMPLATES["_templates/<br/>HTML templates"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation"]
        LATEX["LaTeX/PDF"]
        EPUB["EPUB"]
        MAN["Man Pages"]
    end
    
    RST --> SPHINX
    MD --> MYST
    MYST --> SPHINX
    PY --> AUTODOC
    AUTODOC --> SPHINX
    
    CONF --> SPHINX
    CONF --> EXTENSIONS
    CONF --> THEME
    
    EXTENSIONS --> SPHINX
    
    NAPOLEON --> SPHINX
    VIEWCODE --> SPHINX
    COPYBUTTON --> SPHINX
    INTERSPHINX --> SPHINX
    
    THEME --> SPHINX
    STATIC --> SPHINX
    TEMPLATES --> SPHINX
    
    SPHINX --> HTML
    SPHINX --> LATEX
    SPHINX --> EPUB
    SPHINX --> MAN
```

**Sources:** [VLMEvalKit/docs/en/conf.py:1-70](), [VLMEvalKit/docs/en/conf.py:93-131]()

### Project Metadata

The documentation system extracts project metadata from the codebase:

| Configuration Key | Value | Source |
|------------------|-------|--------|
| `project` | `'VLMEvalKit'` | [VLMEvalKit/docs/en/conf.py:26]() |
| `copyright` | `'2023, VLMEvalKit'` | [VLMEvalKit/docs/en/conf.py:27]() |
| `author` | `'VLMEvalKit Authors'` | [VLMEvalKit/docs/en/conf.py:28]() |
| `version_file` | `'../../vlmeval/__init__.py'` | [VLMEvalKit/docs/en/conf.py:31]() |
| `language` | `'en'` | [VLMEvalKit/docs/en/conf.py:81]() |
| `root_doc` | `'index'` | [VLMEvalKit/docs/en/conf.py:84]() |

The version number is dynamically extracted from `vlmeval/__init__.py` using the `get_version()` function, which parses the AST to find the `__version__` assignment.

**Sources:** [VLMEvalKit/docs/en/conf.py:24-49]()

### Build Process

The build process follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Sphinx as "Sphinx Builder"
    participant Config as "conf.py"
    participant Parser as "Source Parsers"
    participant Theme as "Theme Engine"
    participant Output as "Output Files"
    
    Dev->>Sphinx: "Run sphinx-build"
    Sphinx->>Config: "Load configuration"
    Config-->>Sphinx: "Extensions, theme, paths"
    
    Sphinx->>Config: "get_version()"
    Config->>Config: "Parse vlmeval/__init__.py AST"
    Config-->>Sphinx: "Return version"
    
    Sphinx->>Parser: "Parse index.rst"
    Parser-->>Sphinx: "Document tree"
    
    Sphinx->>Parser: "Parse Quickstart.md (via myst_parser)"
    Parser-->>Sphinx: "Document tree"
    
    Sphinx->>Parser: "Parse Development.md (via myst_parser)"
    Parser-->>Sphinx: "Document tree"
    
    Sphinx->>Sphinx: "Run autodoc extension"
    Sphinx->>Sphinx: "Process intersphinx refs"
    
    Sphinx->>Theme: "Apply pytorch_sphinx_theme"
    Theme-->>Sphinx: "HTML templates"
    
    Sphinx->>Output: "Write HTML files"
    Sphinx->>Output: "Copy static assets"
    Output-->>Dev: "Documentation built in _build/"
```

**Sources:** [VLMEvalKit/docs/en/conf.py:1-235]()

### Source Format Support

The documentation system supports multiple source formats through the `source_suffix` configuration:

```python
source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}
```

**reStructuredText (.rst):** Used for structural documents like `index.rst`. Provides native Sphinx directives like `toctree`, `automodule`, and `autoclass`.

**Markdown (.md):** Used for content-heavy documents like tutorials and guides. Supported via the `myst_parser` extension with MyST (Markedly Structured Text) syntax.

**Sources:** [VLMEvalKit/docs/en/conf.py:76-79](), [VLMEvalKit/docs/en/conf.py:62]()

## Sphinx Extensions

The documentation system uses 12 Sphinx extensions to provide various features:

### Core Documentation Extensions

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `sphinx.ext.autodoc` | Generates API documentation from Python docstrings | `autodoc_inherit_docstrings = False`<br/>`autodoc_mock_imports = ['rich', 'attr', 'einops']`<br/>`autodoc_typehints = 'none'` |
| `sphinx.ext.autosummary` | Generates summary tables for modules/classes | Auto-generates stub files |
| `sphinx.ext.napoleon` | Supports Google and NumPy docstring styles | Custom sections for meta/data fields |
| `sphinx.ext.viewcode` | Adds links to highlighted source code | Automatic source linking |
| `sphinx.ext.intersphinx` | Links to external documentation | Mappings for Python, NumPy, PyTorch, MMEngine, Transformers |

**Sources:** [VLMEvalKit/docs/en/conf.py:56-68](), [VLMEvalKit/docs/en/conf.py:211-224](), [VLMEvalKit/docs/en/conf.py:226-231]()

### Content Enhancement Extensions

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `myst_parser` | Markdown support with MyST syntax | `myst_heading_anchors = 3`<br/>`myst_enable_extensions = ['colon_fence', 'dollarmath']` |
| `sphinx_copybutton` | Adds copy buttons to code blocks | `copybutton_prompt_text = r'>>> |\.\.\. '`<br/>`copybutton_prompt_is_regexp = True` |
| `sphinx_tabs.tabs` | Provides tabbed content blocks | Default configuration |
| `sphinx_design` | Adds cards, grids, and other UI components | Default configuration |

**Sources:** [VLMEvalKit/docs/en/conf.py:62-67](), [VLMEvalKit/docs/en/conf.py:202-209]()

### Utility Extensions

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `notfound.extension` | Custom 404 error page | `notfound_template = '404.html'` |
| `sphinxcontrib.jquery` | Provides jQuery for theme compatibility | Default configuration |

**Sources:** [VLMEvalKit/docs/en/conf.py:65-66](), [VLMEvalKit/docs/en/conf.py:234]()

### Intersphinx Mappings

The `intersphinx` extension enables cross-referencing to external documentation:

```python
intersphinx_mapping = {
    'python': ('https://docs.python.org/3', None),
    'numpy': ('https://numpy.org/doc/stable', None),
    'torch': ('https://pytorch.org/docs/stable/', None),
    'mmengine': ('https://mmengine.readthedocs.io/en/latest/', None),
    'transformers': ('https://huggingface.co/docs/transformers/main/en/', None),
}
```

This allows documentation to link to classes and functions from these libraries using roles like `:py:class:` and `:py:func:`.

**Sources:** [VLMEvalKit/docs/en/conf.py:211-219]()

## Theme Configuration

### PyTorch Sphinx Theme

The documentation uses the `pytorch_sphinx_theme`, which provides a clean, modern interface consistent with PyTorch's documentation style.

**Theme Setup:**

```python
html_theme = 'pytorch_sphinx_theme'
html_theme_path = [pytorch_sphinx_theme.get_html_theme_path()]
```

**Theme Options:**

```python
html_theme_options = {
    'menu': [
        {
            'name': 'GitHub',
            'url': 'https://github.com/open-compass/VLMEvalKit'
        },
    ],
    'menu_lang': 'en',
    'default_edit_on_github': False,
}
```

**Sources:** [VLMEvalKit/docs/en/conf.py:98-116]()

### Static Assets Configuration

The theme is enhanced with custom CSS and JavaScript files:

**CSS Files:**
- DataTables styling: `https://cdn.datatables.net/v/bs4/dt-1.12.1/datatables.min.css`
- Custom styling: `css/readthedocs.css` (from `_static/` directory)

**JavaScript Files:**
- DataTables functionality: `https://cdn.datatables.net/v/bs4/dt-1.12.1/datatables.min.js`
- Custom scripts: `js/custom.js` (from `_static/` directory)

**Sources:** [VLMEvalKit/docs/en/conf.py:122-130]()

### Asset Organization

```mermaid
graph TB
    subgraph "Documentation Root (docs/en/)"
        CONF["conf.py<br/>Configuration"]
        INDEX["index.rst<br/>Entry point"]
        
        subgraph "_static/ Directory"
            CSS["css/readthedocs.css<br/>Custom styles"]
            JS["js/custom.js<br/>Custom scripts"]
            IMAGES["images/<br/>Logos, diagrams"]
        end
        
        subgraph "_templates/ Directory"
            NOTFOUND["404.html<br/>Error page"]
            CUSTOM["Custom HTML templates"]
        end
        
        subgraph "Content Directories"
            GETSTARTED["get_started/<br/>Quickstart.md"]
            ADVANCED["advanced_guides/<br/>Development.md"]
        end
    end
    
    CONF -->|"html_static_path"| _static/
    CONF -->|"templates_path"| _templates/
    CONF -->|"html_css_files"| CSS
    CONF -->|"html_js_files"| JS
    CONF -->|"notfound_template"| NOTFOUND
    
    INDEX -->|"toctree"| GETSTARTED
    INDEX -->|"toctree"| ADVANCED
```

**Sources:** [VLMEvalKit/docs/en/conf.py:70-71](), [VLMEvalKit/docs/en/conf.py:122-130]()

## Documentation Structure

### Entry Point and Navigation

The main entry point is `index.rst`, which defines the documentation structure using `toctree` directives:

```rst
.. toctree::
   :maxdepth: 1
   :caption: Start Your First Step

   get_started/Quickstart.md

.. toctree::
   :maxdepth: 1
   :caption: Advanced Tutorial

   advanced_guides/Development.md
```

Each `toctree` directive creates a navigation section with:
- `:maxdepth:` controlling hierarchy depth
- `:caption:` providing section titles
- Relative paths to content files

**Sources:** [VLMEvalKit/docs/en/index.rst:1-49]()

### Content Organization

```mermaid
graph LR
    subgraph "Documentation Hierarchy"
        ROOT["index.rst<br/>Welcome Page"]
        
        subgraph "Start Your First Step"
            QUICK["Quickstart.md<br/>Environment setup<br/>First evaluation"]
        end
        
        subgraph "Advanced Tutorial"
            DEV["Development.md<br/>Custom benchmarks<br/>Model integration"]
        end
        
        subgraph "Index Pages"
            GENINDEX["genindex<br/>General Index"]
            SEARCH["search<br/>Search Page"]
        end
    end
    
    ROOT --> QUICK
    ROOT --> DEV
    ROOT --> GENINDEX
    ROOT --> SEARCH
```

**Sources:** [VLMEvalKit/docs/en/index.rst:15-48]()

## Multi-language Support

The documentation system supports three languages through separate directory structures:

### Language Directory Structure

```mermaid
graph TB
    subgraph "Repository Root"
        subgraph "docs/ Directory"
            subgraph "English (en/)"
                EN_CONF["conf.py<br/>language='en'"]
                EN_INDEX["index.rst"]
                EN_STATIC["_static/"]
                EN_CONTENT["Content directories"]
            end
            
            subgraph "Chinese (zh-CN/)"
                ZH_CONF["conf.py<br/>language='zh_CN'"]
                ZH_INDEX["index.rst"]
                ZH_STATIC["_static/"]
                ZH_CONTENT["Content directories"]
            end
            
            subgraph "Japanese (ja/)"
                JA_CONF["conf.py<br/>language='ja'"]
                JA_INDEX["index.rst"]
                JA_STATIC["_static/"]
                JA_CONTENT["Content directories"]
            end
        end
    end
    
    EN_CONF -->|"Builds to"| EN_BUILD["_build/html/"]
    ZH_CONF -->|"Builds to"| ZH_BUILD["_build/html/"]
    JA_CONF -->|"Builds to"| JA_BUILD["_build/html/"]
```

Each language directory contains:
- Its own `conf.py` with `language` setting
- Localized content files (`.rst` and `.md`)
- Shared theme configuration
- Language-specific static assets

**Language Configuration Example:**

```python
# English: docs/en/conf.py
language = 'en'

# Chinese: docs/zh-CN/conf.py
language = 'zh_CN'

# Japanese: docs/ja/conf.py
language = 'ja'
```

**Sources:** [VLMEvalKit/docs/en/conf.py:81]()

### Shared Theme Configuration

While content is localized, all languages share the same theme configuration:

```python
html_theme_options = {
    'menu': [
        {
            'name': 'GitHub',
            'url': 'https://github.com/open-compass/VLMEvalKit'
        },
    ],
    'menu_lang': 'en',  # Each language sets this appropriately
}
```

The `menu_lang` parameter determines which language's navigation menu to display.

**Sources:** [VLMEvalKit/docs/en/conf.py:105-116]()

## Output Formats

The documentation system generates multiple output formats from the same source:

### HTML Output

**Configuration:**
- Base output name: `htmlhelp_basename = 'vlmevalkitdoc'`
- Supported image types prioritized for web display
- Custom 404 error page via `notfound.extension`

**Sources:** [VLMEvalKit/docs/en/conf.py:135](), [VLMEvalKit/docs/en/conf.py:197-199]()

### LaTeX/PDF Output

**Configuration:**

```python
latex_documents = [
    (root_doc, 'vlmevalkit.tex', 'VLMEvalKit Documentation', author, 'manual'),
]
```

Generates `vlmevalkit.tex` which can be compiled to PDF using LaTeX.

**Sources:** [VLMEvalKit/docs/en/conf.py:156-159]()

### Man Pages

**Configuration:**

```python
man_pages = [
    (root_doc, 'vlmevalkit', 'VLMEvalKit Documentation', [author], 1)
]
```

Generates Unix man pages for command-line documentation.

**Sources:** [VLMEvalKit/docs/en/conf.py:165-166]()

### EPUB

**Configuration:**

```python
epub_title = project
epub_exclude_files = ['search.html']
```

Generates EPUB e-book format for offline reading.

**Sources:** [VLMEvalKit/docs/en/conf.py:182-194]()

## Build Workflow and Integration

### Local Build Process

```mermaid
flowchart LR
    subgraph "Development Environment"
        DEV["Developer"]
        EDIT["Edit .md/.rst files"]
    end
    
    subgraph "Build Commands"
        BUILD["sphinx-build -b html<br/>docs/en _build/html"]
        CLEAN["make clean"]
    end
    
    subgraph "Output"
        HTML_OUT["_build/html/<br/>Static HTML"]
        SERVE["Local preview<br/>http://localhost:8000"]
    end
    
    DEV --> EDIT
    EDIT --> BUILD
    CLEAN --> BUILD
    BUILD --> HTML_OUT
    HTML_OUT --> SERVE
    SERVE --> DEV
```

### Read the Docs Integration

The documentation is configured for automatic builds on Read the Docs:

**Configuration Elements:**
- `html_context['github_version']` set to `'latest'` for version tracking
- Theme options configured for public deployment
- Extensions chosen for Read the Docs compatibility

**Sources:** [VLMEvalKit/docs/en/conf.py:85-87]()

### Image Type Priority

For optimal web display, image types are prioritized:

```python
StandaloneHTMLBuilder.supported_image_types = [
    'image/svg+xml',  # Vector graphics (highest priority)
    'image/gif',      # Animated images
    'image/png',      # Lossless raster
    'image/jpeg'      # Compressed photos
]
```

**Sources:** [VLMEvalKit/docs/en/conf.py:197-199]()

## Summary

The VLMEvalKit documentation system is a comprehensive Sphinx-based infrastructure that provides:

1. **Multi-format support**: Both reStructuredText and Markdown content via MyST parser
2. **Multi-language support**: Separate builds for English, Chinese, and Japanese
3. **Rich extensions**: 12 Sphinx extensions for autodoc, code highlighting, cross-referencing, and UI components
4. **Professional theming**: PyTorch Sphinx theme with custom CSS and JavaScript enhancements
5. **Multiple output formats**: HTML, PDF, EPUB, and man pages from the same source
6. **External references**: Intersphinx integration with Python, PyTorch, NumPy, MMEngine, and Transformers documentation

The system is designed for maintainability with dynamic version extraction, mock imports for optional dependencies, and clear separation between content and configuration. The modular architecture allows each language version to be built independently while sharing common theme and extension configurations.

**Sources:** [VLMEvalKit/docs/en/conf.py:1-235](), [VLMEvalKit/docs/en/index.rst:1-49]()

---

# Page: Documentation Build Infrastructure

# Documentation Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/.readthedocs.yaml](VLMEvalKit/docs/en/.readthedocs.yaml)
- [VLMEvalKit/docs/en/Makefile](VLMEvalKit/docs/en/Makefile)
- [VLMEvalKit/docs/en/conf.py](VLMEvalKit/docs/en/conf.py)
- [VLMEvalKit/docs/zh-CN/.readthedocs.yaml](VLMEvalKit/docs/zh-CN/.readthedocs.yaml)
- [VLMEvalKit/docs/zh-CN/Makefile](VLMEvalKit/docs/zh-CN/Makefile)

</details>



## Purpose and Scope

This document describes the Sphinx-based documentation build infrastructure used in the VLMEvalKit system. It covers the Read the Docs integration, Sphinx configuration, build process, and supported output formats. For information about the multi-language documentation structure, see [Multi-language Documentation](#5.2). For details about documentation assets and styling, see [Documentation Assets and Styling](#5.3).

## Build System Overview

The documentation system is built using Sphinx, a Python documentation generator, and is integrated with Read the Docs for automatic deployment. The system supports multiple languages and output formats, with separate build configurations for each language variant.

```mermaid
graph TB
    subgraph "Source Files"
        MD["Markdown Files<br/>.md"]
        RST["reStructuredText Files<br/>.rst"]
        PY["Python Source<br/>vlmeval/__init__.py"]
    end
    
    subgraph "Build Configuration"
        RTD_EN[".readthedocs.yaml<br/>(English)"]
        RTD_ZH[".readthedocs.yaml<br/>(Chinese)"]
        CONF_EN["conf.py<br/>(English)"]
        CONF_ZH["conf.py<br/>(Chinese)"]
        MAKEFILE["Makefile"]
        REQS["requirements/docs.txt"]
    end
    
    subgraph "Build Environment"
        UBUNTU["Ubuntu 22.04"]
        PYTHON["Python 3.8"]
        SPHINX["sphinx-build"]
    end
    
    subgraph "Build Process"
        PARSE["Parse Sources<br/>myst_parser"]
        AUTODOC["Extract API Docs<br/>autodoc"]
        THEME["Apply Theme<br/>pytorch_sphinx_theme"]
        RENDER["Render Output"]
    end
    
    subgraph "Output Formats"
        HTML["HTML"]
        EPUB["EPUB"]
        LATEX["LaTeX/PDF"]
        MAN["Man Pages"]
    end
    
    RTD_EN --> UBUNTU
    RTD_EN --> PYTHON
    RTD_EN --> CONF_EN
    RTD_EN --> REQS
    
    RTD_ZH --> UBUNTU
    RTD_ZH --> PYTHON
    RTD_ZH --> CONF_ZH
    RTD_ZH --> REQS
    
    MD --> PARSE
    RST --> PARSE
    PY --> AUTODOC
    
    CONF_EN --> SPHINX
    CONF_ZH --> SPHINX
    MAKEFILE --> SPHINX
    
    PYTHON --> SPHINX
    REQS --> SPHINX
    
    SPHINX --> PARSE
    SPHINX --> AUTODOC
    PARSE --> THEME
    AUTODOC --> THEME
    THEME --> RENDER
    
    RENDER --> HTML
    RENDER --> EPUB
    RENDER --> LATEX
    RENDER --> MAN
```

**Sources:** [VLMEvalKit/docs/en/.readthedocs.yaml:1-18](), [VLMEvalKit/docs/en/conf.py:1-235](), [VLMEvalKit/docs/en/Makefile:1-21]()

## Read the Docs Configuration

The documentation uses Read the Docs for automated building and hosting. Each language variant has its own `.readthedocs.yaml` configuration file located in the respective language directory.

### Configuration Structure

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `version` | 2 | Read the Docs configuration format version |
| `build.os` | ubuntu-22.04 | Operating system for build environment |
| `build.tools.python` | "3.8" | Python version for documentation build |
| `formats` | `[epub]` | Additional output formats beyond HTML |
| `sphinx.configuration` | docs/en/conf.py | Path to Sphinx configuration file |
| `python.install` | requirements: requirements/docs.txt | Python dependencies for building docs |

The configuration is identical for both English and Chinese variants, except for the `sphinx.configuration` path which points to the respective language-specific `conf.py` file.

**Sources:** [VLMEvalKit/docs/en/.readthedocs.yaml:1-18](), [VLMEvalKit/docs/zh-CN/.readthedocs.yaml:1-18]()

## Sphinx Configuration

The Sphinx configuration is defined in `conf.py` and controls all aspects of documentation generation, including project metadata, extensions, themes, and output formats.

### Project Metadata

The configuration extracts version information dynamically from the source code:

```mermaid
graph LR
    INIT["vlmeval/__init__.py"]
    AST["ast.parse()"]
    VERSION["__version__ variable"]
    CONF["conf.py: release"]
    
    INIT --> AST
    AST --> VERSION
    VERSION --> CONF
    
    META["Project Metadata"]
    CONF --> META
    
    META --> PROJECT["project = 'VLMEvalKit'"]
    META --> COPYRIGHT["copyright = '2023, VLMEvalKit'"]
    META --> AUTHOR["author = 'VLMEvalKit Authors'"]
```

The `get_version()` function in [VLMEvalKit/docs/en/conf.py:34-46]() parses the `vlmeval/__init__.py` file using Python's `ast` module to extract the `__version__` variable without importing the package.

**Sources:** [VLMEvalKit/docs/en/conf.py:24-49]()

### Sphinx Extensions

The documentation system uses multiple Sphinx extensions to provide rich functionality:

| Extension | Purpose |
|-----------|---------|
| `sphinx.ext.autodoc` | Automatically generate documentation from Python docstrings |
| `sphinx.ext.autosummary` | Generate summary tables for modules/classes/functions |
| `sphinx.ext.intersphinx` | Link to other Sphinx documentation (PyTorch, NumPy, etc.) |
| `sphinx.ext.napoleon` | Support for Google and NumPy style docstrings |
| `sphinx.ext.viewcode` | Add links to highlighted source code |
| `myst_parser` | Parse Markdown files alongside reStructuredText |
| `sphinx_copybutton` | Add copy buttons to code blocks |
| `sphinx_tabs.tabs` | Create tabbed content |
| `notfound.extension` | Custom 404 page |
| `sphinxcontrib.jquery` | jQuery support for older themes |
| `sphinx_design` | Design elements like cards and grids |

**Sources:** [VLMEvalKit/docs/en/conf.py:56-68]()

### Theme Configuration

The documentation uses the PyTorch Sphinx theme (`pytorch_sphinx_theme`) for consistent styling with the PyTorch ecosystem:

```mermaid
graph TB
    subgraph "Theme Configuration"
        THEME["html_theme = 'pytorch_sphinx_theme'"]
        PATH["html_theme_path"]
        OPTIONS["html_theme_options"]
    end
    
    subgraph "Theme Options"
        MENU["menu: GitHub link"]
        LANG["menu_lang: 'en'"]
        EDIT["default_edit_on_github: False"]
    end
    
    subgraph "Static Assets"
        STATIC["html_static_path = ['_static']"]
        CSS["html_css_files"]
        JS["html_js_files"]
    end
    
    subgraph "Custom Assets"
        DATATABLES_CSS["datatables.min.css"]
        CUSTOM_CSS["css/readthedocs.css"]
        DATATABLES_JS["datatables.min.js"]
        CUSTOM_JS["js/custom.js"]
    end
    
    THEME --> OPTIONS
    OPTIONS --> MENU
    OPTIONS --> LANG
    OPTIONS --> EDIT
    
    STATIC --> CSS
    STATIC --> JS
    
    CSS --> DATATABLES_CSS
    CSS --> CUSTOM_CSS
    JS --> DATATABLES_JS
    JS --> CUSTOM_JS
```

The theme includes a GitHub menu link pointing to `https://github.com/open-compass/VLMEvalKit` and integrates DataTables for enhanced table functionality.

**Sources:** [VLMEvalKit/docs/en/conf.py:98-130]()

## Build Process

The build process is orchestrated through a standard Sphinx Makefile that provides multiple build targets.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant Sphinx as "sphinx-build"
    participant Parser as "Source Parsers"
    participant Theme as "Theme Engine"
    participant Output as "Output Builder"
    
    Dev->>Make: "make html"
    Make->>Sphinx: "Execute sphinx-build"
    
    Note over Sphinx: "Load conf.py configuration"
    
    Sphinx->>Parser: "Parse .md files (myst_parser)"
    Sphinx->>Parser: "Parse .rst files"
    Sphinx->>Parser: "Extract API docs (autodoc)"
    
    Parser-->>Sphinx: "Parsed content"
    
    Sphinx->>Theme: "Apply pytorch_sphinx_theme"
    Theme->>Theme: "Load static assets"
    Theme->>Theme: "Apply CSS/JS"
    
    Theme-->>Sphinx: "Themed content"
    
    Sphinx->>Output: "Build HTML"
    Output->>Output: "Generate pages"
    Output->>Output: "Copy static files"
    
    Output-->>Make: "Build complete"
    Make-->>Dev: "_build/html/"
```

### Makefile Targets

The [VLMEvalKit/docs/en/Makefile:1-21]() provides standard Sphinx targets:

| Command | Description |
|---------|-------------|
| `make html` | Build HTML documentation |
| `make epub` | Build EPUB e-book format |
| `make latex` | Build LaTeX source files |
| `make latexpdf` | Build PDF via LaTeX |
| `make man` | Build Unix manual pages |
| `make clean` | Remove build directory |
| `make help` | Display all available targets |

The Makefile defines three key variables:
- `SPHINXOPTS`: Additional options for sphinx-build
- `SPHINXBUILD`: Path to sphinx-build executable (default: `sphinx-build`)
- `SOURCEDIR`: Source directory (default: `.`)
- `BUILDDIR`: Build output directory (default: `_build`)

**Sources:** [VLMEvalKit/docs/en/Makefile:1-21]()

## Extension Configuration

Each Sphinx extension has specific configuration options in `conf.py` that control its behavior.

### Source File Handling

The documentation system supports multiple input formats:

```python
source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}
```

The `myst_parser` extension enables Markdown support with advanced features enabled through `myst_enable_extensions = ['colon_fence', 'dollarmath']`, which provides support for colon-style fences and LaTeX math.

**Sources:** [VLMEvalKit/docs/en/conf.py:76-79, 209]()

### Autodoc Configuration

The `autodoc` extension extracts API documentation from Python code with the following settings:

| Option | Value | Purpose |
|--------|-------|---------|
| `autodoc_inherit_docstrings` | False | Disable docstring inheritance from parent classes |
| `autodoc_mock_imports` | `['rich', 'attr', 'einops']` | Mock imports for unavailable dependencies during doc build |
| `autodoc_typehints` | `'none'` | Disable type annotation display to reduce verbosity |

**Sources:** [VLMEvalKit/docs/en/conf.py:227-231]()

### Intersphinx Configuration

The `intersphinx` extension enables linking to external documentation:

```mermaid
graph LR
    VLMEVAL["VLMEvalKit Docs"]
    
    PYTHON["Python 3<br/>docs.python.org"]
    NUMPY["NumPy<br/>numpy.org/doc"]
    TORCH["PyTorch<br/>pytorch.org/docs"]
    MMENGINE["MMEngine<br/>mmengine.readthedocs.io"]
    TRANSFORMERS["Transformers<br/>huggingface.co/docs"]
    
    VLMEVAL -->|"intersphinx_mapping"| PYTHON
    VLMEVAL -->|"intersphinx_mapping"| NUMPY
    VLMEVAL -->|"intersphinx_mapping"| TORCH
    VLMEVAL -->|"intersphinx_mapping"| MMENGINE
    VLMEVAL -->|"intersphinx_mapping"| TRANSFORMERS
```

This configuration allows documentation to link to standard library and third-party package documentation without manual URL management.

**Sources:** [VLMEvalKit/docs/en/conf.py:212-219]()

### Copy Button Configuration

The `sphinx_copybutton` extension is configured to ignore Python prompts when copying code:

- `copybutton_prompt_text = r'>>> |\.\.\. '`: Matches `>>>` and `...` prompts
- `copybutton_prompt_is_regexp = True`: Enable regular expression matching

This allows users to copy code examples without including the interactive Python prompt characters.

**Sources:** [VLMEvalKit/docs/en/conf.py:203-204]()

## Output Formats

The documentation system generates multiple output formats to support different use cases.

### HTML Output

HTML is the primary output format, deployed to Read the Docs. Configuration includes:

- **Base filename**: `htmlhelp_basename = 'vlmevalkitdoc'` [VLMEvalKit/docs/en/conf.py:135]()
- **Templates**: Custom templates in `_templates` directory [VLMEvalKit/docs/en/conf.py:71]()
- **Static files**: CSS and JavaScript in `_static` directory [VLMEvalKit/docs/en/conf.py:122]()
- **Root document**: `root_doc = 'index'` [VLMEvalKit/docs/en/conf.py:84]()
- **Excluded patterns**: `['_build', 'Thumbs.db', '.DS_Store']` [VLMEvalKit/docs/en/conf.py:91]()

### EPUB Output

E-book format configuration:

| Field | Value |
|-------|-------|
| `epub_title` | `project` (VLMEvalKit) |
| `epub_exclude_files` | `['search.html']` |

**Sources:** [VLMEvalKit/docs/en/conf.py:182-194]()

### LaTeX/PDF Output

LaTeX generation settings for PDF creation:

```mermaid
graph LR
    SOURCE["Source Files"]
    LATEX["LaTeX Build"]
    PDF["PDF Output"]
    
    SOURCE -->|"sphinx-build -M latex"| LATEX
    LATEX -->|"pdflatex"| PDF
    
    LATEX_OPTS["latex_documents"]
    LATEX_OPTS --> LATEX
    
    LATEX_OPTS --> ROOT["root_doc: index"]
    LATEX_OPTS --> TARGET["Target: vlmevalkit.tex"]
    LATEX_OPTS --> TITLE["Title: VLMEvalKit Documentation"]
    LATEX_OPTS --> CLASS["documentclass: manual"]
```

The LaTeX configuration is defined in [VLMEvalKit/docs/en/conf.py:156-159]() with the tuple format: `(source_start_file, target_name, title, author, documentclass)`.

**Sources:** [VLMEvalKit/docs/en/conf.py:139-159]()

### Man Pages Output

Unix manual page generation:

- **Source**: `root_doc` (index)
- **Name**: vlmevalkit
- **Description**: VLMEvalKit Documentation
- **Section**: 1 (General Commands)

**Sources:** [VLMEvalKit/docs/en/conf.py:165-166]()

### Texinfo Output

GNU Info format documentation:

- **Project**: vlmevalkit
- **Category**: Miscellaneous
- **Description**: "AGI evaluation toolbox and benchmark."

**Sources:** [VLMEvalKit/docs/en/conf.py:173-177]()

## Build Environment Requirements

The documentation build requires specific dependencies managed through `requirements/docs.txt`, which is referenced in the Read the Docs configuration. The build environment uses:

- **Operating System**: Ubuntu 22.04
- **Python Version**: 3.8
- **Build Tool**: sphinx-build
- **Theme Package**: pytorch_sphinx_theme

These requirements ensure consistent documentation builds across local development environments and Read the Docs deployment.

**Sources:** [VLMEvalKit/docs/en/.readthedocs.yaml:4-17](), [VLMEvalKit/docs/en/conf.py:19]()

---

# Page: Multi-language Documentation

# Multi-language Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/index.rst](VLMEvalKit/docs/en/index.rst)
- [VLMEvalKit/docs/ja/README_ja.md](VLMEvalKit/docs/ja/README_ja.md)
- [VLMEvalKit/docs/zh-CN/README_zh-CN.md](VLMEvalKit/docs/zh-CN/README_zh-CN.md)

</details>



## Purpose and Scope

This document describes the multi-language documentation infrastructure in the LLaVA-UHD repository, specifically covering the VLMEvalKit framework's documentation system. The documentation is provided in three languages: English, Chinese (Simplified), and Japanese, enabling broad international accessibility for researchers and developers.

For information about the Sphinx build system and documentation generation process, see [Documentation Build Infrastructure](#5.1). For details on documentation styling and assets, see [Documentation Assets and Styling](#5.3).

## Overview

The VLMEvalKit documentation system supports three language variants with parallel content structures. Each language variant maintains its own directory tree within the `VLMEvalKit/docs/` directory:

```
VLMEvalKit/docs/
├── en/          # English documentation
├── zh-CN/       # Chinese (Simplified) documentation
└── ja/          # Japanese documentation
```

The system provides two documentation formats:
1. **Sphinx-based documentation** (English) - structured technical documentation with navigation
2. **Markdown README files** (all languages) - comprehensive single-page documentation

Sources: [VLMEvalKit/docs/en/index.rst:1-49](), [VLMEvalKit/docs/zh-CN/README_zh-CN.md:1-197](), [VLMEvalKit/docs/ja/README_ja.md:1-178]()

## Documentation Directory Structure

```mermaid
graph TB
    subgraph "VLMEvalKit/docs/"
        EN["en/<br/>English Documentation"]
        ZH["zh-CN/<br/>Chinese Documentation"]
        JA["ja/<br/>Japanese Documentation"]
        
        subgraph "English Structure"
            EN_INDEX["index.rst<br/>Sphinx Entry Point"]
            EN_QUICK["get_started/Quickstart.md"]
            EN_DEV["advanced_guides/Development.md"]
        end
        
        subgraph "Chinese Structure"
            ZH_README["README_zh-CN.md<br/>Complete Documentation"]
            ZH_QUICK["get_started/Quickstart.md"]
            ZH_DEV["Development_zh-CN.md"]
        end
        
        subgraph "Japanese Structure"
            JA_README["README_ja.md<br/>Complete Documentation"]
        end
    end
    
    EN --> EN_INDEX
    EN --> EN_QUICK
    EN --> EN_DEV
    
    ZH --> ZH_README
    ZH --> ZH_QUICK
    ZH --> ZH_DEV
    
    JA --> JA_README
    
    EN_INDEX -.references.-> EN_QUICK
    EN_INDEX -.references.-> EN_DEV
```

**Directory Structure Breakdown:**

| Language | Directory Path | Primary Entry Point | Format |
|----------|---------------|---------------------|---------|
| English | `VLMEvalKit/docs/en/` | `index.rst` | Sphinx (reStructuredText) |
| Chinese | `VLMEvalKit/docs/zh-CN/` | `README_zh-CN.md` | Markdown |
| Japanese | `VLMEvalKit/docs/ja/` | `README_ja.md` | Markdown |

Sources: [VLMEvalKit/docs/en/index.rst:1-49](), [VLMEvalKit/docs/zh-CN/README_zh-CN.md:1-197](), [VLMEvalKit/docs/ja/README_ja.md:1-178]()

## English Documentation Structure (Sphinx)

The English documentation uses Sphinx with reStructuredText format and provides a hierarchical navigation structure.

### Index File Organization

The main entry point is `index.rst`, which organizes documentation into sections using Sphinx's `toctree` directive:

```mermaid
graph TD
    INDEX["index.rst<br/>Main Entry"]
    
    subgraph "Start Your First Step"
        QUICK["get_started/Quickstart.md"]
    end
    
    subgraph "Advanced Tutorial"
        DEV["advanced_guides/Development.md"]
    end
    
    subgraph "Index and Tables"
        GENINDEX["genindex<br/>General Index"]
        SEARCH["search<br/>Search Page"]
    end
    
    INDEX -->|maxdepth: 1| QUICK
    INDEX -->|maxdepth: 1| DEV
    INDEX --> GENINDEX
    INDEX --> SEARCH
```

**Key Structural Elements:**

- **Title**: "Welcome to the VLMEvalKit Tutorial!" [VLMEvalKit/docs/en/index.rst:1]()
- **Getting Started Section**: Links to quickstart guide at [VLMEvalKit/docs/en/index.rst:15-20]()
- **Advanced Tutorial Section**: Links to development guide at [VLMEvalKit/docs/en/index.rst:30-35]()
- **Search Infrastructure**: Provides `genindex` and `search` directives at [VLMEvalKit/docs/en/index.rst:44-48]()

Sources: [VLMEvalKit/docs/en/index.rst:1-49]()

## Chinese Documentation Structure

The Chinese documentation is provided as a comprehensive single-page Markdown file with internal navigation.

### Content Organization

```mermaid
graph TB
    README["README_zh-CN.md<br/>Main Documentation"]
    
    subgraph "Header Section"
        LOGO["Logo and Badges"]
        LINKS["Language Switcher<br/>EN/ZH/JA"]
        NAV["Navigation Links"]
    end
    
    subgraph "Main Content Sections"
        UPDATE["🆕 更新<br/>Updates"]
        DATA["📊 数据集和模型<br/>Datasets & Models"]
        QUICK["🏗️ 快速开始<br/>Quickstart"]
        DEV["🛠️ 开发指南<br/>Development"]
        GOAL["🎯 目标<br/>Goals"]
        CITE["🖊️ 引用<br/>Citation"]
    end
    
    subgraph "Reference Tables"
        IMG_DS["Image Dataset Table"]
        VID_DS["Video Dataset Table"]
        API_MODEL["API Model List"]
        LOCAL_MODEL["Local Model List"]
    end
    
    README --> LOGO
    README --> LINKS
    README --> NAV
    README --> UPDATE
    README --> DATA
    README --> QUICK
    README --> DEV
    README --> GOAL
    README --> CITE
    
    DATA --> IMG_DS
    DATA --> VID_DS
    DATA --> API_MODEL
    DATA --> LOCAL_MODEL
```

**Section Breakdown:**

| Section | Line Range | Purpose |
|---------|------------|---------|
| Header & Badges | [1-22]() | Logo, badges, language navigation |
| Updates (🆕) | [26-37]() | Recent changes and new features |
| Datasets & Models (📊) | [39-124]() | Comprehensive model and benchmark lists |
| Quickstart (🏗️) | [139-141]() | Quick setup reference |
| Development (🛠️) | [143-150]() | Contributor guidelines |
| Goals (🎯) | [152-163]() | Project objectives |
| Citation (🖊️) | [165-196]() | BibTeX and references |

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:1-197]()

## Japanese Documentation Structure

The Japanese documentation follows a similar structure to the Chinese version but with language-specific content.

### Content Organization

```mermaid
graph TB
    README["README_ja.md<br/>Main Documentation"]
    
    subgraph "Header Section"
        LOGO["Logo and Badges"]
        LINKS["Language Switcher<br/>EN/ZH/JA"]
        NAV["Navigation Links"]
        NOTICE["Language Update Notice"]
    end
    
    subgraph "Main Content"
        DATA["📊 データセットとモデル<br/>Datasets & Models"]
        QUICK["🏗️ クイックスタート<br/>Quickstart"]
        DEV["🛠️ 開発ガイド<br/>Development"]
        GOAL["🎯 目標<br/>Goals"]
        CITE["🖊️ 引用<br/>Citation"]
    end
    
    subgraph "Dataset Tables"
        IMG_BENCH["Image Understanding Datasets"]
        VID_BENCH["Video Understanding Datasets"]
    end
    
    subgraph "Model Lists"
        API_MODELS["API Models"]
        PYTORCH_MODELS["PyTorch/HF Models"]
        VERSION_REC["Transformers Version Recommendations"]
    end
    
    README --> LOGO
    README --> LINKS
    README --> NAV
    README --> NOTICE
    README --> DATA
    README --> QUICK
    README --> DEV
    README --> GOAL
    README --> CITE
    
    DATA --> IMG_BENCH
    DATA --> VID_BENCH
    DATA --> API_MODELS
    DATA --> PYTORCH_MODELS
    DATA --> VERSION_REC
```

**Notable Feature - Translation Notice:**

The Japanese documentation includes a disclaimer at [VLMEvalKit/docs/ja/README_ja.md:26]():
```markdown
PS: 日本語の README には最新のアップデートがすべて含まれていない場合があります。英語版をご確認ください。
```
Translation: "PS: The Japanese README may not include all the latest updates. Please check the English version."

Sources: [VLMEvalKit/docs/ja/README_ja.md:1-178]()

## Language Navigation and Cross-References

All three language variants include cross-references to enable seamless language switching.

### Cross-Reference Implementation

```mermaid
graph LR
    EN["English<br/>/README.md"]
    ZH["Chinese<br/>/docs/zh-CN/README_zh-CN.md"]
    JA["Japanese<br/>/docs/ja/README_ja.md"]
    
    EN -.link.-> ZH
    EN -.link.-> JA
    ZH -.link.-> EN
    ZH -.link.-> JA
    JA -.link.-> EN
    JA -.link.-> ZH
```

**Language Switcher Format:**

**English:** [VLMEvalKit/docs/en/index.rst]() (Sphinx-based, no explicit switcher in index)

**Chinese:** [VLMEvalKit/docs/zh-CN/README_zh-CN.md:9]()
```markdown
[English](/README.md) | 简体中文 | [日本語](/docs/ja/README_ja.md)
```

**Japanese:** [VLMEvalKit/docs/ja/README_ja.md:9]()
```markdown
[English](/README.md) | [简体中文](/docs/zh-CN/README_zh-CN.md) | 日本語
```

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:9](), [VLMEvalKit/docs/ja/README_ja.md:9]()

## Content Coverage Comparison

Different language versions maintain similar but not identical content coverage:

| Content Section | English | Chinese | Japanese | Notes |
|----------------|---------|---------|----------|-------|
| Dataset Tables | ✓ | ✓ | ✓ | All languages |
| Model Lists | ✓ | ✓ | ✓ | All languages |
| Updates Section | - | ✓ | - | Chinese only |
| Transformers Version Guide | ✓ | ✓ | ✓ | All languages |
| Code Examples | ✓ | ✓ | ✓ | All languages |
| Quickstart Guide | ✓ (separate) | ✓ (inline) | ✓ (inline) | Different formats |
| Development Guide | ✓ (separate) | ✓ (inline) | ✓ (inline) | Different formats |

**Code Example Comparison:**

All three languages include Python usage examples with slight variations:

**English:** [VLMEvalKit/docs/ja/README_ja.md:108-118]()
```python
# デモ (Demo)
from vlmeval.config import supported_VLM
model = supported_VLM['idefics_9b_instruct']()
# 単一画像のフォワード (Single image forward)
ret = model.generate(['assets/apple.jpg', 'この画像には何がありますか？'])
```

**Chinese:** [VLMEvalKit/docs/zh-CN/README_zh-CN.md:128-137]()
```python
from vlmeval.config import supported_VLM
model = supported_VLM['idefics_9b_instruct']()
# 前向单张图片
ret = model.generate(['assets/apple.jpg', 'What is in this image?'])
```

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:128-137](), [VLMEvalKit/docs/ja/README_ja.md:108-118]()

## Dataset and Model Documentation

All language versions maintain comprehensive tables of supported datasets and models with language-specific formatting.

### Dataset Table Structure

```mermaid
graph TB
    subgraph "Image Understanding Datasets"
        IMG_TABLE["Dataset Table"]
        
        subgraph "Columns"
            DATASET["Dataset Name<br/>& Links"]
            DS_NAME["Dataset Name<br/>for run.py"]
            TASK["Task Type<br/>MCQ/VQA/Y-N"]
        end
    end
    
    subgraph "Video Understanding Datasets"
        VID_TABLE["Video Dataset Table"]
        
        subgraph "Columns"
            VID_DS["Dataset Name"]
            VID_NAME["Dataset Name<br/>for run.py"]
            VID_TASK["Task Type"]
        end
    end
    
    IMG_TABLE --> DATASET
    IMG_TABLE --> DS_NAME
    IMG_TABLE --> TASK
    
    VID_TABLE --> VID_DS
    VID_TABLE --> VID_NAME
    VID_TABLE --> VID_TASK
```

**Example - Image Dataset Table (Chinese):**

From [VLMEvalKit/docs/zh-CN/README_zh-CN.md:49-68]():

| 数据集 | 数据集名称 (用于 run.py) | 任务类型 |
|--------|------------------------|---------|
| MMBench Series | MMBench_DEV_[EN/CN] | MCQ |
| MME | MME | Y/N |
| SEEDBench Series | SEEDBench_IMG | MCQ |

**Example - Video Dataset Table (Japanese):**

From [VLMEvalKit/docs/ja/README_ja.md:67-71]():

| Dataset | Dataset Names (for run.py) | Task |
|---------|---------------------------|------|
| MMBench-Video | MMBench-Video | VQA |
| Video-MME | Video-MME | MCQ |

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:49-68](), [VLMEvalKit/docs/ja/README_ja.md:34-56](), [VLMEvalKit/docs/ja/README_ja.md:67-71]()

### Model List Organization

All language versions organize supported models into two categories:

1. **API Models** - Proprietary models accessed via API
2. **PyTorch/HuggingFace Models** - Open-source models

**Model Capability Icons:**

| Icon | Meaning | Languages |
|------|---------|-----------|
| 🎞️ | Multi-image input support | All |
| 🚅 | Ready to use (no configuration needed) | All |
| 🎬 | Video input support | All |

**Example Model Entry (Chinese):**

From [VLMEvalKit/docs/zh-CN/README_zh-CN.md:88-91]():
```markdown
| [**GPT-4v (20231106, 20240409)**](...) 🎞️🚅 | [**GPT-4o**](...) 🎞️🚅 |
```

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:86-114](), [VLMEvalKit/docs/ja/README_ja.md:72-107]()

## External Links and Resources

All language versions include consistent external resource links:

### Common External Resources

```mermaid
graph TB
    DOCS["Documentation"]
    
    subgraph "Leaderboards"
        OPENCOMPASS["OpenCompass Leaderboard<br/>rank.opencompass.org.cn"]
        HF_BOARD["HuggingFace Leaderboard<br/>open_vlm_leaderboard"]
    end
    
    subgraph "Community"
        DISCORD["Discord Channel<br/>evDT4GZmxN"]
        GITHUB["GitHub Repository<br/>Issues & PRs"]
    end
    
    subgraph "Academic"
        ARXIV["ArXiv Paper<br/>2407.11691"]
        HF_RECORDS["Evaluation Records<br/>OpenVLMRecords"]
    end
    
    DOCS --> OPENCOMPASS
    DOCS --> HF_BOARD
    DOCS --> DISCORD
    DOCS --> GITHUB
    DOCS --> ARXIV
    DOCS --> HF_RECORDS
```

**Link Examples:**

**English Sphinx Index:** No external links in the provided excerpt of [VLMEvalKit/docs/en/index.rst]()

**Chinese README:** [VLMEvalKit/docs/zh-CN/README_zh-CN.md:11-21]()
```markdown
<a href="https://rank.opencompass.org.cn/leaderboard-multimodal">🏆 OpenCompass 排行榜 </a>
<a href="https://huggingface.co/spaces/opencompass/open_vlm_leaderboard">🤗 HuggingFace 排行榜</a>
<a href="https://discord.gg/evDT4GZmxN">🔊 Discord</a>
```

**Japanese README:** [VLMEvalKit/docs/ja/README_ja.md:11-21]()
```markdown
<a href="https://rank.opencompass.org.cn/leaderboard-multimodal">🏆 OpenCompass Learderboard </a>
<a href="https://huggingface.co/spaces/opencompass/open_vlm_leaderboard">🤗 HF Leaderboard</a>
<a href="https://discord.gg/evDT4GZmxN">🔊 Discord Channel</a>
```

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:11-21](), [VLMEvalKit/docs/ja/README_ja.md:11-21]()

## Language-Specific Content Differences

### Update Sections

The Chinese documentation includes a comprehensive updates section that is not present in other language versions:

From [VLMEvalKit/docs/zh-CN/README_zh-CN.md:26-37]():
```markdown
## 🆕 更新
- **[2024-08-29]** 支持了 [**PLLaVA**](https://arxiv.org/abs/2404.16994)
- **[2024-08-29]** 支持了 [**GMAI-MMBench**](https://huggingface.co/papers/2408.03361)
- **[2024-08-28]** 支持了 [**VideoChat2-HD**](https://huggingface.co/OpenGVLab/...)
```

### Transformers Version Recommendations

All three languages include detailed version compatibility tables:

**Chinese Example:** [VLMEvalKit/docs/zh-CN/README_zh-CN.md:117-124]()

| Transformers Version | Compatible Models |
|---------------------|-------------------|
| `transformers==4.33.0` | Qwen series, Monkey series, InternLM-XComposer Series |
| `transformers==4.37.0` | LLaVA series, ShareGPT4V series, CogVLM Series |
| `transformers==4.40.0` | IDEFICS2, Bunny-Llama3, MiniCPM-Llama3-V2.5 |
| `transformers==latest` | LLaVA-Next series, PaliGemma-3B, Chameleon series |

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:117-124](), [VLMEvalKit/docs/ja/README_ja.md:99-106]()

## Citation and Attribution

All language versions include consistent citation information for the VLMEvalKit paper:

**BibTeX Entry (consistent across all languages):**

From [VLMEvalKit/docs/zh-CN/README_zh-CN.md:173-182]():
```bibtex
@misc{duan2024vlmevalkit,
      title={VLMEvalKit: An Open-Source Toolkit for Evaluating Large Multi-Modality Models},
      author={Haodong Duan and Junming Yang and Yuxuan Qiao and Xinyu Fang and Lin Chen and Yuan Liu and Xiaoyi Dong and Yuhang Zang and Pan Zhang and Jiaqi Wang and Dahua Lin and Kai Chen},
      year={2024},
      eprint={2407.11691},
      archivePrefix={arXiv},
      primaryClass={cs.CV},
      url={https://arxiv.org/abs/2407.11691},
}
```

**GitHub Badges (consistent format across languages):**

All language versions include shields.io badges for:
- Contributors: `github-contributors-shield`
- Forks: `github-forks-shield`
- Stars: `github-stars-shield`
- Issues: `github-issues-shield`
- License: `github-license-shield`

Sources: [VLMEvalKit/docs/zh-CN/README_zh-CN.md:173-196](), [VLMEvalKit/docs/ja/README_ja.md:154-177]()

## Translation Maintenance Strategy

The documentation structure reveals a specific maintenance approach:

### Primary-Secondary Language Model

```mermaid
graph TB
    EN["English Documentation<br/>PRIMARY"]
    ZH["Chinese Documentation<br/>SECONDARY (Full)"]
    JA["Japanese Documentation<br/>SECONDARY (Partial)"]
    
    SOURCE["Source Code Changes"]
    
    SOURCE -->|Updated frequently| EN
    EN -->|Translated periodically| ZH
    EN -->|Translated periodically| JA
    
    JA -.disclaimer.-> NOTE["May not include<br/>latest updates"]
    
    style EN fill:#e8f4f8
    style NOTE fill:#fff3cd
```

**Evidence of Translation Lag:**

Japanese documentation includes explicit notice at [VLMEvalKit/docs/ja/README_ja.md:26]():
```markdown
PS: 日本語の README には最新のアップデートがすべて含まれていない場合があります。
```

**Update Frequency Indicators:**

- English: Primary, most current
- Chinese: Includes recent updates section (last update: 2024-08-29)
- Japanese: May lag behind, explicit notice provided

Sources: [VLMEvalKit/docs/ja/README_ja.md:26](), [VLMEvalKit/docs/zh-CN/README_zh-CN.md:26-37]()

## Documentation Access Patterns

### User Navigation Flow

```mermaid
sequenceDiagram
    participant User
    participant ROOT as "Root README"
    participant EN as "English Docs"
    participant ZH as "Chinese Docs"
    participant JA as "Japanese Docs"
    
    User->>ROOT: Visit repository
    ROOT->>User: Display badges & links
    
    alt User prefers English
        User->>EN: Navigate to /docs/en/
        EN->>User: Sphinx documentation
    else User prefers Chinese
        User->>ZH: Navigate to /docs/zh-CN/
        ZH->>User: Complete README
    else User prefers Japanese
        User->>JA: Navigate to /docs/ja/
        JA->>User: Complete README + notice
        Note over JA,User: Check English for latest updates
    end
    
    User->>User: Switch language via links
```

Sources: [VLMEvalKit/docs/en/index.rst:1-49](), [VLMEvalKit/docs/zh-CN/README_zh-CN.md:1-197](), [VLMEvalKit/docs/ja/README_ja.md:1-178]()

## Summary

The multi-language documentation system provides:

1. **Three language variants**: English (Sphinx), Chinese (Markdown), Japanese (Markdown)
2. **Consistent structure**: All versions cover datasets, models, quickstart, and development guides
3. **Language switching**: Cross-references enable seamless navigation between languages
4. **Format diversity**: Sphinx-based hierarchical docs for English, single-page Markdown for Asian languages
5. **Translation strategy**: English as primary, with periodic translation to secondary languages
6. **Transparency**: Japanese version explicitly notes potential translation lag

The system balances comprehensive coverage with practical maintainability, acknowledging that non-English documentation may lag behind the rapidly evolving English source while still providing substantial value to international users.

Sources: [VLMEvalKit/docs/en/index.rst:1-49](), [VLMEvalKit/docs/zh-CN/README_zh-CN.md:1-197](), [VLMEvalKit/docs/ja/README_ja.md:1-178]()

---

# Page: Documentation Assets and Styling

# Documentation Assets and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/assets/LOGO.svg](VLMEvalKit/assets/LOGO.svg)
- [VLMEvalKit/docs/en/_static/css/readthedocs.css](VLMEvalKit/docs/en/_static/css/readthedocs.css)
- [VLMEvalKit/docs/en/_static/image/logo.svg](VLMEvalKit/docs/en/_static/image/logo.svg)
- [VLMEvalKit/docs/en/_static/js/custom.js](VLMEvalKit/docs/en/_static/js/custom.js)
- [VLMEvalKit/docs/en/_templates/404.html](VLMEvalKit/docs/en/_templates/404.html)
- [VLMEvalKit/docs/zh-CN/_static/css/readthedocs.css](VLMEvalKit/docs/zh-CN/_static/css/readthedocs.css)
- [VLMEvalKit/docs/zh-CN/_static/image/logo.svg](VLMEvalKit/docs/zh-CN/_static/image/logo.svg)
- [VLMEvalKit/docs/zh-CN/_static/js/custom.js](VLMEvalKit/docs/zh-CN/_static/js/custom.js)

</details>



## Purpose and Scope

This document describes the static assets, styling resources, and templates used to present the VLMEvalKit documentation. It covers the logo files, CSS stylesheets, JavaScript enhancements, and custom HTML templates that define the visual appearance and interactive behavior of the documentation across all language versions.

For information about the documentation build system itself, see [Documentation Build Infrastructure](#5.1). For details on multi-language support, see [Multi-language Documentation](#5.2).

---

## Asset Directory Structure

The documentation assets are organized in a hierarchical structure that separates shared assets from language-specific deployments.

### Directory Layout

```mermaid
graph TD
    ROOT["VLMEvalKit/"]
    ASSETS["assets/"]
    MAIN_LOGO["LOGO.svg"]
    DOCS["docs/"]
    EN["en/"]
    ZH["zh-CN/"]
    JA["ja/"]
    
    EN_STATIC["_static/"]
    EN_CSS["css/"]
    EN_IMG["image/"]
    EN_JS["js/"]
    EN_TEMPLATES["_templates/"]
    
    ZH_STATIC["_static/"]
    ZH_CSS["css/"]
    ZH_IMG["image/"]
    ZH_JS["js/"]
    
    ROOT --> ASSETS
    ROOT --> DOCS
    ASSETS --> MAIN_LOGO
    DOCS --> EN
    DOCS --> ZH
    DOCS --> JA
    
    EN --> EN_STATIC
    EN --> EN_TEMPLATES
    EN_STATIC --> EN_CSS
    EN_STATIC --> EN_IMG
    EN_STATIC --> EN_JS
    
    ZH --> ZH_STATIC
    ZH_STATIC --> ZH_CSS
    ZH_STATIC --> ZH_IMG
    ZH_STATIC --> ZH_JS
    
    EN_CSS -.-> CSS_FILE["readthedocs.css"]
    EN_IMG -.-> LOGO_FILE["logo.svg"]
    EN_JS -.-> JS_FILE["custom.js"]
    EN_TEMPLATES -.-> TEMPLATE_FILE["404.html"]
    
    ZH_CSS -.-> CSS_FILE2["readthedocs.css"]
    ZH_IMG -.-> LOGO_FILE2["logo.svg"]
    ZH_JS -.-> JS_FILE2["custom.js"]
```

**Sources:** [VLMEvalKit/assets/LOGO.svg:1-9](), [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-6](), [VLMEvalKit/docs/en/_static/image/logo.svg:1-3](), [VLMEvalKit/docs/en/_static/js/custom.js:1-11](), [VLMEvalKit/docs/en/_templates/404.html:1-19]()

---

## Logo Assets

The VLMEvalKit project uses a custom SVG logo that is deployed in multiple locations and formats.

### Master Logo

The master logo is located at [VLMEvalKit/assets/LOGO.svg:1-9](). It is an SVG file with the following characteristics:

| Property | Value |
|----------|-------|
| Format | SVG 1.1 |
| Original Dimensions | 1920 × 480 pixels |
| ViewBox | 0 0 1920 480 |
| Content | Geometric logo + "VLMEvalKit" text |
| Font | Amethysta (embedded as base64) |
| Color Scheme | Blue gradient (RGB values: 88,120,180 / 54,86,155 / 27,56,130) |

The logo consists of three geometric shapes forming an abstract representation, followed by the "VLMEvalKit" wordmark.

**Sources:** [VLMEvalKit/assets/LOGO.svg:1-9]()

### Documentation Logo

Each language version contains a scaled-down logo at `docs/{lang}/_static/image/logo.svg`. This version:

| Property | Value |
|----------|-------|
| Display Dimensions | 210 × 36 pixels |
| ViewBox | 0 0 1920 480 (same as master) |
| Purpose | Header display in documentation |
| File Size | Identical content to master logo |

The documentation logo is referenced by the CSS as `../image/logo.svg` from the stylesheet location.

**Sources:** [VLMEvalKit/docs/en/_static/image/logo.svg:1-3](), [VLMEvalKit/docs/zh-CN/_static/image/logo.svg:1-3]()

---

## CSS Styling

The documentation uses a custom stylesheet that extends the Read the Docs theme with project-specific branding and layout adjustments.

### Stylesheet Structure

```mermaid
graph LR
    RTD_BASE["Read the Docs Base Theme"]
    CUSTOM_CSS["readthedocs.css"]
    HEADER["Header Styling"]
    LAYOUT["Responsive Layout"]
    CODE["Code Block Styling"]
    TABLES["Table Styling"]
    IMAGES["Image Styling"]
    
    RTD_BASE --> CUSTOM_CSS
    CUSTOM_CSS --> HEADER
    CUSTOM_CSS --> LAYOUT
    CUSTOM_CSS --> CODE
    CUSTOM_CSS --> TABLES
    CUSTOM_CSS --> IMAGES
```

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-64]()

### Header Logo Configuration

The header logo is configured using the `.header-logo` class:

```css
.header-logo {
  background-image: url("../image/logo.svg");
  background-size: 275px 80px;
  height: 80px;
  width: 275px;
}
```

This class applies the logo as a background image and sizes it appropriately for the documentation header.

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-6]()

### Responsive Layout Rules

The stylesheet defines two major breakpoints for responsive layout:

| Breakpoint | Target | Adjustments |
|------------|--------|-------------|
| 1100px | `.header-logo` | Repositioned with `top: -25px` |
| 2000px | Content containers | Expanded to 1200px width, fixed right menu positioning |

At the 2000px breakpoint, the following adjustments occur:

- `.pytorch-content-left`: width 1200px, margin-left 30px
- `article.pytorch-article`: max-width 1200px
- `.pytorch-breadcrumbs-wrapper`: width 1200px
- `.pytorch-right-menu.scrolling-fixed`: fixed positioning at left 1580px

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:9-35]()

### Code Block Styling

Inline code within article sections receives custom styling:

```css
article.pytorch-article section code {
  padding: .2em .4em;
  background-color: #f3f4f7;
  border-radius: 5px;
}
```

This styling is explicitly disabled for code within tables to maintain table formatting:

```css
article.pytorch-article section table code {
  padding: unset;
  background-color: unset;
  border-radius: unset;
}
```

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:38-49]()

### Additional Styling Rules

| Selector | Purpose | Styling |
|----------|---------|---------|
| `table.autosummary td` | API summary tables | 50% width per cell |
| `img.align-center` | Centered images | `display: block` with auto margins |
| `article.pytorch-article p.rubric` | Section rubrics | `font-weight: bold` |
| `pre` | Preformatted text | `white-space: pre` (preserve whitespace) |

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:15-63]()

### CSS Consistency Across Languages

The CSS files are identical across English and Chinese documentation:

```mermaid
graph TD
    TEMPLATE["CSS Template"]
    EN_CSS["docs/en/_static/css/readthedocs.css"]
    ZH_CSS["docs/zh-CN/_static/css/readthedocs.css"]
    
    TEMPLATE -.->|identical content| EN_CSS
    TEMPLATE -.->|identical content| ZH_CSS
```

This ensures consistent styling regardless of the documentation language.

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-64](), [VLMEvalKit/docs/zh-CN/_static/css/readthedocs.css:1-64]()

---

## JavaScript Enhancements

The documentation includes custom JavaScript to enhance interactive table functionality.

### DataTables Integration

The `custom.js` file initializes DataTables on elements with the `.model-summary` class:

```javascript
$(document).ready(function () {
  $('.model-summary').DataTable({
    "stateSave": false,
    "lengthChange": false,
    "pageLength": 20,
    "order": []
  });
});
```

### DataTables Configuration

| Option | Value | Purpose |
|--------|-------|---------|
| `stateSave` | `false` | Disables saving table state to localStorage |
| `lengthChange` | `false` | Hides the page length selector |
| `pageLength` | `20` | Shows 20 rows per page |
| `order` | `[]` | Disables initial column sorting |

This configuration is optimized for displaying model performance summaries and benchmark tables in a standardized format.

**Sources:** [VLMEvalKit/docs/en/_static/js/custom.js:1-11]()

### JavaScript File Mapping

```mermaid
graph LR
    JQUERY["jQuery Library"]
    DATATABLES["DataTables Plugin"]
    CUSTOM["custom.js"]
    TABLES["Model Summary Tables"]
    
    JQUERY --> DATATABLES
    JQUERY --> CUSTOM
    DATATABLES --> CUSTOM
    CUSTOM -->|"$('.model-summary').DataTable()"| TABLES
```

**Sources:** [VLMEvalKit/docs/en/_static/js/custom.js:3-10]()

### Cross-Language JavaScript Consistency

Like the CSS files, the JavaScript files are identical across languages:

```mermaid
graph TD
    JS_TEMPLATE["JavaScript Template"]
    EN_JS["docs/en/_static/js/custom.js"]
    ZH_JS["docs/zh-CN/_static/js/custom.js"]
    
    JS_TEMPLATE -.->|identical content| EN_JS
    JS_TEMPLATE -.->|identical content| ZH_JS
```

**Sources:** [VLMEvalKit/docs/en/_static/js/custom.js:1-11](), [VLMEvalKit/docs/zh-CN/_static/js/custom.js:1-11]()

---

## Custom HTML Templates

The documentation includes custom Jinja2 templates that extend the base Read the Docs theme.

### 404 Error Page

The custom 404 page is located at [VLMEvalKit/docs/en/_templates/404.html:1-19]():

```mermaid
graph TD
    LAYOUT["layout.html<br/>(Base Template)"]
    CUSTOM_404["404.html<br/>(Custom Template)"]
    BODY_BLOCK["body Block"]
    HEADING["Page Not Found Heading"]
    MESSAGE["Error Message"]
    NAVIGATION["Navigation Suggestions"]
    HOMEPAGE_LINK["Homepage Link"]
    
    LAYOUT -->|extends| CUSTOM_404
    CUSTOM_404 --> BODY_BLOCK
    BODY_BLOCK --> HEADING
    BODY_BLOCK --> MESSAGE
    BODY_BLOCK --> NAVIGATION
    NAVIGATION --> HOMEPAGE_LINK
```

**Sources:** [VLMEvalKit/docs/en/_templates/404.html:1-19]()

### 404 Template Structure

The template extends `layout.html` and overrides the `body` block:

| Component | Content |
|-----------|---------|
| Header | `<h1>Page Not Found</h1>` |
| Description | Explanation that the page cannot be found |
| Version switching note | Informs users that pages may move between versions |
| Navigation aid | Link to homepage using `{{ pathto(root_doc) }}` |

The template uses Jinja2 templating syntax with the `pathto()` function to generate correct links to the documentation root.

**Sources:** [VLMEvalKit/docs/en/_templates/404.html:1-19]()

### Template Directory Structure

```mermaid
graph TD
    SPHINX["Sphinx Build System"]
    TEMPLATES["_templates/ Directory"]
    CUSTOM_404["404.html"]
    LAYOUT["layout.html<br/>(RTD Base)"]
    
    SPHINX -->|searches for templates| TEMPLATES
    TEMPLATES --> CUSTOM_404
    CUSTOM_404 -->|extends| LAYOUT
```

Custom templates in the `_templates/` directory override or extend the base Read the Docs theme templates.

**Sources:** [VLMEvalKit/docs/en/_templates/404.html:1-19]()

---

## Asset Loading and Reference Flow

The following diagram illustrates how assets are loaded and referenced during documentation rendering:

```mermaid
graph TD
    SPHINX_BUILD["Sphinx Build Process"]
    CONFIG["conf.py"]
    HTML_PAGES["HTML Pages"]
    
    CSS_REF["CSS Reference<br/>&lt;link&gt; tag"]
    JS_REF["JS Reference<br/>&lt;script&gt; tag"]
    
    READTHEDOCS_CSS["_static/css/readthedocs.css"]
    CUSTOM_JS["_static/js/custom.js"]
    LOGO_SVG["_static/image/logo.svg"]
    
    HEADER_ELEMENT[".header-logo Element"]
    TABLE_ELEMENTS[".model-summary Tables"]
    
    SPHINX_BUILD --> CONFIG
    CONFIG --> HTML_PAGES
    
    HTML_PAGES --> CSS_REF
    HTML_PAGES --> JS_REF
    
    CSS_REF --> READTHEDOCS_CSS
    JS_REF --> CUSTOM_JS
    
    READTHEDOCS_CSS -->|background-image: url()| LOGO_SVG
    READTHEDOCS_CSS --> HEADER_ELEMENT
    
    CUSTOM_JS -->|$().DataTables()| TABLE_ELEMENTS
```

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-6](), [VLMEvalKit/docs/en/_static/js/custom.js:3-10]()

---

## Asset Deployment Strategy

The documentation uses a replicated asset strategy across language versions:

| Asset Type | Master Location | Deployment Location(s) |
|------------|----------------|------------------------|
| Logo (master) | `assets/LOGO.svg` | Repository root |
| Logo (docs) | N/A | `docs/{lang}/_static/image/logo.svg` |
| CSS | N/A | `docs/{lang}/_static/css/readthedocs.css` |
| JavaScript | N/A | `docs/{lang}/_static/js/custom.js` |
| Templates | N/A | `docs/{lang}/_templates/*.html` |

### Replication Pattern

```mermaid
graph TD
    SHARED_DESIGN["Shared Design Assets"]
    
    EN_DEPLOY["English Deployment<br/>docs/en/_static/"]
    ZH_DEPLOY["Chinese Deployment<br/>docs/zh-CN/_static/"]
    JA_DEPLOY["Japanese Deployment<br/>docs/ja/_static/"]
    
    SHARED_DESIGN -.->|replicate| EN_DEPLOY
    SHARED_DESIGN -.->|replicate| ZH_DEPLOY
    SHARED_DESIGN -.->|replicate| JA_DEPLOY
    
    EN_DEPLOY --> EN_CSS["readthedocs.css"]
    EN_DEPLOY --> EN_LOGO["logo.svg"]
    EN_DEPLOY --> EN_JS["custom.js"]
    
    ZH_DEPLOY --> ZH_CSS["readthedocs.css"]
    ZH_DEPLOY --> ZH_LOGO["logo.svg"]
    ZH_DEPLOY --> ZH_JS["custom.js"]
    
    JA_DEPLOY --> JA_CSS["readthedocs.css"]
    JA_DEPLOY --> JA_LOGO["logo.svg"]
    JA_DEPLOY --> JA_JS["custom.js"]
```

This replication ensures that each language version is self-contained and can be built independently.

**Sources:** [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-64](), [VLMEvalKit/docs/zh-CN/_static/css/readthedocs.css:1-64](), [VLMEvalKit/docs/en/_static/js/custom.js:1-11](), [VLMEvalKit/docs/zh-CN/_static/js/custom.js:1-11]()

---

## Asset Management Summary

The VLMEvalKit documentation assets follow these principles:

1. **Consistency**: CSS and JavaScript files are identical across language versions
2. **Self-containment**: Each language directory contains all necessary static assets
3. **Scalability**: SVG logo format allows resolution-independent rendering
4. **Modularity**: Separate files for CSS, JavaScript, and templates
5. **Extensibility**: Custom templates extend base theme without modification

The asset structure supports the multi-language documentation system while maintaining a consistent visual identity and user experience across all versions.

**Sources:** [VLMEvalKit/assets/LOGO.svg:1-9](), [VLMEvalKit/docs/en/_static/css/readthedocs.css:1-64](), [VLMEvalKit/docs/en/_static/js/custom.js:1-11](), [VLMEvalKit/docs/en/_templates/404.html:1-19]()

---

# Page: Community and Legal

# Community and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [VLMEvalKit/docs/en/advanced_guides/Contributors.md](VLMEvalKit/docs/en/advanced_guides/Contributors.md)

</details>



This document provides information about the community structure, contributor ecosystem, and legal framework governing the LLaVA-UHD repository. It covers communication channels, contribution workflows, and licensing terms for both the LLaVA-UHD v2 system and the VLMEvalKit framework. For detailed contributor recognition, see [Contributors and Acknowledgments](#6.1). For comprehensive license terms, see [License](#6.2).

## Overview

The LLaVA-UHD repository contains two distinct systems with separate but overlapping contributor bases. The LLaVA-UHD v2 model is developed by the core LLaVA-UHD team, while VLMEvalKit has evolved into a community-driven project with 20+ active contributors. Both systems are licensed under Apache License 2.0, permitting broad commercial and academic use with minimal restrictions.

## Community Structure

### Contributor Ecosystem

The repository has a dual-contributor model reflecting its two-system architecture:

```mermaid
graph TB
    subgraph "LLaVA-UHD v2 Contributors"
        CORE_TEAM["LLaVA-UHD<br/>Core Team"]
        MODEL_DEV["Model Development"]
        TRAINING["Training Pipeline"]
        DOCS_UHDA["LLaVA Documentation"]
    end
    
    subgraph "VLMEvalKit Contributors"
        MAJOR_CONTRIB["Major Contributors<br/>3+ Contributions"]
        COMMUNITY["Community Contributors"]
        DOCS_VLM["VLMEvalKit Documentation"]
        
        subgraph "Notable Contributors"
            AMITBCP["amitbcp<br/>MUIRBench, Phi-3.5, VILA"]
            CZCZUP["czczup<br/>InternVL Series"]
            DSEIDLI["DseidLi<br/>LLaVA-OneVision, GQA"]
            MAYUBO["mayubo2333<br/>MMLongBench, SlideVQA"]
            SUNHAILONG["sun-hailong<br/>A-OKVQA, Parrot"]
            PHOENIXZ["PhoenixZ810<br/>Video-ChatGPT"]
            CUIUNBO["Cuiunbo<br/>MiniCPM-V Series"]
        end
    end
    
    subgraph "Shared Infrastructure"
        GITHUB_REPO["GitHub Repository<br/>github.com/thunlp/LLaVA-UHD"]
        ISSUES["Issue Tracking"]
        PULL_REQUESTS["Pull Requests"]
    end
    
    CORE_TEAM --> MODEL_DEV
    CORE_TEAM --> TRAINING
    CORE_TEAM --> DOCS_UHDA
    
    MAJOR_CONTRIB --> AMITBCP
    MAJOR_CONTRIB --> CZCZUP
    MAJOR_CONTRIB --> DSEIDLI
    MAJOR_CONTRIB --> MAYUBO
    MAJOR_CONTRIB --> SUNHAILONG
    MAJOR_CONTRIB --> PHOENIXZ
    MAJOR_CONTRIB --> CUIUNBO
    
    COMMUNITY --> DOCS_VLM
    
    MODEL_DEV --> GITHUB_REPO
    DOCS_UHDA --> GITHUB_REPO
    MAJOR_CONTRIB --> GITHUB_REPO
    COMMUNITY --> GITHUB_REPO
    DOCS_VLM --> GITHUB_REPO
    
    GITHUB_REPO --> ISSUES
    GITHUB_REPO --> PULL_REQUESTS
```

**VLMEvalKit Major Contributors**

Contributors with 3+ significant contributions are recognized in [VLMEvalKit/docs/en/advanced_guides/Contributors.md:3-16](). The following table summarizes their contributions:

| Contributor | GitHub Handle | Key Contributions |
|-------------|---------------|-------------------|
| Amit | `amitbcp` | MUIRBench, Phi-3.5, Idefics3, VILA, xGen-MM |
| Czczup | `czczup` | InternVL Series (V1.5, Mini-InternVL, V2) |
| DseidLi | `DseidLi` | LLaVA-OneVision, GQA, ReadTheDocs site |
| Mayubo | `mayubo2333` | MMLongBench, SlideVQA, DUDE |
| Sun Hailong | `sun-hailong` | A-OKVQA, Parrot, MMMB, MTL-MMBench |
| PhoenixZ | `PhoenixZ810` | Video-ChatGPT, Chat-UniVI, Llama-VID |
| Cuiunbo | `Cuiunbo` | OmniLMM-12B, MiniCPM-V Series |

Sources: [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]()

### Communication Channels

The repository provides multiple channels for community interaction:

```mermaid
graph LR
    subgraph "Primary Channels"
        GITHUB["GitHub Repository<br/>Issues & Pull Requests"]
        DISCORD["Discord Server<br/>Invite: evDT4GZmxN"]
    end
    
    subgraph "Publication Venues"
        ARXIV["ArXiv Papers<br/>Research Publications"]
        LEADERBOARD["OpenCompass Leaderboard<br/>Model Performance"]
    end
    
    subgraph "Documentation Access"
        READTHEDOCS["ReadTheDocs Site<br/>Hosted Documentation"]
        HUGGINGFACE["HuggingFace Hub<br/>Model Weights & Datasets"]
    end
    
    USER["User/Developer"]
    
    USER -->|"Bug Reports<br/>Feature Requests"| GITHUB
    USER -->|"Real-time Help<br/>Discussions"| DISCORD
    USER -->|"Research Updates"| ARXIV
    USER -->|"Benchmark Results"| LEADERBOARD
    USER -->|"Setup Guides"| READTHEDOCS
    USER -->|"Download Models"| HUGGINGFACE
```

**Channel Purposes:**

| Channel | Purpose | Link Format |
|---------|---------|-------------|
| GitHub Issues | Bug reports, feature requests, technical questions | Standard GitHub issue tracker |
| Discord Server | Real-time help, community discussions | Invite code: `evDT4GZmxN` |
| ArXiv | Research paper publications and updates | Research publication platform |
| OpenCompass Leaderboard | Benchmark performance tracking | Community leaderboard |
| ReadTheDocs | Comprehensive documentation access | Documentation hosting |
| HuggingFace Hub | Model weights and dataset distribution | Model repository |

Sources: README.md references from cluster diagrams

### Contribution Workflow

Contributors can participate through multiple pathways depending on their focus area:

```mermaid
flowchart TB
    START["Contributor"]
    
    subgraph "Contribution Types"
        MODEL_CONTRIB["Model Integration<br/>New VLM Support"]
        BENCHMARK_CONTRIB["Benchmark Addition<br/>New Dataset Support"]
        BUG_FIX["Bug Fixes<br/>Code Improvements"]
        DOC_CONTRIB["Documentation<br/>Improvements"]
    end
    
    subgraph "Development Process"
        FORK["Fork Repository"]
        IMPLEMENT["Implement Changes"]
        TEST["Run Tests"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Review Process"
        CODE_REVIEW["Code Review<br/>by Maintainers"]
        CI_CHECK["CI/CD Checks<br/>Automated Testing"]
        MERGE["Merge to Main"]
    end
    
    subgraph "Recognition"
        CONTRIBUTORS_MD["Added to<br/>Contributors.md"]
        MAJOR_CONTRIB["Major Contributor<br/>Recognition"]
    end
    
    START --> MODEL_CONTRIB
    START --> BENCHMARK_CONTRIB
    START --> BUG_FIX
    START --> DOC_CONTRIB
    
    MODEL_CONTRIB --> FORK
    BENCHMARK_CONTRIB --> FORK
    BUG_FIX --> FORK
    DOC_CONTRIB --> FORK
    
    FORK --> IMPLEMENT
    IMPLEMENT --> TEST
    TEST --> PR
    
    PR --> CODE_REVIEW
    PR --> CI_CHECK
    
    CODE_REVIEW --> MERGE
    CI_CHECK --> MERGE
    
    MERGE --> CONTRIBUTORS_MD
    CONTRIBUTORS_MD -->|"3+ Contributions"| MAJOR_CONTRIB
```

**Key Files for Contributors:**

- **Model Integration**: Implement `generate_inner()` in `vlmeval/vlm/` directory
- **Benchmark Integration**: Add dataset class inheriting from `ImageBaseDataset` in `vlmeval/dataset/`
- **Documentation**: Update files in `VLMEvalKit/docs/en/` or `docs/` directory
- **Recognition**: Contributors automatically added to [VLMEvalKit/docs/en/advanced_guides/Contributors.md:17-22]()

Sources: [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22](), Development Guide references

## Legal Framework

### License Structure

Both LLaVA-UHD v2 and VLMEvalKit are licensed under Apache License 2.0, providing broad permissions for use, modification, and distribution:

```mermaid
graph TB
    subgraph "Apache License 2.0 Framework"
        LICENSE_FILE["LICENSE<br/>Apache-2.0 Full Text"]
        
        subgraph "Grant of Rights"
            COPYRIGHT["Copyright License<br/>Reproduce, Modify, Distribute"]
            PATENT["Patent License<br/>Use, Sell, Transfer"]
        end
        
        subgraph "Key Permissions"
            COMMERCIAL["Commercial Use<br/>Allowed"]
            MODIFICATION["Modification<br/>Allowed"]
            DISTRIBUTION["Distribution<br/>Allowed"]
            PRIVATE_USE["Private Use<br/>Allowed"]
        end
        
        subgraph "Requirements"
            LICENSE_INCLUDE["Include License Copy"]
            STATE_CHANGES["State Modifications"]
            PRESERVE_NOTICES["Preserve Copyright Notices"]
            NOTICE_FILE["Include NOTICE if Present"]
        end
        
        subgraph "Protections"
            NO_LIABILITY["No Liability<br/>AS-IS Basis"]
            NO_WARRANTY["No Warranty<br/>Express or Implied"]
            NO_TRADEMARK["No Trademark Rights"]
        end
    end
    
    LICENSE_FILE --> COPYRIGHT
    LICENSE_FILE --> PATENT
    
    COPYRIGHT --> COMMERCIAL
    COPYRIGHT --> MODIFICATION
    COPYRIGHT --> DISTRIBUTION
    COPYRIGHT --> PRIVATE_USE
    
    COMMERCIAL --> LICENSE_INCLUDE
    MODIFICATION --> STATE_CHANGES
    DISTRIBUTION --> PRESERVE_NOTICES
    
    LICENSE_INCLUDE --> NO_LIABILITY
    STATE_CHANGES --> NO_WARRANTY
    PRESERVE_NOTICES --> NO_TRADEMARK
```

**License Location and Structure:**

- **Primary License File**: [LICENSE:1-202]()
- **License Version**: Apache License 2.0, January 2004
- **Official URL**: http://www.apache.org/licenses/

Sources: [LICENSE:1-202]()

### Usage Rights Summary

The Apache License 2.0 grants users the following rights without charge:

| Permission | Scope | Requirements |
|------------|-------|--------------|
| **Use** | Commercial and non-commercial | Include license copy [LICENSE:66-71]() |
| **Modification** | Create derivative works | State changes made [LICENSE:97-98]() |
| **Distribution** | Source or binary form | Preserve copyright notices [LICENSE:100-104]() |
| **Patent Grant** | Use covered patents | No patent litigation [LICENSE:73-87]() |
| **Sublicensing** | Grant sublicenses | Follow license terms [LICENSE:66-71]() |

**Key Restrictions:**

- **No Warranty**: Software provided "AS IS" without warranties [LICENSE:143-151]()
- **No Liability**: Contributors not liable for damages [LICENSE:153-163]()
- **No Trademark Rights**: License does not grant use of trademarks [LICENSE:138-141]()

Sources: [LICENSE:66-87](), [LICENSE:89-129](), [LICENSE:138-163]()

### Redistribution Requirements

When redistributing the work or derivative works, you must comply with the following conditions outlined in [LICENSE:89-129]():

```mermaid
flowchart TD
    REDISTRIBUTE["Redistribute Work<br/>or Derivative"]
    
    subgraph "Required Actions"
        REQ1["Include Copy of<br/>Apache License 2.0"]
        REQ2["Mark Modified Files<br/>with Change Notices"]
        REQ3["Retain Copyright Notices<br/>from Source Form"]
        REQ4["Include NOTICE File<br/>if Present"]
    end
    
    subgraph "Permitted Locations"
        LOC1["In NOTICE Text File"]
        LOC2["In Source Documentation"]
        LOC3["In Generated Display"]
    end
    
    subgraph "Optional Actions"
        OPT1["Add Own Copyright<br/>to Modifications"]
        OPT2["Provide Different License<br/>for Modifications Only"]
    end
    
    REDISTRIBUTE --> REQ1
    REDISTRIBUTE --> REQ2
    REDISTRIBUTE --> REQ3
    REDISTRIBUTE --> REQ4
    
    REQ4 --> LOC1
    REQ4 --> LOC2
    REQ4 --> LOC3
    
    REDISTRIBUTE -.may.-> OPT1
    REDISTRIBUTE -.may.-> OPT2
```

**Redistribution Checklist:**

1. ✓ Include copy of [LICENSE:1-202]()
2. ✓ Mark modified files with prominent change notices [LICENSE:97-98]()
3. ✓ Retain all copyright, patent, trademark notices from source [LICENSE:100-104]()
4. ✓ Include NOTICE file content if present [LICENSE:106-121]()
5. ✓ (Optional) Add your own copyright statements [LICENSE:123]()

Sources: [LICENSE:89-129]()

### Contribution Terms

Contributions submitted to the repository are governed by the following terms from [LICENSE:130-136]():

**Submission Agreement:**

Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion becomes subject to Apache License 2.0 terms without additional conditions. This means:

- Contributors grant the same rights they receive under the license
- No separate Contributor License Agreement (CLA) required
- Contributions automatically licensed under Apache 2.0
- Separate license agreements may override these default terms

**Contributor Definition:**

Per [LICENSE:62-64](), a "Contributor" means the Licensor and any individual or Legal Entity whose Contribution has been accepted and incorporated into the Work.

**Contribution Definition:**

Per [LICENSE:48-60](), a "Contribution" includes:
- Original version of the Work
- Modifications or additions to the Work
- Modifications to Derivative Works
- Intentionally submitted work by copyright owner or authorized entity

Sources: [LICENSE:48-64](), [LICENSE:130-136]()

### Patent License Terms

The Apache License 2.0 includes explicit patent protections defined in [LICENSE:73-87]():

```mermaid
graph TB
    PATENT_GRANT["Patent License Grant<br/>LICENSE:73-87"]
    
    subgraph "Grant Scope"
        PERPETUAL["Perpetual & Worldwide"]
        NO_CHARGE["No-Charge & Royalty-Free"]
        IRREVOCABLE["Irrevocable<br/>with exception"]
    end
    
    subgraph "Permitted Actions"
        MAKE["Make & Have Made"]
        USE["Use"]
        SELL["Offer to Sell & Sell"]
        IMPORT["Import"]
        TRANSFER["Transfer"]
    end
    
    subgraph "Applies To"
        CLAIMS["Patent Claims<br/>Necessarily Infringed"]
        CONTRIB_ALONE["By Contribution Alone"]
        CONTRIB_COMBINED["By Contribution + Work"]
    end
    
    subgraph "Termination Clause"
        LITIGATION["Patent Litigation Filed"]
        TERMINATE["Patent License<br/>Terminates"]
    end
    
    PATENT_GRANT --> PERPETUAL
    PATENT_GRANT --> NO_CHARGE
    PATENT_GRANT --> IRREVOCABLE
    
    PERPETUAL --> MAKE
    PERPETUAL --> USE
    PERPETUAL --> SELL
    PERPETUAL --> IMPORT
    PERPETUAL --> TRANSFER
    
    MAKE -.covers.-> CLAIMS
    CLAIMS --> CONTRIB_ALONE
    CLAIMS --> CONTRIB_COMBINED
    
    LITIGATION --> TERMINATE
    IRREVOCABLE -.exception.-> LITIGATION
```

**Patent License Summary:**

- **Coverage**: Only patents necessarily infringed by contributions
- **Termination**: License terminates if you file patent litigation claiming infringement
- **Scope**: Applies to making, using, selling, importing, and transferring the Work

Sources: [LICENSE:73-87]()

### Disclaimer and Liability

The license includes important disclaimers regarding warranties and liability:

**Warranty Disclaimer** ([LICENSE:143-151]()):
- Work provided "AS IS" without warranties
- No warranties of title, non-infringement, merchantability, or fitness
- User assumes all risks for appropriateness of use
- User responsible for determining if redistribution is appropriate

**Liability Limitation** ([LICENSE:153-163]()):
- No contributor liable for damages (direct, indirect, special, incidental, consequential)
- Includes damages from loss of goodwill, work stoppage, computer failure, commercial losses
- Applies under any legal theory (tort, contract, etc.)
- Exception: deliberate and grossly negligent acts under applicable law

**Acceptance of Additional Liability** ([LICENSE:165-174]()):
- Redistributors may offer support, warranty, or indemnity for a fee
- Such obligations are redistributor's sole responsibility
- Redistributor must indemnify and hold harmless all contributors

Sources: [LICENSE:143-174]()

## Integration with Documentation

The legal and community information is integrated throughout the documentation system:

| Document Location | Content Type | Purpose |
|-------------------|--------------|---------|
| [LICENSE:1-202]() | Legal text | Full Apache 2.0 license terms |
| [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]() | Contributor list | Recognition of VLMEvalKit contributors |
| README.md | Community links | Discord, GitHub, ArXiv references |
| Documentation pages | Attribution | License and contributor acknowledgments |

For documentation system details, see [Documentation System](#5). For specific contributor recognition, see [Contributors and Acknowledgments](#6.1). For detailed license analysis, see [License](#6.2).

Sources: [LICENSE:1-202](), [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]()

---

# Page: Contributors and Acknowledgments

# Contributors and Acknowledgments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Contributors.md](VLMEvalKit/docs/en/advanced_guides/Contributors.md)

</details>



## Purpose and Scope

This page recognizes the contributors to both major systems in this repository: **LLaVA-UHD v2** (the novel multimodal large language model) and **VLMEvalKit** (the general-purpose evaluation framework). It documents the contributor ecosystem, specific contributions, and community acknowledgments that have enabled the development and maintenance of these systems.

For information about the licensing terms governing these contributions, see [License](#6.2).

---

## Contributor Ecosystem Overview

The LLaVA-UHD repository benefits from contributions across multiple dimensions: core model development, evaluation framework maintenance, benchmark integration, model support, and documentation infrastructure.

### Contributor Categories

```mermaid
graph TB
    subgraph "LLaVA-UHD v2 Contributors"
        CORE_LLAVA["Core LLaVA-UHD Team"]
        VDIM_DEV["VDIM Architecture<br/>Developers"]
        HIWIN_DEV["Hierarchical Window<br/>Transformer Developers"]
        TRAINING_DEV["Training Pipeline<br/>Developers"]
    end
    
    subgraph "VLMEvalKit Contributors"
        MAJOR_CONTRIB["Major Contributors<br/>(3+ contributions)"]
        FULL_CONTRIB["Full Contributor List<br/>(20+ developers)"]
        BENCH_CONTRIB["Benchmark<br/>Contributors"]
        MODEL_CONTRIB["Model Support<br/>Contributors"]
        DOCS_CONTRIB["Documentation<br/>Contributors"]
    end
    
    subgraph "Community Roles"
        MAINTAINERS["Repository<br/>Maintainers"]
        REVIEWERS["Code<br/>Reviewers"]
        TESTERS["Benchmark<br/>Testers"]
    end
    
    CORE_LLAVA --> VDIM_DEV
    CORE_LLAVA --> HIWIN_DEV
    CORE_LLAVA --> TRAINING_DEV
    
    MAJOR_CONTRIB --> BENCH_CONTRIB
    MAJOR_CONTRIB --> MODEL_CONTRIB
    MAJOR_CONTRIB --> DOCS_CONTRIB
    
    MAJOR_CONTRIB --> FULL_CONTRIB
    
    CORE_LLAVA --> MAINTAINERS
    MAJOR_CONTRIB --> MAINTAINERS
    
    MAINTAINERS --> REVIEWERS
    REVIEWERS --> TESTERS
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]()

---

## VLMEvalKit Contributors

VLMEvalKit is a community-driven project with over 20 contributors who have collectively added support for 80+ models and 60+ benchmarks. The project maintains formal recognition for contributors with significant impact.

### Major Contributors (3+ Contributions)

The following table lists contributors who have made three or more significant contributions to VLMEvalKit as of September 2024:

| Contributor | GitHub Handle | Key Contributions |
|-------------|---------------|-------------------|
| **Amit Bhandari** | [amitbcp](https://github.com/amitbcp) | MUIRBench support, Phi-3.5 integration, Idefics3, VILA, xGen-MM |
| **Zhe Chen** | [czczup](https://github.com/czczup) | InternVL Series (V1.5, Mini-InternVL, V2, etc.) |
| **Seid Li** | [DseidLi](https://github.com/DseidLi) | LLaVA-OneVision, GQA benchmark, ReadTheDocs site development |
| **Mayubo** | [mayubo2333](https://github.com/mayubo2333) | MMLongBench, SlideVQA, DUDE benchmark |
| **Hailong Sun** | [sun-hailong](https://github.com/sun-hailong) | A-OKVQA, Parrot, MMMB, MTL-MMBench |
| **PhoenixZ** | [PhoenixZ810](https://github.com/PhoenixZ810) | Video-ChatGPT, Chat-UniVI, Llama-VID |
| **Cuiunbo** | [Cuiunbo](https://github.com/Cuiunbo) | OmniLMM-12B, MiniCPM-V Series (V1, V2, V2.5) |

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:3-16]()

### Contribution Type Mapping to Code Areas

The following diagram maps contributor activities to specific code modules in VLMEvalKit:

```mermaid
graph TB
    subgraph "Contribution Types"
        MODEL_SUP["Model Support<br/>Contributions"]
        BENCH_SUP["Benchmark Support<br/>Contributions"]
        INFRA_SUP["Infrastructure<br/>Contributions"]
    end
    
    subgraph "Code Modules"
        VLM_DIR["vlmeval/vlm/<br/>Model implementations"]
        DATASET_DIR["vlmeval/dataset/<br/>Benchmark datasets"]
        CONFIG_PY["vlmeval/config.py<br/>Model registry"]
        UTILS_DIR["vlmeval/utils/<br/>Evaluation utilities"]
        DOCS_DIR["docs/<br/>Documentation system"]
    end
    
    subgraph "Specific Examples"
        INTERNVL["InternVL integration<br/>by czczup"]
        MUIRBENCH["MUIRBench support<br/>by amitbcp"]
        READTHEDOCS["ReadTheDocs site<br/>by DseidLi"]
        MMLONGBENCH["MMLongBench<br/>by mayubo2333"]
    end
    
    MODEL_SUP --> VLM_DIR
    MODEL_SUP --> CONFIG_PY
    
    BENCH_SUP --> DATASET_DIR
    BENCH_SUP --> UTILS_DIR
    
    INFRA_SUP --> DOCS_DIR
    INFRA_SUP --> CONFIG_PY
    
    INTERNVL --> VLM_DIR
    MUIRBENCH --> DATASET_DIR
    READTHEDOCS --> DOCS_DIR
    MMLONGBENCH --> DATASET_DIR
```

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:9-16]()

---

## LLaVA-UHD v2 Core Team

The LLaVA-UHD v2 system represents original research contributions in high-resolution multimodal understanding. The core team developed the novel Visual Detail Injection Module (VDIM) and Hierarchical Window Transformer architectures.

### Core Architecture Contributions

```mermaid
graph LR
    subgraph "Architecture Components"
        VDIM["Visual Detail Injection<br/>Module (VDIM)"]
        HIWIN["Hierarchical Window<br/>Transformer"]
        CLIP_EXT["CLIP-ViT-L/14-336<br/>Extension"]
    end
    
    subgraph "Implementation Files"
        MODEL_DIR["llava/model/<br/>Architecture code"]
        TRAIN_SCRIPTS["scripts/<br/>Training pipelines"]
        VDIM_PRETRAIN["scripts/v2-train/vdim-pretrain.sh"]
        MODEL_TRAIN["scripts/v2-train/model-train.sh"]
    end
    
    subgraph "Research Outputs"
        ARXIV_PAPER["ArXiv Publication"]
        CHECKPOINTS["Pre-trained Models<br/>on HuggingFace"]
        BENCHMARKS["Performance Improvements<br/>+3.7% avg, +9.3% DocVQA"]
    end
    
    VDIM --> MODEL_DIR
    HIWIN --> MODEL_DIR
    CLIP_EXT --> MODEL_DIR
    
    MODEL_DIR --> TRAIN_SCRIPTS
    TRAIN_SCRIPTS --> VDIM_PRETRAIN
    TRAIN_SCRIPTS --> MODEL_TRAIN
    
    MODEL_DIR --> ARXIV_PAPER
    TRAIN_SCRIPTS --> CHECKPOINTS
    CHECKPOINTS --> BENCHMARKS
```

The LLaVA-UHD v2 architecture is documented in research publications and implemented across multiple modules in the `llava/model/` directory, with training orchestration in the `scripts/v2-train/` path.

**Sources:** Repository structure analysis based on README context

---

## Contribution Areas by Code Module

The following table provides a detailed mapping of contribution types to specific code entities within the repository:

| Contribution Area | Code Module/Entity | Example Contributors |
|-------------------|-------------------|---------------------|
| **Model Integration** | `vlmeval/vlm/*.py`, `supported_VLM` dict in `vlmeval/config.py` | czczup (InternVL), Cuiunbo (MiniCPM-V), amitbcp (Phi-3.5, VILA) |
| **Benchmark Development** | `vlmeval/dataset/*.py`, `ImageBaseDataset` class | mayubo2333 (MMLongBench, SlideVQA), sun-hailong (A-OKVQA, MMMB) |
| **Video Model Support** | `vlmeval/vlm/video/*.py` | PhoenixZ810 (Video-ChatGPT, Chat-UniVI, Llama-VID) |
| **Documentation Infrastructure** | `docs/`, `readthedocs.yml` | DseidLi (ReadTheDocs site, LLaVA-OneVision docs) |
| **Core Architecture** | `llava/model/`, VDIM and Hiwin modules | LLaVA-UHD Core Team |
| **Training Pipeline** | `scripts/v2-train/*.sh` | LLaVA-UHD Core Team |

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:9-16]()

---

## Multi-Language Documentation Contributors

The repository maintains documentation in three languages (English, Chinese, Japanese), requiring translation and localization efforts:

```mermaid
graph TB
    subgraph "Documentation Languages"
        EN_DOCS["docs/en/<br/>English Documentation"]
        ZH_DOCS["docs/zh-CN/<br/>Chinese Documentation"]
        JA_DOCS["docs/ja/<br/>Japanese Documentation"]
    end
    
    subgraph "Documentation Types"
        QUICKSTART["Quickstart Guides"]
        ADVANCED["Advanced Guides"]
        API_DOCS["API Reference"]
        CONTRIB_GUIDE["Contributors.md"]
    end
    
    subgraph "Build System"
        SPHINX["Sphinx Build<br/>System"]
        READTHEDOCS["ReadTheDocs<br/>Integration"]
    end
    
    EN_DOCS --> QUICKSTART
    EN_DOCS --> ADVANCED
    EN_DOCS --> API_DOCS
    ADVANCED --> CONTRIB_GUIDE
    
    ZH_DOCS --> QUICKSTART
    ZH_DOCS --> ADVANCED
    
    JA_DOCS --> QUICKSTART
    JA_DOCS --> ADVANCED
    
    EN_DOCS --> SPHINX
    ZH_DOCS --> SPHINX
    JA_DOCS --> SPHINX
    
    SPHINX --> READTHEDOCS
```

The multi-language documentation system was developed with significant contributions from DseidLi, who established the ReadTheDocs integration for VLMEvalKit.

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:11]()

---

## Community Acknowledgments

### Community Infrastructure

The repository benefits from several community infrastructure services and platforms:

| Platform | Purpose | Contribution |
|----------|---------|--------------|
| **GitHub** | Code hosting, issue tracking, pull requests | Primary development platform |
| **Discord** | Community discussion (invite code: evDT4GZmxN) | Real-time support and collaboration |
| **HuggingFace** | Pre-trained model hosting | Model distribution and checkpoint management |
| **OpenCompass** | Leaderboard hosting | Performance tracking and comparison |
| **ReadTheDocs** | Documentation hosting | Automated documentation builds |
| **ArXiv** | Research publication | Academic dissemination |

### Third-Party Acknowledgments

VLMEvalKit integrates with and evaluates models from numerous organizations and research teams. The framework's extensible design (`generate_inner()` interface, model registry pattern) enables this broad model support without requiring custom integration for each model family.

LLaVA-UHD v2 builds upon foundational models including:
- **CLIP-ViT-L/14-336** as the base visual encoder
- **Vicuna** and **Qwen2** as language model backbones
- Pre-training datasets: **MS-COCO**, **LAION-CC-SBU**

**Sources:** Repository README context, [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]()

---

## Contribution Guidelines

### For VLMEvalKit Contributors

Contributors to VLMEvalKit typically follow these contribution patterns:

1. **Model Integration**: Implement the `generate_inner()` method in a new file under `vlmeval/vlm/`, then register in `supported_VLM` dict in `vlmeval/config.py`
2. **Benchmark Addition**: Create a dataset class inheriting from `ImageBaseDataset` in `vlmeval/dataset/`, implement `build_prompt()` and `evaluate()` methods
3. **Documentation**: Add guides to `docs/en/` with corresponding translations in `docs/zh-CN/` and `docs/ja/`

### Recognition Criteria

Contributors qualify for major contributor recognition (listed in [Contributors.md:3-16]()) by achieving:
- **3+ significant contributions** such as:
  - Adding support for new model families
  - Implementing new benchmark datasets
  - Developing infrastructure features (e.g., ReadTheDocs integration)
  - Contributing to video model evaluation capabilities

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:3-16]()

---

## Future Contributor Documentation

The VLMEvalKit contributors file indicates that a complete contributor list is planned:

> "## Full Contributor List
> 
> In this section, we list all the contributors as well as their corresponding contributions to the development of VLMEvalKit.
> 
> TBD."

This section (at [Contributors.md:17-22]()) will be populated to provide comprehensive recognition for all contributors beyond the major contributor threshold.

**Sources:** [VLMEvalKit/docs/en/advanced_guides/Contributors.md:17-22]()

---

## Summary

The LLaVA-UHD repository represents a collaborative effort spanning:

- **LLaVA-UHD v2 Core Team**: Original research and architecture development for high-resolution multimodal understanding
- **7+ Major VLMEvalKit Contributors**: Significant ongoing contributions (3+ features each) to model support, benchmarks, and infrastructure
- **20+ Total VLMEvalKit Contributors**: Broader community participation in framework development
- **Multi-language Documentation Team**: Translation and localization across English, Chinese, and Japanese
- **Community Infrastructure Providers**: GitHub, Discord, HuggingFace, ReadTheDocs, OpenCompass

This dual-system repository exemplifies open research collaboration, combining novel model development with comprehensive evaluation infrastructure that benefits the broader VLM research community.

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [VLMEvalKit/LICENSE](VLMEvalKit/LICENSE)

</details>



## Purpose and Scope

This page documents the licensing terms for the LLaVA-UHD repository, which includes both the LLaVA-UHD v2 model implementation and the VLMEvalKit evaluation framework. The repository uses the Apache License 2.0 for both systems, with separate license files defining the copyright holders. This page explains the license structure, key terms, usage rights, and responsibilities for users and contributors.

For information about the contributors who hold copyright, see [Contributors and Acknowledgments](#6.1).

Sources: [LICENSE:1-202](), [VLMEvalKit/LICENSE:1-204]()

## License Structure Overview

The repository contains two separate Apache License 2.0 files that apply to different components of the system:

```mermaid
graph TB
    subgraph "Repository Root"
        ROOT_LICENSE["LICENSE<br/>(Apache 2.0)"]
        LLAVA_CODE["LLaVA-UHD v2<br/>Implementation"]
        TRAIN_SCRIPTS["Training Scripts"]
        EVAL_SCRIPTS["Evaluation Scripts"]
        DOCS["Documentation"]
    end
    
    subgraph "VLMEvalKit Directory"
        VLMEVAL_LICENSE["VLMEvalKit/LICENSE<br/>(Apache 2.0)<br/>Copyright 2023 VLMEvalKit Authors"]
        VLMEVAL_CODE["VLMEvalKit Framework"]
        VLMEVAL_UTILS["vlmeval/ Package"]
        VLMEVAL_SCRIPTS["VLMEvalKit Scripts"]
    end
    
    ROOT_LICENSE -->|"Applies to"| LLAVA_CODE
    ROOT_LICENSE -->|"Applies to"| TRAIN_SCRIPTS
    ROOT_LICENSE -->|"Applies to"| EVAL_SCRIPTS
    ROOT_LICENSE -->|"Applies to"| DOCS
    
    VLMEVAL_LICENSE -->|"Applies to"| VLMEVAL_CODE
    VLMEVAL_LICENSE -->|"Applies to"| VLMEVAL_UTILS
    VLMEVAL_LICENSE -->|"Applies to"| VLMEVAL_SCRIPTS
```

**License File Locations:**

| License File | Path | Copyright Holder | Scope |
|--------------|------|------------------|-------|
| Main License | [LICENSE:1-202]() | Not explicitly stated | LLaVA-UHD v2 implementation, training/evaluation scripts, documentation |
| VLMEvalKit License | [VLMEvalKit/LICENSE:1-204]() | VLMEvalKit Authors (2023) | VLMEvalKit framework and all components in VLMEvalKit/ directory |

Sources: [LICENSE:1-202](), [VLMEvalKit/LICENSE:1-204]()

## Apache License 2.0 Overview

Both license files implement the Apache License, Version 2.0 (January 2004), which is a permissive open-source license that allows:

- **Commercial use**: Use the software in commercial applications
- **Modification**: Create derivative works
- **Distribution**: Redistribute copies in source or binary form
- **Patent use**: Explicit grant of patent rights from contributors
- **Private use**: Use and modify the software privately

The license imposes minimal restrictions while providing legal protections for both users and contributors.

Sources: [LICENSE:1-5](), [VLMEvalKit/LICENSE:1-5]()

## Key Definitions

The Apache License 2.0 defines several important terms that govern its interpretation:

| Term | Definition | Reference |
|------|------------|-----------|
| **License** | Terms and conditions defined in Sections 1-9 | [LICENSE:9-10]() |
| **Licensor** | Copyright owner or authorized entity granting the License | [LICENSE:12-13]() |
| **You** / **Your** | Individual or Legal Entity exercising License permissions | [LICENSE:23-24]() |
| **Source** | Preferred form for making modifications (source code, documentation, configuration files) | [LICENSE:26-28]() |
| **Object** | Form resulting from mechanical transformation (compiled code, generated documentation) | [LICENSE:30-33]() |
| **Work** | Work of authorship made available under the License | [LICENSE:35-38]() |
| **Derivative Works** | Work based on or derived from the original Work | [LICENSE:40-46]() |
| **Contribution** | Work of authorship intentionally submitted for inclusion in the Work | [LICENSE:48-60]() |
| **Contributor** | Licensor and any entity whose Contribution has been incorporated | [LICENSE:62-64]() |

Sources: [LICENSE:7-64](), [VLMEvalKit/LICENSE:9-66]()

## Granted Rights and Permissions

### Copyright License Grant

Each Contributor grants users a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** copyright license to:

```mermaid
graph LR
    USER["User/Licensee"]
    
    subgraph "Permitted Actions"
        REPRODUCE["Reproduce<br/>the Work"]
        PREPARE["Prepare<br/>Derivative Works"]
        DISPLAY["Publicly<br/>Display"]
        PERFORM["Publicly<br/>Perform"]
        SUBLICENSE["Sublicense"]
        DISTRIBUTE["Distribute"]
    end
    
    USER --> REPRODUCE
    USER --> PREPARE
    USER --> DISPLAY
    USER --> PERFORM
    USER --> SUBLICENSE
    USER --> DISTRIBUTE
    
    REPRODUCE -.->|"Both"| SOURCE_FORM["Source Form"]
    REPRODUCE -.->|"Both"| OBJECT_FORM["Object Form"]
    PREPARE -.->|"Both"| SOURCE_FORM
    PREPARE -.->|"Both"| OBJECT_FORM
    DISTRIBUTE -.->|"Both"| SOURCE_FORM
    DISTRIBUTE -.->|"Both"| OBJECT_FORM
```

Sources: [LICENSE:66-71](), [VLMEvalKit/LICENSE:68-73]()

### Patent License Grant

Each Contributor grants users a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** patent license to:

- Make, have made, use, offer to sell, sell, import, and otherwise transfer the Work
- Applies only to patent claims licensable by the Contributor that are necessarily infringed by their Contribution(s)

**Patent Termination Clause**: Patent licenses terminate if you institute patent litigation alleging the Work constitutes patent infringement.

Sources: [LICENSE:73-87](), [VLMEvalKit/LICENSE:75-89]()

## Redistribution Requirements

When redistributing the Work or Derivative Works, you must comply with the following conditions:

### Mandatory Requirements Table

| Requirement | Description | Reference |
|-------------|-------------|-----------|
| **Include License** | Provide recipients with a copy of the Apache License 2.0 | [LICENSE:94-95]() |
| **Mark Modifications** | Modified files must carry prominent notices stating they were changed | [LICENSE:97-98]() |
| **Retain Notices** | Preserve all copyright, patent, trademark, and attribution notices from Source form | [LICENSE:100-104]() |
| **Include NOTICE** | If a NOTICE file exists, include attribution notices in distributions | [LICENSE:106-121]() |

### Redistribution Compliance Flowchart

```mermaid
flowchart TD
    START["Redistributing Work<br/>or Derivative Work?"]
    
    START -->|"Yes"| CHECK_SOURCE["Is it in<br/>Source Form?"]
    START -->|"No"| END["No obligations"]
    
    CHECK_SOURCE -->|"Yes"| RETAIN["Retain all copyright,<br/>patent, trademark notices<br/>[LICENSE:100-104]"]
    CHECK_SOURCE -->|"No"| INCLUDE_LICENSE
    
    RETAIN --> MODIFIED["Did you<br/>modify files?"]
    
    MODIFIED -->|"Yes"| MARK["Add prominent notices<br/>stating changes<br/>[LICENSE:97-98]"]
    MODIFIED -->|"No"| CHECK_NOTICE
    
    MARK --> CHECK_NOTICE
    
    CHECK_NOTICE["Does Work include<br/>NOTICE file?"]
    CHECK_NOTICE -->|"Yes"| INCLUDE_NOTICE["Include readable copy<br/>of attribution notices<br/>[LICENSE:106-121]"]
    CHECK_NOTICE -->|"No"| INCLUDE_LICENSE
    
    INCLUDE_NOTICE --> INCLUDE_LICENSE["Provide copy of<br/>Apache License 2.0<br/>[LICENSE:94-95]"]
    
    INCLUDE_LICENSE --> OPTIONAL["Optional: Add your own<br/>copyright/attribution<br/>[LICENSE:123-128]"]
    
    OPTIONAL --> COMPLIANT["Redistribution<br/>Compliant"]
```

Sources: [LICENSE:89-128](), [VLMEvalKit/LICENSE:91-130]()

### Additional License Terms for Modifications

You may add your own copyright statement to modifications and provide different license terms for your modifications, **provided** your use of the original Work complies with the Apache License 2.0.

Sources: [LICENSE:123-128](), [VLMEvalKit/LICENSE:125-130]()

## Contribution Submission

Unless explicitly stated otherwise, any Contribution intentionally submitted for inclusion in the Work is under the Apache License 2.0 terms, **without any additional terms or conditions**.

This provision does not supersede separate license agreements you may have with the Licensor regarding Contributions.

Sources: [LICENSE:130-136](), [VLMEvalKit/LICENSE:132-138]()

## Trademark Restrictions

The License **does not grant permission** to use:

- Trade names
- Trademarks
- Service marks
- Product names of the Licensor

Exception: Reasonable and customary use for describing the origin of the Work and reproducing NOTICE file content.

Sources: [LICENSE:138-141](), [VLMEvalKit/LICENSE:140-143]()

## Disclaimers and Limitations

### Warranty Disclaimer

```mermaid
graph TB
    LICENSOR["Licensor/Contributors"]
    
    subgraph "AS IS BASIS - No Warranties"
        NO_WARRANTIES["No warranties or conditions<br/>of any kind"]
        NO_TITLE["No warranty of TITLE"]
        NO_NON_INFRINGEMENT["No warranty of<br/>NON-INFRINGEMENT"]
        NO_MERCHANTABILITY["No warranty of<br/>MERCHANTABILITY"]
        NO_FITNESS["No warranty of FITNESS<br/>FOR A PARTICULAR PURPOSE"]
    end
    
    USER_RESPONSIBILITY["User solely responsible for:<br/>- Appropriateness of use<br/>- Assuming all risks<br/>[LICENSE:149-151]"]
    
    LICENSOR -.->|"Provides"| NO_WARRANTIES
    NO_WARRANTIES --> NO_TITLE
    NO_WARRANTIES --> NO_NON_INFRINGEMENT
    NO_WARRANTIES --> NO_MERCHANTABILITY
    NO_WARRANTIES --> NO_FITNESS
    
    NO_WARRANTIES --> USER_RESPONSIBILITY
```

**Key Points:**
- The Work is provided "AS IS" without express or implied warranties
- You are solely responsible for determining appropriateness of use
- You assume all risks associated with exercising permissions

Sources: [LICENSE:143-151](), [VLMEvalKit/LICENSE:145-153]()

### Liability Limitation

Contributors are **not liable** for any damages, including:

| Damage Type | Included Examples |
|-------------|-------------------|
| **Direct damages** | Direct financial losses |
| **Indirect damages** | Consequential business impacts |
| **Special damages** | Unique circumstantial losses |
| **Incidental damages** | Losses arising from use or inability to use |
| **Consequential damages** | Loss of goodwill, work stoppage, computer failure, commercial damages |

**Exceptions**: Deliberate and grossly negligent acts, or as required by applicable law.

Sources: [LICENSE:153-163](), [VLMEvalKit/LICENSE:155-165]()

## Practical Usage Guide

### Code Entity License Mapping

```mermaid
graph TB
    subgraph "Root Level - LICENSE applies"
        LLAVA_MODEL["llava/ directory<br/>Model implementation"]
        SCRIPTS_FOLDER["scripts/ directory<br/>Training scripts"]
        EVAL_FOLDER["eval/ directory<br/>Evaluation scripts"]
        HIWIN["hiwin/ directory<br/>Hierarchical Window modules"]
        VDIM["vdim/ directory<br/>Visual Detail Injection"]
        DOCS_FOLDER["docs/ directory<br/>Documentation"]
        CONFIG_FILES["*.py, *.sh, *.yaml<br/>Root-level configs"]
    end
    
    subgraph "VLMEvalKit/ - VLMEvalKit/LICENSE applies"
        VLMEVAL_PKG["vlmeval/ package<br/>Framework code"]
        VLMEVAL_RUN["run.py<br/>Evaluation runner"]
        VLMEVAL_CONFIG["config.py<br/>Model registry"]
        VLMEVAL_DATASET["dataset/ module<br/>Benchmark loaders"]
        VLMEVAL_SMPUTILS["smp/ module<br/>Utility functions"]
        VLMEVAL_API["api/ module<br/>API model wrappers"]
    end
    
    ROOT_LICENSE["LICENSE<br/>Apache 2.0"]
    VLMEVAL_LICENSE["VLMEvalKit/LICENSE<br/>Apache 2.0<br/>Copyright 2023<br/>VLMEvalKit Authors"]
    
    ROOT_LICENSE -.->|"Governs"| LLAVA_MODEL
    ROOT_LICENSE -.->|"Governs"| SCRIPTS_FOLDER
    ROOT_LICENSE -.->|"Governs"| EVAL_FOLDER
    ROOT_LICENSE -.->|"Governs"| HIWIN
    ROOT_LICENSE -.->|"Governs"| VDIM
    ROOT_LICENSE -.->|"Governs"| DOCS_FOLDER
    ROOT_LICENSE -.->|"Governs"| CONFIG_FILES
    
    VLMEVAL_LICENSE -.->|"Governs"| VLMEVAL_PKG
    VLMEVAL_LICENSE -.->|"Governs"| VLMEVAL_RUN
    VLMEVAL_LICENSE -.->|"Governs"| VLMEVAL_CONFIG
    VLMEVAL_LICENSE -.->|"Governs"| VLMEVAL_DATASET
    VLMEVAL_LICENSE -.->|"Governs"| VLMEVAL_SMPUTILS
    VLMEVAL_LICENSE -.->|"Governs"| VLMEVAL_API
```

Sources: [LICENSE:1-202](), [VLMEvalKit/LICENSE:1-204]()

### Common Use Cases and Requirements

| Use Case | Permitted? | Required Actions |
|----------|-----------|------------------|
| **Use in research** | ✅ Yes | None (keep license file) |
| **Use in commercial product** | ✅ Yes | Include license, preserve notices |
| **Modify for internal use** | ✅ Yes | None (if not redistributing) |
| **Distribute modified version** | ✅ Yes | Include license, mark modifications, preserve notices |
| **Create proprietary derivative** | ✅ Yes | Include Apache license for original portions, mark what you changed |
| **Sublicense to third parties** | ✅ Yes | Third parties receive same Apache 2.0 rights |
| **Patent litigation against Work** | ⚠️ Terminates patent grant | Patent license terminates upon filing |
| **Use trademark/product name** | ❌ No | Not permitted without additional authorization |

Sources: [LICENSE:66-141](), [VLMEvalKit/LICENSE:68-143]()

### Redistribution Checklist

When redistributing any part of this repository:

**For Source Code Distribution:**
- [ ] Include [LICENSE]() file (root) or [VLMEvalKit/LICENSE]() (for VLMEvalKit code)
- [ ] Retain all copyright, patent, trademark notices from source files
- [ ] Add prominent notices to any files you modified
- [ ] Include NOTICE file if present in original distribution
- [ ] Optionally add your own copyright notice to your modifications

**For Binary/Object Distribution:**
- [ ] Include [LICENSE]() file (root) or [VLMEvalKit/LICENSE]() (for VLMEvalKit binaries)
- [ ] Include NOTICE file content if present
- [ ] Optionally provide source code or written offer for source code

**For Both:**
- [ ] Do not use "LLaVA-UHD" or "VLMEvalKit" trademarks without permission
- [ ] Ensure modifications to Apache-licensed portions remain under Apache 2.0

Sources: [LICENSE:89-141](), [VLMEvalKit/LICENSE:91-143]()

## Accepting Additional Liability

While redistributing, you may **optionally** offer support, warranty, indemnity, or other liability obligations for a fee. However:

- You act on your own behalf and sole responsibility
- Not on behalf of any other Contributor
- You must indemnify, defend, and hold Contributors harmless for liabilities arising from your additional warranties

Sources: [LICENSE:165-174](), [VLMEvalKit/LICENSE:167-176]()

## Copyright Statements

### Main Repository

The main [LICENSE]() file does not include an explicit copyright statement. Users should refer to the Contributors page (see [Contributors and Acknowledgments](#6.1)) to identify copyright holders.

### VLMEvalKit

The [VLMEvalKit/LICENSE:1]() file explicitly states:

```
Copyright 2023 VLMEvalKit Authors. All rights reserved.
```

This copyright applies to all code within the `VLMEvalKit/` directory, including:
- `vlmeval/` package and all submodules
- `run.py` and evaluation scripts
- VLMEvalKit-specific documentation
- VLMEvalKit configuration files

Sources: [VLMEvalKit/LICENSE:1](), [VLMEvalKit/LICENSE:191]()

## Summary

The LLaVA-UHD repository uses the Apache License 2.0 for all components, with separate license files for the main LLaVA-UHD v2 implementation and the VLMEvalKit framework. This permissive license allows commercial use, modification, and redistribution with minimal restrictions. Users must include the license text, preserve attribution notices, and mark any modifications when redistributing. The license provides no warranties and limits contributor liability, placing responsibility for appropriate use on the user.

For questions about specific usage scenarios not covered here, consult the full license text at [LICENSE]() or [VLMEvalKit/LICENSE](), or contact the copyright holders identified in [Contributors and Acknowledgments](#6.1).

Sources: [LICENSE:1-202](), [VLMEvalKit/LICENSE:1-204]()