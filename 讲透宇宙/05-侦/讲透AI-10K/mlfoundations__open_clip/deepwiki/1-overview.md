<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/open_clip · page 1 Overview · fetched 2026-11-19 -->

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

