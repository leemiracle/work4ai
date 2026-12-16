# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [TUTORIAL_ja.md](TUTORIAL_ja.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical introduction to Qwen-VL, a Large Vision Language Model (LVLM) developed by Alibaba Cloud. Qwen-VL is a multimodal extension of the Qwen language model series, designed to process both visual and textual information. The system accepts images, text, and bounding box coordinates as inputs and produces text and bounding box annotations as outputs.

This page covers the core architecture, model variants, and key capabilities of the Qwen-VL system. For detailed usage instructions, see [Getting Started](#3) and for fine-tuning procedures, see [Fine-tuning](#5).

Sources: [README.md:152-159]()

## Model Variants

The Qwen-VL repository includes several model variants with increasing capabilities:

| Model | Description | Parameters | Key Features |
|-------|-------------|------------|--------------|
| Qwen-VL | Base pre-trained model | 7B | Vision-language foundation model |
| Qwen-VL-Chat | Aligned conversation model | 7B | Chat interface, multi-round QA |
| Qwen-VL-Chat-Int4 | Quantized model | 7B (Int4) | Lower memory, faster inference |
| Qwen-VL-Plus | Enhanced visual model | - | Improved detail recognition, high-res images |
| Qwen-VL-Max | Most capable model | - | Advanced visual reasoning, optimal performance |

The base models (Qwen-VL and Qwen-VL-Chat) are open-sourced with code and weights, while Plus and Max variants are currently accessible through web interfaces and APIs.

Sources: [README.md:39-55](), [README.md:169-171]()

## System Architecture

### Core Components

Qwen-VL combines a large language model with a vision encoder connected through a cross-attention mechanism:

```mermaid
flowchart TD
    subgraph "Core Architecture"
        ViT["OpenClip ViT-bigG Vision Encoder"] --> CrossAttn["Cross-Attention Layer"]
        CrossAttn --> Qwen7B["Qwen-7B LLM"]
        
        ViT -->|Image Embeddings| CrossAttn
        CrossAttn -->|Multi-modal Features| Qwen7B
        Qwen7B -->|Text Generation| Output
    end
```

The architecture consists of three primary components:
- **Vision Encoder**: Uses OpenClip ViT-bigG to process images at 448×448 resolution (higher than the 224×224 used by most other LVLMs)
- **Language Model**: Builds on the Qwen-7B language model for text understanding and generation
- **Cross-Attention Layer**: Connects the vision and language components, enabling multimodal reasoning

The model operates at the intersection of vision and language, allowing for complex visual reasoning, image description, and grounding operations.

Sources: [README.md:169-170]()

### Input/Output Processing

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "Tokenizer"
    participant Model as "Qwen-VL Model"
    
    User->>Tokenizer: Image + Text Query
    Tokenizer->>Tokenizer: Process Special Tokens <img>, <box>, <ref>
    Tokenizer->>Model: Tokenized Input
    Model->>Model: Process through Vision Encoder
    Model->>Model: Cross-modal Attention
    Model->>Model: LLM Processing
    Model->>User: Generated Text Response
    Note over Model,User: May include bounding box annotations
```

The system handles several specialized input/output formats:
- **Images**: Embedded using `<img>path/url</img>` format
- **Bounding Boxes**: Represented as `<box>(x1,y1),(x2,y2)</box>` with coordinates normalized to [0, 1000) range
- **References**: Text descriptions for boxes using `<ref>description</ref>`

The tokenizer processes these special formats and the vision encoder converts images into embeddings that can interact with text through the cross-attention mechanism.

Sources: [README.md:693-697](), [README.md:951-954]()

## Key Capabilities

Qwen-VL supports a range of multimodal tasks that differentiate it from text-only models:

```mermaid
mindmap
    root(("Qwen-VL Capabilities"))
        Visual Understanding
            Zero-shot Image Captioning
            Visual Question Answering
            Document Understanding
            Chart/Table Analysis
        Spatial Reasoning
            Object Grounding
            Bounding Box Generation
            Referring Expression Comprehension
        Multilingual Support
            English
            Chinese
            Bilingual OCR
        Advanced Interactions
            Multi-image Processing
            Multi-round Visual Dialog
            Creative Visual Content Generation
```

The model excels particularly in:
1. **Fine-grained recognition** - Enabled by higher resolution (448×448) image processing
2. **Text-in-image understanding** - Superior performance on document QA and text recognition tasks
3. **Object grounding** - Ability to localize objects in images based on textual descriptions
4. **Multi-image reasoning** - Can process and compare multiple images in a single conversation

Sources: [README.md:155-159](), [README.md:197-200]()

## Usage Patterns

```mermaid
flowchart LR
    subgraph "Input Methods"
        ImageInput["Image Input"]
        TextInput["Text Input"]
        MultiImageInput["Multi-Image Input"]
    end
    
    subgraph "Processing Approaches"
        ZeroShot["Zero-shot Inference"]
        Chat["Conversational Mode"]
        FineTuned["Fine-tuned Models"]
    end
    
    subgraph "Output Types"
        TextOutput["Text Generation"]
        BoxOutput["Bounding Box Annotation"]
        VQA["Visual Question Answering"]
        Reasoning["Visual Reasoning"]
    end
    
    ImageInput --> ZeroShot & Chat
    TextInput --> ZeroShot & Chat
    MultiImageInput --> Chat
    
    ZeroShot --> TextOutput & BoxOutput
    Chat --> TextOutput & BoxOutput & VQA & Reasoning
    FineTuned --> TextOutput & BoxOutput & VQA & Reasoning
```

The system can be used through several interfaces:
- **Transformers API**: For direct model loading and inference
- **ModelScope API**: Alternative model loading for users in regions with limited access to HuggingFace
- **Chat Interface**: Interactive conversation with the model, supporting multi-turn dialogues

Basic usage typically involves:
1. Loading the model and tokenizer
2. Preparing inputs with special tokens for images and references
3. Generating outputs through model inference
4. Processing outputs to extract text and bounding box information

Sources: [README.md:668-709](), [README.md:782-828]()

## Deployment and Integration

Qwen-VL can be deployed in various ways to meet different requirements:

```mermaid
flowchart TD
    subgraph "Model Variants"
        Base["Qwen-VL Base"]
        Chat["Qwen-VL-Chat"]
        Int4["Qwen-VL-Chat-Int4"]
    end
    
    subgraph "Deployment Options"
        HF["HuggingFace Transformers"]
        MS["ModelScope"]
        Docker["Docker Containers"]
        API["OpenAI-compatible API"]
        WebUI["Web Demo"]
    end
    
    subgraph "Hardware Configurations"
        GPU["CUDA GPU (24GB+)"]
        QuantGPU["CUDA GPU (12GB+)"]
        CPU["CPU (32GB+)"]
    end
    
    Base --> HF & MS
    Chat --> HF & MS & Docker & API & WebUI
    Int4 --> HF & MS & Docker
    
    HF & MS --> GPU
    Int4 --> QuantGPU
    HF & MS --> CPU
```

Key deployment considerations:
- **Memory Requirements**: Base models require ~24GB VRAM, Int4 quantized version reduces to ~12GB
- **Speed vs Quality**: Int4 quantization offers ~30% faster inference with minimal quality degradation
- **API Compatibility**: Deployable with OpenAI-compatible API for easy integration into existing systems
- **Docker Support**: Containerized deployment with configuration files in the repository

The repository includes Docker configuration files and scripts for web demo deployment, API servers, and quantized model deployment.

Sources: [README.md:843-900]()

## Fine-tuning Capabilities

The system supports multiple fine-tuning approaches to adapt the model to specific domains or tasks:

```mermaid
flowchart LR
    subgraph "Fine-tuning Methods"
        Full["Full-parameter Fine-tuning"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["Q-LoRA Fine-tuning"]
    end
    
    subgraph "Data Preparation"
        JSON["JSON Conversation Format"]
        Images["Image Paths/URLs"]
        Boxes["Bounding Box Annotations"]
    end
    
    subgraph "Optimization"
        DS["DeepSpeed"]
        BF16["BF16 Mixed Precision"]
        FP16["FP16 Mixed Precision"]
        CPU["CPU Offloading"]
    end
    
    JSON --> Full & LoRA & QLoRA
    Images --> Full & LoRA & QLoRA
    Boxes --> Full & LoRA & QLoRA
    
    Full --> DS
    LoRA --> DS
    QLoRA --> DS
    
    DS --> BF16 & FP16
```

Fine-tuning requires preparing data in a specific JSON format that includes conversations with both user and assistant messages. The system supports special tokens for handling images and bounding boxes in the fine-tuning data.

The repository provides shell scripts for different fine-tuning approaches, with options for distributed training using DeepSpeed.

Sources: [README.md:904-962]()

## Performance and Benchmarks

Qwen-VL has been evaluated on multiple benchmarks to assess its capabilities across different tasks:

| Task Category | Benchmarks | Performance |
|---------------|------------|-------------|
| Zero-shot Captioning | NoCaps, Flickr30K | SOTA on Flickr30K |
| General VQA | VQAv2, OK-VQA, GQA | Strong performance across all |
| Text-oriented VQA | TextVQA, DocVQA, ChartQA | Superior to other generalist models |
| Referring Expression | RefCOCO, RefCOCO+, RefCOCOg | SOTA across multiple datasets |
| Alignment Assessment | TouchStone | Best results in both English and Chinese |

The model demonstrates strong capabilities across vision-language tasks, with particular strengths in fine-grained recognition and grounding.

Sources: [README.md:196-200](), [README.md:202-233]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)

</details>



This document describes the technical architecture of the Qwen-VL model family, explaining how these models combine vision and language capabilities into a unified multimodal system. For usage examples and implementation details, see [Getting Started](#3).

## System Overview

Qwen-VL is a large vision-language model (LVLM) that integrates a vision encoder with a large language model (LLM) to enable multimodal understanding and generation. The architecture is designed to process image and text inputs simultaneously and produce coherent text responses with optional bounding box annotations.

```mermaid
graph TD
    subgraph "Qwen-VL High-Level Architecture"
        Input["Input Stream"] --> VisionEncoder["Vision Encoder\n(OpenClip ViT-bigG)"]
        Input --> Tokenizer["Text Tokenizer"]
        
        VisionEncoder --> VisualFeatures["Visual Features"]
        Tokenizer --> TextEmbeddings["Text Embeddings"]
        
        VisualFeatures --> CrossAttn["Cross-Attention Layer"]
        TextEmbeddings --> CrossAttn
        
        CrossAttn --> LLM["Language Model\n(Qwen-7B)"]
        
        LLM --> Output["Text + Bounding Box Output"]
    end
```

Sources: 
- [README.md:169-170]()

## Core Components

Qwen-VL consists of three primary components:

1. **Vision Encoder**: OpenClip ViT-bigG for processing image inputs
2. **Language Model**: Qwen-7B LLM for text processing and generation
3. **Cross-Attention Layer**: A connecting mechanism that allows the language model to attend to visual features

```mermaid
graph TD
    subgraph "Component Architecture"
        subgraph "Vision Encoder"
            ImgInput["Image Input\n(448×448 pixels)"] --> ImgProcessor["Image Processor"]
            ImgProcessor --> ViT["OpenClip ViT-bigG"]
            ViT --> VisFeatures["Visual Features"]
        end
        
        subgraph "Integration Layer"
            VisFeatures --> CrossAttention["Cross-Attention Layer\n(Single layer, randomly initialized)"]
            TextEmbed["Text Embeddings"] --> CrossAttention
            CrossAttention --> EnrichedEmbed["Multimodal Enriched Embeddings"]
        end
        
        subgraph "Language Model"
            TextInput["Text Input"] --> Tokenizer["Tokenizer"]
            Tokenizer --> TextEmbed
            EnrichedEmbed --> Qwen7B["Qwen-7B LLM"]
            Qwen7B --> OutputLogits["Output Logits"]
            OutputLogits --> OutputProcessor["Output Processor"]
            OutputProcessor --> TextOut["Text Output"]
            OutputProcessor --> BBoxOut["Bounding Box Output"]
        end
    end
```

Sources:
- [README.md:169-170]()
- [README.md:159]()

### Vision Encoder

The vision encoder in Qwen-VL is based on OpenClip ViT-bigG, a Vision Transformer model with these key specifications:

- **Resolution**: 448×448 pixels (higher than the standard 224×224 used in many other LVLMs)
- **Architecture**: Vision Transformer (ViT) variant from the OpenCLIP project
- **Role**: Processes image inputs and extracts feature representations that can be integrated with language understanding

The higher resolution is a significant design choice that enables:
- Fine-grained recognition of visual details
- Better text recognition capabilities in images
- More accurate document question answering
- More precise bounding box annotations

Sources:
- [README.md:159]()
- [README.md:430-431]()

### Language Model (LLM)

Qwen-VL uses Qwen-7B as its language foundation:

- **Size**: 7 billion parameters
- **Architecture**: Transformer-based language model
- **Function**: Handles text understanding, reasoning, and generation

The model was pre-initialized with the Qwen-7B weights before multimodal training, allowing it to leverage the strong language capabilities of the base model.

Sources:
- [README.md:169]()

### Cross-Attention Mechanism

The cross-attention mechanism is the critical component that connects the vision encoder and language model:

- **Structure**: Single layer, randomly initialized during initial training
- **Purpose**: Enables the language model to selectively attend to relevant visual features based on the textual context
- **Integration**: Takes visual features from the vision encoder and text embeddings from the language model, producing enriched multimodal representations

```mermaid
graph LR
    subgraph "Cross-Attention Mechanism"
        VisualFeatures["Visual Features\nfrom ViT-bigG"] --> CrossAttn["Cross-Attention\nLayer"]
        TextRep["Text Representations\nfrom Qwen-7B"] --> CrossAttn
        CrossAttn --> FusedRep["Fused Multimodal\nRepresentations"]
        FusedRep --> LLM["Qwen-7B LLM\nfor Processing"]
    end
```

Sources:
- [README.md:169-170]()

## Input & Output Processing

### Input Formats

Qwen-VL can process multiple types of inputs:

| Input Type | Description | Format |
|------------|-------------|--------|
| Images | Visual content to be analyzed | Local file paths or URLs wrapped in `<img>` tags |
| Text | Queries, instructions, or prompts | Plain text |
| Bounding Boxes | Location annotations for objects | `<box>(x1,y1),(x2,y2)</box>` format |

For multi-image inputs, images are referenced as:
```
Picture 1: <img>path_to_image1</img>
Picture 2: <img>path_to_image2</img>
```

Sources:
- [README.md:951-952]()

### Special Tokens

The Qwen-VL tokenizer handles several special tokens for multimodal processing:

- `<img>...</img>`: Encapsulates image paths or URLs
- `<ref>...</ref>`: Identifies text descriptions for bounded regions
- `<box>...</box>`: Contains bounding box coordinates in format `(x1,y1),(x2,y2)` with coordinates normalized to range [0, 1000)

```mermaid
graph TD
    subgraph "Special Token Processing Flow"
        Input["Raw Input"] --> Tokenizer["Qwen-VL Tokenizer"]
        
        subgraph "Special Token Types"
            ImgTokens["Image Tokens\n<img>path</img>"]
            RefTokens["Reference Tokens\n<ref>object</ref>"]
            BoxTokens["Box Tokens\n<box>(x1,y1),(x2,y2)</box>"]
        end
        
        Tokenizer --> TokenizedInput["Tokenized Input Stream"]
        TokenizedInput --> Model["Qwen-VL Model Processing"]
        Model --> TokenizedOutput["Tokenized Output Stream"]
        TokenizedOutput --> Decoder["Output Decoder"]
        
        Decoder --> TextOutput["Text Response"]
        Decoder --> BBoxOutput["Bounding Box Annotations"]
    end
```

Sources:
- [README.md:950]()
- [README.md:953-954]()

### Output Generation

The model produces two main types of outputs:

1. **Text responses**: Generated text answering questions, describing images, or following instructions
2. **Bounding box annotations**: Localization of objects in images, formatted as:
   ```
   <ref>object_name</ref><box>(x1,y1),(x2,y2)</box>
   ```

For bounding boxes, the coordinates are normalized to the range [0, 1000) and can be rendered on images using the tokenizer's `draw_bbox_on_latest_picture` function.

Sources:
- [README.md:705-711]()
- [README.md:954]()

## Model Variants

The Qwen-VL family includes several model variants with different capabilities and optimizations:

| Model | Description | Key Features |
|-------|-------------|-------------|
| Qwen-VL | Base pre-trained model | Foundation LVLM capabilities |
| Qwen-VL-Chat | Conversational model | Aligned for dialogue, instruction following |
| Qwen-VL-Chat-Int4 | Quantized variant | Reduced memory footprint (11.82GB vs. 22.60GB), faster inference |
| Qwen-VL-Plus | Enhanced model | Improved detail recognition, text recognition, high-resolution support |
| Qwen-VL-Max | Most capable model | Advanced visual reasoning, optimal performance on complex tasks |

```mermaid
graph TD
    QwenVL["Qwen-VL\n(Base Model)"] --> QwenVLChat["Qwen-VL-Chat\n(Aligned Model)"]
    QwenVL --> QwenVLPlus["Qwen-VL-Plus\n(Enhanced Model)"]
    
    QwenVLChat --> QwenVLChatInt4["Qwen-VL-Chat-Int4\n(Quantized Model)"]
    
    QwenVLPlus --> QwenVLMax["Qwen-VL-Max\n(Most Capable Model)"]
    
    subgraph "Resolution Support"
        QwenVL -.- Res448["448×448 pixels"]
        QwenVLPlus -.- ResHigh["1M+ pixels\nExtreme aspect ratios"]
    end
```

Sources:
- [README.md:12-26]()
- [README.md:39-56]()
- [README.md:888-890]()

### Quantization

The Int4 quantized variant (Qwen-VL-Chat-Int4) offers significant efficiency benefits:

- **Memory usage**: ~11.82GB vs. 22.60GB for BF16
- **Inference speed**: ~37.79 tokens/s vs. 28.87 tokens/s for BF16 (measured on 2048 tokens)
- **Performance**: Minimal degradation compared to full-precision model

This quantization is achieved using the AutoGPTQ method.

Sources:
- [README.md:888-890]()
- [README.md:876-878]()

## Training Methodology

The Qwen-VL model was trained in two major phases:

1. **Pre-training phase**: The model was trained on approximately 1.5B image-text pairs to learn the fundamental multimodal capabilities
2. **Alignment phase**: For the Chat variant, additional training with instruction-following data was performed to make the model more helpful, safe, and aligned with user intent

### Fine-tuning Options

The model architecture supports various fine-tuning approaches:

- **Full-parameter fine-tuning**: Updates all language model parameters (typically freezing the ViT parameters)
- **LoRA fine-tuning**: Low-rank adaptation approach that updates adapter layers while keeping the main model frozen
- **Q-LoRA fine-tuning**: Quantized LoRA approach that combines quantization with low-rank adaptation for maximum efficiency

Sources:
- [README.md:169-170]()
- [README.md:975-976]()

## Technical Specifications

| Specification | Details |
|---------------|---------|
| Vision Encoder | OpenClip ViT-bigG |
| Language Model | Qwen-7B |
| Image Resolution | 448×448 pixels (base model) |
| High-Res Support | 1M+ pixels (Plus/Max models) |
| Cross-Attention | Single layer, randomly initialized |
| Special Tokens | `<img>`, `</img>`, `<ref>`, `</ref>`, `<box>`, `</box>` |
| Multi-lingual Support | English, Chinese, and other languages |
| Bounding Box Format | `<box>(x1,y1),(x2,y2)</box>` with coordinates in [0,1000) range |

Sources:
- [README.md:152-159]()
- [README.md:169-170]()
- [README.md:954]()

## Architecture Capabilities

The Qwen-VL architecture enables a diverse range of vision-language capabilities:

1. **Zero-shot image captioning**: Describing unseen images
2. **Visual question answering**: Answering questions about image content
3. **Document understanding**: Analyzing text in images, charts, and documents
4. **Object grounding**: Localizing objects in images with bounding boxes
5. **Multi-image reasoning**: Analyzing multiple images in a single conversation
6. **Multilingual support**: Operating in multiple languages, especially English and Chinese

The model's 448×448 resolution (and higher for Plus/Max variants) particularly enhances its capabilities for fine-grained recognition tasks and text extraction from images.

Sources:
- [README.md:154-159]()
- [README.md:430-431]()

In summary, the Qwen-VL architecture represents a versatile multimodal system that effectively integrates vision and language capabilities through a carefully designed combination of a vision transformer, a large language model, and a cross-attention mechanism for information fusion.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [TUTORIAL.md](TUTORIAL.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)

</details>



This guide provides a comprehensive introduction to setting up and using the Qwen-VL vision-language models. This page covers environment setup, installation, basic usage, and advanced features. For information about fine-tuning models, see [Fine-tuning](#5), for evaluating model performance, see [Evaluation](#4), and for deployment options, see [Deployment](#6).

## System Requirements

Before using Qwen-VL, ensure your system meets the following requirements:

| Requirement | Version |
|-------------|---------|
| Python      | 3.8 and above |
| PyTorch     | 1.12 and above (2.0+ recommended) |
| CUDA        | 11.4 and above (for GPU users) |

Sources: [README.md:650-655]()

## Installation

To set up the environment and install the required packages, run the following command:

```bash
pip install -r requirements.txt
```

This will install all the necessary dependencies for using Qwen-VL and Qwen-VL-Chat.

Sources: [README.md:663-664]()

## Qwen-VL Inference Pipeline

The diagram below illustrates how data flows through the Qwen-VL system during inference:

```mermaid
graph TD
    UserInput["User Input (Text + Images)"] --> Tokenizer["tokenizer.from_list_format()"]
    Tokenizer --> FormattedInput["Formatted Input"]
    FormattedInput --> Model["model.chat() / model.generate()"]
    Model --> Response["Text Response"]
    Response --> BBoxOutput["tokenizer.draw_bbox_on_latest_picture()"]
    BBoxOutput --> VisualOutput["Visual Output with Bounding Boxes"]
```

Sources: [README.md:670-672]()

## Model Architecture

Qwen-VL's architecture combines vision and language processing capabilities:

```mermaid
graph LR
    subgraph "QwenVLModel"
        QwenLLM["Qwen-7B LLM"] --> CrossAttn["Cross-Attention Layer"]
        VitBigG["OpenClip ViT-bigG"] --> CrossAttn
        CrossAttn --> OutputLayer["Output Layer"]
    end
    
    ImageInput["Image Input"] --> VisualEncoder["Visual Encoder"]
    TextInput["Text Input"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder --> VitBigG
    TextEncoder --> QwenLLM
    
    OutputLayer --> Response["Response Text/Bounding Boxes"]
```

Sources: [README.md:169-170]()

## Basic Usage

### Model Initialization

#### Using Hugging Face Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig
import torch

# Optional: set seed for reproducibility
torch.manual_seed(1234)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)

# Initialize model (GPU)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat", 
    device_map="cuda", 
    trust_remote_code=True
).eval()

# Set generation config
model.generation_config = GenerationConfig.from_pretrained(
    "Qwen/Qwen-VL-Chat", 
    trust_remote_code=True
)
```

#### Using ModelScope

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

model_id = 'qwen/Qwen-VL-Chat'
revision = 'v1.0.0'

# Download model
model_dir = snapshot_download(model_id, revision=revision)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir

# Initialize model
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:673-785](), [TUTORIAL.md:7-19]()

### Single-Image Query

To process a single image with a text query:

```python
# Prepare input with image and text
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},  # Local path or URL
    {'text': 'What is in this image?'},
])

# Get response from model
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [README.md:694-702](), [TUTORIAL.md:31-39]()

### Using Base Model (Qwen-VL)

If you want to use the base Qwen-VL model instead of the chat model:

```python
# Initialize base model
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL", 
    device_map="cuda", 
    trust_remote_code=True
).eval()

# Prepare input
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'Generate the caption in English with grounding:'},
])

