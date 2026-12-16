# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



LAVIS (Language-Vision Intelligence System) is a Python deep learning library designed for language and vision intelligence research and applications. This document provides an introduction to the LAVIS repository, its architecture, core components, and capabilities for language-vision (LV) multimodal intelligence.

LAVIS serves as a one-stop solution for researchers and engineers to rapidly develop, evaluate, and deploy language-vision models. The library provides unified access to state-of-the-art models (like BLIP, BLIP2, ALBEF, and CLIP), a diverse collection of datasets, and standardized evaluation benchmarks for multiple multimodal tasks.

Sources: [README.md:27-93]()

## Key Features

LAVIS offers several key features that make it a comprehensive library for language-vision research:

1. **Unified and Modular Interface**: Easy to leverage and repurpose existing modules (datasets, models, preprocessors) and add new ones
2. **Off-the-shelf Inference and Feature Extraction**: Pre-trained models ready for immediate use on custom data
3. **Reproducible Model Zoo**: Easily replicate and extend state-of-the-art models on existing and new tasks
4. **Dataset Zoo and Automatic Downloading**: Tools to help download and prepare a variety of language-vision datasets

The library currently supports:
- **10+** multimodal tasks (retrieval, captioning, VQA, classification, etc.)
- **20+** datasets (COCO, Flickr, Nocaps, Visual Genome, SBU, etc.)
- **30+** pretrained model weights for various state-of-the-art architectures

Sources: [README.md:107-114](), [README.md:91-98]()

## System Architecture Overview

The following diagram illustrates the high-level architecture of LAVIS:

```mermaid
graph TD
    User["User/Application"] --> ModelLoading["Model Loading System"]
    User --> DatasetLoading["Dataset Loading System"]
    User --> Runner["Training/Evaluation Runner"]
    
    ModelLoading -->|"load_model_and_preprocess()"| ModelRegistry["Model Registry"]
    DatasetLoading -->|"load_dataset()"| DatasetRegistry["Dataset Registry"]
    
    ModelRegistry --> Models["Vision-Language Models"]
    DatasetRegistry --> Datasets["Multimodal Datasets"]
    
    Models --> BLIP["BLIP Models"]
    Models --> BLIP2["BLIP2 Models"]
    Models --> ALBEF["ALBEF Models"]
    Models --> CLIP["CLIP Models"]
    Models --> OtherModels["Other Models"]
    
    Processors["Processors"] --> ImageProcessors["Image Processors"]
    Processors --> TextProcessors["Text Processors"]
    
    ImageProcessors --> Models
    TextProcessors --> Models
    Processors --> Datasets
    
    Runner --> Task["Task-Specific Logic"]
    Runner --> TrainLoop["Training Loop"]
    Runner --> EvalLoop["Evaluation Loop"]
    
    Models --> Runner
    Datasets --> Runner
```

LAVIS provides convenient entry points through `load_model_and_preprocess()` and `load_dataset()` functions. The system is organized around central registries for models, datasets, and processors, making components easily accessible and extensible.

Sources: [README.md:107-114]()

## Model System

LAVIS implements a hierarchical model architecture where each model family inherits from a common base class. This organization facilitates code reuse and maintains a consistent interface across models.

```mermaid
graph TD
    BaseModel["BaseModel"] --> BlipBase["BlipBase"]
    BaseModel --> AlbefBase["AlbefBase"]
    BaseModel --> Blip2Base["Blip2Base"]
    
    BlipBase --> BlipCaption["BlipCaption"]
    BlipBase --> BlipVQA["BlipVQA"]
    BlipBase --> BlipRetrieval["BlipRetrieval"]
    BlipBase --> BlipClassification["BlipClassification"]
    
    AlbefBase --> AlbefVQA["AlbefVQA"]
    AlbefBase --> AlbefRetrieval["AlbefRetrieval"]
    AlbefBase --> AlbefClassification["AlbefClassification"]
    
    Blip2Base --> Blip2Qformer["Blip2Qformer"]
    Blip2Base --> Blip2OPT["Blip2OPT"]
    Blip2Base --> Blip2T5["Blip2T5"]
    
    Blip2OPT --> BlipDiffusion["BLIP-Diffusion"]
    Blip2OPT --> InstructBLIP["InstructBLIP"]
    Blip2OPT --> XInstructBLIP["X-InstructBLIP"]
```

The Model Zoo in LAVIS provides access to a wide variety of pretrained models:

```python
from lavis.models import model_zoo
print(model_zoo)
# ==================================================
# Architectures                  Types
# ==================================================
# albef_classification           ve
# albef_feature_extractor        base
# albef_nlvr                     nlvr
# albef_pretrain                 base
# albef_retrieval                coco, flickr
# albef_vqa                      vqav2
# alpro_qa                       msrvtt, msvd
# alpro_retrieval                msrvtt, didemo
# blip_caption                   base_coco, large_coco
# blip_classification            base
# blip_feature_extractor         base
# blip_nlvr                      nlvr
# blip_pretrain                  base
# blip_retrieval                 coco, flickr
# blip_vqa                       vqav2, okvqa, aokvqa
# clip_feature_extractor         ViT-B-32, ViT-B-16, ViT-L-14, ViT-L-14-336, RN50
# clip                           ViT-B-32, ViT-B-16, ViT-L-14, ViT-L-14-336, RN50
# gpt_dialogue                   base
```

Sources: [README.md:162-186](), [docs/getting_started.rst:61-88]()

## Dataset System

LAVIS supports a wide variety of common language-vision datasets and implements automatic download tools to help users acquire and organize these datasets. The Dataset Zoo provides a unified interface to access these datasets:

```python
from lavis.datasets.builders import dataset_zoo
dataset_names = dataset_zoo.get_names()
print(dataset_names)
# ['aok_vqa', 'coco_caption', 'coco_retrieval', 'coco_vqa', 'conceptual_caption_12m',
#  'conceptual_caption_3m', 'didemo_retrieval', 'flickr30k', 'imagenet', 'laion2B_multi',
#  'msrvtt_caption', 'msrvtt_qa', 'msrvtt_retrieval', 'msvd_caption', 'msvd_qa', 'nlvr',
#  'nocaps', 'ok_vqa', 'sbu_caption', 'snli_ve', 'vatex_caption', 'vg_caption', 'vg_vqa']
```

Datasets and their annotations can be easily loaded using the `load_dataset()` function:

```python
from lavis.datasets.builders import load_dataset
coco_dataset = load_dataset("coco_caption")
```

The dataset system works in conjunction with processors that handle image and text preprocessing:

```mermaid
graph TD
    DatasetBuilder["DatasetBuilder"] --> |"builds"| Dataset["Dataset"]
    
    Dataset --> ImageProcessor["ImageProcessor"]
    Dataset --> TextProcessor["TextProcessor"]
    
    ImageProcessor --> |"transforms"| ProcessedImage["Processed Image"]
    TextProcessor --> |"tokenizes/processes"| ProcessedText["Processed Text"]
    
    ProcessedImage --> ModelInput["Model Input"]
    ProcessedText --> ModelInput
```

Sources: [README.md:274-286](), [docs/getting_started.rst:1-17]()

## Unified Interface for Feature Extraction

One of LAVIS's distinctive features is its unified interface for extracting features from different models:

```mermaid
graph LR
    Input["Input (Image/Text)"] --> Processors["Processors"]
    Processors --> FeatureExtractor["Feature Extractor Model"]
    FeatureExtractor --> Features["Features"]
    
    Features --> MultimodalEmbeddings["Multimodal Embeddings"]
    Features --> ImageEmbeddings["Image Embeddings"]
    Features --> TextEmbeddings["Text Embeddings"]
    
    ImageEmbeddings --> LowDimImageProjection["Low Dim Image Projection"]
    TextEmbeddings --> LowDimTextProjection["Low Dim Text Projection"]
    
    LowDimImageProjection --> CrossModalSimilarity["Cross-Modal Similarity"]
    LowDimTextProjection --> CrossModalSimilarity
```

Feature extraction can be performed through a simple, model-agnostic interface:

```python
from lavis.models import load_model_and_preprocess
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_feature_extractor", 
    model_type="base", 
    is_eval=True, 
    device=device
)

# Extract features
features_multimodal = model.extract_features(sample)
features_image = model.extract_features(sample, mode="image")
features_text = model.extract_features(sample, mode="text")
```

This unified interface allows for easy experimentation with different models as feature extractors with minimal code changes.

Sources: [README.md:238-272](), [docs/getting_started.rst:176-232]()

## Training and Evaluation Workflow

LAVIS provides a standardized workflow for training and evaluating models:

```mermaid
flowchart TD
    Config["Configuration YAML"] --> train.py["train.py"]
    
    train.py -->|"initialize"| DistributedMode["Distributed Training"]
    train.py -->|"set seeds"| RandomSeeds["Random Seeds"]
    train.py -->|"setup"| Logger["Logger"]
    
    train.py -->|"registry.get_task_class"| Task["Task Class"]
    Task -->|"build_datasets"| Datasets["Datasets"]
    Task -->|"build_model"| Model["Model"]
    
    train.py -->|"registry.get_runner_class"| Runner["Runner Class"]
    
    Runner --> RunnerInstance["Runner Instance"]
    Model --> RunnerInstance
    Task --> RunnerInstance 
    Datasets --> RunnerInstance
    
    RunnerInstance -->|"runner.train()"| Training["Training Process"]
    Training -->|"epoch/iteration loop"| Forward["Forward Pass"]
    Forward --> Loss["Loss Calculation"]
    Loss --> Backward["Backward Pass"]
    Backward --> Optimization["Optimizer Step"]
    
    Training -->|"evaluate()"| Evaluation["Evaluation"]
    Evaluation --> Metrics["Compute Metrics"]
    Metrics --> Checkpoint["Save Checkpoint"]
```

The training process is driven by YAML configuration files, making it easy to customize experiments and ensure reproducibility. Task-specific classes handle the details of dataset building, model configuration, and evaluation metrics for each task.

Sources: [README.md:310-312]()

## Extensions

LAVIS continues to evolve with new model implementations. Recent additions include:

1. **X-InstructBLIP**: A cross-modality framework built on frozen LLMs that integrates various modalities (image, video, audio, 3D)
2. **BLIP-Diffusion**: A text-to-image generation model that trains 20x faster than DreamBooth
3. **InstructBLIP**: A vision-language instruction-tuning framework using BLIP-2 models
4. **BLIP-2**: A generic and efficient pre-training strategy leveraging pretrained vision models and large language models

