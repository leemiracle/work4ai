# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [HISTORY.md](HISTORY.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/CLIP.png](docs/CLIP.png)
- [docs/Interacting_with_open_clip.ipynb](docs/Interacting_with_open_clip.ipynb)
- [docs/clip_conceptual_captions.md](docs/clip_conceptual_captions.md)
- [docs/clip_loss.png](docs/clip_loss.png)
- [docs/clip_recall.png](docs/clip_recall.png)
- [docs/clip_val_loss.png](docs/clip_val_loss.png)
- [docs/clip_zeroshot.png](docs/clip_zeroshot.png)
- [docs/effective_robustness.png](docs/effective_robustness.png)
- [docs/scaling.png](docs/scaling.png)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)
- [src/open_clip/version.py](src/open_clip/version.py)

</details>



OpenCLIP is an open-source implementation of OpenAI's [CLIP](https://arxiv.org/abs/2103.00020) (Contrastive Language-Image Pre-training) model, enabling the learning of visual representations from natural language supervision. The repository extends the original CLIP framework with support for diverse architectures (ViT, ResNet, ConvNeXt), advanced training objectives (SigLIP, CoCa), and large-scale pre-trained weights from datasets like LAION-2B and DataComp-1B [README.md:1-64]().

This page provides a high-level overview of the OpenCLIP system architecture and core components. For details on getting started, see [Installation & Requirements](#1.1).

## System Architecture

OpenCLIP is organized around a modular factory pattern that decouples model definition, weight loading, and data preprocessing.

```mermaid
graph TD
    subgraph "User Interfaces"
        User([User]) --> |Calls| Factory["factory.py: create_model_and_transforms"]
    end
    
    subgraph "Core Logic"
        Factory --> ModelReg["model_configs/ (JSON)"]
        Factory --> WeightReg["pretrained.py: _pcfg / _slpcfg"]
        Factory --> ModelClasses["model.py: CLIP / CustomTextCLIP"]
        Factory --> CoCaClass["coca_model.py: CoCa"]
    end
    
    subgraph "Encoder Space"
        ModelClasses --> Vision["transformer.py: VisionTransformer"]
        ModelClasses --> Text["transformer.py: TextTransformer"]
        ModelClasses --> HF["hf_model.py: HFTextEncoder"]
        CoCaClass --> Decoder["coca_model.py: MultimodalTransformer"]
    end
    
    subgraph "Weights & Hub"
        WeightReg --> HFHub["HuggingFace Hub (open_clip tag)"]
        WeightReg --> S3["S3 / GitHub Releases"]
    end
```
Sources: [src/open_clip/factory.py:31-31](), [src/open_clip/pretrained.py:40-115](), [src/open_clip/model.py:8-9](), [src/open_clip/coca_model.py:1-20]()

## Key Features

- **Advanced Training Abstractions**: The latest development branch introduces the `TrainingTask` abstraction (`CLIPTask`, `SigLIPTask`, `CoCaTask`) to modularize training logic [README.md:23-23]().
- **State-of-the-Art Pre-trained Models**: Supports high-performance models like `ViT-gopt-16-SigLIP2-384` (85.0% ImageNet zero-shot) and `PE-Core-bigG-14-448` (85.4%) [README.md:63-64]().
- **Hugging Face Integration**: Native support for loading and pushing models to the Hugging Face Hub, including safe serialization with `safetensors` [src/open_clip/push_to_hf_hub.py:85-137]().
- **Distributed Training**: Support for `FSDP2` (Fully Sharded Data Parallel) and `DDP` for scaling to massive datasets [README.md:16-18]().
- **Flexible Tokenization**: Includes a native `SimpleTokenizer` as well as wrappers for `HFTokenizer` and `SigLipTokenizer` [src/open_clip/tokenizer.py:133-171](), [src/open_clip/push_to_hf_hub.py:32-32]().

## Model Creation and Initialization

The primary entry point for inference is `create_model_and_transforms`. This function orchestrates model instantiation based on configuration files and downloads pre-trained weights via `huggingface_hub` or direct URLs.

```mermaid
flowchart TD
    Start([Start]) --> Create["factory.py: create_model_and_transforms"]
    Create --> GetCfg["factory.py: get_model_config"]
    GetCfg --> JSON["model_configs/*.json"]
    
    Create --> LoadW["pretrained.py: download_pretrained"]
    LoadW --> HF["hf_hub_download"]
    
    Create --> Inst["model.py: CLIP / CustomTextCLIP"]
    Inst --> Map["convert.py: load_big_vision_weights (Optional)"]
    
    Inst --> Final["Return (model, preprocess_train, preprocess_eval)"]
```
Sources: [src/open_clip/factory.py:31-31](), [src/open_clip/pretrained.py:31-37](), [src/open_clip/convert.py:13-18]()

## Usage Example

The following demonstrates the standard workflow: loading a model, tokenizing text, and performing a forward pass.

```python
import torch
from PIL import Image
import open_clip

# Initialize model and preprocessing
model, _, preprocess = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
tokenizer = open_clip.get_tokenizer('ViT-B-32')

# Prepare inputs
image = preprocess(Image.open("image.jpg")).unsqueeze(0)
text = tokenizer(["a dog", "a cat"])

# Inference
with torch.no_grad(), torch.cuda.amp.autocast():
    image_features = model.encode_image(image)
    text_features = model.encode_text(text)
    logits_per_image, logits_per_text = model(image, text)
```
Sources: [README.md:3-3](), [src/open_clip/tokenizer.py:133-138]()

## Training and Versioning

OpenCLIP is currently refactoring its training stack around a new `TrainingTask` architecture to support `FSDP2` and improved dictionary-based data flows [README.md:6-14](). 

- **Version 4.0.0.dev0**: The current development version introduces breaking changes in the training CLI and Python API, including the removal of Horovod and JIT-based loading [src/open_clip/version.py:1-1](), [README.md:11-22]().
- **Compatibility**: While training pipelines have changed, existing `.pt` checkpoints remain compatible [README.md:29-29]().

For a full history of changes, see [Version History](#1.2).

Sources: [src/open_clip/version.py:1-1](), [README.md:6-31](), [HISTORY.md:1-13]()

---

# Page: Installation & Requirements

# Installation & Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clear-cache.yml](.github/workflows/clear-cache.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [requirements-test.txt](requirements-test.txt)
- [requirements-training.txt](requirements-training.txt)
- [requirements.txt](requirements.txt)

</details>



This page details how to install OpenCLIP and its dependencies for both inference and training purposes. It covers various installation methods via `pip`, `pdm`, and `Makefile`, as well as system requirements and optional dependency groups defined in `pyproject.toml`.

## System Requirements

OpenCLIP has different dependency sets depending on whether you're using it for inference only or for training models.

### Hardware Requirements

For inference, a CUDA-capable GPU is recommended but not strictly required. For training, CUDA-capable GPUs are essential, with memory requirements varying based on model size.

| Usage | Minimum Hardware | Recommended Hardware |
|-------|-----------------|---------------------|
| Inference | CPU or GPU with 4GB VRAM | GPU with 8GB+ VRAM |
| Training (small models) | Single GPU with 16GB VRAM | Multiple GPUs with 16GB+ VRAM |
| Training (large models) | Multiple GPUs with 24GB+ VRAM | Distributed setup with multiple A100/H100s |

### Software Requirements

- **Python:** >= 3.9 [pyproject.toml:17-17]()
- **PyTorch:** >= 2.6 [requirements.txt:1-1](), [pyproject.toml:36-36]()
- **OS:** Linux (tested in CI on Ubuntu), macOS [ci.yml:39-39]()

Sources: [pyproject.toml:17-36](), [requirements.txt:1-1](), [requirements-training.txt:1-1]()

## Installation Methods

### Basic Installation (Inference)

For using pre-trained models and inference only, you can install the package from PyPI:

```bash
pip install open_clip_torch
```

This installs the core dependencies required to run the `open_clip` module.

```mermaid
flowchart TD
    subgraph "PyPI Package: open_clip_torch"
        OC["open_clip_torch"]
    end
    
    OC --> T["torch >= 2.6"]
    OC --> TV["torchvision"]
    OC --> R["regex"]
    OC --> F["ftfy"]
    OC --> TQ["tqdm"]
    OC --> HF["huggingface-hub"]
    OC --> S["safetensors"]
    OC --> TM["timm >= 1.0.17"]

    style OC stroke-width:2px
```

Sources: [pyproject.toml:35-44](), [requirements.txt:1-9]()

### Training Installation

For model training capabilities, including the `open_clip_train` module and dataset handling, install with the `training` extra:

```bash
pip install 'open_clip_torch[training]'
```

Alternatively, use the provided `Makefile` for a local setup:

```bash
make install-training
```

This adds specialized libraries for data loading and model components used during training.

```mermaid
flowchart TD
    subgraph "Optional Dependency Groups"
        TR["[training]"]
    end

    TR --> WDS["webdataset >= 0.2.5, <= 0.2.86"]
    TR --> PD["pandas"]
    TR --> BE["braceexpand"]
    TR --> TRF["transformers[sentencepiece]"]
    TR --> FS["fsspec"]
    TR --> TM2["timm >= 1.0.17"]

    style TR stroke-width:2px
```

Sources: [pyproject.toml:47-55](), [requirements-training.txt:1-13](), [Makefile:5-6]()

### Development Installation

For contributors who want to develop OpenCLIP or run the training scripts from source:

1. **Create a virtual environment:**
```bash
python3 -m venv .env
source .env/bin/activate
pip install -U pip
```

2. **Install in editable mode:**
```bash
make install
```

This executes `pip install -e .`, which uses the `pdm-backend` to build the package and link the `src/open_clip` and `src/open_clip_train` directories [pyproject.toml:1-3, 73-74]().

Sources: [Makefile:1-3](), [pyproject.toml:71-75]()

## Testing Setup

To run the suite of unit and regression tests, install the `test` extra:

```bash
pip install 'open_clip_torch[test]'
```

Or use the `Makefile` target:
```bash
make install-test
make test
```

The test environment includes specific tools for parallel execution and duration tracking used in GitHub Actions CI [ci.yml:57-65]().

Sources: [pyproject.toml:56-61](), [requirements-test.txt:1-6](), [Makefile:8-12]()

## Dependency Implementation Mapping

The following diagram maps high-level system requirements to the specific code entities and files that manage them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        INF["Inference Engine"]
        TRAIN["Training Suite"]
        TST["Test Framework"]
    end

    subgraph "Code Entity Space"
        direction TB
        REQ_CORE["requirements.txt"]
        REQ_TRAIN["requirements-training.txt"]
        REQ_TEST["requirements-test.txt"]
        PYPROJ["pyproject.toml"]
        
        MOD_CLIP["src/open_clip"]
        MOD_TRAIN["src/open_clip_train"]
        MOD_TEST["tests/"]
    end

    INF -- "managed by" --> REQ_CORE
    TRAIN -- "managed by" --> REQ_TRAIN
    TST -- "managed by" --> REQ_TEST
    
    PYPROJ -- "defines" --> MOD_CLIP
    PYPROJ -- "defines" --> MOD_TRAIN
    
    REQ_CORE -- "supports" --> MOD_CLIP
    REQ_TRAIN -- "supports" --> MOD_TRAIN
    REQ_TEST -- "supports" --> MOD_TEST

    style PYPROJ stroke-dasharray: 5 5
```

Sources: [pyproject.toml:35-61](), [requirements.txt:1-9](), [requirements-training.txt:1-13](), [requirements-test.txt:1-6]()

## Detailed Dependency Groups

The `pyproject.toml` file acts as the single source of truth for the package structure and its optional extras.

| Group | Key Dependencies | Purpose |
|-------|------------------|---------|
| **Base** | `torch`, `timm`, `huggingface-hub` | Core model architecture and weight loading. |
| **training** | `webdataset`, `pandas`, `transformers`, `fsspec` | Large-scale data loading (sharded datasets) and Hugging Face text towers. |
| **test** | `pytest`, `pytest-split`, `requests` | Running unit tests and regression tests against baseline versions. |

Sources: [pyproject.toml:35-61]()

## Verifying Installation

To verify that the installation and core dependencies (like `torch` and `timm`) are working correctly, you can run a minimal model creation script:

```python
import torch
import open_clip

# Check version
print(f"OpenCLIP version: {open_clip.__version__}")

# Load a model and transforms
model, _, preprocess = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
model.eval()

# Check if CUDA is available
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print(f"Model loaded successfully on {device}")
```

Sources: [pyproject.toml:69-69](), [src/open_clip/version.py:1-1]() (referenced via `pyproject.toml`)

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [src/open_clip/version.py](src/open_clip/version.py)

</details>



This page documents the evolution of OpenCLIP through its various releases, tracking the addition of major features, models, and improvements. It provides a chronological record of how the library has grown from its initial implementation to its current state.

For information about installation procedures, see [1.1. Installation & Requirements]().

## Current Version

As of the latest update, OpenCLIP is at version `4.0.0.dev0`.

Sources: [src/open_clip/version.py:1-2]()

## Timeline Overview

Below is a timeline of major OpenCLIP releases, highlighting key features and model additions in each significant version.

```mermaid
timeline
    title Major Milestones in OpenCLIP Development
    section Early Versions (1.x)
        1.1.1 : "ViT-B/16+ support" : "Gradient checkpointing"
        1.2.0 : "ViT-B/32 trained on Laion2B-en" : "Added OpenAI RN50x64 model"
    section Core Features (2.0-2.10)
        2.4.1-2.5.0 : "First multilingual CLIP (XLM RoBERTa)" : "First CLIP with HF text encoder"
        2.8.0 : "Better HF support" : "Gradient accumulation" : "Patch dropout" : "ConvNeXt configs"
        2.9.0 : "Auto-resume training" : "WebP support in webdataset"
        2.10.0 : "ViT-bigG-14 model" : "New LR schedulers" : "ConvNeXt pretrained models"
    section Advanced Models (2.11-2.20)
        2.11.0 : "CoCa support and weights" : "ConvNeXt-Large weights"
        2.16.0-2.17.0 : "INT8 inference support" : "Zero-shot classification refactoring"
        2.18.0-2.20.0 : "Added DataComp models" : "Added EVA models"
    section Latest Features (2.21+)
        2.21.0 : "SigLIP loss and training support" : "More DataComp models"
        2.23.0 : "CLIPA-v2 models" : "SigLIP models" : "MetaCLIP models" : "NLLB-CLIP models"
        2.24.0 : "NLLB-CLIP with SigLIP models" : "CoCa model improvements"
```

Sources: [HISTORY.md:1-227]()

## Feature Evolution

The diagram below shows how key components and features were added to OpenCLIP over time:

```mermaid
graph TD
    subgraph "Model Architectures"
        CLIP["CLIP (Initial)"]
        CustomText["CustomTextCLIP (2.3.0+)"]
        CoCa["CoCa (2.11.0+)"]
        SigLIP["SigLIP (2.23.0+)"]
        CLIPA["CLIPA (2.23.0+)"]
        MetaCLIP["MetaCLIP (2.23.0+)"]
        NLLB["NLLB-CLIP (2.23.0+)"]
    end
    
    subgraph "Vision Encoders"
        ViT["VisionTransformer (Initial)"]
        ResNet["ModifiedResNet (Initial)"]
        ConvNeXt["ConvNeXt (2.8.0+)"]
        EVA["EVA (2.20.0+)"]
    end
    
    subgraph "Text Encoders"
        StandardTransformer["TextTransformer (Initial)"]
        HFText["HFTextEncoder (2.3.0+)"]
        XLM["XLM-RoBERTa (2.5.0+)"]
        NLLB_Encoder["NLLB-CLIP (2.23.0+)"]
    end
    
    subgraph "Training Features"
        CLIPLoss["ClipLoss (Initial)"]
        GradCheck["set_grad_checkpointing (1.1.1+)"]
        Distillation["DistillClipLoss (2.12.0+)"]
        SigLIPLoss["SigLipLoss (2.21.0+)"]
        DataMixture["Dataset mixtures (2.13.0+)"]
        GradAccum["accum_freq (2.8.0+)"]
        PatchDropout["PatchDropout (2.8.0+)"]
        AutoResume["--resume latest (2.9.0+)"]
    end
    
    subgraph "Inference Features"
        ZeroShot["zero_shot_classifier (Initial)"]
        INT8["INT8 support (2.17.0+)"]
        CoCaGen["CoCa.generate (2.11.0+)"]
        HF_Hub["hf-hub support (2.10.1+)"]
    end
```

Sources: [HISTORY.md:1-227]()

## Version History Details

### Version 2.24.0+

The latest documented major release includes:

- **NLLB-CLIP with SigLIP models**: Integration of multilingual NLLB text encoders with Sigmoid-based loss models. [HISTORY.md:9]()
- **Embedding Normalization**: Use of a model flag for normalizing embeddings. [HISTORY.md:4]()
- **Logit Bias Refinement**: Improvements to `logit_bias` initialization for non-SigLIP pretrained models and fixes for `load_checkpoint` logic. [HISTORY.md:5-6]()
- **CoCa Improvements**: Updated `CoCa` to match standard `CLIP` models for logit scale and bias initialization. Fixed a bug where `logit_bias` was not returned in `CoCa.forward`. [HISTORY.md:7-8]()
- **Tokenizer Updates**: Added the `NLLB` tokenizer and a `get_logits` method. [HISTORY.md:10]()
- **Parameter Refinement**: Updated `params.py` to change "BatchNorm" to "LayerNorm" in the description for `--lock-text-freeze-layer-norm`. [HISTORY.md:12]()

Sources: [HISTORY.md:1-12]()

### Version 2.23.0

A major release introducing several state-of-the-art model families:

- **New Architectures**: Added `CLIPA-v2`, `SigLIP`, `MetaCLIP`, and `NLLB-CLIP` models. [HISTORY.md:16-19]()
- **CLIPA Training**: Implementation of training code specifically for CLIPA models. [HISTORY.md:20]()
- **Maintenance**: Removed `protobuf` version limits and improved `wandb` step logging. [HISTORY.md:22-24]()
- **Optimization**: Switched to `bool` masks instead of `long` masks for efficiency. [HISTORY.md:25]()

Sources: [HISTORY.md:14-25]()

### Version 2.21.0

This version focused on the introduction of `SigLipLoss` and DataComp integration:

- **SigLIP Support**: Added `SigLipLoss` and associated training infrastructure. [HISTORY.md:29]()
- **DataComp Models**: Added B/16, B/32, and B/32@256 variants from the DataComp benchmark. [HISTORY.md:30]()
- **Compatibility**: PyTorch 2.0 `state_dict()` compatibility for compiled models. [HISTORY.md:33]()
- **Preprocessing**: Fixed padding behavior in `ResizeMaxSize`. [HISTORY.md:34]()

Sources: [HISTORY.md:27-36]()

### Version 2.17.0 - 2.20.0

These versions focused on model variety and inference efficiency:

- **EVA Models**: Added support for EVA-CLIP architectures. [HISTORY.md:40]()
- **INT8 Inference**: Enabled `int8` support for inference, including paths that do not require a `.weight` attribute. [HISTORY.md:50, 58]()
- **Code Refactoring**: Major refactor of the zero-shot classification pipeline. [HISTORY.md:60]()
- **Training**: Added support for serial worker training. [HISTORY.md:41]()

Sources: [HISTORY.md:38-60]()

### Version 2.11.0 - 2.16.2

Introduction of Contrastive Captioners (CoCa) and ConvNeXt:

- **CoCa**: Full support for `CoCa` model architecture and pretrained weights. [HISTORY.md:111]()
- **ConvNeXt**: Added `ConvNeXt-Large` and `ConvNeXt-XXLarge` weights and configurations. [HISTORY.md:79, 112]()
- **HF Hub**: Support for loading directly from Hugging Face using `hf-hub:org/model_id`. [HISTORY.md:116]()
- **Distillation**: Support for model distillation via `DistillClipLoss`. [HISTORY.md:101]()

Sources: [HISTORY.md:72-116]()

### Version 2.3.0 - 2.10.0

This period marked the expansion into large-scale training and external model integration:

- **Hugging Face Integration**: Added `HFTextEncoder` support, allowing any HF text model to serve as the text tower. [HISTORY.md:203]()
- **Large Models**: Added the `ViT-bigG-14` model. [HISTORY.md:120]()
- **Training Features**: Added gradient accumulation (`accum_freq`), patch dropout, and auto-resume from checkpoints (`--resume latest`). [HISTORY.md:143, 160, 162]()
- **Multilingual Support**: Introduced the first multilingual CLIP using `XLM-RoBERTa`. [HISTORY.md:168, 181]()

Sources: [HISTORY.md:118-203]()

## Architecture Transition Diagram

The following diagram maps the transition from standard CLIP to the more complex multimodal architectures introduced in later versions.

```mermaid
graph TD
    subgraph "Core Package: open_clip"
        M_Factory["factory.py: create_model()"]
        M_CLIP["model.py: CLIP"]
        M_CoCa["coca_model.py: CoCa"]
        M_Loss["loss.py: ClipLoss"]
        M_SigLoss["loss.py: SigLipLoss"]
    end

    subgraph "External Integrations"
        HF_Hub["Hugging Face Hub"]
        WDS["WebDataset"]
    end

    M_Factory -- "instantiates" --> M_CLIP
    M_Factory -- "instantiates" --> M_CoCa
    
    M_CLIP -- "uses" --> M_Loss
    M_CoCa -- "uses" --> M_Loss
    
    subgraph "Version 2.21+ Path"
        M_SigLoss
    end
    
    M_CLIP -- "can use" --> M_SigLoss
    
    HF_Hub -- "provides weights" --> M_Factory
    WDS -- "provides data" --> M_Loss
```

Sources: [HISTORY.md:1-227]()

## Optimization and Inference History

| Version | Feature | Implementation Detail |
|---------|---------|-------------|
| 1.1.1   | Gradient Checkpointing | `set_grad_checkpointing` in vision/text towers |
| 2.8.0   | Patch Dropout | `PatchDropout` module in `ViT` |
| 2.12.0  | Distillation | `DistillClipLoss` for teacher-student training |
| 2.16.0  | INT8 Support | Support for quantized inference |
| 2.21.0  | PT 2.0 Compatibility | Fixes for `torch.compile` state dicts |

Sources: [HISTORY.md:1-227]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This document provides an overview of the OpenCLIP model architecture, its key components, and the various model variants available. For more detailed information about specific components, please refer to the dedicated pages on [CLIP Model](#2.1), [CoCa Model](#2.2), [Vision Encoders](#2.3), [Text Encoders](#2.4), and [Hugging Face Integration](#2.5).

## Overview

OpenCLIP implements the Contrastive Language-Image Pre-training (CLIP) architecture and its variants. At its core, CLIP consists of two parallel neural networks:

1. A vision encoder that processes images.
2. A text encoder that processes text.
3. A mechanism to compute similarity between vision and text embeddings, typically involving a `logit_scale` [src/open_clip/model.py:246-248]().

The model aligns visual and textual representations in a shared multimodal embedding space, enabling zero-shot image classification and cross-modal retrieval.

## High-Level Architecture

Title: OpenCLIP High-Level Architecture

```mermaid
graph TD
    Image["Image Input"] --> VisionEncoder["Vision Encoder"]
    Text["Text Input"] --> TextEncoder["Text Encoder"]
    VisionEncoder --> ImageEmbedding["Image Embedding"]
    TextEncoder --> TextEmbedding["Text Embedding"]
    ImageEmbedding --> |"Scaled by logit_scale"| Similarity(("Cosine Similarity"))
    TextEmbedding --> Similarity
    Similarity --> ContrastiveLoss["Contrastive Loss"]

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class VisionEncoder,TextEncoder,ImageEmbedding,TextEmbedding,Similarity component;
```

Sources: [src/open_clip/model.py:222-305](), [src/open_clip/model.py:411-431]()

## Model Variants

OpenCLIP implements three main model variants, each with different architectures and capabilities:

Title: OpenCLIP Model Variants

```mermaid
classDiagram
    class CLIP {
        +visual: VisionTransformer | ModifiedResNet | TimmModel
        +transformer: TextTransformer
        +token_embedding: nn.Embedding
        +positional_embedding: nn.Parameter
        +ln_final: LayerNorm
        +text_projection: nn.Parameter
        +logit_scale: nn.Parameter
        +encode_image()
        +encode_text()
        +forward()
    }
    
    class CustomTextCLIP {
        +visual: VisionTransformer | ModifiedResNet | TimmModel
        +text: TextTransformer | HFTextEncoder
        +logit_scale: nn.Parameter
        +encode_image()
        +encode_text()
        +forward()
    }
    
    class CoCa {
        +visual: VisionTransformer | ModifiedResNet | TimmModel
        +text: TextTransformer | HFTextEncoder
        +text_decoder: MultimodalTransformer
        +logit_scale: nn.Parameter
        +encode_image()
        +encode_text()
        +forward()
    }
    
    class nn.Module {
        +forward()
    }
    
    nn.Module <|-- CLIP
    nn.Module <|-- CustomTextCLIP
    nn.Module <|-- CoCa
```

Sources: [src/open_clip/model.py:222-431](), [src/open_clip/model.py:434-614](), [src/open_clip/coca_model.py:56-111]()

### CLIP
The standard `CLIP` class [src/open_clip/model.py:222-223]() where the text encoder components (transformer, embeddings) are directly integrated. It uses a `logit_scale` parameter to control the sharpness of the similarity distribution [src/open_clip/model.py:246-248](). For details, see [CLIP Model](#2.1).

### CustomTextCLIP
The `CustomTextCLIP` class [src/open_clip/model.py:434-435]() provides a modular design where the text tower is a separate `nn.Module`. This allows for plugging in different text architectures like `HFTextEncoder`. For details, see [CLIP Model](#2.1).

### CoCa (Contrastive Captioners)
The `CoCa` class [src/open_clip/coca_model.py:56-57]() extends CLIP by adding a `text_decoder` (a `MultimodalTransformer`) [src/open_clip/coca_model.py:95-100](). This enables generative tasks like image captioning alongside contrastive learning. For details, see [CoCa Model](#2.2).

## Vision Encoders

OpenCLIP supports multiple vision encoder architectures, which are instantiated via `_build_vision_tower` [src/open_clip/model.py:135-140](). For details, see [Vision Encoders](#2.3).

Title: Vision Encoder Types and Flow

```mermaid
graph TD
    ImageInput["Image Input"] --> VisionChoice{"Vision Type?"}
    
    VisionChoice -->|"ViT"| VT["VisionTransformer"]
    VisionChoice -->|"ResNet"| MR["ModifiedResNet"]
    VisionChoice -->|"Timm"| TM["TimmModel adapter"]
    
    VT --> ProcessImage["1. PatchDropout / Conv Projection"]
    ProcessImage --> TransformerBlocks["2. Transformer blocks (Attention)"]
    TransformerBlocks --> PoolFeatures["3. AttentionalPooler or Global Pool"]
    PoolFeatures --> ImageEmbedding["Image Embedding"]
    
    MR --> ResNetProcess["Stem -> Bottleneck Blocks"]
    ResNetProcess --> MR_Pool["AttentionPool2d"]
    MR_Pool --> ImageEmbedding
    
    TM --> TimmTrunk["timm.create_model() trunk"]
    TimmTrunk --> TimmHead["Custom Head / Proj"]
    TimmHead --> ImageEmbedding
```

Sources: [src/open_clip/model.py:135-171](), [src/open_clip/transformer.py:515-550](), [src/open_clip/modified_resnet.py:87-128](), [src/open_clip/timm_model.py:25-105]()

### Vision Transformer (ViT)
The `VisionTransformer` [src/open_clip/transformer.py:515]() uses patch-based embeddings and standard transformer blocks. It supports advanced features like `PatchDropout` [src/open_clip/transformer.py:48]() and `AttentionalPooler` [src/open_clip/transformer.py:438]().

### Modified ResNet
The `ModifiedResNet` [src/open_clip/modified_resnet.py:87]() includes a 3-layer stem [src/open_clip/modified_resnet.py:108-116]() and replaces global average pooling with an `AttentionPool2d` layer [src/open_clip/modified_resnet.py:127]().

### Timm Models
The `TimmModel` adapter [src/open_clip/timm_model.py:25]() wraps models from the `timm` library, allowing OpenCLIP to use architectures like ConvNeXt or EfficientNet as vision backbones.

## Text Encoders

Text encoders are instantiated via `_build_text_tower` [src/open_clip/model.py:174-179](). For details, see [Text Encoders](#2.4).

Title: Text Encoder Types and Flow

```mermaid
graph TD
    TextInput["Text Input"] --> TextChoice{"Text Encoder Type?"}
    
    TextChoice -->|"Native"| TT["TextTransformer"]
    TextChoice -->|"Hugging Face"| HF["HFTextEncoder"]
    
    TT --> Embed["1. Token + Pos Embedding"]
    Embed --> Blocks["2. Transformer blocks (Causal)"]
    Blocks --> Pool["3. text_global_pool (e.g. argmax/EOS)"]
    Pool --> TextEmbedding["Text Embedding"]
    
    HF --> HFModel["hf_model (e.g. BERT/RoBERTa)"]
    HFModel --> HFPool["HF Pooler (mean/cls/attentional)"]
    HFPool --> TextEmbedding
```

Sources: [src/open_clip/model.py:174-219](), [src/open_clip/transformer.py:858-925](), [src/open_clip/hf_model.py:28-105]()

### Text Transformer
The native `TextTransformer` [src/open_clip/transformer.py:858]() implements a standard GPT-style causal transformer. It uses `text_global_pool` [src/open_clip/transformer.py:406]() to extract features, typically from the EOS token position.

### Hugging Face Text Encoder
The `HFTextEncoder` [src/open_clip/hf_model.py:28]() acts as a wrapper for Hugging Face `transformers` models. It handles the mapping of HF hidden states to CLIP embeddings via custom pooling and projection layers. For details, see [Hugging Face Integration](#2.5).

## Model Configuration

OpenCLIP uses dataclasses to define model hyperparameters. These are often loaded from JSON files in `src/open_clip/model_configs/` [src/open_clip/factory.py:26]().

*   **`CLIPVisionCfg`**: Defines vision tower parameters like `patch_size`, `layers`, `width`, and `timm_model_name` [src/open_clip/model.py:37-75]().
*   **`CLIPTextCfg`**: Defines text tower parameters like `context_length`, `vocab_size`, and `hf_model_name` [src/open_clip/model.py:77-115]().
*   **`MultimodalCfg`**: Extends text config for `CoCa` specific decoder settings like `n_queries` [src/open_clip/coca_model.py:22-27]().

## Model Creation Process

The `create_model` factory function [src/open_clip/factory.py:246]() orchestrates model assembly by fetching configurations via `get_model_config` [src/open_clip/factory.py:137]() and dispatching to the appropriate builder functions.

Title: Model Creation Flow

```mermaid
flowchart TD
    Start([create_model]) --> GetCfg[get_model_config]
    GetCfg --> ModelChoice{"model_type?"}
    
    ModelChoice -->|"coca"| BuildCoCa[CoCa]
    ModelChoice -->|"custom_text"| BuildCustom[CustomTextCLIP]
    ModelChoice -->|"default"| BuildCLIP[CLIP]
    
    BuildCoCa --> BV[_build_vision_tower]
    BuildCoCa --> BT[_build_text_tower]
    BuildCoCa --> BD[_build_text_decoder_tower]
    
    BuildCustom --> BV
    BuildCustom --> BT
    
    BuildCLIP --> BV
    BuildCLIP --> TextComp[TextTransformer components]
```

Sources: [src/open_clip/factory.py:246-340](), [src/open_clip/model.py:135-219](), [src/open_clip/coca_model.py:30-53]()

---

# Page: CLIP Model

# CLIP Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/constants.py](src/open_clip/constants.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This document provides a detailed explanation of the CLIP (Contrastive Language-Image Pretraining) model architecture as implemented in the OpenCLIP library. CLIP models learn visual concepts from natural language supervision by jointly training image and text encoders to maximize the similarity between matching image-text pairs. For information about CoCa (Contrastive Captioners), which extends CLIP with a captioning component, see [CoCa Model](#2.2).

## 1. CLIP Architecture Overview

```mermaid
flowchart TB
    subgraph "CLIP Model [CLIP or CustomTextCLIP]"
        Input1["Image Input"] --> VisionEncoder["_build_vision_tower()"]
        Input2["Text Input"] --> TextEncoder["_build_text_tower()"]
        
        subgraph "Vision Encoder Tower"
            VisionEncoder --> |"options"| VisionOptions
            VisionOptions --> ViT["VisionTransformer"]
            VisionOptions --> ResNet["ModifiedResNet"]
            VisionOptions --> TimmModel["TimmModel adapter"]
        end
        
        subgraph "Text Encoder Tower"
            TextEncoder --> |"options"| TextOptions
            TextOptions --> TextTransformer["TextTransformer"]
            TextOptions --> HFTextEncoder["HFTextEncoder adapter"]
        end
        
        ViT & ResNet & TimmModel --> ImageEmbedding["Image Embedding"]
        TextTransformer & HFTextEncoder --> TextEmbedding["Text Embedding"]
        
        ImageEmbedding --> Normalize1["F.normalize()"]
        TextEmbedding --> Normalize2["F.normalize()"]
        
        Normalize1 --> Similarity["Cosine Similarity"]
        Normalize2 --> Similarity
        
        Similarity --> |"scaled by"| LogitScale["logit_scale.exp()"]
        LogitScale --> Output["Image-Text Similarity Logits"]
    end
```

CLIP consists of dual encoders that project image and text into a shared embedding space. The model measures the similarity between these embeddings using a learned temperature-scaled dot product. The architecture supports multiple vision encoder options including Vision Transformers, modified ResNets, and external models via the `timm` library, as well as different text encoding approaches.

Sources: [src/open_clip/model.py:222-432](), [src/open_clip/transformer.py:515-836](), [src/open_clip/transformer.py:858-992]()

## 2. Core Classes and Configurations

```mermaid
classDiagram
    class CLIP {
        +visual: nn.Module
        +transformer: TextTransformer
        +token_embedding: nn.Embedding
        +positional_embedding: nn.Parameter
        +logit_scale: nn.Parameter
        +logit_bias: nn.Parameter
        +encode_image(image, normalize)
        +encode_text(text, normalize)
        +forward(image, text)
    }

    class CustomTextCLIP {
        +visual: nn.Module
        +text: nn.Module
        +logit_scale: nn.Parameter
        +logit_bias: nn.Parameter
        +encode_image(image, normalize)
        +encode_text(text, normalize)
        +forward(image, text)
    }

    class CLIPVisionCfg {
        +layers: Union[Tuple[int, int, int, int], int]
        +width: int
        +patch_size: int
        +image_size: Union[Tuple[int, int], int]
        +timm_model_name: Optional[str]
        +patch_dropout: float
    }

    class CLIPTextCfg {
        +context_length: int
        +vocab_size: int
        +width: int
        +heads: int
        +layers: int
        +hf_model_name: Optional[str]
    }

    CLIP ..> CLIPVisionCfg : configured by
    CLIP ..> CLIPTextCfg : configured by
    CustomTextCLIP ..> CLIPVisionCfg : configured by
    CustomTextCLIP ..> CLIPTextCfg : configured by
```

OpenCLIP provides two main CLIP implementations:

1. `CLIP`: The standard CLIP model where the text encoder is a native `TextTransformer` integrated directly into the class [src/open_clip/model.py:222-223]().
2. `CustomTextCLIP`: A variant that supports alternative text encoder implementations (like Hugging Face models) by wrapping them in a separate `text` module [src/open_clip/model.py:434-435]().

These models are configured using two dataclasses:

1. `CLIPVisionCfg`: Configuration for the vision encoder [src/open_clip/model.py:37-75]().
2. `CLIPTextCfg`: Configuration for the text encoder [src/open_clip/model.py:77-115]().

Sources: [src/open_clip/model.py:37-115](), [src/open_clip/model.py:222-432](), [src/open_clip/model.py:434-614]()

## 3. CLIP Implementation Details

### 3.1 Model Initialization

The `CLIP` model is initialized with the following key parameters:

- `embed_dim`: Dimension of the joint embedding space.
- `vision_cfg`: Configuration for the vision encoder.
- `text_cfg`: Configuration for the text encoder.
- `init_logit_scale`: Initial value for logit scaling (default: `np.log(1/0.07)`) [src/open_clip/model.py:230]().
- `init_logit_bias`: Optional bias term for similarity calculation [src/open_clip/model.py:231]().

The initialization process:

1. Builds the vision encoder using `_build_vision_tower()` [src/open_clip/model.py:238]().
2. Builds the text encoder (or its components in `CLIP`) using `_build_text_tower()` or direct instantiation [src/open_clip/model.py:246-267]().
3. Sets up trainable parameters for logit scaling and optional bias [src/open_clip/model.py:269-273]().

Sources: [src/open_clip/model.py:225-276](), [src/open_clip/model.py:135-171](), [src/open_clip/model.py:174-219]()

### 3.2 Vision Encoder Construction

The `_build_vision_tower` function handles the creation of the visual branch [src/open_clip/model.py:135]():

1. **Vision Transformer (ViT)**: Instantiated as `VisionTransformer` if `layers` is an integer [src/open_clip/model.py:172-184]().
2. **Modified ResNet**: Instantiated as `ModifiedResNet` if `layers` is a tuple/list [src/open_clip/model.py:162-170]().
3. **Timm Models**: Instantiated as `TimmModel` if `timm_model_name` is provided [src/open_clip/model.py:149-161]().

```mermaid
flowchart TD
    Start["_build_vision_tower()"] --> CheckConfig{"Check vision_cfg"}
    
    CheckConfig -- "timm_model_name exists" --> CreateTimmModel["TimmModel adapter"]
    CheckConfig -- "layers is list/tuple" --> CreateResNet["ModifiedResNet"]
    CheckConfig -- "layers is int" --> CreateViT["VisionTransformer"]
    
    CreateTimmModel & CreateResNet & CreateViT --> ReturnEncoder["Return visual tower"]
```

Sources: [src/open_clip/model.py:135-184](), [src/open_clip/transformer.py:515-836](), [src/open_clip/modified_resnet.py:87-128](), [src/open_clip/timm_model.py:25-105]()

### 3.3 Text Encoder Construction

The text encoder is built in `_build_text_tower()` [src/open_clip/model.py:174]():

1. **Native Transformer**: `TextTransformer` is used for standard CLIP models [src/open_clip/model.py:214-219]().
2. **Hugging Face Integration**: `HFTextEncoder` acts as an adapter for Hugging Face models [src/open_clip/model.py:188-212]().

The standard `TextTransformer` includes a token embedding, positional embedding, and a sequence of transformer blocks [src/open_clip/transformer.py:858-992]().

Sources: [src/open_clip/model.py:174-219](), [src/open_clip/transformer.py:858-992]()

### 3.4 Forward Pass and Encoding Logic

The forward pass calculates the similarity between image and text features:

1. **Image Encoding** (`encode_image`): Passes input through `self.visual` and applies `F.normalize` [src/open_clip/model.py:293-296]().
2. **Text Encoding** (`encode_text`): Processes tokens through the text tower, performs pooling (e.g., `argmax` for EOS token), and normalizes [src/open_clip/model.py:313-333]().
3. **Similarity Calculation** (`get_logits`): Computes the dot product between features, scales by `exp(logit_scale)`, and adds `logit_bias` if present [src/open_clip/model.py:278-291]().

```mermaid
sequenceDiagram
    participant C as CLIP/CustomTextCLIP
    participant V as Visual Tower
    participant T as Text Tower
    
    C->>V: forward(image)
    V-->>C: image_features
    C->>T: forward(text)
    T-->>C: text_features
    Note over C: L2 Normalization
    Note over C: Similarity = image_f @ text_f.T
    Note over C: Similarity * logit_scale.exp() + logit_bias
    C-->>Client: logits_per_image, logits_per_text
```

Sources: [src/open_clip/model.py:278-350]()

### 3.5 CustomTextCLIP Variant

`CustomTextCLIP` differs from `CLIP` by treating the text encoder as a modular `nn.Module` (`self.text`) [src/open_clip/model.py:456](). This allows for easier swapping of text backbones, such as using a pretrained BERT or RoBERTa model via the `HFTextEncoder` [src/open_clip/model.py:188-212]().

Sources: [src/open_clip/model.py:434-614]()

## 4. Model Factory Pipeline

The `create_model` function in `factory.py` is the primary entry point for instantiating models [src/open_clip/factory.py:215](). It:
1. Parses the model name to find the correct configuration [src/open_clip/factory.py:237]().
2. Loads configuration from local JSON files or Hugging Face Hub [src/open_clip/factory.py:137-153]().
3. Handles weight loading and checkpoint conversion [src/open_clip/factory.py:279-315]().

Sources: [src/open_clip/factory.py:137-153](), [src/open_clip/factory.py:215-320]()

## 5. Utility Functions

- **Weight Conversion**: `convert_weights_to_lp` converts model parameters to `fp16` or `bf16` [src/open_clip/model.py:617]().
- **Position Embedding Resizing**: `resize_pos_embed` allows loading weights into models with different image resolutions by interpolating the 2D grid [src/open_clip/model.py:706]().
- **Gradient Checkpointing**: Both `CLIP` and `CustomTextCLIP` implement `set_grad_checkpointing` to save VRAM during training [src/open_clip/model.py:275](), [src/open_clip/model.py:484]().

Sources: [src/open_clip/model.py:617-640](), [src/open_clip/model.py:706-764]()

---

# Page: CoCa Model

# CoCa Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Interacting_with_open_coca.ipynb](docs/Interacting_with_open_coca.ipynb)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/generation.py](src/open_clip/generation.py)
- [src/open_clip/model_configs/coca_ViT-B-32.json](src/open_clip/model_configs/coca_ViT-B-32.json)
- [src/open_clip/model_configs/coca_ViT-L-14.json](src/open_clip/model_configs/coca_ViT-L-14.json)
- [src/open_clip/model_configs/coca_roberta-ViT-B-32.json](src/open_clip/model_configs/coca_roberta-ViT-B-32.json)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This page documents the Contrastive Captioners (CoCa) model architecture in the OpenCLIP library. CoCa extends the base CLIP model architecture by adding captioning capabilities alongside the contrastive learning approach. While CLIP only aligns image and text representations in a shared embedding space, CoCa can also generate textual descriptions from images.

## 1. Overview

CoCa combines contrastive learning with captioning capabilities in a single unified architecture. It maintains CLIP's ability to learn visual-text representations while adding the capability to generate coherent textual descriptions of images. This is achieved by adding a multimodal decoder component that takes both visual features and text token embeddings to predict the next tokens in a sequence.

```mermaid
flowchart TD
    subgraph "CoCa Model [src/open_clip/coca_model.py]"
        Image["Image Input"] --> VisionEncoder["Vision Encoder [_build_vision_tower]"]
        Text["Text Input"] --> TextEncoder["Text Encoder [_build_text_tower]"]
        
        VisionEncoder --> |"Image Latent"| ContrastiveLearning["Contrastive Learning [ClipLoss]"]
        TextEncoder --> |"Text Latent"| ContrastiveLearning
        
        VisionEncoder --> |"Token Embeddings"| MultimodalDecoder["Multimodal Decoder [MultimodalTransformer]"]
        Text --> |"Token Embeddings"| MultimodalDecoder
        
        MultimodalDecoder --> |"Token Logits"| TextPrediction["Text Generation [generate]"]
    end
    
    ContrastiveLearning --> |"Contrastive Loss"| Training["Training Signal"]
    TextPrediction --> |"Caption Loss"| Training
```

**Diagram: CoCa Model Architecture Overview**

Sources:
- [src/open_clip/coca_model.py:56-111]()
- [src/open_clip/coca_model.py:251-284]()

## 2. Architecture Components

The CoCa model consists of three main components:

1.  **Vision Encoder**: Processes images to extract visual features.
2.  **Text Encoder**: Processes text to extract textual features.
3.  **Text Decoder**: A multimodal transformer that combines visual and textual features to generate text.

### 2.1 Class Structure and Configuration

The `CoCa` class [src/open_clip/coca_model.py:56-111]() encapsulates the three towers. It uses `MultimodalCfg` to define the specific hyperparameters for the decoding stage.

```mermaid
classDiagram
    class CoCa {
        +visual: nn.Module
        +text: nn.Module
        +text_decoder: MultimodalTransformer
        +logit_scale: Parameter
        +logit_bias: Parameter
        +encode_image(images)
        +encode_text(text)
        +forward(image, text)
        +generate(image)
    }
    
    class MultimodalCfg {
        +mlp_ratio: int
        +dim_head: int
        +heads: int
        +n_queries: int
        +attn_pooler_heads: int
        +context_length: int
        +layers: int
        +width: int
    }
    
    class CLIPVisionCfg {
        +layers: int
        +width: int
        +patch_size: int
        +image_size: int
        +output_tokens: bool
    }
    
    class CLIPTextCfg {
        +context_length: int
        +vocab_size: int
        +width: int
        +layers: int
    }
    
    CoCa -- CLIPVisionCfg : "vision_cfg"
    CoCa -- CLIPTextCfg : "text_cfg"
    CoCa -- MultimodalCfg : "multimodal_cfg"
```

**Diagram: CoCa Model Class Structure**

Sources:
- [src/open_clip/coca_model.py:21-28]()
- [src/open_clip/coca_model.py:56-111]()
- [src/open_clip/model.py:26-54]()

### 2.2 Vision Encoder

The vision encoder in CoCa is built using `_build_vision_tower` [src/open_clip/coca_model.py:88-93](). To support the decoder, it must output both the pooled image latent and the spatial token embeddings. This is enabled by setting `output_tokens: true` in the model configuration files.

Supported encoders include:
*   **Vision Transformer (ViT)**: The primary choice for CoCa models [src/open_clip/model_configs/coca_ViT-L-14.json:3-11]().
*   **ModifiedResNet**: Includes an `AttentionPool2d` layer [src/open_clip/modified_resnet.py:87-128]().
*   **TimmModel**: An adapter for the `timm` library [src/open_clip/timm_model.py:25-105]().

### 2.3 Text Encoder

The text encoder is built via `_build_text_tower` [src/open_clip/coca_model.py:75-80](). In CoCa configurations, it typically functions as the "unimodal" text branch to provide text latents for the contrastive loss and initial embeddings for the multimodal decoder.

Sources:
- [src/open_clip/coca_model.py:75-86]()
- [src/open_clip/model.py:174-219]()

### 2.4 Text Decoder (Multimodal Transformer)

The `text_decoder` is an instance of `MultimodalTransformer` [src/open_clip/coca_model.py:95-100](). Unlike standard CLIP text encoders, this decoder uses cross-attention to attend to the visual tokens provided by the vision encoder.

Sources:
- [src/open_clip/coca_model.py:30-53]()
- [src/open_clip/transformer.py:16]()

## 3. Forward Pass and Data Flow

The `forward` pass [src/open_clip/coca_model.py:251-284]() computes both the contrastive features and the generative logits.

```mermaid
sequenceDiagram
    participant Img as Image Input
    participant Txt as Text Input
    participant VE as Vision Encoder
    participant TE as Text Encoder
    participant TD as Text Decoder
    participant Out as Output Dict

    Img->>VE: forward(images)
    VE->>VE: Extract Latent & Tokens
    Txt->>TE: forward(text)
    TE->>TE: Extract Latent & Tokens
    
    VE-->>Out: image_features (normalized)
    TE-->>Out: text_features (normalized)
    
    VE->>TD: Cross-Attend(image_tokens)
    TE->>TD: Input(text_tokens)
    TD->>Out: logits
```

**Diagram: CoCa Data Flow**

Sources:
- [src/open_clip/coca_model.py:251-284]()
- [src/open_clip/coca_model.py:117-125]()

## 4. Generation Interface

CoCa provides a `generate` method [src/open_clip/coca_model.py:286-411]() for image captioning. It supports several decoding strategies:
*   **Top-p (Nucleus) Sampling**: Controlled by `top_p` parameter.
*   **Top-k Sampling**: Controlled by `top_k` parameter.
*   **Beam Search**: A specialized implementation within the model [src/open_clip/coca_model.py:413-560]().

### 4.1 MultimodalGenerationWrapper

For compatibility with the Hugging Face `transformers` ecosystem, the `MultimodalGenerationWrapper` [src/open_clip/generation.py:27-67]() acts as a thin adapter. It allows the CoCa model to use `GenerationMixin.generate()` by wrapping the text encoder and decoder functions while holding pre-computed image embeddings.

Sources:
- [src/open_clip/generation.py:27-105]()

## 5. Model Configurations

CoCa models are defined via JSON configuration files in `src/open_clip/model_configs/`.

| Model Name | Vision Tower | Text Tower | Multimodal Decoder Layers |
| :--- | :--- | :--- | :--- |
| `coca_ViT-B-32` | ViT-B/32 | Transformer | 12 [src/open_clip/model_configs/coca_ViT-B-32.json:21-28]() |
| `coca_ViT-L-14` | ViT-L/14 | Transformer | 12 [src/open_clip/model_configs/coca_ViT-L-14.json:21-30]() |
| `coca_roberta-ViT-B-32` | ViT-B/32 | RoBERTa (HF) | 12 [src/open_clip/model_configs/coca_roberta-ViT-B-32.json:17-22]() |

## 6. Usage Example

The library allows loading CoCa models through the standard factory functions.

```python
import open_clip
import torch

# Loading a pretrained CoCa model
model, _, transform = open_clip.create_model_and_transforms(
  model_name="coca_ViT-L-14",
  pretrained="mscoco_finetuned_laion2B-s13B-b90k"
)

# Inference/Generation
# captions = model.generate(image_tensor)
```

Sources:
- [docs/Interacting_with_open_coca.ipynb:38-44]()

---

# Page: Vision Encoders

# Vision Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/model_configs/EVA01-g-14-plus.json](src/open_clip/model_configs/EVA01-g-14-plus.json)
- [src/open_clip/model_configs/EVA01-g-14.json](src/open_clip/model_configs/EVA01-g-14.json)
- [src/open_clip/model_configs/EVA02-B-16.json](src/open_clip/model_configs/EVA02-B-16.json)
- [src/open_clip/model_configs/EVA02-E-14-plus.json](src/open_clip/model_configs/EVA02-E-14-plus.json)
- [src/open_clip/model_configs/EVA02-E-14.json](src/open_clip/model_configs/EVA02-E-14.json)
- [src/open_clip/model_configs/EVA02-L-14-336.json](src/open_clip/model_configs/EVA02-L-14-336.json)
- [src/open_clip/model_configs/EVA02-L-14.json](src/open_clip/model_configs/EVA02-L-14.json)
- [src/open_clip/model_configs/MobileCLIP2-B.json](src/open_clip/model_configs/MobileCLIP2-B.json)
- [src/open_clip/model_configs/MobileCLIP2-L-14.json](src/open_clip/model_configs/MobileCLIP2-L-14.json)
- [src/open_clip/model_configs/MobileCLIP2-S0.json](src/open_clip/model_configs/MobileCLIP2-S0.json)
- [src/open_clip/model_configs/MobileCLIP2-S2.json](src/open_clip/model_configs/MobileCLIP2-S2.json)
- [src/open_clip/model_configs/MobileCLIP2-S3.json](src/open_clip/model_configs/MobileCLIP2-S3.json)
- [src/open_clip/model_configs/MobileCLIP2-S4.json](src/open_clip/model_configs/MobileCLIP2-S4.json)
- [src/open_clip/model_configs/PE-Core-B-16.json](src/open_clip/model_configs/PE-Core-B-16.json)
- [src/open_clip/model_configs/PE-Core-L-14-336.json](src/open_clip/model_configs/PE-Core-L-14-336.json)
- [src/open_clip/model_configs/PE-Core-S-16-384.json](src/open_clip/model_configs/PE-Core-S-16-384.json)
- [src/open_clip/model_configs/PE-Core-T-16-384.json](src/open_clip/model_configs/PE-Core-T-16-384.json)
- [src/open_clip/model_configs/RN50x64.json](src/open_clip/model_configs/RN50x64.json)
- [src/open_clip/model_configs/ViT-H-14.json](src/open_clip/model_configs/ViT-H-14.json)
- [src/open_clip/model_configs/ViT-H-16.json](src/open_clip/model_configs/ViT-H-16.json)
- [src/open_clip/model_configs/ViT-L-14-280.json](src/open_clip/model_configs/ViT-L-14-280.json)
- [src/open_clip/model_configs/ViT-L-16.json](src/open_clip/model_configs/ViT-L-16.json)
- [src/open_clip/model_configs/ViT-g-14.json](src/open_clip/model_configs/ViT-g-14.json)
- [src/open_clip/model_configs/ViTamin-L-384.json](src/open_clip/model_configs/ViTamin-L-384.json)
- [src/open_clip/model_configs/ViTamin-L2-384.json](src/open_clip/model_configs/ViTamin-L2-384.json)
- [src/open_clip/model_configs/convnext_large.json](src/open_clip/model_configs/convnext_large.json)
- [src/open_clip/model_configs/convnext_large_d.json](src/open_clip/model_configs/convnext_large_d.json)
- [src/open_clip/model_configs/convnext_xlarge.json](src/open_clip/model_configs/convnext_xlarge.json)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This page documents the vision encoder components in OpenCLIP, which are responsible for processing and encoding images into feature representations. Vision encoders transform raw image data into embedding vectors that can be compared with text embeddings in the CLIP model architecture. For information about text encoders, see [Text Encoders](2.4).

## Overview

Vision encoders are a fundamental component of the CLIP (Contrastive Language-Image Pre-training) architecture. They process images and transform them into feature vectors in the same embedding space as text features, enabling the model to perform cross-modal matching between images and text.

OpenCLIP supports multiple types of vision encoders, each with its own architecture and characteristics:

1.  **Vision Transformer (ViT)** - Transformer-based architecture that processes images as sequences of patches [src/open_clip/transformer.py:515-836]().
2.  **Modified ResNet** - Convolutional architecture with modifications for CLIP usage, such as attentional pooling [src/open_clip/modified_resnet.py:87-236]().
3.  **ConvNeXt** - Modern convolutional architecture usually instantiated via the timm adapter [src/open_clip/model_configs/convnext_xlarge.json]().
4.  **Timm Models** - Support for various models from the `timm` (PyTorch Image Models) library, including ViTamin and MobileCLIP [src/open_clip/timm_model.py:25-198]().

### Vision Encoder Class Relationships

The following diagram bridges the natural language concepts to the specific code entities used to implement vision towers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Vision Encoder Type"]
        B["Transformer-based"]
        C["CNN-based"]
        D["Third-party/Library"]
    end

    subgraph "Code Entity Space"
        A --- E["_build_vision_tower (model.py)"]
        B --- F["VisionTransformer (transformer.py)"]
        C --- G["ModifiedResNet (modified_resnet.py)"]
        D --- H["TimmModel (timm_model.py)"]
        
        E --> F
        E --> G
        E --> H
    end
    
    style E stroke-width:2px
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```

Sources:
- [src/open_clip/model.py:105-171]() (`_build_vision_tower` function)
- [src/open_clip/transformer.py:515-836]() (`VisionTransformer` class)
- [src/open_clip/modified_resnet.py:87-236]() (`ModifiedResNet` class)
- [src/open_clip/timm_model.py:25-198]() (`TimmModel` class)

## Vision Encoder Selection

The vision encoder is chosen during model creation based on the configuration provided. The function `_build_vision_tower` in `model.py` handles this selection logic:

```mermaid
flowchart TD
    Start["Start"] --> Config["Get CLIPVisionCfg"]
    Config --> CheckTimm{"timm_model_name?"}
    CheckTimm -- "Yes" --> CreateTimm["TimmModel()"]
    CheckTimm -- "No" --> CheckLayers{"layers is list/tuple?"}
    CheckLayers -- "Yes" --> CreateResNet["ModifiedResNet()"]
    CheckLayers -- "No" --> CreateViT["VisionTransformer()"]
    CreateTimm --> Return["Return Module"]
    CreateResNet --> Return
    CreateViT --> Return
```

Sources:
- [src/open_clip/model.py:105-171]() (`_build_vision_tower` implementation)

## Vision Encoder Types

### Vision Transformer (ViT)

The `VisionTransformer` (ViT) processes images by dividing them into fixed-size patches, adding a class token and positional embeddings, and passing them through a series of transformer blocks.

**Key Components:**
- **Patch Embedding**: Implemented via a `nn.Conv2d` layer with kernel size and stride equal to `patch_size` [src/open_clip/transformer.py:575-576]().
- **Patch Dropout**: An optional regularization technique that randomly drops patches during training [src/open_clip/transformer.py:48-90]().
- **Attentional Pooling**: If `attentional_pool` is enabled, the model uses a `Resampler` or `AttentionPool2d` instead of a simple class token [src/open_clip/transformer.py:588-608]().

```mermaid
flowchart LR
    IMG["Image Tensor"] --> CONV["conv1 (Patching)"]
    CONV --> POS["Positional Embedding"]
    POS --> PDROP["PatchDropout"]
    PDROP --> LN["ln_pre"]
    LN --> TRANS["Transformer Blocks"]
    TRANS --> LNP["ln_post"]
    LNP --> POOL["Pool/Class Token"]
    POOL --> PROJ["proj (Linear)"]
    PROJ --> OUT["Image Embedding"]
```

Sources:
- [src/open_clip/transformer.py:515-836]() (`VisionTransformer` class)
- [src/open_clip/transformer.py:48-90]() (`PatchDropout` class)

### Modified ResNet

The `ModifiedResNet` differs from standard ResNets in three key ways:
1.  **Stem**: Uses a 3-layer stem with average pooling instead of a single convolution and max pooling [src/open_clip/modified_resnet.py:108-117]().
2.  **Anti-aliasing**: Prepends an `AvgPool2d` to convolutions with stride > 1 [src/open_clip/modified_resnet.py:38-40]().
3.  **Attentional Pooler**: Replaces global average pooling with a QKV attention mechanism [src/open_clip/modified_resnet.py:59-85]().

Sources:
- [src/open_clip/modified_resnet.py:87-236]() (`ModifiedResNet` class)

### Timm Model Adapter

The `TimmModel` class acts as a bridge for using models from the `timm` library. It handles the removal of classification heads and the addition of CLIP-specific projection layers.

**Supported Features:**
- **Custom Pooling**: Supports `abs_attn` and `rot_attn` (Rotary Attention) pooling [src/open_clip/timm_model.py:91-96]().
- **Projection Layers**: Can add `linear` or `mlp` projection heads to match the CLIP embedding dimension [src/open_clip/timm_model.py:99-103]().
- **Partial Locking**: Supports unlocking a specific number of layer groups for fine-tuning [src/open_clip/timm_model.py:107-137]().

Sources:
- [src/open_clip/timm_model.py:25-198]() (`TimmModel` class)

## Configuration Details

Vision encoders are configured via the `CLIPVisionCfg` dataclass.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `layers` | `Union[int, Tuple[int, ...]]` | Number of blocks/layers. Tuple triggers `ModifiedResNet` [src/open_clip/model.py:28](). |
| `width` | `int` | Model dimension (channels or embedding width) [src/open_clip/model.py:29](). |
| `patch_size` | `int` | Size of patches for ViT [src/open_clip/model.py:31](). |
| `timm_model_name`| `str` | Name of model to load via `timm.create_model` [src/open_clip/model.py:40](). |
| `patch_dropout` | `float` | Probability of dropping patches in ViT [src/open_clip/model.py:51](). |

Sources:
- [src/open_clip/model.py:26-54]() (`CLIPVisionCfg` definition)

## Key Capabilities

### Intermediate Feature Extraction

All vision encoders implement `forward_intermediates`. This method allows users to retrieve feature maps from specific blocks, which is essential for downstream tasks like object detection or segmentation.

**Data Flow for Intermediates:**
1.  **Indices Determination**: Uses `feature_take_indices` to map user requests (e.g., "last 3 layers") to absolute block indices [src/open_clip/utils.py:94-129]().
2.  **Iteration**: The forward pass iterates through blocks, appending the output of requested indices to a list [src/open_clip/transformer.py:773-792]().
3.  **Normalization**: Optionally applies the final `ln_post` or equivalent to intermediate tokens [src/open_clip/transformer.py:794-798]().

Sources:
- [src/open_clip/transformer.py:743-807]() (`VisionTransformer.forward_intermediates`)
- [src/open_clip/timm_model.py:150-198]() (`TimmModel.forward_intermediates`)
- [src/open_clip/utils.py:94-129]() (`feature_take_indices` utility)

### Layer Locking (Freezing)

The `lock` method is used to freeze parameters. In `VisionTransformer`, it can freeze the entire model or leave a specific number of blocks at the end unlocked [src/open_clip/transformer.py:628-659]().

### Gradient Checkpointing

Gradient checkpointing is supported across encoders to reduce VRAM usage during training.
- In `VisionTransformer`, it wraps the transformer blocks using `torch.utils.checkpoint` [src/open_clip/transformer.py:685-697]().
- In `TimmModel`, it calls the underlying timm model's `set_grad_checkpointing` [src/open_clip/timm_model.py:139-148]().

Sources:
- [src/open_clip/transformer.py:681-700]() (`VisionTransformer.set_grad_checkpointing`)
- [src/open_clip/timm_model.py:139-148]() (`TimmModel.set_grad_checkpointing`)

---

# Page: Text Encoders

# Text Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/constants.py](src/open_clip/constants.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This page documents the text encoding components of the OpenCLIP system, which are responsible for converting text inputs into embeddings that can be compared with image embeddings. For information about image encoding components, see [Vision Encoders](2.3).

## 1. Overview

Text encoders in OpenCLIP transform text inputs into fixed-dimensional embeddings that capture semantic meaning. The system supports three primary architectural paths for text encoding:

1.  **Native TextTransformer**: A customized transformer architecture optimized for contrastive learning, matching the original CLIP design.
2.  **Hugging Face Text Encoder**: An adapter that integrates pre-trained language models (BERT, RoBERTa, etc.) from the Hugging Face ecosystem.
3.  **CoCa Text Decoder**: A multimodal transformer capable of both encoding for contrastive tasks and decoding for generative tasks.

```mermaid
graph TD
    subgraph "Text Processing Flow"
        RawText["Raw Text"] --> Tokenizer["Tokenizer (Simple/HF/SigLip)"]
        Tokenizer --> TokenIDs["Token IDs (Tensor)"]
        TokenIDs --> TextTower["Text Tower (_build_text_tower)"]
        
        subgraph "Internal Architecture"
            TextTower --> Embed["Token + Pos Embedding"]
            Embed --> Blocks["Transformer Blocks (ResidualAttentionBlock)"]
            Blocks --> Pool["Pooling (text_global_pool)"]
            Pool --> Proj["Linear Projection (optional)"]
        end
        
        Proj --> Output["Text Embedding (Normed)"]
    end
```

Sources: [src/open_clip/model.py:174-219](), [src/open_clip/transformer.py:858-921](), [src/open_clip/model.py:282-297]()

## 2. Tokenization Systems

Before text reaches the encoder, it must be tokenized. OpenCLIP supports several tokenization backends via a unified interface.

### 2.1 SimpleTokenizer
The default tokenizer used for standard CLIP models. It is a Byte Pair Encoding (BPE) implementation with a vocabulary size of 49,408 [src/open_clip/tokenizer.py:133-171]().
- **Context Length**: Defaults to 77 tokens [src/open_clip/tokenizer.py:23]().
- **Special Tokens**: Uses `<start_of_text>` and `<end_of_text>` [src/open_clip/tokenizer.py:151]().

### 2.2 HFTokenizer
Wraps Hugging Face `AutoTokenizer`. This is used when a model is configured with `hf_tokenizer_name` or when using multilingual encoders like XLM-RoBERTa [src/open_clip/push_to_hf_hub.py:98-101]().

### 2.3 SigLipTokenizer
A specialized tokenizer for SigLIP models, often used with a "squash" resize mode and different normalization constants [src/open_clip/pretrained.py:53-63]().

Sources: [src/open_clip/tokenizer.py:1-210](), [src/open_clip/push_to_hf_hub.py:31-33]()

## 3. Architecture Details

### 3.1 TextTransformer (Native)
The `TextTransformer` is the core class for standard CLIP text towers. It consists of an embedding layer, a positional embedding, and a series of `ResidualAttentionBlock` modules.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Embedding** | `nn.Embedding` | Maps token IDs to latent vectors [src/open_clip/transformer.py:882]() |
| **Position** | `nn.Parameter` | Adds spatial information to tokens [src/open_clip/transformer.py:883]() |
| **Blocks** | `Transformer` | Sequence of attention and MLP layers [src/open_clip/transformer.py:892]() |
| **Norm** | `LayerNorm` | Final normalization before pooling [src/open_clip/transformer.py:893]() |
| **Head** | `text_projection` | Projects to shared multimodal space [src/open_clip/transformer.py:894]() |

```mermaid
classDiagram
    class TextTransformer {
        +token_embedding: nn.Embedding
        +positional_embedding: nn.Parameter
        +transformer: Transformer
        +ln_final: LayerNorm
        +text_projection: nn.Parameter
        +forward(text)
    }
    class Transformer {
        +resblocks: nn.ModuleList
        +forward(x, attn_mask)
    }
    class ResidualAttentionBlock {
        +ln_1: LayerNorm
        +attn: Attention
        +ln_2: LayerNorm
        +mlp: nn.Sequential
    }
    TextTransformer *-- Transformer
    Transformer *-- ResidualAttentionBlock
```

Sources: [src/open_clip/transformer.py:858-921](), [src/open_clip/transformer.py:644-688]()

### 3.2 CoCa Multimodal Decoder
In Contrastive Captioners (CoCa), the text tower is augmented with a `MultimodalTransformer`. This allows the model to attend to image features during text generation.

- **Cross-Attention**: The decoder uses image tokens as `k` and `v` in its attention layers [src/open_clip/coca_model.py:117-120]().
- **Task Flexibility**: Supports both `encode_text` (for contrastive loss) and `forward` (for generative loss) [src/open_clip/coca_model.py:122-133]().

Sources: [src/open_clip/coca_model.py:56-111](), [src/open_clip/transformer.py:724-818]()

## 4. Configuration and Building

The factory function `_build_text_tower` orchestrates the creation of text encoders based on the `CLIPTextCfg` dataclass.

### 4.1 CLIPTextCfg Parameters
| Parameter | Description | Source |
| :--- | :--- | :--- |
| `context_length` | Max sequence length (usually 77) | [src/open_clip/model.py:64]() |
| `vocab_size` | Size of the token vocabulary | [src/open_clip/model.py:65]() |
| `width` | Transformer embedding dimension | [src/open_clip/model.py:66]() |
| `heads` | Number of attention heads | [src/open_clip/model.py:67]() |
| `layers` | Number of transformer blocks | [src/open_clip/model.py:68]() |
| `pool_type` | Strategy: `argmax`, `first`, `last`, or `mean` | [src/open_clip/model.py:75]() |

### 4.2 Building Logic
If `hf_model_name` is present in the configuration, the system routes to `HFTextEncoder`. Otherwise, it initializes a native `TextTransformer` [src/open_clip/model.py:174-219]().

Sources: [src/open_clip/model.py:58-85](), [src/open_clip/model.py:174-219]()

## 5. Text Pooling Strategies

The `text_global_pool` function converts the sequence of token embeddings into a single global representation.

- **argmax (Default)**: Extracts the feature at the index of the `<end_of_text>` token. This is the standard OpenAI CLIP approach [src/open_clip/transformer.py:847-850]().
- **first**: Uses the `<start_of_text>` token (index 0) [src/open_clip/transformer.py:843-844]().
- **mean**: Averages all token embeddings (often used in SigLIP or HF models) [src/open_clip/transformer.py:852]().

Sources: [src/open_clip/transformer.py:839-856]()

## 6. Advanced Features

### 6.1 Gradient Checkpointing
To save VRAM during training, text encoders support gradient checkpointing via `set_grad_checkpointing`. This is implemented for both native transformers and CoCa decoders [src/open_clip/transformer.py:917-921](), [src/open_clip/coca_model.py:112-115]().

### 6.2 Precision Handling
The `LayerNormFp32` class is a specialized normalization layer that casts inputs to `float32` before performing normalization, ensuring numerical stability when training with `float16` or `bfloat16` [src/open_clip/transformer.py:14-20]().

### 6.3 QuickGELU
Many CLIP models (including the original OpenAI weights) use `QuickGELU`, an approximation of the GELU activation function: $x \cdot \sigma(1.702 \cdot x)$. While faster on some hardware, it can be more memory-intensive than standard `nn.GELU` [src/open_clip/transformer.py:32-35]().

Sources: [src/open_clip/transformer.py:14-35](), [src/open_clip/model.py:617-644]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/hf_configs.py](src/open_clip/hf_configs.py)
- [src/open_clip/hf_model.py](src/open_clip/hf_model.py)
- [src/open_clip/model_configs/mt5-base-ViT-B-32.json](src/open_clip/model_configs/mt5-base-ViT-B-32.json)
- [src/open_clip/model_configs/mt5-xl-ViT-H-14.json](src/open_clip/model_configs/mt5-xl-ViT-H-14.json)
- [src/open_clip/model_configs/nllb-clip-base.json](src/open_clip/model_configs/nllb-clip-base.json)
- [src/open_clip/model_configs/nllb-clip-large.json](src/open_clip/model_configs/nllb-clip-large.json)
- [src/open_clip/model_configs/roberta-ViT-B-32.json](src/open_clip/model_configs/roberta-ViT-B-32.json)
- [src/open_clip/model_configs/xlm-roberta-base-ViT-B-32.json](src/open_clip/model_configs/xlm-roberta-base-ViT-B-32.json)
- [src/open_clip/model_configs/xlm-roberta-large-ViT-H-14.json](src/open_clip/model_configs/xlm-roberta-large-ViT-H-14.json)
- [tests/test_hf_model.py](tests/test_hf_model.py)

</details>



This page describes how OpenCLIP integrates with Hugging Face's transformer models to enable using pre-trained language models as text encoders in CLIP. This integration allows OpenCLIP to leverage a wide range of advanced language models, including multilingual ones like XLM-RoBERTa and NLLB, expanding CLIP's capabilities beyond the standard transformer architecture.

For information about the standard text encoders in CLIP, see [Text Encoders](#2.4).

## Architecture Overview

The Hugging Face integration adds flexibility to the OpenCLIP architecture by allowing the text tower to use any compatible Hugging Face transformer model.

### Natural Language Space to Code Entity Space: Model Flow

```mermaid
flowchart TD
    subgraph "OpenCLIP with Hugging Face Integration"
        Input["Text Input IDs"] --> HFTextEncoder["HFTextEncoder (hf_model.py)"]
        
        subgraph "HFTextEncoder Internal Components"
            HFTransformer["self.transformer (AutoModel)"]
            Pooler["self.pooler (_POOLERS)"]
            Projection["self.proj (nn.Linear/nn.Sequential)"]
            
            HFTransformer -->|"BaseModelOutput"| Pooler
            Pooler -->|"pooled_out"| Projection
        end
        
        Projection -->|"projected"| TextEmbedding["Text Embedding"]
    end
```

Sources: [src/open_clip/hf_model.py:96-169]()

## HFTextEncoder Implementation

The core of the Hugging Face integration is the `HFTextEncoder` class [src/open_clip/hf_model.py:96](). This class wraps a Hugging Face transformer model and adapts it to function as a text encoder within CLIP.

### Natural Language Space to Code Entity Space: Pooling Hierarchy

```mermaid
classDiagram
    class HFTextEncoder {
        +model_name_or_path: str
        +output_dim: int
        +config: PretrainedConfig
        +pooler_type: str
        +proj_type: str
        +transformer: nn.Module
        +pooler: nn.Module
        +proj: nn.Module
        +forward(x: Tensor)
        +lock(unlocked_layers: int, freeze_layer_norm: bool)
    }
    
    class _POOLERS {
        <<map>>
        "mean_pooler": MeanPooler
        "max_pooler": MaxPooler
        "cls_pooler": ClsPooler
        "cls_last_hidden_state_pooler": ClsLastHiddenStatePooler
    }
    
    HFTextEncoder --> _POOLERS : selects via pooler_type
```

Sources: [src/open_clip/hf_model.py:36-93](), [src/open_clip/hf_model.py:96-169]()

### Initialization

The `HFTextEncoder` is initialized with parameters that define how the Hugging Face model is loaded and transformed into a CLIP-compatible tower:

- **model_name_or_path**: Identifier for the Hugging Face model to use [src/open_clip/hf_model.py:101]().
- **output_dim**: Dimension of the final joint embedding space [src/open_clip/hf_model.py:102]().
- **pooler_type**: Strategy for reducing sequence tokens to a single vector [src/open_clip/hf_model.py:104]().
- **proj_type**: Type of projection layer (`linear` or `mlp`) to match `output_dim` [src/open_clip/hf_model.py:105]().
- **pretrained**: If `True`, loads weights from HF Hub; if `False`, initializes from config [src/open_clip/hf_model.py:106]().

Sources: [src/open_clip/hf_model.py:99-108]()

### Pooling Strategies

OpenCLIP provides specialized poolers registered via the `@register_pooler` decorator [src/open_clip/hf_model.py:39]():

| Pooler Type | Description | Implementation |
|-------------|-------------|----------------|
| `mean_pooler` | Averages token embeddings over sequence length, respecting the attention mask. | [src/open_clip/hf_model.py:45-51]() |
| `max_pooler` | Takes maximum value for each dimension across the sequence. | [src/open_clip/hf_model.py:54-60]() |
| `cls_pooler` | Uses `pooler_output` if available, otherwise falls back to the `[CLS]` token. | [src/open_clip/hf_model.py:63-79]() |
| `cls_last_hidden_state_pooler` | Specifically targets the first token (index 0) of the last hidden state. | [src/open_clip/hf_model.py:82-93]() |

Sources: [src/open_clip/hf_model.py:36-93]()

### Projection Types

After pooling, the embedding is projected to the CLIP `embed_dim` [src/open_clip/hf_model.py:140-151]():

- **linear**: A single `nn.Linear` layer without bias [src/open_clip/hf_model.py:143-144]().
- **mlp**: A two-layer sequence (`Linear` -> `GELU` -> `Linear`) [src/open_clip/hf_model.py:145-151]().
- **Identity**: Used if the model's internal width already matches the target `output_dim` [src/open_clip/hf_model.py:141-142]().

Sources: [src/open_clip/hf_model.py:141-151]()

## Supported Model Architectures

OpenCLIP maps Hugging Face `model_type` attributes to internal configuration keys using `arch_dict` in `hf_configs.py` [src/open_clip/hf_configs.py:2]().

| Model Type | Width Config Key | Layer Attribute | Default Pooler |
|------------|------------------|-----------------|----------------|
| `roberta` | `hidden_size` | `layer` | `mean_pooler` |
| `xlm-roberta` | `hidden_size` | `layer` | `mean_pooler` |
| `mt5` | `d_model` | `block` | `mean_pooler` |
| `bert` | `hidden_size` | N/A | `cls_pooler` |
| `m2m_100` | `d_model` | N/A | `cls_pooler` |

Sources: [src/open_clip/hf_configs.py:1-67]()

## Model Configuration Examples

### RoBERTa with ViT-B/32
Configures a standard RoBERTa base model using mean pooling.
Sources: [src/open_clip/model_configs/roberta-ViT-B-32.json:1-15]()

### NLLB-CLIP (Multilingual)
Configures the "No Language Left Behind" model with a linear projection and CLS pooling.
Sources: [src/open_clip/model_configs/nllb-clip-base.json:1-15](), [src/open_clip/model_configs/nllb-clip-large.json:1-16]()

### MT5-base
Uses the encoder portion of the MT5 model with mean pooling.
Sources: [src/open_clip/model_configs/mt5-base-ViT-B-32.json:1-15]()

## Internals and Implementation Details

### Forward Pass Logic
The `forward` method in `HFTextEncoder` handles the following data flow:
1. **Masking**: Generates an `attn_mask` by comparing input tokens to `self.config.pad_token_id` [src/open_clip/hf_model.py:154]().
2. **Transformer**: Calls `self.transformer(input_ids=x, attention_mask=attn_mask)` [src/open_clip/hf_model.py:155]().
3. **Pooling**: Passes the transformer output and mask to the selected `self.pooler` [src/open_clip/hf_model.py:156]().
4. **Projection**: Applies `self.proj` to the pooled output [src/open_clip/hf_model.py:157]().
5. **Token Output**: If `output_tokens` is True, it extracts individual token embeddings, excluding the CLS token if `ClsPooler` was used [src/open_clip/hf_model.py:159-167]().

Sources: [src/open_clip/hf_model.py:153-168]()

### Layer Freezing (lock)
The `lock` method allows for partial freezing of the text tower [src/open_clip/hf_model.py:170]():
- If `unlocked_layers` is 0, the entire transformer is frozen [src/open_clip/hf_model.py:171-174]().
- Otherwise, it identifies the `layer_list` using the architecture-specific `layer_attr` from `arch_dict` [src/open_clip/hf_model.py:177]().
- It freezes the embeddings and all layers except the last `unlocked_layers` [src/open_clip/hf_model.py:179-185]().
- `freeze_layer_norm` can be set to `False` to keep LayerNorm parameters trainable even in frozen layers [src/open_clip/hf_model.py:173, 185]().

Sources: [src/open_clip/hf_model.py:170-186]()

### Memory Optimization
`set_grad_checkpointing` calls the underlying Hugging Face `gradient_checkpointing_enable()` method to save VRAM during training [src/open_clip/hf_model.py:187-189]().

Sources: [src/open_clip/hf_model.py:187-189]()

## Usage and Testing
The integration is verified via `test_hf_model.py`, which checks that various poolers return the correct shapes and that the `HFTextEncoder` correctly initializes and processes inputs for models like `roberta-tiny`, `xlm-roberta-base`, and `google/mt5-base`.

Sources: [tests/test_hf_model.py:9-31]()

---

# Page: Using Pretrained Models

# Using Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/LOW_ACC.md](docs/LOW_ACC.md)
- [docs/PRETRAINED.md](docs/PRETRAINED.md)
- [docs/model_profile.csv](docs/model_profile.csv)
- [docs/openclip_classification_results.csv](docs/openclip_classification_results.csv)
- [docs/openclip_multilingual_retrieval_results.csv](docs/openclip_multilingual_retrieval_results.csv)
- [docs/openclip_results.csv](docs/openclip_results.csv)
- [docs/openclip_retrieval_results.csv](docs/openclip_retrieval_results.csv)
- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/model_configs/ViT-H-14-378-quickgelu.json](src/open_clip/model_configs/ViT-H-14-378-quickgelu.json)
- [src/open_clip/model_configs/nllb-clip-base-siglip.json](src/open_clip/model_configs/nllb-clip-base-siglip.json)
- [src/open_clip/model_configs/nllb-clip-large-siglip.json](src/open_clip/model_configs/nllb-clip-large-siglip.json)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)