# Generate response
inputs = tokenizer(query, return_tensors='pt')
inputs = inputs.to(model.device)
pred = model.generate(**inputs)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False)
print(response)
```

Sources: [README.md:723-757]()

## Advanced Usage

### Multi-round Conversation

For multi-turn dialogues, pass the conversation history to subsequent calls:

```python
# First round
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'What is in this image?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)

# Second round - follow-up question
query = "Can you describe it in more detail?"
response, history = model.chat(tokenizer, query=query, history=history)
print(response)
```

Sources: [TUTORIAL.md:49-62]()

### Multi-image Input

Qwen-VL-Chat supports multiple images in a single query:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/image1.jpg'},
    {'image': 'path/to/image2.jpg'},
    {'text': 'What are the differences between these two images?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:129-136](), [README.md:156-158]()

### Object Grounding with Bounding Boxes

Qwen-VL can identify and locate objects in images with bounding boxes:

```python
# Ask model to identify objects
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'Locate the main objects in this image.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)

# Visualize the bounding boxes
image = tokenizer.draw_bbox_on_latest_picture(response, history)
if image:
    image.save('output.jpg')
```

The response will contain bounding box annotations in XML-like format:
```
<ref>object_name</ref><box>(x1,y1),(x2,y2)</box>
```

Sources: [README.md:703-711](), [TUTORIAL.md:166-192]()

### Using Int4 Quantized Model

For improved inference speed and reduced memory usage, you can use the Int4 quantized version:

```python
# Load Int4 quantized model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()

# Use the model as usual
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'What is in this image?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Performance comparison between BF16 and Int4 models:

| Model Version | GPU Memory (2048 tokens) | Speed (tokens/s) |
|---------------|--------------------------|------------------|
| BF16          | 22.60GB                  | 28.87            |
| Int4          | 11.82GB                  | 37.79            |

Sources: [README.md:850-898]()

## Special Tokens and Input Format

When preparing inputs for Qwen-VL models, use these special tokens:

| Token      | Description                       |
|------------|-----------------------------------|
| `<img>`    | Start of an image path or URL     |
| `</img>`   | End of an image path or URL       |
| `<ref>`    | Start of a referenced object name |
| `</ref>`   | End of a referenced object name   |
| `<box>`    | Start of bounding box coordinates |
| `</box>`   | End of bounding box coordinates   |

For multi-image inputs, use the format:
```
Picture id: <img>img_path</img>\n{your prompt}
```
where `id` indicates the position of the image in the conversation (starting from 1).

For bounding boxes, coordinates are expressed as:
```
<box>(x1,y1),(x2,y2)</box>
```
where coordinates are normalized to the range [0, 1000).

Sources: [README.md:965-966](), [README.md:952-954]()

## Common Use Cases

Qwen-VL-Chat excels at various vision-language tasks:

1. **Visual Question Answering**: Ask questions about image content
2. **Text Understanding**: Extract and understand text from images
3. **Mathematical Reasoning**: Solve problems using visual information
4. **Multi-Figure Analysis**: Compare and contrast multiple images
5. **Object Detection**: Locate and identify objects with bounding boxes
6. **Multilingual Support**: Process text in multiple languages including English and Chinese

Sources: [TUTORIAL.md:23-94](), [TUTORIAL.md:99-120](), [TUTORIAL.md:123-144](), [TUTORIAL.md:146-194]()

## Troubleshooting

If you encounter issues loading models from Hugging Face, try downloading from ModelScope first:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model to local directory
model_dir = snapshot_download('qwen/Qwen-VL-Chat')

# Load from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="cuda",
    trust_remote_code=True
).eval()
```

For other common issues, see [Troubleshooting and FAQ](#7).

Sources: [README.md:767-785]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)

</details>



This document explains how to get started with Qwen-VL and Qwen-VL-Chat models for basic image and text processing tasks. It covers model initialization, input formatting, chat interaction, and output processing. For advanced capabilities like multi-image processing and detailed grounding features, see [Advanced Usage](#3.2).

## Model Initialization

There are two primary methods to initialize the Qwen-VL models: using the Hugging Face Transformers library or the ModelScope library.

### Using Hugging Face Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig
import torch

# Optional: set random seed for reproducibility
torch.manual_seed(1234)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)

# Initialize model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat", 
    device_map="cuda", 
    trust_remote_code=True
).eval()

# Set generation config
model.generation_config = GenerationConfig.from_pretrained(
    "Qwen/Qwen-VL-Chat", 
    trust_remote_code=True
)
```

### Using ModelScope

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

# Download model
model_id = 'qwen/Qwen-VL-Chat'
revision = 'v1.0.0'
model_dir = snapshot_download(model_id, revision=revision)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir

# Initialize model
model = AutoModelForCausalLM.from_pretrained(
    model_dir, 
    device_map="auto", 
    trust_remote_code=True
).eval()
```

Sources: [README.md:667-696](), [README.md:792-816]()

## Input Formatting

Qwen-VL models accept various input formats including images, text, and combinations of both. The primary method for formatting inputs is `tokenizer.from_list_format()`.

### Basic Input Format

```python
# Format with local image path
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'}, 
    {'text': 'What is in this image?'},
])

# Format with image URL
query = tokenizer.from_list_format([
    {'image': 'https://example.com/image.jpg'}, 
    {'text': 'What is in this image?'},
])

# Text-only format
query = tokenizer.from_list_format([
    {'text': 'What was in the previous image?'},
])
```

The model accepts inputs in a list format where each element is a dictionary representing either an image or text. Images can be specified using local file paths or URLs.

Sources: [README.md:694-698](), [TUTORIAL.md:31-34]()

## Basic Inference Flow

The diagram below illustrates the basic inference flow for Qwen-VL models:

```mermaid
flowchart LR
    subgraph "Input Preparation"
        IMG["Image Input"] --> FORMAT["tokenizer.from_list_format()"]
        TXT["Text Input"] --> FORMAT
    end
    
    subgraph "Model Processing"
        FORMAT --> CHAT["model.chat()"]
        FORMAT --> GEN["model.generate()"]
    end
    
    subgraph "Output Processing"
        CHAT --> RESP["Text Response"]
        GEN --> RESP
        RESP --> BBOX["tokenizer.draw_bbox_on_latest_picture()"]
        BBOX --> VIS["Visualization"]
    end
```

Sources: [README.md:694-711](), [TUTORIAL.md:37-39]()

## Model Interaction Patterns

Qwen-VL offers two primary interaction patterns:

```mermaid
flowchart TD
    subgraph "Qwen-VL Interaction Patterns"
        subgraph "Base Model (Qwen-VL)"
            INP1["Input Format"] --> TOK1["tokenizer()"]
            TOK1 --> GEN["model.generate()"]
            GEN --> DEC1["tokenizer.decode()"]
        end
        
        subgraph "Chat Model (Qwen-VL-Chat)"
            INP2["Input Format"] --> CHAT["model.chat()"]
            CHAT --> RESP["Response"]
            HIST["History"] --> CHAT
            CHAT --> HIST_OUT["Updated History"]
        end
    end
```

Sources: [README.md:694-711](), [README.md:722-757]()

## Using Qwen-VL-Chat for Conversations

The `model.chat()` function provides a convenient way to interact with the model in a conversational manner.

### First Round Conversation

```python
# First dialogue turn
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'}, 
    {'text': 'What is in this image?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

### Follow-up Questions

For follow-up questions, pass the conversation history to maintain context:

```python
# Second dialogue turn
query = tokenizer.from_list_format([
    {'text': 'What colors are in it?'},
])
response, history = model.chat(tokenizer, query=query, history=history)
print(response)
```

Sources: [README.md:694-711](), [TUTORIAL.md:52-58]()

## Using Qwen-VL Base Model

The base Qwen-VL model (non-chat version) uses a slightly different approach:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'}, 
    {'text': 'Generate the caption in English with grounding:'},
])
inputs = tokenizer(query, return_tensors='pt')
inputs = inputs.to(model.device)
pred = model.generate(**inputs)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False)
print(response)
```

Sources: [README.md:722-757]()

## Processing Outputs with Bounding Boxes

Qwen-VL models can generate responses that include bounding box annotations for objects in images. The model outputs these annotations in a special format:

```
<ref>object name</ref><box>(x1,y1),(x2,y2)</box>
```

Where:
- `object name` is the text description of the object
- `(x1,y1)` are the coordinates of the top-left corner of the box
- `(x2,y2)` are the coordinates of the bottom-right corner of the box

### Visualizing Bounding Boxes

You can visualize these bounding boxes using the `tokenizer.draw_bbox_on_latest_picture()` function:

```python
# For chat model
image = tokenizer.draw_bbox_on_latest_picture(response, history)
if image:
    image.save('output.jpg')
else:
    print("no box detected")

# For base model
image = tokenizer.draw_bbox_on_latest_picture(response)
if image:
    image.save('output.jpg')
else:
    print("no box detected")
```

### Cleaning Bounding Box Annotations

If you want to remove the bounding box annotations from the response:

```python
import re
clean_response = re.sub(r'<ref>(.*?)</ref>(?:<box>.*?</box>)*(?:<quad>.*?</quad>)*', r'\1', response).strip()
```

Sources: [README.md:706-711](), [TUTORIAL.md:178-181](), [TUTORIAL.md:246-252]()

## Working with Int4 Quantized Models

Qwen-VL-Chat also offers an Int4 quantized version (Qwen-VL-Chat-Int4) that provides faster inference with minimal performance degradation.

### Installing Required Packages

```bash
pip install optimum
git clone https://github.com/JustinLin610/AutoGPTQ.git & cd AutoGPTQ
pip install -v .
```

### Loading Quantized Model

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()

# Use normally with tokenizer from before
response, history = model.chat(tokenizer, query=query, history=None)
```

The Int4 model provides approximately 30% faster inference speed and uses about 40% less GPU memory compared to the BF16 model.

Sources: [README.md:849-865](), [README.md:886-898]()

## Error Handling and Common Issues

When using the models, keep in mind:

1. The model requires a GPU with CUDA support for optimal performance
2. For image inputs, ensure the images are accessible at the specified paths
3. If you encounter a "CUDA out of memory" error, consider using the Int4 quantized model

For more troubleshooting information, see the [Troubleshooting and FAQ](#7) section.

Sources: [README.md:1091-1093]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ_ko.md](FAQ_ko.md)
- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_ko.md](TUTORIAL_ko.md)
- [touchstone/README_KO.md](touchstone/README_KO.md)

</details>



## Purpose and Scope

This document covers advanced capabilities of the Qwen-VL models beyond basic usage. It is intended for users who are already familiar with the fundamentals and want to leverage more sophisticated features. This guide explores multi-image processing, grounding capabilities with bounding boxes, text recognition in images, mathematical reasoning with diagrams, and other advanced functionalities.

For instructions on basic model setup and simple usage patterns, see [Basic Usage](#3.1).

Sources: [README.md:151-160]()

## Special Tokens for Advanced Interactions

Before diving into advanced features, it's important to understand the special tokens used by Qwen-VL for multimodal interactions:

| Token | Description | Usage |
|-------|-------------|-------|
| `<img>` and `</img>` | Image delimiters | Surrounds image paths or URLs in input |
| `<ref>` and `</ref>` | Reference text delimiters | Surrounds text describing referenced objects |
| `<box>` and `</box>` | Bounding box delimiters | Contains normalized coordinates (0-1000 range) |
| `Picture id:` | Image identifier | Indicates position of image in multi-image conversations |

For example, when using multiple images, they can be referenced as `Picture 1:`, `Picture 2:`, etc.

Sources: [README.md:965-969](), [TUTORIAL.md:176-181]()

## Multi-Image Processing

Qwen-VL models can process multiple images in a single conversation, allowing for comparison between images and multi-image storytelling.

### Usage Pattern

```mermaid
flowchart LR
    A["Input Preparation"] --> B["Tokenization"]
    B --> C["Model Processing"]
    C --> D["Response Generation"]
    
    subgraph "Input Format"
        E["{'image': 'path/to/image1.jpg'}"]
        F["{'image': 'path/to/image2.jpg'}"]
        G["{'text': 'Compare these images'}"]
    end
    
    E --> A
    F --> A
    G --> A
```

To include multiple images in a conversation, add multiple image entries in your input list:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/first_image.jpg'},
    {'image': 'path/to/second_image.jpg'},
    {'text': 'Compare these two images.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

The model will process both images and can refer to them in its response. This capability allows for:
- Comparing visual features across multiple images
- Analyzing sequences of images (like steps in a process)
- Multi-image storytelling or narrative construction

Sources: [TUTORIAL.md:123-142](), [README.md:948-962]()

## Grounding Capabilities

One of Qwen-VL's most distinctive features is its ability to ground visual concepts by identifying specific regions in images using bounding boxes.

### Understanding Grounding

```mermaid
flowchart TD
    subgraph "Grounding Process"
        A["User Request"] --> B["Object Identification"]
        B --> C["Coordinate Calculation"]
        C --> D["Response Generation with <ref> and <box> tags"]
        D --> E["Visualization"]
    end
    
    subgraph "Box Format"
        F["<ref>object_name</ref><box>(x1,y1),(x2,y2)</box>"]
    end
    
    D --> F
    F --> E
```

### Requesting Bounding Boxes

To have the model identify and locate objects in an image:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'Show me the bounding box for [object_name]'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
# Example output: <ref>object_name</ref><box>(536,509),(588,602)</box>
```

### Visualizing Bounding Boxes

The tokenizer provides a method to visualize the bounding boxes:

```python
image = tokenizer.draw_bbox_on_latest_picture(response, history)
if image:
    image.save('output_with_boxes.jpg')
```

### Extracting Clean Text from Responses with Bounding Boxes

If you need just the text without bounding box annotations:

```python
import re
clean_response = re.sub(r'<ref>(.*?)</ref>(?:<box>.*?</box>)*(?:<quad>.*?</quad>)*', r'\1', response).strip()
```

Sources: [README.md:700-712](), [TUTORIAL.md:146-192](), [TUTORIAL.md:246-260]()

## Grounded Captioning

Qwen-VL can generate image captions that include bounding box information for objects mentioned in the caption.

### Requesting Grounded Captions

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'Generate the caption in English with grounding:'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

The response will include captions with bounding box coordinates for relevant objects:

```
<ref>Person</ref><box>(451,379),(731,806)</box> and<ref>dog</ref><box>(219,424),(576,896)</box> playing on the beach
```

Sources: [TUTORIAL.md:222-260](), [README.md:747-757]()

## Text Recognition in Images

Qwen-VL has strong capabilities for recognizing and understanding text within images, including documents, charts, menus, and signs.

### Document Understanding Process

```mermaid
flowchart LR
    A["Image with Text"] --> B["Visual Processing"]
    B --> C["Text Detection"]
    C --> D["Text Recognition"]
    D --> E["Semantic Understanding"]
    E --> F["Response Generation"]
    
    subgraph "High-Resolution Advantage"
        G["448×448 resolution"]
        H["Improved fine detail capture"]
        I["Better text recognition accuracy"]
    end
    
    G --> B
```

Qwen-VL uses a higher resolution (448×448) compared to many other open-source models (224×224), which significantly improves its ability to recognize and process text in images.

### Example Document QA

For asking questions about text in an image:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/document.jpg'},
    {'text': 'What does this document say about [specific topic]?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Text recognition capabilities are particularly useful for:
- Document question-answering
- Chart and graph analysis
- Menu or product label understanding
- Extracting information from screenshots
- Understanding signage or information displays

Sources: [README.md:427-431](), [TUTORIAL.md:66-99]()

## Mathematical Reasoning with Visual Inputs

Qwen-VL can perform mathematical reasoning based on visual information, such as solving problems presented in diagrams, charts, or images containing numerical data.

### Visual Mathematical Reasoning

To guide the model through complex mathematical reasoning:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/math_problem.jpg'},
    {'text': 'Solve this problem step by step. Think carefully.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Adding phrases like "Think carefully step by step" can improve the model's reasoning process by encouraging a more methodical approach.

Sources: [TUTORIAL.md:98-122]()

## Multi-lingual Support

Qwen-VL supports multiple languages, with particularly strong capabilities in English and Chinese. It can:

1. Process prompts in different languages
2. Recognize text in images in different languages
3. Generate responses in different languages

### Multi-lingual Image Analysis Example

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': '这张图片里有什么？请用英文回答。'}, # "What's in this image? Please answer in English."
])
response, history = model.chat(tokenizer, query=query, history=None)
```

The model can be prompted in one language to analyze images and respond in another language if specifically requested.

Sources: [README.md:155-159](), [TUTORIAL.md:123-145]()

## Controlling Model Output

### Generation Parameters

For more control over the model's responses, you can customize the generation parameters:

```python
# Customize generation parameters
model.generation_config.max_length = 2048
model.generation_config.top_p = 0.8
model.generation_config.temperature = 0.7
```

### Reproducible Results

If you need consistent outputs for testing or applications:

```python
import torch
torch.manual_seed(1234)  # Set a fixed seed for reproducibility
```

This is particularly useful when working with open-ended creative tasks that have inherent randomness.

Sources: [TUTORIAL.md:13-14](), [TUTORIAL.md:134-144]()

## Advanced Conversation Management

### Maintaining Context Across Multiple Turns

For multi-turn conversations that refer back to previously shown images:

```python
# First turn with image
query1 = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'What's in this image?'},
])
response1, history = model.chat(tokenizer, query=query1, history=None)

# Second turn referring to the image without showing it again
query2 = 'Identify and frame the main object.'
response2, history = model.chat(tokenizer, query=query2, history=history)
```

The model maintains the image in context when the history is passed to subsequent turns.

Sources: [TUTORIAL.md:48-63](), [README.md:695-712]()

## Integration with Different Model Versions

Qwen-VL comes in several variants with different capabilities:

| Model Version | Key Features | Best For |
|---------------|--------------|----------|
| Qwen-VL | Base model with vision-language capabilities | Pre-training or custom fine-tuning |
| Qwen-VL-Chat | Aligned conversational model | Interactive applications |
| Qwen-VL-Chat-Int4 | Quantized model (4-bit) | Deployment with memory constraints |
| Qwen-VL-Plus | Enhanced model with improved detail recognition | High-fidelity applications |
| Qwen-VL-Max | Most capable model with advanced reasoning | Complex visual tasks |

The advanced features described in this guide apply to all model versions, but performance may vary, with Qwen-VL-Max offering the best results on complex tasks.

Sources: [README.md:11-27](), [README.md:39-56]()

## Quantization for Efficient Deployment

For memory-constrained environments, Qwen-VL-Chat-Int4 offers a quantized version with similar capabilities but reduced memory footprint.

### Memory and Speed Comparison

| Quantization | Peak Memory (2048 tokens) | Peak Memory (8192 tokens) | Speed (2048 tokens) | Speed (8192 tokens) |
|--------------|----------------------------|----------------------------|---------------------|---------------------|
| BF16         | 22.60GB                    | 28.01GB                    | 28.87 tokens/s      | 24.32 tokens/s      |
| Int4         | 11.82GB                    | 17.23GB                    | 37.79 tokens/s      | 34.34 tokens/s      |

### Loading Quantized Models

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()
```

The quantized model requires additional dependencies:
```bash
pip install optimum
pip install auto-gptq
```

Sources: [README.md:842-901]()

## Common Advanced Usage Patterns

### Handling High-Resolution Images

Qwen-VL's 448×448 resolution enables better detail recognition than many other models, but for extremely detailed images:

1. Focus user queries on specific regions or aspects of the image
2. For text-heavy content, try to ensure text is reasonably sized within the image
3. Consider pre-processing very large images to highlight important areas

### Combining Multiple Advanced Features

The most powerful applications often combine multiple advanced features:

1. Multi-image + Grounding: "Compare these products and highlight the key differences"
2. Text Recognition + Math: "Calculate the total from this receipt"
3. Grounding + Multi-lingual: "用英文描述并标出图中的主要建筑" (Describe and mark the main buildings in this image in English)

Sources: [README.md:155-160](), [README.md:427-431]()

## Troubleshooting Advanced Features

| Issue | Possible Solution |
|-------|-------------------|
| Inaccurate bounding boxes | Use more specific language in prompts; ensure image has good contrast |
| Poor text recognition | Check image resolution and clarity; consider pre-processing to enhance text |
| Inconsistent multi-image analysis | Explicitly reference images as "first image" and "second image" in prompts |
| Memory issues with multiple images | Use the Int4 quantized model; reduce the number of images in conversation |
| Model not following complex instructions | Break down requests into simpler, sequential prompts |

Sources: [README.md:882-901](), [TUTORIAL.md:112-114]()

## Conclusion

The advanced capabilities of Qwen-VL enable sophisticated vision-language applications that go far beyond basic image captioning and question answering. By combining features like multi-image processing, grounding with bounding boxes, text recognition, and mathematical reasoning, developers can create powerful applications that understand and interact with visual content in nuanced ways.

For optimal results with advanced features, experiment with prompt engineering and consider the strengths of different model variants for your specific use case.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_mm/EVALUATION.md](eval_mm/EVALUATION.md)
- [eval_mm/evaluate_vqa.py](eval_mm/evaluate_vqa.py)

</details>



This page documents the evaluation framework and benchmarks used to assess the performance of Qwen-VL models. It covers the evaluation pipeline, supported benchmarks, metrics, and instructions for running evaluations. For fine-tuning information, see [Fine-tuning](#5).

## Evaluation Framework Overview

Qwen-VL models are evaluated across three main dimensions to comprehensively assess their multimodal capabilities:

1. **Standard Benchmarks** - Evaluates core vision-language tasks like captioning, question answering, and object localization
2. **TouchStone** - Assesses overall text-image dialogue capabilities and human alignment
3. **Additional Multimodal Benchmarks** - Tests broader capabilities through MME and SEED-Bench

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        direction TB
        QwenVLModels["Qwen-VL Models"] --> EvalPipeline["Evaluation Pipeline"]
        EvalPipeline --> StandardBenchmarks["Standard Benchmarks"]
        EvalPipeline --> TouchStone["TouchStone Benchmark"]
        EvalPipeline --> OtherBenchmarks["Additional Benchmarks"]
        
        StandardBenchmarks --> Captioning["Image Captioning"]
        StandardBenchmarks --> GeneralVQA["General VQA"]
        StandardBenchmarks --> TextVQA["Text-oriented VQA"]
        StandardBenchmarks --> RefExp["Referring Expression"]
        
        TouchStone --> ENEval["English Evaluation"]
        TouchStone --> CNEval["Chinese Evaluation"]
        
        OtherBenchmarks --> MME["MME Benchmark"]
        OtherBenchmarks --> SEED["SEED-Bench"]
    end
```

Sources: [README.md:174-193](), [eval_mm/EVALUATION.md:1-9]()

## Evaluation Scripts

Qwen-VL provides dedicated evaluation scripts for different types of tasks:

```mermaid
flowchart LR
    subgraph "Evaluation Scripts"
        direction LR
        evalVQA["evaluate_vqa.py"] --> VQATasks["VQA Tasks\n(VQAv2, OK-VQA, etc.)"]
        evalCaption["evaluate_caption.py"] --> CaptionTasks["Captioning Tasks\n(Flickr30K, NoCaps)"]
        evalGrounding["evaluate_grounding.py"] --> GroundingTasks["Grounding Tasks\n(RefCOCO, RefCOCO+, etc.)"]
        evalMC["evaluate_multiple_choice.py"] --> MCTasks["Multiple Choice Tasks\n(ScienceQA)"]
    end
```

Sources: [eval_mm/EVALUATION.md:1-9](), [eval_mm/evaluate_vqa.py:1-20]()

## Standard Benchmarks

### Image Captioning

Qwen-VL is evaluated on zero-shot image captioning performance using the following datasets:

| Dataset | Description | Metric |
|---------|-------------|--------|
| NoCaps | Novel object captioning | CIDEr |
| Flickr30K | Image description with Karpathy splits | CIDEr, BLEU, etc. |

To evaluate on these datasets, the `evaluate_caption.py` script is used:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_caption.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset flickr \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:196-210](), [eval_mm/EVALUATION.md:10-92]()

### General Visual Question Answering

General VQA benchmarks test the model's ability to answer questions about images:

| Dataset | Description | Metric |
|---------|-------------|--------|
| VQAv2 | General question answering | VQA Score |
| OK-VQA | Knowledge-based VQA | VQA Score |
| GQA | Compositional visual reasoning | Accuracy |
| SciQA-Img | Science domain questions | Accuracy |
| VizWiz | Questions from visually impaired users | VQA Score |

The evaluation is performed using the `evaluate_vqa.py` script:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_vqa.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset vqav2_val \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:202-216](), [eval_mm/EVALUATION.md:94-156](), [eval_mm/evaluate_vqa.py:16-52]()

