<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 2 Getting Started · fetched 2026-11-19 -->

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