For more detailed information about specific models or applications, see the corresponding pages in this wiki: [BLIP Models](#4.1), [BLIP2 Models](#4.2), [ALBEF Models](#4.3), [BLIP-Diffusion](#4.4), or [Applications](#7).

Sources: [README.md:29-42](), [projects/xinstructblip/README.md:8-11]()

## Getting Started

For information about getting started with LAVIS, including installation, basic usage, and first steps with the library, see the [Getting Started](#2) page.

Sources: [README.md:137-157]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [lavis/configs/models/blip_pretrain_large.yaml](lavis/configs/models/blip_pretrain_large.yaml)
- [lavis/projects/blip2/eval/vqav2_zeroshot_opt_eval.yaml](lavis/projects/blip2/eval/vqav2_zeroshot_opt_eval.yaml)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)
- [requirements.txt](requirements.txt)
- [run_scripts/blip2/eval/validate_vqa_zeroshot_opt.sh](run_scripts/blip2/eval/validate_vqa_zeroshot_opt.sh)
- [setup.py](setup.py)

</details>



This guide provides instructions for installing LAVIS and using its core functionality. It covers installation, model loading, dataset access, and basic inference tasks. For more advanced usage like training your own models, see [Training and Evaluation](#6).

## Installation

There are two ways to install LAVIS:

### Option 1: Install from PyPI (Recommended)

```bash
pip install salesforce-lavis
```

### Option 2: Install from Source

```bash
git clone https://github.com/salesforce/LAVIS.git
cd LAVIS
pip install -e .
```

LAVIS requires Python 3.7+ and PyTorch 1.10.0+. If you're on Windows, the setup script will automatically add PyTorch's download URL to the dependency links.

Sources: [README.md:136-157](), [setup.py:8-36]()

## System Architecture Overview

Before diving into usage, let's understand how LAVIS is structured. LAVIS follows a registry-based architecture that makes it easy to use pre-trained models and datasets.

```mermaid
flowchart LR
    subgraph "User Interface"
        LoadModel["load_model_and_preprocess()"]
        LoadDataset["load_dataset()"]
    end
    
    subgraph "Registry System"
        ModelRegistry["ModelRegistry"]
        DatasetRegistry["DatasetRegistry"]
        ProcessorRegistry["ProcessorRegistry"]
    end
    
    subgraph "Components"
        Models["Models (BLIP, BLIP2, ALBEF, etc.)"]
        Datasets["Datasets"]
        ImageProcessors["Image Processors"]
        TextProcessors["Text Processors"]
    end
    
    LoadModel --> ModelRegistry
    LoadDataset --> DatasetRegistry
    ModelRegistry --> Models
    DatasetRegistry --> Datasets
    ProcessorRegistry --> ImageProcessors
    ProcessorRegistry --> TextProcessors
    Models --> ImageProcessors
    Models --> TextProcessors
```

LAVIS provides simple entry points through `load_model_and_preprocess()` and `load_dataset()` functions, which access the registry system to return appropriate components.

Sources: [README.md:106-117]()

## Model Zoo

LAVIS includes numerous pre-trained models for various vision-language tasks. You can view the available models using:

```python
from lavis.models import model_zoo
print(model_zoo)
```

This displays all supported models grouped by architecture and type:

```
==================================================
Architectures                  Types
==================================================
albef_classification           ve
albef_feature_extractor        base
albef_nlvr                     nlvr
albef_pretrain                 base
albef_retrieval                coco, flickr
albef_vqa                      vqav2
alpro_qa                       msrvtt, msvd
alpro_retrieval                msrvtt, didemo
blip_caption                   base_coco, large_coco
blip_classification            base
blip_feature_extractor         base
blip_nlvr                      nlvr
blip_pretrain                  base
blip_retrieval                 coco, flickr
blip_vqa                       vqav2, okvqa, aokvqa
clip_feature_extractor         ViT-B-32, ViT-B-16, ViT-L-14, ViT-L-14-336, RN50
clip                           ViT-B-32, ViT-B-16, ViT-L-14, ViT-L-14-336, RN50
```

Sources: [README.md:160-185](), [docs/getting_started.rst:58-88]()

## Loading Models

The primary way to load models in LAVIS is through the `load_model_and_preprocess()` function, which returns three components:

1. The model itself
2. Visual processors (for image/video preprocessing)
3. Text processors (for text preprocessing)

```mermaid
flowchart TD
    LoadFunction["load_model_and_preprocess()"]
    LoadFunction -->|"name, model_type, is_eval, device"| ModelRegistry["ModelRegistry"]
    
    ModelRegistry --> Model["Loaded Model"]
    ModelRegistry --> VisProcessor["Visual Processor"]
    ModelRegistry --> TxtProcessor["Text Processor"]
    
    Model --> |"For inference"| Tasks["Tasks (VQA, Captioning, etc.)"]
    VisProcessor --> |"image.unsqueeze(0).to(device)"| ProcessedImage["Processed Image Tensor"]
    TxtProcessor --> |"txt_processors['eval'](text)"| ProcessedText["Processed Text"]
    
    ProcessedImage --> Model
    ProcessedText --> Model
```

Examples of arguments for `load_model_and_preprocess()`:
- `name`: Model architecture (e.g., "blip_caption", "blip_vqa")
- `model_type`: Model variant (e.g., "base_coco", "vqav2")
- `is_eval`: Set to `True` for inference
- `device`: Device to load model to (e.g., "cuda", "cpu")

Sources: [README.md:202-219](), [docs/getting_started.rst:91-134]()

## Basic Tasks with LAVIS

### Image Captioning

Generate captions for images using the BLIP model:

```python
import torch
from PIL import Image
from lavis.models import load_model_and_preprocess

# Setup device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load image
raw_image = Image.open("path/to/image.jpg").convert("RGB")

# Load BLIP caption model
model, vis_processors, _ = load_model_and_preprocess(
    name="blip_caption", 
    model_type="base_coco", 
    is_eval=True, 
    device=device
)

# Preprocess the image
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)

# Generate caption
caption = model.generate({"image": image})
print(caption)  # ['a caption for the image']
```

You can also generate diverse captions using nucleus sampling:

```python
model.generate({"image": image}, use_nucleus_sampling=True)
```

Sources: [README.md:202-219](), [docs/getting_started.rst:111-152]()

### Visual Question Answering (VQA)

Answer questions about images using the BLIP VQA model:

```python
from lavis.models import load_model_and_preprocess

model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_vqa", 
    model_type="vqav2", 
    is_eval=True, 
    device=device
)

# Prepare image and question
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
question = txt_processors["eval"]("What is shown in the image?")

# Get answer
answer = model.predict_answers(
    samples={"image": image, "text_input": question},
    inference_method="generate"
)
print(answer)  # ['answer to the question']
```

Sources: [README.md:221-235](), [docs/getting_started.rst:154-172]()

### Feature Extraction

Extract multimodal features for tasks like classification or similarity computation:

```python
from lavis.models import load_model_and_preprocess

model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_feature_extractor", 
    model_type="base", 
    is_eval=True, 
    device=device
)

# Preprocess inputs
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
text = txt_processors["eval"]("a description of the image")
sample = {"image": image, "text_input": [text]}

# Extract features in different modes
features_multimodal = model.extract_features(sample)  # Joint image-text features
features_image = model.extract_features(sample, mode="image")  # Image features only
features_text = model.extract_features(sample, mode="text")  # Text features only

# Computing similarity between image and text
similarity = features_image.image_embeds_proj[:, 0, :] @ features_text.text_embeds_proj[:, 0, :].t()
print(similarity)  # tensor([[0.2622]])
```

Different feature extractors can be used by changing the `name` parameter:

```python
# Using ALBEF as feature extractor
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="albef_feature_extractor", model_type="base", is_eval=True, device=device
)

# Using CLIP as feature extractor
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="clip_feature_extractor", model_type="ViT-B-32", is_eval=True, device=device
)
```

Sources: [README.md:237-272](), [docs/getting_started.rst:175-232]()

## Loading Datasets

LAVIS provides automatic download and loading tools for many common vision-language datasets. Here's how to view available datasets and load them:

```python
from lavis.datasets.builders import dataset_zoo

# List available datasets
dataset_names = dataset_zoo.get_names()
print(dataset_names)
# ['aok_vqa', 'coco_caption', 'coco_retrieval', 'coco_vqa', 'conceptual_caption_12m',
#  'conceptual_caption_3m', 'didemo_retrieval', 'flickr30k', 'imagenet', 'laion2B_multi',
#  'msrvtt_caption', 'msrvtt_qa', 'msrvtt_retrieval', 'msvd_caption', 'msvd_qa', 'nlvr',
#  'nocaps', 'ok_vqa', 'sbu_caption', 'snli_ve', 'vatex_caption', 'vg_caption', 'vg_vqa']
```

To load a dataset:

```python
from lavis.datasets.builders import load_dataset

# Load COCO caption dataset
coco_dataset = load_dataset("coco_caption")

print(coco_dataset.keys())  # dict_keys(['train', 'val', 'test'])
print(len(coco_dataset["train"]))  # 566747
print(coco_dataset["train"][0])  
# {'image': <PIL.Image.Image image mode=RGB size=640x480>,
#  'text_input': 'A woman wearing a net on her head cutting a cake.',
#  'image_id': 0}
```

If you already have the dataset downloaded, you can specify the path:

```python
coco_dataset = load_dataset("coco_caption", vis_path=YOUR_LOCAL_PATH)
```

Sources: [README.md:274-304](), [docs/getting_started.rst:1-56]()

## Next Steps

After getting comfortable with the basics, you can explore:

- [Core Architecture](#3) for a deeper understanding of how LAVIS works
- [Models](#4) for detailed information about the different model architectures
- [Training and Evaluation](#6) to learn how to train and evaluate models
- [Applications](#7) for specific use cases and examples

The [Jupyter Notebook Examples](https://github.com/salesforce/LAVIS/tree/main/examples) in the repository provide additional hands-on examples for various tasks.

Sources: [README.md:306-317]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [evaluate.py](evaluate.py)
- [lavis/common/registry.py](lavis/common/registry.py)
- [lavis/datasets/builders/__init__.py](lavis/datasets/builders/__init__.py)
- [lavis/datasets/builders/base_dataset_builder.py](lavis/datasets/builders/base_dataset_builder.py)
- [lavis/models/__init__.py](lavis/models/__init__.py)
- [lavis/processors/__init__.py](lavis/processors/__init__.py)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



This document describes the core architectural components of LAVIS, a comprehensive library for Language-Vision Intelligence. It explains the high-level design, component interactions, and the registry system that enables LAVIS's modular and extensible architecture. For information about specific models, see [Models](#4), and for details on datasets and data loading, see [Datasets and Data Loading](#5).

## Overview of LAVIS Architecture

LAVIS uses a modular, registry-based architecture that facilitates extension and customization while providing simple interfaces for common tasks. The architecture consists of several key components that work together through a central registry system.

```mermaid
flowchart TD
    subgraph "Core Components"
        Registry["Registry System"]
        ModelSystem["Model System"]
        DatasetSystem["Dataset System"]
        ProcessorSystem["Processor System"]
        TaskSystem["Task System"]
        RunnerSystem["Runner System"]
    end

    User["Application/User"] --> ModelLoading["load_model_and_preprocess()"]
    User --> DatasetLoading["load_dataset()"]
    User --> RunnerInterface["RunnerBase"]
    
    ModelLoading --> Registry
    DatasetLoading --> Registry
    RunnerInterface --> Registry
    
    Registry --> ModelSystem
    Registry --> DatasetSystem
    Registry --> ProcessorSystem
    Registry --> TaskSystem
    Registry --> RunnerSystem
    
    ModelSystem --> ProcessorSystem
    TaskSystem --> ModelSystem
    TaskSystem --> DatasetSystem
    RunnerSystem --> TaskSystem
```

**Key Entry Points:**
- `load_model_and_preprocess()`: Loads a model and its associated preprocessors
- `load_dataset()`: Loads a dataset by name
- `Runner`: Manages training and evaluation processes

Sources: [lavis/common/registry.py](), [lavis/models/__init__.py:183-228](), [lavis/datasets/builders/__init__.py:230-265]()

## Registry System

The Registry is the central component that enables the modular design of LAVIS. It maintains mappings between names and implementations for various component types, enabling late binding and dynamic component resolution.

```mermaid
classDiagram
    class Registry {
        +mapping: dict
        +register_builder(name): function
        +register_model(name): function
        +register_processor(name): function
        +register_task(name): function
        +register_runner(name): function
        +get_builder_class(name): class
        +get_model_class(name): class
        +get_processor_class(name): class
        +get_task_class(name): class
        +get_runner_class(name): class
    }

    Registry --> "ModelNameMapping" : mapping["model_name_mapping"]
    Registry --> "BuilderNameMapping" : mapping["builder_name_mapping"]
    Registry --> "ProcessorNameMapping" : mapping["processor_name_mapping"]
    Registry --> "TaskNameMapping" : mapping["task_name_mapping"] 
    Registry --> "RunnerNameMapping" : mapping["runner_name_mapping"]
    Registry --> "PathMapping" : mapping["paths"]
```

The Registry serves as a service locator pattern implementation, allowing components to be registered with names and later retrieved. Components are registered using decorator functions:

```python
@registry.register_model("blip_caption")
class BlipCaption(BlipBase):
    """BLIP Caption model"""
    ...
```

The Registry maintains separate mappings for different component types:
- `model_name_mapping`: Maps model names to model classes
- `builder_name_mapping`: Maps dataset builder names to builder classes
- `processor_name_mapping`: Maps processor names to processor classes
- `task_name_mapping`: Maps task names to task classes
- `runner_name_mapping`: Maps runner names to runner classes

Sources: [lavis/common/registry.py:9-329]()

## Model System

The Model System provides a unified interface for creating, loading, and using various vision-language models. Models in LAVIS follow a hierarchical structure, with base abstract classes defining common interfaces and specific implementations for different model architectures.

```mermaid
flowchart TD
    subgraph "Model Loading System"
        LoadModel["load_model()"]
        LoadModelPreprocess["load_model_and_preprocess()"]
        
        LoadModel --> GetModelClass["registry.get_model_class()"]
        LoadModelPreprocess --> GetModelClass
        LoadModelPreprocess --> LoadPreprocess["load_preprocess()"]
        
        GetModelClass --> FromPretrained["model_cls.from_pretrained()"]
        FromPretrained --> Model["Model Instance"]
        
        LoadPreprocess --> BuildProcFromCfg["_build_proc_from_cfg()"]
        BuildProcFromCfg --> GetProcClass["registry.get_processor_class()"]
        GetProcClass --> ProcFromConfig["processor_cls.from_config()"]
        ProcFromConfig --> Processors["Processor Instances"]
    end
```

### Model Hierarchy

LAVIS implements multiple model families that share common base classes:

```mermaid
classDiagram
    BaseModel <|-- BlipBase
    BaseModel <|-- AlbefBase
    BaseModel <|-- Blip2Base
    BaseModel <|-- ClipBase
    
    BlipBase <|-- BlipCaption
    BlipBase <|-- BlipVQA
    BlipBase <|-- BlipRetrieval
    BlipBase <|-- BlipFeatureExtractor
    
    AlbefBase <|-- AlbefVQA
    AlbefBase <|-- AlbefRetrieval
    AlbefBase <|-- AlbefFeatureExtractor
    
    Blip2Base <|-- Blip2Qformer
    Blip2Base <|-- Blip2OPT
    Blip2Base <|-- Blip2T5
    
    Blip2OPT <|-- BlipDiffusion
    Blip2OPT <|-- InstructBLIP
    Blip2OPT <|-- XInstructBLIP
```

### Model Loading

Models are loaded through the `load_model()` and `load_model_and_preprocess()` functions:

1. `load_model()` retrieves the model class from the registry and calls its `from_pretrained()` method
2. `load_model_and_preprocess()` additionally loads the preprocessors associated with the model

The model zoo provides a convenient way to list available models:

```python
from lavis.models import model_zoo
print(model_zoo)
```

Sources: [lavis/models/__init__.py:97-128](), [lavis/models/__init__.py:183-228](), [lavis/models/__init__.py:231-270]()

## Dataset System

The Dataset System provides a unified interface for loading datasets and their annotations. Dataset builders handle downloading, preprocessing, and construction of dataset instances.

```mermaid
flowchart TD
    subgraph "Dataset Loading System"
        LoadDataset["load_dataset()"]
        LoadDataset --> GetBuilderClass["registry.get_builder_class()"]
        GetBuilderClass --> BuilderInstance["Builder Instance"]
        BuilderInstance --> BuildDatasets["builder.build_datasets()"]
        BuildDatasets --> Download["_download_data()"]
        BuildDatasets --> Build["build()"]
        
        Download --> DownloadAnn["_download_ann()"]
        Download --> DownloadVis["_download_vis()"]
        
        Build --> BuildProcessors["build_processors()"]
        Build --> CreateDatasets["Create Dataset Instances"]
        
        BuildProcessors --> TextProcessors["Text Processors"]
        BuildProcessors --> VisProcessors["Visual Processors"]
    end
```

### Dataset Builders

Dataset builders handle downloading annotations and visual data, creating processors for the dataset, and constructing dataset instances.

```mermaid
classDiagram
    class BaseDatasetBuilder {
        +config: Config
        +vis_processors: dict
        +text_processors: dict
        +build_datasets(): dict
        +build_processors(): None
        +build(): dict
        +_download_data(): None
    }
    
    BaseDatasetBuilder <|-- COCOCapBuilder
    BaseDatasetBuilder <|-- COCOVQABuilder
    BaseDatasetBuilder <|-- Flickr30kBuilder
    BaseDatasetBuilder <|-- MSRVTTRetrievalBuilder
    
    BaseDatasetBuilder --> BaseProcessor
```

### Dataset Loading

Datasets are loaded through the `load_dataset()` function:

1. Get the builder class from the registry
2. Create a builder instance
3. Call `build_datasets()` on the builder
4. Return the dictionary of dataset splits (train, val, test)

The dataset zoo provides a convenient way to list available datasets:

```python
from lavis.datasets.builders import dataset_zoo
print(dataset_zoo.get_names())
```

Sources: [lavis/datasets/builders/__init__.py:230-265](), [lavis/datasets/builders/base_dataset_builder.py:23-236]()

## Processor System

The Processor System handles data transformation and preprocessing. Processors convert raw inputs (images, text) into formats required by models.

```mermaid
flowchart TD
    subgraph "Processor System"
        LoadProcessor["load_processor()"]
        LoadProcessor --> GetProcessorClass["registry.get_processor_class()"]
        GetProcessorClass --> ProcessorFromConfig["processor.from_config()"]
        ProcessorFromConfig --> ProcessorInstance["Processor Instance"]
        
        ProcessorInstance --> ProcessImage["Process Images"]
        ProcessorInstance --> ProcessText["Process Text"]
    end
```

### Processor Types

LAVIS implements various processors for different data types and models:

- **Image Processors**: Transform raw images for model input
  - `BlipImageTrainProcessor`: Image preprocessing for BLIP during training
  - `BlipImageEvalProcessor`: Image preprocessing for BLIP during evaluation
  - `Blip2ImageTrainProcessor`: Image preprocessing for BLIP-2

- **Text Processors**: Transform text for model input
  - `BlipCaptionProcessor`: Process text captions for BLIP
  - `BlipInstructionProcessor`: Process instruction text for BLIP models

- **Other Processors**: For audio, video, 3D data, etc.

Sources: [lavis/processors/__init__.py:61-69](), [lavis/models/__init__.py:131-180]()

## Task and Runner System

Tasks and Runners manage the training and evaluation workflows in LAVIS.

```mermaid
flowchart TD
    subgraph "Training and Evaluation System"
        TrainScript["train.py"]
        TrainScript --> LoadConfig["Load Config"]
        LoadConfig --> SetupTask["tasks.setup_task()"]
        SetupTask --> TaskInstance["Task Instance"]
        
        TaskInstance --> BuildDatasets["task.build_datasets()"]
        TaskInstance --> BuildModel["task.build_model()"]
        
        BuildDatasets --> Datasets["Dataset Instances"]
        BuildModel --> Model["Model Instance"]
        
        TrainScript --> RunnerClass["registry.get_runner_class()"]
        RunnerClass --> RunnerInstance["Runner Instance"]
        
        RunnerInstance --> Train["runner.train()"]
        RunnerInstance --> Evaluate["runner.evaluate()"]
        
        Datasets --> RunnerInstance
        Model --> RunnerInstance
        TaskInstance --> RunnerInstance
    end
```

### Tasks

Tasks encapsulate the task-specific logic for vision-language tasks:
- Define datasets and models required for a specific task
- Implement task-specific evaluation metrics
- Provide task-specific processing logic

Common tasks include:
- Image-text retrieval
- Visual question answering
- Image captioning
- Multimodal classification

### Runners

Runners manage the training and evaluation loops:
- Handle distributed training across multiple GPUs
- Manage checkpointing and model saving
- Implement optimization routines
- Log metrics and results

Sources: [evaluate.py:64-92]()

## Summary

LAVIS's core architecture is built around a central registry system that enables modular, extensible components. The main components include:

1. **Registry System**: Centralized component registration and discovery
2. **Model System**: Hierarchical models with unified interfaces
3. **Dataset System**: Dataset builders with automatic download capabilities
4. **Processor System**: Data transformation for model inputs
5. **Task and Runner System**: Task-specific logic and training/evaluation workflows

This architecture allows LAVIS to:
- Provide easy access to state-of-the-art vision-language models
- Support various tasks with minimal code changes
- Enable extension with new models, datasets, and tasks
- Maintain a consistent interface across different components

The entry points for most users are the `load_model_and_preprocess()` and `load_dataset()` functions, which provide simple interfaces to access the rich functionality of the library.

---

# Page: Models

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

# Page: BLIP Models

# BLIP Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/classification.py](app/classification.py)
- [app/main.py](app/main.py)
- [app/multimodal_search.py](app/multimodal_search.py)
- [lavis/models/albef_models/__init__.py](lavis/models/albef_models/__init__.py)
- [lavis/models/albef_models/albef_classification.py](lavis/models/albef_models/albef_classification.py)
- [lavis/models/albef_models/albef_retrieval.py](lavis/models/albef_models/albef_retrieval.py)
- [lavis/models/albef_models/albef_vqa.py](lavis/models/albef_models/albef_vqa.py)
- [lavis/models/blip_models/blip.py](lavis/models/blip_models/blip.py)
- [lavis/models/blip_models/blip_caption.py](lavis/models/blip_models/blip_caption.py)
- [lavis/models/blip_models/blip_classification.py](lavis/models/blip_models/blip_classification.py)
- [lavis/models/blip_models/blip_pretrain.py](lavis/models/blip_models/blip_pretrain.py)
- [lavis/models/blip_models/blip_retrieval.py](lavis/models/blip_models/blip_retrieval.py)
- [lavis/models/blip_models/blip_vqa.py](lavis/models/blip_models/blip_vqa.py)
- [lavis/models/med.py](lavis/models/med.py)

</details>



This wiki page documents the BLIP (Bootstrapping Language-Image Pre-training) models implemented in the LAVIS framework. BLIP models are designed for multimodal learning tasks that bridge vision and language. This page covers the architecture, implementation details, and various specialized BLIP models for different tasks such as captioning, visual question answering, and retrieval. For information about BLIP2 models, which are an evolution of BLIP, see [BLIP2 Models](#4.2).

## BLIP Architecture Overview

BLIP uses a multimodal mixture of encoder-decoder architecture that effectively unifies vision-language understanding and generation. The architecture consists of three main components: a vision encoder based on Vision Transformer (ViT), a text encoder based on BERT, and a text decoder for generative tasks.

```mermaid
flowchart TD
    subgraph "BLIP Architecture"
        Image["Input Image"] --> VisEnc["Vision Transformer Encoder"]
        Text["Text Input"] --> TextEnc["Text Encoder (BERT)"]
        
        VisEnc --> ImageFeatures["Image Embeddings"]
        TextEnc --> TextFeatures["Text Embeddings"]
        
        ImageFeatures --> MultiModal["Multimodal Fusion"]
        TextFeatures --> MultiModal
        
        MultiModal --> Tasks["Task-Specific Heads"]
        
        Tasks --> ITM["Image-Text Matching"]
        Tasks --> ITC["Image-Text Contrastive Learning"]
        Tasks --> TextGen["Text Generation"]
    end
```

Sources: [lavis/models/blip_models/blip.py:20-65](lavis/models/blip_models/blip.py:20-65)

## BLIP Implementation Hierarchy

The BLIP models follow a hierarchical structure with specialized classes for different tasks. All BLIP models inherit from a common `BlipBase` class, which provides shared functionality such as tokenizer initialization and weight loading.

```mermaid
classDiagram
    class BaseModel {
        +forward()
        +load_checkpoint_from_config()
    }
    
    class BlipBase {
        +init_tokenizer()
        +load_from_pretrained()
    }
    
    class BlipPretrain {
        +forward()
        +_rampup_factor()
    }
    
    class BlipCaption {
        +forward()
        +generate()
    }
    
    class BlipVQA {
        +forward()
        +predict_answers()
    }
    
    class BlipRetrieval {
        +forward()
        +compute_sim_matrix()
    }
    
    class BlipClassification {
        +forward()
        +predict()
    }
    
    BaseModel <|-- BlipBase
    BlipBase <|-- BlipPretrain
    BlipBase <|-- BlipCaption
    BlipBase <|-- BlipVQA
    BlipBase <|-- BlipRetrieval
    BlipBase <|-- BlipClassification
```

Sources: 
- [lavis/models/blip_models/blip.py:20-65](lavis/models/blip_models/blip.py:20-65)
- [lavis/models/blip_models/blip_caption.py:20-39](lavis/models/blip_models/blip_caption.py:20-39)
- [lavis/models/blip_models/blip_vqa.py:21-41](lavis/models/blip_models/blip_vqa.py:21-41)
- [lavis/models/blip_models/blip_retrieval.py:31-50](lavis/models/blip_models/blip_retrieval.py:31-50)
- [lavis/models/blip_models/blip_classification.py:24-29](lavis/models/blip_models/blip_classification.py:24-29)
- [lavis/models/blip_models/blip_pretrain.py:26-38](lavis/models/blip_models/blip_pretrain.py:26-38)

## Core Components

### BlipBase

`BlipBase` is the foundation class for all BLIP models. It provides essential functionality:

1. Tokenizer initialization
2. Pretrained model weight loading
3. Position embedding interpolation for image encoders

This class serves as an interface for the common operations shared across different BLIP model variants.

```python
class BlipBase(BaseModel):
    def __init__(self):
        super().__init__()
        # Version compatibility check
        
    @classmethod
    def init_tokenizer(cls):
        # Initialize a BERT tokenizer with additional special tokens
        
    def load_from_pretrained(self, url_or_filename):
        # Load and process model weights from a checkpoint
```

Sources: [lavis/models/blip_models/blip.py:20-65](lavis/models/blip_models/blip.py:20-65)

### Vision Encoder

The vision encoder in BLIP is a Vision Transformer (ViT) that processes images and extracts visual features. It divides the image into patches, applies a series of transformer layers, and outputs image embeddings.

### Text Encoder

The text encoder is built on BERT architecture with modifications for multimodal tasks. It processes text tokens and can also incorporate visual features through cross-attention mechanisms.

### Text Decoder

For generative tasks like image captioning, BLIP employs a text decoder that generates text based on both visual and text features. The decoder is implemented as an XBertLMHeadDecoder that builds on the BERT architecture.

```mermaid
flowchart TD
    subgraph "BLIP Component Interactions"
        ImageInput["Image Input"] --> VisionEncoder["VisionTransformerEncoder"]
        TextInput["Text Input"] --> Tokenizer["BERT Tokenizer"]
        
        Tokenizer --> TextEncoder["XBertEncoder"]
        VisionEncoder --> ImageEmbeds["Image Embeddings"]
        
        ImageEmbeds --> CrossAttention["Cross Attention"]
        TextEncoder --> CrossAttention
        
        CrossAttention --> TextDecoder["XBertLMHeadDecoder"]
        
        TextDecoder --> Output["Generated Text/Predictions"]
    end
```

Sources:
- [lavis/models/blip_models/blip.py:20-65](lavis/models/blip_models/blip.py:20-65)
- [lavis/models/med.py:718-851](lavis/models/med.py:718-851)

## BLIP Model Variants

BLIP provides specialized models for different vision-language tasks:

### 1. BlipPretrain

The pretraining model combines multiple objectives:
- Image-Text Contrastive Learning (ITC)
- Image-Text Matching (ITM)
- Language Modeling (LM)

It establishes the foundation for other task-specific models through transfer learning.

```python
@registry.register_model("blip_pretrain")
class BlipPretrain(BlipBase, SharedQueueMixin, MomentumDistilationMixin):
    """
    BLIP pretrain model.
    Supported model types:
        - base: BLIP base model before pretraining.
    """
```

Sources: [lavis/models/blip_models/blip_pretrain.py:26-38](lavis/models/blip_models/blip_pretrain.py:26-38)

### 2. BlipCaption

Specialized for image captioning tasks:

```python
@registry.register_model("blip_caption")
class BlipCaption(BlipBase):
    """
    BLIP captioning model.
    Supported model types:
        - base_coco: fine-tuned BLIP base model on COCO caption dataset (Karparthy split).
        - large_coco: fine-tuned BLIP large model on COCO caption dataset (Karparthy split).
    """
```

It generates descriptive text for input images and supports both deterministic and sampled (nucleus sampling) generation modes.

Sources: [lavis/models/blip_models/blip_caption.py:20-39](lavis/models/blip_models/blip_caption.py:20-39)

### 3. BlipVQA

Designed for visual question answering:

```python
@registry.register_model("blip_vqa")
class BlipVQA(BlipBase):
    """
    BLIP VQA models.
    Supported model types:
        - base: vqa model initialized with pre-trained BLIP base model on 115M image-text pairs; not fine-tuned.
        - vqav2: fine-tuned BLIP base model on VQA v2.0 dataset.
    """
```

It takes an image and a question as input and generates an answer. The model supports both open-ended answer generation and answer ranking from a predefined list.

Sources: [lavis/models/blip_models/blip_vqa.py:21-41](lavis/models/blip_models/blip_vqa.py:21-41)

### 4. BlipRetrieval

Specialized for image-text retrieval tasks:

```python
@registry.register_model("blip_retrieval")
class BlipRetrieval(BlipBase, MomentumDistilationMixin, SharedQueueMixin):
    """
    BLIP retrieval model.
    Supported model types:
        - coco: fine-tuned BLIP base model on COCO dataset (Karpathy split).
        - flickr: fine-tuned BLIP base model on Flickr30k dataset.
    """
```

It computes similarity scores between images and text, enabling retrieval of images given text queries or vice versa.

Sources: [lavis/models/blip_models/blip_retrieval.py:31-50](lavis/models/blip_models/blip_retrieval.py:31-50)

### 5. BlipClassification

Used for classification tasks where an image is classified based on textual class descriptions:

```python
@registry.register_model("blip_classification")
class BlipClassification(BlipBase, MomentumDistilationMixin):
    """
    BLIP classification model.
    """
```

Sources: [lavis/models/blip_models/blip_classification.py:24-29](lavis/models/blip_models/blip_classification.py:24-29)

## Data Flow in BLIP Models

The following diagram illustrates how data flows through the components of a BLIP model:

```mermaid
flowchart TD
    subgraph "Forward Pass Flow"
        direction LR
        
        Input["Input: image, text_input"] --> Preprocess["Preprocessing:
        - Image transformation
        - Text tokenization"]
        
        Preprocess --> Encoder["Encoder Stage:
        - Image encoding
        - Text encoding"]
        
        Encoder --> Fusion["Multimodal Fusion:
        - Cross-attention
        - Feature alignment"]
        
        Fusion --> TaskHead["Task-Specific Head:
        - Caption generation
        - Answer prediction
        - Similarity calculation
        - Classification"]
        
        TaskHead --> Output["Output:
        - Generated text
        - Predicted answers
        - Similarity scores
        - Class probabilities"]
    end
```

Sources:
- [lavis/models/blip_models/blip_caption.py:90-134](lavis/models/blip_models/blip_caption.py:90-134)
- [lavis/models/blip_models/blip_vqa.py:54-101](lavis/models/blip_models/blip_vqa.py:54-101)
- [lavis/models/blip_models/blip_retrieval.py:107-356](lavis/models/blip_models/blip_retrieval.py:107-356)

## Advanced Features

### Momentum Distillation

BLIP implements momentum distillation, where a momentum-updated teacher model guides the learning of the student model. This technique is particularly useful for tasks like image-text retrieval and classification.

```python
# Momentum Distillation implementation in BlipRetrieval
with torch.no_grad():
    self._momentum_update()
    image_embeds_m = self.visual_encoder_m(image)
    image_feat_m = F.normalize(
        self.vision_proj_m(image_embeds_m[:, 0, :]), dim=-1
    )
    # ... more momentum model processing
    
    sim_i2t_targets = (
        alpha * F.softmax(sim_i2t_m, dim=1) + (1 - alpha) * sim_targets
    )
```

Sources: [lavis/models/blip_models/blip_retrieval.py:180-205](lavis/models/blip_models/blip_retrieval.py:180-205)

### Shared Queue Mechanism

For contrastive learning tasks, BLIP maintains a queue of previously processed features to enable comparison with a larger set of negative examples:

```python
# Queue management in BlipRetrieval
self.register_buffer("image_queue", torch.randn(embed_dim, queue_size))
self.register_buffer("text_queue", torch.randn(embed_dim, queue_size))
self.register_buffer("idx_queue", torch.full((1, queue_size), -100))
self.register_buffer("queue_ptr", torch.zeros(1, dtype=torch.long))
```

Sources: [lavis/models/blip_models/blip_retrieval.py:96-99](lavis/models/blip_models/blip_retrieval.py:96-99)

## Using BLIP Models

BLIP models can be easily loaded and used from the LAVIS library:

### Loading Models

```python
from lavis.models import load_model, load_model_and_preprocess

# Load just the model
model = load_model("blip_caption", "base_coco")

# Load model with appropriate preprocessors
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip_vqa", "vqav2"
)
```

### Example: Image Captioning

```python
# Process the image
raw_image = Image.open("path/to/image.jpg").convert("RGB")
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)

# Generate caption
captions = model.generate({"image": image})
print(captions)
```

### Example: Visual Question Answering

```python
# Process the image and question
raw_image = Image.open("path/to/image.jpg").convert("RGB")
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
question = "What is shown in the image?"
question = txt_processors["eval"](question)

# Predict answer
samples = {"image": image, "text_input": [question]}
answers = model.predict_answers(samples)
print(answers)
```

## Applications of BLIP Models

BLIP models are used in various applications as demonstrated in the app directory:

1. Image captioning
2. Multimodal search
3. Visual question answering
4. Image-text matching
5. Text localization
6. Classification

```mermaid
flowchart LR
    subgraph "BLIP Applications"
        direction TB
        
        BLIP["BLIP Models"] --> Cap["Image Captioning"]
        BLIP --> VQA["Visual Question Answering"]
        BLIP --> Ret["Image-Text Retrieval"]
        BLIP --> Class["Zero-shot Classification"]
        BLIP --> Search["Multimodal Search"]
        BLIP --> Loc["Text Localization"]
    end
```

Sources: [app/main.py:16-25](app/main.py:16-25)

## Conclusion

BLIP models provide a unified framework for vision-language tasks by effectively combining image and text understanding. The architecture's flexibility allows for specialization across various tasks while maintaining strong performance. The implementation in LAVIS makes these powerful models accessible and easy to use for researchers and practitioners.

---

# Page: BLIP2 Models

# BLIP2 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/blip2_instructed_generation.ipynb](examples/blip2_instructed_generation.ipynb)
- [lavis/__init__.py](lavis/__init__.py)
- [lavis/configs/default.yaml](lavis/configs/default.yaml)
- [lavis/configs/models/blip2/blip2_caption_flant5xl.yaml](lavis/configs/models/blip2/blip2_caption_flant5xl.yaml)
- [lavis/configs/models/blip2/blip2_caption_opt2.7b.yaml](lavis/configs/models/blip2/blip2_caption_opt2.7b.yaml)
- [lavis/configs/models/blip2/blip2_caption_opt6.7b.yaml](lavis/configs/models/blip2/blip2_caption_opt6.7b.yaml)
- [lavis/configs/models/blip2/blip2_coco.yaml](lavis/configs/models/blip2/blip2_coco.yaml)
- [lavis/configs/models/blip2/blip2_pretrain.yaml](lavis/configs/models/blip2/blip2_pretrain.yaml)
- [lavis/configs/models/blip2/blip2_pretrain_flant5xl.yaml](lavis/configs/models/blip2/blip2_pretrain_flant5xl.yaml)
- [lavis/configs/models/blip2/blip2_pretrain_flant5xl_vitL.yaml](lavis/configs/models/blip2/blip2_pretrain_flant5xl_vitL.yaml)
- [lavis/configs/models/blip2/blip2_pretrain_flant5xxl.yaml](lavis/configs/models/blip2/blip2_pretrain_flant5xxl.yaml)
- [lavis/configs/models/blip2/blip2_pretrain_vitL.yaml](lavis/configs/models/blip2/blip2_pretrain_vitL.yaml)
- [lavis/datasets/datasets/caption_datasets.py](lavis/datasets/datasets/caption_datasets.py)
- [lavis/models/blip2_models/blip2.py](lavis/models/blip2_models/blip2.py)
- [lavis/models/blip2_models/blip2_image_text_matching.py](lavis/models/blip2_models/blip2_image_text_matching.py)
- [lavis/models/blip2_models/blip2_opt.py](lavis/models/blip2_models/blip2_opt.py)
- [lavis/models/blip2_models/blip2_qformer.py](lavis/models/blip2_models/blip2_qformer.py)
- [lavis/models/blip2_models/blip2_t5.py](lavis/models/blip2_models/blip2_t5.py)
- [lavis/models/clip_vit.py](lavis/models/clip_vit.py)
- [lavis/models/eva_vit.py](lavis/models/eva_vit.py)
- [lavis/processors/base_processor.py](lavis/processors/base_processor.py)
- [lavis/projects/blip2/train/retrieval_coco_ft.yaml](lavis/projects/blip2/train/retrieval_coco_ft.yaml)
- [run_scripts/blip2/train/train_retrieval_coco.sh](run_scripts/blip2/train/train_retrieval_coco.sh)

</details>



This document provides a technical overview of BLIP2 (Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models) models in the LAVIS library. It covers the architecture, different model variants, and their usage. For information about the original BLIP models, see [BLIP Models](#4.1).

## Architecture Overview

BLIP2 builds upon the original BLIP model by introducing a modular architecture that connects a frozen vision encoder with frozen large language models (LLMs) through a lightweight Querying Transformer (Q-Former).

```mermaid
flowchart TD
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:2px
    classDef secondary fill:#f5f5f5,stroke:#333,stroke-width:1px

    subgraph "BLIP2 Architecture"
        direction LR
        A["Input Image"] --> B["Vision Encoder\n(Frozen EVA/CLIP ViT)"]
        B --> C["LayerNorm"]
        C --> D["Q-Former\n(Learnable Query Tokens)"]
        D --> E["Language Model\n(OPT or T5)"]
        E --> F["Text Output"]
        
        G["Text Input\n(Optional)"] -.-> D
    end

    class A,B,C,D,E,F,G primary
```

Sources: [lavis/models/blip2_models/blip2.py](), [lavis/models/blip2_models/blip2_opt.py](), [lavis/models/blip2_models/blip2_t5.py]()

### Key Components

The BLIP2 architecture consists of three main components:

1. **Vision Encoder**: A frozen pretrained vision transformer (ViT) used to extract visual features from images.
2. **Q-Former**: A query-based transformer that bridges the vision encoder and language model.
3. **Language Model**: Either OPT or T5, used for text generation.

```mermaid
flowchart TD
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:2px
    classDef secondary fill:#f5f5f5,stroke:#333,stroke-width:1px

    subgraph "BLIP2 Components in Detail"
        A1["Input Image"] --> B1["Vision Encoder"]
        
        subgraph "Vision Encoder (Frozen)"
            B1 --> B2["EVA-CLIP ViT-g or\nCLIP ViT-L"]
            B2 --> B3["LayerNorm"]
        end
        
        subgraph "Q-Former"
            B3 --> C1["Learnable Query Tokens"]
            C1 --> C2["Cross-Attention layers"]
            C2 --> C3["Self-Attention layers"]
            C3 --> C4["Projection Layer"]
        end
        
        subgraph "Language Model (Frozen)"
            C4 --> D1["OPT Model\n(2.7B/6.7B)"]
            C4 --> D2["T5 Model\n(FLAN-T5-XL/XXL)"]
            D1 --> E1["Text Generation"]
            D2 --> E1
        end
    end

    class A1,B1,B2,B3,C1,C2,C3,C4,D1,D2,E1 secondary
```

Sources: [lavis/models/blip2_models/blip2.py:29-186](), [lavis/models/clip_vit.py](), [lavis/models/eva_vit.py]()

## BLIP2 Model Variants

LAVIS implements several variants of BLIP2, each with different language model backends and purposes:

| Model           | Language Model     | Primary Use Cases                      | Class Name        |
|-----------------|--------------------|-----------------------------------------|-------------------|
| BLIP2-OPT       | OPT (2.7B or 6.7B) | Image captioning, VQA                   | `Blip2OPT`        |
| BLIP2-T5        | FlanT5 (XL or XXL) | Image captioning, VQA                   | `Blip2T5`         |
| BLIP2-QFormer   | None (base model)  | Feature extraction, retrieval           | `Blip2Qformer`    |
| BLIP2-ITM       | None               | Image-text matching                     | `Blip2ITM`        |

Sources: [lavis/models/blip2_models/blip2_opt.py:21-42](), [lavis/models/blip2_models/blip2_t5.py:19-41](), [lavis/models/blip2_models/blip2_qformer.py:25-43](), [lavis/models/blip2_models/blip2_image_text_matching.py:14-26]()

### BLIP2-OPT

BLIP2-OPT combines a vision encoder and Q-Former with the OPT large language model. It's available in two sizes based on the OPT model used: 2.7B or 6.7B parameters.

```mermaid
classDiagram
    direction TB
    class Blip2Base {
        +init_tokenizer()
        +init_vision_encoder()
        +init_Qformer()
        +maybe_autocast()
        +load_from_pretrained()
    }
    
    class Blip2OPT {
        +forward()
        +generate()
        +predict_answers()
        +from_config()
        -PRETRAINED_MODEL_CONFIG_DICT
    }
    
    Blip2Base <|-- Blip2OPT
    
    note for Blip2OPT "Uses OPT (2.7B or 6.7B)\nfor text generation"
```

Sources: [lavis/models/blip2_models/blip2_opt.py:22-425]()

#### Key Features:

- Uses OPT language model (2.7B or 6.7B variants)
- Supports image captioning through the `generate()` method
- Supports visual question answering through the `predict_answers()` method
- Can apply lemmatization to answers for evaluation
- Available pretrained models include:
  - `pretrain_opt2.7b`
  - `pretrain_opt6.7b`
  - `caption_coco_opt2.7b`
  - `caption_coco_opt6.7b`

### BLIP2-T5

BLIP2-T5 integrates T5 (specifically FLAN-T5) language models with the BLIP2 architecture, offering an alternative to the OPT-based version.

```mermaid
classDiagram
    direction TB
    class Blip2Base {
        +init_tokenizer()
        +init_vision_encoder()
        +init_Qformer()
        +maybe_autocast()
        +load_from_pretrained()
    }
    
    class Blip2T5 {
        +forward()
        +generate()
        +predict_answers()
        +from_config()
        -PRETRAINED_MODEL_CONFIG_DICT
    }
    
    Blip2Base <|-- Blip2T5
    
    note for Blip2T5 "Uses FLAN-T5 (XL or XXL)\nfor text generation"
```

Sources: [lavis/models/blip2_models/blip2_t5.py:20-383]()

#### Key Features:

- Uses FLAN-T5 language model (XL or XXL variants)
- Similar interface to BLIP2-OPT but with different language model backend
- Optimized for bfloat16 precision for T5 components
- Available pretrained models include:
  - `pretrain_flant5xl`
  - `pretrain_flant5xl_vitL`
  - `pretrain_flant5xxl`
  - `caption_coco_flant5xl`

### BLIP2-QFormer and Feature Extraction

The base BLIP2-QFormer model serves as a feature extractor and foundation for retrieval tasks.

```mermaid
classDiagram
    direction TB
    class Blip2Base {
        +init_tokenizer()
        +init_vision_encoder()
        +init_Qformer()
        +maybe_autocast()
        +load_from_pretrained()
    }
    
    class Blip2Qformer {
        +forward()
        +generate()
        +forward_image()
        +forward_text()
        +compute_itm()
        +extract_features()
        -PRETRAINED_MODEL_CONFIG_DICT
    }
    
    Blip2Base <|-- Blip2Qformer
    
    note for Blip2Qformer "Base model for feature extraction\nand retrieval tasks"
```

Sources: [lavis/models/blip2_models/blip2_qformer.py:25-493]()

#### Key Features:

- Primarily used for feature extraction and retrieval
- Implements image-text contrastive learning
- Can extract multimodal, image-only, or text-only features
- Available pretrained models include:
  - `pretrain` (with EVA-CLIP)
  - `pretrain_vitL` (with CLIP-L)
  - `coco` (finetuned on COCO)

### BLIP2-ITM (Image-Text Matching)

BLIP2-ITM specializes in determining whether an image and text match each other.

```mermaid
classDiagram
    direction TB
    class Blip2Qformer {
        +forward()
        +generate()
        +forward_image()
        +forward_text()
        +compute_itm()
        +extract_features()
    }
    
    class Blip2ITM {
        +forward()
        -match_head options: "itm" or "itc"
    }
    
    Blip2Qformer <|-- Blip2ITM
    
    note for Blip2ITM "Specialized for image-text\nmatching tasks"
```

Sources: [lavis/models/blip2_models/blip2_image_text_matching.py:14-116]()

#### Key Features:

- Built on top of BLIP2-QFormer
- Supports two matching heads:
  - `itm`: Image-Text Matching based on Q-Former outputs
  - `itc`: Image-Text Contrastive based on similarity scores

## Technical Implementation Details

### Data Flow in BLIP2 Models

The following diagram illustrates how data flows through BLIP2 models during inference:

```mermaid
sequenceDiagram
    participant Image
    participant Vision_Encoder
    participant Q_Former
    participant Language_Model
    participant Output

    Image->>Vision_Encoder: Input image
    Vision_Encoder->>Vision_Encoder: Extract features
    Vision_Encoder->>Q_Former: Image embeddings
    
    Q_Former->>Q_Former: Query tokens interact with image embeddings
    Q_Former->>Language_Model: Projected query outputs
    
    alt With text input (e.g., for VQA)
        Language_Model->>Language_Model: Process text input + visual context
    else Without text input (e.g., for captioning)
        Language_Model->>Language_Model: Generate based on visual context
    end
    
    Language_Model->>Output: Generated text
```

Sources: [lavis/models/blip2_models/blip2_opt.py:164-249](), [lavis/models/blip2_models/blip2_t5.py:159-245]()

### The Q-Former Component

The Q-Former is a key innovation in BLIP2, serving as a bridge between the vision encoder and language model:

```mermaid
flowchart LR
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:2px

    subgraph "Q-Former Details"
        A["Learnable Query Tokens\n(32 by default)"] --> B["BertLMHeadModel\nwith Cross-Attention"]
        C["Image Embeddings"] --> B
        B --> D["Query Outputs"]
        D --> E["Projection Layer"]
        E --> F["Language Model Input"]
    end

    class A,B,C,D,E,F primary
```

Sources: [lavis/models/blip2_models/blip2.py:47-61]()

Key aspects of the Q-Former:
- Uses a modified BERT architecture with added cross-attention layers
- Employs learnable query tokens (32 by default) that interact with image features
- Cross-attention layers allow queries to attend to image features
- Self-attention layers allow queries to share information
- The Q-Former output is projected to match the language model's dimension

## Usage Examples

### Loading and Using BLIP2 Models

BLIP2 models can be loaded using the `load_model` function from LAVIS:

```python
from lavis.models import load_model_and_preprocess

# Load BLIP2-OPT
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip2_opt", "pretrain_opt2.7b", device="cuda"
)

# Load BLIP2-T5
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip2_t5", "pretrain_flant5xl", device="cuda"
)
```

Sources: [lavis/models/blip2_models/blip2_opt.py:22-36](), [lavis/models/blip2_models/blip2_t5.py:19-36]()

### Image Captioning with BLIP2

```python
from PIL import Image
import torch
from lavis.models import load_model_and_preprocess

# Load caption model
model, vis_processors, _ = load_model_and_preprocess(
    "blip2_opt", "caption_coco_opt2.7b", device="cuda"
)

# Preprocess the image
image = Image.open("example.jpg").convert("RGB")
image = vis_processors["eval"](image).unsqueeze(0).to("cuda")

# Generate caption
caption = model.generate({"image": image})
print(caption)
```

Sources: [lavis/models/blip2_models/blip2_opt.py:164-279](), [examples/blip2_instructed_generation.ipynb]()

### Visual Question Answering

```python
from PIL import Image
import torch
from lavis.models import load_model_and_preprocess

# Load VQA model
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip2_t5", "pretrain_flant5xl", device="cuda"
)

# Preprocess the image and text
image = Image.open("example.jpg").convert("RGB")
image = vis_processors["eval"](image).unsqueeze(0).to("cuda")
question = "What is shown in the image?"

# Get answer
answer = model.predict_answers(
    {"image": image, "text_input": question}, num_beams=5
)
print(answer)
```

Sources: [lavis/models/blip2_models/blip2_t5.py:247-312](), [lavis/models/blip2_models/blip2_opt.py:282-353]()

## Configuration Options

BLIP2 models have several configuration options that can be set through YAML files or passed to the model constructor:

| Option | Description | Default |
|--------|-------------|---------|
| `vit_model` | Vision encoder model | `"eva_clip_g"` |
| `img_size` | Input image size | 224 |
| `drop_path_rate` | Drop path rate for vision encoder | 0 |
| `use_grad_checkpoint` | Whether to use gradient checkpointing | `False` |
| `vit_precision` | Precision for vision encoder | `"fp16"` |
| `freeze_vit` | Whether to freeze vision encoder | `True` |
| `num_query_token` | Number of query tokens | 32 |
| `opt_model` | OPT model version (for BLIP2-OPT) | `"facebook/opt-2.7b"` |
| `t5_model` | T5 model version (for BLIP2-T5) | `"google/flan-t5-xl"` |
| `prompt` | Text prompt for generation | `""` |
| `max_txt_len` | Maximum text length | 32 |

Sources: [lavis/models/blip2_models/blip2_opt.py:42-422](), [lavis/models/blip2_models/blip2_t5.py:40-383](), [lavis/configs/models/blip2/blip2_pretrain.yaml]()

## Model Initialization Flow

The following diagram shows how BLIP2 models are initialized:

```mermaid
flowchart TD
    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:2px

    A["load_model('blip2_opt', '...')"] --> B["from_config(cfg)"]
    B --> C["Initialize Blip2OPT"]
    C --> D["Init tokenizer"]
    C --> E["Init vision encoder"]
    C --> F["Init Q-Former"]
    C --> G["Init OPT model"]
    C --> H["Init projection layer"]
    C --> I["Load checkpoint"]
    
    J["load_model('blip2_t5', '...')"] --> K["from_config(cfg)"]
    K --> L["Initialize Blip2T5"]
    L --> M["Init tokenizer"]
    L --> N["Init vision encoder"]
    L --> O["Init Q-Former"]
    L --> P["Init T5 model"]
    L --> Q["Init projection layer"]
    L --> R["Load checkpoint"]

    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R primary
```

Sources: [lavis/models/blip2_models/blip2_opt.py:394-425](), [lavis/models/blip2_models/blip2_t5.py:352-383]()

## Summary

BLIP2 is a powerful vision-language model architecture that connects frozen vision encoders with large language models through a trainable Q-Former component. LAVIS offers several BLIP2 variants with different language model backends (OPT and T5) and specialized versions for tasks like feature extraction and image-text matching.

The modular architecture of BLIP2 allows it to leverage state-of-the-art vision and language models while keeping most parameters frozen, making it efficient to train and adapt to various vision-language tasks such as image captioning, visual question answering, and retrieval.

---

# Page: ALBEF Models

# ALBEF Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/models/albef_models/__init__.py](lavis/models/albef_models/__init__.py)
- [lavis/models/albef_models/albef_classification.py](lavis/models/albef_models/albef_classification.py)
- [lavis/models/albef_models/albef_feature_extractor.py](lavis/models/albef_models/albef_feature_extractor.py)
- [lavis/models/albef_models/albef_nlvr.py](lavis/models/albef_models/albef_nlvr.py)
- [lavis/models/albef_models/albef_outputs.py](lavis/models/albef_models/albef_outputs.py)
- [lavis/models/albef_models/albef_pretrain.py](lavis/models/albef_models/albef_pretrain.py)
- [lavis/models/albef_models/albef_retrieval.py](lavis/models/albef_models/albef_retrieval.py)
- [lavis/models/albef_models/albef_vqa.py](lavis/models/albef_models/albef_vqa.py)
- [lavis/models/blip_models/blip_caption.py](lavis/models/blip_models/blip_caption.py)
- [lavis/models/blip_models/blip_classification.py](lavis/models/blip_models/blip_classification.py)
- [lavis/models/blip_models/blip_feature_extractor.py](lavis/models/blip_models/blip_feature_extractor.py)
- [lavis/models/blip_models/blip_outputs.py](lavis/models/blip_models/blip_outputs.py)
- [lavis/models/blip_models/blip_pretrain.py](lavis/models/blip_models/blip_pretrain.py)
- [lavis/models/blip_models/blip_retrieval.py](lavis/models/blip_models/blip_retrieval.py)
- [lavis/models/blip_models/blip_vqa.py](lavis/models/blip_models/blip_vqa.py)
- [lavis/models/clip_models/clip_outputs.py](lavis/models/clip_models/clip_outputs.py)
- [lavis/models/clip_models/model.py](lavis/models/clip_models/model.py)
- [lavis/models/med.py](lavis/models/med.py)

</details>



This page documents the ALBEF (ALign BEFore Fuse) models in the LAVIS framework. ALBEF is a vision-language model that efficiently aligns visual and textual features before fusing them, achieving strong performance on various vision-language tasks. For information about other model families like BLIP, see [BLIP Models](#4.1) or [BLIP2 Models](#4.2).

## Architecture Overview

ALBEF consists of three main components: a visual encoder, a text encoder, and a multimodal encoder that fuses the aligned visual and textual features. The key innovation of ALBEF is the alignment of the visual and textual representations in a shared feature space before fusion, which allows for more efficient learning of cross-modal interactions.

```mermaid
flowchart TB
    classDef encoder fill:#f8f8f8,stroke:#333,stroke-width:1px

    subgraph "ALBEF Architecture"
        Image["Image Input"] --> VisualEncoder["Visual Encoder (ViT)"]
        Text["Text Input"] --> TextEncoder["Text Encoder (BERT)"]
        
        VisualEncoder --> ImageFeatures["Image Features"]
        TextEncoder --> TextFeatures["Text Features"]
        
        ImageFeatures --> Alignment["Alignment via Contrastive Learning"]
        TextFeatures --> Alignment
        
        ImageFeatures --> Fusion["Multimodal Fusion (Cross Attention)"]
        TextFeatures --> Fusion
        
        Fusion --> TaskSpecific["Task-Specific Heads"]
        TaskSpecific --> Output["Output"]
    end
    
    class VisualEncoder,TextEncoder,Fusion encoder
```

Sources: [lavis/models/albef_models/__init__.py:24-72](], [lavis/models/albef_models/albef_pretrain.py:41-95](), [lavis/models/med.py:718-868]()

## Core Components

### Visual Encoder

The visual encoder in ALBEF is a Vision Transformer (ViT), which processes the input image into patch-wise embeddings. The first token (`[CLS]`) embedding is often used as the global image representation for downstream tasks.

```mermaid
flowchart LR
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    Image["Image Input"] --> Patches["Image Patches"]
    Patches --> ViT["Vision Transformer\n(from_config)"]
    ViT --> ImageEmbeds["Image Embeddings"]
    ImageEmbeds --> Projection["Vision Projection\n(vision_proj)"]
    Projection --> ImageFeatures["Normalized\nImage Features"]

    class ViT,Projection component
```

Sources: [lavis/models/albef_models/albef_pretrain.py:141-163](], [lavis/models/vit.py]()

### Text Encoder

The text encoder is a BERT-based transformer that processes tokenized text input. Similar to the visual encoder, the `[CLS]` token embedding represents the global textual features.

```mermaid
flowchart LR
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    Text["Text Input"] --> Tokenizer["BERT Tokenizer"]
    Tokenizer --> TokenIDs["Token IDs"]
    TokenIDs --> BERTEncoder["BERT Encoder\n(XBertEncoder)"]
    BERTEncoder --> TextEmbeds["Text Embeddings"]
    TextEmbeds --> Projection["Text Projection\n(text_proj)"]
    Projection --> TextFeatures["Normalized\nText Features"]

    class BERTEncoder,Projection component
```

Sources: [lavis/models/albef_models/albef_pretrain.py:146-163](], [lavis/models/med.py:50-163]()

### Multimodal Fusion

After alignment, ALBEF uses cross-attention layers to fuse the visual and textual features. This is implemented using BERT layers with cross-attention mechanisms.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    ImageEmbeds["Image Embeddings"] --> CrossAttention["Cross-Attention\n(BertLayer)"]
    TextEmbeds["Text Embeddings"] --> CrossAttention
    CrossAttention --> FusedFeatures["Multimodal Features"]
    FusedFeatures --> TaskHead["Task-Specific Head"]
    TaskHead --> Output["Output"]

    class CrossAttention,TaskHead component
```

Sources: [lavis/models/med.py:391-502](], [lavis/models/med.py:505-630]()

## Momentum Distillation

ALBEF employs momentum distillation, a technique where a momentum copy of the model is used to provide soft targets during training. This helps in improving the model's learning efficiency and generalization.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    subgraph "Main Model"
        VisualEncoder["Visual Encoder"]
        TextEncoder["Text Encoder"]
        VisionProj["Vision Projection"]
        TextProj["Text Projection"]
    end

    subgraph "Momentum Model"
        VisualEncoderM["Visual Encoder M"]
        TextEncoderM["Text Encoder M"]
        VisionProjM["Vision Projection M"]
        TextProjM["Text Projection M"]
    end

    MomentumUpdate["Momentum Update\n_momentum_update()"]
    
    VisualEncoder --> MomentumUpdate
    TextEncoder --> MomentumUpdate
    VisionProj --> MomentumUpdate
    TextProj --> MomentumUpdate
    
    MomentumUpdate --> VisualEncoderM
    MomentumUpdate --> TextEncoderM
    MomentumUpdate --> VisionProjM
    MomentumUpdate --> TextProjM
    
    Image["Image"] --> VisualEncoder
    Image --> |"no grad"|VisualEncoderM
    
    Text["Text"] --> TextEncoder
    Text --> |"no grad"|TextEncoderM
    
    VisualEncoder --> VisionProj
    TextEncoder --> TextProj
    VisualEncoderM --> VisionProjM
    TextEncoderM --> TextProjM
    
    VisionProj --> ContrastiveLoss["Contrastive Loss"]
    TextProj --> ContrastiveLoss
    VisionProjM --> |"soft targets"|ContrastiveLoss
    TextProjM --> |"soft targets"|ContrastiveLoss

    class VisualEncoder,TextEncoder,VisionProj,TextProj,VisualEncoderM,TextEncoderM,VisionProjM,TextProjM component
```

Sources: [lavis/models/base_model.py](], [lavis/models/albef_models/__init__.py:25-72](), [lavis/models/albef_models/albef_pretrain.py:166-198]()

## Queue-based Contrastive Learning

ALBEF uses a queue-based approach for contrastive learning, where features from previous batches are stored in a queue and used as negative samples. This allows for a large number of negatives without increasing the batch size.

```mermaid
flowchart LR
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    CurrentBatch["Current Batch Features"] --> SimMatrix["Similarity Matrix\nComputation"]
    Queue["Feature Queue\n(image_queue, text_queue)"] --> SimMatrix
    
    SimMatrix --> ContrastiveLoss["Contrastive Loss\n(loss_i2t, loss_t2i)"]
    
    CurrentBatch --> Enqueue["_dequeue_and_enqueue()"]
    Enqueue --> Queue
    
    class SimMatrix,Enqueue component
```

Sources: [lavis/models/albef_models/albef_pretrain.py:85-102](], [lavis/models/albef_models/albef_pretrain.py:200-246]()

## ALBEF Model Variants

ALBEF provides specialized models for various vision-language tasks. Each variant adapts the core ALBEF architecture for a specific task.

```mermaid
flowchart TB
    classDef variant fill:#f8f8f8,stroke:#333,stroke-width:1px

    AlbefBase["AlbefBase"] --> AlbefPretrain["AlbefPretrain"]
    AlbefBase --> AlbefVQA["AlbefVQA"]
    AlbefBase --> AlbefRetrieval["AlbefRetrieval"]
    AlbefBase --> AlbefClassification["AlbefClassification"]
    AlbefBase --> AlbefNLVR["AlbefNLVR"]
    AlbefBase --> AlbefFeatureExtractor["AlbefFeatureExtractor"]

    class AlbefPretrain,AlbefVQA,AlbefRetrieval,AlbefClassification,AlbefNLVR,AlbefFeatureExtractor variant
```

Sources: [lavis/models/albef_models/__init__.py:24-72](], [lavis/models/albef_models/albef_pretrain.py:28-41](], [lavis/models/albef_models/albef_vqa.py:24-37](], [lavis/models/albef_models/albef_retrieval.py:25-39](], [lavis/models/albef_models/albef_classification.py:25-30](], [lavis/models/albef_models/albef_nlvr.py:22-27](], [lavis/models/albef_models/albef_feature_extractor.py:22-27]()

### AlbefPretrain

AlbefPretrain is used for pretraining ALBEF models on image-text pairs. It implements three main pretraining objectives:

1. Image-Text Contrastive Learning (ITC)
2. Image-Text Matching (ITM)
3. Masked Language Modeling (MLM)

```mermaid
flowchart TB
    classDef objective fill:#f8f8f8,stroke:#333,stroke-width:1px

    Inputs["Image-Text Pairs"] --> AlbefPretrain["AlbefPretrain"]
    
    AlbefPretrain --> ITC["Image-Text Contrastive\n(loss_itc)"]
    AlbefPretrain --> ITM["Image-Text Matching\n(loss_itm)"]
    AlbefPretrain --> MLM["Masked Language Modeling\n(loss_mlm)"]
    
    ITC --> TotalLoss["Total Loss\n(loss_itc + loss_itm + loss_mlm)"]
    ITM --> TotalLoss
    MLM --> TotalLoss

    class ITC,ITM,MLM objective
```

Sources: [lavis/models/albef_models/albef_pretrain.py:28-417]()

### AlbefVQA

AlbefVQA is specialized for Visual Question Answering tasks. It takes an image and a question as input and outputs an answer.

```mermaid
flowchart LR
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    Image["Image"] --> VisualEncoder["Visual Encoder"]
    Question["Question"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder --> Fusion["Multimodal Fusion"]
    TextEncoder --> Fusion
    
    Fusion --> Decoder["Text Decoder"]
    Decoder --> Answer["Answer"]

    class VisualEncoder,TextEncoder,Fusion,Decoder component
```

Sources: [lavis/models/albef_models/albef_vqa.py:24-247]()

### AlbefRetrieval

AlbefRetrieval is designed for image-text retrieval tasks, where the goal is to retrieve the most relevant image given a text query or vice versa.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    ImageInput["Image Input"] --> VisualEncoder["Visual Encoder"]
    TextInput["Text Input"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder --> ImageFeatures["Image Features"]
    TextEncoder --> TextFeatures["Text Features"]
    
    ImageFeatures --> ITC["Image-Text Contrastive\n(SimMatrix)"]
    TextFeatures --> ITC
    
    ImageFeatures --> ITM["Image-Text Matching"]
    TextFeatures --> ITM
    
    ITC --> Score["Retrieval Score"]
    ITM --> Score

    class VisualEncoder,TextEncoder,ITC,ITM component
```

Sources: [lavis/models/albef_models/albef_retrieval.py:25-397]()

### AlbefClassification

AlbefClassification is used for classifying image-text pairs into predefined categories. It's suitable for tasks like visual entailment.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    Image["Image"] --> VisualEncoder["Visual Encoder"]
    Text["Text"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder --> Fusion["Multimodal Fusion"]
    TextEncoder --> Fusion
    
    Fusion --> ClassHead["Classification Head\n(cls_head)"]
    ClassHead --> Prediction["Classification Prediction"]

    class VisualEncoder,TextEncoder,Fusion,ClassHead component
```

Sources: [lavis/models/albef_models/albef_classification.py:25-183]()

### AlbefNLVR

AlbefNLVR is specialized for Natural Language Visual Reasoning tasks, where the model determines if a statement correctly describes an image or pair of images.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    Image0["Image 0"] --> VisualEncoder0["Visual Encoder"]
    Image1["Image 1"] --> VisualEncoder1["Visual Encoder"]
    Text["Text Statement"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder0 --> Fusion["Multimodal Fusion"]
    VisualEncoder1 --> Fusion
    TextEncoder --> Fusion
    
    Fusion --> ClassHead["Classification Head\n(cls_head)"]
    ClassHead --> TrueFalse["True/False Prediction"]

    class VisualEncoder0,VisualEncoder1,TextEncoder,Fusion,ClassHead component
```

Sources: [lavis/models/albef_models/albef_nlvr.py:22-261]()

### AlbefFeatureExtractor

AlbefFeatureExtractor provides utilities to extract features from images and text using a pretrained ALBEF model. It's useful for downstream tasks that require frozen features.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    Image["Image"] --> VisualEncoder["Visual Encoder"]
    Text["Text"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder --> ImageEmbeds["Image Embeddings"]
    TextEncoder --> TextEmbeds["Text Embeddings"]
    
    ImageEmbeds --> ImageProj["Image Projection"]
    TextEmbeds --> TextProj["Text Projection"]
    
    ImageProj --> ImageFeatures["Image Features"]
    TextProj --> TextFeatures["Text Features"]
    
    ImageEmbeds --> Fusion["Multimodal Fusion\n(Optional)"]
    TextEmbeds --> Fusion
    Fusion --> MultimodalEmbeds["Multimodal Embeddings"]

    class VisualEncoder,TextEncoder,ImageProj,TextProj,Fusion component
```

Sources: [lavis/models/albef_models/albef_feature_extractor.py:22-205]()

## Internal Structure of ALBEF Modules

The following table provides an overview of the key components and their roles in ALBEF models:

| Component | Class | Role |
|-----------|-------|------|
| Visual Encoder | `VisionTransformerEncoder` | Extracts features from images using a Vision Transformer |
| Text Encoder | `XBertEncoder` / `BertModel` | Processes text input using a BERT-like architecture |
| Text Decoder | `BertLMHeadModel` | Generates text or answers for tasks like VQA |
| Vision Projection | `nn.Linear` | Projects visual features to shared embedding space |
| Text Projection | `nn.Linear` | Projects textual features to shared embedding space |
| ITM Head | `nn.Linear` | Binary classifier for image-text matching |
| Classification Head | `nn.Sequential` | Multi-class classifier for classification tasks |
| Fusion Mechanism | `BertLayer` | Cross-attention layers for multimodal fusion |
| Momentum Models | Various | Momentum-updated copies of main models for distillation |
| Feature Queue | Tensors | Queues for storing features for contrastive learning |

Sources: [lavis/models/albef_models/albef_pretrain.py:41-95](], [lavis/models/med.py:391-502](), [lavis/models/albef_models/albef_vqa.py:42-79]()

## Cross-Attention Mechanism

A key component of ALBEF is its cross-attention mechanism, which allows visual features to attend to textual features and vice versa. This is implemented using `BertLayer` with custom configurations for cross-attention.

```mermaid
flowchart TB
    classDef component fill:#f8f8f8,stroke:#333,stroke-width:1px

    subgraph "BertLayer with Cross-Attention"
        SelfAttention["Self-Attention\n(BertAttention)"]
        CrossAttention["Cross-Attention\n(BertAttention)"]
        FeedForward["Feed-Forward\n(BertIntermediate + BertOutput)"]
        
        HiddenStates["Input Hidden States"] --> SelfAttention
        SelfAttention --> SelfAttOutput["Self-Attention Output"]
        
        SelfAttOutput --> CrossAttention
        EncoderHiddenStates["Encoder Hidden States\n(from other modality)"] --> CrossAttention
        CrossAttention --> CrossAttOutput["Cross-Attention Output"]
        
        CrossAttOutput --> FeedForward
        FeedForward --> Output["Layer Output"]
    end

    class SelfAttention,CrossAttention,FeedForward component
```

Sources: [lavis/models/med.py:391-502](], [lavis/models/med.py:126-286]()

## Usage Examples

### Loading and Using ALBEF Models

ALBEF models can be loaded using the `load_model` function from LAVIS:

```python
from lavis.models import load_model

# Load ALBEF VQA model
model = load_model("albef_vqa", "vqav2")

# Load ALBEF Retrieval model
retrieval_model = load_model("albef_retrieval", "coco")

# Load ALBEF Feature Extractor
feature_extractor = load_model("albef_feature_extractor", "base")
```

### Example: Visual Question Answering with ALBEF

```python
from PIL import Image
from lavis.models import load_model_and_preprocess

# Load model and preprocessors
model, vis_processors, txt_processors = load_model_and_preprocess("albef_vqa", "vqav2")

# Prepare inputs
image = vis_processors["eval"](Image.open("image.jpg")).unsqueeze(0)
question = txt_processors["eval"]("What is shown in the image?")

# Pass inputs to the model
samples = {"image": image, "text_input": [question]}
answer_list = ["person", "mountain", "building", "car", "sky"]
answers = model.predict_answers(samples, answer_list=answer_list)
```

Sources: [lavis/models/albef_models/albef_vqa.py:228-268]()

### Example: Image-Text Retrieval with ALBEF

```python
from PIL import Image
from lavis.models import load_model_and_preprocess

# Load model and preprocessors
model, vis_processors, txt_processors = load_model_and_preprocess("albef_retrieval", "coco")

# Prepare inputs
image = vis_processors["eval"](Image.open("image.jpg")).unsqueeze(0)
text = txt_processors["eval"](["a photo of a cat", "a photo of a dog"])

# Compute similarity matrix
samples = {"image": image, "text_input": text}
scores_i2t, scores_t2i = model.compute_sim_matrix(samples)
```

Sources: [lavis/models/albef_models/albef_retrieval.py:338-345]()

### Example: Feature Extraction with ALBEF

```python
from PIL import Image
from lavis.models import load_model_and_preprocess

# Load model and preprocessors
model, vis_processors, txt_processors = load_model_and_preprocess("albef_feature_extractor", is_eval=True)

# Prepare inputs
image = vis_processors["eval"](Image.open("image.jpg")).unsqueeze(0)
text = txt_processors["eval"]("a photo of a cat")

# Extract features
samples = {"image": image, "text_input": [text]}
features = model.extract_features(samples, mode="multimodal")
```

Sources: [lavis/models/albef_models/albef_feature_extractor.py:48-172]()

## ALBEF in Relation to LAVIS Framework

ALBEF is integrated into the LAVIS framework using a consistent API that allows for easy use and comparison with other models like BLIP and CLIP.

```mermaid
flowchart TB
    classDef module fill:#f8f8f8,stroke:#333,stroke-width:1px

    LAVIS["LAVIS Framework"] --> Models["Models Registry"]
    Models --> ALBEF["ALBEF Models"]
    Models --> BLIP["BLIP Models"]
    Models --> CLIP["CLIP Models"]
    Models --> OtherModels["Other Models"]
    
    ALBEF --> AlbefPretrain["albef_pretrain"]
    ALBEF --> AlbefVQA["albef_vqa"]
    ALBEF --> AlbefRetrieval["albef_retrieval"]
    ALBEF --> AlbefClassification["albef_classification"]
    ALBEF --> AlbefNLVR["albef_nlvr"]
    ALBEF --> AlbefFeatureExtractor["albef_feature_extractor"]
    
    LAVIS --> TaskRegistry["Tasks Registry"]
    TaskRegistry --> VQA["VQA Task"]
    TaskRegistry --> Retrieval["Retrieval Task"]
    TaskRegistry --> Classification["Classification Task"]
    
    LAVIS --> Processors["Processors"]
    Processors --> ImageProcessors["Image Processors"]
    Processors --> TextProcessors["Text Processors"]

    class Models,ALBEF,BLIP,CLIP,TaskRegistry,Processors module
```

Sources: [lavis/models/albef_models/__init__.py:24-72](], [lavis/common/registry.py]()

---

# Page: BLIP-Diffusion

# BLIP-Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/models/blip_diffusion_models/blip_diffusion.py](lavis/models/blip_diffusion_models/blip_diffusion.py)
- [lavis/models/blip_diffusion_models/ptp_utils.py](lavis/models/blip_diffusion_models/ptp_utils.py)
- [projects/blip-diffusion/README.md](projects/blip-diffusion/README.md)
- [projects/blip-diffusion/notebooks/editing_real_finetuned.ipynb](projects/blip-diffusion/notebooks/editing_real_finetuned.ipynb)
- [projects/blip-diffusion/notebooks/editing_real_zeroshot.ipynb](projects/blip-diffusion/notebooks/editing_real_zeroshot.ipynb)
- [projects/blip-diffusion/notebooks/editing_synthetic_zeroshot.ipynb](projects/blip-diffusion/notebooks/editing_synthetic_zeroshot.ipynb)
- [projects/blip-diffusion/notebooks/editing_tryon_zeroshot.ipynb](projects/blip-diffusion/notebooks/editing_tryon_zeroshot.ipynb)
- [projects/blip-diffusion/teaser-website.png](projects/blip-diffusion/teaser-website.png)

</details>



## Overview

BLIP-Diffusion is a text-to-image diffusion model with built-in support for multimodal subject-and-text condition. It extends traditional text-to-image models by incorporating subject representation for more controlled generation. This page describes the architecture, implementation, and capabilities of BLIP-Diffusion within the LAVIS framework.

BLIP-Diffusion enables several key capabilities:
- Zero-shot subject-driven generation
- Efficient fine-tuning for customized subjects (with up to 20x speedup over other methods)
- Subject-driven editing of both real and synthetic images
- Structure-controlled generation and stylization when combined with ControlNet
- Virtual try-on applications

Sources: [projects/blip-diffusion/README.md:1-25]()

## Architecture

BLIP-Diffusion combines the BLIP-2 architecture with a diffusion model to enable subject-conditioned image generation. The model incorporates subject-specific visual information from reference images into the text-to-image generation process.

```mermaid
flowchart TD
    classDef noStyle fill:#FFFFFF, stroke:#000000
    classDef moduleStyle fill:#FFFFFF, stroke:#000000

    subgraph BLIP2["BLIP-2 Components"]
        direction TB
        VisualEncoder["Visual Encoder"]
        Qformer["QFormer"]
    end

    subgraph ProjectionLayer["Projection Layer"]
        ProjMLP["MLP Projection"]
    end

    subgraph StableDiffusion["Stable Diffusion Components"]
        TextEncoder["Text Encoder (CLIP)"]
        UNet["UNet"]
        VAE["VAE"]
        Scheduler["Noise Scheduler"]
    end

    ControlNet["ControlNet (optional)"]

    InputImage["Input Image\n(Subject Reference)"] --> VisualEncoder
    VisualEncoder --> Qformer
    Qformer --> ProjMLP
    
    TextPrompt["Text Prompt"] --> TextEncoder
    ProjMLP -->|"Subject Embeddings"| TextEncoder
    TextEncoder -->|"Conditioned Text Embeddings"| UNet
    CondImage["Conditional Image\n(for controlled generation)"] -.->|"Optional"| ControlNet
    ControlNet -.->|"Structure Control"| UNet
    
    Noise["Noise"] --> UNet
    UNet -->|"Denoised Latents"| VAE
    VAE -->|"Decode"| OutputImage["Generated Image"]
    
    Scheduler -->|"Denoising Schedule"| UNet
```

The architecture includes:

1. **BLIP-2 Components**:
   - Visual Encoder: Extracts visual features from subject reference images
   - QFormer: Transforms visual features into contextualized tokens

2. **Projection Layer**: Aligns the BLIP-2 embeddings with the text embedding space

3. **Stable Diffusion Components**:
   - Text Encoder (CLIP): Processes text with optional subject embedding injection
   - UNet: Performs the denoising diffusion process
   - VAE: Encodes and decodes between pixel and latent spaces
   - Noise Scheduler: Controls the denoising process

4. **ControlNet** (optional): Provides structure guidance for controlled generation

Sources: 
- [lavis/models/blip_diffusion_models/blip_diffusion.py:59-100]()
- [lavis/models/blip_diffusion_models/blip_diffusion.py:138-146]()

## Implementation Details

BLIP-Diffusion is implemented as a class inheriting from the `BaseModel` in LAVIS. The code structure follows a modular design with clear separation of components:

```mermaid
classDiagram
    direction TB
    
    class BaseModel {
        +__init__()
        +forward()
    }
    
    class BlipDiffusion {
        -blip: Blip2Qformer
        -proj_layer: ProjLayer
        -text_encoder: CtxCLIPTextModel
        -vae: AutoencoderKL
        -unet: UNet2DConditionModel
        -noise_scheduler: DDPMScheduler
        -controlnet: ControlNetModel (optional)
        -ctx_embeddings_cache: Parameter
        
        +forward(samples)
        +forward_ctx_embeddings()
        +generate()
        +edit()
        +generate_then_edit()
    }
    
    class ProjLayer {
        -dense1: Linear
        -act_fn: QuickGELU
        -dense2: Linear
        -dropout: Dropout
        -LayerNorm: LayerNorm
        +forward(x)
    }
    
    BaseModel <|-- BlipDiffusion
    BlipDiffusion *-- ProjLayer
```

Key components and their roles:

| Component | Description |
|-----------|-------------|
| `blip` | BLIP-2 Qformer model for extracting visual features from subject images |
| `proj_layer` | Projects BLIP-2 embeddings to text embedding space |
| `text_encoder` | Extended CLIP text encoder that accepts context embeddings |
| `vae` | Variational autoencoder for latent space conversion |
| `unet` | U-Net model that performs diffusion denoising |
| `noise_scheduler` | Manages the noise schedule for the diffusion process |
| `controlnet` | Optional component for structure-controlled generation |
| `ctx_embeddings_cache` | Cache for pre-computed subject embeddings |

The implementation also includes several specialized schedulers for different purposes:
- `DDPMScheduler`: Default scheduler for training
- `DDIMScheduler`: Used for inversion and editing of real images
- `PNDMScheduler`: Used for generation

Sources:
- [lavis/models/blip_diffusion_models/blip_diffusion.py:39-57]()
- [lavis/models/blip_diffusion_models/blip_diffusion.py:59-172]()
- [lavis/models/blip_diffusion_models/blip_diffusion.py:174-192]()

## Key Functionality

### Subject-Driven Generation

BLIP-Diffusion can generate images of specified subjects in different contexts. This process involves:

1. Extracting subject embeddings from a reference image using BLIP-2
2. Integrating these embeddings with a text prompt
3. Generating images using the diffusion model

```mermaid
sequenceDiagram
    participant U as User
    participant M as BlipDiffusion Model
    participant B as BLIP-2 Components
    participant D as Diffusion Components
    
    U->>M: Reference Image
    U->>M: Subject Category ("dog")
    U->>M: Target Category ("dog")
    U->>M: Text Prompt ("swimming underwater")
    M->>B: Extract Subject Features
    B->>M: Subject Embeddings
    M->>D: Combine Text + Subject
    D->>M: Generate Image
    M->>U: Subject in New Context
```

The model supports both zero-shot generation and generation with fine-tuned checkpoints for improved quality.

Sources:
- [projects/blip-diffusion/README.md:17-20]()
- [lavis/models/blip_diffusion_models/blip_diffusion.py:473-558]()

### Subject-Driven Editing

BLIP-Diffusion can edit both synthetic and real images by inserting or replacing subjects:

1. **Synthetic Image Editing**: Generate an image, then edit it with specified subject visuals
2. **Real Image Editing**: Uses DDIM inversion to obtain latents from a real image, then edits it

For real images, the process follows these steps:

```mermaid
flowchart TD
    classDef noStyle fill:#FFFFFF, stroke:#000000
    
    RealImage["Real Image"] --> DDIMInversion["DDIM Inversion"]
    DDIMInversion --> LatentRepresentation["Latent Representation"]
    
    RefImage["Reference Subject Image"] --> SubjectExtraction["Extract Subject Embeddings"]
    SubjectExtraction --> SubjectEmbeddings["Subject Embeddings"]
    
    TextPrompt["Text Prompt"] --> TextEncoding["Text Encoding"]
    SubjectEmbeddings --> TextEncoding
    TextEncoding --> ConditionedEmbeddings["Conditioned Embeddings"]
    
    LatentRepresentation --> DenoisingProcess["Denoising Process"]
    ConditionedEmbeddings --> DenoisingProcess
    DenoisingProcess --> EditedLatents["Edited Latents"]
    
    EditedLatents --> Decoding["VAE Decoding"]
    Decoding --> EditedImage["Edited Image"]
```

The editing process can be controlled with parameters like `lb_threshold` to adjust the area of edited regions.

Sources:
- [projects/blip-diffusion/README.md:24-29]()
- [projects/blip-diffusion/notebooks/editing_real_zeroshot.ipynb:107-116]()
- [lavis/models/blip_diffusion_models/blip_diffusion.py:376-417]()

### Structure-Controlled Generation / Stylization

When combined with ControlNet, BLIP-Diffusion supports structure-controlled generation and stylization:

1. A structural condition image (e.g., canny edge, depth map) guides the shape
2. A subject reference image provides the visual style
3. The text prompt describes the scene

This enables transferring the style of one subject to the structure of another.

Sources:
- [projects/blip-diffusion/README.md:22]()
- [projects/blip-diffusion/README.md:72-113]()

### Virtual Try-On

BLIP-Diffusion naturally facilitates virtual try-on applications through its subject-driven editing capabilities:

1. A reference outfit image serves as the subject condition
2. A person image is edited to replace their current outfit with the reference outfit
3. The structure of the person is preserved while the style of clothing is changed

Sources:
- [projects/blip-diffusion/README.md:31-32]()
- [projects/blip-diffusion/notebooks/editing_tryon_zeroshot.ipynb:107-120]()

## Implementation of Attention Control

One of the key technical aspects of BLIP-Diffusion is its attention control mechanism, which enables fine-grained editing capabilities. This is implemented through attention processors that modify the cross-attention maps during the diffusion process.

The attention control system consists of:

| Component | Purpose |
|-----------|---------|
| `AttentionControl` | Abstract base class for attention manipulation |
| `AttentionStore` | Stores attention maps for visualization and processing |
| `AttentionControlEdit` | Extends attention control for editing tasks |
| `AttentionReplace` | Replaces attention maps for subject replacement |
| `AttentionRefine` | Refines attention maps for subtle editing |
| `LocalBlend` | Applies edits to specific regions based on attention |
| `P2PCrossAttnProcessor` | Processor that hooks into the UNet's attention layers |

These components work together to enable precise control over which parts of the image are modified during the editing process, allowing for localized subject editing.

Sources:
- [lavis/models/blip_diffusion_models/ptp_utils.py:75-118]()
- [lavis/models/blip_diffusion_models/ptp_utils.py:184-291]()
- [lavis/models/blip_diffusion_models/ptp_utils.py:530-566]()
- [lavis/models/blip_diffusion_models/blip_diffusion.py:559-602]()

## Usage

### Model Initialization

To use BLIP-Diffusion, you first load the model and preprocessors from LAVIS:

```python
from lavis.models import load_model_and_preprocess

model, vis_preprocess, txt_preprocess = load_model_and_preprocess(
    "blip_diffusion", "base", device="cuda", is_eval=True
)
```

### Subject-Driven Generation

For zero-shot subject-driven generation:

```python
generated_images = model.generate(
    samples={
        "cond_images": cond_image,        # Reference image of subject
        "cond_subject": "dog",            # Subject category label
        "tgt_subject": "dog",             # Target subject category 
        "prompt": "swimming underwater",  # Context description
    },
    guidance_scale=7.5,                   # Controls adherence to prompt
    num_inference_steps=50,               # Number of diffusion steps
    seed=42                               # Random seed for reproducibility
)
```

### Subject-Driven Editing

For editing a real image:

```python
edited_image = model.edit(
    samples={
        "src_subject": "person",             # Source subject in image
        "raw_image": real_image,             # Image to be edited
        "cond_images": reference_image,      # Reference image for new subject
        "cond_subject": "dog",               # Subject category in reference
        "tgt_subject": "dog",                # Target subject category
        "prompt": "sitting on a bench",      # Context description
    },
    guidance_scale=7.5,
    num_inference_steps=50,
    num_inversion_steps=50,                  # Steps for DDIM inversion
    lb_threshold=0.3                         # Localizes edit regions
)
```

### Integration with Diffusers Library

BLIP-Diffusion is also supported in 🧨 Diffusers library, offering another interface for using the model:

```python
from diffusers.pipelines import BlipDiffusionPipeline
import torch

blip_diffusion_pipe = BlipDiffusionPipeline.from_pretrained(
    "Salesforce/blipdiffusion", torch_dtype=torch.float16
).to("cuda")

output = blip_diffusion_pipe(
    "swimming underwater",       # Text prompt
    cond_image,                  # Reference image
    "dog",                       # Condition subject
    "dog",                       # Target subject
    guidance_scale=7.5,
    num_inference_steps=25,
    neg_prompt="negative prompt",
    height=512,
    width=512,
)
```

Sources:
- [projects/blip-diffusion/README.md:34-113]()
- [projects/blip-diffusion/notebooks/editing_real_zeroshot.ipynb:100-116]()

## Pre-Trained Models

BLIP-Diffusion offers several pre-trained model configurations:

| Configuration | Description |
|---------------|-------------|
| `base` | Basic BLIP-Diffusion model |
| `canny` | BLIP-Diffusion with ControlNet for canny edge conditioning |
| `depth` | BLIP-Diffusion with ControlNet for depth map conditioning |
| `hed` | BLIP-Diffusion with ControlNet for HED boundary conditioning |

These can be loaded by specifying the configuration name when initializing the model:

```python
model, vis_preprocess, txt_preprocess = load_model_and_preprocess(
    "blip_diffusion", "canny", device="cuda", is_eval=True
)
```

Sources:
- [lavis/models/blip_diffusion_models/blip_diffusion.py:61-66]()

## Summary

BLIP-Diffusion extends the capabilities of text-to-image diffusion models by incorporating subject-specific visual representations. By combining BLIP-2's vision-language understanding with diffusion models, it enables precise control over subject appearance in generated images. This makes it particularly useful for applications like subject-driven generation, image editing, style transfer, and virtual try-on.

The model's ability to operate in zero-shot mode while still producing high-quality results sets it apart from many existing approaches that require extensive fine-tuning. When fine-tuning is desired for specific subjects, BLIP-Diffusion offers an efficient approach that can speed up the process by up to 20x compared to other methods.

Sources:
- [projects/blip-diffusion/README.md:1-134]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/classification.py](app/classification.py)
- [app/main.py](app/main.py)
- [app/multimodal_search.py](app/multimodal_search.py)
- [lavis/models/albef_models/albef_feature_extractor.py](lavis/models/albef_models/albef_feature_extractor.py)
- [lavis/models/albef_models/albef_outputs.py](lavis/models/albef_models/albef_outputs.py)
- [lavis/models/blip_models/blip.py](lavis/models/blip_models/blip.py)
- [lavis/models/blip_models/blip_feature_extractor.py](lavis/models/blip_models/blip_feature_extractor.py)
- [lavis/models/blip_models/blip_outputs.py](lavis/models/blip_models/blip_outputs.py)
- [lavis/models/clip_models/clip_outputs.py](lavis/models/clip_models/clip_outputs.py)
- [lavis/models/clip_models/model.py](lavis/models/clip_models/model.py)

</details>



Feature extraction is a core capability in LAVIS that enables extracting meaningful representations from images and text using vision-language models. These extracted features can be used for various downstream tasks such as similarity matching, classification, retrieval, and visual search.

This page explains how to use LAVIS's feature extraction capabilities, the available models, and common use cases. For information about specific models, see [BLIP Models](#4.1), [BLIP2 Models](#4.2), or [ALBEF Models](#4.3).

## Overview of Feature Extraction

Feature extraction in LAVIS allows you to convert images and text into vector representations (embeddings) that capture their semantic content. These representations are learned during pre-training and can be used without fine-tuning for various downstream tasks.

```mermaid
flowchart TD
    subgraph "Input"
        Image["Image Input"]
        Text["Text Input"]
    end

    subgraph "Feature Extractors"
        BLIP["BLIP Feature Extractor"]
        ALBEF["ALBEF Feature Extractor"]
        CLIP["CLIP Feature Extractor"]
    end

    subgraph "Extracted Features"
        IE["Image Embeddings"]
        IEP["Image Features (Projected)"]
        TE["Text Embeddings"]
        TEP["Text Features (Projected)"]
        ME["Multimodal Embeddings"]
    end

    Image --> BLIP & ALBEF & CLIP
    Text --> BLIP & ALBEF & CLIP
    
    BLIP --> IE & IEP & TE & TEP & ME
    ALBEF --> IE & IEP & TE & TEP & ME
    CLIP --> IE & IEP & TE & TEP
```

Sources: [lavis/models/blip_models/blip_feature_extractor.py:58-187]()</a>, [lavis/models/albef_models/albef_feature_extractor.py:49-172]()</a>, [lavis/models/clip_models/model.py:603-638]()</a>

## Available Feature Extraction Models

LAVIS provides feature extractors based on three vision-language model families:

| Model | Class Name | Description | Supported Feature Types |
|-------|------------|-------------|-------------------------|
| BLIP | `BlipFeatureExtractor` | Uses BLIP architecture for feature extraction | Image, Text, Multimodal |
| ALBEF | `AlbefFeatureExtractor` | Uses ALBEF architecture for feature extraction | Image, Text, Multimodal |
| CLIP | `ClipFeatureExtractor` | Uses CLIP architecture for feature extraction | Image, Text |

These models can be loaded using LAVIS's model loading interface:

```python
from lavis.models import load_model_and_preprocess

# Load BLIP feature extractor
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip_feature_extractor", model_type="base", is_eval=True
)

# Load ALBEF feature extractor
model, vis_processors, txt_processors = load_model_and_preprocess(
    "albef_feature_extractor", model_type="base", is_eval=True
)

# Load CLIP feature extractor
model, vis_processors, txt_processors = load_model_and_preprocess(
    "clip_feature_extractor", model_type="ViT-B-32", is_eval=True
)
```

Sources: [app/classification.py:38-60]()</a>, [app/multimodal_search.py:61-69]()</a>

## Architecture of Feature Extractors

Each feature extractor follows a similar architecture pattern but with model-specific components:

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +extract_features()
    }
    class BlipBase {
        +init_tokenizer()
        +load_from_pretrained()
    }
    class AlbefBase {
        +init_tokenizer()
        +load_from_pretrained()
    }
    class CLIP {
        +encode_image()
        +encode_text()
        +extract_features()
    }
    
    class BlipFeatureExtractor {
        -visual_encoder
        -text_encoder
        -vision_proj
        -text_proj
        +extract_features()
    }
    
    class AlbefFeatureExtractor {
        -visual_encoder
        -text_encoder
        -vision_proj
        -text_proj
        +extract_features()
    }
    
    BaseModel <|-- BlipBase
    BaseModel <|-- AlbefBase
    BaseModel <|-- CLIP
    
    BlipBase <|-- BlipFeatureExtractor
    AlbefBase <|-- AlbefFeatureExtractor
    
    class BlipOutputFeatures {
        +image_embeds
        +image_embeds_proj
        +text_embeds
        +text_embeds_proj
        +multimodal_embeds
    }
    
    class AlbefOutputFeatures {
        +image_embeds
        +image_embeds_proj
        +text_embeds
        +text_embeds_proj
        +multimodal_embeds
    }
    
    class ClipOutputFeatures {
        +image_embeds
        +image_embeds_proj
        +text_embeds
        +text_embeds_proj
    }
    
    BlipFeatureExtractor -- BlipOutputFeatures : returns
    AlbefFeatureExtractor -- AlbefOutputFeatures : returns
    CLIP -- ClipOutputFeatures : returns
```

Sources: [lavis/models/blip_models/blip_feature_extractor.py:20-213]()</a>, [lavis/models/albef_models/albef_feature_extractor.py:22-205]()</a>, [lavis/models/clip_models/model.py:409-638]()</a>, [lavis/models/blip_models/blip_outputs.py:95-117]()</a>, [lavis/models/albef_models/albef_outputs.py:76-97]()</a>, [lavis/models/clip_models/clip_outputs.py:19-35]()</a>

## Feature Extraction Process

The feature extraction process follows these general steps:

1. **Load the model and preprocessors**
2. **Preprocess the input** (image or text)
3. **Extract features** by specifying the desired mode
4. **Use the extracted features** for downstream tasks

The `extract_features` method supports different modes:
- `"image"`: Extract features from image only
- `"text"`: Extract features from text only
- `"multimodal"`: Extract multimodal features from both image and text (not available in CLIP)

```mermaid
sequenceDiagram
    participant User
    participant Loader as "Model Loader"
    participant Processor as "Processors"
    participant Model as "Feature Extractor"
    participant Output as "Feature Output"
    
    User->>Loader: load_model_and_preprocess()
    Loader-->>User: model, vis_processor, txt_processor
    
    User->>Processor: vis_processor(raw_image)
    Processor-->>User: processed_image
    
    User->>Processor: txt_processor(text)
    Processor-->>User: processed_text
    
    User->>Model: extract_features(sample, mode="multimodal")
    
    Model->>Model: Process image through visual encoder
    Model->>Model: Process text through text encoder
    Model->>Model: Create projected embeddings
    Model->>Model: Generate multimodal embeddings
    
    Model-->>Output: Create output container
    Output-->>User: Features object
```

Sources: [lavis/models/blip_models/blip_feature_extractor.py:58-187]()</a>, [lavis/models/albef_models/albef_feature_extractor.py:49-172]()</a>

## Output Feature Structure

The extracted features are returned in structured containers with these components:

| Feature Type | Shape | Description |
|--------------|-------|-------------|
| `image_embeds` | `(batch_size, num_patches+1, embed_dim)` | Raw embeddings from the visual encoder |
| `image_embeds_proj` | `(batch_size, num_patches+1, feature_dim)` | Normalized projected embeddings for image |
| `text_embeds` | `(batch_size, seq_length, embed_dim)` | Raw embeddings from the text encoder |
| `text_embeds_proj` | `(batch_size, seq_length, feature_dim)` | Normalized projected embeddings for text |
| `multimodal_embeds` | `(batch_size, seq_length, embed_dim)` | Multimodal embeddings (not available in CLIP) |

The output structures provide a consistent interface across models:
- `BlipOutputFeatures` for BLIP
- `AlbefOutputFeatures` for ALBEF
- `ClipOutputFeatures` for CLIP

Sources: [lavis/models/blip_models/blip_outputs.py:95-117]()</a>, [lavis/models/albef_models/albef_outputs.py:76-97]()</a>, [lavis/models/clip_models/clip_outputs.py:19-35]()</a>

## Example Use Cases

### Zero-shot Classification

A common application of feature extraction is zero-shot classification, where similarity between image and category embeddings determines the classification:

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Input Image"]
        cats["Category Texts"]
    end
    
    subgraph "Feature Extraction"
        fe["Feature Extractor"]
        img --> |"processed image"| fe
        cats --> |"processed texts"| fe
        fe --> img_feat["Image Features"]
        fe --> txt_feat["Text Features"]
    end
    
    subgraph "Similarity Computation"
        img_feat --> sim["Similarity Matrix"]
        txt_feat --> sim
        sim --> softmax["Softmax"]
        softmax --> scores["Category Scores"]
    end
    
    scores --> |"Select highest"| result["Classification Result"]
```

Sources: [app/classification.py:85-216]()</a>

### Multimodal Search

Feature extraction is also used for multimodal search to find images matching a text query:

```mermaid
flowchart TD
    query["Text Query"] --> txt_proc["Text Processor"]
    txt_proc --> fe["Feature Extractor"]
    fe --> query_feat["Query Features"]
    
    subgraph "Image Database"
        img_db["Image Features Database"]
    end
    
    query_feat --> sim_comp["Similarity Computation"]
    img_db --> sim_comp
    sim_comp --> ranked["Ranked Images"]
    
    ranked --> itm_re["ITM Re-ranking (optional)"]
    itm_re --> results["Final Results"]
```

Sources: [app/multimodal_search.py:73-181]()</a>

## Code Examples

### Basic Feature Extraction

Here's an example of extracting features from an image and text:

```python
from PIL import Image
from lavis.models import load_model_and_preprocess

# Load the image
raw_image = Image.open("image.jpg").convert("RGB")
caption = "a photo of a cat"

# Load the model and preprocessors
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip_feature_extractor", model_type="base", is_eval=True
)

# Preprocess the inputs
image = vis_processors["eval"](raw_image).unsqueeze(0)
text_input = txt_processors["eval"](caption)

# Create the sample
sample = {"image": image, "text_input": [text_input]}

# Extract features
features = model.extract_features(sample)

# Access different types of features
image_features = features.image_embeds_proj  # Projected image features
text_features = features.text_embeds_proj    # Projected text features
multimodal_features = features.multimodal_embeds  # Multimodal features
```

### Image-Text Similarity

Here's how to compute the similarity between an image and text using extracted features:

```python
import torch.nn.functional as F

# Extract image and text features
image_features = model.extract_features(sample, mode="image").image_embeds_proj
text_features = model.extract_features(sample, mode="text").text_embeds_proj

# Compute similarity
similarity = (image_features[:, 0] @ text_features[:, 0].t()) / model.temp
```

Sources: [app/classification.py:118-133]()</a>, [app/multimodal_search.py:101-117]()</a>

## Conclusion

Feature extraction in LAVIS provides a powerful way to represent images and text in a shared embedding space. By leveraging pre-trained vision-language models like BLIP, ALBEF, and CLIP, you can extract rich features that capture semantic meaning and can be used for various multimodal tasks without requiring additional training.

The consistent API across different model families makes it easy to experiment with different architectures while maintaining the same workflow for your applications.

---

# Page: Datasets and Data Loading

# Datasets and Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/datasets/datasets/base_dataset.py](lavis/datasets/datasets/base_dataset.py)
- [lavis/datasets/datasets/coco_caption_datasets.py](lavis/datasets/datasets/coco_caption_datasets.py)
- [lavis/datasets/datasets/coco_vqa_datasets.py](lavis/datasets/datasets/coco_vqa_datasets.py)
- [lavis/datasets/datasets/image_text_pair_datasets.py](lavis/datasets/datasets/image_text_pair_datasets.py)
- [lavis/datasets/datasets/imagefolder_dataset.py](lavis/datasets/datasets/imagefolder_dataset.py)
- [lavis/datasets/datasets/multimodal_classification_datasets.py](lavis/datasets/datasets/multimodal_classification_datasets.py)
- [lavis/datasets/datasets/nlvr_datasets.py](lavis/datasets/datasets/nlvr_datasets.py)
- [lavis/datasets/datasets/retrieval_datasets.py](lavis/datasets/datasets/retrieval_datasets.py)
- [lavis/datasets/datasets/snli_ve_datasets.py](lavis/datasets/datasets/snli_ve_datasets.py)
- [lavis/datasets/datasets/vg_vqa_datasets.py](lavis/datasets/datasets/vg_vqa_datasets.py)
- [lavis/datasets/datasets/vqa_datasets.py](lavis/datasets/datasets/vqa_datasets.py)
- [lavis/tasks/captioning.py](lavis/tasks/captioning.py)

</details>



This document provides a comprehensive overview of the dataset system in LAVIS, explaining how datasets are structured, loaded, and processed for various vision-language tasks. For information about data preprocessing pipelines specifically, see [Data Processors](#5.1).

## Overview

The LAVIS dataset system provides a standardized way to access and process multimodal data (images, text, and other modalities) for training and evaluating vision-language models. The system features:

- A unified base class for all datasets
- Support for multiple data formats (JSON, CSV, JSONL)
- Standardized preprocessing through vision and text processors
- Task-specific dataset implementations for various multimodal tasks
- Seamless integration with PyTorch's DataLoader

## Dataset Architecture

The dataset architecture in LAVIS follows a class hierarchy with `BaseDataset` serving as the foundation for all dataset implementations.

```mermaid
classDiagram
    class BaseDataset {
        +vis_processor
        +text_processor
        +vis_root
        +annotation
        +__init__(vis_processor, text_processor, vis_root, ann_paths)
        +__len__()
        +collater(samples)
        +set_processors(vis_processor, text_processor)
        +_add_instance_ids()
    }
    
    class MultimodalClassificationDataset {
        +class_labels
        +_build_class_labels()
    }
    
    class VQADataset {
        +collater(samples)
    }
    
    class RetrievalDataset {
        +img_ids
        +__getitem__(index)
    }
    
    BaseDataset <|-- MultimodalClassificationDataset
    BaseDataset <|-- VQADataset
    BaseDataset <|-- RetrievalDataset
    BaseDataset <|-- ImageTextPairDataset
    
    MultimodalClassificationDataset <|-- NLVRDataset
    MultimodalClassificationDataset <|-- SNLIVisualEntialmentDataset
    
    VQADataset <|-- COCOVQADataset
    VQADataset <|-- VGVQADataset
    
    RetrievalDataset <|-- RetrievalEvalDataset
    RetrievalDataset <|-- VideoRetrievalDataset
```

Sources: [lavis/datasets/datasets/base_dataset.py](), [lavis/datasets/datasets/multimodal_classification_datasets.py](), [lavis/datasets/datasets/vqa_datasets.py](), [lavis/datasets/datasets/retrieval_datasets.py]()

## The Base Dataset

The `BaseDataset` class is the foundation of all datasets in LAVIS, implementing the PyTorch `Dataset` interface and providing common functionality:

```mermaid
flowchart TD
    A["BaseDataset.__init__()"] --> B["Load annotations from files"]
    B --> C["Setup processors"]
    C --> D["Add instance IDs"]
    
    E["BaseDataset.__getitem__(index)"] --> |"Implemented by subclasses"| F["Load image/video"]
    F --> G["Apply vis_processor"]
    G --> H["Apply text_processor"]
    H --> I["Return processed sample"]
    
    J["BaseDataset.collater(samples)"] --> K["Filter None samples"]
    K --> L["Collate by key type"]
    L --> M["Stack tensors, keep lists"]
```

The `BaseDataset` class handles:

1. **Loading annotations** from various file formats (JSON, CSV, JSONL)
2. **Processing** both visual and textual data through processors
3. **Collating** samples into batches for the DataLoader
4. **Adding instance IDs** for tracking samples

Sources: [lavis/datasets/datasets/base_dataset.py:17-75]()

## Dataset Types

LAVIS includes various task-specific dataset implementations:

### Visual Question Answering (VQA) Datasets

VQA datasets handle data where an image is paired with a question and possible answers:

```python
# Example structure of a VQA dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "question",  # Processed question text
    "answers": ["answer1", "answer2", ...],  # Possible answers
    "weights": [0.6, 0.4, ...],  # Answer weights based on human annotations
}
```

The specialized collation function merges answer lists across samples in a batch while maintaining information about the number of answers per sample.

Sources: [lavis/datasets/datasets/vqa_datasets.py:13-51](), [lavis/datasets/datasets/coco_vqa_datasets.py:33-62]()

### Multimodal Classification Datasets

These datasets handle classification tasks where both visual and textual inputs are used to determine a class label:

```python
# Example structure of a classification dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "text",      # Processed text input
    "label": 1,                # Class label as integer
    "image_id": "id",          # Image identifier
    "instance_id": "inst_0"    # Instance identifier
}
```

Examples include NLVR² (Natural Language for Visual Reasoning) and SNLI-VE (Visual Entailment).

Sources: [lavis/datasets/datasets/multimodal_classification_datasets.py:12-20](), [lavis/datasets/datasets/nlvr_datasets.py:34-94](), [lavis/datasets/datasets/snli_ve_datasets.py:31-57]()

### Retrieval Datasets

Retrieval datasets are used for image-text retrieval tasks:

```python
# Example structure of a retrieval dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "caption",   # Processed caption text
    "image_id": 42,            # Unique image ID (used for evaluation)
    "instance_id": "inst_0"    # Instance identifier
}
```

There are specialized evaluation datasets that prepare data differently for retrieval evaluation.

Sources: [lavis/datasets/datasets/retrieval_datasets.py:29-96]()

### Image-Text Pair Datasets

These datasets represent general image-text pairs:

```python
# Example structure of an image-text pair dataset sample
{
    "image": tensor,           # Processed image tensor
    "text_input": "caption",   # Processed text input
}
```

These are primarily used for pretraining and general-purpose tasks.

Sources: [lavis/datasets/datasets/image_text_pair_datasets.py:28-51]()

## Data Loading Process

The data loading process involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant Registry as "Dataset Registry"
    participant Builder as "Dataset Builder"
    participant Dataset as "Dataset Class"
    participant Processor as "Processors"
    
    User->>Registry: load_dataset("dataset_name")
    Registry->>Builder: get_builder("dataset_name")
    Builder->>Processor: build_processors(cfg)
    Builder->>Dataset: build_dataset(processors, cfg)
    Dataset->>Dataset: Load annotations
    Dataset->>Dataset: Setup processors
    Dataset-->>Builder: Return dataset instance
    Builder-->>Registry: Return dataset with splits
    Registry-->>User: Return {'train': train_dataset, 'val': val_dataset, ...}
    
    Note over User,Dataset: Dataset usage
    User->>Dataset: dataset[idx]
    Dataset->>Dataset: Load & process sample
    Dataset-->>User: Return processed sample
```

For each data sample:

1. The dataset's `__getitem__` loads raw data (images, text)
2. Visual and textual processors transform the raw data into model-ready format
3. Data samples are collated into batches through the dataset's `collater` method

Sources: [lavis/datasets/datasets/base_dataset.py:17-75](), [lavis/datasets/datasets/coco_vqa_datasets.py:37-61](), [lavis/datasets/datasets/nlvr_datasets.py:65-88]()

## Annotation Loading

The `BaseDataset` class supports loading annotations from various file formats:

- **JSON files**: Loaded as lists or dictionaries
- **CSV/TSV files**: Loaded via pandas as dictionaries
- **JSONL files**: Loaded line by line as separate entries

This versatility allows LAVIS to support a wide range of dataset formats without requiring reformatting.

```python
# Annotation loading behavior in BaseDataset
for ann_path in ann_paths:
    if any(ext in ann_path for ext in ['csv', 'tsv']):
        # Load CSV/TSV via pandas
        df = pd.read_csv(ann_path)
        self.annotation.extend(df.to_dict(orient="records"))
    elif 'jsonl' in ann_path:
        # Load JSONL line by line
        with open(ann_path, "r") as f:
            self.annotation.extend([json.loads(line) for line in f])
    else:
        # Load JSON
        with open(ann_path, "r") as f:
            loaded = json.load(f)
            if isinstance(loaded, list):
                self.annotation.extend(loaded)
            elif isinstance(loaded, dict):
                self.annotation.extend([{"sample_id": k, **v} if isinstance(v, dict) 
                                      else {"sample_id": k, "data": v} 
                                      for k, v in loaded.items()])
```

Sources: [lavis/datasets/datasets/base_dataset.py:27-42]()

## Collation

The `collater` method in `BaseDataset` handles batching samples together:

1. Filters out `None` samples (which can occur if data loading fails)
2. Groups data by key (e.g., images, text_input, labels)
3. Stack tensors where appropriate, while keeping lists for non-tensor data

For specialized dataset types, custom collation is implemented to handle task-specific requirements. For example:

- **VQADataset**: Handles multiple answers and their weights
- **RetrievalDataset**: Manages image IDs for retrieval evaluation
- **ConcatDataset**: Special handling to collate across multiple dataset types

Sources: [lavis/datasets/datasets/base_dataset.py:53-66](), [lavis/datasets/datasets/vqa_datasets.py:17-44]()

## Processor Integration

Each dataset uses two types of processors:

1. **Vision processor** (`vis_processor`): Transforms raw images/videos to tensors
2. **Text processor** (`text_processor`): Transforms raw text to tokenized/processed format

These processors are applied in the `__getitem__` method of each dataset, ensuring that all data is properly formatted before being passed to models.

```python
# Typical processing flow in a dataset's __getitem__
image_path = os.path.join(self.vis_root, ann["image"])
image = Image.open(image_path).convert("RGB")
image = self.vis_processor(image)  # Apply vision processing

text = ann["text"]
text = self.text_processor(text)  # Apply text processing

return {"image": image, "text_input": text, ...}
```

Processors can be exchanged using the `set_processors` method, allowing for different preprocessing strategies.

Sources: [lavis/datasets/datasets/coco_vqa_datasets.py:37-61](), [lavis/datasets/datasets/retrieval_datasets.py:46-60]()

## Integration with Training

Datasets integrate with the training system through PyTorch's DataLoader. The task module builds datasets based on the configuration:

```mermaid
flowchart TD
    A["Task.build_datasets(cfg)"] --> B["Load dataset via registry"]
    B --> C["Configure dataset splits"]
    C --> D["Return {'train': train_ds, 'val': val_ds, ...}"]
    
    E["Runner.train()"] --> F["Create DataLoader with dataset"]
    F --> G["Use dataset.collater as collate_fn"]
    G --> H["Iterate through batches"]
    H --> I["Forward pass, loss, optimization"]
```

For evaluation tasks, specialized evaluation datasets may be used that provide additional functionality for computing metrics.

Sources: [lavis/tasks/captioning.py:79-99]()

## Special Dataset Features

Several datasets implement additional features:

1. **Display mixins**: Many datasets include a `displ_item` method that formats samples for visualization
2. **Data augmentation**: Some datasets (like NLVR²) implement data augmentation directly in the dataset
3. **Evaluation support**: Specialized evaluation datasets prepare data differently for evaluation

```python
# Example of display mixin in retrieval datasets
def displ_item(self, index):
    sample, ann = self.__getitem__(index), self.annotation[index]
    visual_key = "image" if "image" in ann else "video"
    
    return OrderedDict(
        {
            "file": ann[visual_key],
            "caption": ann["caption"],
            visual_key: sample[visual_key],
        }
    )
```

Sources: [lavis/datasets/datasets/retrieval_datasets.py:15-26](), [lavis/datasets/datasets/nlvr_datasets.py:19-31]()

## Conclusion

The LAVIS dataset system provides a flexible and extensible foundation for working with multimodal datasets. By standardizing the interface and providing task-specific implementations, it allows for rapid development and experimentation with vision-language models.

For information on how to extend LAVIS with new datasets, see [Adding New Datasets](#8.2).

---

# Page: Data Processors

# Data Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/blip2_instructed_generation.ipynb](examples/blip2_instructed_generation.ipynb)
- [lavis/__init__.py](lavis/__init__.py)
- [lavis/common/dist_utils.py](lavis/common/dist_utils.py)
- [lavis/common/utils.py](lavis/common/utils.py)
- [lavis/configs/default.yaml](lavis/configs/default.yaml)
- [lavis/configs/models/blip2/blip2_caption_flant5xl.yaml](lavis/configs/models/blip2/blip2_caption_flant5xl.yaml)
- [lavis/configs/models/blip2/blip2_caption_opt2.7b.yaml](lavis/configs/models/blip2/blip2_caption_opt2.7b.yaml)
- [lavis/configs/models/blip2/blip2_caption_opt6.7b.yaml](lavis/configs/models/blip2/blip2_caption_opt6.7b.yaml)
- [lavis/configs/models/blip2/blip2_coco.yaml](lavis/configs/models/blip2/blip2_coco.yaml)
- [lavis/configs/models/blip2/blip2_pretrain.yaml](lavis/configs/models/blip2/blip2_pretrain.yaml)
- [lavis/configs/models/blip2/blip2_pretrain_flant5xl.yaml](lavis/configs/models/blip2/blip2_pretrain_flant5xl.yaml)
- [lavis/configs/models/blip2/blip2_pretrain_flant5xxl.yaml](lavis/configs/models/blip2/blip2_pretrain_flant5xxl.yaml)
- [lavis/datasets/builders/__init__.py](lavis/datasets/builders/__init__.py)
- [lavis/datasets/builders/base_dataset_builder.py](lavis/datasets/builders/base_dataset_builder.py)
- [lavis/datasets/data_utils.py](lavis/datasets/data_utils.py)
- [lavis/models/__init__.py](lavis/models/__init__.py)
- [lavis/models/alpro_models/__init__.py](lavis/models/alpro_models/__init__.py)
- [lavis/processors/__init__.py](lavis/processors/__init__.py)
- [lavis/processors/alpro_processors.py](lavis/processors/alpro_processors.py)
- [lavis/processors/base_processor.py](lavis/processors/base_processor.py)
- [lavis/tasks/retrieval.py](lavis/tasks/retrieval.py)

</details>



Data processors in LAVIS are responsible for transforming raw inputs (images, text, videos, audio, etc.) into formats suitable for model consumption. They handle tasks like resizing images, tokenizing text, and normalizing values. This page covers the processor architecture, types, configuration mechanisms, and integration with models and datasets.

For information about broader dataset handling, see [Datasets and Data Loading](#5).

## Processor Architecture and Hierarchy

The processor system in LAVIS follows a simple but flexible architecture based on a common `BaseProcessor` class that defines the interface for all processor implementations.

```mermaid
graph TD
    BaseProcessor["BaseProcessor"] --> BlipImage["BLIP Image Processors"]
    BaseProcessor --> BlipCaption["BlipCaptionProcessor"]
    BaseProcessor --> AlproVideo["ALPRO Video Processors"]
    BaseProcessor --> ClipImage["ClipImageProcessor"]
    BaseProcessor --> BeatsAudio["BeatsAudioProcessor"]
    BaseProcessor --> UlipPC["ULIPPCProcessor"]
    BaseProcessor --> BlipInstruction["BlipInstructionProcessor"]
    BaseProcessor --> BlipDiffusion["BLIP-Diffusion Processors"]

    BlipImage --> BlipImageTrain["BlipImageTrainProcessor"]
    BlipImage --> BlipImageEval["BlipImageEvalProcessor"]
    BlipImage --> Blip2ImageTrain["Blip2ImageTrainProcessor"]

    AlproVideo --> AlproVideoTrain["AlproVideoTrainProcessor"]
    AlproVideo --> AlproVideoEval["AlproVideoEvalProcessor"]
    
    BlipDiffusion --> BlipDiffInput["BlipDiffusionInputImageProcessor"]
    BlipDiffusion --> BlipDiffTarget["BlipDiffusionTargetImageProcessor"]
```

Sources: [lavis/processors/__init__.py:8-58](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/__init__.py#L8-L58), [lavis/processors/base_processor.py:11-27](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/base_processor.py#L11-L27)

### BaseProcessor

The `BaseProcessor` class provides the foundation for all processors in LAVIS:

```python
class BaseProcessor:
    def __init__(self):
        self.transform = lambda x: x  # Identity transform by default
        
    def __call__(self, item):
        return self.transform(item)  # Apply transform to input
        
    @classmethod
    def from_config(cls, cfg=None):
        return cls()  # Create instance from config
```

This design allows all processors to share a common interface while implementing different transformations specific to their needs.

Sources: [lavis/processors/base_processor.py:11-27](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/base_processor.py#L11-L27)

## Processor Types

LAVIS includes processors for various data types:

### Image Processors

These transform images for vision models:

- **BlipImageTrainProcessor**: Applies training-time augmentations (random resized crop, random flip, etc.)
- **BlipImageEvalProcessor**: Applies evaluation-time transformations (resize, center crop)
- **Blip2ImageTrainProcessor**: Similar to BlipImageTrainProcessor but with Blip2-specific parameters
- **ClipImageTrainProcessor**: Specific to CLIP model requirements
- **BlipDiffusionImageProcessors**: Special processors for BLIP-Diffusion models

### Text Processors

These handle text inputs:

- **BlipCaptionProcessor**: Processes text captions for BLIP models
- **BlipInstructionProcessor**: Handles instruction prompts for instruction-tuned models

### Video Processors

For processing video inputs:

- **AlproVideoTrainProcessor**: Handles videos during training with augmentations
- **AlproVideoEvalProcessor**: Processes videos for evaluation

### Other Processors

- **BeatsAudioProcessor**: Processes audio inputs
- **ULIPPCProcessor**: Handles 3D point cloud data
- **GPTVideoFeatureProcessor/GPTDialogueProcessor**: For GPT-based multimodal models

Sources: [lavis/processors/__init__.py:8-58](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/__init__.py#L8-L58)

## Processor Registration System

LAVIS uses a registry pattern to manage processor classes. Processors are registered with a name that can be used to look them up later:

```python
@registry.register_processor("alpro_video_train")
class AlproVideoTrainProcessor(AlproVideoBaseProcessor):
    # Implementation...
```

This allows for dynamic loading of processors by name, which is particularly useful when configuring models and datasets.

Sources: [lavis/processors/alpro_processors.py:81-199](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/alpro_processors.py#L81-L199)

## Processor Loading

Processors can be loaded using the `load_processor` function:

```python
def load_processor(name, cfg=None):
    """
    Example
    >>> processor = load_processor("alpro_video_train", cfg=None)
    """
    processor = registry.get_processor_class(name).from_config(cfg)
    return processor
```

This function looks up the processor class in the registry and initializes it with the provided configuration.

Sources: [lavis/processors/__init__.py:61-69](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/__init__.py#L61-L69)

## Integration with Model Loading

Data processors are tightly integrated with model loading in LAVIS. When loading a model, its associated processors are also loaded:

```mermaid
sequenceDiagram
    participant User
    participant load_model_and_preprocess
    participant registry
    participant Model
    participant load_preprocess
    participant Processor

    User->>load_model_and_preprocess: name, model_type
    load_model_and_preprocess->>registry: get_model_class(name)
    registry-->>load_model_and_preprocess: model_cls
    load_model_and_preprocess->>Model: from_pretrained(model_type)
    Model-->>load_model_and_preprocess: model
    load_model_and_preprocess->>Model: default_config_path(model_type)
    Model-->>load_model_and_preprocess: config_path
    load_model_and_preprocess->>load_preprocess: config.preprocess
    load_preprocess->>registry: get_processor_class(name)
    registry-->>load_preprocess: processor_cls
    load_preprocess->>Processor: from_config(cfg)
    Processor-->>load_preprocess: processor
    load_preprocess-->>load_model_and_preprocess: vis_processors, txt_processors
    load_model_and_preprocess-->>User: model, vis_processors, txt_processors
```

The key functions for this integration are:

1. `load_model_and_preprocess`: Loads a model and its associated processors
2. `load_preprocess`: Constructs processors from configuration

When users load a model using `load_model_and_preprocess`, the function:
1. Loads the model using `registry.get_model_class(name).from_pretrained(model_type)`
2. Loads the model's default configuration from `model_cls.default_config_path(model_type)`
3. Extracts the preprocess configuration from `cfg.preprocess`
4. Calls `load_preprocess(preprocess_cfg)` to construct the processors
5. Returns the model and processors to the user

Sources: [lavis/models/__init__.py:131-228](https://github.com/salesforce/LAVIS/blob/main/lavis/models/__init__.py#L131-L228)

## Integration with Datasets

Processors are also key components of the dataset building process:

```mermaid
graph TD
    Config["Dataset Config"] --> Builder["BaseDatasetBuilder"]
    Builder --> build_processors["build_processors()"]
    build_processors --> vis_processors["vis_processors"]
    build_processors --> text_processors["text_processors"]
    
    Builder --> build_datasets["build_datasets()"]
    build_datasets --> build["build() method"]
    build --> Dataset["Dataset Instances"]
    
    vis_processors --> Dataset
    text_processors --> Dataset
    
    Dataset --> getitem["Dataset.__getitem__()"]
    getitem --> process_image["vis_processor(image)"]
    getitem --> process_text["text_processor(text)"]
    
    process_image --> BatchData["Batch Data"]
    process_text --> BatchData
```

The key steps in this integration are:

1. The `BaseDatasetBuilder` class initializes with processors set to `BaseProcessor()`
2. During `build_processors()`, it constructs processors from the dataset configuration
3. In the `build()` method, it creates dataset instances with the appropriate processors
4. Dataset instances use these processors in their `__getitem__` methods to transform data

Sources: [lavis/datasets/builders/base_dataset_builder.py:23-235](https://github.com/salesforce/LAVIS/blob/main/lavis/datasets/builders/base_dataset_builder.py#L23-L235)

## Processor Configuration

Processors are typically configured through YAML files in the model configs. Here's an example:

```yaml
preprocess:
  vis_processor:
    train:
      name: "blip_image_train"
      image_size: 364
    eval:
      name: "blip_image_eval"
      image_size: 364
  text_processor:
    train:
      name: "blip_caption"
    eval:
      name: "blip_caption"
```

The configuration specifies:
1. The processor name (used to look up the processor class in the registry)
2. Parameters specific to that processor (e.g., `image_size`)
3. Different configurations for training and evaluation

Sources: [lavis/configs/models/blip2/blip2_caption_opt2.7b.yaml:30-42](https://github.com/salesforce/LAVIS/blob/main/lavis/configs/models/blip2/blip2_caption_opt2.7b.yaml#L30-L42)

## Example: AlproVideoProcessor

Here's a detailed example of a video processor:

```python
@registry.register_processor("alpro_video_train")
class AlproVideoTrainProcessor(AlproVideoBaseProcessor):
    def __init__(
        self,
        image_size=384,
        mean=None,
        std=None,
        min_scale=0.5,
        max_scale=1.0,
        n_frms=MAX_INT,
        full_video=True,
    ):
        super().__init__(mean=mean, std=std, n_frms=n_frms)
        
        self.image_size = image_size
        self.full_video = full_video
        
        self.transform = transforms.Compose([
            # Video transforms for training
            transforms_video.RandomResizedCropVideo(
                image_size,
                scale=(min_scale, max_scale),
                interpolation_mode="bicubic",
            ),
            transforms_video.RandomHorizontalFlipVideo(),
            ToTHWC(),  # C, T, H, W -> T, H, W, C
            VideoRandomAugment(...),
            ToUint8(),
            transforms_video.ToTensorVideo(),  # T, H, W, C -> C, T, H, W
            self.normalize,
        ])
        
    def __call__(self, vpath, start_sec=None, end_sec=None):
        # Load video and apply transforms
        if self.full_video:
            clip = load_video(
                video_path=vpath,
                n_frms=self.n_frms,
                height=self.image_size,
                width=self.image_size,
                sampling="headtail",
            )
        else:
            clip = load_clip(
                video_path=vpath, 
                num_frames=self.n_frms, 
                target_height=self.image_size, 
                target_width=self.image_size,
                start_time=start_sec,
                end_time=end_sec, 
                sampling="headtail"
            )
        
        transformed = self.transform(clip)
        
        # Handle padding if needed
        pad_size = self.n_frms - transformed.shape[1]
        if pad_size > 0:
            last_frame = transformed[:, -1, :, :].unsqueeze(1)
            repeat_frames = last_frame.repeat(1, pad_size, 1, 1)
            transformed = torch.cat([transformed, repeat_frames], dim=1)
            
        return transformed
```

This processor:
1. Registers itself with the name "alpro_video_train"
2. Initializes with various parameters
3. Creates a transformation pipeline using `transforms.Compose`
4. Implements a `__call__` method that loads a video, applies the transforms, and handles padding

Sources: [lavis/processors/alpro_processors.py:81-199](https://github.com/salesforce/LAVIS/blob/main/lavis/processors/alpro_processors.py#L81-L199)

## Usage Examples

### Loading a Processor Directly

```python
from lavis.processors import load_processor

# Load a processor with configuration
processor_cfg = {"image_size": 384}
processor = load_processor("blip_image_train", processor_cfg)

# Use the processor
processed_image = processor(image)
```

### Using Processors from Model Loading

```python
from lavis.models import load_model_and_preprocess

# Load a model and its processors
model, vis_processors, txt_processors = load_model_and_preprocess(
    "blip2", "pretrain_opt2.7b", is_eval=True
)

# Process inputs
image_input = vis_processors["eval"](image)
text_input = txt_processors["eval"](text)

# Use with model
output = model(image_input, text_input)
```

## Key Design Principles

The processor system in LAVIS is designed with several key principles in mind:

1. **Separation of Concerns**: Processing logic is separated from model and dataset logic
2. **Configurability**: Processors can be configured through YAML files
3. **Training/Evaluation Split**: Different processing for training and evaluation
4. **Registry Pattern**: Processors are registered and can be loaded by name
5. **Common Interface**: All processors share a common interface
6. **Extensibility**: New processors can be easily added by subclassing `BaseProcessor`

## Summary

Data processors in LAVIS provide a flexible and unified way to transform various types of input data for model consumption. They are a crucial component of the LAVIS architecture, ensuring that data is properly formatted for models while allowing for different preprocessing strategies during training and evaluation.

The system works through:
1. A hierarchical class structure built on `BaseProcessor`
2. Registration of processors in a central registry
3. Configuration through YAML files
4. Integration with model loading and dataset building
5. Specialized processors for different data types and tasks

This design ensures consistent data handling across the LAVIS framework while allowing for the specialized processing needed by different models.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/common/config.py](lavis/common/config.py)
- [lavis/models/base_model.py](lavis/models/base_model.py)
- [lavis/runners/runner_base.py](lavis/runners/runner_base.py)
- [lavis/runners/runner_iter.py](lavis/runners/runner_iter.py)
- [lavis/tasks/base_task.py](lavis/tasks/base_task.py)
- [lavis/tasks/multimodal_classification.py](lavis/tasks/multimodal_classification.py)
- [lavis/tasks/vqa.py](lavis/tasks/vqa.py)
- [train.py](train.py)

</details>



This document provides an overview of the training and evaluation system in LAVIS. It explains how models are trained, evaluated, and how to configure the training process. For information about specific models, see [Models](#4), and for details about datasets, see [Datasets and Data Loading](#5).

## System Architecture

The training and evaluation system in LAVIS consists of several key components that work together to provide a flexible framework for training multimodal models:

```mermaid
graph TD
    subgraph "Entry Point"
        train["train.py"]
    end

    subgraph "Configuration"
        config["Config Class"]
        yaml["YAML Config Files"]
    end

    subgraph "Task System"
        task["BaseTask"]
        vqa_task["VQATask"]
        cls_task["MultimodalClassificationTask"]
        other_tasks["Other Tasks..."]
    end

    subgraph "Runner System"
        runner_base["RunnerBase"]
        runner_iter["RunnerIter"]
    end

    subgraph "Components"
        model["Model"]
        datasets["Datasets"]
        optimizer["Optimizer"]
        lr_scheduler["LR Scheduler"]
    end

    train --> |"loads"| config
    yaml --> |"defines"| config
    
    config --> |"configures"| task
    config --> |"configures"| runner_base
    
    train --> |"setup_task()"| task
    train --> |"get_runner_class()"| runner_base
    
    task --> |"build_model()"| model
    task --> |"build_datasets()"| datasets
    
    task -.-> vqa_task
    task -.-> cls_task
    task -.-> other_tasks
    
    runner_base -.-> runner_iter
    
    runner_base --> |"train()"| task
    task --> |"train_epoch()"| model
    task --> |"valid_step()"| model
    
    runner_base --> |"creates"| optimizer
    runner_base --> |"creates"| lr_scheduler
```

Sources: [train.py:92-98](), [lavis/runners/runner_base.py:47-66](), [lavis/tasks/base_task.py:29-60]()

## Training Workflow

The training workflow starts with `train.py`, which coordinates the setup and execution of the training process:

```mermaid
sequenceDiagram
    participant train as train.py
    participant config as Config
    participant task as Task
    participant runner as Runner
    
    train->>config: Parse args and load config
    Note over train: setup_seeds()
    Note over train: init_distributed_mode()
    
    train->>task: tasks.setup_task(cfg)
    task->>task: build_datasets(cfg)
    task->>task: build_model(cfg)
    
    train->>runner: get_runner_class(cfg)
    train->>runner: create Runner(cfg, task, model, datasets)
    
    runner->>runner: setup_output_dir()
    runner->>runner: Initialize optimizer, LR scheduler, etc.
    
    train->>runner: runner.train()
    
    loop For each epoch
        runner->>task: train_epoch(epoch, model, data_loader, ...)
        
        alt Validation frequency met
            runner->>task: eval_epoch(split_name, cur_epoch)
            Note over runner: Save best checkpoint if improved
        end
        
        Note over runner: Save checkpoint periodically
    end
    
    runner->>task: evaluate(cur_epoch="best")
    Note over runner: Final evaluation on test set
```

Sources: [train.py:74-99](), [lavis/runners/runner_base.py:363-434]()

## Runner System

The Runner system is responsible for managing the training process. LAVIS provides two types of runners:

1. **RunnerBase**: Epoch-based training
2. **RunnerIter**: Iteration-based training for large datasets

### RunnerBase

RunnerBase manages the training loop, optimization, checkpointing, and evaluation in an epoch-based manner:

```mermaid
classDiagram
    class RunnerBase {
        +__init__(cfg, task, model, datasets, job_id)
        +train()
        +evaluate()
        +train_epoch()
        +eval_epoch()
        +create_loaders()
        +_save_checkpoint()
        +_load_checkpoint()
        +properties: model, optimizer, lr_scheduler, dataloaders
    }
```

Key responsibilities include:
- Setting up the model, optimizer, and learning rate scheduler
- Creating data loaders
- Running the training and evaluation loops
- Saving and loading checkpoints

Sources: [lavis/runners/runner_base.py:38-189](), [lavis/runners/runner_base.py:363-434]()

### Runner Properties

The Runner exposes various properties to access training components:

```
device              - Device for training (CPU/CUDA)
use_distributed     - Whether distributed training is enabled
model               - The model (wrapped in DDP if distributed)
optimizer           - Optimizer for parameter updates
scaler              - Gradient scaler for mixed precision
lr_scheduler        - Learning rate scheduler
dataloaders         - Data loaders by split (train, val, test)
max_epoch           - Maximum training epochs
log_freq            - Logging frequency
save_freq           - Checkpoint saving frequency
val_freq            - Validation frequency
```

Sources: [lavis/runners/runner_base.py:68-336]()

## Task System

The Task system defines task-specific logic for training and evaluation. Each task provides methods for model building, dataset preparation, and evaluation metrics:

```mermaid
classDiagram
    class BaseTask {
        +setup_task()
        +build_model()
        +build_datasets()
        +train_step()
        +valid_step()
        +train_epoch()
        +evaluation()
        +before_training()
        +before_evaluation()
        +after_evaluation()
    }
    
    class VQATask {
        +setup_task()
        +build_datasets()
        +valid_step()
        +after_evaluation()
    }
    
    class MultimodalClassificationTask {
        +setup_task()
        +valid_step()
        +after_evaluation()
    }
    
    BaseTask <|-- VQATask
    BaseTask <|-- MultimodalClassificationTask
```

Sources: [lavis/tasks/base_task.py:19-294](), [lavis/tasks/vqa.py:22-93](), [lavis/tasks/multimodal_classification.py:20-49]()

### Training and Evaluation Steps

The task system implements the core training and evaluation logic:

1. **train_step()**: Performs a single training step, computing loss.
2. **valid_step()**: Performs a single validation step.
3. **train_epoch()**: Manages the training process for an epoch.
4. **evaluation()**: Manages the evaluation process.

These methods are implemented in BaseTask and can be overridden by task-specific implementations.

Sources: [lavis/tasks/base_task.py:62-103](), [lavis/tasks/base_task.py:104-254]()

## Inner Training Loop

The inner training loop, implemented in `BaseTask._train_inner_loop()`, handles both epoch-based and iteration-based training:

```mermaid
flowchart TD
    Start["_train_inner_loop()"] --> Setup["Setup metrics logger"]
    Setup --> IterLoop["Iterate through batches"]
    IterLoop --> LoadBatch["Load batch"]
    LoadBatch --> PrepSample["Prepare sample"]
    PrepSample --> UpdateLR["Update learning rate"]
    UpdateLR --> Forward["Forward pass"]
    Forward --> Loss["Compute loss"]
    Loss --> Backward["Backward pass"]
    
    Backward --> CheckAccum{"Accumulation\nstep?"}
    CheckAccum -- Yes --> Optimize["Update parameters"]
    CheckAccum -- No --> NextBatch["Next batch"]
    
    Optimize --> NextBatch
    NextBatch --> CheckDone{"Completed?"}
    CheckDone -- No --> IterLoop
    CheckDone -- Yes --> LogStats["Log statistics"]
    LogStats --> End["Return stats"]
```

The training loop supports:
- Mixed precision training with AMP
- Gradient accumulation over multiple iterations
- Learning rate scheduling
- Metric logging

Sources: [lavis/tasks/base_task.py:157-254]()

## Configuration System

LAVIS uses a YAML-based configuration system to define all aspects of training and evaluation:

```mermaid
graph TD
    ConfigFile["Configuration YAML"] --> RunConfig["run: Runner Configuration"]
    ConfigFile --> ModelConfig["model: Model Configuration"]
    ConfigFile --> DatasetConfig["datasets: Dataset Configuration"]
    
    RunConfig --> RunnerParams["Runner parameters:
    - runner (base/iter)
    - task
    - output_dir
    - batch_size_train
    - batch_size_eval
    - num_workers
    - seed
    - evaluate"]
    
    RunConfig --> OptimParams["Optimization parameters:
    - init_lr 
    - min_lr
    - weight_decay
    - max_epoch/max_iters
    - warmup_steps"]
    
    RunConfig --> SplitsParams["Split parameters:
    - train_splits
    - valid_splits
    - test_splits"]
```

The configuration is processed by the `Config` class, which loads YAML files and command-line arguments.

Sources: [lavis/common/config.py:16-167]()

## Checkpointing System

The checkpointing system saves and loads model state during training:

```mermaid
flowchart TD
    subgraph "Save Checkpoint"
        SaveStart["_save_checkpoint()"] --> ModelState["Get model state"]
        ModelState --> SaveObj["Create save object:
        - model state
        - optimizer state
        - config
        - scaler state
        - epoch/iteration"]
        SaveObj --> SaveFile["Save to file"]
    end
    
    subgraph "Load Checkpoint"
        LoadStart["_load_checkpoint()"] --> LoadFile["Load from file/URL"]
        LoadFile --> ExtractState["Extract model state"]
        ExtractState --> LoadModel["Load model state"]
        LoadModel --> LoadOptim["Load optimizer state"]
        LoadOptim --> LoadScaler["Load scaler state"]
        LoadScaler --> SetEpoch["Set starting epoch/iteration"]
    end
```

Checkpoints include the model state, optimizer state, scheduler state, and training progress.

Sources: [lavis/runners/runner_base.py:585-656]()

## Using the Training System

To train a model, you need a configuration YAML file and the training script:

```bash
python train.py --cfg-path path/to/config.yaml
```

To evaluate a model without training, set `evaluate: True` in your config:

```bash
python train.py --cfg-path path/to/config.yaml --options run.evaluate=True
```

## Example Configuration

Here's a simplified example configuration for training a VQA model:

```yaml
run:
  task: vqa
  runner: runner_base
  max_epoch: 10
  batch_size_train: 32
  batch_size_eval: 64
  num_workers: 4
  init_lr: 2e-5
  min_lr: 0
  weight_decay: 0.05
  valid_splits: [val]
  test_splits: [test]
  train_splits: [train]
  output_dir: "output/vqa_experiment"

model:
  arch: blip_vqa
  model_type: base

datasets:
  vqa:
    type: default
```

## Advanced Features

### Distributed Training

LAVIS supports distributed training using PyTorch's DistributedDataParallel (DDP):

- The model is wrapped with DDP in `RunnerBase.model`
- Distributed samplers are created for data loaders
- Metrics are synchronized across processes

Sources: [lavis/runners/runner_base.py:85-97](), [lavis/runners/runner_base.py:504-563]()

### Mixed Precision Training

Mixed precision training is supported through PyTorch's automatic mixed precision (AMP):

- A GradScaler is created in `RunnerBase.scaler`
- Training uses `torch.cuda.amp.autocast()`
- Loss is scaled during the backward pass

Sources: [lavis/runners/runner_base.py:123-130](), [lavis/tasks/base_task.py:225-233]()

### Gradient Accumulation

Gradient accumulation allows training with larger effective batch sizes:

- Gradients are accumulated over multiple iterations
- Model parameters are updated after `accum_grad_iters` iterations
- Configured with the `accum_grad_iters` parameter

Sources: [lavis/tasks/base_task.py:227-242]()

## Practical Tips

1. **Resource Management**: Adjust `batch_size_train`, `batch_size_eval`, and `num_workers` based on available GPU memory and CPU cores.

2. **Learning Rate**: Start with a reasonable `init_lr` (typically 1e-5 to 5e-5 for fine-tuning pre-trained models).

3. **Monitoring**: Use the logged metrics to monitor training progress and validation performance.

4. **Early Stopping**: The system automatically saves the best model based on validation metrics.

5. **Distributed Training**: To run distributed training, use `torchrun` or `python -m torch.distributed.launch`.

Sources: [lavis/runners/runner_base.py:247-262](), [lavis/runners/runner_base.py:386-408]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/common/config.py](lavis/common/config.py)
- [lavis/models/base_model.py](lavis/models/base_model.py)
- [lavis/runners/runner_base.py](lavis/runners/runner_base.py)
- [lavis/runners/runner_iter.py](lavis/runners/runner_iter.py)
- [lavis/tasks/base_task.py](lavis/tasks/base_task.py)
- [lavis/tasks/multimodal_classification.py](lavis/tasks/multimodal_classification.py)
- [lavis/tasks/vqa.py](lavis/tasks/vqa.py)

</details>



The Runner System in LAVIS provides the infrastructure for training and evaluating vision-language models. It orchestrates the entire workflow, including data loading, model training, evaluation, checkpointing, and logging. The system is designed to support distributed training, gradient accumulation, mixed-precision training, and other advanced features that optimize the training process.

For information about the overall training pipeline, see [Training Pipeline](#6.2). For information about specific tasks and evaluation procedures, see [Tasks and Evaluation](#6.3).

## Runner Architecture

The Runner System is built around a base class `RunnerBase` which provides the core functionality, with specialized subclasses like `RunnerIter` for different training approaches. The runner interacts with the model, tasks, and datasets to manage the complete training and evaluation lifecycle.

```mermaid
classDiagram
    direction TB
    class RunnerBase {
        +__init__(cfg, task, model, datasets, job_id)
        +train()
        +evaluate()
        +train_epoch()
        +eval_epoch()
        +create_loaders()
        +_save_checkpoint()
        +_load_checkpoint()
    }
    
    class RunnerIter {
        +__init__(cfg, task, model, datasets, job_id)
        +train()
        +train_iters()
        +_save_checkpoint()
        +_load_checkpoint()
    }
    
    RunnerBase <|-- RunnerIter
    
    class BaseTask {
        +train_epoch()
        +train_iters()
        +evaluation()
        +valid_step()
        +before_evaluation()
        +after_evaluation()
    }
    
    class BaseModel {
        +before_training()
        +before_evaluation()
        +load_checkpoint()
        +get_optimizer_params()
    }
    
    RunnerBase --> BaseTask : "uses"
    RunnerBase --> BaseModel : "uses"
    RunnerIter --> BaseTask : "uses"
```

Sources: [lavis/runners/runner_base.py:38-670](), [lavis/runners/runner_iter.py:24-341](), [lavis/tasks/base_task.py:19-294](), [lavis/models/base_model.py:19-138]()

### Runners in LAVIS

LAVIS provides two main runner implementations:

1. **RunnerBase**: Epoch-based training runner
   - Manages training based on a fixed number of epochs
   - Evaluates the model after each epoch or according to validation frequency

2. **RunnerIter**: Iteration-based training runner
   - Manages training based on a fixed number of iterations
   - Uses the concept of "inner epochs" (a fixed number of iterations)
   - Suitable for very large datasets where epochs would be impractically long

Both runners share core functionality for model management, checkpoint handling, and evaluation.

Sources: [lavis/runners/runner_base.py:38-46](), [lavis/runners/runner_iter.py:24-39]()

## Training and Evaluation Flow

The runner system orchestrates the complete training and evaluation workflow in LAVIS. 

```mermaid
flowchart TB
    subgraph "Runner System"
        direction TB
        Train["train()"] --> TrainEpoch["train_epoch() / train_iters()"]
        Train --> EvalVal["eval_epoch() (validation)"]
        Train --> Checkpoint["_save_checkpoint()"]
        Train --> EvalTest["evaluate() (test)"]
        
        TrainEpoch --> TaskTrain["task.train_epoch()"]
        EvalVal --> TaskEval["task.evaluation()"]
        EvalTest --> TaskEval
    end
    
    subgraph "Task System"
        direction TB
        TaskTrain --> ModelForward["model.forward()"]
        TaskTrain --> OptStep["optimizer.step()"]
        TaskEval --> ModelPredict["model.predict_answers()"]
        TaskEval --> MetricCalc["Calculate metrics"]
    end
    
    subgraph "Data System"
        DataLoaders["Create DataLoaders"]
    end
    
    Train --> DataLoaders
    DataLoaders --> TrainEpoch
    DataLoaders --> EvalVal
    DataLoaders --> EvalTest
```

Sources: [lavis/runners/runner_base.py:363-435](), [lavis/runners/runner_iter.py:72-148](), [lavis/tasks/base_task.py:104-254]()

### Training Process

The main training loop follows these steps:

1. **Initialize**: Load model, task, datasets, and optimizer
2. **Training Epochs/Iterations**: For each epoch/iteration block:
   - Perform forward pass, calculate loss, and update model parameters
   - Log training statistics
3. **Validation**: Periodically evaluate on validation set
4. **Checkpointing**: Save model weights, with special handling for the best model
5. **Testing**: Evaluate the best model on test set after training

The runners handle the high-level flow, while the task classes implement the specific training and evaluation logic for different tasks (VQA, classification, etc.).

Sources: [lavis/runners/runner_base.py:363-435](), [lavis/runners/runner_base.py:447-461](), [lavis/tasks/base_task.py:104-156]()

### Epoch vs. Iteration-based Training

```mermaid
gantt
    title "Training Approaches Comparison"
    dateFormat X
    axisFormat %d

    section RunnerBase (Epoch-based)
    Epoch 1             :   0, 10
    Validation          :milestone, m1, 10, 0
    Epoch 2             :   10, 10
    Validation          :milestone, m2, 20, 0
    Epoch 3             :   20, 10
    Validation          :milestone, m3, 30, 0

    section RunnerIter (Iteration-based)
    Inner Epoch 1 (1000 iterations)  :   0, 10
    Validation          :milestone, m4, 10, 0
    Inner Epoch 2 (1000 iterations)  :   10, 10
    Validation          :milestone, m5, 20, 0
    Inner Epoch 3 (1000 iterations)  :   20, 10
    Validation          :milestone, m6, 30, 0
```

- **RunnerBase (Epoch-based)**: Trains for a complete pass through the dataset (epoch) before evaluation
- **RunnerIter (Iteration-based)**: Trains for a fixed number of iterations (`iters_per_inner_epoch`) before evaluation

The iteration-based approach is particularly useful for very large datasets or streaming datasets where a complete epoch would be too long.

Sources: [lavis/runners/runner_base.py:363-435](), [lavis/runners/runner_iter.py:72-148]()

## Data Loading System

The runner system provides sophisticated data loading capabilities that support both map-style datasets and WebDataset pipelines, with special handling for distributed training.

```mermaid
flowchart TB
    subgraph "Runner Data Loading"
        direction TB
        DataSets["Dataset Collection"] --> DataSplit["Dataset Split by type"]
        DataSplit --> DataMap["Map-style Datasets"]
        DataSplit --> DataWDS["WebDataset Pipelines"]
        
        DataMap --> ConcatData["Concatenate Datasets"]
        DataWDS --> ChainData["Chain DataPipes"]
        
        ConcatData --> CreateLoader["create_loaders()"]
        ChainData --> CreateLoader
        
        CreateLoader --> MapLoader["Map-style Dataloader"]
        CreateLoader --> WDSLoader["WebDataset Dataloader"]
        
        MapLoader --> DistSampler["DistributedSampler"]
        MapLoader --> PrefetchLoader["PrefetchLoader"]
        
        DistSampler --> IterLoader["IterLoader"]
        PrefetchLoader --> IterLoader
        
        WDSLoader --> MultiIterLoader["MultiIterLoader"]
        IterLoader --> MultiIterLoader
    end
```

Sources: [lavis/runners/runner_base.py:165-269](), [lavis/runners/runner_base.py:504-583]()

Key features of the data loading system:

1. **Support for Multiple Dataset Types**:
   - Map-style PyTorch datasets
   - WebDataset pipelines for efficient streaming data

2. **Distributed Training Support**:
   - Uses `DistributedSampler` for distributed training
   - Configurable option to use distributed sampling during evaluation

3. **Dataset Combination**:
   - Can concatenate multiple map-style datasets
   - Can chain multiple WebDataset pipelines
   - Supports mixing both types of datasets

4. **Efficient Data Loading**:
   - Uses `PrefetchLoader` for asynchronous data loading
   - Supports custom collation functions

5. **Multi-Dataset Training**:
   - Can sample from multiple datasets with specified ratios using `MultiIterLoader`

Sources: [lavis/runners/runner_base.py:504-583]()

## Configuration System

The runner is configured through a hierarchical configuration system that handles model, dataset, and runner settings.

### Runner Configuration Parameters

| Configuration Parameter | Description | Default |
|-------------------------|-------------|---------|
| `runner` | Runner implementation to use | "runner_base" |
| `max_epoch` | Maximum number of epochs to train | Required |
| `max_iters` | Maximum number of iterations (for runner_iter) | Required for runner_iter |
| `iters_per_inner_epoch` | Number of iterations per inner epoch | Required for runner_iter |
| `batch_size_train` | Batch size for training | Required |
| `batch_size_eval` | Batch size for evaluation | Required |
| `num_workers` | Number of data loading workers | Required |
| `device` | Device to use ("cuda" or "cpu") | Required |
| `lr_sched` | Learning rate scheduler | Required |
| `init_lr` | Initial learning rate | Required |
| `min_lr` | Minimum learning rate | Required |
| `weight_decay` | Weight decay rate | 0.05 |
| `accum_grad_iters` | Gradient accumulation iterations | 1 |
| `log_freq` | Logging frequency (iterations) | 50 |
| `val_freq` | Validation frequency (epochs) | 1 |
| `save_freq` | Checkpoint saving frequency (epochs) | 5 |
| `evaluate` | Whether to skip training and only evaluate | False |
| `train_splits` | Dataset splits to use for training | ["train"] |
| `valid_splits` | Dataset splits to use for validation | ["val"] |
| `test_splits` | Dataset splits to use for testing | [] |
| `output_dir` | Directory to save outputs | Required |
| `distributed` | Use distributed training | Required |

Sources: [lavis/runners/runner_base.py:264-336](), [lavis/common/config.py:16-169]()

### Example Configuration

```yaml
run:
  # Runner options
  runner: runner_base
  max_epoch: 10
  batch_size_train: 32
  batch_size_eval: 64
  num_workers: 4
  
  # Optimizer options
  init_lr: 1e-4
  min_lr: 1e-5
  weight_decay: 0.05
  
  # Training options
  device: cuda
  distributed: true
  log_freq: 100
  val_freq: 1
  save_freq: 1
  
  # Evaluation options
  evaluate: false
  valid_splits: [val]
  test_splits: [test]
  
  # Output options
  output_dir: "output/experiment_name"
```

Sources: [lavis/common/config.py:16-169]()

## Distributed Training Support

The runner system provides built-in support for distributed training using PyTorch's Distributed Data Parallel (DDP).

```mermaid
flowchart TB
    subgraph "Distributed Training System"
        direction TB
        Model["Model"] --> DDPW["DDP Wrapper"]
        DDPW --> DistTraining["Distributed Forward/Backward"]
        
        Data["Dataset"] --> DistSampler["DistributedSampler"]
        DistSampler --> DataLoader["DataLoader"]
        
        Metrics["Metrics"] --> AllReduce["All-Reduce for Metrics"]
        AllReduce --> SyncMetrics["Synchronized Metrics"]
        
        Results["Results"] --> GatherResults["Gather Results"]
        GatherResults --> MergeResults["Merge Results"]
    end
```

Sources: [lavis/runners/runner_base.py:75-97](), [lavis/runners/runner_base.py:504-583]()

Key features:

1. **Automatic DDP Wrapping**:
   - The model is automatically wrapped with PyTorch's `DistributedDataParallel`
   - Handles device placement and synchronization

2. **Distributed Data Sampling**:
   - Uses `DistributedSampler` to partition data across processes
   - Optional distributed sampling for evaluation

3. **Metric Synchronization**:
   - Metrics are collected and synchronized across processes
   - Only the main process logs results and saves checkpoints

4. **Result Collection**:
   - Results from evaluation are gathered from all processes
   - The main process combines results for final evaluation

5. **Main Process Utilities**:
   - Uses decorator `@main_process` to run certain operations only on the main process
   - Includes checkpoint saving, result logging, and evaluation reporting

Sources: [lavis/runners/runner_base.py:498-501](), [lavis/tasks/base_task.py:99-101](), [lavis/runners/runner_base.py:585-670]()

## Checkpointing and Model Loading

The runner system provides comprehensive checkpointing and model loading functionality.

```mermaid
flowchart TB
    subgraph "Checkpoint System"
        direction TB
        ModelState["Model State Dict"] --> FilterParams["Filter Non-trainable Params"]
        OptimizerState["Optimizer State"] --> SaveCheckpoint["Save Checkpoint"]
        Config["Configuration"] --> SaveCheckpoint
        Scaler["AMP Scaler"] --> SaveCheckpoint
        EpochIter["Epoch/Iteration"] --> SaveCheckpoint
        
        FilterParams --> SaveCheckpoint
        
        SaveCheckpoint --> BestCheckpoint["checkpoint_best.pth"]
        SaveCheckpoint --> EpochCheckpoint["checkpoint_{epoch}.pth"]
        
        BestCheckpoint --> LoadBest["_reload_best_model()"]
        EpochCheckpoint --> LoadResume["_load_checkpoint()"]
        RemoteCheckpoint["URL Checkpoint"] --> LoadResume
        
        LoadBest --> EvalModel["Evaluation Model"]
        LoadResume --> TrainModel["Training Model"]
    end
```

Sources: [lavis/runners/runner_base.py:585-656](), [lavis/runners/runner_iter.py:168-217]()

### Checkpoint Operations

1. **Saving Checkpoints**:
   - Regular checkpoints at specified intervals
   - Special "best" checkpoint based on validation metrics
   - Optional "last" checkpoint at the end of training
   - Only saves trainable parameters to reduce checkpoint size

2. **Loading Checkpoints**:
   - Resume training from a checkpoint
   - Load the best model for evaluation
   - Support for loading from URLs or local files
   - Handles loading with strict/non-strict parameter matching

3. **Checkpoint Contents**:
   - Model state dictionary (filtered for trainable parameters)
   - Optimizer state
   - Learning rate scheduler state
   - AMP scaler state (if using mixed precision)
   - Training progress (epoch/iteration)
   - Configuration

Sources: [lavis/runners/runner_base.py:585-656](), [lavis/runners/runner_iter.py:168-217]()

## Task Integration

The runner system works closely with task-specific implementations that define how to train and evaluate models for particular applications.

```mermaid
sequenceDiagram
    participant Runner as "RunnerBase/RunnerIter"
    participant Task as "Task (VQA, Classification, etc.)"
    participant Model as "Model"
    participant Dataset as "Dataset"
    
    Runner->>Task: before_training(model, dataset)
    Task->>Model: before_training(dataset, task_type)
    
    Runner->>Task: train_epoch()/train_iters()
    loop For each batch
        Task->>Model: train_step(samples)
        Model-->>Task: loss, loss_dict
        Task->>Task: Update metrics
    end
    Task-->>Runner: Training statistics
    
    Runner->>Task: before_evaluation(model, dataset)
    Task->>Model: before_evaluation(dataset, task_type)
    
    Runner->>Task: evaluation(model, dataloader)
    loop For each batch
        Task->>Model: valid_step(samples)
        Model-->>Task: predictions
        Task->>Task: Accumulate results
    end
    Task-->>Runner: Evaluation results
    
    Runner->>Task: after_evaluation(results, split_name, epoch)
    Task->>Task: Calculate metrics
    Task-->>Runner: Metrics
```

Sources: [lavis/tasks/base_task.py:19-294](), [lavis/tasks/vqa.py:22-234](), [lavis/tasks/multimodal_classification.py:20-133]()

Key aspects of task integration:

1. **Task Lifecycle Methods**:
   - `before_training`: Setup before training begins
   - `train_epoch`/`train_iters`: Perform training
   - `before_evaluation`: Setup before evaluation
   - `evaluation`: Perform evaluation
   - `after_evaluation`: Calculate metrics from results

2. **Task-Specific Logic**:
   - Task classes implement task-specific training and evaluation procedures
   - Define loss calculation and metric computation
   - Provide result formatting and reporting

3. **Examples of Tasks**:
   - VQA (Visual Question Answering)
   - Multimodal Classification
   - Image Captioning
   - Visual Entailment

Sources: [lavis/tasks/base_task.py:62-83](), [lavis/tasks/vqa.py:132-152](), [lavis/tasks/multimodal_classification.py:50-97]()

## Advanced Features

The runner system provides several advanced features to optimize and customize the training process.

### Mixed Precision Training

The runner supports automatic mixed precision (AMP) training to improve training speed and reduce memory usage. This is implemented using PyTorch's native AMP support.

```python
# Simplified code showing AMP usage
with torch.cuda.amp.autocast(enabled=use_amp):
    loss, loss_dict = self.train_step(model=model, samples=samples)

if use_amp:
    scaler.scale(loss).backward()
    scaler.step(optimizer)
    scaler.update()
else:
    loss.backward()
    optimizer.step()
```

Sources: [lavis/tasks/base_task.py:225-242]()

### Gradient Accumulation

The runner supports gradient accumulation to effectively increase batch size without increasing memory usage:

```python
# Update gradients every accum_grad_iters iterations
if (i + 1) % accum_grad_iters == 0:
    optimizer.step()
    optimizer.zero_grad()
```

Sources: [lavis/tasks/base_task.py:235-242]()

### Learning Rate Scheduling

The runner provides flexible learning rate scheduling with support for:

- Warmup steps
- Linear/cosine decay
- Step-based decay
- Custom scheduling

The scheduler is updated either every iteration or every epoch, depending on the runner type.

Sources: [lavis/runners/runner_base.py:132-162]()

## Summary

The Runner System in LAVIS is a comprehensive framework for training and evaluating vision-language models. It provides:

1. **Training Management**: Epoch-based and iteration-based training options
2. **Evaluation**: Flexible evaluation on validation and test sets
3. **Distributed Training**: Built-in support for distributed data parallel
4. **Data Loading**: Support for various dataset types and efficient loading
5. **Checkpointing**: Robust model saving and loading
6. **Task Integration**: Flexible integration with task-specific logic
7. **Advanced Features**: Mixed precision, gradient accumulation, learning rate scheduling

This system allows researchers and developers to focus on model and task design while leveraging a robust and efficient training infrastructure.

Sources: [lavis/runners/runner_base.py:38-670](), [lavis/runners/runner_iter.py:24-341]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/processors/blip_processors.py](lavis/processors/blip_processors.py)
- [lavis/projects/albef/eval/nlvr_eval.yaml](lavis/projects/albef/eval/nlvr_eval.yaml)
- [lavis/projects/albef/eval/ret_coco_eval.yaml](lavis/projects/albef/eval/ret_coco_eval.yaml)
- [lavis/projects/albef/eval/snli_ve_eval.yaml](lavis/projects/albef/eval/snli_ve_eval.yaml)
- [lavis/projects/albef/train/nlvr_ft.yaml](lavis/projects/albef/train/nlvr_ft.yaml)
- [lavis/projects/albef/train/ret_coco_ft.yaml](lavis/projects/albef/train/ret_coco_ft.yaml)
- [lavis/projects/albef/train/ret_flickr30k_ft.yaml](lavis/projects/albef/train/ret_flickr30k_ft.yaml)
- [lavis/projects/albef/train/snli_ve_ft.yaml](lavis/projects/albef/train/snli_ve_ft.yaml)
- [lavis/projects/albef/train/vqa_ft.yaml](lavis/projects/albef/train/vqa_ft.yaml)
- [lavis/projects/blip2/train/caption_coco_ft.yaml](lavis/projects/blip2/train/caption_coco_ft.yaml)
- [lavis/projects/blip2/train/pretrain_stage1.yaml](lavis/projects/blip2/train/pretrain_stage1.yaml)
- [lavis/projects/blip2/train/pretrain_stage2.yaml](lavis/projects/blip2/train/pretrain_stage2.yaml)
- [run_scripts/albef/eval/eval_albef_ve.sh](run_scripts/albef/eval/eval_albef_ve.sh)
- [run_scripts/blip2/train/pretrain_stage1.sh](run_scripts/blip2/train/pretrain_stage1.sh)
- [run_scripts/blip2/train/pretrain_stage2.sh](run_scripts/blip2/train/pretrain_stage2.sh)
- [train.py](train.py)

</details>



## Purpose and Scope

This document explains the training pipeline within LAVIS, which enables users to train vision-language models with various configurations. The training pipeline handles everything from loading configurations to setting up distributed environments, building models and datasets, and executing the training loop. For information about evaluation procedures, see [Tasks and Evaluation](#6.3), and for details on the runner system that powers the training loop, see [Runner System](#6.1).

## Overview of the Training Pipeline

The LAVIS training pipeline provides a unified workflow for training different vision-language models on various tasks. It is designed to be modular, flexible, and easily configurable through YAML configuration files.

```mermaid
flowchart TD
    subgraph "Training Pipeline Entry Point"
        config["Configuration YAML"]
        train_script["train.py"]
    end
    
    subgraph "Training Setup"
        dist["Distributed Training Setup"]
        seed["Random Seed Initialization"]
        logger["Logger Setup"]
    end
    
    subgraph "Model & Data Preparation"
        task["Task Instance"]
        datasets["Datasets"]
        model["Model"]
        processors["Processors"]
    end
    
    subgraph "Training Execution"
        runner["Runner Instance"]
        train_loop["Training Loop"]
        eval["Evaluation"]
        checkpoint["Checkpointing"]
    end
    
    config --> train_script
    train_script --> dist
    train_script --> seed
    train_script --> logger
    
    train_script --> task
    task --> datasets
    task --> model
    
    datasets --> processors
    model --> processors
    
    task --> runner
    model --> runner
    datasets --> runner
    
    runner --> train_loop
    train_loop --> eval
    eval --> checkpoint
```

Sources: [train.py:74-99]()

## Configuration System

The training pipeline is primarily controlled through YAML configuration files that define all aspects of the training process. These configuration files are organized by model family and training task.

```mermaid
classDiagram
    class Config {
        +model: ModelConfig
        +datasets: DatasetsConfig
        +run: RunConfig
        +parse()
        +pretty_print()
    }
    
    class ModelConfig {
        +arch: String
        +model_type: String
        +load_finetuned: Boolean
        +pretrained: String
        +freeze_vit: Boolean
    }
    
    class DatasetsConfig {
        +dataset_name: DatasetConfig
    }
    
    class DatasetConfig {
        +vis_processor: ProcessorConfig
        +text_processor: ProcessorConfig
    }
    
    class RunConfig {
        +task: String
        +lr_sched: String
        +init_lr: Float
        +min_lr: Float
        +batch_size_train: Int
        +batch_size_eval: Int
        +max_epoch: Int
        +seed: Int
        +output_dir: String
        +device: String
        +distributed: Boolean
    }
    
    Config --> ModelConfig
    Config --> DatasetsConfig
    Config --> RunConfig
    DatasetsConfig --> DatasetConfig
```

Sources: [lavis/common/config.py](), [lavis/projects/albef/train/ret_coco_ft.yaml:1-63](), [lavis/projects/blip2/train/caption_coco_ft.yaml:1-66]()

### Configuration File Structure

A typical configuration file includes three main sections:

1. **model**: Defines the model architecture, type, and whether to load pretrained weights
2. **datasets**: Specifies the datasets to use and the processors for image and text data
3. **run**: Contains training parameters such as learning rate, batch size, and optimizer settings

Example YAML configuration structure:

```
model:
  arch: blip2_opt                   # Model architecture
  model_type: caption_coco_opt2.7b  # Model variant
  load_finetuned: False             # Whether to load a finetuned model
  use_grad_checkpoint: True         # Memory optimization
  freeze_vit: False                 # Whether to freeze vision encoder

datasets:
  coco_caption:                     # Dataset name
    vis_processor:                  # Image processor
        train:
          name: "blip2_image_train"
          image_size: 364
        eval:
          name: "blip_image_eval"
          image_size: 364
    text_processor:                 # Text processor
        train:
          name: "blip_caption"
          prompt: "a photo of "
        eval:
          name: "blip_caption"

run:
  task: captioning                  # Task type
  lr_sched: "linear_warmup_cosine_lr" # LR scheduler
  init_lr: 1e-5                     # Initial learning rate
  min_lr: 0                         # Minimum learning rate
  warmup_lr: 1e-8                   # Warmup learning rate
  warmup_steps: 1000                # Number of warmup steps
  weight_decay: 0.05                # Weight decay
  max_epoch: 5                      # Maximum epochs
  batch_size_train: 16              # Training batch size
  batch_size_eval: 8                # Evaluation batch size
  seed: 42                          # Random seed
  output_dir: "output/BLIP2/Caption_coco" # Output directory
  device: "cuda"                    # Device to use
  distributed: True                 # Whether to use distributed training
```

Sources: [lavis/projects/blip2/train/caption_coco_ft.yaml:1-66](), [lavis/projects/albef/train/vqa_ft.yaml:1-70]()

## Training Entry Point and Initialization

The training process starts with the `train.py` script, which serves as the main entry point for the training pipeline.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        cli["python train.py --cfg-path path/to/config.yaml"]
        args["Parse Arguments"]
    end
    
    subgraph "Initialization"
        config["Load Configuration"]
        dist["Initialize Distributed Mode"]
        seeds["Setup Random Seeds"]
        logger["Setup Logger"]
    end
    
    subgraph "Core Components Setup"
        task["Setup Task"]
        datasets["Build Datasets"]
        model["Build Model"]
        runner["Create Runner"]
    end
    
    cli --> args
    args --> config
    config --> dist
    dist --> seeds
    seeds --> logger
    
    logger --> task
    task --> datasets
    task --> model
    
    task --> runner
    datasets --> runner
    model --> runner
    
    runner --> train["Start Training"]
```

Sources: [train.py:35-51](), [train.py:74-99]()

The initialization process follows these steps:

1. Parse command-line arguments to get the configuration file path
2. Load the configuration from the YAML file
3. Initialize distributed training mode if multiple GPUs are used
4. Set random seeds for reproducibility
5. Set up logging for tracking training progress

```python
# Key initialization steps
cfg = Config(parse_args())  # Load configuration
init_distributed_mode(cfg.run_cfg)  # Set up distributed training
setup_seeds(cfg)  # Set random seeds
setup_logger()  # Configure logging
```

Sources: [train.py:81-88]()

## Task and Model Building

After initialization, the pipeline sets up the specific task, builds the datasets, and initializes the model according to the configuration.

```mermaid
flowchart TD
    subgraph "Task Setup"
        config["Configuration"] --> setup_task["tasks.setup_task()"]
        setup_task --> task_instance["Task Instance"]
    end
    
    subgraph "Dataset Building"
        task_instance --> build_datasets["task.build_datasets()"]
        build_datasets --> datasets["Dataset Instances"]
    end
    
    subgraph "Model Building"
        task_instance --> build_model["task.build_model()"]
        config --> build_model
        build_model --> model_instance["Model Instance"]
    end
    
    subgraph "Data Processing"
        datasets --> processors["Processors (Image/Text)"]
        processors --> processed_data["Processed Data"]
    end
    
    task_instance --> runner["Runner"]
    model_instance --> runner
    datasets --> runner
```

Sources: [train.py:92-94](), [lavis/processors/blip_processors.py:18-239]()

The task setup process:

1. A task instance is created based on the task specified in the configuration
2. The task instance builds datasets using the dataset configurations
3. The task instance builds the model according to the model configuration
4. Data processors are applied to prepare the data for training

## Runner System and Training Loop

The runner system is responsible for executing the training loop, which includes forward and backward passes, gradient updates, evaluations, and checkpointing.

```mermaid
flowchart TD
    subgraph "Runner Creation"
        runner_class["Get Runner Class"] --> runner_instance["Runner Instance"]
        config --> runner_instance
        task --> runner_instance
        model --> runner_instance
        datasets --> runner_instance
    end
    
    subgraph "Training Loop"
        runner_instance --> train_method["runner.train()"]
        train_method --> epoch_loop["Epoch Loop"]
        epoch_loop --> batch_loop["Batch Loop"]
        
        batch_loop --> forward["Forward Pass"]
        forward --> loss["Calculate Loss"]
        loss --> backward["Backward Pass"]
        backward --> optimizer["Optimizer Step"]
        optimizer --> scheduler["LR Scheduler Step"]
        
        epoch_loop --> evaluate["Periodic Evaluation"]
        evaluate --> metrics["Calculate Metrics"]
        metrics --> checkpoint["Save Checkpoint"]
    end
```

Sources: [train.py:96-99](), [lavis/common/optims.py:20-23]()

The runner system performs the following operations:

1. Gets the appropriate runner class based on the configuration
2. Creates a runner instance with the task, model, and datasets
3. Executes the training loop through the `train()` method
4. Manages forward and backward passes, optimization steps, and learning rate scheduling
5. Periodically evaluates the model and saves checkpoints

## Learning Rate Schedulers

LAVIS supports several learning rate schedulers to control the learning rate during training:

```mermaid
classDiagram
    class LRScheduler {
        +step()
        +get_lr()
    }
    
    class LinearWarmupCosineLRScheduler {
        +init_lr: Float
        +min_lr: Float
        +warmup_lr: Float
        +warmup_steps: Int
        +max_steps: Int
        +step()
        +get_lr()
    }
    
    class LinearWarmupStepLRScheduler {
        +init_lr: Float
        +min_lr: Float
        +warmup_lr: Float
        +warmup_steps: Int
        +decay_rate: Float
        +decay_steps: List
        +step()
        +get_lr()
    }
    
    LRScheduler <|-- LinearWarmupCosineLRScheduler
    LRScheduler <|-- LinearWarmupStepLRScheduler
```

Sources: [lavis/common/optims.py:20-23]()

Common scheduler configurations include:

- **linear_warmup_cosine_lr**: Gradually increases learning rate during warmup phase, then decreases following a cosine curve
- **linear_warmup_step_lr**: Gradually increases learning rate during warmup, then decreases at specific steps

## Distributed Training

LAVIS supports distributed training across multiple GPUs and nodes:

```mermaid
flowchart TD
    subgraph "Distributed Setup"
        init_distributed["init_distributed_mode()"]
        init_distributed --> dist_backend["Set Backend (NCCL/GLOO)"]
        init_distributed --> init_process_group["Initialize Process Group"]
        init_distributed --> set_device["Set GPU Device"]
    end
    
    subgraph "Distributed Data Loading"
        datasets["Datasets"] --> samplers["Distributed Samplers"]
        samplers --> dataloader["DataLoader"]
    end
    
    subgraph "Model Distribution"
        model["Model"] --> ddp["DistributedDataParallel Wrapper"]
        ddp --> sync["Gradient Synchronization"]
    end
    
    init_distributed --> datasets
    init_distributed --> model
```

Sources: [lavis/common/dist_utils.py](), [train.py:83]()

Distributed training features:

1. Automatically detects available GPUs and initializes process groups
2. Uses distributed samplers to ensure data is properly sharded across GPUs
3. Wraps models in DistributedDataParallel for gradient synchronization
4. Supports both single-node multi-GPU and multi-node training

## Example Training Command

To train a model using the LAVIS training pipeline, you can use the following command:

```bash
python -m torch.distributed.run --nproc_per_node=16 train.py --cfg-path lavis/projects/blip2/train/pretrain_stage1.yaml
```

This command starts distributed training with 16 GPUs using the specified configuration file.

Sources: [run_scripts/blip2/train/pretrain_stage1.sh:1]()

## Training Configuration Examples

Here are some examples of different training configurations for various models and tasks:

| Model | Task | Configuration File |
|-------|------|-------------------|
| BLIP2 | Pretraining (Stage 1) | `lavis/projects/blip2/train/pretrain_stage1.yaml` |
| BLIP2 | Pretraining (Stage 2) | `lavis/projects/blip2/train/pretrain_stage2.yaml` |
| BLIP2 | Image Captioning | `lavis/projects/blip2/train/caption_coco_ft.yaml` |
| ALBEF | Visual Question Answering | `lavis/projects/albef/train/vqa_ft.yaml` |
| ALBEF | Image-Text Retrieval | `lavis/projects/albef/train/ret_coco_ft.yaml` |
| ALBEF | NLVR (Natural Language for Visual Reasoning) | `lavis/projects/albef/train/nlvr_ft.yaml` |

Sources: [lavis/projects/blip2/train/pretrain_stage1.yaml:1-64](), [lavis/projects/blip2/train/pretrain_stage2.yaml:1-66](), [lavis/projects/blip2/train/caption_coco_ft.yaml:1-66](), [lavis/projects/albef/train/vqa_ft.yaml:1-70](), [lavis/projects/albef/train/ret_coco_ft.yaml:1-63](), [lavis/projects/albef/train/nlvr_ft.yaml:1-56]()

## Summary

The LAVIS training pipeline provides a flexible and powerful system for training vision-language models. Through its modular design and comprehensive configuration system, it supports a wide range of models, tasks, and training scenarios. The key components of the pipeline work together to handle the complexities of modern deep learning training, including distributed computation, data processing, and optimization strategies.

---

# Page: Tasks and Evaluation

# Tasks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/common/config.py](lavis/common/config.py)
- [lavis/configs/models/albef_pretrain_base.yaml](lavis/configs/models/albef_pretrain_base.yaml)
- [lavis/models/base_model.py](lavis/models/base_model.py)
- [lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml](lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml)
- [lavis/runners/runner_base.py](lavis/runners/runner_base.py)
- [lavis/runners/runner_iter.py](lavis/runners/runner_iter.py)
- [lavis/tasks/__init__.py](lavis/tasks/__init__.py)
- [lavis/tasks/base_task.py](lavis/tasks/base_task.py)
- [lavis/tasks/multimodal_classification.py](lavis/tasks/multimodal_classification.py)
- [lavis/tasks/vqa.py](lavis/tasks/vqa.py)
- [run_scripts/blip2/eval/eval_gqa_zeroshot_flant5xl.sh](run_scripts/blip2/eval/eval_gqa_zeroshot_flant5xl.sh)

</details>



This document describes the task system and evaluation processes in LAVIS. It explains how tasks are defined, how models are evaluated on these tasks, and how metrics are calculated and reported.

For information about the training pipeline, see [Training Pipeline](#6.2). For runner system details, see [Runner System](#6.1).

## Overview of Tasks and Evaluation

The LAVIS framework organizes vision-language capabilities around specific tasks such as Visual Question Answering (VQA), image captioning, and retrieval. Each task is associated with:

1. **Task-specific model interfaces** - Defines how models interact with that task
2. **Training procedures** - How models are trained for that task
3. **Evaluation methodologies** - How performance is measured
4. **Metrics** - Standardized measurement of model performance

```mermaid
flowchart TD
    classDef base fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef task fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px

    User["User/Application"] --> Runner["Runner System"]
    Runner --> Task["Task System"]
    
    Task --> TaskTypes["Task Types"]
    Task --> Evaluation["Evaluation System"]
    
    TaskTypes --> VQA["VQATask"]
    TaskTypes --> Caption["CaptionTask"]
    TaskTypes --> Retrieval["RetrievalTask"]
    TaskTypes --> Classification["MultimodalClassificationTask"]
    TaskTypes --> Others["Other Tasks..."]
    
    Evaluation --> ValidStep["valid_step()"]
    Evaluation --> EvalProcess["evaluation()"]
    Evaluation --> Metrics["after_evaluation()"]
    
    ValidStep --> Model["Model Prediction"]
    EvalProcess --> Results["Evaluation Results"]
    Metrics --> MetricsComp["Metrics Computation"]
    
    Model --> Results
    Results --> MetricsComp
    
    class Task,Evaluation,TaskTypes base
    class VQA,Caption,Retrieval,Classification,Others task
    class ValidStep,EvalProcess,Metrics,Model,Results,MetricsComp component
```

Sources: [lavis/tasks/base_task.py:19-104](). [lavis/runners/runner_base.py:463-497](). [lavis/tasks/__init__.py:1-48]().

## Task System Architecture

Tasks in LAVIS follow a hierarchical design with `BaseTask` as the parent class that defines common interfaces. Each specialized task (like VQA, captioning) extends this base class and implements task-specific logic.

```mermaid
classDiagram
    BaseTask <|-- VQATask
    BaseTask <|-- CaptionTask
    BaseTask <|-- RetrievalTask
    BaseTask <|-- MultimodalClassificationTask
    BaseTask <|-- ImageTextPretrainTask
    BaseTask <|-- DialogueTask
    BaseTask <|-- TextToImageGenerationTask
    
    VQATask <|-- GQATask
    VQATask <|-- AOKVQATask
    VQATask <|-- DisCRNTask
    VQATask <|-- VQARCTask
    
    class BaseTask {
        +setup_task(cfg)
        +build_model(cfg)
        +build_datasets(cfg)
        +train_step(model, samples)
        +valid_step(model, samples)
        +before_training(model, dataset)
        +before_evaluation(model, dataset)
        +after_evaluation(**kwargs)
        +evaluation(model, data_loader)
        +train_epoch(epoch, model, data_loader, optimizer, lr_scheduler...)
    }
    
    class VQATask {
        +num_beams
        +max_len
        +min_len
        +evaluate
        +inference_method
        +answer_list
        +valid_step(model, samples)
        +after_evaluation(val_result, split_name)
        +_report_metrics(result_file, split)
    }
    
    class MultimodalClassificationTask {
        +max_len
        +min_len
        +length_penalty
        +segments
        +valid_step(model, samples)
        +after_evaluation(val_result, split_name, epoch)
        +_report_metrics(eval_result_file, split_name)
    }
```

Sources: [lavis/tasks/base_task.py:19-104](). [lavis/tasks/vqa.py:22-237](). [lavis/tasks/multimodal_classification.py:20-134](). [lavis/tasks/__init__.py:1-48]().

## Task Configuration and Registration

Tasks in LAVIS use a registry system for dynamic loading and configuration. Tasks are registered using the `@registry.register_task` decorator and configured using YAML configuration files.

```mermaid
flowchart TD
    Config["Config YAML"] --> |"load_config"| RunConfig["Run Configuration"]
    RunConfig --> |"task: 'vqa'"| TaskSetup["setup_task()"]
    
    TaskSetup --> |"registry.get_task_class()"| Registry["Task Registry"]
    Registry --> |"get registered class"| TaskClass["Task Class (e.g. VQATask)"]
    
    TaskClass --> |"setup_task(cfg)"| TaskInstance["Task Instance"]
    
    TaskInstance --> |"build_datasets(cfg)"| Datasets["Task Datasets"]
    TaskInstance --> |"build_model(cfg)"| Model["Task Model"]
    
    RunConfig --> |"configure"| TaskInstance
```

Sources: [lavis/tasks/__init__.py:22-29](). [lavis/common/config.py:16-167](). [lavis/tasks/vqa.py:59-93]().

## The Evaluation Process

Evaluation in LAVIS follows a structured process managed by the runner system but implemented by each task. The diagram below illustrates how a model is evaluated on a specific task.

```mermaid
sequenceDiagram
    participant Runner as RunnerBase
    participant Task as Task Instance
    participant Model as Model
    participant DataLoader as DataLoader
    
    Runner->>Runner: evaluate() or eval_epoch()
    Runner->>Model: model.eval()
    Runner->>Task: before_evaluation(model, dataset)
    Runner->>Task: evaluation(model, data_loader)
    
    loop For each batch
        Task->>DataLoader: get next batch
        Task->>Task: prepare_sample(samples)
        Task->>Task: valid_step(model, samples)
        Task->>Model: model.predict_answers() or equivalent
        Model-->>Task: predictions
        Task->>Task: format results
    end
    
    Task-->>Runner: evaluation results
    Runner->>Task: after_evaluation(val_result, split_name, epoch)
    Task->>Task: save_result(result_dir, filename)
    Task->>Task: _report_metrics(result_file, split)
    Task-->>Runner: metrics
    Runner->>Runner: log_stats(metrics, split_name)
```

Sources: [lavis/runners/runner_base.py:463-497](). [lavis/tasks/base_task.py:85-102](). [lavis/tasks/vqa.py:132-153]().

## Task-Specific Evaluation Implementations

Different tasks implement their own evaluation logic through the following key methods:

1. **`valid_step(model, samples)`**: Performs a forward pass with the model on a batch of validation data
2. **`evaluation(model, data_loader)`**: Applies valid_step to all batches in the data loader
3. **`after_evaluation(val_result, split_name, ...)`**: Processes the evaluation results and computes metrics
4. **`_report_metrics(result_file, split)`**: Task-specific logic to calculate metrics from results

### Visual Question Answering Evaluation

For VQA tasks, evaluation typically consists of:
1. Generating or ranking answers
2. Comparing to ground truth answers 
3. Computing accuracy with special handling for multiple valid answers

```python
# Simplified VQA evaluation flow
def valid_step(model, samples):
    answers = model.predict_answers(
        samples=samples,
        answer_list=self.answer_list,
        inference_method=self.inference_method,
        num_beams=self.num_beams,
        max_len=self.max_len,
        min_len=self.min_len,
    )
    
    # Collect predicted answers and question IDs
    pred_qa_pairs = []
    for answer, ques_id in zip(answers, samples["question_id"]):
        pred_qa_pairs.append({"question_id": ques_id, "answer": answer})
    
    return pred_qa_pairs

def _report_metrics(result_file, split):
    # Use VQA evaluation tools to compute accuracy
    vqa = VQA(self.anno_files[split], self.ques_files[split])
    vqa_result = vqa.loadRes(resFile=result_file, quesFile=self.ques_files[split])
    vqa_scorer = VQAEval(vqa, vqa_result, n=2)
    vqa_scorer.evaluate()
    
    # Extract metrics
    overall_acc = vqa_scorer.accuracy["overall"]
    metrics = {"agg_metrics": overall_acc}
    
    return metrics
```

Sources: [lavis/tasks/vqa.py:132-202](). [lavis/tasks/vqa.py:365-407]().

### Classification Evaluation

For classification tasks, evaluation focuses on:
1. Getting model predictions
2. Computing accuracy compared to ground truth labels

```python
# Simplified classification evaluation flow
def valid_step(model, samples):
    outputs = model.predict(samples)
    predictions = outputs["predictions"].max(1)[1].cpu().numpy()
    targets = outputs["targets"].cpu().numpy()
    
    results = []
    for pred, tgt, index in zip(predictions, targets, samples["instance_id"]):
        results.append({
            "instance_id": index,
            "prediction": pred.item(),
            "target": tgt.item(),
        })
    
    return results

def _report_metrics(eval_result_file, split_name):
    results = json.load(open(eval_result_file))
    predictions = np.array([res["prediction"] for res in results])
    targets = np.array([res["target"] for res in results])
    
    accuracy = (targets == predictions).sum() / targets.shape[0]
    metrics = {"agg_metrics": accuracy, "acc": accuracy}
    
    return metrics
```

Sources: [lavis/tasks/multimodal_classification.py:50-133]().

## Available Tasks and Their Metrics

The following table summarizes the available tasks and their evaluation metrics:

| Task Type | Class Name | Primary Metrics | Other Metrics |
|-----------|------------|----------------|---------------|
| Visual Question Answering | `VQATask` | VQA Accuracy (overall) | Accuracy by answer type |
| GQA | `GQATask` | Accuracy | - |
| A-OKVQA | `AOKVQATask` | Accuracy | - |
| Video QA | `DisCRNTask` | Accuracy | - |
| Image-Text Retrieval | `RetrievalTask` | Recall@K, mAP | - |
| Image Captioning | `CaptionTask` | CIDEr, BLEU, METEOR | - |
| Multimodal Classification | `MultimodalClassificationTask` | Accuracy | - |
| Text-to-Image Generation | `TextToImageGenerationTask` | FID, IS | - |
| Dialogue | `DialogueTask` | Various | - |

Sources: [lavis/tasks/__init__.py:32-48](). [lavis/tasks/vqa.py:154-202](). [lavis/tasks/multimodal_classification.py:101-133]().

## Evaluation Configuration

Evaluation is configured through YAML files. A typical evaluation configuration specifies:

1. The model architecture and type
2. Dataset configuration
3. Task-specific parameters
4. Evaluation settings (batch size, devices, etc.)

Example VQA evaluation configuration:

```yaml
model:
  arch: blip2_t5
  model_type: pretrain_flant5xl
  use_grad_checkpoint: False

datasets:
  gqa:
    type: balanced_testdev
    vis_processor:
      eval:
        name: "blip_image_eval"
        image_size: 224
    text_processor:
      eval:
        name: "blip_question"

run:
  task: gqa
  batch_size_eval: 64
  num_workers: 4

  # inference-specific
  max_len: 10
  min_len: 1
  num_beams: 5
  inference_method: "generate"
  prompt: "Question: {} Short answer:"

  seed: 42
  output_dir: "output/BLIP2/GQA"
  evaluate: True
  test_splits: ["val"]

  # distribution-specific
  device: "cuda"
  world_size: 1
  dist_url: "env://"
  distributed: True
```

Sources: [lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml:1-51](). [lavis/common/config.py:16-167]().

## Integration with the Runner System

The evaluation process is integrated with the Runner system which orchestrates training and evaluation cycles. The runner handles:

1. Loading model, dataset, and task instances
2. Setting up distributed evaluation when available
3. Managing checkpoint loading (best or specific epoch)
4. Logging evaluation results

```mermaid
flowchart TD
    RunnerBase["RunnerBase"] --> |"train()"| TrainLoop["Training Loop"]
    RunnerBase --> |"evaluate()"| EvalLoop["Evaluation Loop"]
    
    TrainLoop --> |"eval_epoch() at intervals"| EvalLoop
    TrainLoop --> |"final evaluation"| EvalLoop
    
    EvalLoop --> |"eval_epoch(split_name, cur_epoch)"| ModelSetup["Setup Model for Evaluation"]
    ModelSetup --> |"model.eval()"| TaskEval["Task Evaluation"]
    
    TaskEval --> |"before_evaluation()"| BeforeEval["Task-specific preparation"]
    BeforeEval --> |"evaluation()"| EvalProcess["Evaluate on data loader"]
    EvalProcess --> |"after_evaluation()"| AfterEval["Calculate metrics"]
    
    AfterEval --> |"metrics"| ResultLog["Log results"]
    ResultLog --> |"Save best checkpoint"| CheckpointSave["checkpoint_best.pth"]
```

Sources: [lavis/runners/runner_base.py:363-446](). [lavis/runners/runner_iter.py:126-144]().

## Key Components and Interfaces

The task and evaluation system revolves around these key interfaces:

### BaseTask Methods

| Method | Purpose |
|--------|---------|
| `setup_task(cfg)` | Class method to create task instance from config |
| `build_model(cfg)` | Build model from config |
| `build_datasets(cfg)` | Build datasets for this task |
| `train_step(model, samples)` | Execute training step |
| `valid_step(model, samples)` | Execute validation/testing step |
| `before_evaluation(model, dataset)` | Prepare model for evaluation |
| `after_evaluation(val_result, split_name, ...)` | Process results and compute metrics |
| `evaluation(model, data_loader)` | Run evaluation loop |

Sources: [lavis/tasks/base_task.py:19-104]().

### RunnerBase Evaluation Methods

| Method | Purpose |
|--------|---------|
| `evaluate(cur_epoch, skip_reload)` | Evaluate on test splits |
| `eval_epoch(split_name, cur_epoch, skip_reload)` | Evaluate for one epoch on a specific split |
| `_reload_best_model(model)` | Load the best checkpoint for evaluation |

Sources: [lavis/runners/runner_base.py:436-497]().

## Notes on Distributed Evaluation

LAVIS supports distributed evaluation for faster processing on multiple GPUs. Key components of distributed evaluation:

1. Results from each process are saved separately
2. The main process aggregates results for metric calculation
3. Distributed sampler can be optionally used for evaluation

```python
# Save results from each process and aggregate in main process
@staticmethod
def save_result(result, result_dir, filename, remove_duplicate=""):
    result_file = os.path.join(result_dir, "%s_rank%d.json" % (filename, get_rank()))
    final_result_file = os.path.join(result_dir, "%s.json" % filename)
    
    json.dump(result, open(result_file, "w"))
    
    # Wait for all processes to finish
    if is_dist_avail_and_initialized():
        dist.barrier()
    
    # Main process aggregates results
    if is_main_process():
        # Combine results from all processes
        result = []
        for rank in range(get_world_size()):
            result_file = os.path.join(result_dir, "%s_rank%d.json" % (filename, rank))
            res = json.load(open(result_file, "r"))
            result += res
            
        # Remove duplicates if needed
        if remove_duplicate:
            # Deduplication logic
            pass
            
        json.dump(result, open(final_result_file, "w"))
    
    return final_result_file
```

Sources: [lavis/tasks/base_task.py:256-294](). [lavis/runners/runner_base.py:532-544]().

## Best Practices for Implementing New Evaluation Tasks

When implementing a new task, follow these practices:

1. Inherit from `BaseTask` and implement required methods
2. Register the task using `@registry.register_task("your_task_name")`
3. Implement a proper `valid_step` method that returns well-formatted results
4. Implement `_report_metrics` to calculate task-specific metrics
5. Use `agg_metrics` as the main metric for checkpoint selection

Sources: [lavis/tasks/vqa.py:22-34](). [lavis/tasks/multimodal_classification.py:20-34]().

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [lavis/configs/models/img2prompt-vqa/img2prompt_vqa_base.yaml](lavis/configs/models/img2prompt-vqa/img2prompt_vqa_base.yaml)
- [lavis/configs/models/pnp-vqa/pnp_vqa_3b.yaml](lavis/configs/models/pnp-vqa/pnp_vqa_3b.yaml)
- [lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml](lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml)
- [lavis/configs/models/pnp-vqa/pnp_vqa_large.yaml](lavis/configs/models/pnp-vqa/pnp_vqa_large.yaml)
- [lavis/models/blip_models/blip_image_text_matching.py](lavis/models/blip_models/blip_image_text_matching.py)
- [lavis/models/img2prompt_models/__init__.py](lavis/models/img2prompt_models/__init__.py)
- [projects/img2prompt-vqa/README.md](projects/img2prompt-vqa/README.md)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



This page provides an overview of the practical applications and specialized frameworks built with LAVIS. It covers core vision-language capabilities, specialized applications, and the workflows for using these applications. For information on model architectures, see [Models](#4), and for information on training procedures, see [Training and Evaluation](#6).

## Core Vision-Language Applications

LAVIS supports a wide variety of language-vision intelligence applications through its unified and modular interface. Here are the key applications that can be implemented using the core models in LAVIS:

### Image Captioning

Image captioning involves generating natural language descriptions for images. In LAVIS, this is primarily supported by BLIP models.

```python
from lavis.models import load_model_and_preprocess
import torch
from PIL import Image

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model, vis_processors, _ = load_model_and_preprocess(
    name="blip_caption", model_type="base_coco", is_eval=True, device=device
)

raw_image = Image.open("path/to/image.jpg").convert("RGB")
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)

# Generate caption
caption = model.generate({"image": image})
print(caption)
```

Sources: [README.md:202-219]()

### Visual Question Answering (VQA)

VQA involves answering natural language questions about an image. LAVIS provides multiple models and approaches for this task.

```python
from lavis.models import load_model_and_preprocess

model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_vqa", model_type="vqav2", is_eval=True, device=device
)

question = "What is shown in the image?"
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
question = txt_processors["eval"](question)

answer = model.predict_answers(
    samples={"image": image, "text_input": question},
    inference_method="generate"
)
print(answer)
```

Sources: [README.md:221-235]()

### Multimodal Feature Extraction

LAVIS provides a unified interface for extracting features from different modalities, which can be used for downstream tasks like retrieval or classification.

```python
from lavis.models import load_model_and_preprocess

model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_feature_extractor", model_type="base", is_eval=True, device=device
)

caption = "a large fountain spewing water into the air"
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
text_input = txt_processors["eval"](caption)
sample = {"image": image, "text_input": [text_input]}

features_multimodal = model.extract_features(sample)
features_image = model.extract_features(sample, mode="image")
features_text = model.extract_features(sample, mode="text")
```

Sources: [README.md:237-272](), [docs/getting_started.rst:175-234]()

### Image-Text and Text-Image Retrieval

Retrieval tasks involve finding the most relevant image for a given text query (text-to-image retrieval) or finding the most relevant text for a given image (image-to-text retrieval).

```mermaid
flowchart TD
    subgraph "LAVIS Core Tasks"
        Captioning["Image Captioning"]
        VQA["Visual Question Answering"]
        Retrieval["Image-Text Retrieval"]
        FeatureExtraction["Feature Extraction"]
        Classification["Multimodal Classification"]
        NLVR["Natural Language Visual Reasoning"]
        VE["Visual Entailment"]
        VideoTasks["Video-related Tasks"]
    end

    subgraph "Models"
        BLIP["BLIP Models"]
        BLIP2["BLIP2 Models"]
        ALBEF["ALBEF Models"]
        CLIP["CLIP Models"]
        ALPRO["ALPRO Models"]
    end

    BLIP --> Captioning
    BLIP --> VQA
    BLIP --> Retrieval
    BLIP --> FeatureExtraction
    BLIP --> Classification
    BLIP --> NLVR
    
    BLIP2 --> Captioning
    BLIP2 --> VQA
    BLIP2 --> Retrieval
    BLIP2 --> FeatureExtraction
    
    ALBEF --> VQA
    ALBEF --> Retrieval
    ALBEF --> FeatureExtraction
    ALBEF --> NLVR
    ALBEF --> VE
    
    CLIP --> Retrieval
    CLIP --> Classification
    CLIP --> FeatureExtraction
    
    ALPRO --> VideoTasks
```

**Diagram: Core LAVIS Tasks and Models**

Sources: [README.md:92-135]()

## Specialized Applications

LAVIS includes several specialized applications and frameworks built on top of the core models, designed to address specific challenges or unlock new capabilities.

### Zero-shot Visual Question Answering

#### PNP-VQA (Plug-and-Play VQA)

PNP-VQA is a modular zero-shot VQA framework that requires no training of pre-trained language models (PLMs). It achieves state-of-the-art zero-shot VQA performance by leveraging existing models in a plug-and-play manner.

```mermaid
flowchart TD
    subgraph "PNP-VQA Framework"
        Image["Input Image"]
        Question["Input Question"]
        
        subgraph "Image Captioning Model"
            BlipCaption["BLIP Caption Model"]
        end
        
        subgraph "Image-Question Matching"
            BlipITM["BLIP ITM Model"]
        end
        
        subgraph "Question Answering Model"
            UnifiedQA["UnifiedQA-v2 Model"]
        end
        
        Image --> BlipCaption
        BlipCaption --> Captions["Generated Captions"]
        
        Image --> BlipITM
        Question --> BlipITM
        BlipITM --> Relevance["Relevance Scores"]
        
        Captions --> TextualContext["Textual Context"]
        Relevance --> TextualContext
        
        Question --> UnifiedQA
        TextualContext --> UnifiedQA
        UnifiedQA --> Answer["Final Answer"]
    end
```

**Diagram: PNP-VQA Architecture**

Sources: [README.md:43-47](), [lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml:1-60](), [lavis/configs/models/pnp-vqa/pnp_vqa_3b.yaml:1-61](), [lavis/configs/models/pnp-vqa/pnp_vqa_large.yaml:1-61]()

#### Img2LLM-VQA

Img2LLM-VQA (previously Img2Prompt-VQA) enables off-the-shelf use of Large Language Models (LLMs) for visual question answering. It surpasses Flamingo on zero-shot VQA on VQAv2 without requiring end-to-end training.

```mermaid
flowchart TD
    subgraph "Img2LLM-VQA Pipeline"
        Image["Input Image"]
        Question["Input Question"]
        
        subgraph "Image Captioning"
            BlipCap["BLIP Caption"]
        end
        
        subgraph "Image-Question Matching"
            BlipITM["BLIP ITM"]
        end
        
        subgraph "Question Generation"
            T5["T5 Model"]
        end
        
        Image --> BlipCap
        BlipCap --> Captions["Generated Captions"]
        
        Image --> BlipITM
        Question --> BlipITM
        BlipITM --> RelevanceScores["Relevance Scores"]
        
        Image --> T5
        Question --> T5
        T5 --> GeneratedQuestions["Generated Questions"]
        
        Captions --> PromptConstruction["Prompt Construction"]
        RelevanceScores --> PromptConstruction
        GeneratedQuestions --> PromptConstruction
        
        PromptConstruction --> LLM["Large Language Model"]
        LLM --> Answer["Final Answer"]
    end
```

**Diagram: Img2LLM-VQA Architecture**

Sources: [README.md:43-45](), [projects/img2prompt-vqa/README.md:1-16](), [lavis/configs/models/img2prompt-vqa/img2prompt_vqa_base.yaml:1-60]()

### Instruction-Tuned Vision-Language Models

#### InstructBLIP

InstructBLIP is a vision-language instruction-tuning framework using BLIP-2 models, achieving state-of-the-art zero-shot generalization performance on a wide range of vision-language tasks.

```python
from lavis.models import load_model_and_preprocess

# Load InstructBLIP model
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip2_vicuna_instruct", model_type="vicuna7b", is_eval=True, device=device
)

# Process image and text
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
instruction = "Describe this image in detail."
prompt = txt_processors["eval"](instruction)

# Generate response
response = model.generate({"image": image, "text_input": prompt})
print(response)
```

Sources: [README.md:36-38]()

#### X-InstructBLIP

X-InstructBLIP is a cross-modality framework built atop frozen LLMs that allows the integration of various modalities (image, video, audio, 3D) without extensive modality-specific customization.

```mermaid
flowchart TD
    subgraph "X-InstructBLIP Framework"
        InputContent["Input Content (Image/Video/Audio/3D)"]
        Instruction["User Instruction"]
        
        subgraph "Modality Encoders"
            ImageEncoder["Image Encoder (EVA-CLIP ViT)"]
            VideoEncoder["Video Encoder"]
            AudioEncoder["Audio Encoder (BEATs)"]
            PCEncoder["3D Point Cloud Encoder"]
        end
        
        subgraph "Modality-Specific Q-Formers"
            ImageQFormer["Image Q-Former"]
            VideoQFormer["Video Q-Former"]
            AudioQFormer["Audio Q-Former"]
            PCQFormer["3D Q-Former"]
        end
        
        InputContent --> |"Modality Detection"| ModalityRouter["Modality Router"]
        ModalityRouter --> ImageEncoder
        ModalityRouter --> VideoEncoder
        ModalityRouter --> AudioEncoder
        ModalityRouter --> PCEncoder
        
        ImageEncoder --> ImageQFormer
        VideoEncoder --> VideoQFormer
        AudioEncoder --> AudioQFormer
        PCEncoder --> PCQFormer
        
        ImageQFormer --> Projection["LLM Projection Layers"]
        VideoQFormer --> Projection
        AudioQFormer --> Projection
        PCQFormer --> Projection
        
        Instruction --> LLM["Large Language Model (Vicuna)"]
        Projection --> LLM
        
        LLM --> Response["Generated Response"]
    end
```

**Diagram: X-InstructBLIP Architecture**

Sources: [README.md:30-32](), [projects/xinstructblip/README.md:1-259]()

### Text-to-Image Generation

#### BLIP-Diffusion

BLIP-Diffusion is a text-to-image generation model that can be trained 20x faster than DreamBooth. It also facilitates zero-shot subject-driven generation and editing.

```python
from lavis.models import load_model_and_preprocess

# Load BLIP-Diffusion model
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip_diffusion", model_type="base", is_eval=True, device=device
)

# Define subject and text prompt
subject_name = "V*"
text_prompt = f"a {subject_name} robot on the beach"

# Process reference image (optional)
if reference_image:
    reference_image = vis_processors["eval"](reference_image).unsqueeze(0).to(device)

# Generate image
generated_image = model.generate(
    {"text_input": text_prompt, "reference_image": reference_image}
)
```

Sources: [README.md:33-35]()

## Application Workflows

### General Application Workflow

The following diagram illustrates the general workflow for using LAVIS for vision-language applications:

```mermaid
flowchart TD
    subgraph "User Application"
        RawData["Raw Data (Images/Text)"]
        LoadModel["Load Models and Preprocessors"]
        Preprocess["Preprocess Data"]
        Inference["Run Inference"]
        Results["Process Results"]
    end
    
    subgraph "LAVIS Framework"
        ModelRegistry["Model Registry"]
        PreprocessorRegistry["Preprocessor Registry"]
        ModelImplementations["Model Implementations"]
        DefaultConfigs["Default Configurations"]
    end
    
    subgraph "Selected Application"
        Captioning["Image Captioning"]
        VQA["Visual Question Answering"]
        Retrieval["Image-Text Retrieval"]
        FeatureExt["Feature Extraction"]
        ZeroShotVQA["Zero-shot VQA (PNP/Img2LLM)"]
        InstructionVL["Instruction-based VL (InstructBLIP)"]
        CrossModality["Cross-modal Reasoning (X-InstructBLIP)"]
        ImageGen["Image Generation (BLIP-Diffusion)"]
    end
    
    RawData --> LoadModel
    LoadModel --> ModelRegistry
    ModelRegistry --> ModelImplementations
    ModelRegistry --> DefaultConfigs
    
    LoadModel --> PreprocessorRegistry
    LoadModel --> Preprocess
    
    Preprocess --> Inference
    Inference --> Results
    
    Inference --> Captioning
    Inference --> VQA
    Inference --> Retrieval
    Inference --> FeatureExt
    Inference --> ZeroShotVQA
    Inference --> InstructionVL
    Inference --> CrossModality
    Inference --> ImageGen
```

**Diagram: General Workflow for LAVIS Applications**

Sources: [README.md:159-235](), [docs/getting_started.rst:91-234]()

## Jupyter Notebook Examples

LAVIS provides various Jupyter notebook examples to demonstrate the applications:

- [Image Captioning](https://github.com/salesforce/LAVIS/tree/main/examples/blip_caption.ipynb)
- [Feature Extraction](https://github.com/salesforce/LAVIS/tree/main/examples/blip_feature_extraction.ipynb)
- [Visual Question Answering](https://github.com/salesforce/LAVIS/tree/main/examples/vqa.ipynb)
- [GradCAM Visualization](https://github.com/salesforce/LAVIS/tree/main/examples/gradcam.ipynb)
- [Zero-shot Classification](https://github.com/salesforce/LAVIS/tree/main/examples/clip_zero_shot_classification.ipynb)
- [InstructBLIP](https://github.com/salesforce/LAVIS/tree/main/examples/blip2_instructed_generation.ipynb)
- [PNP-VQA](https://github.com/salesforce/LAVIS/blob/main/projects/pnp-vqa/pnp_vqa.ipynb)
- [Img2LLM-VQA](https://github.com/salesforce/LAVIS/blob/main/projects/img2llm-vqa/img2llm_vqa.ipynb)
- [X-InstructBLIP](https://github.com/salesforce/LAVIS/blob/main/projects/xinstructblip/demo/run_demo.ipynb)

Sources: [README.md:306-308]()

## Benchmarks and Evaluation

LAVIS provides scripts for evaluating models on various tasks. For details on performance benchmarks across different applications, refer to the [Benchmark](#5.1) page or run the evaluation scripts provided in the repository.

Sources: [docs/benchmark.rst:1-348]()

---

# Page: Visual Question Answering

# Visual Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lavis/configs/models/albef_pretrain_base.yaml](lavis/configs/models/albef_pretrain_base.yaml)
- [lavis/configs/models/img2prompt-vqa/img2prompt_vqa_base.yaml](lavis/configs/models/img2prompt-vqa/img2prompt_vqa_base.yaml)
- [lavis/configs/models/pnp-vqa/pnp_vqa_3b.yaml](lavis/configs/models/pnp-vqa/pnp_vqa_3b.yaml)
- [lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml](lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml)
- [lavis/configs/models/pnp-vqa/pnp_vqa_large.yaml](lavis/configs/models/pnp-vqa/pnp_vqa_large.yaml)
- [lavis/models/blip_models/blip_image_text_matching.py](lavis/models/blip_models/blip_image_text_matching.py)
- [lavis/models/img2prompt_models/__init__.py](lavis/models/img2prompt_models/__init__.py)
- [lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml](lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml)
- [lavis/tasks/__init__.py](lavis/tasks/__init__.py)
- [projects/img2prompt-vqa/README.md](projects/img2prompt-vqa/README.md)
- [run_scripts/blip2/eval/eval_gqa_zeroshot_flant5xl.sh](run_scripts/blip2/eval/eval_gqa_zeroshot_flant5xl.sh)

</details>



## Purpose and Scope

This document provides a comprehensive guide to Visual Question Answering (VQA) capabilities in LAVIS. VQA is a multimodal task where a model answers natural language questions about an image. This page covers VQA model architectures, supported datasets, training procedures, and inference examples in LAVIS. For instruction-tuned BLIP models specifically designed for VQA, see [InstructBLIP and X-InstructBLIP](#7.2).

## Overview of Visual Question Answering in LAVIS

Visual Question Answering in LAVIS encompasses various approaches from fine-tuned models to zero-shot methods. LAVIS provides implementations of several state-of-the-art VQA architectures, including BLIP, BLIP2, PnP-VQA, and Img2LLM-VQA (formerly Img2Prompt-VQA).

```mermaid
graph TD
    subgraph "VQA System in LAVIS"
        VQAModels["VQA Models"] --> BLIP["BLIP VQA"]
        VQAModels --> BLIP2["BLIP2 VQA"]
        VQAModels --> PnP["PnP-VQA"]
        VQAModels --> Img2LLM["Img2LLM-VQA"]
        
        VQATasks["VQA Tasks"] --> VQATask["VQATask"]
        VQATasks --> GQATask["GQATask"]
        VQATasks --> AOKVQATask["AOKVQATask"]
        VQATasks --> DisCRNTask["DisCRNTask"]
        
        Datasets --> VQADataset["VQA Dataset"]
        Datasets --> GQADataset["GQA Dataset"]
        Datasets --> AOKVQADataset["AOKVQA Dataset"]
        
        VQAModels --> VQATasks
        Datasets --> VQATasks
    end
```

Sources: [lavis/tasks/__init__.py:16-16](), [projects/img2prompt-vqa/README.md:1-16]()

## VQA Tasks

LAVIS implements several task-specific classes for VQA variants:

| Task Class | Description | Dataset |
|------------|-------------|---------|
| `VQATask` | Standard VQA task | VQA v2 |
| `GQATask` | Compositional question answering | GQA |
| `AOKVQATask` | Knowledge-based VQA | A-OK VQA |
| `DisCRNTask` | Discriminative reasoning | DisCRN benchmark |

These task classes inherit from `BaseTask` and define the logic for training, evaluation, metrics computation, and data handling specific to each VQA variant.

Sources: [lavis/tasks/__init__.py:16-16]()

## Architecture of VQA Models

VQA models in LAVIS generally follow a multimodal architecture that combines image understanding with question comprehension.

### Core Components

```mermaid
graph TD
    subgraph "VQA Model Architecture"
        Input["Input"] --> ImageInput["Image Input"]
        Input --> QuestionInput["Question Input"]
        
        ImageInput --> VisualProcessor["Visual Processor"]
        QuestionInput --> TextProcessor["Text Processor"]
        
        VisualProcessor --> VisualEncoder["Visual Encoder (ViT)"]
        TextProcessor --> TextEncoder["Text Encoder (BERT/T5)"]
        
        VisualEncoder --> CrossModalFusion["Cross-Modal Fusion"]
        TextEncoder --> CrossModalFusion
        
        CrossModalFusion --> AnswerHead["Answer Prediction Head"]
        
        AnswerHead --> Output["Answer Output"]
    end
```

The key components of VQA models include:

1. **Visual Encoder**: Typically a Vision Transformer (ViT) that extracts visual features from the input image
2. **Text Encoder**: BERT-based or T5-based encoder for processing questions
3. **Cross-Modal Fusion**: Mechanisms for combining visual and textual features
4. **Answer Prediction Head**: Generates the final answer (classification or generation)

Sources: [lavis/models/blip_models/blip_image_text_matching.py:18-148](), [lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml:6-60]()

## VQA Approaches in LAVIS

LAVIS implements several approaches to VQA:

### Fine-tuned VQA Models

These models are trained specifically on VQA datasets and fine-tuned for the task:

```mermaid
graph TD
    subgraph "Fine-tuned VQA"
        ImageQuestion["Image + Question"] --> Encoder["Multimodal Encoder"]
        Encoder --> AnswerHead["Answer Classification Head"]
        AnswerHead --> PredictedAnswer["Predicted Answer"]
    end
```

### Zero-shot VQA with BLIP2

BLIP2 models can perform VQA without task-specific training by leveraging their pre-training and generative capabilities:

```mermaid
graph TD
    subgraph "Zero-shot VQA with BLIP2"
        Image["Image"] --> VisualEncoder["Visual Encoder"]
        Question["Question"] --> Qformer["Q-Former"]
        
        VisualEncoder --> Qformer
        
        Qformer --> LLM["Language Model\n(OPT/T5/Flan-T5)"]
        
        LLM --> GeneratedAnswer["Generated Answer"]
    end
```

Sources: [lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml:6-51]()

### PnP-VQA (Plug and Play)

PnP-VQA combines multiple components in a modular approach:

```mermaid
graph TD
    subgraph "PnP-VQA Architecture"
        Image["Image"] --> ITM["Image-Text Matching Model"]
        Question["Question"] --> ITM
        
        Image --> CaptionModel["Image Captioning Model"]
        
        ITM --> QAModel["Question Answering Model"]
        CaptionModel --> QAModel
        Question --> QAModel
        
        QAModel --> Answer["Generated Answer"]
    end
```

Sources: [lavis/configs/models/pnp-vqa/pnp_vqa_base.yaml:6-60](), [lavis/configs/models/pnp-vqa/pnp_vqa_large.yaml:6-61](), [lavis/configs/models/pnp-vqa/pnp_vqa_3b.yaml:6-61]()

### Img2LLM-VQA

Img2LLM-VQA (formerly Img2Prompt-VQA) converts images to textual prompts that can be processed by large language models:

```mermaid
graph TD
    subgraph "Img2LLM-VQA"
        Image["Image"] --> ITM["Image-Text Matching Model"]
        Question["Question"] --> ITM
        
        Image --> CaptionModel["Image Captioning Model"]
        
        CaptionModel --> QGenModel["Question Generation Model"]
        
        ITM --> LLM["Large Language Model"]
        QGenModel --> LLM
        Question --> LLM
        
        LLM --> Answer["Generated Answer"]
    end
```

Sources: [lavis/configs/models/img2prompt-vqa/img2prompt_vqa_base.yaml:6-59](), [projects/img2prompt-vqa/README.md:1-16]()

## Model Implementation Details

### BLIP Image-Text Matching for VQA

The BLIP Image-Text Matching (ITM) model serves as a key component in several VQA approaches. It can determine whether an image and text pair are matched:

```mermaid
classDiagram
    class BlipITM {
        +visual_encoder: VisionTransformerEncoder
        +text_encoder: XBertEncoder
        +vision_proj: Linear
        +text_proj: Linear
        +itm_head: Linear
        +forward(samples, match_head)
        +itm_rank(image_embeds, image_atts, encoder_input_ids, match_head)
    }
    
    class BlipBase {
        +init_tokenizer()
    }
    
    BlipBase <|-- BlipITM
```

The ITM model matches images with questions to determine relevance and contributes to better VQA performance.

Sources: [lavis/models/blip_models/blip_image_text_matching.py:18-148]()

## Training and Evaluation

### VQA Training

VQA models in LAVIS are trained using task-specific training loops. The process typically includes:

1. Loading the appropriate dataset (VQA v2, GQA, etc.)
2. Building the model with the correct configuration
3. Training with task-specific loss functions and metrics

### VQA Evaluation

Evaluation is typically performed using metrics like:
- Accuracy
- F1 score (for GQA)
- VQA score (for standard VQA)

Zero-shot evaluation can be performed on models like BLIP2, as shown in this example configuration:

```yaml
run:
  task: gqa
  batch_size_eval: 64
  max_len: 10
  min_len: 1
  num_beams: 5
  inference_method: "generate"
  prompt: "Question: {} Short answer:"
```

Sources: [lavis/projects/blip2/eval/gqa_zeroshot_flant5xl_eval.yaml:26-38]()

## Usage Examples

### Loading a VQA Model

Models can be loaded using the standard LAVIS model loading interface:

```python
from lavis.models import load_model_and_preprocess

# Load BLIP2 model for VQA
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip2_t5", model_type="pretrain_flant5xl", is_eval=True
)
```

### Performing Inference

```python
# Process image and question
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)
question = "What is the color of the cat in the image?"
question = txt_processors["eval"](question)

# Generate answer
answer = model.generate({"image": image, "text_input": question}, use_nucleus_sampling=False)
```

## Supported VQA Datasets

LAVIS supports several VQA datasets:

| Dataset | Description |
|---------|-------------|
| VQA v2 | The standard VQA dataset with open-ended QA pairs |
| GQA | Compositional visual question answering dataset |
| A-OK VQA | Knowledge-based VQA requiring external knowledge |
| Visual7W | Visual questions with multiple-choice answers |

## Conclusion

Visual Question Answering in LAVIS offers a comprehensive set of models and approaches for answering questions about images. From fine-tuned models to zero-shot capabilities, LAVIS provides flexible options for implementing VQA in various applications.

---

# Page: InstructBLIP and X-InstructBLIP

# InstructBLIP and X-InstructBLIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [projects/instructblip/comparison.png](projects/instructblip/comparison.png)
- [projects/instructblip/showcase.png](projects/instructblip/showcase.png)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



## Purpose and Scope

This page documents InstructBLIP and X-InstructBLIP, two advanced vision-language models in the LAVIS framework. InstructBLIP extends BLIP-2 with instruction-tuning capabilities for improved zero-shot performance across vision-language tasks. X-InstructBLIP further extends this approach to support multiple modalities (image, video, audio, 3D) and enable cross-modal reasoning.

## Model Architecture

### InstructBLIP Architecture

InstructBLIP builds upon BLIP-2 by adding instruction-tuning capabilities to enhance zero-shot generalization performance.

```mermaid
graph TD
    subgraph "InstructBLIP Architecture"
        ImgEnc["ViT Image Encoder"] --> ImgFeat[("Image Features")]
        ImgFeat --> QForm["Q-Former"]
        InstrText["Instruction Text"] --> QForm
        QForm --> QFormFeat[("Q-Former Features")]
        QFormFeat --> Proj["LLM Projector"]
        Proj --> LLMInput[("LLM Input Embeddings")]
        LLMInput --> LLM["Vicuna LLM"]
        InstrText --> TextEmb[("Text Embeddings")]
        TextEmb --> LLM
        LLM --> Output["Generated Response"]
    end
```

Key components:
1. **ViT Image Encoder**: Processes input images into feature representations
2. **Q-Former**: A Transformer-based query module that extracts task-relevant features
3. **LLM Projector**: Maps Q-Former outputs to the LLM's input embedding space
4. **Vicuna LLM**: An instruction-tuned language model that generates the final response

Sources: [README.md:36-38](), [projects/instructblip/showcase.png]()

### X-InstructBLIP Architecture

X-InstructBLIP extends InstructBLIP to handle multiple modalities with a modular architecture.

```mermaid
graph TD
    subgraph "X-InstructBLIP Architecture"
        ImgEnc["ViT Image Encoder"] --> ImgFeat[("Image Features")]
        VidEnc["Video Encoder"] --> VidFeat[("Video Features")]
        AudEnc["BEATs Audio Encoder"] --> AudFeat[("Audio Features")]
        PCEnc["Point Cloud Encoder"] --> PCFeat[("3D Features")]
        
        ImgFeat --> ImgQForm["Image Q-Former"]
        VidFeat --> VidQForm["Video Q-Former"]
        AudFeat --> AudQForm["Audio Q-Former"]
        PCFeat --> PCQForm["3D Q-Former"]
        
        ImgQForm --> ImgQFeat[("Image Q-Features")]
        VidQForm --> VidQFeat[("Video Q-Features")]
        AudQForm --> AudQFeat[("Audio Q-Features")]
        PCQForm --> PCQFeat[("3D Q-Features")]
        
        ImgQFeat --> ImgProj["Image Projector"]
        VidQFeat --> VidProj["Video Projector"]
        AudQFeat --> AudProj["Audio Projector"]
        PCQFeat --> PCProj["3D Projector"]
        
        ImgProj --> LLMIn[("LLM Input Embeddings")]
        VidProj --> LLMIn
        AudProj --> LLMIn
        PCProj --> LLMIn
        
        LLMIn --> LLM["Vicuna LLM"]
        InstrText["Instruction Text"] --> TextEmb[("Text Embeddings")]
        TextEmb --> LLM
        LLM --> Output["Generated Response"]
    end
```

X-InstructBLIP extends InstructBLIP with:

1. **Multiple Modality Encoders**:
   - **ViT Image Encoder**: For image processing
   - **Video Encoder**: For video frame sequences
   - **BEATs Audio Encoder**: For audio processing
   - **Point Cloud Encoder**: For 3D data

2. **Modality-specific Q-Formers**: Each modality has its own Q-Former for feature extraction

3. **Modality Projectors**: Each modality has a projector that maps Q-Former outputs to the LLM space

4. **Shared Vicuna LLM**: A frozen LLM that processes all modalities in a unified embedding space

Sources: [projects/xinstructblip/README.md:10-11](), [projects/xinstructblip/assets/architecture.png](), [README.md:30-32]()

## Implementation Details

### Model Class Hierarchy

The class hierarchy shows how InstructBLIP and X-InstructBLIP extend the BLIP-2 architecture:

```mermaid
classDiagram
    class BaseModel {
        +forward()
        +generate()
        +predict_answers()
    }
    
    class Blip2Base {
        +image_encoder
        +qformer
        +tokenizer
        +forward()
        +extract_features()
    }
    
    class Blip2Vicuna {
        +vicuna_model
        +llm_tokenizer
        +generate_with_vicuna()
    }
    
    class InstructBLIP {
        +qformer_text_input
        +prompt_templates
        +format_instruction()
        +process_instruction()
    }
    
    class XInstructBLIP {
        +modalities
        +video_encoder
        +audio_encoder
        +pc_encoder
        +video_qformer
        +audio_qformer
        +pc_qformer
        +process_multi_modal()
        +forward_video()
        +forward_audio()
        +forward_pc()
    }
    
    BaseModel <|-- Blip2Base
    Blip2Base <|-- Blip2Vicuna
    Blip2Vicuna <|-- InstructBLIP
    InstructBLIP <|-- XInstructBLIP
```

Sources: [README.md:36-38](), [README.md:30-32](), [projects/xinstructblip/README.md:10-11]()

### Key Configuration Parameters

Both models are configured using YAML files with parameters such as:

```yaml
# Common parameters
arch: blip2_vicuna_instruct  # or blip2_vicuna_xinstruct
model_type: vicuna7b  # or vicuna13b
load_pretrained: True
pretrained: <path_to_pretrained_model>
qformer_text_input: True
num_query_token: 32
llm_model: "/path/to/vicuna_model"
max_txt_len: 128
max_output_txt_len: 256

# X-InstructBLIP specific parameters
modalities: ["image", "video", "audio", "pc"]
freeze_image: True
freeze_video: True
freeze_audio: True
freeze_pc: True

# Encoder settings
image_encoder_kwargs: {"image_size": 224}
video_encoder_kwargs: {"video_frames": 8}
audio_encoder_kwargs: {"checkpoint_path": "/path/to/BEATs_model.pt"}
pc_encoder_kwargs: {"point_cloud_size": 8192}

# Projection settings
projection_only_audio: False
load_projection_image: True
load_projection_video: True
load_projection_audio: True
load_projection_pc: True
```

Sources: [projects/xinstructblip/README.md:70-123]()

## Using the Models

### Loading Models

```python
from lavis.models import load_model_and_preprocess, load_model

# Load InstructBLIP
model, vis_processors, txt_processors = load_model_and_preprocess(
    name="blip2_vicuna_instruct", 
    model_type="vicuna7b", 
    is_eval=True, 
    device="cuda"
)

# Load X-InstructBLIP
xmodel = load_model(
    name="blip2_vicuna_xinstruct", 
    model_type="vicuna7b", 
    is_eval=True, 
    device="cuda"
)
```

Sources: [projects/xinstructblip/README.md:53-55]()

### Inference Examples

```python
# Process image
image = vis_processors["eval"](raw_image).unsqueeze(0).to(device)

# Image understanding with InstructBLIP
prompt = "Describe this image in detail."
response = model.generate({"image": image, "prompt": prompt})

# Visual question answering
question = "What is the main object in this image?"
prompt = f"Question: {question} Answer:"
answer = model.generate({"image": image, "prompt": prompt})

# X-InstructBLIP with multiple modalities
prompt = "Compare what you see in the image with the audio. Are they related?"
response = xmodel.generate({
    "image": image,
    "audio": processed_audio,
    "prompt": prompt
})
```

Sources: [projects/xinstructblip/README.md:126-131]()

## Training and Datasets

Both models are trained on diverse datasets:

| Modality | Training Datasets | Evaluation Datasets |
|----------|------------------|---------------------|
| Image    | COCO, Visual Genome, SBU, CC3M, CC12M, LLaVA150k | GQA, VizWiz, Flickr30k, NoCaps |
| Video    | WebVid2m, MSRVTT | MSVD, MusicAVQA, VATEX |
| Audio    | AudioSet, AudioCaps, WavCaps | Clotho, ClothoAQA, ESC50 |
| 3D       | Cap3D | Various 3D understanding benchmarks |

The training process includes:
1. Data preparation with instruction-response pair generation
2. Modality-specific preprocessing and augmentation
3. Two-stage training: pretraining followed by instruction tuning
4. For X-InstructBLIP, individual training of modality projections with a frozen LLM

Sources: [projects/xinstructblip/README.md:150-196](), [projects/xinstructblip/README.md:203-244]()

## Data Augmentation

Both models leverage data augmentation techniques to enhance training:

1. **QA Data Augmentation**: Generates question-answer pairs from captions
2. **Round-trip Consistency Checking**: Ensures generated QA pairs are consistent
3. **DisCRn Dataset**: A special dataset for cross-modal reasoning, created by:
   - Generating properties for objects in images/3D/audio/video
   - Creating pairs across modalities
   - Generating instruction-answer pairs for cross-modal reasoning

Sources: [projects/xinstructblip/README.md:203-244]()

## Key Features and Capabilities

1. **Zero-shot Task Generalization**: Both models can perform tasks they weren't explicitly trained on by following natural language instructions.

2. **Cross-modal Reasoning**: X-InstructBLIP can reason across different modalities (e.g., comparing audio with images, or 3D with video) despite being trained on individual modalities.

3. **Flexible Configuration**: Support for various encoders, modality combinations, and model sizes (7B or 13B parameters).

4. **Instruction-Following**: Ability to respond to diverse user instructions without task-specific fine-tuning.

Sources: [projects/xinstructblip/README.md:10-11](), [README.md:30-32](), [README.md:36-38](), [projects/instructblip/comparison.png]()

## Demo and Deployment

A Gradio-based demo is available for interactive testing:

```python
# Run the demo
cd projects/xinstructblip/demo
python run_demo.py --model_type vicuna7b
```

The demo allows users to interact with the model, providing instruction prompts and various modal inputs to test the model's capabilities.

Sources: [projects/xinstructblip/README.md:126-132]()

## Conclusion

InstructBLIP and X-InstructBLIP represent significant advancements in multimodal AI systems. By leveraging instruction tuning and a modular architecture, they achieve impressive zero-shot generalization across diverse tasks and modalities.

X-InstructBLIP's ability to perform cross-modal reasoning demonstrates the effectiveness of aligning different modality representations to a shared LLM embedding space, enabling flexible integration of new modalities and emergent cross-modal reasoning capabilities without explicit combined-modality training.

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [evaluate.py](evaluate.py)
- [lavis/common/registry.py](lavis/common/registry.py)
- [lavis/common/vqa_tools/__init__.py](lavis/common/vqa_tools/__init__.py)
- [lavis/common/vqa_tools/vqa.py](lavis/common/vqa_tools/vqa.py)
- [lavis/common/vqa_tools/vqa_eval.py](lavis/common/vqa_tools/vqa_eval.py)
- [lavis/models/vit.py](lavis/models/vit.py)

</details>



This page provides a detailed guide for developers who want to extend and contribute to the LAVIS (LAnguage-VIsion Suite) framework. LAVIS is designed with modularity and extensibility in mind, making it straightforward to add new models, datasets, tasks, and other components.

For information on using existing LAVIS components, see [Getting Started](#2). For details about the core architecture, see [Core Architecture](#3).

## Table of Contents

- [The Registry System](#the-registry-system)
- [Adding New Models](#adding-new-models)
- [Adding New Datasets](#adding-new-datasets)
- [Adding New Tasks](#adding-new-tasks)
- [Adding New Processors](#adding-new-processors)
- [Development Workflow](#development-workflow)
- [Documentation](#documentation)

## The Registry System

The registry system is the foundation of LAVIS's extensibility. It allows dynamic registration and discovery of components such as models, datasets, tasks, and processors. The registry pattern enables a clean separation between component definition and component usage.

```mermaid
classDiagram
    class Registry {
        +mapping: dict
        +register_builder(name)
        +register_model(name)
        +register_task(name)
        +register_processor(name)
        +register_lr_scheduler(name)
        +register_runner(name)
        +get_builder_class(name)
        +get_model_class(name)
        +get_task_class(name)
        +get_processor_class(name)
        +get_lr_scheduler_class(name)
        +get_runner_class(name)
    }

    class ComponentRegistry {
        +builder_name_mapping
        +task_name_mapping
        +processor_name_mapping
        +model_name_mapping
        +lr_scheduler_name_mapping
        +runner_name_mapping
    }

    Registry --> ComponentRegistry: contains

    ComponentRegistry --> "Builders"
    ComponentRegistry --> "Models"
    ComponentRegistry --> "Tasks" 
    ComponentRegistry --> "Processors"
    ComponentRegistry --> "Runners"
    ComponentRegistry --> "LR_Schedulers"
```

**How the Registry Works:**

1. Each component type (models, datasets, tasks, etc.) has its own registry mapping.
2. When you define a new component, you decorate it with the appropriate registration decorator.
3. The component is then registered in the global registry instance.
4. When the system needs a component, it can be retrieved by name from the registry.

Sources: [lavis/common/registry.py:9-329]()

## Adding New Models

LAVIS supports various model architectures like BLIP, BLIP-2, and ALBEF. To add a new model:

```mermaid
flowchart TD
    A["1. Create Model Class"]
    B["2. Inherit from BaseModel"]
    C["3. Implement Required Methods"]
    D["4. Register Model"]
    E["5. Create Model Config"]
    F["6. Test Model"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Required Methods"
        C1["__init__(self, cfg)"]
        C2["forward(self, samples)"]
        C3["predict(self, samples)"]
        C4["from_config(cls, cfg)"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

### Step 1: Create a New Model Class

Create a new Python file in the appropriate subdirectory under `lavis/models/`. Your model should inherit from `BaseModel` and implement the required methods.

```python
from lavis.common.registry import registry
from lavis.models.base_model import BaseModel

@registry.register_model("your_model_name")
class YourModel(BaseModel):
    def __init__(self, config):
        super().__init__()
        # Initialize your model components here
        
    def forward(self, samples):
        # Implement the forward pass
        pass
        
    def predict(self, samples):
        # Implement inference logic
        pass
        
    @classmethod
    def from_config(cls, cfg):
        # Create an instance of your model from config
        return cls(cfg)
```

### Step 2: Define Model Configuration

Create a YAML configuration file in `lavis/projects/` directory for your model. This should define architecture parameters, training settings, etc.

### Step 3: Register Your Model

Register your model with the registry using the `@registry.register_model()` decorator. This makes it discoverable by the LAVIS framework.

### Step 4: Create Model Factory Methods

Implement the `from_config` class method that creates an instance of your model from a configuration object.

### Example: Vision Transformer Implementation

Here's a simplified example based on the Vision Transformer implementation in LAVIS:

```python
@registry.register_model("vit")
class VisionTransformerEncoder(VisionTransformer, BaseEncoder):
    @classmethod
    def from_config(cls, cfg, from_pretrained=False):
        vit_type = cfg.get("vit_type", "base")
        image_size = cfg.get("image_size", 384)
        # ... more configuration parsing ...
        
        if vit_type == "base":
            vision_width = 768
            visual_encoder = cls(
                img_size=image_size,
                patch_size=16,
                embed_dim=vision_width,
                depth=12,
                num_heads=12,
                # ... other parameters ...
            )
        # ... handle other types ...
        
        return visual_encoder
```

Sources: [lavis/models/vit.py:457-524]()

## Adding New Datasets

Adding a new dataset to LAVIS involves creating a dataset builder that inherits from `BaseDatasetBuilder` and implementing the required methods.

```mermaid
flowchart TD
    A["1. Create Dataset Builder Class"]
    B["2. Inherit from BaseDatasetBuilder"]
    C["3. Implement Required Methods"]
    D["4. Register Dataset Builder"]
    E["5. Create Dataset Config"]
    F["6. Test Dataset"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Required Methods"
        C1["build_datasets(self)"]
        C2["_build_dataset(self, split)"]
        C3["_build_processors(self)"]
        C4["_download_ann(self)"]
        C5["_download_vis(self)"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
```

### Step 1: Create a Dataset Builder Class

Create a new Python file in the `lavis/datasets/builders/` directory:

```python
from lavis.common.registry import registry
from lavis.datasets.builders.base_dataset_builder import BaseDatasetBuilder

@registry.register_builder("your_dataset_name")
class YourDatasetBuilder(BaseDatasetBuilder):
    def __init__(self, cfg=None):
        super().__init__(cfg)
        # Set dataset-specific attributes
        
    @classmethod
    def config_path(cls):
        # Return path to the default config file
        return "path/to/your/dataset/config.yaml"
        
    def build_datasets(self):
        # Build and return a dictionary of datasets for different splits
        # Example: {"train": train_dataset, "val": val_dataset, "test": test_dataset}
        pass
        
    def _build_dataset(self, split):
        # Build a specific split of the dataset
        pass
        
    def _build_processors(self):
        # Build and return processors for your dataset
        pass
```

### Step 2: Implement Dataset Classes

Create the actual dataset classes that inherit from PyTorch's `Dataset` class.

### Step 3: Register Your Dataset Builder

Use the `@registry.register_builder()` decorator to register your dataset builder.

### Step 4: Create Dataset Configuration

Define a configuration file for your dataset in the `lavis/configs/datasets/` directory.

## Adding New Tasks

Tasks in LAVIS define how models interact with datasets during training and evaluation. To add a new task:

```mermaid
flowchart TD
    A["1. Create Task Class"]
    B["2. Inherit from BaseTask"]
    C["3. Implement Required Methods"]
    D["4. Register Task"]
    E["5. Create Task Config"]
    F["6. Test Task"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Required Methods"
        C1["build_model(self, cfg)"]
        C2["build_datasets(self, cfg)"]
        C3["build_processor(self, cfg)"]
        C4["train_step(self, model, samples)"]
        C5["valid_step(self, model, samples)"]
        C6["before_evaluation(self, model)"]
        C7["after_evaluation(self, val_result)"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    C --> C6
    C --> C7
```

### Step 1: Create a Task Class

Create a new Python file in the `lavis/tasks/` directory:

```python
from lavis.common.registry import registry
from lavis.tasks.base_task import BaseTask

@registry.register_task("your_task_name")
class YourTask(BaseTask):
    def __init__(self, cfg):
        super().__init__()
        # Initialize task-specific attributes
        
    def build_model(self, cfg):
        # Build and return the model for this task
        pass
        
    def build_datasets(self, cfg):
        # Build and return datasets for this task
        pass
        
    def train_step(self, model, samples):
        # Define the training step logic
        pass
        
    def valid_step(self, model, samples):
        # Define the validation step logic
        pass
```

### Step 2: Register Your Task

Register your task with the `@registry.register_task()` decorator.

### Step 3: Create Task Configuration

Define a configuration file for your task in the `lavis/configs/tasks/` directory.

## Adding New Processors

Processors in LAVIS handle data transformation for models. To add a new processor:

```mermaid
flowchart TD
    A["1. Create Processor Class"]
    B["2. Inherit from BaseProcessor"]
    C["3. Implement Required Methods"]
    D["4. Register Processor"]
    E["5. Test Processor"]

    A --> B
    B --> C
    C --> D
    D --> E

    subgraph "Required Methods"
        C1["__init__(self, *args, **kwargs)"]
        C2["__call__(self, item)"]
        C3["from_config(cls, cfg)"]
    end

    C --> C1
    C --> C2
    C --> C3
```

### Step 1: Create a Processor Class

Create a new processor in `lavis/processors/`:

```python
from lavis.common.registry import registry
from lavis.processors.base_processor import BaseProcessor

@registry.register_processor("your_processor_name")
class YourProcessor(BaseProcessor):
    def __init__(self, *args, **kwargs):
        super().__init__()
        # Initialize processor-specific attributes
        
    def __call__(self, item):
        # Define transformation logic
        pass
        
    @classmethod
    def from_config(cls, cfg):
        # Create an instance from config
        return cls(
            # Config parameters
        )
```

### Step 2: Register Your Processor

Register your processor with the `@registry.register_processor()` decorator.

## Development Workflow

LAVIS uses a standardized development workflow with pre-commit hooks to ensure code quality.

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/salesforce/LAVIS.git
   cd LAVIS
   ```

2. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   pre-commit install
   ```

### Pre-commit Hooks

LAVIS uses pre-commit hooks to ensure code quality:

1. **Code Formatting**: Uses Black to format code consistently
2. **Linting**: Uses Flake8 to check for syntax errors
3. **Other Checks**: Checks for trailing whitespace, large files, etc.

The pre-commit configuration can be found in `.pre-commit-config.yaml`.

Sources: [.pre-commit-config.yaml:1-27]()

### Testing Your Changes

After implementing your extension:

1. Test your component in isolation
2. Test integration with the existing system
3. Run the full test suite:
   ```bash
   pytest
   ```

### Submitting Changes

1. Create a branch for your changes
2. Make your changes and commit them
3. Ensure all pre-commit hooks pass
4. Submit a pull request to the main repository

## Documentation

Good documentation is essential for any contribution to LAVIS.

### Docstrings

All classes and methods should have clear docstrings following the standard Python docstring format.

### Examples

Provide usage examples for your components:

```python
# Example of using your new model
from lavis.models import load_model_and_preprocess

model, vis_processors, txt_processors = load_model_and_preprocess(
    name="your_model_name", 
    model_type="your_model_type", 
    is_eval=True, 
    device="cuda"
)
```

### Extending the Documentation

When adding new components, consider updating:

1. API documentation
2. Example notebooks
3. Wiki pages

## Extension Architecture

Below is a comprehensive diagram of LAVIS's extension architecture, showing how all components relate to each other:

```mermaid
graph TD
    classDef module fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px

    User["Developer"]
    Registry["Registry System"]
    
    subgraph "Extension Components"
        Models["Models"]
        Datasets["Datasets"]
        Tasks["Tasks"]
        Processors["Processors"]  
        Runners["Runners"]
    end
    
    User --> Models
    User --> Datasets
    User --> Tasks
    User --> Processors
    User --> Runners
    
    Models --> Registry: "register_model()"
    Datasets --> Registry: "register_builder()"
    Tasks --> Registry: "register_task()"
    Processors --> Registry: "register_processor()"
    Runners --> Registry: "register_runner()"
    
    subgraph "Base Classes"
        BaseModel["BaseModel"]
        BaseDatasetBuilder["BaseDatasetBuilder"]
        BaseTask["BaseTask"]
        BaseProcessor["BaseProcessor"]
        RunnerBase["RunnerBase"]
    end
    
    Models --> BaseModel: "inherits"
    Datasets --> BaseDatasetBuilder: "inherits"
    Tasks --> BaseTask: "inherits"
    Processors --> BaseProcessor: "inherits"
    Runners --> RunnerBase: "inherits"
    
    subgraph "Integration Points"
        Config["Configuration YAMLs"]
        Training["Training Scripts"]
        Evaluation["Evaluation Scripts"]
    end
    
    Models --> Config: "defined in"
    Datasets --> Config: "defined in"
    Tasks --> Config: "defined in"
    
    Registry --> Training: "used by"
    Registry --> Evaluation: "used by"
    
    class Registry,BaseModel,BaseDatasetBuilder,BaseTask,BaseProcessor,RunnerBase module
    class Models,Datasets,Tasks,Processors,Runners,Config,Training,Evaluation component
```

Sources: [lavis/common/registry.py:9-329](), [evaluate.py:1-92]()

## Summary

The extensibility of LAVIS comes from its modular design and registry system. By following the patterns described in this guide, you can extend LAVIS with new components to support your research needs.

Remember to:
1. Inherit from the appropriate base class
2. Register your component with the registry
3. Implement the required methods
4. Create configuration files as needed
5. Test your implementation
6. Document your contribution

For more specific guidance on adding particular types of components, see:
- [Adding New Models](#8.1)
- [Adding New Datasets](#8.2)
- [Documentation](#8.3)

---

# Page: Adding New Models

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [lavis/common/registry.py](lavis/common/registry.py)
- [lavis/datasets/builders/__init__.py](lavis/datasets/builders/__init__.py)
- [lavis/datasets/builders/base_dataset_builder.py](lavis/datasets/builders/base_dataset_builder.py)
- [lavis/models/__init__.py](lavis/models/__init__.py)
- [lavis/processors/__init__.py](lavis/processors/__init__.py)

</details>



This document provides a step-by-step guide for adding new models to the LAVIS framework. It explains the architecture of the model system and outlines the process for integrating new model architectures into the existing codebase.

For information about adding new datasets, see [Adding New Datasets](#8.2).

## Overview of the Model System

The LAVIS framework is designed with a modular architecture to facilitate easy addition of new models. The system uses a registry pattern to manage models, making them accessible through a unified interface.

```mermaid
classDiagram
    class "BaseModel" {
        +forward()
        +from_pretrained()
        +load_checkpoint()
        +default_config_path()
    }
    class "ModelRegistry" {
        +register_model()
        +get_model_class()
    }
    class "load_model()" {
        +name
        +model_type
        +is_eval
        +device
        +checkpoint
    }
    class "load_model_and_preprocess()" {
        +name
        +model_type
        +is_eval
        +device
    }
    class "CustomModel" {
        +PRETRAINED_MODEL_CONFIG_DICT
        +forward()
        +from_pretrained()
    }
    
    BaseModel <|-- CustomModel : Inherits
    ModelRegistry --> BaseModel : Registers
    ModelRegistry --> CustomModel : Registers
    load_model() --> ModelRegistry : Uses
    load_model_and_preprocess() --> ModelRegistry : Uses
    load_model_and_preprocess() --> BaseModel : Retrieves config
```

Sources:
- [lavis/models/__init__.py:97-128]()
- [lavis/models/__init__.py:183-228]()
- [lavis/common/registry.py:82-109]()

## Step 1: Create your Model Class

All models in LAVIS must inherit from the `BaseModel` class, which provides common functionality and ensures consistent interfaces across all models.

```mermaid
flowchart TD
    Start["Start: Create new model"] --> CreateClass["Create model class that inherits from BaseModel"]
    CreateClass --> ImplementMethods["Implement required methods:
    - forward()
    - from_pretrained()"]
    ImplementMethods --> DefineConfig["Define PRETRAINED_MODEL_CONFIG_DICT
    with model variants"]
    DefineConfig --> RegisterModel["Register model with 
    @registry.register_model decorator"]
    RegisterModel --> End["End: Model ready for use"]
```

Sources:
- [lavis/models/__init__.py:13]()
- [lavis/common/registry.py:82-109]()

### Example Model Class Structure

Your model class should follow this basic structure:

```python
from lavis.common.registry import registry
from lavis.models.base_model import BaseModel

@registry.register_model("your_model_name")
class YourModel(BaseModel):
    PRETRAINED_MODEL_CONFIG_DICT = {
        "default": "path/to/default_config.yaml",
        "variant1": "path/to/variant1_config.yaml",
        # Add more variants as needed
    }
    
    def __init__(self, param1, param2, ...):
        super().__init__()
        # Initialize your model components
        
    def forward(self, samples):
        # Implement forward logic
        
    @classmethod
    def from_pretrained(cls, model_type="default"):
        # Load config from PRETRAINED_MODEL_CONFIG_DICT[model_type]
        # Initialize and return model instance
        
    @classmethod
    def default_config_path(cls, model_type="default"):
        # Return the path to the default config for this model type
```

Sources:
- [lavis/models/__init__.py:117-118]()
- [lavis/models/__init__.py:205-212]()

## Step 2: Define Model Configuration

Each model should have configuration files that define its architecture, hyperparameters, and associated processors. These configurations are typically YAML files.

### Configuration File Structure

```yaml
model:
  arch: your_model_name
  model_type: default  # or other variant
  # Model specific parameters

preprocess:
  vis_processor:
    train:
      name: your_vis_processor_train
      # processor parameters
    eval:
      name: your_vis_processor_eval
      # processor parameters
  text_processor:
    train:
      name: your_text_processor_train
      # processor parameters
    eval:
      name: your_text_processor_eval  
      # processor parameters
```

Sources:
- [lavis/models/__init__.py:211-215]()

## Step 3: Implement Required Methods

Your model class must implement several key methods to integrate with the LAVIS framework:

1. **`__init__`**: Initialize your model components.
2. **`forward`**: Define the forward pass logic.
3. **`from_pretrained`**: Class method to load pretrained model weights.
4. **`default_config_path`**: Class method to retrieve configuration paths.
5. **`load_checkpoint`** (optional): Method to load model checkpoints.

Sources:
- [lavis/models/__init__.py:97-128]()

## Step 4: Create Processors

Processors handle the preprocessing of inputs (like images and text) for your model. You might need to create custom processors or use existing ones.

```mermaid
flowchart LR
    subgraph "Processor System"
        BaseProcessor["BaseProcessor"]
        VisProcessor["VisProcessor (e.g. BlipImageTrainProcessor)"]
        TextProcessor["TextProcessor (e.g. BlipCaptionProcessor)"]
        
        BaseProcessor --> VisProcessor
        BaseProcessor --> TextProcessor
    end
    
    subgraph "Model Loading"
        Config["Configuration YAML"]
        LoadModel["load_model_and_preprocess()"]
        Model["Your Model"]
        ProcessorPair["Vis & Text Processors"]
        
        Config --> LoadModel
        LoadModel --> Model
        LoadModel --> ProcessorPair
    end
    
    ProcessorPair -.-> VisProcessor
    ProcessorPair -.-> TextProcessor
```

Sources:
- [lavis/processors/__init__.py:8-57]()
- [lavis/models/__init__.py:130-180]()

### Creating Custom Processors

If existing processors don't meet your needs, you can create custom ones:

1. Create a new processor class inheriting from `BaseProcessor`
2. Implement the required methods (`__call__`, `from_config`)
3. Register it with `@registry.register_processor`

Sources:
- [lavis/processors/__init__.py:61-69]()
- [lavis/common/registry.py:112-138]()

## Step 5: Register Your Model

Use the `@registry.register_model` decorator to register your model with the LAVIS framework.

```python
from lavis.common.registry import registry

@registry.register_model("your_model_name")
class YourModel(BaseModel):
    # Model implementation
```

This allows users to instantiate your model using the `load_model` and `load_model_and_preprocess` functions.

Sources:
- [lavis/common/registry.py:82-109]()
- [lavis/models/__init__.py:97-128]()
- [lavis/models/__init__.py:183-228]()

## Step 6: Update Imports

To make your model available to users, you need to update the imports in `lavis/models/__init__.py`:

1. Import your model class
2. Add your model class to the `__all__` list

Sources:
- [lavis/models/__init__.py:14-53]()
- [lavis/models/__init__.py:58-93]()

## Step 7: Testing Your Model

After implementing your model, it's important to test it:

1. Create a simple script that loads your model
2. Verify that preprocessing works correctly
3. Test a forward pass with sample inputs
4. Evaluate model performance on relevant tasks

```python
from lavis.models import load_model_and_preprocess

# Load your model and processors
model, vis_processors, text_processors = load_model_and_preprocess(
    name="your_model_name", 
    model_type="default", 
    is_eval=True
)

# Process inputs
image = vis_processors["eval"](sample_image)
text = text_processors["eval"](sample_text)

# Run inference
output = model({"image": image, "text": text})
```

Sources:
- [lavis/models/__init__.py:183-228]()
- [evaluate.py:81-88]()

## Example: Adding a New BLIP-like Model

Let's walk through an example of adding a hypothetical new model called "BLIP3" that builds upon the BLIP architecture:

```python
# In a new file: lavis/models/blip3_models/blip3.py
from lavis.common.registry import registry
from lavis.models.blip_models.blip import BlipBase

@registry.register_model("blip3")
class Blip3Base(BlipBase):
    PRETRAINED_MODEL_CONFIG_DICT = {
        "base": "configs/models/blip3/blip3_base.yaml",
        "large": "configs/models/blip3/blip3_large.yaml",
    }
    
    def __init__(self, image_encoder, text_encoder, ...):
        super().__init__(image_encoder, text_encoder, ...)
        # Add BLIP3-specific components
        
    def forward(self, samples):
        # BLIP3-specific forward logic
        
    @classmethod
    def from_pretrained(cls, model_type="base"):
        # Implementation for loading pretrained BLIP3
```

Then update the imports in `lavis/models/__init__.py`:

```python
# Add to imports
from lavis.models.blip3_models.blip3 import Blip3Base

# Add to __all__ list
__all__ = [
    # ... existing models
    "Blip3Base",
]
```

Sources:
- [lavis/models/__init__.py:24-42]()
- [lavis/models/__init__.py:58-93]()

## Best Practices

1. **Modular Design**: Keep your model implementation modular, separating components for better reusability.
2. **Documentation**: Thoroughly document your model's architecture, inputs, outputs, and expected behavior.
3. **Configuration**: Use configuration files to manage model variants and hyperparameters.
4. **Testing**: Create comprehensive tests for your model to ensure it works as expected.
5. **Compatibility**: Ensure your model follows the same interfaces as existing models for seamless integration.

## Conclusion

Adding new models to LAVIS involves creating a model class that inherits from `BaseModel`, implementing the required methods, defining configuration files, and registering the model with the registry system. The modular architecture of LAVIS makes it straightforward to integrate new models while maintaining compatibility with the existing framework.

For information about adding new datasets, which may be necessary to train or evaluate your model, see [Adding New Datasets](#8.2).

---

# Page: Adding New Datasets

# Adding New Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [lavis/common/registry.py](lavis/common/registry.py)
- [lavis/datasets/datasets/base_dataset.py](lavis/datasets/datasets/base_dataset.py)
- [lavis/datasets/datasets/coco_caption_datasets.py](lavis/datasets/datasets/coco_caption_datasets.py)
- [lavis/datasets/datasets/multimodal_classification_datasets.py](lavis/datasets/datasets/multimodal_classification_datasets.py)
- [lavis/datasets/datasets/vg_vqa_datasets.py](lavis/datasets/datasets/vg_vqa_datasets.py)
- [lavis/datasets/datasets/vqa_datasets.py](lavis/datasets/datasets/vqa_datasets.py)
- [lavis/tasks/captioning.py](lavis/tasks/captioning.py)

</details>



This guide provides a detailed walkthrough on how to add new datasets to the LAVIS framework. It covers the dataset architecture, implementation steps, and integration with the training and evaluation pipeline. For information about adding new models to LAVIS, see [Adding New Models](#8.1).

## Dataset Architecture in LAVIS

The LAVIS dataset system follows a structured design pattern with several components:

```mermaid
flowchart TD
    subgraph "Dataset System Architecture"
        Registry["Registry System"] --> |"registers"| Builder["Dataset Builder"]
        Builder --> |"builds"| Dataset["Task-Specific Dataset Class"]
        Dataset --> |"inherits from"| BaseDataset["BaseDataset"]
        BaseDataset --> |"loads"| Annotations["Annotations Files"]
        BaseDataset --> |"processes"| Images["Images"]
        BaseDataset --> |"processes"| Text["Text"]
        Processors["Image & Text Processors"] --> |"used by"| BaseDataset
    end
```

Sources: [lavis/common/registry.py](), [lavis/datasets/datasets/base_dataset.py]()

### Dataset Loading Workflow

The following diagram illustrates how datasets are loaded and used in the LAVIS system:

```mermaid
sequenceDiagram
    participant User
    participant DatasetRegistry as "Dataset Registry"
    participant Builder as "Dataset Builder"
    participant Dataset as "Dataset Instance"
    participant Processors as "Processors"
    
    User->>DatasetRegistry: load_dataset(name, cfg)
    DatasetRegistry->>Builder: get_builder_class(name)
    Builder->>Builder: from_config(cfg)
    Builder->>Processors: build_processors()
    Builder->>Dataset: build_datasets()
    Dataset->>User: Return dataset instances for splits
```

Sources: [lavis/common/registry.py:232-233](), [lavis/datasets/datasets/base_dataset.py:17-74]()

## Implementing a New Dataset

### Step 1: Create a Task-Specific Dataset Class

All datasets in LAVIS inherit from the `BaseDataset` class. Depending on your task, you should subclass either `BaseDataset` directly or one of the task-specific classes such as `VQADataset` or `CaptionDataset`.

```mermaid
classDiagram
    BaseDataset <|-- VQADataset
    BaseDataset <|-- CaptionDataset
    BaseDataset <|-- MultimodalClassificationDataset
    VQADataset <|-- VGVQADataset
    CaptionDataset <|-- COCOCapDataset
    BaseDataset <|-- YourNewDataset
    
    class BaseDataset {
        +vis_processor
        +text_processor
        +vis_root
        +annotation
        +__getitem__(index)
        +collater(samples)
    }
    
    class YourNewDataset {
        +__getitem__(index)
        +collater(samples)
    }
```

Sources: [lavis/datasets/datasets/base_dataset.py:17-95](), [lavis/datasets/datasets/vqa_datasets.py:13-55](), [lavis/datasets/datasets/multimodal_classification_datasets.py:12-20]()

#### Core Methods to Implement

1. **__getitem__(self, index)**: This method processes a single data point and returns a dictionary with the necessary keys.
2. **collater(self, samples)**: This method combines individual samples into a batch for training/evaluation.

Here's a typical implementation pattern:

1. Define your dataset class inheriting from an appropriate base class
2. Implement the `__getitem__` method to process individual data points
3. If needed, customize the `collater` method for batch creation

### Step 2: Register Your Dataset Builder

Create a dataset builder that inherits from `BaseDatasetBuilder` and register it with the LAVIS registry:

```mermaid
flowchart TD
    subgraph "Dataset Builder Registration"
        Registry["Registry"] -.-> |"@registry.register_builder('your_dataset')"| Builder["YourDatasetBuilder"]
        Builder --> |"extends"| BaseBuilder["BaseDatasetBuilder"]
        Builder --> |"build_datasets()"| Dataset["Returns dataset instances"]
    end
```

Sources: [lavis/common/registry.py:21-51]()

### Step 3: Data Annotation Format Support

LAVIS supports multiple annotation formats:

| Format | Loading Method | Notes |
|--------|---------------|-------|
| JSON   | Loaded as list or dict | Most common format |
| CSV/TSV | Read with pandas | Good for tabular data |
| JSONL  | Line-by-line JSON | Efficient for large datasets |

The `BaseDataset` class automatically handles these formats based on file extensions.

Sources: [lavis/datasets/datasets/base_dataset.py:26-42](), [lavis/tasks/captioning.py:165-184]()

## Practical Implementation Example

Let's walk through a simplified example of adding a new dataset for image classification:

### 1. Create the Dataset Class

Your dataset class should inherit from an appropriate base class and implement the required methods:

1. Define the `__getitem__` method to process individual samples
2. Customize the `collater` method if needed for your specific task

Important aspects to consider in your implementation:
- Proper image loading and processing
- Text processing if applicable
- Returning data in the format expected by your model

### 2. Create and Register a Dataset Builder

Create a builder class that will construct your dataset with appropriate configurations:

1. Inherit from `BaseDatasetBuilder`
2. Register with the registry using `@registry.register_builder`
3. Implement the `build_datasets` method
4. Define config defaults in the `DATASET_CONFIG_DICT` class variable

### 3. Directory Structure and File Organization

Your dataset implementation should follow LAVIS convention:

```
lavis/
├── datasets/
│   ├── builders/
│   │   └── your_dataset_builder.py  # Contains YourDatasetBuilder class
│   ├── datasets/
│   │   └── your_dataset.py  # Contains YourDataset class
```

## Integration with Training and Evaluation

Once your dataset is implemented and registered, you can use it in training and evaluation scripts. The dataset is typically referenced in configuration YAML files:

```mermaid
flowchart LR
    subgraph "Dataset Integration Flow"
        Config["Config YAML\n(dataset: your_dataset)"] --> TrainScript["train.py/evaluate.py"]
        TrainScript --> Task["Task Setup"]
        Task --> |"build_datasets()"| Registry["Registry"]
        Registry --> |"get_builder_class()"| Builder["YourDatasetBuilder"]
        Builder --> |"from_config()"| Dataset["Your Dataset\nInstances"]
        Dataset --> Runner["Training/Evaluation\nRunner"]
    end
```

Sources: [evaluate.py:63-88](), [lavis/tasks/captioning.py:79-99]()

## Best Practices and Tips

1. **Consistent Return Format**: Ensure your `__getitem__` method returns a dictionary with consistent keys that your model expects.

2. **Efficient Data Loading**: Use appropriate batch sizes and consider using RAM-efficient data loading for large datasets.

3. **Data Validation**: Add validation checks in your dataset class to catch issues early.

4. **Documentation**: Include clear documentation in your dataset class about required annotation format and expected directory structure.

5. **Testing**: Test your dataset with small samples before full-scale training.

6. **Configuration**: Make your dataset builder flexible with configurable options through the YAML configuration system.

By following these steps and best practices, you can successfully add custom datasets to LAVIS and leverage the framework's capabilities for your specific vision-language tasks.

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [docs/make.bat](docs/make.bat)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



This page explains how to build, maintain, and contribute to the LAVIS documentation. For information about extending LAVIS with new models, see [Adding New Models](#8.1), and for adding new datasets, see [Adding New Datasets](#8.2).

## Overview

LAVIS uses Sphinx as its documentation generator. The documentation is written primarily in reStructuredText (.rst) format and includes Jupyter notebook examples. The documentation is automatically built and deployed through GitHub Actions and is hosted at [opensource.salesforce.com/LAVIS](https://opensource.salesforce.com/LAVIS/latest/index.html).

```mermaid
graph TD
    A["Documentation System"] --> B["Source Files"]
    A --> C["Build System"]
    A --> D["Deployment"]
    
    B --> B1["RST Files (.rst)"]
    B --> B2["Jupyter Notebooks (.ipynb)"]
    B --> B3["Static Resources (images)"]
    
    C --> C1["Sphinx"]
    C --> C2["Local Build"]
    C --> C3["CI/CD Build"]
    
    D --> D1["GitHub Pages"]
    D --> D2["HTML Documentation"]
    D --> D3["Public Website"]
```

Sources: [docs/conf.py](), [docs/Makefile](), [docs/make.bat]()

## Documentation Structure

The documentation for LAVIS is organized in a standard Sphinx project structure:

```mermaid
graph TD
    A["docs/"] --> B["source/"]
    A --> C["_static/"]
    A --> D["conf.py"]
    A --> E["Makefile"]
    A --> F["make.bat"]
    
    B --> G["*.rst files"]
    B --> H["Jupyter notebooks"]
    
    C --> I["Logo and images"]
    C --> J["Custom CSS"]
    
    subgraph "Documentation Files"
        G --> G1["getting_started.rst"]
        G --> G2["benchmark.rst"]
        G --> G3["Other content files"]
    end
    
    subgraph "Build Configuration"
        D
        E
        F
    end
```

Sources: [docs/Makefile](), [docs/make.bat](), [docs/conf.py]()

## Setting Up Documentation Environment

To contribute to the LAVIS documentation, you'll need to set up a local environment with the necessary tools:

1. Install Sphinx and required dependencies:

```bash
pip install sphinx sphinx_rtd_theme nbsphinx
```

2. Clone the LAVIS repository:

```bash
git clone https://github.com/salesforce/LAVIS.git
cd LAVIS
```

## Writing Documentation

LAVIS documentation uses reStructuredText (RST) format, which is the standard format for Sphinx documentation. Here are the key elements:

### reStructuredText Basics

| Element | Syntax | Description |
|---------|--------|-------------|
| Headings | `Title\n=====` | Main headings use underlines with `=` |
| Subheadings | `Subtitle\n--------` | Subheadings use `-` |
| Code blocks | `.. code-block:: python` | Followed by indented code |
| Links | ```link text <url>`_``` | External links |
| Internal references | `.. _label:` and `:ref:`label`` | Cross-references within documentation |
| Images | `.. image:: path/to/image` | Insert images |
| Lists | `* Item 1\n* Item 2` | Bulleted lists |
| Numbered lists | `1. First item\n2. Second item` | Numbered lists |
| Tables | `.. list-table::` | Tables with customizable formatting |

Sources: [docs/getting_started.rst](), [docs/benchmark.rst]()

### Documentation Conventions

When documenting LAVIS, follow these conventions:

1. **Code Documentation**: Use proper docstrings for Python functions and classes. Document parameters, return values, and examples.

2. **Examples**: Include code examples for key functionality. For complex examples, use Jupyter notebooks.

3. **Cross-References**: Link related documentation sections to make navigation easier.

4. **Images**: Store images in the `_static` directory and reference them from RST files.

5. **Benchmarks**: For benchmark results, use tables as shown in `benchmark.rst`.

### Example Documentation

Here's an excerpt from the LAVIS documentation showing how to document code examples:

```
Image Captioning
*******************************
We now use the BLIP model to generate a caption for the image. To make inference even easier, we also associate each
pre-trained model with its preprocessors (transforms),  we use ``load_model_and_preprocess()`` with the following arguments:

- ``name``: The name of the model to load. This could be a pre-trained model, task model, or feature extractor.
- ``model_type``: Each architecture has variants trained on different datasets and at different scale.
- ``is_eval``: if `True`, set the model to evaluation mode. This is desired for inference or feature extraction.
- ``device``: device to load the model to.

.. code-block:: python

    from lavis.models import load_model_and_preprocess
    # loads BLIP caption base model, with finetuned checkpoints on MSCOCO captioning dataset.
    # this also loads the associated image processors
    model, vis_processors, _ = load_model_and_preprocess(name="blip_caption", model_type="base_coco", is_eval=True, device=device)
```

Sources: [docs/getting_started.rst]()

## Building Documentation

### Local Build

To build the documentation locally:

1. Navigate to the `docs` directory:
```bash
cd docs
```

2. Run the make command:
```bash
make html
```

3. On Windows, use:
```bash
.\make.bat html
```

4. The generated documentation will be available in the `docs/build/html/` directory. Open `index.html` in a web browser to view it.

Sources: [docs/Makefile](), [docs/make.bat]()

## Jupyter Notebook Integration

LAVIS documentation incorporates Jupyter notebooks to provide interactive examples. These notebooks are included in the documentation using the `nbsphinx` extension configured in `conf.py`.

To add a notebook to the documentation:

1. Create your notebook with clear explanations and working code examples
2. Place the notebook in the appropriate location in the documentation source
3. Reference the notebook from RST files using standard Sphinx directives

Sources: [docs/conf.py]()

## Documentation Deployment

The LAVIS documentation is automatically built and deployed through GitHub Actions when changes are merged to the main branch:

```mermaid
flowchart LR
    A["Code Changes"] --> B["GitHub Push"]
    B --> C["GitHub Actions Workflow"]
    C --> D["Build Documentation"]
    D --> E["Deploy to GitHub Pages"]
    E --> F["Public Documentation Site"]
    
    subgraph "Automated Process"
        C
        D
        E
    end
```

The workflow is triggered on pushes to the main branch and performs the following steps:

1. Checks out the repository
2. Sets up Python environment
3. Installs dependencies
4. Builds the documentation using Sphinx
5. Deploys the built documentation to the hosting server

The deployed documentation is accessible at the [LAVIS documentation site](https://opensource.salesforce.com/LAVIS/latest/index.html).

Sources: [README.md]()

## Best Practices for Documentation

### Content Guidelines

1. **Be Clear and Concise**: Write documentation that is easy to understand, avoiding unnecessary jargon.

2. **Include Examples**: Provide code examples for all major features and functionalities.

3. **Update Documentation with Code**: When making code changes, update the corresponding documentation.

4. **Use Visual Aids**: Include diagrams, charts, and screenshots where appropriate to illustrate concepts.

5. **Test Code Examples**: Ensure all code examples in the documentation work with the current version of LAVIS.

### Documentation Testing

Before submitting documentation changes:

1. Build the documentation locally to check for any build errors
2. Review the generated HTML to ensure proper formatting
3. Verify that all links work correctly
4. Test any code examples included in the documentation

## Documentation for Projects and Extensions

For project-specific documentation (like X-InstructBLIP), include a dedicated README.md in the project directory with:

1. Project overview
2. Installation instructions
3. Usage examples
4. Configuration options
5. Model details

See the [X-InstructBLIP README](projects/xinstructblip/README.md) as an example of comprehensive project documentation.

Sources: [projects/xinstructblip/README.md]()

## Contributing to Documentation

To contribute to LAVIS documentation:

1. Fork the LAVIS repository
2. Create a new branch for your documentation changes
3. Make your changes following the guidelines in this document
4. Build and test the documentation locally
5. Submit a pull request with your changes

For significant documentation changes, consider discussing your plans in an issue before starting work.