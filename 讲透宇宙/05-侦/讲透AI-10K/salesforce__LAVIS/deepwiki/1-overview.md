<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 1 Overview · fetched 2026-11-19 -->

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

