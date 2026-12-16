<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · page 1 Overview · fetched 2026-11-22 -->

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

