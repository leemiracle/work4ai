<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 7 Applications · fetched 2026-11-19 -->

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