</details>



This page provides a high-level guide on how to discover, load, and utilize the extensive library of pretrained models in OpenCLIP. It serves as a central hub for understanding the model registry, inference workflows, and performance characteristics.

## Overview of Pretrained Models

OpenCLIP provides access to hundreds of pretrained model checkpoints. These include original OpenAI weights, models trained by the OpenCLIP team on datasets like LAION-400M, LAION-2B, and DataComp-1B, as well as state-of-the-art architectures like SigLIP2, EVA, and MobileCLIP.

For a comprehensive listing of all available architectures and their specific pretrained tags, see **[Available Pretrained Models](#3.1)**.

## Model Loading Workflow

The core of the OpenCLIP inference API is the factory system. This system handles everything from fetching configuration files to downloading weights and setting up the appropriate image transformation pipeline.

### Core Loading Functions
*   `create_model_and_transforms`: The standard entry point that returns the model and both training/validation preprocessing functions [src/open_clip/factory.py:472-533]().
*   `create_model_from_pretrained`: A convenience wrapper optimized for inference that returns the model and a single evaluation transform [src/open_clip/factory.py:536-586]().
*   `get_tokenizer`: Retrieves the correct tokenizer (Simple, HF-based, or SigLIP) associated with a specific model architecture [src/open_clip/factory.py:434-469]().

### Natural Language to Code Entity Space: Loading

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        ModelArch["Model Architecture"]
        Weights["Pretrained Weights"]
        Preproc["Preprocessing"]
    end

    subgraph "Code Entity Space (src/open_clip/factory.py)"
        MName["model_name (str)"]
        PTag["pretrained (str)"]
        CMAT["create_model_and_transforms()"]
        CMFP["create_model_from_pretrained()"]
        GMC["get_model_config()"]
    end

    ModelArch --> MName
    Weights --> PTag
    MName --> CMAT
    PTag --> CMAT
    CMAT --> GMC
    GMC --> MConfig["_MODEL_CONFIGS (dict)"]
    CMAT --> CMFP
```
Sources: [src/open_clip/factory.py:27-55](), [src/open_clip/factory.py:472-586]()

For technical details on precision modes (`fp16`, `bf16`), device mapping, and loading from local directories vs. Hugging Face Hub, see **[Loading and Inference](#3.2)**.

## Inference and Usage

Once loaded, OpenCLIP models are typically used to extract features from images and text to compute similarity scores or perform zero-shot classification.

### Feature Extraction Process
1.  **Image Path**: Images are passed through `preprocess_val` and then `model.encode_image()`.
2.  **Text Path**: Text strings are tokenized using `tokenize()` and then passed to `model.encode_text()`.
3.  **Similarity**: Features are usually L2-normalized before computing the dot product to get cosine similarity.

### System Architecture: Feature Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "factory.py"
    participant Model as "model.py (CLIP/CustomTextCLIP)"
    participant Transform as "transform.py"

    User->>Factory: create_model_and_transforms(model_name, pretrained)
    Factory-->>User: model, preprocess_val
    
    User->>Transform: preprocess_val(PIL_Image)
    Transform-->>User: Image_Tensor
    
    User->>Model: model.encode_image(Image_Tensor)
    Model-->>User: image_features
    
    User->>Model: model.encode_text(token_ids)
    Model-->>User: text_features
```
Sources: [src/open_clip/factory.py:472-533](), [src/open_clip/model.py:456-491](), [src/open_clip/transform.py:160-201]()

## Performance and Benchmarks

The OpenCLIP repository maintains detailed logs of model performance across 38+ datasets, including ImageNet-1k zero-shot accuracy, retrieval metrics (Recall@K), and robustness benchmarks.

*   **ViT-L/14 (DataComp-1B)**: 79.2% ImageNet zero-shot [README.md:51-51]().
*   **ViT-gopt-16-SigLIP2-384**: 85.0% ImageNet zero-shot [README.md:63-63]().
*   **PE-Core-bigG-14-448**: 85.4% ImageNet zero-shot [README.md:64-64]().

For a full breakdown of GFLOPs, parameter counts, and detailed benchmark results, see **[Model Performance](#3.3)**.

## Child Pages

| Page | Description |
|------|-------------|
| **[Available Pretrained Models](#3.1)** | Comprehensive listing of available pretrained models, registries, and families (ViT, SigLIP2, EVA, etc.). |
| **[Loading and Inference](#3.2)** | Technical guide to loading models, weight conversion, and performing inference. |
| **[Model Performance](#3.3)** | Performance metrics, zero-shot results, and model profiles (GFLOPs/Params). |

Sources: [README.md:42-64](), [docs/PRETRAINED.md:1-13](), [docs/openclip_results.csv:1-10]()

---

# Page: Available Pretrained Models

# Available Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/LOW_ACC.md](docs/LOW_ACC.md)
- [docs/PRETRAINED.md](docs/PRETRAINED.md)
- [docs/datacomp_models.md](docs/datacomp_models.md)
- [docs/model_profile.csv](docs/model_profile.csv)
- [docs/openclip_classification_results.csv](docs/openclip_classification_results.csv)
- [docs/openclip_multilingual_retrieval_results.csv](docs/openclip_multilingual_retrieval_results.csv)
- [docs/openclip_results.csv](docs/openclip_results.csv)
- [docs/openclip_retrieval_results.csv](docs/openclip_retrieval_results.csv)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/model_configs/PE-Core-bigG-14-448.json](src/open_clip/model_configs/PE-Core-bigG-14-448.json)
- [src/open_clip/model_configs/ViT-H-14-378-quickgelu.json](src/open_clip/model_configs/ViT-H-14-378-quickgelu.json)
- [src/open_clip/model_configs/ViT-H-14-worldwide-378.json](src/open_clip/model_configs/ViT-H-14-worldwide-378.json)
- [src/open_clip/model_configs/ViT-H-14-worldwide-quickgelu.json](src/open_clip/model_configs/ViT-H-14-worldwide-quickgelu.json)
- [src/open_clip/model_configs/ViT-H-14-worldwide.json](src/open_clip/model_configs/ViT-H-14-worldwide.json)
- [src/open_clip/model_configs/ViT-L-14-worldwide-quickgelu.json](src/open_clip/model_configs/ViT-L-14-worldwide-quickgelu.json)
- [src/open_clip/model_configs/ViT-L-14-worldwide.json](src/open_clip/model_configs/ViT-L-14-worldwide.json)
- [src/open_clip/model_configs/ViT-L-16-SigLIP2-512.json](src/open_clip/model_configs/ViT-L-16-SigLIP2-512.json)
- [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2-378.json](src/open_clip/model_configs/ViT-SO400M-14-SigLIP2-378.json)
- [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json](src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json)
- [src/open_clip/model_configs/ViT-SO400M-16-SigLIP2-256.json](src/open_clip/model_configs/ViT-SO400M-16-SigLIP2-256.json)
- [src/open_clip/model_configs/ViT-bigG-14-worldwide-378.json](src/open_clip/model_configs/ViT-bigG-14-worldwide-378.json)
- [src/open_clip/model_configs/ViT-bigG-14-worldwide.json](src/open_clip/model_configs/ViT-bigG-14-worldwide.json)
- [src/open_clip/model_configs/nllb-clip-base-siglip.json](src/open_clip/model_configs/nllb-clip-base-siglip.json)
- [src/open_clip/model_configs/nllb-clip-large-siglip.json](src/open_clip/model_configs/nllb-clip-large-siglip.json)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)

</details>



This page provides a comprehensive overview of the pretrained models available in OpenCLIP. It covers the various model architectures, training datasets, and configuration schemas. For information on how to load and use these models for inference, see [3.2 Loading and Inference]().

## Model Collection Overview

OpenCLIP offers a diverse collection of pretrained models spanning multiple architectures, sizes, and training datasets. These models are organized by architecture type and training source in the `PRETRAINED_REGISTRY`.

```mermaid
flowchart TD
    subgraph ModelTypes["OpenCLIP Pretrained Model Types"]
        VisionTransformer["Vision Transformer Models"]
        ResNet["ResNet Models"]
        ConvNext["ConvNeXt Models"]
        SpecializedModels["Specialized Models"]
    end
    
    subgraph VisionTransformer
        VitB32["ViT-B/32"] --> OpenAIVitB32["OpenAI"]
        VitB32 --> LAION400MVitB32["LAION-400M"]
        VitB32 --> DataCompVitB32["DataComp-1B"]
        
        VitL14["ViT-L/14"] --> OpenAIVitL14["OpenAI"]
        VitL14 --> DFNVitL14["DFN-2B/5B"]
        VitL14 --> DataCompVitL14["DataComp-1B"]
        
        VitH14["ViT-H/14"] --> LAION2BVitH14["LAION-2B"]
        VitH14 --> DFNVitH14["DFN-5B"]
        
        VitBigG14["ViT-bigG/14"] --> LAION2BVitBigG14["LAION-2B"]
    end
    
    subgraph SpecializedModels
        SigLIP2["SigLIP2 Models"]
        PECore["PE-Core Models"]
        ViTamin["ViTamin Models"]
        MobileCLIP["MobileCLIP Models"]
        EVA["EVA Models"]
        CLIPA["CLIPA Models"]
        Worldwide["Worldwide Multilingual"]
    end
```

Sources: [src/open_clip/pretrained.py:118-649](), [README.md:42-64]()

## Model Configuration System

In OpenCLIP, pretrained models are organized with a hierarchical configuration system. The `PRETRAINED_REGISTRY` in `src/open_clip/pretrained.py` maps model architecture names to a dictionary of pretrained tags and their specific configurations.

### Configuration Schemas
Pretrained configurations are created using helper functions that set defaults for normalization, interpolation, and resize modes:

| Helper | Purpose | Mean | Std | Resize Mode |
|--------|---------|------|-----|-------------|
| `_pcfg` | OpenAI / OpenCLIP defaults | OpenAI | OpenAI | shortest |
| `_slpcfg` | SigLIP / SigLIP2 defaults | Inception | Inception | squash |
| `_apcfg` | CLIPA defaults | ImageNet | ImageNet | squash |
| `_mccfg` | MobileCLIP defaults | (0,0,0) | (1,1,1) | shortest |
| `_pecfg` | PE-Core defaults | (0.5,0.5,0.5) | (0.5,0.5,0.5) | squash |

Sources: [src/open_clip/pretrained.py:40-115](), [src/open_clip/pretrained.py:651-688]()

## Model Architecture Families

### SigLIP2 and SigLIP
SigLIP (Sigmoid Loss for Language Image Pre-Training) models use a sigmoid-based loss instead of the standard softmax-based contrastive loss. SigLIP2 extends this with multilingual support and improved training recipes.

*   **Models**: `ViT-SO400M-16-SigLIP2-384`, `ViT-gopt-16-SigLIP2-384`, `ViT-L-16-SigLIP2-256`.
*   **Characteristics**: Often use `canonicalize` cleaning for text and `squash` resize for images.

Sources: [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json:1-33](), [README.md:55-63]()

### PE-Core (Positional Embedding Core)
The latest state-of-the-art models in the registry, achieving high ImageNet zero-shot accuracy.

*   **Models**: `PE-Core-L-14-336`, `PE-Core-bigG-14-448`.
*   **Performance**: `PE-Core-bigG-14-448` reaches 85.4% ImageNet zero-shot.

Sources: [src/open_clip/model_configs/PE-Core-bigG-14-448.json:1-10](), [README.md:60-64]()

### Multilingual and Worldwide Models
These models are designed for global applications, often utilizing multilingual text encoders like NLLB or XLM-RoBERTa.

*   **Worldwide Family**: `ViT-bigG-14-worldwide`, `ViT-H-14-worldwide`, `ViT-L-14-worldwide`.
*   **NLLB Integration**: `nllb-clip-base-siglip`, `nllb-clip-large-siglip`.
*   **Tokenizer**: Often uses `HFTokenizer` with multilingual vocabularies.

Sources: [src/open_clip/model_configs/ViT-bigG-14-worldwide.json:1-10](), [src/open_clip/model_configs/nllb-clip-base-siglip.json:1-10](), [docs/openclip_multilingual_retrieval_results.csv:1-20]()

### DFN (Data Filtering Networks)
Models trained using the Data Filtering Network approach, which utilizes high-quality filtered subsets of massive datasets like DFN-2B and DFN-5B.

*   **Top Performers**: `ViT-H-14-378-quickgelu` (84.4% IN-1k), `ViT-L-14-quickgelu` (81.4% IN-1k).

Sources: [README.md:56-62](), [docs/openclip_results.csv:2-3]()

## Model Performance Benchmarks

OpenCLIP models are evaluated across 38 datasets. The following table summarizes top-tier performance from `docs/openclip_results.csv`.

| Model Name | Pretrained | Params (M) | GFLOPs | ImageNet 1k |
|------------|------------|------------|--------|-------------|
| PE-Core-bigG-14-448 | metaclip_5p4b | 2541.2 | 4141.6 | 85.4% |
| ViT-gopt-16-SigLIP2-384 | webli | 1004.8 | 832.1 | 85.0% |
| ViT-H-14-378-quickgelu | dfn5b | 986.7 | 1054.1 | 84.4% |
| ViT-SO400M-16-SigLIP2-384 | webli | 878.5 | 553.9 | 84.1% |
| ViT-bigG-14 | laion2b_s39b | 2539.6 | 1065.4 | 80.1% |

Sources: [docs/openclip_results.csv:1-65](), [docs/model_profile.csv:1-85]()

## Model Loading and Weight Conversion

OpenCLIP supports loading weights from various sources including official OpenAI releases, LAION checkpoints, and Google `big_vision` `.npz` files.

### The Loading Pipeline
The `create_model_from_pretrained` function in `src/open_clip/factory.py` orchestrates the loading process.

```mermaid
flowchart TD
    A["create_model_from_pretrained(model_name, pretrained)"] --> B{"Is 'openai'?"}
    B -- Yes --> C["Route to HF Hub (timm/*_clip.openai)"]
    B -- No --> D{"In PRETRAINED_REGISTRY?"}
    D -- Yes --> E["Download from URL or HF Hub"]
    E --> F["Load State Dict"]
    F --> G{"Is SigLIP .npz?"}
    G -- Yes --> H["load_big_vision_weights()"]
    G -- No --> I["model.load_state_dict()"]
    I --> J["Return Model + Transforms"]
```

### Weight Conversion Functions
*   **`load_big_vision_weights`**: Found in `src/open_clip/convert.py`, this function converts JAX/Flax weights from Google's `big_vision` repository into OpenCLIP-compatible PyTorch tensors. It handles complex remapping of Attention and MLP layers. [src/open_clip/convert.py:13-114]()

Sources: [src/open_clip/factory.py:376-430](), [src/open_clip/convert.py:1-134](), [README.md:22]()

## Hugging Face Hub Integration

OpenCLIP provides utilities to push models and tokenizers to the Hugging Face Hub, ensuring reproducibility and easy sharing.

### `push_to_hf_hub`
This function [src/open_clip/push_to_hf_hub.py:85-153]() performs the following:
1.  **Saves Config**: Serializes `model_cfg` and `preprocess_cfg` into `open_clip_config.json`. [src/open_clip/push_to_hf_hub.py:35-56]()
2.  **Saves Weights**: Exports model state dict in both `.pt` and `.safetensors` formats. [src/open_clip/push_to_hf_hub.py:71-78]()
3.  **Saves Tokenizer**: Calls `tokenizer.save_pretrained()`. [src/open_clip/push_to_hf_hub.py:79-79]()
4.  **Generates Model Card**: Creates a `README.md` with relevant tags and zero-shot results. [src/open_clip/push_to_hf_hub.py:209-240]()

Sources: [src/open_clip/push_to_hf_hub.py:1-240]()

---

# Page: Loading and Inference

# Loading and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)
- [src/open_clip/transform.py](src/open_clip/transform.py)
- [tests/test_download_pretrained.py](tests/test_download_pretrained.py)
- [tests/test_inference.py](tests/test_inference.py)
- [tests/util_test.py](tests/util_test.py)
- [tutorials/int8_tutorial.ipynb](tutorials/int8_tutorial.ipynb)

</details>



This page explains how to load pretrained OpenCLIP models and use them for inference. It covers the model loading workflow, handling of pretrained weights, text tokenization, image preprocessing, and performing inference operations like encoding images, encoding text, and computing similarity.

## Model Loading Workflow

OpenCLIP provides several functions for loading models with varying levels of convenience and customization. The factory methods handle model instantiation, weight loading, and preprocessing setup.

### Natural Language Space to Code Entity Space: Loading Pipeline
The following diagram maps the high-level loading request to the specific functions and registry lookups in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    Req["'Load ViT-B-32 with LAION weights'"]
    end

    subgraph "Code Entity Space (src/open_clip/factory.py)"
    Factory["create_model_from_pretrained()"]
    ConfigLookup["get_model_config()"]
    Registry["_MODEL_CONFIGS"]
    Loader["load_checkpoint()"]
    end

    Req --> Factory
    Factory --> ConfigLookup
    ConfigLookup --> Registry
    Factory --> Loader
    Loader --> ModelInstance["CLIP / CustomTextCLIP / CoCa"]
```
Sources: [src/open_clip/factory.py:27-55](), [src/open_clip/factory.py:137-153](), [src/open_clip/factory.py:176-221](), [src/open_clip/factory.py:536-586]()

### Loading Functions

OpenCLIP provides three main functions for loading models:

| Function | Purpose | Returns |
|----------|---------|---------|
| `create_model_from_pretrained()` | High-level: loads model weights and evaluation transforms. | `model, preprocess` |
| `create_model_and_transforms()` | Standard: loads model and both training/evaluation transforms. | `model, preprocess_train, preprocess_val` |
| `create_model()` | Low-level: architecture initialization with manual weight loading options. | `model` |

Sources: [src/open_clip/factory.py:224-430](), [src/open_clip/factory.py:472-533](), [src/open_clip/factory.py:536-586]()

### Model Name Schemas
OpenCLIP supports loading models from local directories or the Hugging Face Hub using specific prefixes:
- **`hf-hub:`**: Loads config and weights from a Hugging Face repository (e.g., `hf-hub:laion/CLIP-ViT-B-32-DataComp.XL-s13B-b90K`). [src/open_clip/factory.py:106-113]()
- **`local-dir:`**: Loads from a local directory containing `open_clip_config.json`. [src/open_clip/factory.py:94-103]()

## Weight Loading and Conversion

The loading process includes weight downloading, state dict conversion, and structural adjustments (like resizing position embeddings).

### Weight Conversion Flow
The system can ingest weights from various sources, including OpenAI's original JIT archives, Hugging Face Hub, and Google's `big_vision` (SigLIP) `.npz` files.

```mermaid
flowchart TD
    File["Checkpoint File (.pt, .safetensors, .npz)"] --> Load["load_state_dict()"]
    Load --> CheckType{File Extension?}
    
    CheckType --> |".npz / .npy"| BigVision["load_big_vision_weights()"]
    CheckType --> |".safetensors"| Safe["safetensors.torch.load_file()"]
    CheckType --> |".pt / .pth"| Torch["torch.load()"]
    
    Safe --> Conv["convert_state_dict()"]
    Torch --> Conv
    
    Conv --> Resize["resize_pos_embed()"]
    Resize --> Final["model.load_state_dict()"]
```
Sources: [src/open_clip/factory.py:155-173](), [src/open_clip/factory.py:176-221](), [src/open_clip/convert.py:13-114](), [src/open_clip/model.py:15-17]()

### Key Loading Features
- **Big Vision Support**: `load_big_vision_weights` handles the conversion of JAX-style weights from SigLIP models into the PyTorch `CustomTextCLIP` structure. [src/open_clip/convert.py:13-18]()
- **Safe Loading**: All `torch.load` calls now default to `weights_only=True` to mitigate arbitrary code execution risks. [README.md:27-27](), [src/open_clip/factory.py:155-173]()
- **Position Embedding Resizing**: If the loaded weights have a different resolution than the model config, `resize_pos_embed` (for vision) and `resize_text_pos_embed` (for text) are called automatically. [src/open_clip/factory.py:16-17](), [src/open_clip/factory.py:207-210]()

## Tokenization and Image Preprocessing

### Text Tokenization
OpenCLIP maps model architectures to specific tokenizers via `get_tokenizer()`.

| Tokenizer Class | Usage |
|-----------------|-------|
| `SimpleTokenizer` | Standard CLIP BPE tokenizer (OpenAI style). [src/open_clip/tokenizer.py:133-171]() |
| `HFTokenizer` | Wrapper for Hugging Face `transformers` tokenizers, used for multilingual models like XLM-RoBERTa. [src/open_clip/tokenizer.py:403-431]() |
| `SigLipTokenizer` | Specialized tokenizer for SigLIP models. [src/open_clip/tokenizer.py:464-489]() |

Sources: [src/open_clip/factory.py:23-23](), [src/open_clip/factory.py:94-146]()

### Image Preprocessing
The `image_transform` and `image_transform_v2` functions generate the pipeline based on a `PreprocessCfg`.

- **Mean/Std**: Defaults to `OPENAI_DATASET_MEAN` and `OPENAI_DATASET_STD`. [src/open_clip/constants.py:4-4](), [src/open_clip/transform.py:18-25]()
- **Resize Mode**: Supports `shortest` (standard CLIP) or `squash` (common in SigLIP/SigLIP2). [src/open_clip/transform.py:24-24](), [src/open_clip/pretrained.py:61-61]()

## Performing Inference

### Encoding and Similarity
Inference typically involves encoding images and text into a shared embedding space and computing their cosine similarity.

```python
import torch
import open_clip
from PIL import Image

# 1. Load model and transform
model, _, preprocess = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
tokenizer = open_clip.get_tokenizer('ViT-B-32')

# 2. Prepare inputs
image = preprocess(Image.open("dog.jpg")).unsqueeze(0)
text = tokenizer(["a dog", "a cat"])

# 3. Inference
with torch.no_grad(), torch.cuda.amp.autocast():
    image_features = model.encode_image(image)
    text_features = model.encode_text(text)
    
    # Normalize features for similarity calculation
    image_features /= image_features.norm(dim=-1, keepdim=True)
    text_features /= text_features.norm(dim=-1, keepdim=True)

    text_probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)
```
Sources: [tests/util_test.py:24-40](), [tests/test_download_pretrained.py:103-111]()

### Model Output Formats
The `CLIP.forward()` method can return either a tuple or a dictionary depending on the `output_dict` attribute.
- **Tuple (Default)**: `(image_features, text_features, logit_scale)`
- **Dictionary**: `{"image_features": ..., "text_features": ..., "logit_scale": ...}`

Sources: [tests/test_inference.py:92-101]()

## Advanced Options

### Precision and Dtypes
OpenCLIP supports multiple precision modes, which are handled by `get_cast_dtype` and `get_input_dtype`.
- **`fp16` / `bf16`**: Mixed precision where the backbone may be cast while some operations remain in `fp32`. [src/open_clip/model.py:117-123]()
- **`pure_fp16` / `pure_bf16`**: The entire model is converted using `convert_weights_to_lp`. [src/open_clip/model.py:16-17]()

### Model Export
Models and tokenizers can be pushed to the Hugging Face Hub using `push_to_hf_hub`. This function saves the `state_dict` (as `.pt` or `.safetensors`), the tokenizer configuration, and a generated `open_clip_config.json`. [src/open_clip/push_to_hf_hub.py:85-153]()

Sources: [src/open_clip/push_to_hf_hub.py:35-56](), [src/open_clip/push_to_hf_hub.py:58-83]()

---

# Page: Model Performance

# Model Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LOW_ACC.md](docs/LOW_ACC.md)
- [docs/PRETRAINED.md](docs/PRETRAINED.md)
- [docs/model_profile.csv](docs/model_profile.csv)
- [docs/openclip_classification_results.csv](docs/openclip_classification_results.csv)
- [docs/openclip_multilingual_retrieval_results.csv](docs/openclip_multilingual_retrieval_results.csv)
- [docs/openclip_results.csv](docs/openclip_results.csv)
- [docs/openclip_retrieval_results.csv](docs/openclip_retrieval_results.csv)
- [src/open_clip/model_configs/ViT-H-14-378-quickgelu.json](src/open_clip/model_configs/ViT-H-14-378-quickgelu.json)
- [src/open_clip/model_configs/nllb-clip-base-siglip.json](src/open_clip/model_configs/nllb-clip-base-siglip.json)
- [src/open_clip/model_configs/nllb-clip-large-siglip.json](src/open_clip/model_configs/nllb-clip-large-siglip.json)
- [src/open_clip/zero_shot_classifier.py](src/open_clip/zero_shot_classifier.py)
- [src/open_clip/zero_shot_metadata.py](src/open_clip/zero_shot_metadata.py)
- [src/open_clip_train/zero_shot.py](src/open_clip_train/zero_shot.py)

</details>



This page provides a comprehensive overview of OpenCLIP model performance across different architectures, sizes, and training datasets. It focuses on zero-shot evaluation metrics for classification and retrieval tasks, allowing developers to make informed decisions when selecting pretrained models.

For information about how to load and use these models for inference, see [Loading and Inference](#3.2).

## Performance Evaluation Methodology

OpenCLIP evaluates models on a suite of 38 datasets in a zero-shot setting (without fine-tuning), following the methodology established by [Gadre et al., 2023](https://arxiv.org/abs/2304.14108) [docs/PRETRAINED.md:3-3]().

The evaluation pipeline is implemented in `open_clip_train/zero_shot.py` [src/open_clip_train/zero_shot.py:92-164](). The process involves:
1. **Classifier Construction**: Building a zero-shot classifier by embedding class names (e.g., from `IMAGENET_CLASSNAMES` [src/open_clip/zero_shot_metadata.py:99-138]()) using text templates (e.g., `OPENAI_IMAGENET_TEMPLATES` [src/open_clip/zero_shot_metadata.py:2-83]()).
2. **Batched Processing**: The function `build_zero_shot_classifier` [src/open_clip/zero_shot_classifier.py:20-73]() iterates over class names in batches to generate weight vectors for each class.
3. **Inference**: Images are passed through the vision encoder, and the resulting features are multiplied by the classifier weights to produce logits [src/open_clip_train/zero_shot.py:65-66]().
4. **Metric Calculation**: Accuracy is calculated using the `accuracy` function [src/open_clip_train/zero_shot.py:15-18](), typically reporting Top-1 and Top-5 results.

Sources: `docs/PRETRAINED.md`, `src/open_clip_train/zero_shot.py`, `src/open_clip/zero_shot_classifier.py`, `src/open_clip/zero_shot_metadata.py`

## Model Architecture and Size Comparison

The repository tracks detailed profiles for supported architectures, including parameter counts and GFLOPs [docs/model_profile.csv:1-86]().

### Natural Language Space to Code Entity Space: Evaluation
```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        ZSE["zero_shot_eval"]
        BZSC["build_zero_shot_classifier"]
        RZSC["run_zero_shot_classifier"]
        ACC["accuracy"]
    end

    subgraph "Metadata & Constants"
        ICN["IMAGENET_CLASSNAMES"]
        OIT["OPENAI_IMAGENET_TEMPLATES"]
    end

    ZSE -->|Calls| BZSC
    ZSE -->|Calls| RZSC
    BZSC -->|Uses| ICN
    BZSC -->|Uses| OIT
    RZSC -->|Calls| ACC
```
Sources: `src/open_clip_train/zero_shot.py:92-164`(), `src/open_clip/zero_shot_classifier.py:20-73`()

The model size and computational requirements vary significantly across architectures:

| Model Architecture | Parameters (M) | Image Size | FLOPs (B) | Image FLOPs (B) | Text FLOPs (B) |
|-------------------|----------------|------------|-----------|-----------------|----------------|
| ViT-B/32          | 151.28         | 224        | 14.78     | 8.82            | 5.96           |
| ViT-B/16          | 149.62         | 224        | 41.09     | 35.13           | 5.96           |
| ViT-L/14          | 427.62         | 224        | 175.33    | 162.03          | 13.3           |
| ViT-H/14          | 986.11         | 224        | 381.68    | 334.59          | 47.09          |
| ViT-g/14          | 1366.68        | 224        | 581.15    | 534.06          | 47.09          |
| ViT-bigG-14       | 2539.57        | 224        | 1065.36   | 967.5           | 97.86          |

Sources: `docs/model_profile.csv`

## Top Performing Models

Based on zero-shot evaluation across 38 datasets, these models demonstrate the highest overall performance [docs/openclip_results.csv:1-10]():

| Rank | Model | Pretrained Weight Source | Parameters (M) | FLOPs (B) | Average Score | ImageNet |
|------|-------|--------------------------|----------------|-----------|---------------|----------|
| 1 | ViT-H-14-378-quickgelu | dfn5b | 986.71 | 1054.05 | 0.7079 | 0.8437 |
| 2 | ViT-H-14-quickgelu | dfn5b | 986.11 | 381.68 | 0.6961 | 0.8344 |
| 3 | EVA02-E-14-plus | laion2b_s9b_b144k | 5044.89 | 2362.19 | 0.6930 | 0.8201 |
| 4 | ViT-SO400M-14-SigLIP-384 | webli | 877.96 | 723.48 | 0.6921 | 0.8308 |
| 5 | ViT-bigG-14-CLIPA-336 | datacomp1b | 2517.76 | 2271.58 | 0.6842 | 0.8309 |

Sources: `docs/openclip_results.csv`

## Classification Performance

OpenCLIP models are evaluated on a diverse range of classification datasets. The top models consistently achieve >80% on ImageNet-1k zero-shot [docs/openclip_classification_results.csv:2-10]().

### Natural Language Space to Code Entity Space: Model Profiles
```mermaid
graph LR
    subgraph "Model Configuration Space"
        MC["Model Config (JSON)"]
        MP["model_profile.csv"]
    end

    subgraph "Code Implementation"
        CLIP["CLIP Class"]
        VI["visual (VisionTower)"]
        TX["token_embedding (Text)"]
    end

    MC -->|Defines| VI
    MC -->|Defines| TX
    MP -->|Tracks| MC
    CLIP -->|Contains| VI
    CLIP -->|Contains| TX
```
Sources: `src/open_clip/model_configs/nllb-clip-large-siglip.json`(), `docs/model_profile.csv`()

### Performance vs Model Size

The relationship between model size and ImageNet classification performance shows clear scaling trends [docs/LOW_ACC.md:7-9](). Models trained on the LAION-2B dataset show significant improvements over LAION-400M [docs/PRETRAINED.md:67-91]().

| Model | Dataset | ImageNet-1k Top-1 |
|-------|---------|-------------------|
| ViT-B/32 | LAION-400M | 62.96% |
| ViT-B/32 | LAION-2B | 66.6% |
| ViT-L/14 | LAION-2B | 75.3% |
| ViT-H/14 | LAION-2B | 78.0% |
| ViT-g/14 | LAION-2B | 76.6% |

Sources: `docs/PRETRAINED.md`

## Retrieval Performance

Retrieval performance is measured using Recall@K (R@1, R@5, R@10) on Flickr30k and MSCOCO [docs/openclip_retrieval_results.csv:1-25]().

| Rank | Model | Flickr Img→Txt R@1 | MSCOCO Img→Txt R@1 | Average Score |
|------|-------|---------------------|---------------------|---------------|
| 1 | ViT-SO400M-14-SigLIP-384 | 0.8296 | 0.5421 | 0.7721 |
| 2 | ViT-H-14-378-quickgelu | 0.8202 | 0.5564 | 0.7719 |
| 3 | ViT-L-16-SigLIP-384 | 0.8142 | 0.5391 | 0.7642 |

Sources: `docs/openclip_retrieval_results.csv`

## Multilingual Performance

Multilingual models, such as those using XLM-RoBERTa or NLLB encoders, are evaluated on the Crossmodal-3600 benchmark [docs/openclip_multilingual_retrieval_results.csv:1-2]().

The **nllb-clip-large-siglip** model achieves high average performance across multiple languages by utilizing the NLLB-200 distilled 1.3B encoder [src/open_clip/model_configs/nllb-clip-large-siglip.json:13-14]().

Sources: `docs/openclip_multilingual_retrieval_results.csv`, `src/open_clip/model_configs/nllb-clip-large-siglip.json`

## Effective Robustness

A key characteristic of CLIP models is their "effective robustness" - performance on out-of-distribution data (like ImageNet-V2, ImageNet-A, and ImageNet-R) beyond what would be expected based on in-distribution accuracy [docs/LOW_ACC.md:13-22]().

| Model | ImageNet-1k | ImageNet-V2 | ImageNet-A | ImageNet-R |
|-------|-------------|-------------|------------|------------|
| ViT-H-14 (dfn5b) | 0.8437 | 0.7833 | 0.7964 | 0.9376 |
| ViT-SO400M (webli) | 0.8308 | 0.7717 | 0.8247 | 0.9575 |
| ViT-bigG-14 (CLIPA) | 0.8309 | 0.7726 | 0.8599 | 0.9535 |

Sources: `docs/openclip_results.csv`, `docs/LOW_ACC.md`

## Performance Scaling Laws

OpenCLIP models follow reliable scaling laws. Performance increases steadily with the number of training samples and does not saturate at current scales [docs/LOW_ACC.md:1-9](). This behavior allows for studying CLIP's robustness even with smaller-scale compute by observing trends that hold true for larger models [docs/LOW_ACC.md:27-31]().

Sources: `docs/LOW_ACC.md`

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/task/__init__.py](src/open_clip/task/__init__.py)
- [src/open_clip/task/checkpoint.py](src/open_clip/task/checkpoint.py)
- [src/open_clip/task/clip_task.py](src/open_clip/task/clip_task.py)
- [src/open_clip/task/coca_task.py](src/open_clip/task/coca_task.py)
- [src/open_clip/task/distill_task.py](src/open_clip/task/distill_task.py)
- [src/open_clip_train/distributed.py](src/open_clip_train/distributed.py)
- [src/open_clip_train/main.py](src/open_clip_train/main.py)
- [src/open_clip_train/params.py](src/open_clip_train/params.py)
- [src/open_clip_train/profiler.py](src/open_clip_train/profiler.py)
- [src/open_clip_train/train.py](src/open_clip_train/train.py)

</details>



This document provides a high-level overview of the OpenCLIP training system, explaining how to train CLIP models from scratch or fine-tune pretrained models. The training architecture is built around the `TrainingTask` abstraction, which encapsulates models, loss functions, and optimization logic.

## Overview of the Training System

The OpenCLIP training system is a flexible framework for training CLIP models across various hardware configurations. It is orchestrated by `main.py` [src/open_clip_train/main.py:73-535](), which handles environment initialization, model creation via `create_model_and_transforms` [src/open_clip_train/main.py:28](), and the execution of the training loop.

Key capabilities include:
- **Distributed Training**: Support for DDP and FSDP2 [src/open_clip_train/distributed.py:80-183]().
- **Task Abstraction**: Specialized tasks for different model types like `CLIPTask` [src/open_clip/task/clip_task.py:9-11](), `CoCaTask` [src/open_clip/task/coca_task.py:9-10](), and `SigLIPTask` [src/open_clip/task/siglip_task.py:9-10]().
- **Memory Optimization**: Gradient accumulation [src/open_clip_train/train.py:78-80](), mixed precision [src/open_clip_train/precision.py:25](), and local loss variants [src/open_clip/task/clip_task.py:18-19]().
- **Checkpointing**: Support for standard `.pt` files and sharded Distributed Checkpoints (DCP) [src/open_clip/task/checkpoint.py:1-5]().

## Training Architecture

The following diagram illustrates the relationship between the main training orchestration and the task-based execution logic.

### Training System Orchestration
```mermaid
flowchart TD
    subgraph Orchestration ["main.py"]
        Init["init_distributed_device()"] --> Parse["parse_args()"]
        Parse --> Model["create_model_and_transforms()"]
        Model --> Task["create_task()"]
        Task --> Data["get_data()"]
    end

    subgraph Execution ["train.py"]
        Data --> Loop["train_one_epoch()"]
        Loop --> Batch["task.prepare_batch()"]
        Batch --> Forward["task.training_forward()"]
        Forward --> Backward["backward()"]
        Backward --> Step["optimizer.step()"]
    end

    subgraph Tasks ["open_clip.task"]
        Forward -.-> CLIP["CLIPTask"]
        Forward -.-> CoCa["CoCaTask"]
        Forward -.-> SigLIP["SigLIPTask"]
    end
```
Sources: [src/open_clip_train/main.py:73-535](), [src/open_clip_train/train.py:62-188](), [src/open_clip/task/__init__.py:1-8]()

## Code Organization

The training codebase is partitioned into orchestration logic (`open_clip_train`) and core task/model logic (`open_clip.task`).

### Code Entity Mapping
```mermaid
graph LR
    subgraph CLI ["Entry Points"]
        M["main.py"]
        P["params.py"]
    end

    subgraph Core ["Training Logic"]
        T["train.py"]
        D["distributed.py"]
        PR["precision.py"]
    end

    subgraph Task ["Task Abstractions"]
        BT["base_task.py"]
        CT["clip_task.py"]
        CO["coca_task.py"]
        CP["checkpoint.py"]
    end

    M --> P
    M --> T
    M --> D
    T --> BT
    BT --> CT
    BT --> CO
    T --> PR
    BT --> CP
```
Sources: [src/open_clip_train/main.py:28-36](), [src/open_clip/task/base_task.py:1-20](), [src/open_clip/task/checkpoint.py:56-192]()

## Sub-Topic Overviews

### [Training Pipeline](#4.1)
The training pipeline is managed by `train_one_epoch` [src/open_clip_train/train.py:62](). It handles the iteration over data loaders, learning rate scheduling via `cosine_lr` or `const_lr` [src/open_clip_train/main.py:34](), and gradient accumulation logic [src/open_clip_train/train.py:104-173](). For details, see [Training Pipeline](#4.1).

### [Loss Functions](#4.2)
OpenCLIP supports various contrastive and generative losses. `CLIPTask` uses `ClipLoss` [src/open_clip/task/clip_task.py:31-32](), while `CoCaTask` integrates `CoCaLoss` for multimodal captioning [src/open_clip/task/coca_task.py:33-34](). `DistillCLIPTask` facilitates knowledge distillation from a teacher model [src/open_clip/task/distill_task.py:9-10](). For details, see [Loss Functions](#4.2).

### [Distributed Training](#4.3)
Distributed setups are initialized via `init_distributed_device` [src/open_clip_train/distributed.py:80](). The system supports standard `DistributedDataParallel` (DDP) and `FSDP2` for large-scale model sharding [src/open_clip_train/train.py:133-143](). It also includes utilities for sharded checkpointing via DCP [src/open_clip/task/checkpoint.py:123-131](). For details, see [Distributed Training](#4.3).

### [Data Handling](#4.4)
Data is ingested through `get_data` [src/open_clip_train/data.py](), supporting `webdataset`, `csv`, and `synthetic` formats [src/open_clip_train/params.py:63-67](). The `TrainingTask` interface provides `prepare_batch` to move data to the correct device and cast it to the target `input_dtype` [src/open_clip_train/train.py:92](). For details, see [Data Handling](#4.4).

## Monitoring and Profiling

Training progress is monitored through integrated loggers (WandB, TensorBoard) [src/open_clip_train/main.py:122-123](). For performance analysis, the `profiler.py` utility provides FLOP and parameter counts for various model architectures [src/open_clip_train/profiler.py:131-185]().

| Feature | Code Reference |
|---------|----------------|
| FLOP Counting | `profile_torch` [src/open_clip_train/profiler.py:113]() |
| Parameter Counting | `count_params` [src/open_clip_train/profiler.py:128]() |
| Zero-shot Eval | `zero_shot_eval` [src/open_clip_train/train.py:24]() |

Sources: [src/open_clip_train/profiler.py:113-130](), [src/open_clip_train/main.py:121-132]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/task/__init__.py](src/open_clip/task/__init__.py)
- [src/open_clip/task/checkpoint.py](src/open_clip/task/checkpoint.py)
- [src/open_clip/task/clip_task.py](src/open_clip/task/clip_task.py)
- [src/open_clip/task/coca_task.py](src/open_clip/task/coca_task.py)
- [src/open_clip/task/distill_task.py](src/open_clip/task/distill_task.py)
- [src/open_clip/task/image_text_task.py](src/open_clip/task/image_text_task.py)
- [src/open_clip_train/distributed.py](src/open_clip_train/distributed.py)
- [src/open_clip_train/legacy_main.py](src/open_clip_train/legacy_main.py)
- [src/open_clip_train/legacy_train.py](src/open_clip_train/legacy_train.py)
- [src/open_clip_train/logger.py](src/open_clip_train/logger.py)
- [src/open_clip_train/main.py](src/open_clip_train/main.py)
- [src/open_clip_train/params.py](src/open_clip_train/params.py)
- [src/open_clip_train/profiler.py](src/open_clip_train/profiler.py)
- [src/open_clip_train/scheduler.py](src/open_clip_train/scheduler.py)
- [src/open_clip_train/train.py](src/open_clip_train/train.py)

</details>



This document details the training pipeline of OpenCLIP, explaining the workflow, components, and configurations used to train CLIP-style multi-modal models. The pipeline is orchestrated via `main.py` and utilizes the `TrainingTask` abstraction to manage different training objectives (CLIP, CoCa, SigLIP, etc.).

## 1. Training Pipeline Overview

The OpenCLIP training pipeline provides a flexible framework for training vision-language models with contrastive learning. It supports various model architectures, distributed training across multiple GPUs, mixed precision, and different data formats.

```mermaid
flowchart TD
    subgraph CLI["Command Line Interface"]
        Args["params.py: parse_args()"]
    end

    subgraph Setup["Training Setup (main.py)"]
        InitDist["distributed.py: init_distributed_device()"]
        CreateModel["factory.py: create_model_and_transforms()"]
        CreateTask["task/factory.py: create_task()"]
        InitOptimizer["main.py: torch.optim initialization"]
        InitScheduler["scheduler.py: cosine_lr / const_lr"]
        LoadDatasets["data.py: get_data()"]
    end

    subgraph Training["Training Loop (train.py)"]
        EpochLoop["main.py: for epoch in range(start_epoch, epochs)"]
        TrainEpoch["train.py: train_one_epoch()"]
        Eval["train.py: evaluate()"]
        ZeroShot["zero_shot.py: zero_shot_eval()"]
        SaveCheckpoint["task/checkpoint.py: save_checkpoint()"]
    end

    subgraph Components["Core Components"]
        Loss["loss.py: ClipLoss / CoCaLoss / SigLipLoss"]
        Precision["precision.py: get_autocast()"]
        Logging["logger.py: setup_logging()"]
        Distributed["distributed.py: broadcast_object()"]
    end

    Args --> InitDist
    InitDist --> CreateModel
    CreateModel --> CreateTask
    CreateTask --> LoadDatasets
    LoadDatasets --> InitOptimizer
    InitOptimizer --> InitScheduler
    InitScheduler --> EpochLoop
    
    EpochLoop --> TrainEpoch
    TrainEpoch --> Eval
    Eval --> ZeroShot
    ZeroShot --> SaveCheckpoint
    SaveCheckpoint --> |Next Epoch| EpochLoop
    
    Loss --> TrainEpoch
    Precision --> TrainEpoch
    Distributed --> TrainEpoch
    Logging --> TrainEpoch
    Logging --> Eval
    Logging --> ZeroShot
```

Sources: [src/open_clip_train/main.py:73-535](), [src/open_clip_train/train.py:62-248]()

## 2. Command Line Parameters

OpenCLIP offers extensive configuration options via command-line parameters defined in `params.py`. Key parameter categories include:

| Category | Description | Key Parameters |
|----------|-------------|----------------|
| Data | Dataset configuration | `--train-data`, `--val-data`, `--dataset-type` |
| Model | Model architecture | `--model`, `--pretrained`, `--precision` |
| Training | Basic training settings | `--batch-size`, `--epochs`, `--lr`, `--workers` |
| Optimization | Optimizer settings | `--opt`, `--wd`, `--beta1`, `--beta2`, `--eps` |
| Scheduler | Learning rate scheduling | `--lr-scheduler`, `--warmup`, `--skip-scheduler` |
| Checkpointing | Saving model states | `--save-frequency`, `--save-most-recent`, `--resume` |
| Evaluation | Model evaluation | `--zeroshot-frequency`, `--val-frequency` |
| Distributed | Multi-GPU training | `--dist-url`, `--dist-backend`, `--fsdp` |
| Logging | Training progress tracking | `--report-to`, `--logs`, `--log-every-n-steps` |

Sources: [src/open_clip_train/params.py:26-486]()

## 3. Training Workflow

The training workflow is implemented as a sequence of initialization steps followed by the main training loop.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main.py"
    participant Task as "TrainingTask (CLIPTask/CoCaTask)"
    participant Train as "train.py"
    participant Data as "data.py"
    participant Dist as "distributed.py"
    
    User->>Main: Run with parameters
    Main->>Dist: init_distributed_device()
    Main->>Main: Create Model & Tokenizer
    Main->>Task: create_task(model, loss, ...)
    Main->>Data: get_data()
    Main->>Main: Create optimizer & scheduler
    
    loop For each epoch
        Main->>Train: train_one_epoch(task, data, ...)
        loop For each batch
            Train->>Task: task.prepare_batch()
            Train->>Task: task(batch)
            Task-->>Train: Losses (CLIP/SigLIP/CoCa)
            Train->>Train: backward() & optimizer.step()
        end
        
        alt Val frequency reached
            Main->>Train: evaluate(task, data, ...)
            Train->>Train: zero_shot_eval()
        end
        
        alt Save frequency reached
            Main->>Main: save_checkpoint(task, optimizer, ...)
        end
    end
```

Sources: [src/open_clip_train/main.py:73-535](), [src/open_clip_train/train.py:62-248](), [src/open_clip/task/clip_task.py:9-49]()

### 3.1 The TrainingTask Abstraction

OpenCLIP has transitioned to a task-based abstraction to unify different training objectives. The `TrainingTask` class (and its subclasses) encapsulates the model, the loss function, and the specific logic for forward passes and gradient accumulation.

- **CLIPTask**: Standard CLIP training wrapping `ClipLoss` [src/open_clip/task/clip_task.py:9-49]().
- **CoCaTask**: Training for Contrastive Captioners wrapping `CoCaLoss` [src/open_clip/task/coca_task.py:9-71]().
- **SigLIPTask**: Sigmoid-based training for SigLIP models.
- **DistillCLIPTask**: Knowledge distillation wrapping a student model and a frozen teacher [src/open_clip/task/distill_task.py:9-64]().

### 3.2 Initialization and Resuming

The `main.py` script handles the setup of the training environment. It supports resuming from the latest checkpoint automatically if `--resume latest` is passed [src/open_clip_train/main.py:133-170](). It also manages experiment naming based on model architecture and hyperparameters if no name is provided [src/open_clip_train/main.py:88-102]().

## 4. Training Loop Implementation

The core training logic in `train_one_epoch` handles both standard training and complex gradient accumulation scenarios.

### 4.1 Gradient Accumulation

OpenCLIP supports sophisticated gradient accumulation (`--accum-freq > 1`). Instead of just accumulating gradients, it uses a feature-caching strategy to allow for larger effective batch sizes in contrastive learning [src/open_clip_train/train.py:78-173]():

1. **Feature Caching**: First, it caches model features for `accum_freq` batches without gradient tracking [src/open_clip_train/train.py:104-118]().
2. **Re-computation**: For each batch in the accumulation set, it re-runs the forward pass with gradients [src/open_clip_train/train.py:129-150]().
3. **Accumulated Loss**: It computes the loss using the current batch's gradients and the cached features from other batches as negatives [src/open_clip_train/train.py:157-162]().
4. **No-Sync Context**: It uses `no_sync()` contexts (for DDP) or `set_requires_gradient_sync(False)` (for FSDP2) to prevent premature gradient synchronization [src/open_clip_train/train.py:135-148]().

### 4.2 Precision and Autocast

The pipeline uses `get_autocast` to handle various precision modes (`amp`, `amp_bfloat16`, `pure_fp16`, etc.) [src/open_clip_train/precision.py:1-25](). It also manages `input_dtype` to ensure data is moved to the device in the correct format before the forward pass [src/open_clip_train/train.py:69-92]().

## 5. Learning Rate Schedulers

OpenCLIP implements several learning rate adjustment strategies in `scheduler.py`:

- **Cosine Scheduler**: `cosine_lr` provides a cosine decay with a linear warmup [src/open_clip_train/scheduler.py:45-56]().
- **Constant Scheduler**: `const_lr` maintains a fixed rate after warmup [src/open_clip_train/scheduler.py:13-22]().
- **Constant with Cooldown**: `const_lr_cooldown` follows a constant rate then decays (linear or polynomial) during a final cooldown phase [src/open_clip_train/scheduler.py:25-42]().

Sources: [src/open_clip_train/scheduler.py:1-56]()

## 6. Checkpoint Management

OpenCLIP supports two main checkpointing formats handled in `src/open_clip/task/checkpoint.py`:

### 6.1 Standard Checkpoints (.pt)
Standard checkpoints are single files saved using `torch.save`.
- **Saving**: `save_checkpoint` gathers the state dict from the task and optimizer. It handles FSDP gathering and EMA weights if present [src/open_clip/task/checkpoint.py:56-83]().
- **Loading**: `load_checkpoint` loads the file and restores model, optimizer, and scaler states [src/open_clip/task/checkpoint.py:86-120]().

### 6.2 Sharded Checkpoints (DCP)
For large-scale models (especially using FSDP2), Distributed Checkpoint (DCP) is used.
- **Saving**: `save_sharded_checkpoint` allows each rank to write its own shard to a directory. Metadata is saved separately by the master rank [src/open_clip/task/checkpoint.py:123-149]().
- **Loading**: `load_sharded_checkpoint` restores sharded states into the model and optimizer scaffolding [src/open_clip/task/checkpoint.py:152-192]().

## 7. Legacy Training Path

OpenCLIP maintains `legacy_main.py` and `legacy_train.py` for backward compatibility with older training workflows that do not utilize the `TrainingTask` abstraction. These files follow a more monolithic structure where model and loss are handled separately within the training loop.

Sources: [src/open_clip_train/legacy_main.py](), [src/open_clip_train/legacy_train.py]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/loss.py](src/open_clip/loss.py)
- [src/open_clip/task/__init__.py](src/open_clip/task/__init__.py)
- [src/open_clip/task/checkpoint.py](src/open_clip/task/checkpoint.py)
- [src/open_clip/task/clip_task.py](src/open_clip/task/clip_task.py)
- [src/open_clip/task/coca_task.py](src/open_clip/task/coca_task.py)
- [src/open_clip/task/distill_task.py](src/open_clip/task/distill_task.py)
- [src/open_clip/task/siglip_task.py](src/open_clip/task/siglip_task.py)
- [src/open_clip_train/train.py](src/open_clip_train/train.py)
- [tests/test_siglip_chunked_loss.py](tests/test_siglip_chunked_loss.py)

</details>



This document provides a comprehensive overview of the loss functions used in OpenCLIP for training vision-language models. These functions quantify model performance and provide the optimization signals necessary for learning.

## Overview of Loss Functions

OpenCLIP implements several loss functions to accommodate different model architectures and training scenarios. These are integrated into the training pipeline via `TrainingTask` abstractions which wrap the model and its corresponding loss.

| Loss Class | Associated Task | Description |
| :--- | :--- | :--- |
| `ClipLoss` | `CLIPTask` | Standard InfoNCE contrastive loss using cross-entropy. |
| `CoCaLoss` | `CoCaTask` | Combined contrastive and autoregressive captioning loss. |
| `DistillClipLoss` | `DistillCLIPTask` | Knowledge distillation loss using teacher-student logit matching. |
| `SigLipLoss` | `SigLIPTask` | Sigmoid-based pairwise loss with memory-efficient chunking. |

```mermaid
flowchart TD
    subgraph "Loss & Task Association"
        CLIPTask["CLIPTask [src/open_clip/task/clip_task.py]"]
        CoCaTask["CoCaTask [src/open_clip/task/coca_task.py]"]
        DistillTask["DistillCLIPTask [src/open_clip/task/distill_task.py]"]
        SigLIPTask["SigLIPTask [src/open_clip/task/siglip_task.py]"]

        ClipLoss["ClipLoss [src/open_clip/loss.py]"]
        CoCaLoss["CoCaLoss [src/open_clip/loss.py]"]
        DistillClipLoss["DistillClipLoss [src/open_clip/loss.py]"]
        SigLipLoss["SigLipLoss [src/open_clip/loss.py]"]

        CLIPTask --> ClipLoss
        CoCaTask --> CoCaLoss
        DistillTask --> DistillClipLoss
        SigLIPTask --> SigLipLoss
    end
```

Sources: [src/open_clip/loss.py:45-460](), [src/open_clip/task/__init__.py:1-8]()

## CLIP Loss Function (InfoNCE)

The `ClipLoss` class implements the standard contrastive loss [src/open_clip/loss.py:45-130](). It maximizes the cosine similarity between matched image-text pairs while minimizing it for all other pairs in the batch.

### Implementation Logic
1. **Feature Gathering**: In distributed settings, `gather_features` collects embeddings from all GPUs to form a global contrastive pool [src/open_clip/loss.py:17-42]().
2. **Logit Computation**: Computes similarity matrices `logits_per_image` and `logits_per_text` scaled by a learnable `logit_scale` [src/open_clip/loss.py:79-104]().
3. **Cross Entropy**: Applies `F.cross_entropy` against a diagonal ground truth (identity matrix) in both directions [src/open_clip/loss.py:122-127]().

```mermaid
flowchart LR
    subgraph "ClipLoss.forward() [src/open_clip/loss.py]"
        direction TB
        A["image_features"] --> C["get_logits()"]
        B["text_features"] --> C
        C --> D["logits_per_image"]
        C --> E["logits_per_text"]
        F["get_ground_truth()"] --> G["F.cross_entropy"]
        D --> G
        E --> G
        G --> H["Total Loss (Average)"]
    end
```

Sources: [src/open_clip/loss.py:45-130](), [src/open_clip/task/clip_task.py:9-49]()

## CoCa Loss Function

The `CoCaLoss` class [src/open_clip/loss.py:132-173]() extends `ClipLoss` to support Contrastive Captioners. It adds a generative component to the contrastive objective.

- **Contrastive Component**: Inherited from `ClipLoss`, weighted by `clip_loss_weight` [src/open_clip/loss.py:157-159]().
- **Captioning Component**: A standard `nn.CrossEntropyLoss` applied to the multimodal decoder's output [src/open_clip/loss.py:163-167]().

In `CoCaTask`, the labels are shifted for autoregressive prediction: `labels = batch["text"][:, 1:]` and `logits = model_out["logits"][:, :-1]` [src/open_clip/task/coca_task.py:45-53]().

Sources: [src/open_clip/loss.py:132-173](), [src/open_clip/task/coca_task.py:9-70]()

## Distillation Loss Function

`DistillClipLoss` [src/open_clip/loss.py:175-234]() enables training a student model using a frozen teacher.
- It computes standard contrastive loss for the student.
- It adds a distillation term using `dist_loss`, which minimizes the difference between student and teacher logit distributions using a softmax-based objective [src/open_clip/loss.py:177-178]().

The `DistillCLIPTask` ensures the teacher remains in `eval()` mode and its parameters are frozen [src/open_clip/task/distill_task.py:29-33]().

Sources: [src/open_clip/loss.py:175-234](), [src/open_clip/task/distill_task.py:9-64]()

## SigLIP Loss Function

`SigLipLoss` [src/open_clip/loss.py:325-460]() implements the Sigmoid Loss for Language Image Pre-Training. Unlike CLIP's softmax which requires a global view of the batch, SigLIP treats every image-text pair as an independent binary classification task.

### Key Features
- **Sigmoid Objective**: Uses `F.logsigmoid` on a matrix of pairwise similarities [src/open_clip/loss.py:381-383]().
- **Memory Optimization (Chunking)**: To avoid materializing the full $N \times N$ logit matrix, OpenCLIP supports chunked computation. If `chunk_size > 0`, it iterates through blocks of the similarity matrix, accumulating the loss without storing the full matrix in memory [src/open_clip/loss.py:385-415]().
- **Distributed Implementations**: Supports multiple patterns like `shift`, `bidir`, and `gather` to handle feature exchange across nodes [src/open_clip/loss.py:417-460]().

```mermaid
flowchart TD
    subgraph "SigLipLoss Optimization [src/open_clip/loss.py]"
        Input["image/text features"] --> ChunkCheck{"chunk_size > 0?"}
        ChunkCheck -- "Yes" --> Loop["Loop over chunks [line 393]"]
        Loop --> PartialLogit["Compute block logits"]
        PartialLogit --> PartialLoss["Accumulate logsigmoid"]
        ChunkCheck -- "No" --> FullLogit["Compute full N x N matrix [line 381]"]
        FullLogit --> FullLoss["F.logsigmoid"]
    end
```

Sources: [src/open_clip/loss.py:325-460](), [tests/test_siglip_chunked_loss.py:1-58]()

## Memory Optimization: Chunked Logit Computation

OpenCLIP provides mechanisms to reduce the memory footprint of loss calculations, which is critical for large batch sizes.

### Gradient Accumulation
In `train_one_epoch`, if `accum_freq > 1`, the model first caches features with `torch.no_grad()` [src/open_clip_train/train.py:104-118](). It then performs a second pass to compute gradients, using the cached features as negatives for the current mini-batch [src/open_clip_train/train.py:128-162](). This allows training with effective batch sizes much larger than GPU memory allows.

### SigLIP Chunking
Specifically for `SigLipLoss`, the `_loss` method can process the similarity matrix in tiles of `chunk_size`. This avoids $O(N^2)$ memory allocation for the logit matrix, reducing it to $O(N \times \text{chunk\_size})$ [src/open_clip/loss.py:393-415]().

Sources: [src/open_clip_train/train.py:78-172](), [src/open_clip/loss.py:385-415]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/loss.py](src/open_clip/loss.py)
- [src/open_clip/task/__init__.py](src/open_clip/task/__init__.py)
- [src/open_clip/task/checkpoint.py](src/open_clip/task/checkpoint.py)
- [src/open_clip/task/clip_task.py](src/open_clip/task/clip_task.py)
- [src/open_clip/task/coca_task.py](src/open_clip/task/coca_task.py)
- [src/open_clip/task/distill_task.py](src/open_clip/task/distill_task.py)
- [src/open_clip/task/siglip_task.py](src/open_clip/task/siglip_task.py)
- [src/open_clip_train/distributed.py](src/open_clip_train/distributed.py)
- [src/open_clip_train/main.py](src/open_clip_train/main.py)
- [src/open_clip_train/params.py](src/open_clip_train/params.py)
- [src/open_clip_train/profiler.py](src/open_clip_train/profiler.py)
- [src/open_clip_train/train.py](src/open_clip_train/train.py)
- [tests/test_siglip_chunked_loss.py](tests/test_siglip_chunked_loss.py)