### Text-oriented Visual Question Answering

Text-oriented VQA benchmarks specifically test the model's ability to recognize and reason about text in images:

| Dataset | Description | Metric |
|---------|-------------|--------|
| TextVQA | Questions about text in images | VQA Score |
| DocVQA | Document understanding | ANLS |
| ChartQA | Chart understanding | Relaxed Accuracy |
| AI2D | Diagram understanding | Accuracy |
| OCR-VQA | OCR-based questions | Accuracy |

These evaluations also use the `evaluate_vqa.py` script with different dataset parameters:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_vqa.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset textvqa_val \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:361-431](), [eval_mm/EVALUATION.md:206-512](), [eval_mm/evaluate_vqa.py:39-109]()

### Referring Expression Comprehension

These benchmarks evaluate the model's ability to localize objects in images based on natural language descriptions:

| Dataset | Description | Splits |
|---------|-------------|--------|
| RefCOCO | Object localization | val, testA, testB |
| RefCOCO+ | No location words | val, testA, testB |
| RefCOCOg | Longer descriptions | val-u, test-u |
| GRIT | General referring expressions | refexp |

Evaluation uses the `evaluate_grounding.py` script:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_grounding.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset refcoco_val \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:432-588](), [eval_mm/EVALUATION.md:560-672]()

## Evaluation Pipeline Architecture

The evaluation pipeline follows a consistent pattern across different benchmarks:

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        direction TB
        DataPrep["Data Preparation"] --> DataLoader["Dataset & DataLoader"]
        DataLoader --> ModelInference["Model Inference"]
        ModelInference --> MetricCalc["Metric Calculation"]
        MetricCalc --> Results["Results Aggregation"]
    end
    
    subgraph "VQA Evaluation Components"
        direction TB
        VQADataset["VQADataset Class"] --> CollateFunc["collate_fn"]
        CollateFunc --> ModelGen["model.generate()"]
        ModelGen --> Answer["Answer Extraction"]
        Answer --> MetricEval["Metric Evaluation\n(VQA Score, ANLS, etc.)"]
    end
```

Sources: [eval_mm/evaluate_vqa.py:182-422]()

## TouchStone Evaluation

TouchStone is a custom benchmark developed to evaluate the overall text-image dialogue capabilities and human alignment of multimodal models. This benchmark works by using GPT-4 as a judge to rate model responses.

Key features of the TouchStone benchmark:

- Covers 300+ images and 800+ questions across 27 categories
- Includes tasks like attribute Q&A, celebrity recognition, poetry writing, multi-image analysis
- Provides detailed human annotations for images that GPT-4 cannot directly view
- Supports both English and Chinese evaluation

Recent results show Qwen-VL-Chat's performance:

| Model | English Score | Chinese Score |
|-------|---------------|---------------|
| PandaGPT | 488.5 | - |
| MiniGPT4 | 531.7 | - |
| InstructBLIP | 552.4 | - |
| LLaMA-AdapterV2 | 590.1 | - |
| LLaVA | 602.7 | - |
| mPLUG-Owl | 605.4 | - |
| VisualGLM | - | 247.1 |
| Qwen-VL-Chat | 645.2 | 401.2 |
| Qwen-VL-Chat-1.1 | 711.6 | 481.7 |

For detailed information about running TouchStone evaluations, see the `touchstone/README.md` file in the repository.

Sources: [README.md:596-623]()

## Additional Multimodal Benchmarks

### MME Benchmark

MME (Multimodal E-valuation) is a comprehensive benchmark for evaluating multimodal large language models across:

- **Perception Tasks**: Existence, count, position, color, poster, celebrity, scene, landmark, artwork, OCR
- **Cognition Tasks**: Commonsense reasoning, numerical calculation, text translation, code reasoning

Qwen-VL-Chat achieves state-of-the-art results on both perception and cognition tracks. Full details and instructions are available in the `eval_mm/mme/EVAL_MME.md` file.

Sources: [README.md:627-638]()

### SEED-Bench

SEED-Bench is a multimodal benchmark containing 19K multiple-choice questions with human annotations. It covers 12 evaluation dimensions for both image and video understanding.

Key features:
- Comprehensive evaluation of visual understanding capabilities
- Support for both image and video inputs
- Multiple-choice format for standardized evaluation

Qwen-VL and Qwen-VL-Chat achieve state-of-the-art results on SEED-Bench. Full evaluation details are in the `eval_mm/seed_bench/EVAL_SEED.md` file.

Sources: [README.md:640-648]()

## Evaluation Metrics

Qwen-VL uses various metrics depending on the task being evaluated:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        direction TB
        Metrics["Metrics"] --> CaptionMetrics["Captioning Metrics"]
        Metrics --> VQAMetrics["VQA Metrics"]
        Metrics --> GroundingMetrics["Grounding Metrics"]
        Metrics --> AlignmentMetrics["Alignment Metrics"]
        
        CaptionMetrics --> CIDEr["CIDEr"]
        CaptionMetrics --> BLEU["BLEU"]
        
        VQAMetrics --> VQAScore["VQA Score"]
        VQAMetrics --> ANLS["ANLS (Doc VQA)"]
        VQAMetrics --> RelaxedAccuracy["Relaxed Accuracy (ChartQA)"]
        VQAMetrics --> ExactAccuracy["Exact Match Accuracy"]
        
        GroundingMetrics --> IoU["IoU-based Accuracy"]
        
        AlignmentMetrics --> TouchStoneScore["TouchStone Score"]
    end
```

Key metrics implementation details:

1. **VQA Score**: Standard metric for VQA that considers answer synonyms and multiple ground truths
2. **ANLS (Average Normalized Levenshtein Similarity)**: Used for document VQA tasks
3. **Relaxed Accuracy**: Used for numerical answers, allowing a 5% error margin
4. **IoU-based Accuracy**: Used for grounding tasks (bounding box prediction)

Sources: [eval_mm/evaluate_vqa.py:113-180]()

## Running Evaluations

### Data Preparation

Before running evaluations, you need to prepare the benchmark datasets. The repository provides detailed data preparation instructions for each benchmark in the `eval_mm/EVALUATION.md` file.

For example, to prepare the Flickr30K dataset:

```bash
mkdir -p data/flickr && cd data/flickr

# download images from https://bryanplummer.com/Flickr30kEntities/

# download converted files
wget https://ofasys-wlcb.oss-cn-wulanchabu.aliyuncs.com/Qwen-VL/evaluation/flickr30k/flickr30k_karpathy_test.json
wget https://ofasys-wlcb.oss-cn-wulanchabu.aliyuncs.com/Qwen-VL/evaluation/flickr30k/flickr30k_karpathy_train.json
```

Sources: [eval_mm/EVALUATION.md:14-28]()

### Execution Commands

Each benchmark has specific execution commands using the appropriate evaluation script. Generally, the evaluation scripts support distributed evaluation using PyTorch's distributed data parallel.

Basic command structure:

```bash
python -m torch.distributed.launch --use-env \
    --nproc_per_node ${NPROC_PER_NODE:-8} \
    --nnodes ${WORLD_SIZE:-1} \
    --node_rank ${RANK:-0} \
    --master_addr ${MASTER_ADDR:-127.0.0.1} \
    --master_port ${MASTER_PORT:-12345} \
    evaluate_TASK.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset DATASET_NAME \
    --batch-size BATCH_SIZE \
    --num-workers NUM_WORKERS
```

where:
- `evaluate_TASK.py` is one of: `evaluate_caption.py`, `evaluate_vqa.py`, `evaluate_grounding.py`, `evaluate_multiple_choice.py`
- `DATASET_NAME` is the specific dataset identifier (e.g., "flickr", "vqav2_val", "refcoco_val")
- `/PATH/TO/CHECKPOINT` is the path to the Qwen-VL model checkpoint

Sources: [eval_mm/EVALUATION.md:32-48](), [eval_mm/evaluate_vqa.py:254-422]()

## Evaluation System Architecture

The evaluation system is designed to work with distributed computing environments to efficiently process large benchmark datasets:

```mermaid
flowchart TD
    subgraph "Evaluation System Architecture"
        direction TB
        ModelLoad["Load Model & Tokenizer"] --> DatasetInit["Initialize Dataset"]
        DatasetInit --> DistributedSampler["InferenceSampler (Distributed)"]
        DistributedSampler --> DataLoaderSetup["DataLoader Setup"]
        DataLoaderSetup --> ModelInference["Model Inference Loop"]
        ModelInference --> GatherResults["Gather Distributed Results"]
        GatherResults --> MetricCalculation["Calculate Metrics"]
    end
```

Key components:
1. **Dataset Classes**: Custom implementations for each benchmark type
2. **InferenceSampler**: Handles distributed dataset partitioning
3. **Distributed Evaluation**: Uses PyTorch's distributed module for parallel processing
4. **Results Aggregation**: Collects results from all distributed processes
5. **Metric Calculation**: Task-specific metrics implementation

Sources: [eval_mm/evaluate_vqa.py:193-252](), [eval_mm/evaluate_vqa.py:361-422]()

## Integration With Development Workflow

The evaluation framework is designed to facilitate model improvement through iterative development:

```mermaid
flowchart LR
    subgraph "Model Development Cycle"
        direction LR
        ModelTraining["Model Training"] --> Evaluation["Comprehensive Evaluation"]
        Evaluation --> Analysis["Performance Analysis"]
        Analysis --> ModelRefinement["Model Refinement"]
        ModelRefinement --> ModelTraining
    end
```

The evaluation results from this framework have been critical to showcasing Qwen-VL's capabilities, showing its competitive performance against other state-of-the-art models across diverse benchmarks. The model's performance on these benchmarks validates its effectiveness as a versatile vision-language model.

Sources: [README.md:195-649]()

---

# Page: MME Benchmark

# MME Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_mm/mme/EVAL_MME.md](eval_mm/mme/EVAL_MME.md)
- [eval_mm/mme/cognition.jpg](eval_mm/mme/cognition.jpg)
- [eval_mm/mme/eval.py](eval_mm/mme/eval.py)
- [eval_mm/mme/get_images.py](eval_mm/mme/get_images.py)
- [eval_mm/mme/perception.jpg](eval_mm/mme/perception.jpg)

</details>



