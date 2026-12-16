<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 4 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [lavis/datasets/builders/__init__.py](lavis/datasets/builders/__init__.py)
- [lavis/datasets/builders/base_dataset_builder.py](lavis/datasets/builders/base_dataset_builder.py)
- [lavis/models/__init__.py](lavis/models/__init__.py)
- [lavis/processors/__init__.py](lavis/processors/__init__.py)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



This page provides an overview of the model system in LAVIS (Language-Vision Intelligence System) and introduces the various model families supported by the library. For information about datasets and data loading, see [Datasets and Data Loading](#5), and for details on training and evaluation workflows, see [Training and Evaluation](#6).

## Model System Architecture

LAVIS implements a comprehensive model system that organizes various vision-language models under a unified architecture. This enables a consistent interface for working with different model families while allowing for model-specific implementations.

```mermaid
classDiagram
    class BaseModel {
        +from_pretrained()
        +load_checkpoint()
        +predict_answers()
        +generate()
        +extract_features()
    }

    class BlipBase {
        +vision_encoder
        +text_encoder
        +forward()
    }

    class AlbefBase {
        +visual_encoder
        +text_encoder
        +multimodal_encoder
        +forward()
    }

    class Blip2Base {
        +visual_encoder
        +Qformer
        +forward()
    }

    BaseModel <|-- BlipBase
    BaseModel <|-- AlbefBase
    BaseModel <|-- Blip2Base
    
    BlipBase <|-- BlipCaption
    BlipBase <|-- BlipVQA
    BlipBase <|-- BlipRetrieval
    BlipBase <|-- BlipFeatureExtractor

    AlbefBase <|-- AlbefVQA
    AlbefBase <|-- AlbefRetrieval
    AlbefBase <|-- AlbefNLVR
    AlbefBase <|-- AlbefFeatureExtractor

    Blip2Base <|-- Blip2Qformer
    Blip2Base <|-- Blip2OPT
    Blip2Base <|-- Blip2T5

    Blip2OPT <|-- BlipDiffusion
    Blip2OPT <|-- Blip2VicunaInstruct
    Blip2OPT <|-- Blip2VicunaXInstruct
```

Sources: [lavis/models/__init__.py:8-94](). The diagram shows the inheritance hierarchy of model classes in LAVIS.

## Core Model Concepts

### Model Registry

LAVIS uses a registry pattern to keep track of available models. This allows models to be dynamically registered and accessed by name.

```mermaid
flowchart LR
    User["User Code"] -->|"load_model('blip_caption', 'base_coco')"| LoadFunction["load_model()"]
    LoadFunction -->|"get_model_class()"| Registry["Model Registry"]
    Registry -->|"returns BlipCaption class"| ModelClass["Model Class"]
    ModelClass -->|"from_pretrained()"| Model["Instantiated Model"]
    LoadFunction -->|"returns"| Model
```

Sources: [lavis/models/__init__.py:97-128]()

### Model and Processor Loading

LAVIS provides unified functions to load models and their associated preprocessors:

1. `load_model()`: Loads a model by name and type
2. `load_preprocess()`: Loads preprocessors from a configuration
3. `load_model_and_preprocess()`: Loads both model and preprocessors in one call

These functions simplify the process of setting up models for inference or training.

Sources: [lavis/models/__init__.py:97-228]()

## Model Families

LAVIS supports several families of vision-language models, each with unique architectures and capabilities.

### ALBEF Models

**ALBEF** (Align before Fuse) models use contrastive learning and an image-text matching objective to align visual and textual features before fusing them for downstream tasks.

Available model variants:
- `albef_classification`: For visual entailment
- `albef_feature_extractor`: For extracting multimodal features
- `albef_nlvr`: For natural language visual reasoning
- `albef_pretrain`: Base pretrained model
- `albef_retrieval`: For image-text retrieval
- `albef_vqa`: For visual question answering

Sources: [lavis/models/__init__.py:15-20]()

### BLIP Models

**BLIP** (Bootstrapping Language-Image Pre-training) models unify vision-language understanding and generation, using a captioning objective and a filtering strategy to bootstrap noisy image-text pairs.

Available model variants:
- `blip_caption`: For image captioning
- `blip_classification`: For multimodal classification
- `blip_feature_extractor`: For extracting multimodal features
- `blip_image_text_matching`: For image-text matching
- `blip_nlvr`: For natural language visual reasoning
- `blip_pretrain`: Base pretrained model
- `blip_retrieval`: For image-text retrieval
- `blip_vqa`: For visual question answering

Sources: [lavis/models/__init__.py:24-32]()

### BLIP2 Models

**BLIP2** models advance the original BLIP architecture by incorporating a query transformer (Qformer) and connecting to frozen large language models like OPT or T5.

Available model variants:
- `blip2_opt`: BLIP2 with OPT language model
- `blip2_t5`: BLIP2 with T5 language model
- `blip2_qformer`: BLIP2 with Qformer only
- `blip2_image_text_matching`: For image-text matching
- `blip2_t5_instruct`: Instruction-tuned BLIP2 with T5
- `blip2_vicuna_instruct`: Instruction-tuned BLIP2 with Vicuna
- `blip2_vicuna_xinstruct`: X-modal instruction-tuned BLIP2 with Vicuna

Sources: [lavis/models/__init__.py:34-42](), [projects/xinstructblip/README.md:1-259]()

### BLIP-Diffusion

**BLIP-Diffusion** is a text-to-image generation model that trains 20x faster than DreamBooth. It facilitates zero-shot subject-driven generation and editing.

Sources: [lavis/models/__init__.py:44](), [README.md:32-34]()

### ALPRO Models

**ALPRO** models are designed for video-language tasks:
- `alpro_qa`: For video question answering
- `alpro_retrieval`: For video-text retrieval

Sources: [lavis/models/__init__.py:21-22]()

### CLIP Models

**CLIP** (Contrastive Language-Image Pre-training) models are trained on a vast dataset of image-text pairs using a contrastive objective. LAVIS supports various CLIP variants like `ViT-B-32`, `ViT-B-16`, `ViT-L-14`, `ViT-L-14-336`, and `RN50`.

Sources: [lavis/models/__init__.py:51]()

### Other Models

LAVIS also includes:
- **PNP-VQA** and **Img2PromptVQA**: Zero-shot VQA models
- **GPT Dialogue**: Model for video dialogue

Sources: [lavis/models/__init__.py:46-53]()

## Model Zoo

LAVIS organizes its models in a Model Zoo, providing easy access to all available models and their variants. The Model Zoo can be accessed programmatically:

```python
from lavis.models import model_zoo
print(model_zoo)
```

This displays a table of all available model architectures and their variants (types).

### Model Types and Variants

Each model architecture in LAVIS has multiple variants, typically corresponding to different sizes, training datasets, or specific task fine-tuning:

| Architecture | Example Types |
|--------------|---------------|
| albef_retrieval | coco, flickr |
| blip_caption | base_coco, large_coco |
| blip2_opt | pretrain_opt2.7b, caption_coco_opt2.7b |
| clip | ViT-B-32, ViT-B-16, ViT-L-14, RN50 |

Sources: [lavis/models/__init__.py:231-267](), [README.md:160-186]()

## Working with Models

### Loading Models

Models can be loaded using the `load_model()` function or, more commonly, the `load_model_and_preprocess()` function which also returns the appropriate preprocessors:

```python
from lavis.models import load_model_and_preprocess

# Load model and processors
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_caption",       # Model architecture
    model_type="base_coco",    # Model variant
    is_eval=True,              # Evaluation mode
    device="cuda"              # Device to load model to
)
```

Sources: [lavis/models/__init__.py:183-228](), [README.md:202-218]()

### Model API

All models in LAVIS share a common API, with methods specialized for their tasks:

- **Caption models**: `generate()` method for generating text
- **VQA models**: `predict_answers()` method for answering questions
- **Retrieval models**: Methods for computing similarity scores
- **All models**: `extract_features()` method for feature extraction

Sources: [README.md:192-272]()

## Unified Feature Extraction Interface

LAVIS provides a unified interface for feature extraction across all model families. This allows for easy use of models as feature extractors for downstream tasks.

```mermaid
flowchart TD
    Input["Image + Text Input"] --> Processor["Processors"]
    Processor --> Model["Model"]
    Model --> Extract["extract_features()"]
    Extract -->|"mode='image'"| ImageFeatures["Image Features"]
    Extract -->|"mode='text'"| TextFeatures["Text Features"]
    Extract -->|"default"| MultimodalFeatures["Multimodal Features"]
    
    ImageFeatures --> IF1["image_embeds: Raw features"]
    ImageFeatures --> IF2["image_embeds_proj: Projected features"]
    
    TextFeatures --> TF1["text_embeds: Raw features"]
    TextFeatures --> TF2["text_embeds_proj: Projected features"]
    
    MultimodalFeatures --> MF1["multimodal_embeds: Fused features"]
```

Feature extractors can be used for tasks like:
- Computing image-text similarity
- Multimodal classification
- Zero-shot retrieval
- Custom downstream tasks

Sources: [README.md:237-272](), [docs/getting_started.rst:175-234]()

## Processors

Models in LAVIS rely on processors to transform raw inputs (images and text) into formats suitable for the models. Each model is associated with specific processors:

```python
# When loading a model and its processors
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_caption", model_type="base_coco", is_eval=True, device="cuda"
)

# Using processors
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
text = txt_processors["eval"](raw_text)
```

The processors handle tasks like image resizing, normalization, tokenization, and truncation.

Sources: [lavis/processors/__init__.py:1-69](), [README.md:214-216]()

---