</details>



This document provides a comprehensive guide to distributed training in OpenCLIP, covering how to train models across multiple GPUs and nodes. It explains the supported distribution methods, memory optimization strategies, and configuration options. For information about the training pipeline in general, see [Training Pipeline](#4.1).

## 1. Overview

OpenCLIP supports distributed training across multiple GPUs and multiple nodes, allowing for efficient scaling of model training to handle large datasets and model sizes. The codebase provides various distribution strategies, including standard DDP and advanced FSDP2 (Fully Sharded Data Parallel), optimized for performance and memory efficiency.

### Distributed Training Initialization Flow
The system initializes the distributed environment by detecting the cluster manager (SLURM or torchrun) and setting up the process group.

```mermaid
flowchart TD
    subgraph "init_distributed_device() [src/open_clip_train/distributed.py]"
        A["CLI Arguments"] --> B["is_using_distributed()"]
        B --> C{"SLURM_PROCID?"}
        C -->|"Yes (SLURM)"| D["world_info_from_env()"]
        C -->|"No (torchrun)"| E["torch.distributed.get_world_size()"]
        D --> F["torch.distributed.init_process_group()"]
        E --> F
        F --> G["set_device(local_rank)"]
    end
    
    subgraph "Main Execution [src/open_clip_train/main.py]"
        G --> H["create_task()"]
        H --> I["distribute_task()"]
        I --> J{"fsdp?"}
        J -->|"Yes"| K["FSDP wrapping"]
        J -->|"No"| L["DistributedDataParallel wrapping"]
    end
```

Sources: [src/open_clip_train/distributed.py:80-183](), [src/open_clip_train/main.py:85-102]()

## 2. Supported Distribution Methods

OpenCLIP supports multiple distribution methods to accommodate different computing environments and model sizes.

### 2.1 PyTorch Distributed Data Parallel (DDP)
The standard method for distributed training. Models are replicated across GPUs, and gradients are synchronized during the backward pass.

*   **Implementation**: Wrapped in `torch.nn.parallel.DistributedDataParallel` [src/open_clip_train/main.py:448-452]().
*   **Gradient Sync**: Controlled via the `no_sync()` context manager during gradient accumulation [src/open_clip_train/train.py:139-148]().

### 2.2 Fully Sharded Data Parallel (FSDP2)
For massive models that do not fit on a single GPU, OpenCLIP supports FSDP2. This shards model parameters, gradients, and optimizer states across the world.

*   **Policy**: Supports sharding strategies like `FULL_SHARD` and `SHARD_GRAD_OP`.
*   **Gradient Sync**: Managed via `set_requires_gradient_sync(False)` during accumulation steps [src/open_clip_train/train.py:144-145]().

### 2.3 SLURM Integration
OpenCLIP automatically detects SLURM environments and maps variables like `SLURM_PROCID` to `RANK` and `SLURM_NTASKS` to `WORLD_SIZE` [src/open_clip_train/distributed.py:139-154]().

Sources: [src/open_clip_train/distributed.py:122-167](), [src/open_clip_train/train.py:132-148]()

## 3. Memory Optimization Strategies

Distributed training introduces significant memory overhead, particularly in the contrastive loss where feature matrices grow with the global batch size.

### 3.1 Distributed Feature Gathering
The `ClipLoss` calculates the contrastive loss by gathering features from all participating ranks.

```mermaid
flowchart LR
    subgraph "gather_features() [src/open_clip/loss.py]"
        direction TB
        L["Local Rank Features"] --> G{"gather_with_grad?"}
        G -->|"True"| AG["torch.distributed.nn.all_gather"]
        G -->|"False"| DG["dist.all_gather"]
        AG --> OUT["All Image/Text Features"]
        DG --> OUT
    end
```

*   **`local_loss=True`**: Each rank only computes the rows of the logit matrix corresponding to its local samples. This reduces the memory footprint of the logit matrix from $O(N^2)$ to $O(N \times \frac{N}{world\_size})$ [src/open_clip/loss.py:90-95]().
*   **`gather_with_grad=True`**: Uses `torch.distributed.nn.all_gather` to keep the computation graph connected across GPUs. If `False`, OpenCLIP manually attaches the local gradient to the gathered tensor to ensure backpropagation works while saving memory [src/open_clip/loss.py:27-42]().

Sources: [src/open_clip/loss.py:17-42](), [src/open_clip/loss.py:80-104]()

### 3.2 Gradient Accumulation
When `--accum-freq > 1`, OpenCLIP caches features in a `no_grad` pass before performing a localized backward pass [src/open_clip_train/train.py:104-123](). This allows for effectively larger batch sizes than physical memory permits.

Sources: [src/open_clip_train/train.py:78-172]()

## 4. Distributed Checkpointing (DCP)

OpenCLIP supports both traditional single-file checkpoints and sharded checkpoints via PyTorch Distributed Checkpoint (DCP).

| Feature | Full Checkpoint (.pt) | Sharded Checkpoint (DCP) |
| :--- | :--- | :--- |
| **Storage** | Single file [src/open_clip/task/checkpoint.py:63-67]() | Directory with shards [src/open_clip/task/checkpoint.py:132-136]() |
| **Write Mode** | Rank 0 writes (FSDP gathers first) | All ranks write in parallel |
| **Scalability** | Slow for very large models | High performance for large clusters |
| **Resume** | `load_checkpoint` [src/open_clip/task/checkpoint.py:86-92]() | `load_sharded_checkpoint` [src/open_clip/task/checkpoint.py:152-157]() |

### Sharded Save/Load Logic
Sharded checkpoints use `torch.distributed.checkpoint` to handle the I/O of sharded tensors (DTensors). Metadata like `epoch` and `scaler` states are saved separately in `_metadata_extra.pt` by the master rank [src/open_clip/task/checkpoint.py:145-150]().

Sources: [src/open_clip/task/checkpoint.py:56-192](), [src/open_clip_train/main.py:167-175]()

## 5. Mixed Precision Policies

OpenCLIP uses `get_autocast` to manage mixed precision across distributed backends.

*   **AMP**: Automatic Mixed Precision using `torch.cuda.amp`.
*   **FSDP Precision**: When FSDP is enabled, precision policies are applied to the sharded modules.
*   **TF32**: Enabled on Ampere GPUs for faster `float32` matrix multiplications [src/open_clip_train/main.py:76-82]().

Sources: [src/open_clip_train/precision.py:25-26](), [src/open_clip_train/train.py:64-69]()

## 6. Execution Example

### Launching with torchrun
```bash
torchrun --nproc_per_node=8 -m open_clip_train.main \
    --train-data "pipe:aws s3 cp s3://bucket/data.tar -" \
    --model ViT-L-14 \
    --batch-size 128 \
    --precision amp \
    --local-loss \
    --gather-with-grad
```

### SLURM Environment Variables
The `world_info_from_env` function extracts distributed metadata from these variables:
*   `LOCAL_RANK`: `SLURM_LOCALID`
*   `RANK`: `SLURM_PROCID`
*   `WORLD_SIZE`: `SLURM_NTASKS`

Sources: [src/open_clip_train/distributed.py:60-77](), [src/open_clip_train/params.py:324-340]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/task/base_task.py](src/open_clip/task/base_task.py)
- [src/open_clip_train/data.py](src/open_clip_train/data.py)
- [src/open_clip_train/distributed.py](src/open_clip_train/distributed.py)
- [src/open_clip_train/file_utils.py](src/open_clip_train/file_utils.py)
- [src/open_clip_train/main.py](src/open_clip_train/main.py)
- [src/open_clip_train/params.py](src/open_clip_train/params.py)
- [src/open_clip_train/profiler.py](src/open_clip_train/profiler.py)
- [tests/test_num_shards.py](tests/test_num_shards.py)
- [tests/test_wds.py](tests/test_wds.py)