This document provides technical details about the MME (Multimodal Evaluation) Benchmark as implemented in the Qwen-VL repository. It explains the benchmark's structure, how it evaluates Qwen-VL-Chat's multimodal capabilities, and the process for reproducing evaluation results. For information about other evaluation methods, see [SEED-Bench](#4.2) and [TouchStone](#4.3).

## 1. Overview of MME Benchmark

MME is a comprehensive evaluation benchmark designed specifically for multimodal large language models. It measures two primary dimensions of capabilities:

1. **Perception**: Ability to understand and analyze visual information
2. **Cognition**: Ability to reason and perform complex tasks using multimodal information

The benchmark consists of 14 distinct subtasks spread across these two dimensions, providing a holistic assessment of a model's multimodal capabilities.

```mermaid
flowchart TD
    subgraph "MME Benchmark Structure"
        MME["MME Benchmark"]
        
        Perception["Perception Evaluation"]
        Cognition["Cognition Evaluation"]
        
        MME --> Perception
        MME --> Cognition
        
        subgraph "Perception Tasks"
            Existence["existence"]
            Count["count"]
            Position["position"]
            Color["color"]
            Poster["posters"]
            Celebrity["celebrity"]
            Scene["scene"]
            Landmark["landmark"]
            Artwork["artwork"]
            OCR["OCR"]
        end
        
        subgraph "Cognition Tasks"
            CommonsenseReasoning["commonsense_reasoning"]
            NumericalCalculation["numerical_calculation"]
            TextTranslation["text_translation"]
            CodeReasoning["code_reasoning"]
        end
        
        Perception --> Existence
        Perception --> Count
        Perception --> Position
        Perception --> Color
        Perception --> Poster
        Perception --> Celebrity
        Perception --> Scene
        Perception --> Landmark
        Perception --> Artwork
        Perception --> OCR
        
        Cognition --> CommonsenseReasoning
        Cognition --> NumericalCalculation
        Cognition --> TextTranslation
        Cognition --> CodeReasoning
    end
```

Sources: [eval_mm/mme/EVAL_MME.md:3-4]()

## 2. Qwen-VL Performance on MME

Qwen-VL-Chat has achieved state-of-the-art performance on both perception and cognition evaluations within the MME benchmark.

### 2.1 Perception Evaluation Results

| Rank | Model | Version | Score |
|:----:|:---------------:|:------------------------:|:-------:|
| 1 | **Qwen-VL-Chat** | **Qwen-7B** | **1487.57** |
| 2 | Skywork-MM | Skywork-MM-13B | 1419.08 |
| 3 | MMICL | FlanT5xxl | 1376.00 |
| 4 | Lynx | vicuna-7b | 1373.23 |
| 5 | BLIVA | FlanT5xxl | 1337.73 |

### 2.2 Cognition Evaluation Results

| Rank | Model | Version | Score |
|:----:|:----------------:|:--------------:|:----------:|
| 1 | **Qwen-VL-Chat** | **Qwen-7B** | **360.71** |
| 2 | MMICL | FlanT5xxl | 360.36 |
| 3 | Skywork-MM | Skywork-MM-13B | 356.43 |
| 4 | BLIVA | FlanT5xxl | 331.43 |
| 5 | LRV-Instruction | LRV-7B | 328.21 |

### 2.3 Detailed Score Breakdown

```
=========== Perception ===========
total score: 1487.576330532213 

         existence  score: 158.33333333333331
         count  score: 150.0
         position  score: 128.33333333333334
         color  score: 170.0
         posters  score: 178.57142857142856
         celebrity  score: 120.58823529411764
         scene  score: 152.25
         landmark  score: 164.0
         artwork  score: 125.5
         OCR  score: 140.0


=========== Cognition ===========
total score: 360.71428571428567 

         commonsense_reasoning  score: 130.7142857142857
         numerical_calculation  score: 40.0
         text_translation  score: 147.5
         code_reasoning  score: 42.5
```

Sources: [eval_mm/mme/EVAL_MME.md:5-52]()

## 3. MME Evaluation Integration with Qwen-VL

The following diagram illustrates how the MME benchmark integrates with the Qwen-VL-Chat model for evaluation:

```mermaid
flowchart TD
    subgraph "MME Evaluation Pipeline"
        MME_Benchmark["MME Benchmark"]
        
        subgraph "Data Preparation"
            MME_Dataset["MME Dataset"]
            GetImages["get_images.py"]
            Images["Organized Images"]
            
            MME_Dataset --> GetImages
            GetImages --> Images
        end
        
        subgraph "Evaluation Process"
            ImageFolder["Images by Category"]
            EvalScript["eval.py"]
            QwenModel["Qwen-VL-Chat Model"]
            TokenizerMod["Qwen-VL Tokenizer"]
            ResultsFile["Model Responses"]
            
            ImageFolder --> EvalScript
            EvalScript --> |"load model"| QwenModel
            EvalScript --> |"load tokenizer"| TokenizerMod
            QwenModel --> |"model.chat()"| ResultsFile
        end
        
        subgraph "Score Calculation"
            MmeCalculation["calculation.py (MME tool)"]
            ResultsDir["Results Directory"]
            FinalScores["Perception & Cognition Scores"]
            
            ResultsFile --> ResultsDir
            ResultsDir --> MmeCalculation
            MmeCalculation --> FinalScores
        end
        
        MME_Benchmark --> Data Preparation
        Data Preparation --> Evaluation Process
        Evaluation Process --> Score Calculation
    end
```

Sources: [eval_mm/mme/eval.py](), [eval_mm/mme/get_images.py](), [eval_mm/mme/EVAL_MME.md:54-59]()

## 4. Implementation Details

### 4.1 Evaluation Configuration

The evaluation uses specific configuration settings to ensure consistent and reliable results:

```python
# Model initialization settings
checkpoint = 'Qwen/Qwen-VL-Chat'
tokenizer = AutoTokenizer.from_pretrained(checkpoint, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    checkpoint, device_map='cuda', trust_remote_code=True).eval()

# Generation configuration
model.generation_config = GenerationConfig.from_pretrained(checkpoint, trust_remote_code=True)
model.generation_config.top_p = 0.01  # Set to very low for deterministic outputs
```

Sources: [eval_mm/mme/eval.py:7-13]()

### 4.2 Evaluation Process

The evaluation process follows these steps:

1. **Data Preparation**: Organize the MME benchmark images into appropriate directories
2. **Model Evaluation**: Run the model on each test example, storing responses
3. **Score Calculation**: Use the MME tool to calculate perception and cognition scores

```mermaid
sequenceDiagram
    participant GetImages as "get_images.py"
    participant EvalScript as "eval.py"
    participant QwenModel as "Qwen-VL-Chat Model"
    participant MmeCalc as "MME calculation.py"
    
    Note over GetImages: Reorganize benchmark images
    
    GetImages->>GetImages: Create category folders
    GetImages->>GetImages: Copy images to appropriate folders
    
    Note over EvalScript: Evaluate model on MME examples
    
    EvalScript->>QwenModel: Load model and tokenizer
    loop For each task file
        loop For each example
            EvalScript->>QwenModel: Query with image and question
            QwenModel-->>EvalScript: Generate response
            EvalScript->>EvalScript: Save response to output file
        end
    end
    
    Note over MmeCalc: Calculate benchmark scores
    
    MmeCalc->>MmeCalc: Process model responses
    MmeCalc->>MmeCalc: Calculate perception scores
    MmeCalc->>MmeCalc: Calculate cognition scores
    MmeCalc->>MmeCalc: Generate final report
```

Sources: [eval_mm/mme/EVAL_MME.md:54-59](), [eval_mm/mme/eval.py](), [eval_mm/mme/get_images.py]()

### 4.3 Core Evaluation Script

The `eval.py` script processes each task file from the MME benchmark and evaluates the Qwen-VL-Chat model on each example:

```python
# Process each task file
for filename in os.listdir(root):
    with open(os.path.join(root, filename), 'r') as fin, open(os.path.join(output, filename), 'w') as fout:
        lines = fin.read().splitlines()
        filename = filename.replace('.txt', '')
        for line in tqdm(lines):
            img, question, gt = line.strip().split('\t')
            img_path = os.path.join('images', filename, img)
            assert os.path.exists(img_path), img_path
            
            # Format query with image and question
            query = f'<img>{img_path}</img>\n{question}'
            
            # Get model response
            response, _ = model.chat(tokenizer, query=query, history=None)
            
            # Save results
            print(img, question, gt, response, sep='\t', file=fout)
```

Sources: [eval_mm/mme/eval.py:19-30]()

### 4.4 Image Organization Script

The `get_images.py` script organizes the MME benchmark images into the appropriate directory structure required for evaluation:

```python
# Example of image organization for different tasks
os.system('mkdir images/artwork')
os.system('cp ../MME_Benchmark_release/artwork/questions_answers_YN/* images/artwork/')
with open('LaVIN/artwork.txt') as fin:
    paths = [ line.strip().split('\t', 1)[0] for line in fin ]
    paths = list(set(paths))
    for path in tqdm(paths):
        os.system(f'cp ../MME_Benchmark_release/artwork/images/toy_dataset/{path} images/artwork/{path}')

# Similar operations for other task categories
os.system('mkdir images/celebrity')
os.system('cp ../MME_Benchmark_release/celebrity/images/* images/celebrity/')

# Direct copy for some categories
os.system('cp -r ../MME_Benchmark_release/count images/')
os.system('cp -r ../MME_Benchmark_release/existence images/')
```

Sources: [eval_mm/mme/get_images.py:8-47]()

## 5. How to Reproduce MME Benchmark Results

To reproduce the MME benchmark evaluation results for Qwen-VL-Chat, follow these steps:

1. Download MME images and evaluation tools from the [MME repository](https://github.com/BradyFU/Awesome-Multimodal-Large-Language-Models/blob/Evaluation/README.md)
2. Rearrange images by executing `python get_images.py`
3. Evaluate Qwen-VL-Chat by executing `python eval.py`
4. Calculate MME results by executing `python calculation.py --results_dir Qwen-VL-Chat`

Sources: [eval_mm/mme/EVAL_MME.md:54-59]()

## 6. Benchmark Position in the Evaluation Framework

The MME benchmark is one component of the broader evaluation framework used to assess Qwen-VL models:

```mermaid
flowchart LR
    subgraph "Qwen-VL Evaluation Framework"
        EvalMethods["Evaluation Methods"]
        
        subgraph "Benchmarks"
            MME["MME Benchmark"]
            SEED["SEED-Bench"]
            TouchStone["TouchStone"]
        end
        
        subgraph "Evaluation Scripts"
            CapEval["evaluate_caption.py"]
            VQAEval["evaluate_vqa.py"]
            GroundEval["evaluate_grounding.py"]
            MCEval["evaluate_multiple_choice.py"]
            MMEEval["eval.py (MME)"]
        end
        
        EvalMethods --> Benchmarks
        EvalMethods --> "Evaluation Scripts"
        
        MME --> MMEEval
        
        subgraph "MME Evaluation Dimensions"
            Perception["Perception Tasks (10)"]
            Cognition["Cognition Tasks (4)"]
        end
        
        MME --> Perception
        MME --> Cognition
    end
```

Sources: [eval_mm/mme/EVAL_MME.md:3-4]()

The MME benchmark plays a crucial role in the overall evaluation of Qwen-VL models by providing a comprehensive assessment of both perception and cognition capabilities, complementing other benchmarks and evaluation methodologies.

---

# Page: SEED-Bench

# SEED-Bench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_mm/seed_bench/EVAL_SEED.md](eval_mm/seed_bench/EVAL_SEED.md)
- [eval_mm/seed_bench/eval.py](eval_mm/seed_bench/eval.py)
- [eval_mm/seed_bench/leaderboard.jpg](eval_mm/seed_bench/leaderboard.jpg)
- [eval_mm/seed_bench/trans.py](eval_mm/seed_bench/trans.py)

</details>



SEED-Bench is a comprehensive multimodal benchmark used to evaluate the vision-language capabilities of the Qwen-VL model series. This page explains how SEED-Bench is structured, how Qwen-VL models are evaluated on it, and how to reproduce the benchmark results.

## 1. Overview

SEED-Bench (Semantic Evaluation for Embodied Decisions Benchmark) is a multimodal benchmark consisting of approximately 19,000 multiple-choice questions with accurate human annotations. It covers 12 evaluation dimensions including both image and video understanding tasks. The benchmark serves as a standardized way to assess the performance of multimodal large language models (MLLMs) like Qwen-VL.

Qwen-VL and Qwen-VL-Chat have achieved state-of-the-art results on this benchmark, demonstrating strong performance across various visual understanding dimensions without specific video training.

Sources: [eval_mm/seed_bench/EVAL_SEED.md:1-9](), [README.md:144-146]()

## 2. Benchmark Structure

SEED-Bench is organized into 12 evaluation dimensions:
- Dimensions 1-9: Image understanding tasks
- Dimensions 10-12: Video understanding tasks

Each question in SEED-Bench follows a multiple-choice format with four options (A, B, C, D). The benchmark evaluates both perceptual capabilities (recognizing objects, actions, etc.) and cognitive abilities (reasoning about visual content).

```mermaid
flowchart TD
    subgraph "SEED-Bench Structure"
        SB["SEED-Bench\n(19K questions)"]
        IMG["Image Understanding\n(Dimensions 1-9)"]
        VID["Video Understanding\n(Dimensions 10-12)"]
        
        SB --> IMG
        SB --> VID
        
        subgraph "Image Dimensions"
            I1["Dim 1: Object\nRecognition"]
            I2["Dim 2: Object\nCounting"]
            I3["Dim 3: Position\nRecognition"]
            I4["Dim 4: Scene\nUnderstanding"]
            I5["Dim 5: Action\nRecognition"]
            I6["Dim 6: Attribute\nRecognition"]
            I7["Dim 7: Spatial\nRelation"]
            I8["Dim 8: OCR\nCapability"]
            I9["Dim 9: Commonsense\nReasoning"]
        end
        
        subgraph "Video Dimensions"
            V10["Dim 10: Action\nRecognition"]
            V11["Dim 11: Procedure\nUnderstanding"]
            V12["Dim 12: Event\nPrediction"]
        end
        
        IMG --> I1 & I2 & I3 & I4 & I5 & I6 & I7 & I8 & I9
        VID --> V10 & V11 & V12
    end
```

Sources: [eval_mm/seed_bench/EVAL_SEED.md:1-9](), [eval_mm/seed_bench/trans.py:29-39]()

## 3. Performance of Qwen-VL on SEED-Bench

Qwen-VL models have achieved state-of-the-art results on SEED-Bench, demonstrating their strong multimodal capabilities. The leaderboard shows Qwen-VL outperforming many competing models across both image and video understanding dimensions.

The performance highlights Qwen-VL's capabilities even in video understanding, despite not being explicitly trained on video data. The model generalizes from its image understanding capabilities to process video frames in a zero-shot manner.

Sources: [README.md:144-147](), [eval_mm/seed_bench/EVAL_SEED.md:1-9]()

## 4. Video Understanding Approach

An interesting aspect of Qwen-VL's approach to SEED-Bench is its handling of video understanding tasks. Despite not being trained on video data, Qwen-VL processes videos by:

1. Uniformly sampling frames from the video (typically 4 or 8 frames)
2. Treating these frames as separate images
3. Stitching them together in the context window as a sequence of images
4. Analyzing the combined multi-image input to answer video-related questions

This approach allows Qwen-VL to leverage its image understanding capabilities for video tasks in a zero-shot manner.

```mermaid
flowchart LR
    subgraph "Video Processing Pipeline"
        V["Input Video"]
        F["Frame\nExtraction"]
        FS["Frame\nSampling"]
        S["Image\nSequence"]
        P["Prompt\nFormatting"]
        M["Qwen-VL\nModel"]
        A["Multiple Choice\nAnswer"]
        
        V -->|"VideoReader/PyAV"| F
        F -->|"Uniform sampling"| FS
        FS -->|"4-8 frames"| S
        S -->|"<img>frame1.jpg</img>\n<img>frame2.jpg</img>..."| P
        P -->|"Question + Options"| M
        M -->|"Inference"| A
    end
```

Sources: [eval_mm/seed_bench/EVAL_SEED.md:11-20](), [eval_mm/seed_bench/trans.py:76-159]()

## 5. Evaluation Process

The SEED-Bench evaluation process follows a specific pipeline:

```mermaid
flowchart TD
    subgraph "SEED-Bench Evaluation Pipeline"
        D1["SEED-Bench.json\n(Questions)"]
        D2["Image Files\n(dims 1-9)"]
        D3["Video Files\n(dims 10-12)"]
        T["trans.py\n(Data Processing)"]
        IJ["image_input.jsonl"]
        VJ["video_input_N.jsonl"]
        E["eval.py\n(Model Evaluation)"]
        R["Results File"]
        
        D1 --> T
        D2 --> T
        D3 --> T
        T -->|"Format images"| IJ
        T -->|"Extract frames"| VJ
        IJ --> E
        VJ --> E
        E -->|"Multiple-choice\npredictions"| R
    end
```

The evaluation consists of the following steps:

1. **Data Preparation**: Using `trans.py` to process the SEED-Bench dataset into the required format for Qwen-VL
   - For images: Format with appropriate prompts
   - For videos: Extract frames, save them as images, and format with prompts

2. **Model Inference**: Using `eval.py` to run the Qwen-VL model on the processed data
   - Load the model and tokenizer
   - Process multiple-choice questions in batches
   - Compute loss for each answer option
   - Select the option with the lowest loss

3. **Results Collection**: Aggregating and analyzing the predictions

Sources: [eval_mm/seed_bench/eval.py:92-179](), [eval_mm/seed_bench/EVAL_SEED.md:44-93]()

## 6. Technical Implementation

### 6.1 Data Processing

The `trans.py` script handles the preparation of SEED-Bench data for evaluation:

- Processes image questions from dimensions 1-9
- Extracts frames from videos for dimensions 10-12
- Creates input files in a JSON format that can be processed by the evaluation script

For video questions, frames are extracted using either Decord (for dimensions 10-11) or PyAV (for dimension 12), depending on the specific format requirements.

Example of a formatted image question:
```
{
  "question_id": "i123",
  "prompt": "<img>/path/to/image.jpg</img>\nQuestion: What color is the car?\nOptions: A. Red\nB. Blue\nC. Green\nD. Yellow\nAnswer:",
  "answer": "B"
}
```

Example of a formatted video question:
```
{
  "question_id": "v456",
  "prompt": "<img>video_frame_1.jpg</img>\n<img>video_frame_2.jpg</img>\n<img>video_frame_3.jpg</img>\n<img>video_frame_4.jpg</img>\nQuestion: What action is being performed?\nOptions: A. Running\nB. Jumping\nC. Dancing\nD. Swimming\nAnswer:",
  "answer": "C"
}
```

Sources: [eval_mm/seed_bench/trans.py:1-159](), [eval_mm/seed_bench/EVAL_SEED.md:44-52]()

### 6.2 Model Evaluation

The `eval.py` script implements the evaluation logic:

1. **Data Loading**: The `MultipleChoiceDataste` class loads the processed questions and prepares them for model inference.

2. **Inference**: For each question:
   - The prompt and each answer option are tokenized
   - The model computes the loss for each option
   - The option with the lowest loss is selected as the prediction

3. **Distributed Evaluation**: The script supports distributed evaluation across multiple GPUs using PyTorch's distributed computing capabilities.

4. **Results Collection**: The predictions are saved to a file and the overall accuracy is calculated.

The model uses a greedy decoding strategy by setting the `top_p` parameter to a very low value (0.01).

| Parameter | Value | Purpose |
|-----------|-------|---------|
| batch-size | 4 (image) / 2 (video) | Number of questions processed in parallel |
| num-workers | 2 (image) / 1 (video) | Number of data loading workers |
| top_p | 0.01 | Ensures deterministic, greedy decoding |

Sources: [eval_mm/seed_bench/eval.py:11-179](), [eval_mm/seed_bench/EVAL_SEED.md:52-93]()

## 7. Reproducing SEED-Bench Results

To reproduce the SEED-Bench evaluation results with Qwen-VL models, follow these steps:

1. **Download the Dataset**:
   - Download SEED-Bench.json from the official repository
   - Download the image and video files for all 12 dimensions following the [official instructions](https://github.com/AILab-CVC/SEED-Bench/blob/main/DATASET.md)

2. **Prepare Input Files**:
   - Update the paths in `trans.py` to point to your downloaded data
   - Run `trans.py` to generate the input files

3. **Run Evaluation**:
   - Use the provided commands to evaluate on image and video questions
   - For distributed evaluation, adjust the `NPROC_PER_NODE` variable based on your available GPUs

4. **Collect Results**:
   - Combine the image and video results using the provided commands
   - The final file can be submitted to the SEED-Bench leaderboard

The evaluation can be performed with either Qwen-VL or Qwen-VL-Chat models by specifying the appropriate checkpoint path.

Sources: [eval_mm/seed_bench/EVAL_SEED.md:29-93]()

## 8. Conclusion

SEED-Bench provides a comprehensive evaluation of Qwen-VL's multimodal capabilities across various image and video understanding tasks. The benchmark results demonstrate that Qwen-VL achieves state-of-the-art performance, even on video understanding tasks despite not being explicitly trained on video data.

The evaluation infrastructure in the Qwen-VL repository allows for reproducible benchmark results and serves as a valuable tool for assessing model improvements. The zero-shot video understanding approach showcases the model's ability to generalize from image understanding to temporal visual content.

Sources: [README.md:144-147](), [eval_mm/seed_bench/EVAL_SEED.md:1-9]()

---

# Page: TouchStone

# TouchStone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ_ko.md](FAQ_ko.md)
- [TUTORIAL_ko.md](TUTORIAL_ko.md)
- [touchstone/README.md](touchstone/README.md)
- [touchstone/README_CN.md](touchstone/README_CN.md)
- [touchstone/README_JA.md](touchstone/README_JA.md)
- [touchstone/README_KO.md](touchstone/README_KO.md)

</details>



## Introduction

TouchStone is a comprehensive assessment framework for multimodal language models (LVLMs) used within the Qwen-VL ecosystem. This framework automates the evaluation of multimodal dialogue quality by converting visual information into text annotations and leveraging advanced language models as judges without manual intervention. TouchStone goes beyond basic recognition and comprehension to evaluate complex capabilities including literary creation and multi-image analysis.

This page describes the TouchStone benchmark, its dataset composition, evaluation methodology, and its role in assessing Qwen-VL's capabilities. For information about other evaluation frameworks used with Qwen-VL, see [MME Benchmark](#4.1) and [SEED-Bench](#4.2).

Sources: [touchstone/README.md:13-13]()

## Dataset Overview

TouchStone evaluates LVLMs across five key capability dimensions, with each dimension containing multiple sub-tasks that increase in difficulty from perception to cognition to creativity. The dataset contains over 800 questions across 27 categories.

```mermaid
flowchart TD
    subgraph "TouchStone Evaluation Dimensions"
        A["Basic Descriptive Ability"] --> A1["Simple Description"]
        A --> A2["Detailed Description"]
        
        B["Visual Recognition Ability"] --> B1["Attribute QA"]
        B --> B2["Movie/TV Recognition"]
        B --> B3["Art Recognition"]
        B --> B4["Landmark Recognition"]
        B --> B5["Celebrity Recognition"]
        B --> B6["Emotion Recognition"]
        B --> B7["Text Recognition"]
        B --> B8["Object Recognition"]
        B --> B9["Structure Content Recognition"]
        
        C["Visual Comprehension Ability"] --> C1["Style Appreciation"]
        C --> C2["Abstract Image Understanding"]
        C --> C3["Meme Understanding"]
        C --> C4["Image Analysis"]
        C --> C5["Chart Analysis"]
        C --> C6["General Problem-Solving"]
        C --> C7["Reasoning QA"]
        
        D["Visual Storytelling Ability"] --> D1["Writing Emails"]
        D --> D2["Poetry"]
        D --> D3["Stories"]
        D --> D4["Ads/Commodity Recommendations"]
        D --> D5["Brainstorming"]
        
        E["Multi-Image Analysis Ability"] --> E1["Comparing Two/Multiple Images"]
        E --> E2["Summarizing Multiple Image Information"]
        E --> E3["Comparing Commodities"]
        E --> E4["Step-by-Step Analysis of Images"]
    end
```

### Dimension Descriptions:

1. **Basic Descriptive Ability**: Evaluates how well a model can describe image information, from simple short phrases to detailed descriptions about scene attributes and relationships.

2. **Visual Recognition Ability**: Tests the model's ability to recognize objects or scenes and infer relevant information, including specialized recognition tasks for various domains.

3. **Visual Comprehension Ability**: Assesses the model's understanding of image meaning and associated tasks, including abstract reasoning and problem-solving.

4. **Visual Storytelling Ability**: Measures the model's literary creation capabilities based on visual content, ranging from emails to poetry and creative storytelling.

5. **Multi-Image Analysis Ability**: Evaluates how well a model can analyze and compare multiple images, including identifying differences and summarizing collective information.

Sources: [touchstone/README.md:16-34](), [touchstone/README_CN.md:16-33](), [touchstone/README_JA.md:16-34](), [touchstone/README_KO.md:16-34]()

## Evaluation Methodology

TouchStone employs a systematic approach to evaluate LVLMs, using a powerful language model (like GPT-4) as an automated judge. The evaluation process follows these steps:

```mermaid
flowchart TD
    subgraph "TouchStone Evaluation Process"
        A["Manual Fine-Grained Text Annotation"] --> B["Generate Reference Answers with GPT-4"]
        C["Input Actual Images to LVLM"] --> D["Collect LVLM Answers"]
        B --> E["Score LVLM Answers with GPT-4"]
        D --> E
        E --> F["Swap Answer Positions"]
        F --> G["Repeat Scoring"]
        G --> H["Compute Average Score"]
    end
```

1. **Image Annotation**: Human annotators create fine-grained textual descriptions of image content to serve as ground truth.

2. **Reference Answer Generation**: The annotations and corresponding questions are provided to a powerful LLM (GPT-4) to generate reference answers.

3. **Model Testing**: The LVLM being evaluated is given the actual images and questions as input to generate answers.

4. **Answer Scoring**: GPT-4 scores the LVLM's answers based on their usefulness, relevance, and accuracy compared to the annotations.

5. **Position Swapping**: To eliminate position bias, answer positions are swapped and a second scoring round is performed.

6. **Final Scoring**: The average score across all questions becomes the final score for the model.

This methodology allows for standardized, automated evaluation of multimodal models without the need for extensive manual evaluation.

Sources: [touchstone/README.md:36-46](), [touchstone/README_CN.md:36-41](), [touchstone/README_JA.md:36-43](), [touchstone/README_KO.md:36-43]()

## Benchmark Results

TouchStone has been used to evaluate multiple LVLMs, with Qwen-VL-Chat demonstrating strong performance. The evaluation is conducted separately for English and Chinese.

### English-Based Multimodal Dialogue

| Model | Score |
|---------------|-------|
| PandaGPT | 488.5 |
| MiniGPT4 | 531.7 |
| InstructBLIP | 552.4 |
| LLaMA-AdapterV2 | 590.1 |
| mPLUG-Owl | 605.4 |
| LLaVA | 602.7 |
| Qwen-VL-Chat | 645.2 |

### Chinese-Based Multimodal Dialogue

| Model | Score |
|---------------|-------|
| VisualGLM | 247.1 |
| Qwen-VL-Chat | 401.2 |

These results demonstrate Qwen-VL-Chat's superior performance in both English and Chinese multimodal tasks, showcasing its strong capabilities across the diverse range of skills assessed by TouchStone.

Sources: [touchstone/README.md:51-67](), [touchstone/README_CN.md:50-67](), [touchstone/README_JA.md:50-67](), [touchstone/README_KO.md:51-68]()

## Integration with Qwen-VL Framework

TouchStone fits into the broader evaluation framework of Qwen-VL, serving as one of several benchmarks used to assess multimodal capabilities.

```mermaid
flowchart TD
    subgraph "Qwen-VL Evaluation System"
        A["Evaluation Scripts"] --> A1["evaluate_caption.py"]
        A --> A2["evaluate_vqa.py"]
        A --> A3["evaluate_grounding.py"]
        A --> A4["evaluate_multiple_choice.py"]
        
        B["Benchmarks"] --> B1["MME Benchmark"]
        B --> B2["SEED-Bench"]
        B --> B3["TouchStone"]
        
        B3 --> C1["Basic Descriptive"]
        B3 --> C2["Visual Recognition"]
        B3 --> C3["Visual Comprehension"]
        B3 --> C4["Visual Storytelling"]
        B3 --> C5["Multi-Image Analysis"]
        
        A1 --> D["Capability Assessment"]
        A2 --> D
        A3 --> D
        A4 --> D
        C1 --> D
        C2 --> D
        C3 --> D
        C4 --> D
        C5 --> D
    end
```

TouchStone complements other evaluation methods in the Qwen-VL framework by focusing on a comprehensive assessment of multimodal capabilities, with particular attention to creative and complex reasoning tasks that other benchmarks may not capture as thoroughly.

The benchmark serves as a critical tool for validating Qwen-VL's performance in real-world multimodal scenarios and guiding further development of the model's capabilities.

Sources: Based on system architecture diagrams provided in the context, particularly the "Usage, Inference and Evaluation Pipeline" diagram.

## Summary

TouchStone represents a significant advancement in the evaluation of multimodal language models by providing:

1. A diverse, comprehensive dataset covering five key capability dimensions
2. An automated evaluation methodology leveraging powerful language models as judges
3. A standardized scoring system that mitigates potential biases
4. Benchmarks for both English and Chinese multimodal dialogues

As part of the Qwen-VL evaluation framework, TouchStone helps establish Qwen-VL-Chat's capabilities in comparison to other leading multimodal models, demonstrating its superior performance across a wide range of tasks.

Sources: [touchstone/README.md](), [touchstone/README_CN.md](), [touchstone/README_JA.md](), [touchstone/README_KO.md]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



This document provides a comprehensive guide to fine-tuning the Qwen-VL models for downstream applications. Qwen-VL supports various fine-tuning approaches to accommodate different hardware constraints and use cases, including full-parameter fine-tuning, LoRA (Low-Rank Adaptation), and Q-LoRA (Quantized LoRA).

For data preparation specifics, see [Data Preparation](#5.1).

## Overview of Fine-tuning System

The Qwen-VL fine-tuning system offers a flexible framework for adapting pre-trained models to specific tasks or domains while addressing common constraints like GPU memory limitations.

### Fine-tuning Architecture

```mermaid
flowchart TD
    subgraph "Fine-tuning Methods"
        Full["Full-parameter Fine-tuning"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["Q-LoRA Fine-tuning"]
    end
    
    subgraph "Main Components"
        finetuneScript["finetune.py"]
        datasets["SupervisedDataset/\nLazySupervisedDataset"]
        tokenizer["Tokenizer"]
        trainer["Trainer"]
    end
    
    subgraph "Shell Scripts"
        fullScript["finetune_ds.sh"]
        loraScript["finetune_lora_single_gpu.sh/\nfinetune_lora_ds.sh"]
        qloraScript["finetune_qlora_single_gpu.sh/\nfinetune_qlora_ds.sh"]
    end
    
    subgraph "Optimization"
        deepspeed["DeepSpeed"]
        fsdp["FSDP"]
        gradCheck["Gradient Checkpointing"]
    end
    
    finetuneScript --> datasets
    finetuneScript --> trainer
    
    fullScript --> Full
    loraScript --> LoRA
    qloraScript --> QLoRA
    
    deepspeed --> fullScript
    deepspeed --> loraScript
    deepspeed --> qloraScript
    
    fsdp --> finetuneScript
    gradCheck --> finetuneScript
```

Sources: [README.md:902-1068](), [finetune.py:1-368]()

### Fine-tuning Process Flow

```mermaid
flowchart TD
    subgraph "Input"
        jsonData["JSON Training Data"]
        modelPath["Pre-trained Model Path"]
    end
    
    subgraph "Processing"
        makeData["make_supervised_data_module"]
        dataset["SupervisedDataset"]
        preprocess["preprocess"]
        modelLoad["AutoModelForCausalLM.from_pretrained"]
    end
    
    subgraph "Training Configurations"
        modelArgs["ModelArguments"]
        dataArgs["DataArguments"]
        trainingArgs["TrainingArguments"]
        loraArgs["LoraArguments"]
    end
    
    subgraph "Training & Output"
        trainer["Trainer"]
        saveState["trainer.save_state"]
        saveModel["safe_save_model_for_hf_trainer"]
    end
    
    jsonData --> makeData
    makeData --> dataset
    dataset --> preprocess
    
    modelArgs --> modelLoad
    trainingArgs --> |"use_lora=True/False"| modelLoad
    loraArgs --> |"q_lora=True/False"| modelLoad
    
    modelPath --> modelLoad
    
    preprocess --> trainer
    modelLoad --> trainer
    
    trainer --> saveState
    trainer --> saveModel
    
    saveModel --> |"Full-parameter"| fullModel["Complete Model"]
    saveModel --> |"LoRA/Q-LoRA"| adapterModel["Adapter Parameters"]
```

Sources: [finetune.py:254-364]()

## Setup Requirements

Before fine-tuning, ensure you have the necessary dependencies installed:

```bash
pip install -r requirements.txt
```

For DeepSpeed-based fine-tuning methods, install DeepSpeed:

```bash
pip install deepspeed
```

Sources: [README.md:902-910]()

## Data Format

The training data should be formatted as a JSON file containing a list of samples. Each sample is a dictionary with an `id` and `conversations` list:

```json
[
  {
    "id": "sample_1",
    "conversations": [
      {
        "from": "user",
        "value": "Picture 1: <img>path/to/image.jpg</img>\nWhat's in this image?"
      },
      {
        "from": "assistant",
        "value": "The image shows a mountain landscape with a lake."
      }
    ]
  }
]
```

### Special Tokens for Vision-Language Tasks

For vision-language tasks, the following special tokens are used:

| Token | Purpose |
|-------|---------|
| `<img>...</img>` | Encloses image paths or URLs |
| `<ref>...</ref>` | Identifies text description for bounding boxes |
| `<box>...</box>` | Defines bounding box coordinates |

Images are referenced using the format: `Picture id: <img>img_path</img>\n{your prompt}`, where `id` indicates the position of the image in the conversation.

Bounding box coordinates use the format: `<box>(x1,y1),(x2,y2)</box>`, where coordinates are normalized values in the range `[0, 1000)`.

Sources: [README.md:911-970]()

## Fine-tuning Methods

### Full-parameter Fine-tuning

Full-parameter fine-tuning updates all parameters of the language model during training. In the Qwen-VL implementation, freezing the vision transformer (ViT) parameters while fine-tuning the language model has shown better performance.

To run full-parameter fine-tuning:

```bash
sh finetune/finetune_ds.sh
```

This script uses DeepSpeed for distributed training. The `--fix_vit` parameter (set to `True` by default) freezes the ViT parameters.

Sources: [README.md:977-986](), [finetune.py:310-315]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) only updates adapter layer parameters while keeping the original model layers frozen. This significantly reduces memory and computation costs.

To run LoRA fine-tuning:

```bash
# Single GPU training
sh finetune/finetune_lora_single_gpu.sh
# Distributed training
sh finetune/finetune_lora_ds.sh
```

LoRA configurations are defined through the `LoraArguments` class in `finetune.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 64 | Rank of the LoRA adapter |
| `lora_alpha` | 16 | Scaling factor for the adapter |
| `lora_dropout` | 0.05 | Dropout rate for the adapter |
| `lora_target_modules` | `["c_attn", "attn.c_proj", "w1", "w2"]` | Target modules for adaptation |

When fine-tuning base models (not chat models), the embedding and output layers are set as trainable to handle special tokens, but this increases memory usage.

Sources: [README.md:987-999](), [finetune.py:53-64]()

### Q-LoRA Fine-tuning

Q-LoRA (Quantized LoRA) uses a quantized language model along with techniques like paged attention to further reduce memory requirements.

To run Q-LoRA fine-tuning:

```bash
# Single GPU training
sh finetune/finetune_qlora_single_gpu.sh
# Distributed training
sh finetune/finetune_qlora_ds.sh
```

Q-LoRA works best with the provided quantized chat models (e.g., Qwen-VL-Chat-Int4). Unlike standard LoRA:
- Only supports FP16 precision (not BF16)
- Cannot effectively handle new special tokens since quantized model layers aren't trainable

Sources: [README.md:1001-1013](), [finetune.py:282-308]()

## Using Fine-tuned Models

### Loading LoRA/Q-LoRA Adapters

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,  # path to the output directory
    device_map="auto",
    trust_remote_code=True
).eval()
```

### Merging LoRA Adapters (Not Supported for Q-LoRA)

To merge LoRA adapters with the base model to create a standalone model:

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,
    device_map="auto",
    trust_remote_code=True
).eval()

merged_model = model.merge_and_unload()
merged_model.save_pretrained(new_model_directory, max_shard_size="2048MB", safe_serialization=True)
```

Sources: [README.md:1016-1045]()

## Memory and Performance Considerations

The fine-tuning system has been profiled to provide guidance on memory requirements and training speed for different methods.

### Memory Usage and Training Speed (A100-80G GPU)

| Method | Sequence Length | Memory Usage | Training Speed |
|--------|----------------|--------------|---------------|
| LoRA (Base) | 384 | 37.1GB | 2.3s/iteration |
| LoRA (Base) | 2048 | 38.7GB | 6.1s/iteration |
| LoRA (Chat) | 384 | 23.3GB | 2.2s/iteration |
| LoRA (Chat) | 2048 | 27.3GB | 5.9s/iteration |
| Q-LoRA | 384 | 17.0GB | 4.2s/iteration |
| Q-LoRA | 2048 | 19.3GB | 7.9s/iteration |

**Note**: "LoRA (Base)" refers to fine-tuning the base model which requires training the embedding and output layer. "LoRA (Chat)" has no trainable embedding and output layer, resulting in lower memory usage.

This profiling used a single A100-SXM4-80G GPU with batch size 1 and gradient accumulation of 8, with CUDA 11.8 and PyTorch 2.0.

Sources: [README.md:1048-1069]()

## Implementation Details

The fine-tuning system is implemented in `finetune.py`, with several key components:

1. **Argument Classes**: 
   - `ModelArguments`: Model path configuration
   - `DataArguments`: Training and evaluation data paths
   - `TrainingArguments`: Training parameters including max length, precision, etc.
   - `LoraArguments`: LoRA-specific parameters

2. **Dataset Classes**:
   - `SupervisedDataset`: Processes all data at initialization
   - `LazySupervisedDataset`: Processes data on-the-fly, useful for large datasets

3. **Core Functions**:
   - `preprocess()`: Formats conversations with proper tokens and templates
   - `make_supervised_data_module()`: Creates dataset objects
   - `train()`: Orchestrates the entire fine-tuning process

The initialization of the model (`AutoModelForCausalLM.from_pretrained()`) is configured differently based on the fine-tuning method, with special handling for Q-LoRA and ViT parameter freezing.

Sources: [finetune.py:23-66](), [finetune.py:178-251](), [finetune.py:297-323]()

## Tips for Optimal Fine-tuning

1. **Model Choice**:
   - For LoRA: Consider using chat models to avoid trainable embedding/output layers
   - For Q-LoRA: Use the provided Int4 models (Qwen-VL-Chat-Int4)

2. **Precision Settings**:
   - Full-parameter and LoRA: BF16 recommended if hardware supports it
   - Q-LoRA: Only FP16 is supported

3. **Memory Optimization**:
   - Adjust `--model_max_length` based on your data, memory constraints, and training speed requirements
   - For multi-GPU training, configure distributed training parameters appropriately

4. **Special Tokens**:
   - If your training involves new special tokens, avoid Q-LoRA as it cannot effectively learn them

Sources: [README.md:998-1013](), [README.md:1044-1047]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)

</details>



This document explains how to prepare and format data for fine-tuning Qwen-VL models. Proper data preparation is essential for successfully adapting the multimodal capabilities of Qwen-VL to your specific use case.

For information about the actual fine-tuning process using this data, see [Fine-tuning](#5), [Full Parameter Fine-tuning](#5.2), [LoRA Fine-tuning](#5.3), and [Q-LoRA Fine-tuning](#5.4).

## Overview of Data Format

Qwen-VL uses a JSON-based format for training data. Each training file consists of a list of samples, where each sample contains an ID and a list of conversation messages between a user and the assistant. The model can be fine-tuned with both text-only and multimodal (text + image) conversations.

```mermaid
flowchart TD
    A["Training Data (JSON)"] --> B["List of Samples"]
    B --> C["Sample 1"]
    B --> D["Sample 2"]
    B --> E["..."]
    C --> F["id: String Identifier"]
    C --> G["conversations: List of Messages"]
    G --> H["User Message"]
    G --> I["Assistant Message"]
    G --> J["User Message (Optional)"]
    G --> K["Assistant Message (Optional)"]
    H --> L["May contain text, images, or both"]
    I --> M["May contain text, bounding boxes, or both"]
```

Sources: [README.md:911-948]()

## Basic JSON Structure

The training data should be structured as a JSON file containing a list of training samples. Each sample consists of:

1. An `id` field with a unique identifier
2. A `conversations` field containing an array of alternating messages

Example of a basic JSON structure:

```json
[
  {
    "id": "example_1",
    "conversations": [
      {
        "from": "user",
        "value": "Hello, can you describe this image? <img>path/to/image.jpg</img>"
      },
      {
        "from": "assistant",
        "value": "The image shows a mountain landscape with a lake in the foreground."
      }
    ]
  },
  {
    "id": "example_2",
    "conversations": [
      {
        "from": "user",
        "value": "What can you tell me about this chart? <img>charts/sales_data.png</img>"
      },
      {
        "from": "assistant",
        "value": "This is a bar chart showing sales figures across different regions."
      }
    ]
  }
]
```

Sources: [README.md:911-948](), [finetune.py:223-231]()

## Special Tokens for Multimodal Data

Qwen-VL supports several special tokens for incorporating images, bounding boxes, and references in your training data:

| Token Type | Format | Description |
|------------|--------|-------------|
| Image | `<img>path_or_url</img>` | Embeds an image from a local path or URL |
| Reference | `<ref>descriptive_text</ref>` | Identifies text describing a visual element |
| Bounding Box | `<box>(x1,y1),(x2,y2)</box>` | Defines coordinates of a bounding box |

Sources: [README.md:964-969]()

### Image Input Format

Images are represented using the `<img>` tag, which can reference either local file paths or URLs:

```
Picture 1: <img>path/to/local/image.jpg</img>
```

or

```
Picture 1: <img>https://example.com/image.jpg</img>
```

When including multiple images in a single conversation turn, each image should be numbered sequentially:

```
Picture 1: <img>path/to/first_image.jpg</img>
Picture 2: <img>path/to/second_image.jpg</img>
```

Sources: [README.md:966-967]()

### Bounding Box Format

Qwen-VL supports object grounding through bounding boxes. The coordinates are expressed in a normalized format in the range [0, 1000):

```
<ref>dog</ref><box>(211,412),(577,891)</box>
```

Where:
- `<ref>dog</ref>` identifies the object being referenced
- `<box>(211,412),(577,891)</box>` provides the coordinates of the top-left and bottom-right corners

```mermaid
graph TD
    subgraph "Bounding Box Format"
        A["Input Image"] --> B["Normalized Coordinates"]
        B --> C["<box>(x1,y1),(x2,y2)</box>"]
        B --> D["Coordinate System: [0,1000) x [0,1000)"]
        A --> E["Object Reference"]
        E --> F["<ref>object_description</ref>"]
        G["Example: <ref>dog</ref><box>(211,412),(577,891)</box>"] --> H["Identifies a dog at specific coordinates"]
    end
```

Sources: [README.md:968-969]()

## Complete Examples

Below are examples of complete training samples for different use cases:

### Example 1: Simple Text-only Conversation

```json
{
  "id": "text_only_example",
  "conversations": [
    {
      "from": "user",
      "value": "What is a vision-language model?"
    },
    {
      "from": "assistant",
      "value": "A vision-language model is a type of AI model that can process and understand both images and text. It can perform tasks like image captioning, visual question answering, and object detection by connecting visual information with textual descriptions."
    }
  ]
}
```

### Example 2: Single-turn Image Description

```json
{
  "id": "image_description_example",
  "conversations": [
    {
      "from": "user",
      "value": "Picture 1: <img>examples/landscape.jpg</img>\nCan you describe this landscape?"
    },
    {
      "from": "assistant",
      "value": "This image shows a beautiful mountain landscape with snow-capped peaks in the background. In the foreground, there's a serene lake reflecting the mountains. The scene is surrounded by pine trees and has a clear blue sky."
    }
  ]
}
```

### Example 3: Multi-turn Conversation with Object Grounding

```json
{
  "id": "grounding_example",
  "conversations": [
    {
      "from": "user",
      "value": "Picture 1: <img>examples/living_room.jpg</img>\nWhat can you see in this image?"
    },
    {
      "from": "assistant",
      "value": "The image shows a modern living room with a sofa, coffee table, and decorative plants. There's also a bookshelf on the back wall and a large window letting in natural light."
    },
    {
      "from": "user",
      "value": "Please highlight the coffee table."
    },
    {
      "from": "assistant",
      "value": "<ref>coffee table</ref><box>(320,450),(580,520)</box>"
    }
  ]
}
```

### Example 4: Multiple Images in One Conversation

```json
{
  "id": "multi_image_example",
  "conversations": [
    {
      "from": "user",
      "value": "Picture 1: <img>examples/city1.jpg</img>\nPicture 2: <img>examples/city2.jpg</img>\nCompare these two cities."
    },
    {
      "from": "assistant",
      "value": "The first image shows a modern urban landscape with tall skyscrapers and wide streets, likely a major business district in a metropolis. The second image depicts a more historical city center with traditional architecture, narrower streets, and older buildings. The first city appears to be in Asia based on the architectural style, while the second looks European with its classical building facades and cobblestone streets."
    }
  ]
}
```

Sources: [README.md:911-948]()

## Data Processing Pipeline

When fine-tuning Qwen-VL, the provided JSON data undergoes several processing steps:

```mermaid
flowchart LR
    A["JSON Training File"] --> B["Loading Data\n(make_supervised_data_module)"]
    B --> C["Parsing Conversations"]
    C --> D["Tokenization\n(preprocess function)"]
    D --> E["Format Special Tokens\n(images, boxes, refs)"]
    E --> F["Create Input IDs\nand Attention Masks"]
    F --> G["Final Dataset\n(SupervisedDataset)"]
    G --> H["Training Loop"]
```

Sources: [finetune.py:124-252]()

## Internal Data Representation

When the data is loaded during fine-tuning, the `preprocess` function converts the conversations into a format suitable for training:

1. Special tokens like `<|im_start|>` and `<|im_end|>` are added to mark the beginning and end of messages
2. User and assistant messages are properly formatted
3. The conversations are tokenized into input IDs
4. Attention masks are created

The tokenizer handles the special tokens for images and bounding boxes automatically.

```mermaid
graph TD
    subgraph "Tokenization Process"
        A["Raw Conversation"] --> B["Apply Special Tokens\n<|im_start|>, <|im_end|>"]
        B --> C["Tokenize Text\ninto Input IDs"]
        C --> D["Create Attention Mask"]
        D --> E["Handle Special Tokens\n<img>, <ref>, <box>"]
        E --> F["Final Tokenized Input"]
    end
    
    subgraph "Dataset Creation"
        F --> G["SupervisedDataset\n(All at once)"]
        F --> H["LazySupervisedDataset\n(On-the-fly)"]
    end
```

Sources: [finetune.py:124-176](), [finetune.py:178-232]()

## Best Practices for Data Preparation

1. **Data Balance**: Ensure a balanced distribution of different conversation types and visual scenarios
2. **Image Diversity**: Include a diverse set of images covering different domains relevant to your use case
3. **Conversation Flow**: Create natural conversation flows with alternating user and assistant messages
4. **High-Quality Images**: Use clear, high-resolution images (Qwen-VL supports up to 448×448 resolution)
5. **Format Validation**: Verify that all special tokens are properly formatted to avoid training errors
6. **Grounding Accuracy**: Ensure bounding box coordinates accurately identify the referenced objects
7. **Multi-turn Conversations**: Include multi-turn conversations to improve the model's contextual understanding

## Data Organization Recommendations

When organizing your training data, consider the following structure:

```
project_directory/
├── data/
│   ├── train.json          # Training data file
│   ├── eval.json           # Evaluation data file
│   └── images/             # Directory containing images
│       ├── img1.jpg
│       ├── img2.jpg
│       └── ...
├── finetune.py             # Fine-tuning script
└── finetune/               # Fine-tuning shell scripts
    ├── finetune_ds.sh
    ├── finetune_lora_single_gpu.sh
    └── ...
```

This organization makes it easy to reference local images using relative paths in your JSON files.

## Conclusion

Proper data preparation is crucial for successfully fine-tuning Qwen-VL models. By following the format guidelines and best practices outlined in this document, you can create high-quality training data that enables the model to learn effectively for your specific use case.

After preparing your data according to these guidelines, proceed to the appropriate fine-tuning method based on your requirements: [Full Parameter Fine-tuning](#5.2), [LoRA Fine-tuning](#5.3), or [Q-LoRA Fine-tuning](#5.4).

---

# Page: Full Parameter Fine-tuning

# Full Parameter Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)
- [finetune/finetune_ds.sh](finetune/finetune_ds.sh)

</details>



## Purpose and Scope

This document provides detailed instructions for performing full parameter fine-tuning on Qwen-VL models using DeepSpeed. Full parameter fine-tuning updates all trainable parameters of the language model during the training process, which provides maximum model adaptability but requires substantial computational resources.

For memory-efficient fine-tuning alternatives, see [LoRA Fine-tuning](#5.3) or [Q-LoRA Fine-tuning](#5.4).

For data preparation guidance before fine-tuning, see [Data Preparation](#5.1).

## Overview of Full Parameter Fine-tuning

Full parameter fine-tuning for multimodal vision-language models involves updating all (or most) of the parameters in the model to adapt it to new data or tasks. In the case of Qwen-VL, the process includes fine-tuning the language model components while typically keeping the vision encoder frozen for better performance.

```mermaid
flowchart TD
    subgraph "Full Parameter Fine-tuning Process"
        direction TB
        Data["Training Data\n(JSON format)"] --> Preprocess["Preprocess\n(tokenize, format)"]
        Preprocess --> Train["Training Loop"]
        
        subgraph "Model Architecture"
            direction TB
            VisionEncoder["Vision Encoder\n(ViT-bigG, Frozen)"] --> CrossAttention["Cross-Attention Layer\n(Trainable)"]
            CrossAttention --> LLM["Language Model\n(Qwen-7B, Trainable)"]
        end
        
        Train --> Model["Model Architecture"]
        DeepSpeed["DeepSpeed\n(ZeRO-3)"] --> Train
        
        Train --> SaveModel["Save Model"]
    end
```

Sources: [finetune.py:310-315](), [finetune/finetune_ds.sh:28]()

## Hardware Requirements

Full parameter fine-tuning of Qwen-VL requires substantial GPU resources due to the model size:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| GPUs        | 1 A100 (with limited batch size) | 8+ A100s |
| GPU Memory  | 80GB per GPU | 80GB per GPU |
| CPU RAM     | 64GB | 128GB+ |
| Storage     | 100GB+ free space | 500GB+ SSD |

The default configuration in the repository is designed for multi-GPU training with DeepSpeed ZeRO-3 optimization to reduce memory requirements.

Sources: [finetune/finetune_ds.sh:5-9]()

## Configuration and Setup

### DeepSpeed Configuration

Full parameter fine-tuning in Qwen-VL uses DeepSpeed with ZeRO Stage 3 optimization for efficient distributed training. The configuration is specified in the `finetune/ds_config_zero3.json` file.

```mermaid
flowchart LR
    subgraph "DeepSpeed ZeRO-3 Memory Optimization"
        direction LR
        Params["Model Parameters"] --> Shard["Shard Across GPUs"]
        Shard --> Optimizer["Optimizer States"]
        Shard --> Gradients["Gradients"]
        
        Shard --> Gather["Gather Parameters\nWhen Needed"]
        Gather --> Forward["Forward Pass"]
        Forward --> Backward["Backward Pass"]
        Backward --> Update["Parameter Update"]
    end
```

Sources: [finetune/finetune_ds.sh:48]()

### Setup Process

1. Install required packages:
   ```bash
   pip install -r requirements.txt
   pip install deepspeed
   ```

2. Prepare your fine-tuning data according to the [Data Preparation](#5.1) guide.

3. Configure the fine-tuning script with your model path and data path.

Sources: [README.md:905-908](), [finetune/finetune_ds.sh:11-14]()

## Fine-tuning Execution

### Running Full Parameter Fine-tuning

To start the fine-tuning process, use the provided script:

```bash
sh finetune/finetune_ds.sh
```

Make sure to update the script with:
- Your model path (`MODEL` variable)
- Your training data path (`DATA` variable)
- Appropriate GPU configuration for your hardware

Sources: [README.md:981-982](), [finetune/finetune_ds.sh:11-14]()

### Key Parameters in the Script

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--model_name_or_path` | Path to pre-trained model | Qwen/Qwen-VL-Chat |
| `--data_path` | Path to training data | (must be specified) |
| `--bf16` | Use bfloat16 precision | True |
| `--fix_vit` | Freeze vision encoder | True |
| `--output_dir` | Directory to save model | output_qwen |
| `--num_train_epochs` | Number of training epochs | 5 |
| `--per_device_train_batch_size` | Batch size per GPU | 1 |
| `--gradient_accumulation_steps` | Gradient accumulation steps | 16 |
| `--learning_rate` | Learning rate | 1e-5 |
| `--model_max_length` | Maximum sequence length | 2048 |

Sources: [finetune/finetune_ds.sh:24-48]()

### Important Configuration Details

1. **Vision Encoder Freezing**: By default, the vision encoder (ViT) is frozen during fine-tuning for better performance (`--fix_vit True`).

2. **Mixed Precision**: The default configuration uses bfloat16 mixed precision (`--bf16 True`) for better training efficiency.

3. **Gradient Checkpointing**: Enabled by default (`--gradient_checkpointing True`) to reduce memory usage.

4. **Model Maximum Length**: Default is set to 2048 tokens. Adjust based on your dataset and available memory.

Sources: [finetune.py:312-315](), [finetune/finetune_ds.sh:28-46]()

## Internal Process

When the fine-tuning script runs, the following steps are executed:

```mermaid
sequenceDiagram
    participant User
    participant Script as "finetune_ds.sh"
    participant Trainer as "finetune.py Trainer"
    participant Model as "Qwen-VL Model"
    participant DeepSpeed as "DeepSpeed ZeRO-3"
    
    User->>Script: Execute script
    Script->>Trainer: Initialize with parameters
    Trainer->>Model: Load pre-trained model
    Note over Model: If fix_vit=True, freeze vision encoder
    Trainer->>Trainer: Load and preprocess data
    Trainer->>DeepSpeed: Initialize optimization
    
    loop For each epoch
        loop For each batch
            Trainer->>Model: Forward pass
            Model->>Trainer: Return loss
            Trainer->>Model: Backward pass
            Trainer->>DeepSpeed: Optimize parameters
        end
        Trainer->>Trainer: Save checkpoint if needed
    end
    
    Trainer->>Trainer: Save final model
    Trainer->>User: Complete training
```

Sources: [finetune.py:255-364]()

### Data Processing

The fine-tuning process uses a specialized data format and processing pipeline:

1. Data is loaded from a JSON file containing conversations.
2. Each conversation is preprocessed into input IDs, attention masks, and labels.
3. Special tokens are handled for proper formatting of multimodal inputs.
4. Images are represented with `<img>` tags, and bounding boxes with `<box>` tags.

Sources: [finetune.py:124-175](), [finetune.py:234-252]()

## Best Practices

### Model Selection

- For better fine-tuning results, start with `Qwen-VL-Chat` rather than the base `Qwen-VL` model.
- The chat model is already aligned to follow instructions and will more easily adapt to new tasks.

### Vision Encoder Handling

- By default, the vision encoder (ViT) is frozen during fine-tuning (`--fix_vit True`).
- This approach has shown better empirical results for most fine-tuning tasks.
- Only the attention pooling layer in the vision encoder remains trainable to allow adaptation to new visual tasks.

Sources: [finetune.py:312-315](), [finetune/finetune_ds.sh:28]()

### Training Parameters

- **Learning Rate**: The default of 1e-5 works well for most cases, but you may need to adjust based on your dataset size.
- **Epochs**: 3-5 epochs are typically sufficient for fine-tuning. More epochs may lead to overfitting.
- **Batch Size**: The effective batch size is `per_device_train_batch_size * gradient_accumulation_steps * num_gpus`. Adjust these parameters based on your hardware.

### Memory Optimization

- If encountering out-of-memory issues:
  1. Reduce `model_max_length`
  2. Reduce batch size
  3. Increase gradient accumulation steps
  4. Consider using LoRA or Q-LoRA instead (see [LoRA Fine-tuning](#5.3) or [Q-LoRA Fine-tuning](#5.4))

Sources: [finetune/finetune_ds.sh:30-41]()

## Saving and Using the Fine-tuned Model

After fine-tuning completes, the model is saved to the specified output directory. The saved model can then be loaded using the standard Hugging Face interface:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("path/to/output_dir", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "path/to/output_dir",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [finetune.py:361-363]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Out of memory error | Reduce batch size, increase gradient accumulation steps, or reduce model_max_length |
| Training too slow | Increase batch size if memory allows, or consider LoRA fine-tuning |
| Poor performance | Ensure data quality, try unfreezing vision encoder, adjust learning rate |
| DeepSpeed errors | Verify the correct installation of DeepSpeed and CUDA compatibility |

If using multiple GPUs, ensure they are properly configured and visible to the training script.

Sources: [README.md:1091-1093]()

## Memory and Performance Comparisons

For reference, here is how Full Parameter fine-tuning compares to other fine-tuning methods in terms of memory usage and performance:

| Method | Memory Usage (for 2048 tokens) | Performance | Use Case |
|--------|--------------------------------|-------------|----------|
| Full Parameter | ~38GB | Best performance | When maximum performance is needed |
| LoRA (Base) | ~37GB | Good performance | For adapting base models with special tokens |
| LoRA (Chat) | ~23GB | Good performance | For adapting chat models |
| Q-LoRA | ~17GB | Decent performance | For limited GPU memory scenarios |

Consider these metrics when deciding which fine-tuning approach best suits your resources and requirements.

Sources: [README.md:1048-1069]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)
- [finetune/finetune_lora_ds.sh](finetune/finetune_lora_ds.sh)
- [finetune/finetune_lora_single_gpu.sh](finetune/finetune_lora_single_gpu.sh)

</details>



## Purpose and Scope

This document provides a comprehensive guide to efficiently fine-tune Qwen-VL models using Low-Rank Adaptation (LoRA). LoRA is a parameter-efficient fine-tuning technique that significantly reduces memory requirements while maintaining model performance. This page covers the technical implementation, configuration options, and best practices for LoRA fine-tuning in the Qwen-VL repository.

For information about full parameter fine-tuning, see [Full Parameter Fine-tuning](#5.2), and for quantized LoRA fine-tuning, see [Q-LoRA Fine-tuning](#5.4).

Sources: [README.md:905-916](), [README.md:987-999]()

## LoRA Overview

LoRA (Low-Rank Adaptation) is a technique that freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture. This approach has several advantages:

- Significantly reduces the number of trainable parameters
- Requires much less GPU memory than full fine-tuning
- Enables fine-tuning on consumer-grade hardware
- Results in smaller adapter checkpoints that can be easily shared and swapped

In Qwen-VL, LoRA is applied to key parameter matrices in the attention mechanisms and feed-forward layers, while keeping the original model parameters frozen.

```mermaid
graph TD
    subgraph "LoRA Architecture"
        Original["Original Weight Matrix\n(Frozen)"]
        Down["Down-Projection\n(Trainable Matrix A)"]
        Up["Up-Projection\n(Trainable Matrix B)"]
        Add["Addition"]
        Output["Modified Output"]
        
        Input --> Original
        Input --> Down
        Down --> Up
        Original --> Add
        Up --> Add
        Add --> Output
    end
    
    subgraph "Target Modules"
        Attn["Attention Matrices\nc_attn, attn.c_proj"]
        FFN["Feed-Forward Networks\nw1, w2"]
    end
    
    Target --> Attn
    Target --> FFN
```

Sources: [finetune.py:54-64](), [README.md:997-999]()

## Memory and Performance Considerations

There are two variants of LoRA fine-tuning in Qwen-VL:

1. **LoRA (Base)**: Applied to base models like `Qwen-VL`, where embedding and output layers are also made trainable to handle new tokens
2. **LoRA (Chat)**: Applied to chat models like `Qwen-VL-Chat`, where embedding and output layers remain frozen

The memory usage and training speed differences are significant:

| Method | Sequence Length: 384 | Sequence Length: 512 | Sequence Length: 1024 | Sequence Length: 2048 |
|--------|----------------------|----------------------|------------------------|------------------------|
| LoRA (Base) | 37.1G / 2.3s/it | 37.3G / 2.4s/it | 38.7G / 3.6s/it | 38.7G / 6.1s/it |
| LoRA (Chat) | 23.3G / 2.2s/it | 23.6G / 2.3s/it | 25.1G / 3.5s/it | 27.3G / 5.9s/it |

**Note**: The measurements above were taken on a single A100-SXM4-80G GPU with CUDA 11.8 and PyTorch 2.0, using a batch size of 1 and gradient accumulation of 8.

Sources: [README.md:1043-1072]()

## Implementation in Qwen-VL

```mermaid
graph TD
    subgraph "LoRA Fine-tuning System"
        Config["LoraConfig\nlora_r, lora_alpha, lora_dropout"]
        Modules["Target Modules\nc_attn, attn.c_proj, w1, w2"]
        Script["Training Scripts\nfinetune_lora_single_gpu.sh\nfinetune_lora_ds.sh"]
        PEFT["PEFT Library\nget_peft_model()"]
        
        Data["JSON Training Data\nConversations with Images"]
        Tokenizer["Qwen-VL Tokenizer"]
        Preprocess["Data Preprocessing"]
        
        Train["Training Loop"]
        Save["Save Adapter Weights"]
        
        Config --> PEFT
        Modules --> Config
        Script --> Config
        Data --> Preprocess
        Tokenizer --> Preprocess
        Preprocess --> Train
        PEFT --> Train
        Train --> Save
    end
```

Sources: [finetune.py:22-64](), [finetune.py:254-366](), [finetune/finetune_lora_single_gpu.sh:1-37]()

### Configuration Parameters

The LoRA implementation in Qwen-VL provides several configurable parameters through the `LoraArguments` class:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lora_r` | 64 | Rank of the LoRA decomposition matrices |
| `lora_alpha` | 16 | Scaling factor for the LoRA weights |
| `lora_dropout` | 0.05 | Dropout probability for LoRA layers |
| `lora_target_modules` | ["c_attn", "attn.c_proj", "w1", "w2"] | Model components to apply LoRA to |
| `lora_bias` | "none" | How to handle bias parameters ("none", "all", "lora_only") |
| `lora_weight_path` | "" | Path to pre-trained LoRA weights (if loading existing weights) |

Sources: [finetune.py:54-64]()

## Setting Up LoRA Fine-tuning

### Data Preparation

Before starting fine-tuning, prepare your data in the required JSON format. Each sample should include conversations with text and image inputs:

```json
[
  {
    "id": "example_1",
    "conversations": [
      {
        "from": "user",
        "value": "Picture 1: <img>path/to/image.jpg</img>\nDescribe this image."
      },
      {
        "from": "assistant",
        "value": "The image shows a mountain landscape with a lake reflecting the scenery."
      }
    ]
  }
]
```

Special tokens for vision-language tasks:
- `<img> </img>`: Encloses image paths
- `<ref> </ref>`: Identifies text references for objects
- `<box> </box>`: Specifies bounding box coordinates in format `(x1,y1),(x2,y2)`

Images can be referenced with either a local file path or a URL.

Sources: [README.md:911-966]()

### Single GPU Fine-tuning

To fine-tune on a single GPU, use the `finetune_lora_single_gpu.sh` script:

1. Set the model path and data path:
   ```bash
   MODEL="Qwen/Qwen-VL-Chat"  # or "Qwen/Qwen-VL"
   DATA="path_to_your_data.json"
   ```

2. Run the script:
   ```bash
   bash finetune/finetune_lora_single_gpu.sh
   ```

Key parameters in the script include:
- `--bf16 True`: Uses BFloat16 precision for training
- `--fix_vit True`: Freezes the vision transformer parameters
- `--model_max_length 2048`: Maximum sequence length
- `--per_device_train_batch_size 1`: Batch size per device
- `--gradient_accumulation_steps 8`: Number of steps to accumulate gradients before updating
- `--use_lora`: Enables LoRA fine-tuning

Sources: [finetune/finetune_lora_single_gpu.sh:1-37]()

### Distributed Fine-tuning with DeepSpeed

For distributed training across multiple GPUs/nodes, use the `finetune_lora_ds.sh` script:

1. Configure the distributed settings:
   ```bash
   GPUS_PER_NODE=8
   NNODES=1
   NODE_RANK=0
   MASTER_ADDR=localhost
   MASTER_PORT=6001
   ```

2. Set the model and data paths as in the single GPU example

3. Run the script:
   ```bash
   bash finetune/finetune_lora_ds.sh
   ```

The script utilizes DeepSpeed with ZeRO-2 optimization, which further reduces memory usage through optimizer state partitioning.

Sources: [finetune/finetune_lora_ds.sh:1-49]()

## Technical Implementation Details

The LoRA fine-tuning process involves several key components:

1. **Argument Parsing**: Training arguments include model parameters, data paths, and LoRA-specific configurations.

2. **Model Loading**: The base model is loaded from the specified path with LoRA configuration.
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_args.model_name_or_path,
       config=config,
       cache_dir=training_args.cache_dir,
       device_map=device_map,
       trust_remote_code=True
   )
   ```

3. **LoRA Configuration**: The LoRA setup is defined and applied to the model:
   ```python
   lora_config = LoraConfig(
       r=lora_args.lora_r,
       lora_alpha=lora_args.lora_alpha,
       target_modules=lora_args.lora_target_modules,
       lora_dropout=lora_args.lora_dropout,
       bias=lora_args.lora_bias,
       task_type="CAUSAL_LM",
       modules_to_save=modules_to_save
   )
   model = get_peft_model(model, lora_config)
   ```

4. **Data Processing**: Training data is processed into the required format with tokenization of both text and visual inputs.

5. **Training**: The model is trained using the Hugging Face `Trainer` with the configured parameters.

6. **Saving Adapters**: Only the LoRA adapter parameters are saved, not the entire model.

Sources: [finetune.py:254-366](), [finetune.py:123-175](), [finetune.py:326-346]()

## Using Fine-tuned LoRA Models

### Loading for Inference

After fine-tuning, you can load the LoRA model for inference:

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    "path_to_adapter",  # path to the output directory
    device_map="auto",
    trust_remote_code=True
).eval()

# Use the model for inference
response, history = model.chat(tokenizer, query, history)
```

Sources: [README.md:1016-1026]()

### Merging LoRA Adapters

You can merge the LoRA adapters into the base model to create a standalone fine-tuned model:

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    "path_to_adapter",
    device_map="auto",
    trust_remote_code=True
).eval()

merged_model = model.merge_and_unload()
merged_model.save_pretrained(
    "new_model_directory", 
    max_shard_size="2048MB", 
    safe_serialization=True
)
```

**Note**: This merging functionality is only available for regular LoRA, not for Q-LoRA.

Sources: [README.md:1028-1045]()

## Best Practices and Tips

1. **Model Selection**:
   - For memory-constrained environments, prefer fine-tuning `Qwen-VL-Chat` models rather than base `Qwen-VL` models
   - Base models require trainable embedding and output layers for token handling, increasing memory usage

2. **Hyperparameter Selection**:
   - Start with the default rank (`lora_r=64`) and scaling factor (`lora_alpha=16`)
   - Consider smaller ranks for more memory savings if needed
   - BF16 precision is recommended if your hardware supports it

3. **Sequence Length**:
   - Choose an appropriate `model_max_length` based on your data, memory constraints, and training speed requirements
   - Longer sequences increase memory usage and training time

4. **Vision Encoder**:
   - The `--fix_vit True` parameter freezes the vision encoder parameters, which is typically beneficial for fine-tuning

5. **Memory Optimization**:
   - Use gradient checkpointing to reduce memory usage (`--gradient_checkpointing`)
   - For multi-GPU setups, DeepSpeed significantly improves memory efficiency

Sources: [README.md:997-999](), [README.md:1043-1072](), [finetune/finetune_lora_single_gpu.sh:16-37]()

---

# Page: Q-LoRA Fine-tuning

# Q-LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)
- [finetune/finetune_qlora_single_gpu.sh](finetune/finetune_qlora_single_gpu.sh)

</details>



Q-LoRA (Quantized Low-Rank Adaptation) fine-tuning provides a highly efficient method for customizing Qwen-VL models while minimizing memory requirements. This document covers the implementation, usage, and best practices for Q-LoRA fine-tuning in the Qwen-VL system. For information about other fine-tuning methods, see [Full Parameter Fine-tuning](#5.2) and [LoRA Fine-tuning](#5.3). For data preparation steps, see [Data Preparation](#5.1).

## Introduction to Q-LoRA

Q-LoRA combines quantization techniques with Low-Rank Adaptation to enable fine-tuning of large vision-language models with significantly reduced memory requirements. It works by:

1. Using a quantized base model (specifically Qwen-VL-Chat-Int4)
2. Adding trainable low-rank adapter matrices to key layers
3. Employing additional memory optimization techniques like paged attention

This approach makes it possible to fine-tune Qwen-VL models on consumer-grade hardware with limited VRAM.

```mermaid
flowchart TD
    subgraph "Q-LoRA Architecture"
        QuantModel["Quantized Model (Int4)"] --> |"Frozen"| Output
        LowRankA["Low-Rank Adapter A"] --> |"Trainable"| Output
        Output --> Prediction["Model Output"]
    end
    
    subgraph "Memory Benefits"
        FullFT["Full Fine-tuning\n~38.7GB"] 
        LoRA["LoRA\n~27.3GB"]
        QLoRA["Q-LoRA\n~19.3GB"]
    end
```

Sources: [README.md:1001-1069](), [finetune.py:40-63]()

## Implementation Details

Q-LoRA in Qwen-VL uses the following components:

### Model Quantization

The system uses a 4-bit quantized model (Qwen-VL-Chat-Int4) as the base model. This quantization:
- Reduces the memory footprint of the base model by approximately 75% compared to BF16 models
- Maintains nearly the same performance as the full-precision model
- Is compatible with the AutoGPTQ library

### LoRA Configuration

The trainable components in Q-LoRA consist of low-rank adapter matrices applied to specific modules:

```mermaid
flowchart LR
    subgraph "Q-LoRA Implementation"
        QModel["Qwen-VL-Chat-Int4"] --> |"Frozen Parameters"| Output
        
        subgraph "Trainable LoRA Adapters"
            c_attn["c_attn"]
            c_proj["attn.c_proj"]
            w1["w1"]
            w2["w2"]
        end
        
        c_attn --> Output
        c_proj --> Output
        w1 --> Output
        w2 --> Output
        
        Output --> Generation["Text/Box Generation"]
    end
```

Key configuration parameters for LoRA include:
- `lora_r`: Rank of the adapter matrices (default: 64)
- `lora_alpha`: Scaling factor (default: 16)
- `lora_dropout`: Dropout rate for regularization (default: 0.05)
- `target_modules`: Layers to apply LoRA ("c_attn", "attn.c_proj", "w1", "w2")

Sources: [finetune.py:54-63](), [finetune.py:331-339]()

## Usage Guide

### Prerequisites

Before running Q-LoRA fine-tuning, ensure you have:
- Installed the required packages (`transformers`, `peft`, `auto-gptq`)
- Prepared your training data in the correct format (see [Data Preparation](#5.1))
- Access to a GPU with at least 16GB VRAM (though even 12GB may work)

### Running Q-LoRA Fine-tuning

To run Q-LoRA fine-tuning on a single GPU, use the provided shell script:

```bash
sh finetune/finetune_qlora_single_gpu.sh
```

The script sets up the environment and runs fine-tuning with appropriate parameters:

- Uses FP16 precision (required for Q-LoRA, cannot use BF16)
- Keeps the vision transformer (ViT) parameters frozen
- Applies gradient checkpointing for further memory optimization
- Uses DeepSpeed Zero-2 optimization

Sources: [finetune/finetune_qlora_single_gpu.sh:1-39](), [README.md:1001-1012]()

### Key Parameters

Important parameters in the Q-LoRA fine-tuning script:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name_or_path` | Qwen/Qwen-VL-Chat-Int4 | Quantized model to use |
| `fp16` | True | Must use FP16 (not BF16) for Q-LoRA |
| `fix_vit` | True | Keeps vision transformer frozen |
| `per_device_train_batch_size` | 1 | Small batch size due to memory constraints |
| `gradient_accumulation_steps` | 8 | Accumulates gradients to simulate larger batch |
| `q_lora` | True | Enables Q-LoRA mode |
| `model_max_length` | 2048 | Maximum sequence length |

Sources: [finetune/finetune_qlora_single_gpu.sh:5-39]()

## Model Loading and Training Process

The fine-tuning process involves several key steps:

```mermaid
sequenceDiagram
    participant User
    participant Script as "finetune.py"
    participant Loader as "Model Loader"
    participant PEFT as "PEFT Library"
    participant Trainer as "Trainer"
    
    User->>Script: Run fine-tuning script
    Script->>Loader: Load Int4 quantized model
    Note over Loader: Uses GPTQConfig(bits=4)
    Loader->>PEFT: prepare_model_for_kbit_training()
    Note over PEFT: Makes Int4 model trainable via LoRA
    PEFT->>PEFT: get_peft_model()
    Note over PEFT: Attaches LoRA modules
    PEFT->>Trainer: Setup trainer with model
    Trainer->>Trainer: Train model
    Note over Trainer: Uses fp16, gradient checkpointing
    Trainer->>User: Save LoRA adapter weights
```

Sources: [finetune.py:298-345](), [finetune.py:356-363]()

## Memory and Speed Considerations

Q-LoRA significantly reduces the memory requirements compared to other fine-tuning methods, making it possible to fine-tune models on hardware with limited resources:

| Method | Memory Usage (2048 tokens) | Training Speed |
|--------|----------------------------|----------------|
| LoRA (Base model) | 38.7GB | 6.1s/it |
| LoRA (Chat model) | 27.3GB | 5.9s/it |
| Q-LoRA | 19.3GB | 7.9s/it |

The trade-off is slightly slower training speed due to the overhead of quantization. However, the memory benefits often outweigh this limitation, especially when working with limited hardware resources.

Sources: [README.md:1050-1069]()

## Important Implementation Details

### Differences from Standard LoRA

Q-LoRA differs from standard LoRA in several key aspects:

1. **Base Model**: Uses a 4-bit quantized model (Qwen-VL-Chat-Int4)
2. **Precision**: Requires FP16 precision (not BF16)
3. **Trainable Layers**: Does not make embedding or output layers trainable

### Code Implementation

The Q-LoRA implementation in the codebase determines whether to use quantization based on command-line arguments:

```python
quantization_config = GPTQConfig(bits=4, disable_exllama=True) if training_args.use_lora and lora_args.q_lora else None
```

When enabled, the model is prepared for k-bit training:

```python
if lora_args.q_lora:
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=training_args.gradient_checkpointing)
```

Sources: [finetune.py:304-308](), [finetune.py:340-343]()

## Using the Fine-tuned Model

After fine-tuning, the model can be loaded for inference:

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,  # path to the output directory
    device_map="auto",
    trust_remote_code=True
).eval()
```

Unlike LoRA models, Q-LoRA adapter weights **cannot** be merged with the base model. They must always be loaded as adapters on top of the quantized base model.

Sources: [README.md:1017-1025](), [README.md:1028-1043]()

## Best Practices and Limitations

### Recommended Practices

- Start with smaller sequence lengths if you encounter memory issues
- Monitor GPU memory usage during training to avoid OOM errors
- Use gradient accumulation to simulate larger batch sizes

### Limitations

- Cannot introduce new special tokens in Q-LoRA fine-tuning
- Cannot merge the adapter weights with the base model
- Limited to FP16 precision (no BF16 support)
- Slightly slower training compared to LoRA

Sources: [README.md:1011-1012](), [README.md:1028-1043]()

## Conclusion

Q-LoRA fine-tuning provides an effective way to customize Qwen-VL models with minimal memory requirements. It's particularly valuable for users with limited GPU resources who still need to adapt the model to specific downstream tasks. By combining quantization with low-rank adaptation, Q-LoRA enables fine-tuning on hardware that would otherwise be insufficient for working with large vision-language models.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [README.md](README.md)

</details>



## Overview

This document provides a comprehensive guide to deploying Qwen-VL models in production environments. It covers the available deployment options, requirements, and step-by-step instructions for setting up each deployment method. The focus is on three main deployment approaches: Web Demo, OpenAI-compatible API, and Docker deployment.

For information about model fine-tuning, see [Fine-tuning](#5).

Sources: [README.md:1073-1088]()

## Deployment Options

Qwen-VL models can be deployed in several ways depending on your use case and requirements. The following diagram illustrates the primary deployment options available:

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        WebDemo["Web Demo Interface"]
        OpenAIAPI["OpenAI-compatible API"]
        Int4API["Int4 Quantized API"]
        Docker["Docker Containers"]
    end
    
    subgraph "Configuration Files"
        DockerfileWeb["Dockerfile.qwendemo"]
        DockerfileAPI["Dockerfile.qwenopenai"]
        DockerfileInt4["Dockerfile.qwenint4openai"]
    end
    
    subgraph "Model Options"
        QwenVL["Qwen-VL"]
        QwenVLChat["Qwen-VL-Chat"]
        QwenVLChatInt4["Qwen-VL-Chat-Int4"]
    end
    
    WebDemo --> DockerfileWeb
    OpenAIAPI --> DockerfileAPI
    Int4API --> DockerfileInt4
    
    DockerfileWeb --> QwenVLChat
    DockerfileAPI --> QwenVLChat
    DockerfileInt4 --> QwenVLChatInt4
    
    Docker --> DockerfileWeb
    Docker --> DockerfileAPI
    Docker --> DockerfileInt4
```

Sources: [BUILD.md:1-41]()

## Deployment Requirements

Before deploying Qwen-VL models, ensure your environment meets the following requirements:

| Requirement | Specification |
|-------------|--------------|
| Python      | 3.8 and above |
| PyTorch     | 1.12 and above (2.0+ recommended) |
| CUDA        | 11.4 and above (for GPU users) |
| Memory      | 16GB+ RAM recommended |
| GPU Memory  | 24GB+ recommended for full models, 12GB+ for Int4 quantized models |

Additional package requirements vary based on the deployment method chosen.

Sources: [README.md:650-655]()

## Web Demo Deployment

The web demo provides an interactive interface for users to interact with Qwen-VL models through a browser.

### Installation

To set up the web demo, first install the required packages:

```bash
pip install -r requirements_web_demo.txt
```

### Running the Web Demo

After installing the requirements, you can run the web demo using:

```bash
python web_demo_mm.py
```

This will start a local web server, and you can access the demo by clicking on the generated link in your terminal.

### Docker Deployment for Web Demo

For containerized deployment, you can use Docker:

1. **Build the Docker image**:
```bash
docker build -t qwen-vl-chat:webdemo --platform linux/amd64 -f Dockerfile.qwendemo .
```

2. **Run the Docker container**:
```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat -p 8000:8000 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:webdemo
```

The web demo will be accessible at `http://localhost:8000`.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Web Browser" as B
    participant "Web Server" as S
    participant "Qwen-VL-Chat Model" as M
    
    U->>B: Access Web Demo URL
    B->>S: HTTP Request
    S->>B: Serve Web Interface
    U->>B: Input text and/or images
    B->>S: Send input to server
    S->>M: Process input with model
    M->>S: Generate response
    S->>B: Return model output
    B->>U: Display response
```

Sources: [README.md:1074-1088](), [BUILD.md:1-13]()

## OpenAI API Compatibility

Qwen-VL models can be deployed with an OpenAI-compatible API interface, allowing integration with existing applications that use the OpenAI API format.

### Standard API Deployment

1. **Build the Docker image**:
```bash
docker build -t qwen-vl-chat:openai --platform linux/amd64 -f Dockerfile.qwenopenai .
```

2. **Run the Docker container**:
```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat -p 8080:8080 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:openai
```

The API will be accessible at `http://localhost:8080`.

### Int4 Quantized API Deployment

For improved performance and reduced memory usage, you can deploy the Int4 quantized version of the model:

1. **Build the Docker image**:
```bash
docker build -t qwen-vl-chat:int4-openai --platform linux/amd64 -f Dockerfile.qwenint4openai .
```

2. **Run the Docker container**:
```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat-int4 -p 8080:8080 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:int4-openai
```

```mermaid
flowchart LR
    subgraph "Client Applications"
        Client1["Web App"]
        Client2["Mobile App"]
        Client3["Desktop App"]
    end
    
    subgraph "API Gateway"
        APIServer["OpenAI-compatible API Server"]
    end
    
    subgraph "Model Backend"
        QwenVLChatMod["Qwen-VL-Chat Model"]
        QwenVLChatInt4Mod["Qwen-VL-Chat-Int4 Model"]
    end
    
    Client1 --> APIServer
    Client2 --> APIServer
    Client3 --> APIServer
    
    APIServer --> QwenVLChatMod
    APIServer --> QwenVLChatInt4Mod
```

Sources: [BUILD.md:15-41]()

## Performance Considerations

### Int4 Quantization Benefits

The Int4 quantized model (`Qwen-VL-Chat-Int4`) provides significant performance improvements and reduced memory usage with minimal impact on model quality:

| Metric | BF16 Model | Int4 Model |
|--------|------------|------------|
| TouchStone ZH Score | 401.2 | 386.6 |
| TouchStone EN Score | 645.2 | 651.4 |
| Speed (2048 tokens) | 28.87 tokens/s | 37.79 tokens/s |
| Speed (8192 tokens) | 24.32 tokens/s | 34.34 tokens/s |
| Peak Memory (2048 tokens) | 22.60GB | 11.82GB |
| Peak Memory (8192 tokens) | 28.01GB | 17.23GB |

The Int4 quantized model is recommended for production deployments where memory efficiency and inference speed are important considerations.

```mermaid
flowchart TD
    subgraph "Model Selection Decision"
        Start["Select Deployment Model"]
        CheckMemory{"Is memory limited?"}
        CheckSpeed{"Is inference speed critical?"}
        CheckQuality{"Is maximum quality essential?"}
        UseBF16["Use BF16 Model\n(Qwen-VL-Chat)"]
        UseInt4["Use Int4 Model\n(Qwen-VL-Chat-Int4)"]
    end
    
    Start --> CheckMemory
    CheckMemory -->|"Yes"| UseInt4
    CheckMemory -->|"No"| CheckSpeed
    CheckSpeed -->|"Yes"| UseInt4
    CheckSpeed -->|"No"| CheckQuality
    CheckQuality -->|"Yes"| UseBF16
    CheckQuality -->|"No"| UseInt4
```

Sources: [README.md:872-901]()

## Integration Methods

When deploying Qwen-VL models, you can integrate them into your applications using several methods:

### Hugging Face Transformers Integration

For Python applications, you can use the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-VL-Chat", device_map="cuda", trust_remote_code=True).eval()

# Set generation config
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)

# Use the model
query = tokenizer.from_list_format([
    {'image': 'path_to_image.jpg'},
    {'text': 'Describe this image'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

### ModelScope Integration

Alternatively, you can use ModelScope for model access:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer

model_id = 'qwen/Qwen-VL-Chat'
model_dir = snapshot_download(model_id)

tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True).eval()

# Use the model
image_path = 'path_to_image.jpg'
response, history = model.chat(tokenizer, query=f'<img>{image_path}</img>What is this?', history=None)
```

### Integration with Int4 Quantized Models

For the Int4 quantized model, first install the required packages:

```bash
pip install optimum
git clone https://github.com/JustinLin610/AutoGPTQ.git & cd AutoGPTQ
pip install -v .
```

Then load the model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat-Int4", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()
```

```mermaid
flowchart TB
    subgraph "Integration Methods"
        HF["Hugging Face\nTransformers"]
        MS["ModelScope"]
        PT["PyTorch Direct"]
    end
    
    subgraph "Model Access"
        RemoteHF["Remote HF\nModel Repository"]
        RemoteMS["Remote ModelScope\nModel Repository"]
        LocalFiles["Local Model Files"]
    end
    
    subgraph "Application"
        WebApp["Web Application"]
        APIService["API Service"]
        BatchProcess["Batch Processing"]
    end
    
    HF --> RemoteHF
    MS --> RemoteMS
    HF --> LocalFiles
    MS --> LocalFiles
    PT --> LocalFiles
    
    RemoteHF --> WebApp
    RemoteHF --> APIService
    RemoteHF --> BatchProcess
    RemoteMS --> WebApp
    RemoteMS --> APIService
    RemoteMS --> BatchProcess
    LocalFiles --> WebApp
    LocalFiles --> APIService
    LocalFiles --> BatchProcess
```

Sources: [README.md:658-901]()

## Troubleshooting

Common issues that may arise during deployment and their solutions:

| Issue | Solution |
|-------|----------|
| Out of memory errors | Use the Int4 quantized model or reduce batch size |
| Slow inference | Enable GPU acceleration, use Int4 model, or optimize input processing |
| Docker build failures | Ensure correct Docker version and platform compatibility |
| API connection issues | Check port mappings and network configurations |
| Model loading errors | Verify correct model paths and trust_remote_code parameter |

For additional troubleshooting guidance, see the FAQ section of the repository: [README.md:1091-1093]()

Sources: [README.md:1091-1093]()

## Conclusion

This guide covered the deployment options for Qwen-VL models, including Web Demo, OpenAI-compatible API, and Docker deployments. We also discussed performance considerations with Int4 quantization and various integration methods using Hugging Face Transformers and ModelScope.

Choose the deployment method that best fits your requirements for performance, memory usage, and integration with existing systems.

For more details on specific aspects of Qwen-VL, refer to the following resources:
- [Getting Started](#3) - For basic setup and initial model usage
- [Fine-tuning](#5) - For customizing the model for specific tasks
- [Web Demo](#6.1) - For detailed information on the web demo deployment
- [OpenAI API Compatibility](#6.2) - For more details on API integration
- [Docker Deployment](#6.3) - For in-depth Docker deployment guidance

Sources: [README.md:1-1119](), [BUILD.md:1-41]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.qwendemo](Dockerfile.qwendemo)
- [README.md](README.md)

</details>



The Web Demo provides a graphical user interface for interacting with the Qwen-VL models through a web browser. It allows users to upload images, ask questions about them, and see the model's responses including text and bounding box annotations. This page covers how to set up and use the web-based interface for Qwen-VL-Chat.

For deploying the model as an API service, see [OpenAI API Compatibility](#6.2) instead.

## Architecture Overview

The web demo integrates the Qwen-VL-Chat model into a browser-based interface built with the Gradio framework:

```mermaid
graph TD
    User["User"] --> WebUI["Web Interface (Gradio)"]
    WebUI --> WebDemoScript["web_demo_mm.py"]
    WebDemoScript --> ModelLoader["Model Loader"]
    ModelLoader --> QwenVLChat["Qwen-VL-Chat Model"]
    WebDemoScript --> ImageProcessor["Image Processor"]
    WebDemoScript --> ChatProcessor["Chat Processor"]
    QwenVLChat --> Tokenizer["Tokenizer"]
    QwenVLChat --> |"model.chat()"| TextGeneration["Text Generation"]
    QwenVLChat --> BBoxGeneration["Bounding Box Generation"]
    ImageProcessor --> |"tokenizer.draw_bbox_on_latest_picture()"| BBoxVisualization["Bounding Box Visualization"]
    WebUI --> ResponseDisplay["Response Display"]
    ResponseDisplay --> User
```

Sources: [README.md:1075-1088]()

## Setup Options

You can run the web demo in two ways: directly on your local machine or using Docker.

### Local Setup

#### Prerequisites
- Python 3.8 or above
- PyTorch 1.12 or above (2.0+ recommended)
- CUDA 11.4+ recommended for GPU users

#### Installation Steps

1. Install the required web demo dependencies:

```bash
pip install -r requirements_web_demo.txt
```

2. Run the web demo script:

```bash
python web_demo_mm.py
```

3. Click on the link generated in the console (typically http://127.0.0.1:7860)

Sources: [README.md:1079-1087]()

### Docker Setup

For a containerized deployment:

1. Build the Docker image:

```bash
docker build -f Dockerfile.qwendemo -t qwen-vl-demo .
```

2. Run the container:

```bash
docker run -p 8000:8000 qwen-vl-demo
```

3. Access the web interface at http://localhost:8000

The Docker container automatically:
- Downloads the Qwen-VL-Chat model
- Installs all dependencies
- Sets up the proper environment including fonts for multi-language support
- Exposes the demo on port 8000

Sources: [Dockerfile.qwendemo:1-48]()

## Implementation Details

The web demo consists of the following technical components:

```mermaid
graph TD
    subgraph "Web Demo Components"
        WebDemoMM["web_demo_mm.py"]
        GradioInterface["Gradio Interface"]
        ModelComponents["Model Components"]
    end
    
    subgraph "Model Integration"
        AutoTokenizer["AutoTokenizer"]
        AutoModelForCausalLM["AutoModelForCausalLM"]
        ChatMethod["model.chat()"]
        DrawBBoxMethod["tokenizer.draw_bbox_on_latest_picture()"]
    end
    
    subgraph "User Interaction Flow"
        ImageUpload["Image Upload"]
        TextPrompt["Text Prompt"]
        ModelProcessing["Model Processing"]
        ResponseRendering["Response Rendering with BBoxes"]
    end
    
    WebDemoMM --> GradioInterface
    WebDemoMM --> ModelComponents
    ModelComponents --> AutoTokenizer
    ModelComponents --> AutoModelForCausalLM
    ModelComponents --> ChatMethod
    ModelComponents --> DrawBBoxMethod
    
    ImageUpload --> ModelProcessing
    TextPrompt --> ModelProcessing
    ModelProcessing --> ChatMethod
    ChatMethod --> ResponseRendering
    DrawBBoxMethod --> ResponseRendering
```

Sources: [README.md:673-711](), [Dockerfile.qwendemo:45-48]()

## Usage Examples

The web demo supports all the capabilities of Qwen-VL-Chat, including:

### Basic Image Chat

1. Upload an image using the interface
2. Type a question about the image (e.g., "What is in this picture?")
3. View the model's text response

### Object Grounding with Bounding Boxes

1. Upload an image
2. Ask the model to locate specific objects (e.g., "Point out the dog in this image")
3. The model will respond with text and annotate the image with bounding boxes

### Multi-turn Conversations

The interface maintains conversation history, allowing for follow-up questions about previously uploaded images.

### Multi-image Analysis

You can upload multiple images for comparative analysis or sequential reasoning.

Sources: [README.md:694-711]()

## Configuration Options

The web demo script supports several command-line arguments, as shown in the Docker deployment command:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `-c, --checkpoint-path` | Path to model checkpoint | (Auto-downloads) |
| `--server-name` | Server hostname | 127.0.0.1 |
| `--server-port` | Server port | 7860 (Docker uses 8000) |

Example with custom settings:

```bash
python web_demo_mm.py -c ./Qwen-VL-Chat --server-name 0.0.0.0 --server-port 8000
```

Sources: [Dockerfile.qwendemo:48]()

## System Requirements and Performance Considerations

- **Memory Usage**: The web demo requires sufficient RAM and GPU memory to run the Qwen-VL-Chat model
- **Reduced Memory Option**: For systems with limited memory, consider using the quantized Int4 model
- **Production Deployment**: The Docker container provides better isolation and reproducibility for production use

For troubleshooting common issues, refer to the [Troubleshooting and FAQ](#7) section.

Sources: [README.md:843-857](), [README.md:1090-1093]()

---

# Page: OpenAI API Compatibility

# OpenAI API Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.qwenopenai](Dockerfile.qwenopenai)
- [openai_api.py](openai_api.py)
- [requirements_openai_api.txt](requirements_openai_api.txt)

</details>



This document explains how to use Qwen-VL models through an OpenAI-compatible API interface. The implementation allows developers familiar with OpenAI's API ecosystem to easily integrate and interact with Qwen-VL models using the same request/response format. For general deployment information, see [Deployment](#6) and for Docker-specific deployment details, see [Docker Deployment](#6.3).

## Overview

Qwen-VL provides an OpenAI-compatible API server that implements endpoints matching OpenAI's API format. This allows applications built for OpenAI models to work with Qwen-VL with minimal modifications to client code. The primary implementation is in the `openai_api.py` script, which sets up a FastAPI server with endpoints that mirror OpenAI's API structure.

```mermaid
graph TD
    subgraph "Client Applications"
        Client["Client Application"]
    end
    
    subgraph "Qwen-VL OpenAI API Server"
        FastAPI["FastAPI Server\n(openai_api.py)"]
        Endpoints["API Endpoints\n/v1/models\n/v1/chat/completions"]
        Parser["Message Parser"]
        Generator["Response Generator"]
    end
    
    subgraph "Qwen-VL Model"
        Tokenizer["AutoTokenizer"]
        Model["AutoModelForCausalLM"]
    end
    
    Client -->|"OpenAI-compatible\nAPI Requests"| FastAPI
    FastAPI --> Endpoints
    Endpoints --> Parser
    Parser --> Generator
    Generator --> Endpoints
    
    Tokenizer --> Parser
    Tokenizer --> Generator
    Model --> Generator
```

Diagram: OpenAI API Server Architecture for Qwen-VL

Sources: [openai_api.py:1-503](), [Dockerfile.qwenopenai:1-54]()

## Deployment Options

### Docker Deployment

The simplest way to deploy the OpenAI API server is using the provided Docker configuration:

```mermaid
flowchart LR
    Docker["Docker CLI"] -->|"docker build -f Dockerfile.qwenopenai"| Image["Qwen-VL OpenAI API Image"]
    Image -->|"docker run -p 8080:8080"| Container["Running API Server"]
    Container -->|"Exposes"| Endpoint["http://localhost:8080"]
    User["API Client"] -->|"Requests"| Endpoint
```

Diagram: Docker Deployment Flow for OpenAI API Server

Sources: [Dockerfile.qwenopenai:1-54]()

The Docker configuration:
1. Uses a ModelScope base image with CUDA 11.7.1 and PyTorch 2.0.1
2. Installs required dependencies
3. Downloads the Qwen-VL-Chat model from Hugging Face
4. Exposes port 8080 for API access

To build and run the Docker container:

```bash
# Build the Docker image
docker build -f Dockerfile.qwenopenai -t qwen-vl-openai .

# Run the container
docker run -p 8080:8080 --gpus all qwen-vl-openai
```

### Manual Deployment

You can also run the API server directly without Docker:

1. Install the required dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements_openai_api.txt
```

2. Run the API server:
```bash
python openai_api.py --checkpoint-path path/to/Qwen-VL-Chat --server-name 0.0.0.0 --server-port 8080
```

Available command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--checkpoint-path` | Path to the model checkpoint | QWen/QWen-7B-Chat |
| `--cpu-only` | Run the server using CPU only | False |
| `--server-port` | Port for the API server | 8000 |
| `--server-name` | Server address to bind to | 127.0.0.1 |

Sources: [openai_api.py:449-474]()

## API Endpoints

The API server implements the following endpoints:

### 1. List Available Models

**Endpoint**: `GET /v1/models`

Returns a list of available models. Currently, this endpoint returns a single model card with ID "gpt-3.5-turbo".

**Response format**:
```json
{
  "object": "list",
  "data": [
    {
      "id": "gpt-3.5-turbo",
      "object": "model",
      "created": 1677610602,
      "owned_by": "owner"
    }
  ]
}
```

Sources: [openai_api.py:101-105]()

### 2. Chat Completions

**Endpoint**: `POST /v1/chat/completions`

Creates a model response for the given conversation.

**Request parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | string | Model ID to use (e.g., "gpt-3.5-turbo") |
| `messages` | array | Array of message objects with roles and content |
| `functions` | array (optional) | Array of function objects the model may call |
| `temperature` | float (optional) | Sampling temperature |
| `top_p` | float (optional) | Nucleus sampling parameter |
| `max_length` | integer (optional) | Maximum length of output tokens |
| `stream` | boolean (optional) | Whether to stream responses | 
| `stop` | array (optional) | Array of stop sequences |

**Response format**:
```json
{
  "model": "gpt-3.5-turbo",
  "object": "chat.completion",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      },
      "finish_reason": "stop"
    }
  ],
  "created": 1677610602
}
```

Sources: [openai_api.py:351-398]()

## Data Flow and Message Processing

The API server processes requests through several steps:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API Server"
    participant Parser as "Message Parser"
    participant Model as "Qwen-VL Model"
    participant Formatter as "Response Formatter"

    Client->>API: POST /v1/chat/completions
    API->>Parser: Parse request messages
    Note over Parser: Convert to Qwen-VL format
    Parser->>Model: Process query and history
    Model->>Formatter: Generate response
    Note over Formatter: Format as OpenAI response
    Formatter->>API: Return formatted response
    API->>Client: JSON response
```

Diagram: Request Processing Flow in OpenAI API Server

Sources: [openai_api.py:159-285](), [openai_api.py:351-398]()

## Message Format and Processing

The API supports different message roles similar to OpenAI's API:

1. **User**: Messages from the end-user
2. **Assistant**: Messages from the assistant (model)
3. **System**: Instructions to set the behavior of the assistant
4. **Function**: Messages containing function outputs

Messages are processed through the `parse_messages` function that converts the OpenAI format to Qwen-VL's internal format. The model processes these messages and generates a response, which is then converted back to the OpenAI format through the `parse_response` function.

Sources: [openai_api.py:159-285](), [openai_api.py:288-320]()

## Function Calling Support

The API supports function calling capabilities, allowing models to call external functions specified in the request. When using function calling:

1. Include a `functions` array in your request with function definitions
2. The model may generate a response with a `function_call` field
3. The client should execute the function and send the result back in a message with role "function"

```mermaid
flowchart TD
    Client["Client"] -->|"1. Request with functions"| API["API Server"]
    API -->|"2. Process and generate"| Model["Qwen-VL Model"]
    Model -->|"3. Response with function_call"| API
    API -->|"4. Return function_call"| Client
    Client -->|"5. Execute function"| Function["External Function"]
    Function -->|"6. Function result"| Client
    Client -->|"7. Send result as function message"| API
    API -->|"8. Process and generate final response"| Model
    Model -->|"9. Final response"| API
    API -->|"10. Return final response"| Client
```

Diagram: Function Calling Flow

Sources: [openai_api.py:130-200](), [openai_api.py:288-320]()

## Limitations and Considerations

1. **Streaming Support**: While the API includes streaming capability code, it's currently disabled for function calling scenarios and may have limitations.

2. **Custom Stop Words**: Custom stop words are not fully supported in streaming mode.

3. **System Role Handling**: The system role processing is handled specially to ensure compatibility with Qwen-VL models.

4. **Model Identification**: The API currently returns "gpt-3.5-turbo" as the model identifier regardless of the actual Qwen-VL model used.

5. **Image Processing**: When using Qwen-VL's image processing capabilities, images should be properly encoded and included in the message content.

Sources: [openai_api.py:152-158](), [openai_api.py:363-371]()

## Example Usage with Python Client

Here's an example of how to use the API with the OpenAI Python client:

```python
import openai

# Configure the client to use your Qwen-VL API server
openai.api_base = "http://localhost:8080/v1"
openai.api_key = "dummy_key"  # The API doesn't require authentication

# Create a chat completion
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "You are a helpful assistant that describes images."},
        {"role": "user", "content": "Describe this image: [image_url_or_base64]"}
    ],
    temperature=0.7
)

print(response.choices[0].message.content)
```

Sources: [openai_api.py:351-398]()

## Required Dependencies

The OpenAI API server requires the following dependencies:

```
fastapi
uvicorn
openai
pydantic
sse_starlette
```

These can be installed from the provided `requirements_openai_api.txt` file.

Sources: [requirements_openai_api.txt:1-6]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [Dockerfile.qwendemo](Dockerfile.qwendemo)
- [Dockerfile.qwenint4openai](Dockerfile.qwenint4openai)
- [Dockerfile.qwenopenai](Dockerfile.qwenopenai)

</details>



This page provides comprehensive documentation for deploying Qwen-VL models using Docker containers. It covers three deployment options: the web demo interface, the OpenAI-compatible API, and the Int4 quantized OpenAI-compatible API. For information about the web demo without Docker, see [Web Demo](#6.1), and for more details on the OpenAI API compatibility, see [OpenAI API Compatibility](#6.2).

## Overview of Docker Deployment Options

Qwen-VL provides three pre-configured Docker deployment options:

```mermaid
graph TD
    subgraph "Docker Deployment Options"
        WebDemo["Web Demo (Port 8000)"]
        OpenAIAPI["OpenAI API (Port 8080)"]
        Int4API["Int4 OpenAI API (Port 8080)"]
    end
    
    subgraph "Docker Configuration Files"
        DockerfileDemo["Dockerfile.qwendemo"]
        DockerfileAPI["Dockerfile.qwenopenai"]
        DockerfileInt4["Dockerfile.qwenint4openai"]
    end
    
    subgraph "Model Variants"
        QwenVLChat["Qwen-VL-Chat"]
        QwenVLChatInt4["Qwen-VL-Chat-Int4"]
    end
    
    DockerfileDemo --> WebDemo
    DockerfileAPI --> OpenAIAPI
    DockerfileInt4 --> Int4API
    
    QwenVLChat --> WebDemo
    QwenVLChat --> OpenAIAPI
    QwenVLChatInt4 --> Int4API
```

Sources: [Dockerfile.qwendemo](), [Dockerfile.qwenopenai](), [Dockerfile.qwenint4openai](), [BUILD.md]()

## Common Docker Container Structure

All deployment options use a similar container structure based on the ModelScope Docker image:

```mermaid
graph TD
    subgraph "Docker Container Structure"
        Base["ModelScope Base Image<br>Ubuntu 20.04, CUDA 11.7.1<br>Python 3.8, PyTorch 2.0.1"]
        Dependencies["Dependencies<br>requirements.txt<br>requirements_web_demo.txt"]
        Model["HuggingFace Model<br>Qwen-VL-Chat or Qwen-VL-Chat-Int4"]
        EntryPoint["Entry Point Script<br>web_demo_mm.py or openai_api.py"]
        User["Non-Root User<br>UID: 20001"]
        Port["Exposed Port<br>8000 or 8080"]
        Font["SimSun.ttf<br>For Chinese Text Support"]
    end
    
    Base --> Dependencies
    Dependencies --> Model
    Dependencies --> EntryPoint
    Model --> EntryPoint
    Font --> EntryPoint
    EntryPoint --> Port
    User --> EntryPoint
```

Sources: [Dockerfile.qwendemo](), [Dockerfile.qwenopenai](), [Dockerfile.qwenint4openai]()

## Web Demo Deployment

The web demo provides a user-friendly interface for interacting with Qwen-VL-Chat.

### Building the Web Demo Image

```bash
docker build -t qwen-vl-chat:webdemo --platform linux/amd64 -f Dockerfile.qwendemo .
```

### Running the Web Demo Container

```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat -p 8000:8000 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:webdemo
```

The web interface will be accessible at http://localhost:8000.

### Web Demo Container Details

| Component | Description |
|-----------|-------------|
| Base Image | ModelScope (Ubuntu 20.04, CUDA 11.7.1, Python 3.8, PyTorch 2.0.1) |
| Model | Qwen-VL-Chat (downloaded at build time) |
| Entry Point | `web_demo_mm.py` |
| Exposed Port | 8000 |
| User | UID 20001 (non-root) |

Sources: [Dockerfile.qwendemo](), [BUILD.md:1-13]()

## OpenAI-Compatible API Deployment

This option provides an OpenAI-compatible API interface for integrating Qwen-VL-Chat with applications that support the OpenAI API format.

### Building the OpenAI API Image

```bash
docker build -t qwen-vl-chat:openai --platform linux/amd64 -f Dockerfile.qwenopenai .
```

### Running the OpenAI API Container

```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat -p 8080:8080 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:openai
```

The API will be accessible at http://localhost:8080.

### OpenAI API Container Details

| Component | Description |
|-----------|-------------|
| Base Image | ModelScope (Ubuntu 20.04, CUDA 11.7.1, Python 3.8, PyTorch 2.0.1) |
| Model | Qwen-VL-Chat (downloaded at build time) |
| Entry Point | `openai_api.py` |
| Exposed Port | 8080 |
| User | UID 20001 (non-root) |
| Additional Dependencies | OpenAI API dependencies from `requirements_openai_api.txt` |

Sources: [Dockerfile.qwenopenai](), [BUILD.md:15-27]()

## Int4 Quantized OpenAI API Deployment

This deployment option uses the Int4 quantized version of Qwen-VL-Chat for reduced memory usage and faster inference while maintaining API compatibility.

### Building the Int4 OpenAI API Image

```bash
docker build -t qwen-vl-chat:int4-openai --platform linux/amd64 -f Dockerfile.qwenint4openai .
```

### Running the Int4 OpenAI API Container

```bash
docker run -it --gpus device=0 -d --restart always -v /var/run/docker.sock:/var/run/docker.sock --name qwen-vl-chat-int4 -p 8080:8080 --user=20001:20001 --platform linux/amd64 qwen-vl-chat:int4-openai
```

The API will be accessible at http://localhost:8080.

### Int4 OpenAI API Container Details

| Component | Description |
|-----------|-------------|
| Base Image | ModelScope (Ubuntu 20.04, CUDA 11.7.1, Python 3.8, PyTorch 2.0.1) |
| Model | Qwen-VL-Chat-Int4 (downloaded at build time) |
| Entry Point | `openai_api.py` |
| Exposed Port | 8080 |
| User | UID 20001 (non-root) |
| Additional Dependencies | OpenAI API dependencies and quantization libraries (optimum, auto-gptq) |

Sources: [Dockerfile.qwenint4openai](), [BUILD.md:29-41]()

## Common Docker Configuration Options

The following table outlines common configuration options applicable to all three Docker deployment types:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--gpus` | Specifies which GPU(s) to use | `--gpus device=0` or `--gpus all` |
| `-d` | Runs container in detached mode | `-d` |
| `--restart always` | Automatically restarts the container | `--restart always` |
| `-p` | Maps container port to host port | `-p 8080:8080` |
| `--user` | Specifies the user to run as | `--user=20001:20001` |
| `--platform` | Specifies the platform architecture | `--platform linux/amd64` |
| `-v` | Mounts a volume | `-v /var/run/docker.sock:/var/run/docker.sock` |

Sources: [BUILD.md]()

## Dockerfile Components and Settings

All three Dockerfiles share common components and settings:

```mermaid
graph TD
    subgraph "Dockerfile Components"
        BaseImage["Base Image<br>ModelScope Docker Image"]
        Git["Git LFS Installation"]
        Requirements["Dependency Installation<br>requirements.txt<br>requirements_web_demo.txt"]
        EnvVars["Environment Variables<br>HF_DATASETS_OFFLINE=1<br>TRANSFORMERS_OFFLINE=1<br>TZ=Asia/Shanghai"]
        UserSetup["User Setup<br>UID 20001"]
        ModelClone["Model Clone<br>from HuggingFace"]
        FontInstall["Font Installation<br>SimSun.ttf"]
        MainApp["Main Application<br>web_demo_mm.py or openai_api.py"]
        PortExpose["Port Exposure<br>8000 or 8080"]
        CMD["Container Entry Point"]
    end
    
    BaseImage --> Git
    Git --> Requirements
    Requirements --> EnvVars
    EnvVars --> UserSetup
    UserSetup --> ModelClone
    ModelClone --> FontInstall
    FontInstall --> MainApp
    MainApp --> PortExpose
    PortExpose --> CMD
    
    subgraph "Int4 Additional Components"
        QuantLibs["Quantization Libraries<br>optimum, auto-gptq"]
    end
    
    Requirements --> QuantLibs
    QuantLibs --> ModelClone
```

Sources: [Dockerfile.qwendemo](), [Dockerfile.qwenopenai](), [Dockerfile.qwenint4openai]()

## Performance and Resource Considerations

When deploying Qwen-VL models with Docker, consider the following performance and resource factors:

| Deployment Option | Memory Usage | Inference Speed | Use Case |
|-------------------|--------------|----------------|----------|
| Web Demo | Standard | Standard | Interactive testing, demonstrations |
| OpenAI API | Standard | Standard | Production API integrations, applications |
| Int4 OpenAI API | Reduced (~4x less) | Faster | Resource-constrained environments, high-throughput applications |

The Int4 quantized model provides a significant reduction in memory usage with minimal impact on model quality, making it suitable for resource-constrained environments or when optimizing for cost.

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| GPU not detected | Ensure NVIDIA drivers and nvidia-docker are properly installed. Use `--gpus device=0` or `--gpus all` flag. |
| Permission issues | Make sure the user specified with `--user` has appropriate permissions. |
| Port conflicts | Change the host port mapping in the `-p` flag if the default ports (8000/8080) are already in use. |
| Container crashes | Check container logs with `docker logs qwen-vl-chat` to diagnose the issue. |

### Checking Container Status

```bash
# List all running containers
docker ps

# View container logs
docker logs qwen-vl-chat

# Enter container shell
docker exec -it qwen-vl-chat bash
```

## Conclusion

Docker deployment provides a consistent and isolated environment for running Qwen-VL models across different setups. Choose the deployment option that best fits your needs:

- Web Demo for user-friendly interactions and demonstrations
- OpenAI API for standard application integrations
- Int4 OpenAI API for resource-optimized deployments

All options provide the full capabilities of Qwen-VL models with different resource usage profiles and integration methods.

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)

</details>



This document provides solutions to common issues encountered when working with the Qwen-VL models and answers frequently asked questions. It covers installation problems, model loading errors, inference issues, fine-tuning challenges, and deployment concerns.

For basic usage information, refer to [Getting Started](#3) and its subsections. For detailed information about model architecture, see [Model Architecture](#2).

## Common Installation Issues

### Environment Setup Problems

| Issue | Solution |
|-------|----------|
| **Python version incompatibility** | Ensure you're using Python 3.8 or above as specified in the requirements. |
| **PyTorch installation errors** | Install PyTorch 1.12+ (PyTorch 2.0+ recommended) with the CUDA version matching your environment. |
| **CUDA compatibility issues** | Use CUDA 11.4 or higher for optimal performance. Run `nvidia-smi` to check your installed version. |
| **Missing dependencies** | Run `pip install -r requirements.txt` to install all dependencies at once. |

```bash
# Recommended installation steps
pip install -r requirements.txt
```

If you're experiencing issues with the AutoGPTQ package for quantization:

```bash
# Alternative installation for quantized models
pip install optimum
git clone https://github.com/JustinLin610/AutoGPTQ.git & cd AutoGPTQ
pip install -v .
```

Sources: [README.md:651-665](), [README.md:850-855]()

## Model Loading Problems

### Troubleshooting Model Loading Workflow

```mermaid
flowchart TD
    start["Start Loading Model"] --> attempt["Attempt to Load Model"]
    
    attempt --> hf_attempt["Try Hugging Face"]
    attempt --> ms_attempt["Try ModelScope"]
    
    hf_attempt --> hf_error{"Error?"}
    ms_attempt --> ms_error{"Error?"}
    
    hf_error -->|Yes| hf_issue["Possible Issues:<br>1. Network issues<br>2. Trust remote code<br>3. Device mapping<br>4. Memory insufficient"]
    ms_error -->|Yes| ms_issue["Possible Issues:<br>1. Network issues<br>2. Version mismatch<br>3. Device mapping<br>4. Memory insufficient"]
    
    hf_issue --> network_fix["Network Issue:<br>Use ModelScope as alternative"]
    hf_issue --> trust_fix["Trust remote code Issue:<br>Set trust_remote_code=True"]
    hf_issue --> device_fix["Device mapping Issue:<br>Specify correct device_map"]
    hf_issue --> memory_fix["Memory Issue:<br>Use Int4 quantized model<br>or reduce precision"]
    
    ms_issue --> ms_network_fix["Network Issue:<br>Try offline download"]
    ms_issue --> ms_version_fix["Version Issue:<br>Specify correct revision"]
    ms_issue --> ms_device_fix["Device mapping Issue:<br>Use device_map='auto'"]
    ms_issue --> ms_memory_fix["Memory Issue:<br>Use Int4 model or fp16/bf16"]
    
    hf_error -->|No| success["Successfully loaded model"]
    ms_error -->|No| success
    
    network_fix --> retry["Retry loading"]
    trust_fix --> retry
    device_fix --> retry
    memory_fix --> retry
    
    ms_network_fix --> ms_retry["Retry loading"]
    ms_version_fix --> ms_retry
    ms_device_fix --> ms_retry
    ms_memory_fix --> ms_retry
    
    retry --> attempt
    ms_retry --> attempt
```

Sources: [README.md:673-711](), [README.md:763-780](), [README.md:787-827]()

### Common Model Loading Errors

| Error | Solution |
|-------|----------|
| **Network errors when downloading from HuggingFace** | Use ModelScope as an alternative: `model_dir = snapshot_download('qwen/Qwen-VL-Chat')` |
| **"module 'transformers' has no attribute 'AutoModelForCausalLM'"** | Ensure you've specified `trust_remote_code=True` when loading the model |
| **CUDA out of memory** | Try using the Int4 quantized model, enable fp16/bf16, or use `device_map="auto"` |
| **Model not found** | Verify the model name is correct: 'Qwen/Qwen-VL', 'Qwen/Qwen-VL-Chat', or 'Qwen/Qwen-VL-Chat-Int4' |

```python
# Reliable model loading pattern - from local directory after downloading
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model checkpoint to a local directory
model_dir = snapshot_download('qwen/Qwen-VL-Chat')

# Loading from local checkpoint
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="cuda",  # Try "auto" if this fails
    trust_remote_code=True
).eval()
```

Sources: [README.md:763-780]()

## Input and Output Formatting Issues

### Image Input Problems

```mermaid
flowchart TD
    start["Image Input"] --> format_check{"Correct Format?"}
    
    format_check -->|No| format_issue["Format Issues:<br>1. Incorrect path format<br>2. Unsupported image type<br>3. Image not found<br>4. URL access denied"]
    format_check -->|Yes| size_check{"Image Size Issues?"}
    
    format_issue --> path_fix["Fix path:<br>Use correct local path<br>or valid URL"]
    format_issue --> type_fix["Convert to supported<br>image format"]
    format_issue --> access_fix["Check file permissions<br>or URL accessibility"]
    
    size_check -->|Yes| size_issue["Size Issues:<br>1. Image too large<br>2. Abnormal aspect ratio"]
    size_check -->|No| tokenize["Tokenize with<br>from_list_format"]
    
    size_issue --> resize_fix["Resize image to<br>appropriate dimensions"]
    size_issue --> crop_fix["Crop image to<br>reasonable proportions"]
    
    path_fix --> retry["Retry with corrected input"]
    type_fix --> retry
    access_fix --> retry
    resize_fix --> retry
    crop_fix --> retry
    
    retry --> format_check
    
    tokenize --> model_input["Input to model"]
    model_input --> success["Successful processing"]
```

Sources: [README.md:693-706](), [README.md:739-753]()

### Bounding Box Interpretation Issues

| Issue | Solution |
|-------|----------|
| **Bounding boxes not displaying** | Ensure you call `tokenizer.draw_bbox_on_latest_picture(response, history)` after model response |
| **Incorrect bounding box coordinates** | Remember coordinates are normalized in range [0, 1000), not pixels |
| **No bounding boxes in output** | The model may not have detected any object to bound, or the prompt may need to be more specific |
| **Cannot save output image** | Check if the image variable returned from `draw_bbox_on_latest_picture` is None; if so, there are no bounding boxes |

```python
# Correct pattern for bounding box visualization
response, history = model.chat(tokenizer, '框出图中击掌的位置', history=history)
print(response)  # Should contain <ref>击掌</ref><box>(536,509),(588,602)</box>
image = tokenizer.draw_bbox_on_latest_picture(response, history)
if image:
    image.save('output.jpg')
else:
    print("No bounding boxes detected")
```

Sources: [README.md:706-711](), [README.md:821-828]()

## Runtime and Inference Issues

### Memory Management and Device Configuration

```mermaid
flowchart TD
    start["Memory Issues"] --> issue_type{"Error Type"}
    
    issue_type -->|"CUDA Out of Memory"| cuda_solutions["Possible Solutions"]
    issue_type -->|"CPU Memory Error"| cpu_solutions["Possible Solutions"]
    issue_type -->|"Slow Inference"| perf_solutions["Performance Solutions"]
    
    cuda_solutions --> quantize["Use Int4 quantized model:<br>Qwen-VL-Chat-Int4"]
    cuda_solutions --> precision["Enable mixed precision:<br>fp16=True or bf16=True"]
    cuda_solutions --> device_map["Use device_map='auto'<br>for multi-GPU systems"]
    
    cpu_solutions --> reduce_batch["Reduce batch size"]
    cpu_solutions --> cpu_only["Specify device_map='cpu'"]
    
    perf_solutions --> quant_speed["Use Int4 model<br>(30-40% faster)"]
    perf_solutions --> fp16_speed["Use fp16 for V100, P100, T4 GPUs"]
    perf_solutions --> bf16_speed["Use bf16 for A100, H100,<br>RTX3060, RTX3070 GPUs"]
    
    quantize --> memory_impact["Reduces memory by ~47%<br>22.6GB → 11.8GB (2048 tokens)<br>28.0GB → 17.2GB (8192 tokens)"]
    precision --> prec_impact["Reduces memory by ~15-20%"]
    
    quant_speed --> speed_impact["Improves speed by ~31%<br>28.9 → 37.8 tokens/s (2048 tokens)<br>24.3 → 34.3 tokens/s (8192 tokens)"]
```

Sources: [README.md:882-898](), [README.md:871-879]()

### Common Runtime Errors

| Error | Solution |
|-------|----------|
| **RuntimeError: CUDA out of memory** | Use the Int4 quantized model, enable mixed precision with fp16/bf16, or reduce context length |
| **RuntimeError: expected scalar type Half but found Float** | Ensure you're not mixing precision types; if using fp16, ensure the inputs are also converted |
| **AttributeError: module has no attribute 'generation_config'** | Update transformers to 4.32.0+ or manually set generation_config |
| **Multi-image input issues** | Format as `Picture 1: <img>path1</img>\nPicture 2: <img>path2</img>\nYour prompt` |
| **Empty or unexpected responses** | Check if your prompt is clear; the model's responses can vary based on the instruction clarity |

```python
# Example for setting generation_config manually (for older transformers)
from transformers.generation import GenerationConfig
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)
```

Sources: [README.md:681-692](), [README.md:809-810]()

## Fine-tuning Problems

### Fine-tuning Method Selection

```mermaid
flowchart TD
    start["Fine-tuning Need"] --> gpu_check{"GPU Memory Available?"}
    
    gpu_check -->|"80GB+ A100"| full["Full Parameter Fine-tuning<br>finetune_ds.sh"]
    gpu_check -->|"24-40GB GPU"| lora["LoRA Fine-tuning<br>finetune_lora_ds.sh<br>finetune_lora_single_gpu.sh"]
    gpu_check -->|"<24GB GPU"| qlora["Q-LoRA Fine-tuning<br>finetune_qlora_ds.sh<br>finetune_qlora_single_gpu.sh"]
    
    full --> mem_req1["Memory Requirements:<br>~40+ GB minimum<br>Best for production quality"]
    lora --> mem_req2["Memory Requirements:<br>~23GB for LoRA (Chat)<br>~37GB for LoRA (Base)<br>Good compromise solution"]
    qlora --> mem_req3["Memory Requirements:<br>~17-19GB<br>Most memory efficient"]
    
    mem_req1 --> speed1["Speed:<br>Slower training<br>Fastest inference"]
    mem_req2 --> speed2["Speed:<br>~2.2-6.1s/it depending on<br>sequence length (384-2048)"]
    mem_req3 --> speed3["Speed:<br>~4.2-7.9s/it depending on<br>sequence length (384-2048)"]
    
    speed1 --> output1["Output:<br>Complete model checkpoint"]
    speed2 --> output2["Output:<br>Small adapter weights<br>Requires base model for inference"]
    speed3 --> output3["Output:<br>Small quantized adapter weights<br>Requires Int4 base model"]
```

Sources: [README.md:965-971](), [README.md:978-982](), [README.md:990-996](), [README.md:1032-1049]()

### Data Preparation for Fine-tuning

| Issue | Solution |
|-------|----------|
| **Data format errors** | Ensure data is in the correct JSON format with `id` and `conversations` fields as shown in the examples |
| **Image path problems** | Use format `Picture id: <img>img_path</img>\n{your prompt}` where `id` is the position number starting from 1 |
| **Bounding box format issues** | Use `<box>(x1,y1),(x2,y2)</box>` with coordinates normalized to [0, 1000) range |
| **Text reference format issues** | Use `<ref>text_caption</ref>` for text descriptions corresponding to bounding boxes |

```json
[
  {
    "id": "identity_0",
    "conversations": [
      {
        "from": "user",
        "value": "Picture 1: <img>path/to/image.jpg</img>\nWhat's in this picture?"
      },
      {
        "from": "assistant",
        "value": "The picture shows a dog playing on the beach."
      },
      {
        "from": "user",
        "value": "Draw a box around the dog"
      },
      {
        "from": "assistant",
        "value": "<ref>dog</ref><box>(219,424),(576,896)</box>"
      }
    ]
  }
]
```

Sources: [README.md:912-948](), [README.md:952-954]()

### Common Fine-tuning Errors

| Error | Solution |
|-------|----------|
| **CUDA out of memory during fine-tuning** | Try LoRA or Q-LoRA instead of full parameter fine-tuning |
| **DeepSpeed errors** | Ensure DeepSpeed is installed with `pip install deepspeed` |
| **Special tokens not learned** | When fine-tuning base model with LoRA, embedding and output layers are trainable by default |
| **Distributed training errors** | Check that distributed training parameters match your hardware setup |
| **Empty dataset errors** | Verify data path is correct and JSON format is valid |

```bash
# Q-LoRA is usually the safest option for limited GPU memory
sh finetune/finetune_qlora_single_gpu.sh
```

Sources: [README.md:990-998](), [README.md:1029-1030]()

## Deployment Problems

### Deployment Method Comparison

```mermaid
flowchart TD
    start["Deployment Need"] --> use_case{"Use Case"}
    
    use_case -->|"Interactive Demo"| web_ui["Web UI Demo<br>web_demo_mm.py"]
    use_case -->|"API Service"| api["OpenAI API Compatible<br>Dockerfile.qwenopenai"]
    use_case -->|"Low-Resource API"| int4_api["Int4 API Service<br>Dockerfile.qwenint4openai"]
    
    web_ui --> web_req["Requirements:<br>- Gradio<br>- ~24GB GPU memory<br>- Internet access for CDN"]
    api --> api_req["Requirements:<br>- Docker<br>- ~24GB GPU memory<br>- Port accessibility"]
    int4_api --> int4_req["Requirements:<br>- Docker<br>- ~12GB GPU memory<br>- Port accessibility"]
    
    web_ui --> web_issues["Common Issues:<br>1. Port conflicts<br>2. Memory errors<br>3. UI resource loading"]
    api --> api_issues["Common Issues:<br>1. Docker build failures<br>2. Container crashes<br>3. API format mismatches"]
    int4_api --> int4_issues["Common Issues:<br>1. AutoGPTQ dependency<br>2. Docker build failures<br>3. Inference accuracy"]
    
    web_issues --> web_fix["Solutions:<br>1. Change port in code<br>2. Use Int4 model<br>3. Check internet connection"]
    api_issues --> api_fix["Solutions:<br>1. Check Docker logs<br>2. Monitor memory usage<br>3. Follow OpenAI API format"]
    int4_issues --> int4_fix["Solutions:<br>1. Install AutoGPTQ<br>2. Check Docker logs<br>3. Fine-tune if needed"]
```

Sources: [README.md:1054-1068](), [README.md:843-898]()

### Docker Deployment Issues

| Issue | Solution |
|-------|----------|
| **Docker build failures** | Check if all dependencies are correctly specified in the Dockerfile |
| **Container crashes on startup** | Ensure sufficient GPU memory is available; try the Int4 model for lower memory requirements |
| **API endpoint unreachable** | Verify port forwarding is correctly set up and firewall isn't blocking access |
| **Web demo not loading** | Ensure all requirements in `requirements_web_demo.txt` are installed |
| **Model loading timeout** | Increase timeout settings or pre-download the model using ModelScope |

```bash
# For web demo
pip install -r requirements_web_demo.txt
python web_demo_mm.py

# For Docker deployment
# First ensure Docker and NVIDIA Container Toolkit are installed
```

Sources: [README.md:1054-1068]()

## Performance Optimization Questions

### Memory Usage Comparison

| Model | Precision | Peak Memory (2048 tokens) | Peak Memory (8192 tokens) |
|-------|-----------|----------------------------|----------------------------|
| Qwen-VL-Chat | BF16 | 22.60 GB | 28.01 GB |
| Qwen-VL-Chat-Int4 | Int4 | 11.82 GB | 17.23 GB |

### Inference Speed Comparison

| Model | Precision | Speed (2048 tokens) | Speed (8192 tokens) |
|-------|-----------|---------------------|---------------------|
| Qwen-VL-Chat | BF16 | 28.87 tokens/s | 24.32 tokens/s |
| Qwen-VL-Chat-Int4 | Int4 | 37.79 tokens/s | 34.34 tokens/s |

### Performance vs Accuracy Trade-offs

| Model | TouchStone ZH Score | TouchStone EN Score | Memory Benefit | Speed Benefit |
|-------|---------------------|---------------------|----------------|---------------|
| Qwen-VL-Chat (BF16) | 401.2 | 645.2 | Baseline | Baseline |
| Qwen-VL-Chat-Int4 | 386.6 | 651.4 | ~47% reduction | ~31% faster |

Sources: [README.md:874-879](), [README.md:882-898]()

## General FAQs

### Model Capabilities

**Q: What types of images can Qwen-VL process?**  
A: Qwen-VL can process various image types including photographs, documents, charts, and diagrams. The standard models operate at 448×448 resolution, while Qwen-VL-Plus and Qwen-VL-Max support higher resolutions.

**Q: Can Qwen-VL handle multiple images at once?**  
A: Yes, you can input multiple images using the format: `Picture 1: <img>path1</img>\nPicture 2: <img>path2</img>\nYour prompt`.

**Q: What languages does Qwen-VL support?**  
A: Qwen-VL naturally supports English, Chinese, and multi-lingual conversation, including end-to-end recognition of Chinese and English text in images.

**Q: Can the model process very large images?**  
A: The base Qwen-VL and Qwen-VL-Chat models use 448×448 resolution. If you need higher resolution support, consider Qwen-VL-Plus and Qwen-VL-Max which support resolutions above one million pixels.

Sources: [README.md:153-159](), [README.md:40-55]()

### Model Selection

**Q: Which model variant should I use?**  
A: 
- For general use: `Qwen-VL-Chat`
- For memory-constrained environments: `Qwen-VL-Chat-Int4`
- For high-resolution image processing: `Qwen-VL-Plus` or `Qwen-VL-Max`
- For fine-tuning: Start with `Qwen-VL` base model

**Q: What are the differences between Qwen-VL and Qwen-VL-Chat?**  
A: Qwen-VL is the pre-trained base model, while Qwen-VL-Chat is fine-tuned for conversation with alignment techniques. For most user-facing applications, Qwen-VL-Chat is recommended.

**Q: When should I use the quantized Int4 model?**  
A: Use the Int4 model when you have limited GPU memory or need faster inference. It offers ~47% memory reduction with minimal impact on performance.

Sources: [README.md:169-171](), [README.md:843-879]()

### Practical Use Questions

**Q: How do I improve response quality for specific tasks?**  
A: Try providing more detailed prompts or example instructions. For specialized use cases, consider fine-tuning on domain-specific data.

**Q: Is it possible to commercial use Qwen-VL?**  
A: Yes, commercial use is allowed under the license terms. Fill out the questionnaire linked in the README for commercial use applications.

**Q: How can I contribute to the Qwen-VL project?**  
A: You can contribute by reporting issues, submitting pull requests, or contacting the development team via email at qianwen_opensource@alibabacloud.com.

**Q: Where can I find more examples of using Qwen-VL?**  
A: Check the TUTORIAL.md file for more detailed usage examples and advanced features.

Sources: [README.md:1078-1079](), [README.md:1095-1097](), [README.md:34]()