</details>



This document explains the data handling mechanisms in OpenCLIP, covering the supported data formats, loading pipelines, transformations, and distributed training features.

## Overview

OpenCLIP supports various data formats and loading strategies to efficiently train large-scale CLIP models. The data handling system is designed to accommodate different dataset types while providing flexibility for distributed training settings. Key features include support for multiple data sources, custom weighting, efficient sharded data access, and various augmentation strategies.

```mermaid
flowchart TD
    subgraph "Data Initialization"
        [ConfigParams] --> [DataInit]
        [DataSources] --> [DataInit]
    end

    subgraph "Data Loading System"
        [DataInit] --> get_data["get_data()"]
        
        get_data --> [AutoDetect]
        get_data --> [CreateDataset]
        
        subgraph "Dataset Types"
            [WebDataset]
            [CSVDataset]
            [SyntheticDataset]
        end
        
        [AutoDetect] --> |"Detect"| [DatasetTypes]
        [CreateDataset] --> |"Instantiate"| [Dataloaders]
        
        [WebDataset] --> [Dataloaders]
        [CSVDataset] --> [Dataloaders]
        [SyntheticDataset] --> [Dataloaders]
    end
    
    subgraph "Data Transformation"
        [ImageTransforms] --> [DataSamples]
        [TextTokenizer] --> [DataSamples]
    end
    
    [Dataloaders] --> |"Feed data to"| [TrainingLoop]
    [DataSamples] --> [TrainingLoop]
```

Sources: [src/open_clip_train/main.py:73-102](), [src/open_clip_train/data.py:28-210]()

## Supported Data Formats

OpenCLIP supports three primary dataset types, configured through the `--dataset-type` parameter:

| Dataset Type | Description | Configuration Parameters |
|--------------|-------------|--------------------------|
| `webdataset` | Tar-based dataset format for efficient large-scale data handling | `--train-data`, `--train-num-samples` |
| `csv` | CSV-like files with paths to images and their captions | `--csv-separator`, `--csv-img-key`, `--csv-caption-key` |
| `synthetic` | Generated data for testing or specialized training | - |
| `auto` (default) | Automatically detects the appropriate format | - |

Sources: [src/open_clip_train/params.py:63-67](), [src/open_clip_train/data.py:28-51]()

### WebDataset Format

WebDataset is the recommended format for large-scale datasets. It uses `.tar` files containing matched pairs of images and text files. Shards are specified using patterns that expand to multiple files:
- Single file: `/path/to/shard.tar`
- Range pattern: `/path/to/shards_{00000..99999}.tar`
- Multiple sources: `/path/to/dataset1/{000..999}.tar::/path/to/dataset2/{000..999}.tar`

The number of shards and total dataset size is managed by `get_dataset_size`, which looks for `sizes.json` or `__len__` files in the data directory.

Sources: [src/open_clip_train/data.py:78-119](), [tests/test_num_shards.py:5-20]()

### CSV Format

The `CsvDataset` class loads data from a flat file. It utilizes `pandas` to keep string data in memory-efficient buffers, preventing copy-on-write overhead in multi-process `DataLoader` workers.

```python
# src/open_clip_train/data.py:28-41
class CsvDataset(Dataset):
    def __init__(self, input_filename, transforms, img_key, caption_key, sep="\t", tokenizer=None):
        df = pd.read_csv(input_filename, sep=sep)
        self.images = df[img_key]
        self.captions = df[caption_key]
        self.transforms = transforms
        self.tokenize = tokenizer
```

Sources: [src/open_clip_train/data.py:28-51](), [src/open_clip_train/params.py:75-91]()

### Multiple Data Sources and Weighting

OpenCLIP supports training on multiple datasets simultaneously. The sampling probability can be adjusted using `--train-data-upsampling-factors`. The `expand_urls` function handles the parsing of these multiple sources and their associated weights.

Sources: [src/open_clip_train/data.py:78-97](), [src/open_clip_train/params.py:34-43]()

## Data Loading Pipeline

The data loading process is orchestrated by `get_data` in `src/open_clip_train/data.py`.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Data as "data.py (get_data)"
    participant Dataset as "Dataset Implementation"
    participant Task as "base_task.py"
    
    Main->>Data: Call get_data(args, transforms, tokenizer)
    Data->>Data: Determine dataset type
    
    alt WebDataset
        Data->>Dataset: get_wds_dataset()
    else CSV
        Data->>Dataset: CsvDataset()
    end
    
    Main->>Task: prepare_batch(batch, device, dtype)
    Task->>Task: Move tensors to device & apply dtypes
    Task->>Main: Return prepared batch
```

### Batch Preparation Interface

The `TrainingTask` class provides a `prepare_batch` method that standardizes how data is moved to the accelerator and cast to the target precision. It recursively handles nested dictionaries, ensuring compatibility with complex input structures like NaFlex patch dicts.

Sources: [src/open_clip/task/base_task.py:71-93](), [src/open_clip_train/main.py:397-404]()

## Distributed Data Handling

In distributed settings, OpenCLIP ensures that data is partitioned correctly across ranks.

### DataInfo and SharedEpoch

The `DataInfo` dataclass tracks the `DataLoader`, `Sampler`, and a `SharedEpoch` object. `SharedEpoch` uses a `multiprocessing.Value` to synchronize the current epoch across workers, which is critical for deterministic shuffling in `WebDataset`.

```python
# src/open_clip_train/data.py:54-76
@dataclass
class DataInfo:
    dataloader: DataLoader
    sampler: DistributedSampler = None
    shared_epoch: SharedEpoch = None

    def set_epoch(self, epoch):
        if self.shared_epoch is not None:
            self.shared_epoch.set_value(epoch)
        if self.sampler is not None:
            self.sampler.set_epoch(epoch)
```

Sources: [src/open_clip_train/data.py:54-76](), [src/open_clip_train/distributed.py:80-100]()

## File Utilities and Remote Sync

OpenCLIP includes utilities for handling remote data and checkpoints, primarily focusing on S3 integration.

### Remote Sync Process

During training, a background process can be started via `start_sync_process` to periodically synchronize local logs and checkpoints to a remote S3 bucket or fsspec-supported storage.

```python
# src/open_clip_train/file_utils.py:46-63
def remote_sync(local_dir, remote_dir, protocol):
    if protocol == 's3':
        return remote_sync_s3(local_dir, remote_dir)
    elif protocol == 'fsspec':
        return remote_sync_fsspec(local_dir, remote_dir)

def start_sync_process(sync_every, local_dir, remote_dir, protocol):
    p = multiprocessing.Process(target=keep_running_remote_sync, ...)
    return p
```

### Checkpoint Loading

The `pt_load` function uses `fsspec` to load checkpoints from both local and remote paths, enforcing `weights_only=True` for security.

Sources: [src/open_clip_train/file_utils.py:12-20](), [src/open_clip_train/file_utils.py:71-83](), [src/open_clip_train/main.py:53-70]()

## Profiling and Sample Counting

The repository provides tools to verify dataset integrity and performance:
- `count_samples`: Iterates through a `DataLoader` to verify the actual number of elements and batches.
- `src/open_clip_train/profiler.py`: Profiles model FLOPs and parameters using `fvcore` or `torch.utils.flop_counter`.

Sources: [src/open_clip_train/data.py:168-175](), [src/open_clip_train/profiler.py:128-152]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/hf_configs.py](src/open_clip/hf_configs.py)
- [src/open_clip/hf_model.py](src/open_clip/hf_model.py)
- [src/open_clip/loss.py](src/open_clip/loss.py)
- [src/open_clip/model_configs/nllb-clip-base.json](src/open_clip/model_configs/nllb-clip-base.json)
- [src/open_clip/model_configs/nllb-clip-large.json](src/open_clip/model_configs/nllb-clip-large.json)
- [src/open_clip/model_configs/roberta-ViT-B-32.json](src/open_clip/model_configs/roberta-ViT-B-32.json)
- [src/open_clip/model_configs/xlm-roberta-base-ViT-B-32.json](src/open_clip/model_configs/xlm-roberta-base-ViT-B-32.json)
- [src/open_clip/task/siglip_task.py](src/open_clip/task/siglip_task.py)
- [src/open_clip/zero_shot_classifier.py](src/open_clip/zero_shot_classifier.py)
- [src/open_clip/zero_shot_metadata.py](src/open_clip/zero_shot_metadata.py)
- [tests/test_hf_model.py](tests/test_hf_model.py)
- [tests/test_siglip_chunked_loss.py](tests/test_siglip_chunked_loss.py)

</details>



This page covers specialized models and advanced features in OpenCLIP that extend beyond basic usage. Here you'll find high-level information about zero-shot classification capabilities, specialized model architectures (SigLIP, CLIPA), multilingual support, and model publishing workflows.

## Zero-Shot Classification

Zero-shot classification allows OpenCLIP models to categorize images into arbitrary classes without task-specific fine-tuning. This is achieved by comparing image embeddings against embeddings of class names formatted into descriptive templates (prompts).

```mermaid
graph TD
    subgraph "Data Input"
        CLASSES["classnames: Sequence[str]"]
        TEMPLATES["templates: Sequence[str|Callable]"]
    end

    subgraph "Code Entity: zero_shot_classifier.py"
        BZSC["build_zero_shot_classifier()"]
        PB["_process_batch()"]
    end

    subgraph "CLIP Model Space"
        MODEL["CLIP Model"]
        TOKENIZER["Tokenizer"]
    end

    CLASSES --> BZSC
    TEMPLATES --> BZSC
    BZSC --> PB
    PB --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> WEIGHTS["zeroshot_weights (Tensor)"]

    style BZSC stroke-width:2px
    style PB stroke-width:2px
```

OpenCLIP provides the following utilities for zero-shot workflows:
*   **`build_zero_shot_classifier`**: Iterates over class names in batches to compute normalized text embeddings [src/open_clip/zero_shot_classifier.py:20-73]().
*   **Metadata**: Predefined templates and class lists such as `OPENAI_IMAGENET_TEMPLATES` and `IMAGENET_CLASSNAMES` [src/open_clip/zero_shot_metadata.py:2-140]().

For a detailed guide on implementation and evaluation metrics, see **[Zero-Shot Classification](#5.1)**.

Sources: [src/open_clip/zero_shot_classifier.py:20-121](), [src/open_clip/zero_shot_metadata.py:1-140]()

## SigLIP Models

SigLIP (Sigmoid Loss for Image-text Pre-training) replaces the standard softmax-based contrastive loss with a pairwise sigmoid-based loss. This approach treats the image-text alignment as a series of binary classification problems, which improves scaling and performance on large-scale datasets.

Key components include:
*   **`SigLipLoss`**: Implements the sigmoid loss function with support for memory-efficient chunked computation [src/open_clip/loss.py:175-300]().
*   **`SigLIPTask`**: A specialized training task that defaults to using `SigLipLoss` [src/open_clip/task/siglip_task.py:8-44]().
*   **Preprocessing**: SigLIP models often use a "squash" resize mode rather than center-cropping.

For details on SigLIP2 configurations and the distributed ring communication pattern, see **[SigLIP Models](#5.2)**.

Sources: [src/open_clip/loss.py:175-300](), [src/open_clip/task/siglip_task.py:8-45](), [tests/test_siglip_chunked_loss.py:1-58]()

## Multilingual Models

OpenCLIP supports multilingual image-text retrieval by integrating Hugging Face text encoders like XLM-RoBERTa and NLLB (No Language Left Behind).

```mermaid
graph LR
    subgraph "Code Entity: hf_model.py"
        HFT["HFTextEncoder"]
        POOL["_POOLERS"]
        PROJ["proj: nn.Linear | nn.Sequential"]
    end

    subgraph "Hugging Face Space"
        TRANS["transformers.AutoModel"]
        CFG["transformers.AutoConfig"]
    end

    HFT --> CFG
    HFT --> TRANS
    TRANS --> POOL
    POOL --> PROJ
    PROJ --> FEATS["Multilingual Text Features"]

    style HFT stroke-width:2px
    style POOL stroke-width:2px
```

Implementation details:
*   **`HFTextEncoder`**: A wrapper that adapts Hugging Face models for use as a CLIP text tower [src/open_clip/hf_model.py:96-192]().
*   **Pooling Strategies**: Supports `MeanPooler`, `MaxPooler`, and `ClsPooler` to convert transformer hidden states into fixed-length vectors [src/open_clip/hf_model.py:36-94]().
*   **Configurations**: Specific mappings for architectures like `roberta`, `xlm-roberta`, and `m2m_100` [src/open_clip/hf_configs.py:2-67]().

For information on multilingual benchmarks and NLLB model configs, see **[Multilingual Models](#5.3)**.

Sources: [src/open_clip/hf_model.py:1-192](), [src/open_clip/hf_configs.py:1-67](), [src/open_clip/model_configs/nllb-clip-base.json:1-16]()

## CLIPA Models

CLIPA (CLIP with Adaptive token reduction) focuses on training efficiency by reducing the number of tokens processed during the contrastive learning phase. This allows for faster training (2-3x speedup) with minimal impact on accuracy.

Key features:
*   **Token Reduction**: Implements strategies to drop image and text tokens during pretraining.
*   **Inverse Scaling Law**: Leverages the observation that larger models can be trained on smaller image resolutions or fewer tokens initially.

For details on CLIPA-v2 training scripts and the pretrain/finetune workflow, see **[CLIPA Models](#5.4)**.

## Publishing Models

OpenCLIP includes utilities to facilitate the distribution of trained models and their integration into the wider ecosystem.

*   **Hugging Face Hub**: The `push_to_hf_hub` utility automates the process of uploading weights and generating model cards [src/open_clip/push_to_hf_hub.py]().
*   **Weight Conversion**: Tools are provided to convert weights from other frameworks, such as JAX/Flax (Big Vision) or MobileCLIP formats.

For a guide on the `python-publish` CI workflow and pushing models to the Hub, see **[Publishing Models](#5.5)**.

Sources: [src/open_clip/push_to_hf_hub.py]()

## Model Distillation

OpenCLIP supports knowledge distillation where a smaller "student" model is trained to mimic the embeddings of a larger "teacher" model.

*   **`DistillClipLoss`**: A loss function that combines standard contrastive loss with a distillation loss (KL divergence or MSE) between teacher and student features [src/open_clip/loss.py:175-220]().
*   **Configuration**: Users can specify `--distill-model` and `--distill-pretrained` during training to initialize the teacher tower.

Sources: [src/open_clip/loss.py:175-220]()

---

# Page: Zero-Shot Classification

# Zero-Shot Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/zero_shot_classifier.py](src/open_clip/zero_shot_classifier.py)
- [src/open_clip/zero_shot_metadata.py](src/open_clip/zero_shot_metadata.py)
- [src/open_clip_train/zero_shot.py](src/open_clip_train/zero_shot.py)
- [tests/test_zero_shot_eval.py](tests/test_zero_shot_eval.py)

</details>



This page documents OpenCLIP's zero-shot classification system, which enables models to classify images into arbitrary categories without specific training for those categories. This capability is one of the core features of CLIP-based models, allowing them to generalize to new classification tasks with no additional training.

For information about training CLIP models, see [Training]().

## 1. Overview of Zero-Shot Classification

Zero-shot classification in OpenCLIP leverages the joint image-text embedding space created during CLIP training. In this approach, images and class descriptors (text prompts) are encoded into the same embedding space, where similarity between them can be measured. Classification is performed by encoding both the input image and a set of textual class descriptions, then selecting the class whose text embedding has the highest similarity to the image embedding.

### Data Flow: From Names to Predictions
The following diagram bridges the conceptual "Natural Language Space" with the "Code Entity Space" used in OpenCLIP.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        CN["Class Names (e.g., 'dog')"]
        TMP["Templates (e.g., 'a photo of a {}')"]
    end

    subgraph "Code Entity Space: src/open_clip/zero_shot_classifier.py"
        BZSC["build_zero_shot_classifier()"]
        PB["_process_batch()"]
    end

    subgraph "Model Space"
        M["CLIP Model Instance"]
        TE["Text Encoder Tower"]
        IE["Vision Encoder Tower"]
    end

    CN --> BZSC
    TMP --> BZSC
    BZSC --> PB
    PB --> TE
    TE --> TEmb["Text Features (zeroshot_weights)"]
    
    Img["Input Image"] --> IE
    IE --> IEmb["Image Features"]
    
    IEmb --> SIM["Matrix Multiplication\n(image_features @ zeroshot_weights)"]
    TEmb --> SIM
    SIM --> Out["Logits / Accuracy"]
```

Sources: [src/open_clip/zero_shot_classifier.py:20-28](), [src/open_clip_train/zero_shot.py:65-66]()

## 2. Zero-Shot Classifier Implementation

The core of OpenCLIP's zero-shot classification is the `build_zero_shot_classifier` function in `src/open_clip/zero_shot_classifier.py`. It creates classifier weights by processing class names with templates and encoding them through the text encoder.

### 2.1 Implementation Details
The function `build_zero_shot_classifier` [src/open_clip/zero_shot_classifier.py:20-73]() performs the following steps:
1. **Batching**: Iterates over `classnames` in batches using a `batched` helper [src/open_clip/zero_shot_classifier.py:8-17]() to manage memory.
2. **Templating**: For each class, it applies multiple templates (e.g., "a photo of a {class}", "a rendering of a {class}") [src/open_clip/zero_shot_classifier.py:53]().
3. **Encoding**: Tokenizes the resulting strings and passes them through `model(text=texts)` [src/open_clip/zero_shot_classifier.py:54-55]().
4. **Aggregation**: It averages the embeddings of all templates for a single class and re-normalizes the result to unit length [src/open_clip/zero_shot_classifier.py:62-63]().
5. **Weight Matrix**: Returns a matrix of shape `[embedding_dim, num_classes]` [src/open_clip/zero_shot_classifier.py:64]().

### 2.2 Template System
OpenCLIP uses a template system to format class names into natural language prompts. The repository includes metadata for ImageNet:
* **`OPENAI_IMAGENET_TEMPLATES`**: A set of 80 templates used in the original CLIP paper [src/open_clip/zero_shot_metadata.py:2-83]().
* **`SIMPLE_IMAGENET_TEMPLATES`**: A smaller subset of 7 templates [src/open_clip/zero_shot_metadata.py:88-96]().
* **`IMAGENET_CLASSNAMES`**: The standard 1000 ImageNet class names [src/open_clip/zero_shot_metadata.py:99-138]().

Sources: [src/open_clip/zero_shot_classifier.py:20-73](), [src/open_clip/zero_shot_metadata.py:2-138]()

## 3. Evaluation Pipeline

The training and evaluation orchestration is handled in `src/open_clip_train/zero_shot.py`.

### 3.1 The `zero_shot_eval` Function
This function orchestrates the evaluation on datasets like `imagenet-val` or `imagenet-v2`. It handles:
* **Frequency Logic**: Only runs if `args.zeroshot_frequency` is met [src/open_clip_train/zero_shot.py:95-98]().
* **Classifier Building**: Calls `build_zero_shot_classifier` using the model and metadata [src/open_clip_train/zero_shot.py:124-132]().
* **FSDP Compatibility**: Extracts `image_size` for dummy tensor allocation if using Fully Sharded Data Parallelism [src/open_clip_train/zero_shot.py:138]().

### 3.2 Running the Classifier
The `run_zero_shot_classifier` function [src/open_clip_train/zero_shot.py:21-89]() performs the actual inference loop:
1. **Autocast**: Uses `get_autocast` to match the model's precision [src/open_clip_train/zero_shot.py:23-27]().
2. **Inference**: Extracts `image_features` from the model [src/open_clip_train/zero_shot.py:62]().
3. **Similarity**: Computes logits via `100. * image_features @ classifier` [src/open_clip_train/zero_shot.py:65]().
4. **Metrics**: Computes Top-1 and Top-5 accuracy using the `accuracy` helper [src/open_clip_train/zero_shot.py:15-18]().

### Distributed Execution (FSDP)
When using FSDP, all ranks must participate in the forward calls. Rank 0 iterates through the dataloader and broadcasts a signal to other ranks [src/open_clip_train/zero_shot.py:40-51](). Non-master ranks use `dummy_images` to ensure collective operations remain synchronized [src/open_clip_train/zero_shot.py:35, 58]().

```mermaid
sequenceDiagram
    participant R0 as Rank 0 (Master)
    participant RN as Rank N (Worker)
    participant D as Dataloader
    participant M as FSDP Model

    Note over R0, RN: zero_shot_eval()
    R0->>D: Get Batch
    R0->>RN: Broadcast Signal (1=Continue, 0=Stop)
    
    alt Signal == 1
        R0->>M: model(image=RealImages)
        RN->>M: model(image=DummyImages)
        Note over R0, RN: Collective Ops Sync Weights
        R0->>R0: Calculate Logits & Acc
    else Signal == 0
        Note over R0, RN: Terminate Loop
    end
```

Sources: [src/open_clip_train/zero_shot.py:21-89](), [src/open_clip_train/zero_shot.py:92-164]()

## 4. Comparison of Implementations

OpenCLIP maintains two ways to build the classifier weights:

| Feature | `build_zero_shot_classifier` | `build_zero_shot_classifier_legacy` |
| :--- | :--- | :--- |
| **Batching** | Uses `num_classes_per_batch` [src/open_clip/zero_shot_classifier.py:25]() | One class at a time [src/open_clip/zero_shot_classifier.py:105]() |
| **Efficiency** | Higher GPU utilization; recommended for large class sets | Lower overhead for very small class sets |
| **Logic** | Encodes all templates for a batch of classes at once [src/open_clip/zero_shot_classifier.py:53-55]() | Loops through classes individually [src/open_clip/zero_shot_classifier.py:105-108]() |

Sources: [src/open_clip/zero_shot_classifier.py:20-73](), [src/open_clip/zero_shot_classifier.py:76-121]()

## 5. Summary of Key Functions

*   **`accuracy(output, target, topk)`**: Calculates top-k accuracy for a batch of logits [src/open_clip_train/zero_shot.py:15-18]().
*   **`build_zero_shot_classifier(...)`**: The primary entry point for generating the text-based weight matrix [src/open_clip/zero_shot_classifier.py:20]().
*   **`zero_shot_eval(...)`**: The high-level wrapper used during training to evaluate on ImageNet [src/open_clip_train/zero_shot.py:92]().
*   **`get_model_from_task(model_or_task)`**: Utility to extract the raw model from a training task wrapper [src/open_clip_train/zero_shot.py:11, 103]().

Sources: [src/open_clip_train/zero_shot.py:1-164](), [src/open_clip/zero_shot_classifier.py:1-121]()

---

# Page: SigLIP Models

# SigLIP Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/loss.py](src/open_clip/loss.py)
- [src/open_clip/model_configs/ViT-B-16-SigLIP2.json](src/open_clip/model_configs/ViT-B-16-SigLIP2.json)
- [src/open_clip/model_configs/ViT-L-16-SigLIP2-512.json](src/open_clip/model_configs/ViT-L-16-SigLIP2-512.json)
- [src/open_clip/model_configs/ViT-SO400M-14-SigLIP-378.json](src/open_clip/model_configs/ViT-SO400M-14-SigLIP-378.json)
- [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2-378.json](src/open_clip/model_configs/ViT-SO400M-14-SigLIP2-378.json)
- [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json](src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json)
- [src/open_clip/model_configs/ViT-SO400M-16-SigLIP-i18n-256.json](src/open_clip/model_configs/ViT-SO400M-16-SigLIP-i18n-256.json)
- [src/open_clip/model_configs/ViT-SO400M-16-SigLIP2-256.json](src/open_clip/model_configs/ViT-SO400M-16-SigLIP2-256.json)
- [src/open_clip/task/siglip_task.py](src/open_clip/task/siglip_task.py)
- [tests/test_siglip_chunked_loss.py](tests/test_siglip_chunked_loss.py)

</details>



## Purpose and Scope

This document provides a technical overview of SigLIP (Sigmoid Loss for Image-text Pairs) models within the OpenCLIP framework. It details the specialized `SigLipLoss` implementation, the `SigLIPTask` abstraction for training, memory-efficient chunked computation, and the configuration patterns for SigLIP and SigLIP2 variants.

## What is SigLIP?

SigLIP is a variant of CLIP that replaces the standard softmax-normalized contrastive loss (InfoNCE) with a pairwise sigmoid-based loss. This approach decouples the batch size from the normalization, allowing for more stable training at scale and improved performance on various benchmarks.

```mermaid
graph TD
    subgraph "SigLIP Architecture & Data Flow"
        Img["Image Input"] --> VisionEncoder["Vision Encoder (ViT/timm)"]
        Txt["Text Input"] --> TextEncoder["CustomTextCLIP / TextTransformer"]
        
        VisionEncoder --> ImgFeat["image_features"]
        TextEncoder --> TxtFeat["text_features"]
        
        ImgFeat --> SigLoss["SigLipLoss.forward()"]
        TxtFeat --> SigLoss
        
        subgraph "SigLipLoss Internal Logic"
            SigLoss --> Sim["Similarity = (dot product * scale) + bias"]
            Sim --> Sigmoid["Sigmoid Activation"]
            Sigmoid --> BinCE["Binary Cross Entropy"]
        end
        
        BinCE --> LossValue["Final Loss"]
    end
```

Sources: [src/open_clip/loss.py:236-258](), [src/open_clip/task/siglip_task.py:8-12]()

## SigLIP Loss Implementation

The core of SigLIP is the `SigLipLoss` class [src/open_clip/loss.py:236](). Unlike standard `ClipLoss`, it utilizes a learned `logit_bias` in addition to `logit_scale`.

### Key Components:
- **Sigmoid Contrastive Learning**: Instead of treating the task as a multi-class classification problem (softmax), it treats it as a series of binary classification problems for every pair in the batch.
- **Initialization**: SigLIP models typically initialize `logit_bias` to -10 [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json:3]().
- **Ground Truth**: The ground truth is a matrix where the diagonal (matching pairs) is 1 and off-diagonals are -1 [src/open_clip/loss.py:330-335]().

### Memory Optimization: Chunked Loss
To handle large batch sizes without exhausting GPU memory during the logit matrix computation, `SigLipLoss` supports a chunked computation path [src/open_clip/loss.py:270-316](). When `chunk_size > 0`, the loss iterates through the batch in blocks, calculating gradients incrementally.

```python
# From src/open_clip/loss.py
# If chunk_size is set, the loss is computed in blocks to save memory
if self.chunk_size > 0:
    # ... chunked logic ...
    for i in range(0, num_logits, self.chunk_size):
        # compute a slice of the similarity matrix
```

Sources: [src/open_clip/loss.py:236-347](), [tests/test_siglip_chunked_loss.py:24-32]()

## SigLIP Task and Distributed Patterns

The `SigLIPTask` class [src/open_clip/task/siglip_task.py:8]() encapsulates the model and loss for the training pipeline. It defaults to using `SigLipLoss` [src/open_clip/task/siglip_task.py:35-42]().

### Distributed Ring Communication
For massive-scale training across multiple GPUs, SigLIP supports a "ring" implementation for feature gathering [src/open_clip/loss.py:255](). This avoids the memory spike associated with `all_gather` by passing feature chunks around a logical ring of devices.

```mermaid
graph LR
    subgraph "Distributed Feature Exchange (dist_impl='ring')"
        GPU0["GPU 0"] -- "Send Text Feats" --> GPU1["GPU 1"]
        GPU1 -- "Send Text Feats" --> GPU2["GPU 2"]
        GPU2 -- "Send Text Feats" --> GPU3["GPU 3"]
        GPU3 -- "Send Text Feats" --> GPU0
    end
    
    subgraph "Computation per GPU"
        LocalImg["Local Image Feats"]
        IncomingTxt["Incoming Text Feats"]
        LocalImg -- "Dot Product" --> PartialLogits["Partial Logit Block"]
    end
```

Sources: [src/open_clip/loss.py:245-255](), [src/open_clip/task/siglip_task.py:38-42]()

## SigLIP2 and Model Configurations

The SigLIP2 models introduce further refinements, often using larger Vision Transformers (e.g., `SO400M`) and high-resolution inputs.

### Architectural Shifts
SigLIP configurations (SigLIP and SigLIP2) differ significantly from standard CLIP:
- **No Causal Mask**: The text encoder often disables the causal mask (`"no_causal_mask": true`), allowing tokens to attend bi-directionally [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json:23]().
- **Pooling Strategy**: They typically use `"last"` token pooling for text [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json:25]() and `"map"` (Multihead Attention Pooling) for vision [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json:9]().
- **Large Vocabularies**: SigLIP2 models often utilize a 256,000 token vocabulary [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json:14]().

### Preprocessing: Squash Resize
SigLIP models frequently utilize a "squash" resize mode in preprocessing (setting `resize_mode="squash"` in transforms). This resizes the image to the target resolution without cropping, preserving the full aspect ratio context at the cost of geometric distortion.

### Common Model Variants

| Config Name | Image Size | Vision Encoder (timm) | Text Width |
|-------------|------------|-----------------------|------------|
| `ViT-B-16-SigLIP2` | 224 | `vit_base_patch16_siglip_224` | 768 |
| `ViT-L-16-SigLIP2-512` | 512 | `vit_large_patch16_siglip_512` | 1024 |
| `ViT-SO400M-14-SigLIP2` | 224 | `vit_so400m_patch14_siglip_224` | 1152 |
| `ViT-SO400M-14-SigLIP2-378`| 378 | `vit_so400m_patch14_siglip_378` | 1152 |

Sources: [src/open_clip/model_configs/ViT-B-16-SigLIP2.json](), [src/open_clip/model_configs/ViT-L-16-SigLIP2-512.json](), [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json](), [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2-378.json]()

## Implementation Mapping

The following diagram maps high-level SigLIP concepts to their specific implementation classes and files within the OpenCLIP repository.

```mermaid
classDiagram
    class SigLIP_Logic {
        <<System Concept>>
    }

    class SigLipLoss {
        +forward(image_features, text_features)
        +_loss(image_features, text_features)
        -chunk_size: int
    }
    
    class SigLIPTask {
        +model: nn.Module
        +loss: SigLipLoss
    }

    class ModelConfig {
        +init_logit_bias: -10
        +no_causal_mask: true
    }

    SigLIP_Logic ..> SigLipLoss : implemented_in src/open_clip/loss.py
    SigLIP_Logic ..> SigLIPTask : orchestrated_by src/open_clip/task/siglip_task.py
    SigLIP_Logic ..> ModelConfig : configured_via src/open_clip/model_configs/*.json
```

Sources: [src/open_clip/loss.py:236](), [src/open_clip/task/siglip_task.py:8](), [src/open_clip/model_configs/ViT-SO400M-14-SigLIP2.json]()

---

# Page: Multilingual Models

# Multilingual Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LOW_ACC.md](docs/LOW_ACC.md)
- [docs/PRETRAINED.md](docs/PRETRAINED.md)
- [docs/model_profile.csv](docs/model_profile.csv)
- [docs/openclip_classification_results.csv](docs/openclip_classification_results.csv)
- [docs/openclip_multilingual_retrieval_results.csv](docs/openclip_multilingual_retrieval_results.csv)
- [docs/openclip_results.csv](docs/openclip_results.csv)
- [docs/openclip_retrieval_results.csv](docs/openclip_retrieval_results.csv)
- [src/open_clip/hf_configs.py](src/open_clip/hf_configs.py)
- [src/open_clip/hf_model.py](src/open_clip/hf_model.py)
- [src/open_clip/model_configs/ViT-H-14-378-quickgelu.json](src/open_clip/model_configs/ViT-H-14-378-quickgelu.json)
- [src/open_clip/model_configs/ViT-H-14-worldwide-378.json](src/open_clip/model_configs/ViT-H-14-worldwide-378.json)
- [src/open_clip/model_configs/ViT-H-14-worldwide-quickgelu.json](src/open_clip/model_configs/ViT-H-14-worldwide-quickgelu.json)
- [src/open_clip/model_configs/ViT-H-14-worldwide.json](src/open_clip/model_configs/ViT-H-14-worldwide.json)
- [src/open_clip/model_configs/ViT-L-14-worldwide-quickgelu.json](src/open_clip/model_configs/ViT-L-14-worldwide-quickgelu.json)
- [src/open_clip/model_configs/ViT-L-14-worldwide.json](src/open_clip/model_configs/ViT-L-14-worldwide.json)
- [src/open_clip/model_configs/ViT-bigG-14-worldwide-378.json](src/open_clip/model_configs/ViT-bigG-14-worldwide-378.json)
- [src/open_clip/model_configs/ViT-bigG-14-worldwide.json](src/open_clip/model_configs/ViT-bigG-14-worldwide.json)
- [src/open_clip/model_configs/nllb-clip-base-siglip.json](src/open_clip/model_configs/nllb-clip-base-siglip.json)
- [src/open_clip/model_configs/nllb-clip-base.json](src/open_clip/model_configs/nllb-clip-base.json)
- [src/open_clip/model_configs/nllb-clip-large-siglip.json](src/open_clip/model_configs/nllb-clip-large-siglip.json)
- [src/open_clip/model_configs/nllb-clip-large.json](src/open_clip/model_configs/nllb-clip-large.json)
- [src/open_clip/model_configs/roberta-ViT-B-32.json](src/open_clip/model_configs/roberta-ViT-B-32.json)
- [src/open_clip/model_configs/xlm-roberta-base-ViT-B-32.json](src/open_clip/model_configs/xlm-roberta-base-ViT-B-32.json)
- [src/open_clip/model_configs/xlm-roberta-large-ViT-H-14.json](src/open_clip/model_configs/xlm-roberta-large-ViT-H-14.json)
- [tests/test_hf_model.py](tests/test_hf_model.py)

</details>



## Introduction

This page documents the multilingual model capabilities within OpenCLIP, explaining how these models enable cross-lingual visual understanding and retrieval. Unlike standard CLIP models that are primarily trained on English text-image pairs, multilingual models support multiple languages for text-image alignment by leveraging multilingual transformer architectures as text encoders.

For information about non-multilingual models, see the general [Model Architecture](./2.1) page.

## Multilingual Models Overview

OpenCLIP supports several types of multilingual models that extend CLIP's vision-language capabilities to hundreds of languages. These models replace the standard English-focused `TextTransformer` with multilingual transformer models from Hugging Face via the `HFTextEncoder` adapter [src/open_clip/hf_model.py:96-108]().

### Conceptual Flow

The following diagram illustrates how multilingual models bridge the gap between various natural languages and visual representations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Lang1["English Text"]
        Lang2["Spanish Text"]
        Lang3["Japanese Text"]
        LangN["N-Languages Text"]
    end

    subgraph "Code Entity Space"
        HF_Tok["HFTokenizer / AutoTokenizer"]
        HF_Enc["HFTextEncoder"]
        Pool["_POOLERS (Mean/Max/Cls)"]
        Proj["HFTextEncoder.proj (Linear/MLP)"]
    end

    Lang1 --> HF_Tok
    Lang2 --> HF_Tok
    Lang3 --> HF_Tok
    LangN --> HF_Tok

    HF_Tok -->|"input_ids"| HF_Enc
    HF_Enc -->|"BaseModelOutput"| Pool
    Pool -->|"pooled_out"| Proj
    Proj -->|"projected"| JointSpace["Multimodal Embedding Space"]
    
    VisionEnc["VisionTransformer / ConvNeXt"] --> JointSpace
    Image["Image Data"] --> VisionEnc
```
Sources: [src/open_clip/hf_model.py:153-169](), [src/open_clip/hf_configs.py:1-67](), [docs/PRETRAINED.md:102-114]()

## Architecture and Implementation

Multilingual models in OpenCLIP use the Hugging Face integration to support various transformer models. The `HFTextEncoder` class serves as the primary adapter.

### HFTextEncoder and Poolers

The `HFTextEncoder` wraps `transformers.AutoModel` [src/open_clip/hf_model.py:120-130](). It handles the data flow from raw token IDs to the final projected embedding.

```mermaid
sequenceDiagram
    participant User
    participant Model as HFTextEncoder
    participant HF as transformers.AutoModel
    participant P as _POOLERS
    participant J as nn.Linear/Identity

    User->>Model: forward(input_ids)
    Model->>Model: Create attn_mask (x != pad_token_id)
    Model->>HF: forward(input_ids, attention_mask)
    HF-->>Model: BaseModelOutput (last_hidden_state)
    Model->>P: forward(output, attn_mask)
    P-->>Model: pooled_vector
    Model->>J: forward(pooled_vector)
    J-->>User: projected_embedding
```
Sources: [src/open_clip/hf_model.py:153-169](), [src/open_clip/hf_model.py:46-93]()

### Pooling Strategies

OpenCLIP implements several pooling strategies to convert sequence-level representations to a single vector:

| Pooler Name | Implementation Class | Description |
|:---|:---|:---|
| `mean_pooler` | `MeanPooler` | Averages hidden states weighted by attention mask [src/open_clip/hf_model.py:46-51](). |
| `max_pooler` | `MaxPooler` | Takes the maximum value across the sequence [src/open_clip/hf_model.py:55-60](). |
| `cls_pooler` | `ClsPooler` | Extracts the CLS token (index 0) or uses `pooler_output` if available [src/open_clip/hf_model.py:64-79](). |

The default pooler is determined by the `arch_dict` in `hf_configs.py` based on the Hugging Face `model_type` [src/open_clip/hf_model.py:131-138]().

## Available Multilingual Models

### XLM-RoBERTa Based Models
These models utilize the XLM-RoBERTa architecture, which is pretrained on 100+ languages.

*   **`xlm-roberta-base-ViT-B-32`**: Trained on the full LAION-5B dataset [docs/PRETRAINED.md:104-106]().
*   **`xlm-roberta-large-ViT-H-14`**: Trained using the **LiT** (Locked-image Tuning) methodology [docs/PRETRAINED.md:110-114](). The image tower was initialized from an English OpenCLIP `ViT-H-14` and frozen, while the text tower was initialized from `xlm-roberta-large` and fine-tuned [docs/PRETRAINED.md:112]().

### NLLB-CLIP Models
NLLB (No Language Left Behind) models support over 200 languages. OpenCLIP provides several variants, including those paired with SigLIP vision encoders.

| Config Name | Vision Encoder | Text Encoder | Parameters (M) |
|:---|:---|:---|:---|
| `nllb-clip-base` | ViT-B/32 | NLLB-200 (600M) | 501.89 [docs/model_profile.csv:60]() |
| `nllb-clip-large` | ViT-H/14 | NLLB-200 (1.3B) | 1399.22 [docs/model_profile.csv:81]() |
| `nllb-clip-base-siglip` | ViT-B/16 (384) | NLLB-200 (600M) | 507.47 [docs/model_profile.csv:68]() |
| `nllb-clip-large-siglip` | ViT-SO400M/14 (384) | NLLB-200 (1.3B) | 1195.50 [docs/model_profile.csv:82]() |

### Worldwide Models
The "worldwide" series uses `facebook/xlm-v-base` as a tokenizer and specialized text configurations to support global scale retrieval [src/open_clip/model_configs/ViT-bigG-14-worldwide.json:12-19]().

## Model Performance & Benchmarks

Multilingual models are evaluated on specialized benchmarks like **CrossModal3600** for retrieval across dozens of languages.

### Multilingual Retrieval (CrossModal3600)
The `nllb-clip-large-siglip` model currently holds the highest average performance among multilingual variants in the registry [docs/openclip_multilingual_retrieval_results.csv:1-2]().

| Model | Avg R@1 | Avg R@5 | Avg R@10 |
|:---|:---|:---|:---|
| `nllb-clip-large-siglip` | 0.608 | 0.831 | 0.892 |
| `nllb-clip-base-siglip` | 0.554 | 0.796 | 0.864 |
| `xlm-roberta-large-ViT-H-14` | 0.492 | 0.730 | 0.815 |

Sources: [docs/openclip_multilingual_retrieval_results.csv:1-10](), [docs/openclip_retrieval_results.csv:15]()

### Zero-Shot Accuracy
Multilingual models allow for zero-shot classification in non-English languages. For example, `xlm-roberta-base-ViT-B-32` achieves 43% on ImageNet-1k Italian and 37% on ImageNet-1k Japanese, significantly outperforming English-only models on these subsets [docs/PRETRAINED.md:106]().

## Training Methodology: Locked-image Tuning (LiT)

Many multilingual models in OpenCLIP are trained using the LiT approach [docs/PRETRAINED.md:112]().

1.  **Frozen Vision Tower**: A high-quality pretrained vision encoder (e.g., `ViT-H/14` from English LAION-2B training) is used and its parameters are locked [docs/PRETRAINED.md:112]().
2.  **Unfrozen Text Tower**: A multilingual text encoder (e.g., `xlm-roberta-large`) is fine-tuned to align its embeddings with the fixed visual space [docs/PRETRAINED.md:112]().
3.  **Efficiency**: This method reduces training costs by approximately 3x compared to training both towers from scratch [docs/PRETRAINED.md:112]().

## Configuration Example

Multilingual models are defined in JSON configs. For example, `roberta-ViT-B-32.json` specifies the Hugging Face model and tokenizer names:

```json
{
    "embed_dim": 512,
    "vision_cfg": {
        "image_size": 224,
        "layers": 12,
        "width": 768,
        "patch_size": 32
    },
    "text_cfg": {
        "hf_model_name": "roberta-base",
        "hf_tokenizer_name": "roberta-base",
        "hf_pooler_type": "mean_pooler"
    }
}
```
Sources: [src/open_clip/model_configs/roberta-ViT-B-32.json:1-15]()

### Tokenization
When using these models, the `HFTokenizer` is automatically instantiated if `hf_tokenizer_name` is present in the config [src/open_clip/model_configs/ViT-bigG-14-worldwide.json:12](). This tokenizer uses the `transformers` library to handle complex multilingual scripts and vocabularies.

Sources: [src/open_clip/hf_model.py:119-121](), [src/open_clip/model_configs/roberta-ViT-B-32.json:10-14]()

---

# Page: CLIPA Models

# CLIPA Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clipa.md](docs/clipa.md)
- [docs/clipa_acc_compute.png](docs/clipa_acc_compute.png)
- [docs/clipa_reduce_image_token.png](docs/clipa_reduce_image_token.png)
- [docs/clipa_reduce_text_token.png](docs/clipa_reduce_text_token.png)
- [docs/inverse_scaling_law.png](docs/inverse_scaling_law.png)
- [docs/script_examples/clipa/vit_b16/i50_t16_finetune.sh](docs/script_examples/clipa/vit_b16/i50_t16_finetune.sh)
- [docs/script_examples/clipa/vit_b16/i50_t16_pretrain.sh](docs/script_examples/clipa/vit_b16/i50_t16_pretrain.sh)
- [docs/script_examples/clipa/vit_l16/i17_t16_finetune.sh](docs/script_examples/clipa/vit_l16/i17_t16_finetune.sh)
- [docs/script_examples/clipa/vit_l16/i37_t8_pretrain.sh](docs/script_examples/clipa/vit_l16/i37_t8_pretrain.sh)
- [docs/script_examples/clipav2/vit_h14/i257_t32_finetunex4.sh](docs/script_examples/clipav2/vit_h14/i257_t32_finetunex4.sh)
- [docs/script_examples/clipav2/vit_h14/i50_t8_pretrain.sh](docs/script_examples/clipav2/vit_h14/i50_t8_pretrain.sh)
- [docs/script_examples/clipav2/vit_h14/i577_t32_finetunex1.sh](docs/script_examples/clipav2/vit_h14/i577_t32_finetunex1.sh)
- [scripts/clipav1_vit_l16_i37_t8.sh](scripts/clipav1_vit_l16_i37_t8.sh)
- [scripts/clipav2_vit_h14_i84_224_336_cl32_gap_datacomp1b.sh](scripts/clipav2_vit_h14_i84_224_336_cl32_gap_datacomp1b.sh)
- [scripts/h14_84_8_pretrain.sh](scripts/h14_84_8_pretrain.sh)
- [src/open_clip/model_configs/ViT-bigG-14-CLIPA.json](src/open_clip/model_configs/ViT-bigG-14-CLIPA.json)

</details>



This page documents CLIPA (CLIP-Accelerated) models in OpenCLIP, which apply the inverse scaling law to CLIP training by reducing token lengths. CLIPA significantly accelerates training while maintaining strong performance, making it possible to train competitive vision-language models with limited computing resources.

## Overview and Inverse Scaling Law

CLIPA is based on the discovery of an **inverse scaling law** for CLIP training: larger image/text encoders can be effectively trained with shorter sequence lengths of image/text tokens [docs/clipa.md:1-5](). This finding allows for training high-performance models using academic resources rather than massive industrial clusters [docs/clipa.md:9-11]().

### Efficiency Metrics
On an A100 eight-GPU server, CLIPA models achieve zero-shot top-1 ImageNet accuracies of:
*   **63.2%** in ~2 days [docs/clipa.md:10-11]().
*   **67.8%** in ~3 days [docs/clipa.md:11-11]().
*   **69.3%** in ~4 days [docs/clipa.md:11-11]().

CLIPA-v2 H/14 reaches **81.8%** zero-shot ImageNet accuracy with a total budget of less than $15,000 [docs/clipa.md:13-14]().

### Natural Language Space to Code Entity Space: Training Logic
The following diagram maps the high-level CLIPA concepts to the specific execution parameters used in the `open_clip_train.main` module.

```mermaid
graph TD
    subgraph "CLI Parameters (open_clip_train.main)"
        ImageSize["--force-image-size"]
        PatchDrop["--force-patch-dropout"]
        ModelParam["--model"]
        PretrainParam["--pretrained"]
    end

    subgraph "CLIPA Concepts"
        InvScaling["Inverse Scaling Law"]
        ImgRed["Image Token Reduction"]
        TwoStage["Two-Stage Workflow"]
    end

    InvScaling -->|Implemented via| ImageSize
    ImgRed -->|Resize Strategy| ImageSize
    ImgRed -->|Random Mask Strategy| PatchDrop
    TwoStage -->|Stage 1: Pretrain| ModelParam
    TwoStage -->|Stage 2: Resume| PretrainParam

    style ImageSize stroke-dasharray: 5 5
    style PatchDrop stroke-dasharray: 5 5
```
Sources: [docs/script_examples/clipa/vit_l16/i37_t8_pretrain.sh:1-26](), [docs/script_examples/clipav2/vit_h14/i257_t32_finetunex4.sh:4-32]()

## Token Reduction Strategies

The quality of the scaling law is determined by the strategy used to reduce image and text sequence lengths [docs/clipa.md:5-6]().

### Image Token Reduction
1.  **Resize**: Specified via `--force-image-size` [docs/clipa.md:29-29](). This reduces the spatial resolution of the input image, thereby reducing the number of patches processed by the Vision Transformer. This strategy generally performs best as it retains global image information [docs/clipa.md:29-29]().
2.  **Random Mask**: Specified via `--force-patch-dropout` [docs/clipa.md:31-31](). Randomly masks out image patches to reduce sequence length.
3.  **Grid/Block Mask**: Experimental strategies that preserve patches in specific patterns (e.g., 2x2 grids) [docs/clipa.md:33-36]().

### Text Token Reduction
Text reduction is configured within the `text_cfg` of the model configuration JSON [docs/clipa.md:40-41]().

*   **Syntax Mask**: Specified as `"text_mask": "syntax"` [docs/clipa.md:40-40](). It prioritizes retaining nouns, followed by adjectives, then other words using NLTK [docs/clipa.md:40-42]().
*   **Truncate**: The default OpenCLIP setting which selects the first N tokens [docs/clipa.md:44-45]().
*   **Random/Block Mask**: Randomly drops tokens or preserves consecutive sequences [docs/clipa.md:46-49]().

### Configuration Mapping
The model configuration for CLIPA (e.g., `ViT-bigG-14-CLIPA.json`) defines the architecture constraints that enable these reductions.

```mermaid
graph LR
    subgraph "ViT-bigG-14-CLIPA.json"
        VisionCfg["vision_cfg"]
        TextCfg["text_cfg"]
        TokKwargs["tokenizer_kwargs"]
    end

    VisionCfg -->|"image_size: 224"| VSize["Base Resolution"]
    TextCfg -->|"context_length: 32"| TLen["Reduced Seq Length"]
    TextCfg -->|"no_causal_mask: true"| Masking["Attention Behavior"]
    TokKwargs -->|"strip_sep_token: true"| TokProc["Token Processing"]

    VSize -.->|Overridden by| CLI_ForceSize["--force-image-size"]
```
Sources: [src/open_clip/model_configs/ViT-bigG-14-CLIPA.json:1-27](), [docs/clipa.md:40-41]()

## Training Workflow

CLIPA uses a two-stage training pipeline: **Pre-training** with reduced tokens and **Fine-tuning** with full tokens [docs/clipa.md:69-76]().

### Stage 1: Pre-training
Models are typically pre-trained for 6 epochs on datasets like LAION-400M using significantly reduced input sizes [docs/clipa.md:83-83]().
*   **Example (ViT-L/16)**: Uses `--force-image-size 96` to reduce image tokens [docs/script_examples/clipa/vit_l16/i37_t8_pretrain.sh:21-21]().
*   **Learning Rate**: Often higher (e.g., `1.024e-3`) to account for shorter sequences [docs/script_examples/clipa/vit_l16/i37_t8_pretrain.sh:7-7]().

### Stage 2: Fine-tuning
The pre-trained checkpoint is fine-tuned for a short duration (e.g., 0.36 to 1 epoch) using full sequence lengths [docs/clipa.md:83-83]().
*   **Resolution**: Increased back to standard (e.g., 224 or 336) [docs/script_examples/clipav2/vit_h14/i577_t32_finetunex4.sh:26-26]().
*   **Checkpoint**: Loaded via the `--pretrained` flag [docs/script_examples/clipa/vit_b16/i50_t16_finetune.sh:18-18]().

### Summary Table: Training Stages
| Stage | Epochs | Image Size | Text Masking | Key CLI Flag |
| :--- | :--- | :--- | :--- | :--- |
| **Pre-train** | ~6-32 | Reduced (e.g. 84, 96, 112) | Syntax/Random | `--force-image-size` |
| **Fine-tune** | < 1-4 | Standard (224, 336) | Truncate | `--pretrained` |

Sources: [docs/clipa.md:69-80](), [docs/script_examples/clipa/vit_l16/i37_t8_pretrain.sh:1-26](), [docs/script_examples/clipav2/vit_h14/i50_t8_pretrain.sh:1-30]()

## CLIPA-v2

CLIPA-v2 scales the approach to larger models (ViT-H/14 and ViT-bigG/14) and larger datasets (LAION-2B or DataComp-1B) [docs/clipa.md:99-104]().

### Technical Specifics (ViT-H/14)
*   **Pre-training**: 32 epochs at image size 84 [docs/script_examples/clipav2/vit_h14/i50_t8_pretrain.sh:18-25]().
*   **Fine-tuning**: Multi-stage fine-tuning increasing resolution from 224 to 336 [docs/script_examples/clipav2/vit_h14/i257_t32_finetunex4.sh:26-26](), [docs/script_examples/clipav2/vit_h14/i577_t32_finetunex1.sh:26-26]().
*   **Architecture Adjustments**: Uses Global Average Pooling (GAP) as indicated by model names like `ViT-H-14-CL8-Syntax-GAP` [docs/script_examples/clipav2/vit_h14/i50_t8_pretrain.sh:20-20]().

### Implementation Note
The original CLIPA-v2 experiments were conducted in JAX/TPU. The provided PyTorch scripts in `docs/script_examples/clipav2/` are translated from JAX configurations and should be used with discretion [docs/clipa.md:101-103]().

Sources: [docs/clipa.md:99-104](), [docs/script_examples/clipav2/vit_h14/i50_t8_pretrain.sh:1-30](), [docs/script_examples/clipav2/vit_h14/i257_t32_finetunex4.sh:1-32]()

---

# Page: Publishing Models

# Publishing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)

</details>



This document covers the process of publishing models trained with OpenCLIP to make them available to the community. The primary focus is on pushing models to the Hugging Face Hub, which is the recommended way to share and distribute OpenCLIP models. This page also includes information about creating model cards, weight conversion utilities, and GitHub releases.

## Overview of Model Publishing

OpenCLIP provides robust tools for publishing models to the Hugging Face Hub, which serves as the primary distribution platform for pretrained models. The model publishing process involves preparing a model for publication, configuring metadata, and pushing weights in multiple formats.

### Publishing Architecture

The following diagram maps the logical publishing steps to the specific code entities in `src/open_clip/push_to_hf_hub.py` and `src/open_clip/factory.py`.

```mermaid
flowchart TD
    subgraph "Model Preparation"
        A["create_model_from_pretrained()"] --> B["get_model_config()"]
        A --> C["get_tokenizer()"]
    end
    
    subgraph "Serialization & Storage"
        D["save_for_hf()"] --> E["safetensors.torch.save_file()"]
        D --> F["torch.save()"]
        D --> G["save_config_for_hf()"]
        G --> H["open_clip_config.json"]
    end
    
    subgraph "HF Hub Interaction"
        I["push_to_hf_hub()"] --> J["huggingface_hub.create_repo()"]
        I --> K["generate_readme()"]
        I --> L["huggingface_hub.upload_folder()"]
    end

    A --> D
    D --> I
```

Sources: [src/open_clip/push_to_hf_hub.py:85-153](), [src/open_clip/push_to_hf_hub.py:156-206](), [src/open_clip/__init__.py:14-14]()

## Publishing to Hugging Face Hub

### Model Saving Structure

When pushing a model to the Hugging Face Hub via `save_for_hf`, OpenCLIP organizes the files to ensure compatibility with both the `open_clip` library and standard Hugging Face workflows.

| File | Code Entity / Source | Purpose |
|:---|:---|:---|
| `pytorch_model.bin` | `HF_WEIGHTS_NAME` | Standard PyTorch pickle weights. |
| `model.safetensors` | `HF_SAFE_WEIGHTS_NAME` | Secure, zero-copy tensor serialization. |
| `open_clip_config.json` | `save_config_for_hf()` | Contains `model_cfg` and `preprocess_cfg`. |
| `README.md` | `generate_readme()` | Model card with metadata and usage tags. |

Sources: [src/open_clip/push_to_hf_hub.py:30-30](), [src/open_clip/push_to_hf_hub.py:35-56](), [src/open_clip/push_to_hf_hub.py:58-83]()

### The push_to_hf_hub CLI

OpenCLIP includes a command-line interface for publishing. Key parameters include:

*   `--model`: The architecture name (e.g., `ViT-B-32`).
*   `--pretrained`: The local checkpoint path or pretrained tag.
*   `--repo-id`: The target HF Hub repository (e.g., `mlfoundations/my-model`).
*   `--hf-tokenizer-self`: If set, `model_config['text_cfg']['hf_tokenizer_name']` is updated to point to the new repo ID, making the model self-contained.

Sources: [src/open_clip/push_to_hf_hub.py:190-192](), [src/open_clip/push_to_hf_hub.py:262-316]()

## Weight Conversion Utilities

OpenCLIP supports publishing models derived from other frameworks, specifically JAX/Flax models from Google's `big_vision` repository (e.g., SigLIP).

### JAX to PyTorch Conversion

The function `load_big_vision_weights` handles the conversion of `.npz` or `.npy` checkpoints into OpenCLIP-compatible `CustomTextCLIP` models.

```mermaid
sequenceDiagram
    participant NP as ".npz Checkpoint"
    participant Conv as "load_big_vision_weights()"
    participant Timm as "timm.layers"
    participant Model as "CustomTextCLIP"

    NP->>Conv: Load numpy arrays
    Conv->>Timm: resample_patch_embed()
    Conv->>Timm: resample_abs_pos_embed()
    Conv->>Conv: Transpose [H, W, C, O] to [O, C, H, W]
    Conv->>Model: copy_() to visual.blocks
    Conv->>Model: copy_() to text.transformer
```

Sources: [src/open_clip/convert.py:13-18](), [src/open_clip/convert.py:35-114](), [src/open_clip/factory.py:183-187]()

### Model Configuration Mapping

When publishing, the `save_config_for_hf` function extracts preprocessing metadata from the model's `visual` tower to ensure the published model includes correct normalization and resizing parameters.

Sources: [src/open_clip/push_to_hf_hub.py:35-56](), [src/open_clip/model.py:17-17]()

## GitHub Releases and CI/CD

The repository utilizes a GitHub Action workflow (`python-publish.yml`) to automate the release of the `open_clip_torch` package to PyPI and the creation of GitHub releases.

### python-publish Workflow

This workflow is triggered on every push to the `main` branch. It performs the following logic:

1.  **Regex Match**: It checks the commit message for the pattern `^Release ([^ ]+)`.
2.  **Release Creation**: If a match is found (e.g., "Release 2.31.0"), it uses `softprops/action-gh-release` to create a tag `v2.31.0`.
3.  **PyPI Upload**: It builds the source distribution and wheel using `python -m build` and uploads them to PyPI using `twine`.

Sources: [.github/workflows/python-publish.yml:1-38]()

## Model Cards and Metadata

OpenCLIP generates standardized `README.md` files for the Hub via `generate_readme`. This function populates YAML metadata blocks that enable the "OpenCLIP" library tag on Hugging Face.

| Metadata Key | Default / Source |
|:---|:---|
| `library_name` | `open_clip` |
| `pipeline_tag` | `zero-shot-image-classification` |
| `tags` | `clip` (default) |

Sources: [src/open_clip/push_to_hf_hub.py:209-259](), [README.md:66-66]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-test.txt](requirements-test.txt)
- [requirements-training.txt](requirements-training.txt)
- [requirements.txt](requirements.txt)
- [tests/test_inference_simple.py](tests/test_inference_simple.py)
- [tests/test_training_simple.py](tests/test_training_simple.py)

</details>



This document provides information for developers who want to contribute to the OpenCLIP project. It covers the development environment setup, repository structure, contributing guidelines, and provides an overview of the testing infrastructure. For more detailed information on specific topics, see the related pages: [Testing](#6.1), [CI/CD Pipeline](#6.2), and [Adding New Models](#6.3).

## Development Environment Setup

Setting up a proper development environment is essential for working with OpenCLIP. The repository defines its dependencies and build system in `pyproject.toml` [pyproject.toml:1-44]().

### Local Development Environment

The recommended approach is to set up a virtual environment and install OpenCLIP in development mode:

1. Create and activate a Python virtual environment:

```bash
python3 -m venv .env
source .env/bin/activate
```

2. Install the package in development mode:

```bash
# Install directly with pip in editable mode
pip install -e .
```

### Installing Development Dependencies

Depending on your development focus, you may need additional dependencies defined in `pyproject.toml` under `optional-dependencies` [pyproject.toml:47-61]():

```bash
# For training-related development (includes webdataset, pandas, transformers)
pip install -e .[training]
```

```bash
# For test-related development (includes pytest, pytest-split, and training deps)
pip install -e .[test]
```

Sources: [pyproject.toml:35-61](), [requirements.txt:1-9](), [requirements-training.txt:1-13](), [requirements-test.txt:1-6]()

## Repository Structure

The OpenCLIP repository is structured to separate core components from training infrastructure. The build system includes both `src/open_clip` and `src/open_clip_train` in the package [pyproject.toml:71-74]().

### Repository Organization Diagram

```mermaid
graph TD
    subgraph "Repository_Root"
        PT["pyproject.toml"]
        SRC["src/"]
        TESTS["tests/"]
        GITHUB[".github/"]
    end
    
    subgraph "Source_Code_Entity_Space"
        SRC --> OPEN_CLIP["open_clip/"]
        SRC --> TRAIN["open_clip_train/"]
        
        OPEN_CLIP --> MODELS["models/"]
        OPEN_CLIP --> TOKENIZER["tokenizer.py"]
        OPEN_CLIP --> FACTORY["factory.py"]
        OPEN_CLIP --> LOSS["loss.py"]
        OPEN_CLIP --> MODEL_CFG["model_configs/"]
        
        TRAIN --> MAIN["open_clip_train/main.py"]
        TRAIN --> DATA["open_clip_train/data.py"]
        TRAIN --> DIST["open_clip_train/distributed.py"]
        TRAIN --> SCHEDULER["open_clip_train/scheduler.py"]
    end
    
    subgraph "Testing_Infrastructure"
        TESTS --> TEST_INF["test_inference_simple.py"]
        TESTS --> TEST_TRAIN["test_training_simple.py"]
        TESTS --> TEST_UTIL["util_test.py"]
    end
    
    subgraph "CI_CD_Workflows"
        GITHUB --> WORKFLOWS["workflows/"]
        WORKFLOWS --> CI["ci.yml"]
    end
```

The repository consists of two main Python packages:

1. `open_clip` - Core models and inference functionality.
2. `open_clip_train` - Training infrastructure, orchestrated primarily via `main.py` [tests/test_training_simple.py:6-6]().

Sources: [pyproject.toml:71-74](), [tests/test_training_simple.py:6-6]()

## Development Workflow

### Making Changes to OpenCLIP

When contributing to OpenCLIP, follow these general steps:

1. **Fork the repository**: Create a fork of the OpenCLIP repository on GitHub.
2. **Create a branch**: Make a branch for your changes.
3. **Implement changes**: Make your code changes, including appropriate tests.
4. **Run tests locally**: Ensure all tests pass using `pytest`.
5. **Submit a pull request**: Create a PR to merge your changes into the `main` branch.

### Pull Request Process Diagram

```mermaid
flowchart TD
    start["Start Development"]
    fork["Fork Repository"]
    branch["Create Branch"]
    develop["Implement Changes"]
    test["Run Tests Locally"]
    pr["Create Pull Request"]
    review["Code Review"]
    ci["CI Checks Run"]
    merge["Merge to Main"]
    
    start --> fork
    fork --> branch
    branch --> develop
    develop --> test
    test --> |"Tests Pass"| pr
    test --> |"Tests Fail"| develop
    pr --> review
    pr --> ci
    review --> |"Approved"| merge
    ci --> |"Checks Pass"| merge
    ci --> |"Checks Fail"| develop
    review --> |"Changes Requested"| develop
```

Sources: [.github/workflows/ci.yml:3-15]()

## Testing Framework

OpenCLIP uses `pytest` for its testing suite [pyproject.toml:76-80](). Tests are located in the `tests/` directory and cover inference, training, and regression.

### Running Tests Locally

To run the tests locally:

```bash
# Run all tests except regression tests
python -m pytest -m "not regression_test" tests

# Run a specific training test (e.g., CoCa)
python -m pytest tests/test_training_simple.py -k "test_training_coca"
```

The suite includes:
- **Inference Tests**: Verify model outputs for specific pretrained weights [tests/test_inference_simple.py:17-27]().
- **Training Tests**: Use `dataset-type synthetic` to verify the training loop in `open_clip_train.main` [tests/test_training_simple.py:12-25]().
- **Regression Tests**: Compare current model behavior against a reference git revision using `util_test.py` [.github/workflows/ci.yml:87-90]().

For details, see [Testing](#6.1).

Sources: [pyproject.toml:76-80](), [tests/test_training_simple.py:12-80](), [tests/test_inference_simple.py:9-14](), [.github/workflows/ci.yml:109-115]()

## Continuous Integration Pipeline

OpenCLIP uses GitHub Actions for CI, defined in `.github/workflows/ci.yml`. The pipeline triggers on pushes and PRs to `main` [.github/workflows/ci.yml:3-15]().

### CI Workflow Diagram

```mermaid
flowchart TD
    push["Push to Branch/PR"]
    trigger["CI Workflow Triggered"]
    setup["Set Up Python Environment"]
    cache["Venv & Duration Cache"]
    testdata["Prepare Regression Data"]
    unittests["Run Unit Tests (pytest-split)"]
    regtests["Run Regression Tests"]
    artifact["Upload Test Durations"]
    complete["CI Complete"]
    
    push --> trigger
    trigger --> setup
    setup --> cache
    cache --> testdata
    testdata --> unittests
    unittests --> regtests
    regtests --> artifact
    artifact --> complete
```

The CI utilizes `pytest-split` to parallelize tests across multiple jobs by tracking execution durations [.github/workflows/ci.yml:37-42](), [.github/workflows/ci.yml:99-108]().

For details, see [CI/CD Pipeline](#6.2).

Sources: [.github/workflows/ci.yml:1-122](), [requirements-test.txt:1-1]()

## Model Configuration

OpenCLIP is extensible via JSON configuration files. These files define the architecture of the vision and text towers.

### Model Configuration Logic Diagram

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        FACTORY["open_clip.create_model_and_transforms"]
        REGISTRY["open_clip.add_model_config"]
        JSON["src/open_clip/model_configs/*.json"]
    end

    JSON -->|Loaded by| REGISTRY
    REGISTRY -->|Used by| FACTORY
    FACTORY -->|Instantiates| CLIP["CLIP / CustomTextCLIP"]
```

Configurations include parameters like `embed_dim`, `vision_cfg`, and `text_cfg`. For example, a config might specify a `timm_model_name` for the vision tower or a `hf_tokenizer_name` for the text tower.

For details, see [Adding New Models](#6.3).

Sources: [tests/test_inference_simple.py:23-27](), [tests/test_training_simple.py:56-59]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-test.txt](requirements-test.txt)
- [requirements-training.txt](requirements-training.txt)
- [requirements.txt](requirements.txt)
- [tests/test_data_csv.py](tests/test_data_csv.py)
- [tests/test_eval_task.py](tests/test_eval_task.py)
- [tests/test_factory_task.py](tests/test_factory_task.py)
- [tests/test_inference.py](tests/test_inference.py)
- [tests/test_inference_simple.py](tests/test_inference_simple.py)
- [tests/test_task_base_unit.py](tests/test_task_base_unit.py)
- [tests/test_task_checkpoint.py](tests/test_task_checkpoint.py)
- [tests/test_task_fsdp_unit.py](tests/test_task_fsdp_unit.py)
- [tests/test_task_specific_unit.py](tests/test_task_specific_unit.py)
- [tests/test_training_simple.py](tests/test_training_simple.py)
- [tests/util_test.py](tests/util_test.py)

</details>



This page provides an overview of the testing infrastructure in OpenCLIP, including how to run tests, the types of tests available, and how the test system is organized. The testing framework ensures that OpenCLIP's models work correctly across various configurations and remain stable between code changes.

For information about the continuous integration pipeline, see [CI/CD Pipeline](6.2).

## Test Structure and Organization

OpenCLIP's testing infrastructure consists of several specialized test suites:

1.  **Unit tests**: Tests for specific functionality of the codebase, including data handling and factory methods.
2.  **Inference tests**: Simple verification of model loading and forward passes.
3.  **Training tests**: Verification of the training pipeline using synthetic data.
4.  **Task tests**: Unit tests for the `TrainingTask` abstractions, covering FSDP, CoCa, and Distillation logic.
5.  **Regression tests**: Tests that ensure model outputs remain bit-exact between versions.

```mermaid
flowchart TD
    subgraph "Test Organization"
        TestRoot["tests/ directory"] --> UnitTests["Unit Tests"]
        TestRoot --> RegressionTests["Regression Tests"]
        TestRoot --> TaskTests["Task-Specific Tests"]
        TestRoot --> TestUtils["Test Utilities"]
        
        UnitTests --> InferenceTests["test_inference_simple.py\nSimple forward checks"]
        UnitTests --> TrainingTests["test_training_simple.py\nTraining orchestration"]
        
        TaskTests --> BaseTaskTests["test_task_base_unit.py\nCLIPTask logic"]
        TaskTests --> FSDPTaskTests["test_task_fsdp_unit.py\nFSDP2/EMA logic"]
        TaskTests --> SpecificTaskTests["test_task_specific_unit.py\nCoCa/Distill logic"]
        
        RegressionTests --> ModelOutputTests["test_inference.py\nBit-exact consistency"]
        
        TestUtils --> UtilTest["util_test.py\nTest helpers"]
    end
```

Sources: [tests/test_inference.py:1-43](), [tests/test_training_simple.py:1-10](), [tests/test_task_base_unit.py:1-6](), [tests/test_task_fsdp_unit.py:1-7](), [tests/test_task_specific_unit.py:1-5]()

### Test Types

Tests are organized using pytest markers to distinguish between different test types:

```python
# From pyproject.toml pytest configuration
markers = [
    'regression_test'
]
```

- Regular unit tests have no marker.
- Regression tests are marked with `@pytest.mark.regression_test` [tests/test_inference.py:45-46]().
- Some tests are skipped on specific platforms, such as macOS, due to multiprocessing limitations [tests/test_training_simple.py:11-12]().

Sources: [pyproject.toml:76-80](), [tests/test_inference.py:45-46](), [tests/test_training_simple.py:11-12]()

## Running Tests

### Local Test Execution

You can run tests locally using pytest. The test suite requires specific dependencies defined in the `test` optional group.

#### Using pytest directly

```bash
# Run all tests
python -m pytest -x -s -v tests

# Run only unit tests (excluding regression tests)
python -m pytest -x -s -v -m "not regression_test" tests

# Run only regression tests
python -m pytest -x -s -v -m "regression_test" tests
```

### Test Dependencies

The test dependencies are specified in the `pyproject.toml` file and `requirements-test.txt`:

```toml
[project.optional-dependencies]
test = [
    'pytest-split',
    'pytest>=9.0.3',
    'open_clip_torch[training]',
    'requests'
]
```

Key dependencies include `pytest-split` for parallelization and `transformers` for testing Hugging Face integrations.

Sources: [pyproject.toml:56-61](), [requirements-test.txt:1-6]()

## Continuous Integration

OpenCLIP uses GitHub Actions for continuous integration. To handle the large number of model configurations, it employs `pytest-split` to parallelize execution across multiple runners.

```mermaid
flowchart TD
    PR["Pull Request or\nPush to main"] --> CIWorkflow["GitHub Actions CI Workflow"]
    
    CIWorkflow --> TestJobs["Test Jobs (Parallel Matrix)"]
    
    TestJobs --> Job1["Job 1: Tests subset #1"]
    TestJobs --> Job2["Job 2: Tests subset #2"] 
    TestJobs --> Job3["Job 3: Tests subset #3"]
    TestJobs --> Job4["Job 4: Tests subset #4"]
    
    Job1 --> PrepareData1["Prepare test data (util_test.py)"]
    Job1 --> RunTests1["Run unit tests (not regression)"]
    Job1 --> RunRegTests1["Run regression tests"]
```

The CI workflow:
1. Runs on `ubuntu-latest` with Python 3.10 [.github/workflows/ci.yml:39-40]().
2. Parallelizes tests into 4 jobs using a matrix strategy [.github/workflows/ci.yml:41-42]().
3. Uses `pytest-split` with the `least_duration` algorithm to balance job load [.github/workflows/ci.yml:77-79]().
4. Maintains a `.test_durations` cache to improve splitting efficiency [.github/workflows/ci.yml:60-65]().

Sources: [.github/workflows/ci.yml:35-122]()

## Test Data Management

OpenCLIP tests rely on a structured directory for inputs and expected outputs to verify model consistency.

```mermaid
flowchart TD
    subgraph "Test Data Management (util_test.py)"
        DataDir["tests/data/"] --> InputDir["input/"]
        DataDir --> OutputDir["output/"]
        
        InputDir --> TextInputs["random_text.pt\nGenerated via random_text_batch()"]
        InputDir --> ImageInputs["random_image_H_W.pt\nGenerated via random_image_batch()"]
        
        OutputDir --> TextOutputs["{model_id}_random_text.pt\nPre-recorded embeddings"]
        OutputDir --> ImageOutputs["{model_id}_random_image.pt\nPre-recorded embeddings"]
    end
```

The `util_test.py` script provides utilities to generate these files. It uses `seed_all()` to ensure that random text and images are reproducible across environments [tests/util_test.py:16-23]().

Sources: [tests/util_test.py:103-112](), [tests/util_test.py:125-172]()

## Regression Testing

Regression tests ensure model outputs remain consistent between code changes. They are particularly important for maintaining compatibility with pretrained models.

### Regression Test Flow

```mermaid
sequenceDiagram
    participant T as test_inference.py
    participant U as util_test.py
    participant M as Model Factory
    
    T->>U: seed_all()
    T->>M: create_model_and_transforms(model_name)
    T->>T: Load input_text.pt & gt_text.pt
    T->>U: inference_text(model, input_text)
    U-->>T: y_text
    T->>T: assert (y_text == gt_text).all()
```

The regression tests:
1. Use `os.environ['CUDA_VISIBLE_DEVICES'] = ''` to force CPU execution for consistency [tests/test_inference.py:9]().
2. Load a specific model configuration via `create_model_and_transforms` [tests/test_inference.py:56-62]().
3. Compare the outputs against pre-recorded tensors using `torch.load(..., weights_only=True)` [tests/test_inference.py:72-73]().
4. Verify both `encode_image`/`encode_text` and the full `forward()` pass (checking `output_dict` support) [tests/test_inference.py:91-101]().

Sources: [tests/test_inference.py:47-102](), [tests/util_test.py:24-40]()

## Task and Distributed Testing

OpenCLIP includes unit tests for the `TrainingTask` abstractions to ensure that logic for FSDP, EMA, and different model types (CoCa, Distill) is correct without requiring a full GPU cluster.

### TrainingTask Unit Tests
- **`test_task_base_unit.py`**: Verifies `prepare_batch` logic (handling nested dicts and dtypes) and `create_dummy_batch` [tests/test_task_base_unit.py:65-133]().
- **`test_task_fsdp_unit.py`**: Mocks FSDP calls to verify that 0-D parameters (like `logit_scale`) are correctly reshaped to 1-D for sharding [tests/test_task_fsdp_unit.py:115-134]().
- **`test_task_specific_unit.py`**: Tests the autoregressive shift logic in `CoCaTask` and teacher-freezing logic in `DistillCLIPTask` [tests/test_task_specific_unit.py:108-119](), [tests/test_task_specific_unit.py:164-180]().

Sources: [tests/test_task_base_unit.py:1-6](), [tests/test_task_fsdp_unit.py:1-7](), [tests/test_task_specific_unit.py:1-5]()

## Training Pipeline Tests

The `test_training_simple.py` suite runs the full `main()` training loop with `dataset-type="synthetic"` to ensure no regressions in the orchestration logic.

| Test Function | Model Tested | Key Parameters |
| :--- | :--- | :--- |
| `test_training` | `RN50` | Basic CLIP training [tests/test_training_simple.py:12-25]() |
| `test_training_coca` | `coca_ViT-B-32` | Generative + Contrastive [tests/test_training_simple.py:28-41]() |
| `test_training_mt5` | `mt5-base-ViT-B-32` | Locked text + unlocked layers [tests/test_training_simple.py:44-59]() |
| `test_training_unfreezing_vit` | `ViT-B-32` | Partial image group unfreezing [tests/test_training_simple.py:64-80]() |

Sources: [tests/test_training_simple.py:1-83]()

## Writing New Tests

When adding new functionality, follow these patterns:

1.  **Use `util_test.seed_all()`**: Ensure reproducibility by fixing seeds and enabling deterministic algorithms [tests/util_test.py:16-23]().
2.  **Mocking for Task Tests**: If testing distributed features, use `monkeypatch` to mock `torch.distributed` as seen in `test_task_fsdp_unit.py` [tests/test_task_fsdp_unit.py:115-128]().
3.  **Synthetic Data for Training**: When testing training features, use `--dataset-type synthetic` to avoid external data dependencies [tests/test_training_simple.py:16]().
4.  **Regression Registration**: If adding a new model architecture, add it to `models_to_test` in `tests/test_inference.py` and generate data using `util_test.py` [tests/test_inference.py:13-39]().

Sources: [tests/util_test.py:16-23](), [tests/test_task_fsdp_unit.py:115-128](), [tests/test_training_simple.py:16](), [tests/test_inference.py:13-39]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clear-cache.yml](.github/workflows/clear-cache.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [requirements-test.txt](requirements-test.txt)
- [requirements-training.txt](requirements-training.txt)
- [requirements.txt](requirements.txt)

</details>



This document details the Continuous Integration and Continuous Delivery (CI/CD) pipeline used in the OpenCLIP project. It covers the automated testing, release, and deployment workflows that ensure code quality and simplify the distribution process.

For information about manual testing procedures and test design, see [Testing (6.1)]().

## 1. Overview

OpenCLIP employs GitHub Actions for its CI/CD pipeline, which consists of two primary workflows:

1.  **Continuous Integration (CI)**: Runs automated tests on code changes to ensure functionality and prevent regressions.
2.  **Release Pipeline**: Handles version releases and package publishing to PyPI.

```mermaid
flowchart TD
    PR["Pull Request"] --> |"Triggers"| CI[".github/workflows/ci.yml"]
    Push["Push to main branch"] --> |"Triggers"| CI
    Push --> |"With Release commit message"| Rel[".github/workflows/python-publish.yml"]
    
    CI --> Tests["Run Test Matrix"]
    CI --> Cache["Cache Management"]
    
    Tests --> Unit["Unit Tests (-m 'not regression_test')"]
    Tests --> Reg["Regression Tests (-m 'regression_test')"]
    
    Rel --> Tag["Create GitHub Release"]
    Rel --> Build["Build Python Package (python -m build)"]
    Build --> Publish["Publish to PyPI (twine upload)"]
```

Sources: [.github/workflows/ci.yml:1-30](), [.github/workflows/python-publish.yml:1-38]()

## 2. Continuous Integration Workflow

The CI workflow is defined in `.github/workflows/ci.yml` and runs automatically on pull requests targeting the `main` branch, direct pushes to `main`, or manual triggers via `workflow_dispatch`.

### 2.1 Trigger Conditions

The workflow ignores changes to documentation files, LICENSE, and similar non-code files to save compute resources:

```yaml
on:
  push:
    branches:
    - main 
    paths-ignore:
    - '**.md'
    - 'CITATION.cff'
    - 'LICENSE'
    - '.gitignore'
    - 'docs/**'
```

Sources: [.github/workflows/ci.yml:3-21]()

### 2.2 Test Matrix

Tests run on a matrix configuration to ensure compatibility. The current configuration focuses on `ubuntu-latest` with Python `3.10`, utilizing 4 parallel jobs:

| Matrix Key | Value |
| :--- | :--- |
| OS | `ubuntu-latest` |
| Python | `3.10` |
| job_num | `4` |
| job | `1, 2, 3, 4` |

Sources: [.github/workflows/ci.yml:36-43]()

### 2.3 Caching Strategy

The CI workflow implements two caching mechanisms to improve performance:

1.  **Virtual Environment Cache**: Caches the `.env` directory based on a hash of `requirements*` files.
2.  **Test Duration Cache**: Caches `.test_durations` to optimize test distribution in the matrix using `pytest-split`.

```mermaid
flowchart TD
    Setup["Setup Step"] --> VenvCache["actions/cache@v3 (venv)"]
    VenvCache -->|"Cache hit"| SkipInstall["Skip Installation"]
    VenvCache -->|"Cache miss"| Install["pip install -e .[test]"]
    Install --> StoreVenv["Store .env in Cache"]
    
    Test["Test Step"] --> LoadDurations["actions/cache@v3 (.test_durations)"]
    LoadDurations --> RunTests["pytest --splitting-algorithm least_duration"]
    RunTests --> StoreDurations["jq -s -S 'add' durations_* > .test_durations"]
```

Sources: [.github/workflows/ci.yml:54-66](), [.github/workflows/ci.yml:116-116]()

### 2.4 Test Execution Process

The testing process follows these steps:

1.  **Environment Setup**: Checkouts code and sets up Python via `actions/setup-python@v4` [.github/workflows/ci.yml:45-53]().
2.  **Data Preparation**: Uses `pytest --co` (collection) and `grep` to identify models for regression testing, then runs `tests/util_test.py` to fetch reference data for the specified `REVISION_REFERENCE` (default `v2.8.2`) [.github/workflows/ci.yml:72-90]().
3.  **Unit Tests**: Executes `pytest` with `-m "not regression_test"`, using `pytest-split` to run a subset of tests per job [.github/workflows/ci.yml:91-108]().
4.  **Regression Tests**: Executes `pytest` with `-m "regression_test"` for models listed in `models_gh_runner.txt` [.github/workflows/ci.yml:109-115]().
5.  **Duration Tracking**: Merges duration files from unit and regression tests into a single `.test_durations` file for the next run [.github/workflows/ci.yml:116-122]().

Sources: [.github/workflows/ci.yml:72-122]()

### 2.5 Regression Testing

Regression tests validate model behavior against previous versions. The `REVISION_REFERENCE` environment variable defines the baseline (e.g., `v2.8.2`) [.github/workflows/ci.yml:32-32](). The `tests/util_test.py` script is the core utility for managing these baselines [.github/workflows/ci.yml:87-90]().

## 3. Release Pipeline

The release workflow is defined in `.github/workflows/python-publish.yml` and handles versioning, tagging, and publishing packages to PyPI.

### 3.1 Trigger Mechanism

Releases are triggered by pushes to `main` where the commit message matches the regex `^Release ([^ ]+)` [.github/workflows/python-publish.yml:12-16]().

```mermaid
flowchart TD
    Push["Push to main branch"] --> CheckMsg["actions-ecosystem/action-regex-match@v2"]
    CheckMsg -->|"Match: 'Release 2.9.0'"| TagRelease["softprops/action-gh-release@v1"]
    CheckMsg -->|"No match"| Skip["Skip release process"]
    TagRelease --> BuildPkg["python -m build"]
    BuildPkg --> PublishPyPI["twine upload dist/*"]
```

Sources: [.github/workflows/python-publish.yml:12-37]()

### 3.2 Release Process

When a release is detected:
1.  **GitHub Release**: A tag is created (e.g., `v2.9.0`) and a GitHub release is generated [.github/workflows/python-publish.yml:25-29]().
2.  **Build**: The package is built using the `build` module [.github/workflows/python-publish.yml:36-36]().
3.  **PyPI Upload**: The resulting artifacts in `dist/` are uploaded to PyPI using `twine` and the `PYPI_PASSWORD` secret [.github/workflows/python-publish.yml:30-37]()

## 4. Package Configuration

The package configuration in `pyproject.toml` defines the build system, dependencies, and test configuration.

### 4.1 Build Configuration

The project uses PDM as its build backend [.pyproject.toml:1-3]().
- **Package Name**: `open_clip_torch` [.pyproject.toml:6-6]().
- **Inclusions**: Includes both `src/open_clip` and `src/open_clip_train` [.pyproject.toml:73-74]().
- **Version Source**: Read from `src/open_clip/version.py` [.pyproject.toml:67-69]().

### 4.2 Dependency Groups

Dependencies are split into several groups:
- **Core**: `torch`, `torchvision`, `timm`, `regex`, `ftfy`, `tqdm`, `huggingface-hub`, `safetensors` [.pyproject.toml:35-44]().
- **Training**: Adds `webdataset`, `pandas`, `transformers`, `fsspec` [.pyproject.toml:48-55]().
- **Test**: Adds `pytest`, `pytest-split`, and `requests` [.pyproject.toml:56-61]().

Sources: [pyproject.toml:35-61](), [requirements.txt:1-9](), [requirements-training.txt:1-13](), [requirements-test.txt:1-6]()

## 5. Local Development Integration

A `Makefile` provides a bridge between local development and CI:

- `make install`: Standard installation [.Makefile:1-3]().
- `make install-test`: Installs `requirements-test.txt` [.Makefile:8-9]().
- `make test`: Runs `pytest -x -s -v tests` locally [.Makefile:11-12]().

Sources: [Makefile:1-13]()

## 6. Cache Management

The `clear-cache.yml` workflow allows maintainers to manually wipe all GitHub Actions caches via `workflow_dispatch`. This uses the `github-script` action to iterate through `github.rest.actions.getActionsCacheList` and delete each entry by ID.

Sources: [.github/workflows/clear-cache.yml:1-30]()

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/model_configs/ViT-H-14.json](src/open_clip/model_configs/ViT-H-14.json)
- [src/open_clip/model_configs/ViT-H-16.json](src/open_clip/model_configs/ViT-H-16.json)
- [src/open_clip/model_configs/ViT-L-14-280.json](src/open_clip/model_configs/ViT-L-14-280.json)
- [src/open_clip/model_configs/ViT-L-16.json](src/open_clip/model_configs/ViT-L-16.json)
- [src/open_clip/model_configs/ViT-g-14.json](src/open_clip/model_configs/ViT-g-14.json)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)

</details>



This page provides a technical guide on how to add new models to the OpenCLIP library. It covers the process of defining model architectures, implementing custom components when needed, and integrating pretrained weights. This guide is focused on architecture and configuration aspects of adding models—for training new models, see [Training Pipeline](#4.1).

## Model Architecture System Overview

The OpenCLIP framework is designed with a modular architecture to support different types of vision-language models, primarily focusing on CLIP (Contrastive Language-Image Pre-training) and its variants.

### Model Components Hierarchy

```mermaid
flowchart TD
    subgraph "ModelTypes"
        CLIP["CLIP class"]
        CustomTextCLIP["CustomTextCLIP class"]
        CoCa["CoCa class"]
    end

    subgraph "VisionEncoders"
        VisionTransformer["VisionTransformer"]
        ModifiedResNet["ModifiedResNet"]
        TimmModel["TimmModel"]
        ConvNeXt["ConvNeXt (via Timm)"]
    end

    subgraph "TextEncoders"
        TextTransformer["TextTransformer"]
        HFTextEncoder["HFTextEncoder"]
    end

    ModelConfiguration["Model Config JSON files"]
    FactorySystem["Factory System\ncreate_model()"]

    ModelConfiguration --> FactorySystem
    FactorySystem --> CLIP
    FactorySystem --> CustomTextCLIP
    FactorySystem --> CoCa

    CLIP --> |"visual"| VisionEncoders["Vision Encoder Selection"]
    CLIP --> |"text embedding"| TextTransformer

    CustomTextCLIP --> |"visual"| VisionEncoders
    CustomTextCLIP --> |"text"| TextEncoders["Text Encoder Selection"]

    CoCa --> |"visual"| VisionEncoders
    CoCa --> |"text"| TextEncoders
    CoCa --> |"text_decoder"| MultimodalTransformer["Multimodal Transformer"]

    VisionEncoders --> VisionTransformer
    VisionEncoders --> ModifiedResNet
    VisionEncoders --> TimmModel
    VisionEncoders --> ConvNeXt

    TextEncoders --> TextTransformer
    TextEncoders --> HFTextEncoder
```

Sources: [src/open_clip/model.py:223-431](), [src/open_clip/model.py:434-614](), [src/open_clip/coca_model.py:56-111](), [src/open_clip/factory.py:224-430]()

### Model Creation Process

```mermaid
sequenceDiagram
    participant User
    participant Factory as "factory.py"
    participant Config as "model_configs/*.json"
    participant Pretrained as "pretrained.py"
    participant Model as "model.py"
    participant Encoders as "transformer.py / timm_model.py"

    User->>Factory: create_model(model_name, pretrained)
    Factory->>Factory: get_model_config(model_name)
    Factory->>Config: load JSON
    Config-->>Factory: model_cfg
    
    alt pretrained is specified
        Factory->>Pretrained: get_pretrained_cfg(model_name, pretrained)
        Pretrained-->>Factory: pretrained_cfg
        Factory->>Pretrained: download_pretrained(pretrained_cfg)
        Pretrained-->>Factory: checkpoint_path
    end
    
    Factory->>Model: _build_vision_tower()
    Model->>Encoders: Instantiate VisionTower
    Factory->>Model: _build_text_tower()
    Model->>Encoders: Instantiate TextTower
    
    alt pretrained is specified
        Factory->>Factory: load_checkpoint(model, checkpoint_path)
    end
    
    Factory-->>User: model instance
```

Sources: [src/open_clip/factory.py:224-430](), [src/open_clip/model.py:135-171](), [src/open_clip/model.py:174-219]()

## Adding a New Model Configuration

The first step in adding a new model is creating a model configuration. OpenCLIP uses JSON files to define model architectures.

### Configuration File Structure

Model configurations are stored as JSON files in the `src/open_clip/model_configs/` directory [src/open_clip/factory.py:26-27](). Each file defines the architecture parameters for a specific model variant.

Here's the basic structure of a model configuration file:

```json
{
    "embed_dim": 768,         
    "vision_cfg": {           
        "image_size": 224,    
        "layers": 12,         
        "width": 768,         
        "patch_size": 16      
    },
    "text_cfg": {             
        "context_length": 77, 
        "vocab_size": 49408,  
        "width": 512,         
        "heads": 8,           
        "layers": 12          
    }
}
```

Example configurations for different model sizes:

| Model Type | Vision Encoder | Layers | Width | Embed Dim | Configuration File |
|------------|----------------|--------|-------|-----------|-------------------|
| ViT-B-32   | ViT            | 12     | 768   | 512       | ViT-B-32.json    |
| ViT-L-14   | ViT            | 24     | 1024  | 768       | ViT-L-14.json    |
| ViT-H-14   | ViT            | 32     | 1280  | 1024      | ViT-H-14.json    |

Sources: [src/open_clip/model_configs/ViT-H-14.json:1-17](), [src/open_clip/model_configs/ViT-L-16.json:1-16](), [src/open_clip/factory.py:46-52]()

### Registering the Configuration

New model configuration files are automatically loaded by the framework when placed in the `model_configs` directory [src/open_clip/factory.py:34-55]().

To add a custom configuration at runtime, use `add_model_config(path)`:

```python
from pathlib import Path
from open_clip import add_model_config

# Path to custom configuration file or directory
config_path = Path('/path/to/my_model_config.json')
add_model_config(config_path)
```

Sources: [src/open_clip/factory.py:63-69]()

## Implementing Custom Encoders

If existing encoder architectures don't meet your requirements, you may need to implement custom encoder components.

### Vision Encoder Options

OpenCLIP supports multiple vision encoder architectures via `_build_vision_tower` [src/open_clip/model.py:135-171]():

1.  **Vision Transformer (ViT)**: Defined in `transformer.py` [src/open_clip/transformer.py:515-696]().
2.  **Modified ResNet**: Specialized ResNet with attentional pooling in `modified_resnet.py` [src/open_clip/modified_resnet.py:87-128]().
3.  **Timm Models**: Integration with `timm` library in `timm_model.py` [src/open_clip/timm_model.py:25-105]().

To implement a custom vision encoder:
1.  Ensure it has proper `forward()` and `forward_intermediates()` methods [src/open_clip/model.py:181-182]().
2.  Update the `_build_vision_tower()` function in `model.py` to support your new architecture [src/open_clip/model.py:135-171]().

### Text Encoder Options

For text encoders, OpenCLIP offers via `_build_text_tower` [src/open_clip/model.py:174-219]():

1.  **Standard Text Transformer**: Defined in `transformer.py` [src/open_clip/transformer.py:695-962]().
2.  **HuggingFace Text Encoders**: `HFTextEncoder` in `hf_model.py` [src/open_clip/model.py:20-20]().

Sources: [src/open_clip/model.py:135-219](), [src/open_clip/transformer.py:515-962]()

## Registering Pretrained Models

To make pretrained weights available for your model, add entries to `pretrained.py`.

### Adding to the Pretrained Registry

The registry uses configuration helpers like `_pcfg` (OpenAI/OpenCLIP defaults), `_slpcfg` (SigLIP), and `_apcfg` (CLIPA) [src/open_clip/pretrained.py:40-76]().

```python
# Example pattern for registering pretrained models in src/open_clip/pretrained.py
_MY_NEW_MODEL = dict(
    pretrained_tag=_pcfg(
        url="https://example.com/weights.pt",  # Direct download URL
        hf_hub="org/repo/",                    # OR HuggingFace Hub path
        mean=(0.481, 0.457, 0.408),            # Preprocessing parameters
        std=(0.268, 0.261, 0.275),
    ),
)
```

Sources: [src/open_clip/pretrained.py:40-115](), [src/open_clip/pretrained.py:118-219]()

### Pushing Models to HuggingFace Hub

OpenCLIP provides `push_to_hf_hub` to upload models and their `open_clip_config.json` to the Hub [src/open_clip/push_to_hf_hub.py:85-153]().

```python
from open_clip.push_to_hf_hub import push_to_hf_hub

push_to_hf_hub(
    model=model,
    tokenizer=tokenizer,
    model_config=model_config,
    repo_id="organization/model-name",
)
```

Sources: [src/open_clip/push_to_hf_hub.py:85-153](), [src/open_clip/push_to_hf_hub.py:156-206]()

## Summary of Integration Steps

```mermaid
flowchart TD
    subgraph "ImplementationSteps"
        direction TB
        A["1. Define model class in model.py\n(CLIP, CoCa, etc)"] --> 
        B["2. Implement encoder components\nin transformer.py or modified_resnet.py"] -->
        C["3. Update factory.py\nto handle new config keys"]
    end

    subgraph "RegistrySteps"
        direction TB
        E["1. Create model config JSON\nin src/open_clip/model_configs/"] -->
        F["2. Add pretrained entries\nin src/open_clip/pretrained.py"] -->
        G["3. Test with create_model()\nvia factory.py"]
    end

    A ~~~ E
    B ~~~ F
    C ~~~ G
```

Sources: [src/open_clip/factory.py:224-430](), [src/open_clip/model.py:223-431](), [src/open_clip/pretrained.py:118-219]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [src/open_clip/__init__.py](src/open_clip/__init__.py)
- [src/open_clip/coca_model.py](src/open_clip/coca_model.py)
- [src/open_clip/convert.py](src/open_clip/convert.py)
- [src/open_clip/factory.py](src/open_clip/factory.py)
- [src/open_clip/loss.py](src/open_clip/loss.py)
- [src/open_clip/model.py](src/open_clip/model.py)
- [src/open_clip/modified_resnet.py](src/open_clip/modified_resnet.py)
- [src/open_clip/pretrained.py](src/open_clip/pretrained.py)
- [src/open_clip/push_to_hf_hub.py](src/open_clip/push_to_hf_hub.py)
- [src/open_clip/task/siglip_task.py](src/open_clip/task/siglip_task.py)
- [src/open_clip/timm_model.py](src/open_clip/timm_model.py)
- [src/open_clip/tokenizer.py](src/open_clip/tokenizer.py)
- [src/open_clip/transformer.py](src/open_clip/transformer.py)
- [src/open_clip/utils.py](src/open_clip/utils.py)
- [src/open_clip/version.py](src/open_clip/version.py)
- [src/open_clip_train/distributed.py](src/open_clip_train/distributed.py)
- [src/open_clip_train/main.py](src/open_clip_train/main.py)
- [src/open_clip_train/params.py](src/open_clip_train/params.py)
- [src/open_clip_train/precision.py](src/open_clip_train/precision.py)
- [src/open_clip_train/profiler.py](src/open_clip_train/profiler.py)
- [tests/test_siglip_chunked_loss.py](tests/test_siglip_chunked_loss.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the OpenCLIP repository.

## Core Concepts

### CLIP (Contrastive Language-Image Pre-training)
The primary architecture implemented in this repository. It consists of two encoders (Vision and Text) that project inputs into a shared embedding space. The model is trained to maximize the cosine similarity of matched image-text pairs while minimizing it for unmatched pairs using a contrastive loss [src/open_clip/model.py:1-4]().

### CoCa (Contrastive Captioners)
A multimodal model that combines contrastive learning with generative captioning. It adds a multimodal transformer decoder on top of the image and text towers [src/open_clip/coca_model.py:56-69]().

### SigLIP (Sigmoid Language-Image Pre-training)
A variant of CLIP that replaces the standard Softmax-based InfoNCE loss with a pairwise Sigmoid loss. This allows for better scaling as it treats each pair as a binary classification task, avoiding the need for global normalization across the entire batch [src/open_clip/loss.py:230-245]().

### TrainingTask
A high-level abstraction introduced in version 4.0.0 to encapsulate the model, loss function, and specific training logic (like label shifting for CoCa or ring-buffers for SigLIP). It serves as the primary interface for the training loop [README.md:23-25]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Logit Scale** | A learnable parameter (often initialized to $\ln(1/0.07)$) used to scale the dot product of embeddings before the softmax/sigmoid in the loss function. | [src/open_clip/model.py:276-277]() |
| **QuickGELU** | An approximation of the GELU activation function ($x \cdot \sigma(1.702x)$) used in original OpenAI CLIP models for efficiency. | [src/open_clip/transformer.py:32-35]() |
| **Patch Dropout** | A regularization technique for Vision Transformers where a random subset of input patches is discarded during training to speed up computation and improve robustness. | [src/open_clip/transformer.py:48-89]() |
| **DCP** | Distributed Checkpoint. A PyTorch feature for saving and loading model states in a sharded format across multiple ranks, used with FSDP2. | [src/open_clip_train/main.py:18-19]() |
| **WebDataset** | A library and data format used for high-performance I/O on large datasets stored as POSIX tar files, commonly used for LAION-scale training. | [src/open_clip_train/data.py:1-10]() |

---

## Code Entity Mapping

The following diagrams illustrate how abstract concepts in the "Natural Language Space" (domain concepts) map to specific "Code Entity Space" objects (classes and functions).

### Data Flow: Inference to Loss
This diagram shows how a batch of data moves from raw input to the final loss calculation, identifying the key classes involved.

**Natural Language to Code Entity Mapping: Inference Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Image & Text Pairs"]
        Embeddings["Shared Vector Space"]
        Similarity["Contrastive Similarity"]
    end

    subgraph "Code Entity Space"
        Input --> Factory["create_model_and_transforms()"]
        Factory --> Model["class CLIP"]
        
        Model --> Visual["visual: VisionTransformer"]
        Model --> Text["text: TextTransformer"]
        
        Visual --> OutV["image_features"]
        Text --> OutT["text_features"]
        
        OutV --> Loss["class ClipLoss"]
        OutT --> Loss
        
        Loss --> Logits["get_logits()"]
    end
```
**Sources:** [src/open_clip/factory.py:11-28](), [src/open_clip/model.py:230-280](), [src/open_clip/loss.py:45-104]()

### Training Abstraction: Task Orchestration
This diagram bridges the training concepts to the `TrainingTask` infrastructure.

**Natural Language to Code Entity Mapping: Training Task**
```mermaid
graph LR
    subgraph "Domain Concepts"
        Objective["Training Objective"]
        Optimization["Gradient Update"]
    end

    subgraph "Code Entities"
        Objective --> Task["class TrainingTask"]
        Task --> CLIPTask["class CLIPTask"]
        Task --> SigLIPTask["class SigLIPTask"]
        
        CLIPTask --> LossFn["class ClipLoss"]
        
        Optimization --> Main["open_clip_train/main.py"]
        Main --> Step["train_one_epoch()"]
        Step --> TaskForward["task.forward(batch)"]
    end
```
**Sources:** [README.md:23-31](), [src/open_clip_train/main.py:73-100](), [src/open_clip_train/train.py:35-50]()

---

## Implementation Details

### Model Configuration Registry
OpenCLIP uses a JSON-based registry to manage model architectures. Configurations are stored in `src/open_clip/model_configs/` and loaded via the `factory.py` module.

**Configuration Loading Flow**
```mermaid
sequenceDiagram
    participant User
    participant Factory as factory.py
    participant Registry as _MODEL_CONFIGS
    participant Disk as model_configs/*.json

    User->>Factory: create_model(model_name, pretrained)
    Factory->>Factory: _rescan_model_configs()
    Disk-->>Registry: Load JSON files
    Registry-->>Factory: Return dict
    Factory->>Factory: CLIP(**model_cfg)
    Factory-->>User: CLIP Instance
```
**Sources:** [src/open_clip/factory.py:34-55](), [src/open_clip/factory.py:137-153]()

### Pretrained Registry
The repository maintains a mapping of model names to specific pretrained weight tags (e.g., `laion2b_s34b_b79k`). These tags point to either direct URLs or Hugging Face Hub identifiers.

**Registry Example Structure**
| Model Name | Pretrained Tag | Source Type |
| :--- | :--- | :--- |
| `ViT-B-32` | `laion2b_e16` | URL (GitHub Release) |
| `ViT-B-32` | `openai` | HF Hub (`timm/vit_base_patch32_clip_224.openai/`) |
| `ViT-L-14` | `datacomp_xl_s13b_b90k` | HF Hub (`laion/CLIP-ViT-L-14-DataComp.XL-s13B-b90K/`) |

**Sources:** [src/open_clip/pretrained.py:168-219](), [src/open_clip/factory.py:20-21]()