# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-Reward/README.md](InternLM-XComposer-2.5-Reward/README.md)
- [InternLM-XComposer-2.5-Reward/README_CN.md](InternLM-XComposer-2.5-Reward/README_CN.md)
- [InternLM-XComposer-2.5-Reward/assets/logo_cn.png](InternLM-XComposer-2.5-Reward/assets/logo_cn.png)
- [InternLM-XComposer-2.5-Reward/assets/logo_en.png](InternLM-XComposer-2.5-Reward/assets/logo_en.png)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



InternLM-XComposer-2.5 (IXC-2.5) is a versatile multimodal large language model that combines vision and language capabilities to perform a wide range of tasks. This document provides a high-level overview of the repository, explaining its architecture, key components, capabilities, and usage patterns.

IXC-2.5 is designed to excel in text-image comprehension and composition tasks, achieving GPT-4V level capabilities with a 7B parameter language model backend. The system supports ultra-high resolution image understanding, fine-grained video analysis, multi-turn multi-image dialogue, webpage generation, and article composition.

For detailed information about model architecture internals, see [Model Architecture](#2). For specific projects like ShareGPT4V, OmniLive, and DualFocus, see [Projects](#3).

Sources: [README.md:63-82](https://github.com/InternLM/InternLM-XComposer)

## System Architecture

The InternLM-XComposer-2.5 system consists of several integrated components working together to provide multimodal capabilities:

### High-Level Architecture

```mermaid
graph TD
    A["InternLM-XComposer-2.5"] --> B["Core Model Components"]
    A --> C["Specialized Projects"]
    A --> D["Usage & Deployment Tools"]
    A --> E["Evaluation"]
    
    B --> B1["Vision Encoder (ViT 560×560)"]
    B --> B2["LLM Backend (7B Parameters)"]
    B --> B3["RoPE Extrapolation (96K Context)"]
    
    C --> C1["ShareGPT4V"]
    C --> C2["OmniLive"]
    C --> C3["DualFocus"]
    
    D --> D1["Finetuning"]
    D --> D2["Inference Examples"]
    D --> D3["Gradio Demos"]
    D --> D4["4-bit Quantization"]
    
    E --> E1["28 Multimodal Benchmarks"]
    E --> E2["Visual & Video Evaluation"]
    E --> E3["Structured Data Evaluation"]
```

Sources: [README.md:64-76](https://github.com/InternLM/InternLM-XComposer)

### Data Flow and Processing

The following diagram illustrates how different types of inputs are processed through the system:

```mermaid
flowchart LR
    Input["User Input"] --> Type{"Input Type"}
    Type -->|"Text"| TextProc["Text Processing"]
    Type -->|"Image"| ImageProc["Image Processing"]
    Type -->|"Video"| VideoProc["Video Processing"]
    Type -->|"Audio"| AudioProc["Audio Processing"]
    
    ImageProc --> VisionEncoder["ViT Vision Encoder"]
    VideoProc --> FrameExtr["Frame Extraction"] --> VisionEncoder
    AudioProc --> AudioEncoder["Audio Encoder"]
    
    TextProc --> LLM["InternLM 7B LLM Backend"]
    VisionEncoder --> LLM
    AudioEncoder --> LLM
    
    LLM --> OutputType{"Task Type"}
    OutputType -->|"Conversation"| TextResp["Text Response"]
    OutputType -->|"Webpage"| HTMLGen["HTML/CSS/JS Generation"]
    OutputType -->|"Article"| ArticleGen["Article Generation"]
    
    subgraph "Deployment Options"
        D1["Standard Inference"]
        D2["Multi-GPU with accelerate"]
        D3["4-bit with LMDeploy"]
        D4["Gradio Interface"]
    end
    
    TextResp & HTMLGen & ArticleGen --- D1 & D2 & D3 & D4
```

Sources: [README.md:176-439](https://github.com/InternLM/InternLM-XComposer)

## Key Features and Capabilities

InternLM-XComposer-2.5 offers several key capabilities that differentiate it from other multimodal models:

1. **Ultra-High Resolution Understanding**: Enhances dynamic resolution with a native 560×560 ViT vision encoder, supporting high-resolution images with any aspect ratio.

2. **Fine-Grained Video Understanding**: Treats videos as composite images consisting of tens to hundreds of frames, capturing fine details through dense sampling.

3. **Multi-Turn Multi-Image Dialogue**: Supports free-form conversations involving multiple images, enabling natural human interaction across multiple rounds.

4. **Webpage Crafting**: Creates webpages by composing source code (HTML, CSS, and JavaScript) from text-image instructions or screenshots.

5. **High-Quality Article Composition**: Leverages Chain-of-Thought (CoT) and Direct Preference Optimization (DPO) techniques to enhance content quality.

6. **Long Context Support**: Trained with 24K interleaved image-text contexts, extending to 96K long contexts via RoPE extrapolation.

Sources: [README.md:64-76](https://github.com/InternLM/InternLM-XComposer)

## Model Variants and Ecosystem

InternLM-XComposer-2.5 is part of a larger ecosystem of models with various specializations:

```mermaid
graph TD
    subgraph "InternLM-XComposer Family"
        IXC25["InternLM-XComposer-2.5 (7B)"] --- IXC2["InternLM-XComposer2 (7B)"]
        IXC2 --- IXC1["InternLM-XComposer (Original)"]
        
        IXC25 --- IXC25R["XComposer-2.5-Reward<br>For RLHF"]
        IXC25 --- IXC25OL["XComposer-2.5-OmniLive<br>For Streaming Media"]
        
        IXC2 --- IXC24K["XComposer2-4KHD<br>For High-Resolution"]
        IXC2 --- IXC2VL["XComposer2-VL<br>For Vision-Language Tasks"]
        
        subgraph "Quantized Variants"
            IXC254B["XComposer-2.5-7B-4bit"]
            IXC24B["XComposer2-7B-4bit"]
            IXC2VL4B["XComposer2-VL-7B-4bit"]
            IXC14B["XComposer-7B-4bit"]
        end
        
        IXC25 --- IXC254B
        IXC2 --- IXC24B
        IXC2VL --- IXC2VL4B
        IXC1 --- IXC14B
    end
```

This model family is organized chronologically with specialized variants for different use cases and deployment scenarios.

| Model | Use Case | Available Formats |
|-------|----------|-------------------|
| InternLM-XComposer-2.5 | General-purpose, video, multi-image, 4K images | Standard, 4-bit |
| InternLM-XComposer-2.5-Reward | Reinforcement learning from human feedback | Standard |
| InternLM-XComposer-2.5-OmniLive | Streaming audio/video | Standard |
| InternLM-XComposer2-4KHD | High-resolution image understanding | Standard |
| InternLM-XComposer2/VL | Text-image composition and benchmarks | Standard, 4-bit |
| InternLM-XComposer | Original model (older version) | Standard, 4-bit |

Sources: [README.md:126-139](https://github.com/InternLM/InternLM-XComposer)

## Projects 

The repository includes several specialized projects that extend the core functionality:

### ShareGPT4V

ShareGPT4V is a project for improving large multi-modal models with better captions:
- Provides a large-scale, highly descriptive image-text dataset generated by GPT4-Vision
- Includes approximately 100K GPT4V-generated captions and 1.2M high-quality captions
- Offers a superior multimodal model trained on this dataset (ShareGPT4V-7B)
- Extends to video understanding with ShareGPT4Video

Sources: [projects/ShareGPT4Video/README.md:1-24](https://github.com/InternLM/InternLM-XComposer)

### OmniLive

OmniLive is a comprehensive multimodal system for long-term streaming video and audio interactions:
- Specializes in audio understanding (including ASR)
- Provides advanced image and video understanding capabilities
- Features memory mechanisms for tracking long-term context
- Enables real-time processing of streaming content

Sources: [README.md:35-37](https://github.com/InternLM/InternLM-XComposer)

### DualFocus

DualFocus is a framework for integrating macro and micro perspectives in multi-modal large language models:
- Enhances vision-language task performance
- Integrates different levels of visual focus
- Improves the model's ability to analyze both the overall scene and specific details

Sources: [README.md:60](https://github.com/InternLM/InternLM-XComposer)

## Installation and Requirements

### System Requirements

- Python 3.8 and above
- PyTorch 1.12 and above (2.0+ recommended)
- CUDA 11.4 and above (for GPU users)
- flash-attention2 (required for high-resolution image processing)

### Installation Steps

```bash
# Create a conda environment
conda create -n intern_clean python=3.9 -y
conda activate intern_clean

# Install PyTorch
pip install torch==2.0.1+cu117 torchvision==0.15.2+cu117 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu117

# Install required packages
pip install transformers==4.33.2 timm==0.4.12 sentencepiece==0.1.99 gradio==4.13.0 markdown2==2.4.10 xlsxwriter==3.1.2 einops

# Optional: Install flash-attention2 for memory efficiency
# See: https://github.com/Dao-AILab/flash-attention
```

For finetuning, additional packages are required:
```bash
# Install deepspeed and peft
pip install deepspeed==0.12.3
pip install peft==0.8.2
```

Sources: [docs/install.md:1-47](https://github.com/InternLM/InternLM-XComposer)

## Usage Examples

The following examples demonstrate basic usage patterns for different capabilities:

### Video Understanding

```python
import torch
from transformers import AutoModel, AutoTokenizer

model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-7b', 
                                  torch_dtype=torch.bfloat16, 
                                  trust_remote_code=True).cuda().eval().half()
tokenizer = AutoTokenizer.from_pretrained('internlm/internlm-xcomposer2d5-7b', 
                                         trust_remote_code=True)
model.tokenizer = tokenizer

query = 'Here are some frames of a video. Describe this video in detail'
image = ['./examples/liuxiang.mp4']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, history = model.chat(tokenizer, query, image, do_sample=False, 
                                   num_beams=3, use_meta=True)
```

### Multi-Image Dialog

```python
query = 'Image1 <ImageHere>; Image2 <ImageHere>; Image3 <ImageHere>; I want to buy a car...'
images = ['./examples/cars1.jpg', './examples/cars2.jpg', './examples/cars3.jpg']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, history = model.chat(tokenizer, query, images, do_sample=False, 
                                  num_beams=3, use_meta=True)
```

### Webpage Generation

```python
query = 'A website for Research institutions. The name is Shanghai AI lab...'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.write_webpage(query, seed=202, 
                                  task='Instruction-aware Webpage Generation', 
                                  repetition_penalty=3.0)
```

Sources: [README.md:189-365](https://github.com/InternLM/InternLM-XComposer)

## Deployment Options

The system offers multiple deployment strategies to accommodate different hardware configurations and efficiency requirements:

### Multi-GPU Inference

For systems with multiple GPUs but insufficient memory per GPU:

```bash
# First install accelerate
pip install accelerate

# Run chat with 2 GPUs
python example_code/example_chat.py --num_gpus 2
```

### Inference with LMDeploy

For optimized inference using LMDeploy:

```python
# Standard pipeline
from lmdeploy import pipeline
from lmdeploy.vl import load_image
pipe = pipeline('internlm/internlm-xcomposer2d5-7b')
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
```

### 4-Bit Quantization

For reduced memory requirements:

```python
# 4-bit quantized model
from lmdeploy import TurbomindEngineConfig, pipeline
from lmdeploy.vl import load_image
engine_config = TurbomindEngineConfig(model_format='awq')
pipe = pipeline('internlm/internlm-xcomposer2d5-7b-4bit', backend_config=engine_config)
```

Memory comparison:
- Full precision: 31.81GB
- 4-bit quantization: 23.21GB

Sources: [README.md:439-479](https://github.com/InternLM/InternLM-XComposer)

## Finetuning

The system supports two approaches to finetuning:

```mermaid
flowchart TD
    Data["Training Data JSON + Images"] --> DataLoader["data_mix.py Mix_dataset"]
    
    subgraph "Finetuning Options"
        FT1["Full Parameter Finetuning<br>finetune.sh"]
        FT2["LoRA Finetuning<br>finetune_lora.sh"]
    end
    
    DataLoader --> FT1 & FT2
    
    PretrainedModel["Pretrained Model<br>internlm-xcomposer2d5-7b"] --> FT1 & FT2
    
    FT1 --> FullModel["Finetuned Full Model"]
    
    FT2 --> LoRAAdapter["LoRA Adapter"]
    LoRAAdapter --> MergeScript["merge_peft_adapter.py"]
    PretrainedModel --> MergeScript
    MergeScript --> MergedModel["Merged Model"]
```

Full parameter finetuning updates all model weights, while LoRA (Low-Rank Adaptation) is more parameter-efficient, adding trainable rank decomposition matrices to the model.

The finetuning process uses DeepSpeed with Zero Stage 2 optimization, as configured in [finetune/ds_config_zero2.json:14-26]().

Sources: [README.md:482-483](https://github.com/InternLM/InternLM-XComposer), [finetune/ds_config_zero2.json:1-34]()

## Evaluation

InternLM-XComposer-2.5's performance has been evaluated on 28 multimodal benchmarks, covering:

### Image Benchmarks
- Multi-image dialog: MMDU, MMStar, RealWorldQA
- Webpage generation: Design2Code
- Document understanding: DocVQA, Infographics VQA, TextVQA, ChartQA, OCRBench, DeepForm, WTQ, VisualMRC, TabFact
- Specialized tasks: MathVista, MMMU, AI2D

### General Visual Understanding
- MME, MMBench, MMBench-CN, SEED-Bench, HallusionBench, MM-Vet

### Video Benchmarks
- MVBench, MLVU, Video-MME, MMBench-Video, TempCompass

The model outperforms existing open-source state-of-the-art models on 16 benchmarks and competes closely with proprietary models like GPT-4V and Gemini Pro.

Sources: [README.md:143-173](https://github.com/InternLM/InternLM-XComposer)

## Reward Model

The repository also includes InternLM-XComposer-2.5-Reward, a multimodal reward model for reinforcement learning from human feedback (RLHF). This model can:

- Provide reward scores for multimodal conversations
- Compare the quality of different model responses
- Rank multiple responses to the same prompt

Example usage:

```python
from transformers import AutoModel, AutoTokenizer

model = AutoModel.from_pretrained("internlm/internlm-xcomposer2d5-7b-reward", 
                                  device_map="cuda", torch_dtype=torch.float16,
                                  trust_remote_code=True)
tokenizer = AutoTokenizer.from_pretrained("internlm/internlm-xcomposer2d5-7b-reward", 
                                         trust_remote_code=True)
model.tokenizer = tokenizer

# Get reward score for a conversation
score = model.get_score(chat_data, image_paths, hd_num=9)
```

Sources: [InternLM-XComposer-2.5-Reward/README.md:40-98]()

## Conclusion

InternLM-XComposer-2.5 represents a significant advancement in multimodal capabilities, combining strong vision understanding with language generation. Its versatile architecture supports a wide range of applications from conversational AI to content creation, with specialized variants for specific use cases. The modular design, efficient deployment options, and comprehensive feature set make it suitable for both research and practical applications.

Sources: [README.md:63-82](https://github.com/InternLM/InternLM-XComposer)

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-Reward/README.md](InternLM-XComposer-2.5-Reward/README.md)
- [InternLM-XComposer-2.5-Reward/README_CN.md](InternLM-XComposer-2.5-Reward/README_CN.md)
- [InternLM-XComposer-2.5-Reward/assets/logo_cn.png](InternLM-XComposer-2.5-Reward/assets/logo_cn.png)
- [InternLM-XComposer-2.5-Reward/assets/logo_en.png](InternLM-XComposer-2.5-Reward/assets/logo_en.png)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page describes the core architecture of the InternLM-XComposer-2.5 model, detailing its key components, how they interact, and the overall design that powers its multimodal capabilities. For information about the different variants of this model family, see [Model Variants](#2.1). For usage and deployment instructions, see [Usage and Deployment](#4).

## Overview

InternLM-XComposer-2.5 (IXC-2.5) is a multimodal large language model that integrates visual understanding with language generation capabilities. The architecture combines a Vision Transformer (ViT) encoder for image processing with a 7B-parameter Large Language Model (LLM) backend, allowing it to understand and generate content that spans text, images, videos, and audio.

Key architectural features include:
- A 560×560 resolution ViT vision encoder
- A 7B parameter LLM with RoPE extrapolation supporting 96K token context length
- Training on 24K interleaved image-text contexts
- Architecture optimized for both understanding and generation tasks

Sources: [README.md:63-76]()

## Core Architecture

### Components Diagram

```mermaid
graph TD
    subgraph "InternLM-XComposer-2.5 Core Architecture"
        VE["Vision Encoder (ViT)<br>560×560 resolution"] --> P["Projection Layer"]
        P --> LLM["LLM Backend<br>7B Parameters<br>96K Context via RoPE"]
        Text["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> LLM
        LLM --> Output["Generated Output"]
    end
```

Sources: [README.md:63-76]()

### Vision Encoder

The vision encoder is based on a Vision Transformer (ViT) architecture that processes images at 560×560 resolution. This component is responsible for extracting visual features from images or video frames.

Key features:
- Native 560×560 resolution processing
- Dynamic resolution handling for ultra-high resolution images (up to 4K)
- Support for any aspect ratio via an enhanced resolution solution
- Ability to process multiple images in a single query

The vision encoder is designed to extract meaningful visual features that can be projected into the same space as the text embeddings processed by the LLM.

Sources: [README.md:66]()

### LLM Backend

The LLM backend is a 7B parameter large language model that serves as the reasoning and generation engine. It processes both text inputs and projected visual features.

Key features:
- 7B parameter architecture for efficient yet powerful processing
- RoPE (Rotary Position Embedding) extrapolation supporting 96K token context length
- Training on 24K interleaved image-text contexts
- Long-context capabilities for handling extensive input and generating detailed output

The LLM backend represents the core reasoning component of the system, integrating information from different modalities and generating appropriate responses.

Sources: [README.md:64]()

### Integration Mechanism

The integration between the vision encoder and LLM backend is achieved through a projection layer. This critical component maps extracted visual features into the same embedding space as the text representations used by the LLM.

This projection approach enables:
- Seamless processing of multimodal inputs
- Unified representations for reasoning across modalities
- Effective transfer of visual information to the language model
- Flexible handling of variable amounts of visual content

The integration mechanism allows the LLM to reason about visual content as if it were text, creating a truly multimodal system.

## Input Processing Flow

### Flow Diagram

```mermaid
graph LR
    subgraph "InternLM-XComposer-2.5 Input Processing"
        Input["User Input"] --> Type{"Input Type"}
        Type -->|"Text"| Text["Text Processing"]
        Type -->|"Image"| Image["Image Processing"]
        Type -->|"Video"| Video["Video Processing"]
        Type -->|"Audio"| Audio["Audio Processing"]
        
        Text --> Tokenizer["Tokenizer"]
        Image --> ImageEncoder["Vision Encoder (ViT)"]
        Video --> FrameExtraction["Frame Extraction"] --> ImageEncoder
        Audio --> AudioEncoder["Audio Encoder"]
        
        Tokenizer --> LLM["LLM Backend"]
        ImageEncoder --> Projection["Projection Layer"] --> LLM
        AudioEncoder --> Projection
        
        LLM --> Output["Generated Output"]
    end
```

Sources: [README.md:193-268](), [README.md:266-285]()

### Text Processing

Text inputs undergo the following processing steps:
1. Tokenization using a specialized tokenizer
2. Embedding by the LLM backend
3. Context preservation for multi-turn dialogues

The model maintains conversation history to support contextual understanding across multiple interactions. The tokenizer is specifically designed to handle the model's vocabulary effectively.

Sources: [README.md:200-208]()

### Image Processing

Images are processed through a pipeline that includes:
1. Input to the 560×560 ViT vision encoder
2. Feature extraction at native resolution
3. For high-resolution images, dynamic segmentation and processing
4. Aggregation of features
5. Projection to the LLM's embedding space

The model supports processing multiple images in a single query, enabling complex multi-image dialogues and comparisons.

Sources: [README.md:266-285]()

### Video Processing

Videos are treated as sequences of frames, with the following processing:
1. Frame extraction from the video input
2. Processing of individual frames by the vision encoder
3. Sequential composition of encoded frames
4. Projection of the composite representation to the LLM embedding space

This approach to video understanding enables the model to grasp temporal relationships while maintaining detailed visual information for each frame.

Sources: [README.md:193-214]()

### Audio Processing

Audio inputs are processed through a specialized audio encoder before being projected to the LLM's embedding space. This enables multimodal interactions including audio content, though with less detail in the documentation compared to other modalities.

## Output Generation

### Generation Flow

```mermaid
graph LR
    subgraph "InternLM-XComposer-2.5 Output Generation"
        LLM["LLM Backend"] --> OutputType{"Task Type"}
        OutputType -->|"Conversation"| TextResponse["Text Response"]
        OutputType -->|"Webpage"| HTMLGeneration["HTML/CSS/JS Code"]
        OutputType -->|"Article"| ArticleGeneration["Long-form Text"]
        
        TextResponse --> UI["User Interface"]
        HTMLGeneration --> Renderer["Webpage Renderer"]
        ArticleGeneration --> Formatter["Article Formatter"]
    end
```

Sources: [README.md:193-214](), [README.md:308-416]()

### Text Responses

For conversation tasks, the model generates coherent text responses based on input queries and visual content. Implementation details include:

- The `model.chat()` method handles interactive dialogues
- Conversation history is maintained through the `history` parameter
- Generation parameters include beam search via `num_beams` for higher quality responses
- The system supports multi-turn, multi-image conversations

Example implementation:
```python
response, history = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [README.md:193-214](), [README.md:233-256]()

### Webpage Generation

The model can generate HTML, CSS, and JavaScript code to create webpages from various inputs. The system supports three primary webpage generation methods:

1. **Instruction to Webpage**: Converts textual descriptions to complete webpage code
   ```python
   response = model.write_webpage(query, seed=202, task='Instruction-aware Webpage Generation')
   ```

2. **Resume to Webpage**: Transforms resumes into personal webpages
   ```python
   response = model.resume_2_webpage(query, seed=202, repetition_penalty=3.0)
   ```

3. **Screenshot to Webpage**: Recreates webpages based on screenshots
   ```python
   response = model.screen_2_webpage(query, image, seed=202, repetition_penalty=3.0)
   ```

Sources: [README.md:308-327](), [README.md:333-351](), [README.md:357-380]()

### Article Composition

For article creation, the model generates coherent, structured long-form text. The implementation leverages Chain-of-Thought (CoT) and Direct Preference Optimization (DPO) techniques to enhance quality.

The primary method is:
```python
response = model.write_artical(query, seed=8192)
```

The model can generate articles from prompts in different languages and supports various writing styles and formats.

Sources: [README.md:386-416]()

## Deployment Architecture

### Deployment Options

```mermaid
graph TD
    subgraph "InternLM-XComposer-2.5 Deployment Options"
        Model["InternLM-XComposer-2.5"] --> SI["Standard Inference<br>Full Precision<br>31.81GB Memory"]
        Model --> MGPU["Multi-GPU Inference<br>Using accelerate<br>Split across GPUs"]
        Model --> Q["4-bit Quantization<br>Using LMDeploy<br>23.21GB Memory"]
        Model --> G["Gradio Demo Interface<br>Web-based Interaction"]
    end
```

Sources: [README.md:439-479]()

### Standard Inference

Standard inference uses the full precision model, providing the highest quality results but requiring more memory (approximately 31.81GB).

Implementation:
```python
model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-7b', 
                                 torch_dtype=torch.bfloat16, 
                                 trust_remote_code=True).cuda().eval()
```

### Multi-GPU Inference

For systems with insufficient single-GPU memory, the model can be distributed across multiple GPUs using the `accelerate` library:

```bash
python example_code/example_chat.py --num_gpus 2
```

This configuration allows deployment on systems with multiple GPUs of lower capacity (e.g., two 4090 GPUs).

Sources: [README.md:439-446]()

### 4-bit Quantization

The model supports 4-bit quantization through LMDeploy, reducing memory requirements from 31.81GB to 23.21GB while maintaining reasonable performance:

```python
from lmdeploy import TurbomindEngineConfig, pipeline
engine_config = TurbomindEngineConfig(model_format='awq')
pipe = pipeline('internlm/internlm-xcomposer2d5-7b-4bit', backend_config=engine_config)
```

This makes deployment possible on systems with limited GPU memory.

Sources: [README.md:447-479]()

### Gradio Demo Interface

A Gradio-based demo interface enables web-based interaction with the model, making it accessible for experimentation without complex setup.

## System Requirements

The model has the following system requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 3.8 or higher |
| PyTorch   | 1.12 or higher (2.0+ recommended) |
| CUDA      | 11.4 or higher (for GPU users) |
| Memory    | 31.81GB (full precision) or 23.21GB (4-bit) |
| Libraries | flash-attention2 (required for high-resolution processing) |

Additional dependencies for specific use cases:
- `accelerate`: for multi-GPU inference
- `lmdeploy`: for 4-bit quantization
- `deepspeed` and `peft`: for fine-tuning

Sources: [README.md:175-184](), [docs/install.md:1-47]()

This architecture enables InternLM-XComposer-2.5 to perform a wide range of multimodal tasks, from simple visual question answering to complex video understanding, webpage generation, and article composition, while offering flexible deployment options to accommodate different hardware configurations.

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-Reward/README.md](InternLM-XComposer-2.5-Reward/README.md)
- [InternLM-XComposer-2.5-Reward/README_CN.md](InternLM-XComposer-2.5-Reward/README_CN.md)
- [InternLM-XComposer-2.5-Reward/assets/logo_cn.png](InternLM-XComposer-2.5-Reward/assets/logo_cn.png)
- [InternLM-XComposer-2.5-Reward/assets/logo_en.png](InternLM-XComposer-2.5-Reward/assets/logo_en.png)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/logo_cn.png](assets/logo_cn.png)
- [assets/logo_en.png](assets/logo_en.png)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page provides a detailed overview of the different model variants in the InternLM-XComposer family. It covers the evolution of the model series, specialized versions for different tasks, model sizes, and optimization variants. For information about the core architecture of the models, please refer to [Model Architecture](#2).

## Model Family Overview

The InternLM-XComposer model family has evolved through multiple generations, with each new version introducing significant improvements and specialized variants for different use cases. The family includes three major versions (1.0, 2, and 2.5), along with task-specific variants, different model sizes, and optimized versions.

```mermaid
graph TD
    subgraph "InternLM-XComposer Model Family"
        X1["InternLM-XComposer 1.0"] --> X2["InternLM-XComposer 2"]
        X2 --> X25["InternLM-XComposer 2.5"]
        
        X1 --> X1VL["XComposer-VL"]
        X1 --> X14bit["XComposer-4bit"]
        
        X2 --> X2VL["XComposer2-VL"]
        X2 --> X24KHD["XComposer2-4KHD"]
        X2 --> X24bit["XComposer2-4bit"]
        X2VL --> X2VL4bit["XComposer2-VL-4bit"]
        X2VL --> X2VL18["XComposer2-VL-1.8B"]
        
        X25 --> X25OL["XComposer2.5-OmniLive"]
        X25 --> X25RW["XComposer2.5-Reward"]
        X25 --> X254bit["XComposer2.5-4bit"]
    end

    classDef current fill:#f9f,stroke:#333,stroke-width:1px
    class X25,X25OL,X25RW,X254bit current
```

Sources: [README.md:126-139]()

## Version Evolution

The InternLM-XComposer model has evolved through three major versions, each introducing significant improvements and new capabilities.

### InternLM-XComposer 1.0

The original InternLM-XComposer was designed for advanced text-image comprehension and composition. It introduced the foundation for multimodal understanding with a 7B parameter base model.

### InternLM-XComposer 2

The second generation improved upon the original model by mastering free-form text-image composition and comprehension. It featured better handling of various image inputs and enhanced text generation capabilities.

### InternLM-XComposer 2.5

The latest generation brings substantial improvements in handling long-context input and output. Key enhancements include:

- Training with 24K interleaved image-text contexts
- Seamless extension to 96K long contexts via RoPE extrapolation
- Enhanced vision encoder with native 560 × 560 resolution
- Support for high-resolution images with any aspect ratio
- Fine-grained video understanding by treating videos as composite pictures
- Multi-turn multi-image dialogue capabilities
- Webpage crafting and high-quality text-image article composition

Sources: [README.md:46-50](), [README.md:63-76]()

## Specialized Variants

```mermaid
graph LR
    subgraph "Task-Specific Variants"
        Base["Base Models"]
        VL["Vision-Language (VL)"]
        HD["High-Definition (4KHD)"]
        OL["OmniLive"]
        RW["Reward"]
        
        Base --> |"Enhanced benchmark\nperformance"| VL
        Base --> |"High-resolution\nimage processing"| HD
        Base --> |"Streaming media\nunderstanding"| OL
        Base --> |"Response quality\nevaluation"| RW
    end
```

### 1. Base Models

The standard models (without specialized suffixes) are optimized for general-purpose text-image composition and comprehension tasks. They excel at generating text based on image inputs and vice versa.

Key capabilities:
- Multi-modal understanding
- Text-image composition
- Conversational interactions
- Article writing

Sources: [README.md:63-76]()

### 2. Vision-Language (VL) Variants

The VL (Vision-Language) variants are specifically optimized for vision-language tasks and benchmarks. They prioritize accuracy in visual understanding and question answering over generation capabilities.

Key capabilities:
- Enhanced performance on visual benchmarks
- Vision-language question answering
- Superior image understanding

Sources: [README.md:126-139]()

### 3. High-Definition (4KHD) Variants

The 4KHD variants are specialized for understanding ultra-high-resolution images up to 4K. They implement a dynamic resolution solution allowing them to process images from standard resolution up to 4K HD.

Key capabilities:
- Processing images from 336 pixels to 4K resolution
- Dynamic resolution handling for various image sizes
- Detailed analysis of high-resolution content

Sources: [README.md:48](), [README.md:130-131]()

### 4. OmniLive Variants

The OmniLive variant is designed for comprehensive multimodal understanding of streaming video and audio content. It adds specialized capabilities for handling real-time media streams.

Key capabilities:
- Audio understanding and ASR (Automatic Speech Recognition)
- Video understanding with memory mechanism
- Real-time processing of streaming content
- Long-term context retention for continuous media

Sources: [README.md:35-37]()

### 5. Reward Variants

The Reward variant is a multimodal reward model for evaluating response quality. It can be used to assess and rank the quality of responses generated by other models in the family.

Key capabilities:
- Response quality evaluation
- Comparative assessment of generated content
- Ranking multiple responses

Sources: [README.md:31-33]()

## Model Sizes and Parameter Counts

The InternLM-XComposer family includes models with different parameter counts:

| Variant | Parameter Count | Description |
|---------|----------------|-------------|
| Standard size | 7B | The primary size used for most variants |
| Compact | 1.8B | A smaller model with reduced parameters (XComposer2-VL-1.8B) |

Most models in the family use a 7B parameter base LLM, which offers a good balance between capability and resource requirements. The 1.8B variant provides a more efficient alternative with reduced capabilities but lower resource demands.

Sources: [README.md:126-139]()

## Optimization Variants

```mermaid
flowchart LR
    subgraph "Optimization Comparison"
        FullP["Full Precision\nModels"]
        Quant["4-bit Quantized\nModels"]
        
        FullP --> |"Quantization"| Quant
        
        FullP -.- VRAM1["31.81GB VRAM"]
        Quant -.- VRAM2["23.21GB VRAM"]
    end
```

### 4-bit Quantized Models

For each major variant, there is a corresponding 4-bit quantized version (e.g., XComposer-4bit, XComposer2-4bit, XComposer2.5-4bit). These models use lower precision to reduce memory requirements while maintaining reasonable performance.

Benefits of 4-bit models:
- Reduced memory footprint (23.21GB vs 31.81GB)
- Faster inference on compatible hardware
- Support for deployment on consumer-grade GPUs

Sources: [README.md:452-479]()

## Model Availability and Repositories

The following table lists the model variants and their availability on Hugging Face and ModelScope:

| Model | Primary Usage | Hugging Face | ModelScope | Release Date |
|-------|--------------|--------------|------------|--------------|
| InternLM-XComposer-2.5 | Video Understanding, Multi-image Multi-tune Dialog, 4K Resolution Understanding, Web Craft, Article creation | internlm-xcomposer2d5-7b | internlm-xcomposer2d5-7b | 2024-07-03 |
| InternLM-XComposer2.5-4bit | Same as above with reduced memory | internlm-xcomposer2d5-7b-4bit | internlm-xcomposer2d5-7b-4bit | 2024-07-15 |
| InternLM-XComposer2.5-OmniLive | Streaming Video and Audio Interactions | internlm-xcomposer2d5-ol-7b | internlm-xcomposer2d5-ol-7b | 2024-12-12 |
| InternLM-XComposer2.5-Reward | Multi-Modal Reward Model | internlm-xcomposer2d5-7b-reward | internlm-xcomposer2d5-7b-reward | 2024-12-12 |
| InternLM-XComposer2-4KHD | 4K Resolution Understanding | internlm-xcomposer2-4khd-7b | internlm-xcomposer2-4khd-7b | 2024-04-09 |
| InternLM-XComposer2-VL-1.8B | Benchmark, VL-Chat | internlm-xcomposer2-vl-1_8b | internlm-xcomposer2-vl-1_8b | 2024-04-09 |
| InternLM-XComposer2 | Text-Image Composition | internlm-xcomposer2-7b | internlm-xcomposer2-7b | 2024-01-26 |
| InternLM-XComposer2-VL | Benchmark, VL-Chat | internlm-xcomposer2-vl-7b | internlm-xcomposer2-vl-7b | 2024-01-26 |
| InternLM-XComposer2-4bit | Text-Image Composition | internlm-xcomposer2-7b-4bit | internlm-xcomposer2-7b-4bit | 2024-02-06 |
| InternLM-XComposer2-VL-4bit | Benchmark, VL-Chat | internlm-xcomposer2-vl-7b-4bit | internlm-xcomposer2-vl-7b-4bit | 2024-02-06 |
| InternLM-XComposer | Text-Image Composition, VL-Chat | internlm-xcomposer-7b | internlm-xcomposer-7b | 2023-09-26 |
| InternLM-XComposer-4bit | Text-Image Composition, VL-Chat | internlm-xcomposer-7b-4bit | internlm-xcomposer-7b-4bit | 2023-09-26 |
| InternLM-XComposer-VL | Benchmark | internlm-xcomposer-vl-7b | internlm-xcomposer-vl-7b | 2023-09-26 |

Sources: [README.md:126-139]()

## Variant Selection Guide

```mermaid
graph TD
    Start["Model Selection Decision"] --> Q1{"What is your primary task?"}
    
    Q1 -->|"Text-Image Composition\nor Article Creation"| R1["Use base model:\nXComposer-2.5"]
    Q1 -->|"Benchmark Performance\nor Visual QA"| R2["Use VL variant:\nXComposer2.5-VL or\nXComposer2-VL"]
    Q1 -->|"High-Resolution\nImage Analysis"| R3["Use HD variant:\nXComposer2-4KHD"]
    Q1 -->|"Streaming Audio/Video"| R4["Use OmniLive variant:\nXComposer2.5-OmniLive"]
    Q1 -->|"Response Quality\nEvaluation"| R5["Use Reward variant:\nXComposer2.5-Reward"]
    
    R1 --> Q2{"Hardware constraints?"}
    R2 --> Q2
    R3 --> Q2
    R4 --> Q2
    R5 --> Q2
    
    Q2 -->|"Limited GPU Memory"| R6["Use 4-bit variant or\nXComposer2-VL-1.8B"]
    Q2 -->|"Sufficient Resources"| R7["Use full precision\n7B model"]
```

When selecting a model variant, consider the following factors:

1. **Task Requirements**:
   - For general text-image composition, article writing, or webpage crafting, use the base InternLM-XComposer-2.5 model
   - For benchmark evaluation or visual question answering, use a VL variant
   - For high-resolution image analysis, use the 4KHD variant
   - For streaming media understanding, use the OmniLive variant
   - For evaluating response quality, use the Reward variant

2. **Hardware Constraints**:
   - If memory is limited, consider:
     - 4-bit quantized variants (23.21GB VRAM vs 31.81GB for full precision)
     - The smaller 1.8B model (XComposer2-VL-1.8B)
     - Multi-GPU inference with the `accelerate` library

3. **Performance Needs**:
   - For state-of-the-art performance, use the latest 2.5 variants
   - For balanced performance and efficiency, consider the 2.0 variants
   - For specific visual tasks, the specialized variants often outperform the base models

Sources: [README.md:63-76](), [README.md:439-447](), [README.md:452-479]()

## Installation Requirements

All model variants share common environment requirements:

- Python 3.8 and above
- PyTorch 1.12 and above (2.0+ recommended)
- CUDA 11.4 and above recommended for GPU users
- Flash-attention2 for high-resolution models

The 4-bit variants additionally require:
- LMDeploy for quantization and inference

Sources: [docs/install.md:1-47]()

## Performance Comparison

InternLM-XComposer-2.5 has been evaluated on 28 multimodal benchmarks and outperforms existing open-source state-of-the-art models on 16 benchmarks. It also surpasses or competes closely with GPT-4V and Gemini Pro on 16 key tasks.

For detailed performance comparisons between variants, refer to the [Evaluation](#5) page.

Sources: [README.md:142-173]()

---

# Page: Projects

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-OmniLive/README.md](InternLM-XComposer-2.5-OmniLive/README.md)
- [InternLM-XComposer-2.5-OmniLive/README_CN.md](InternLM-XComposer-2.5-OmniLive/README_CN.md)
- [InternLM-XComposer-2.5-OmniLive/__init__.py](InternLM-XComposer-2.5-OmniLive/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/SimHei.ttf](InternLM-XComposer-2.5-OmniLive/benchmarks/SimHei.ttf)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/__init__.py](InternLM-XComposer-2.5-OmniLive/benchmarks/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/__init__.py](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/1_plotQA.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/1_plotQA.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/2_needle.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/2_needle.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/3_ego.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/3_ego.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/4_count.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/4_count.json)
- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/DualFocus/README.md](projects/DualFocus/README.md)
- [projects/DualFocus/dualfocus/constants.py](projects/DualFocus/dualfocus/constants.py)
- [projects/DualFocus/dualfocus/conversation.py](projects/DualFocus/dualfocus/conversation.py)
- [projects/DualFocus/dualfocus/eval/eval_textvqa.py](projects/DualFocus/dualfocus/eval/eval_textvqa.py)
- [projects/DualFocus/dualfocus/eval/m4c_evaluator.py](projects/DualFocus/dualfocus/eval/m4c_evaluator.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_gqa.py](projects/DualFocus/dualfocus/eval/model_vqa_gqa.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py](projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_seed.py](projects/DualFocus/dualfocus/eval/model_vqa_seed.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py](projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py)
- [projects/ShareGPT4V/README.md](projects/ShareGPT4V/README.md)
- [projects/ShareGPT4V/docs/ModelZoo.md](projects/ShareGPT4V/docs/ModelZoo.md)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



## Purpose and Scope

This page provides an overview of the major projects within the InternLM-XComposer-2.5 repository. These projects extend and enhance the core vision-language capabilities of the base model in specific domains or for targeted use cases. Each project leverages the foundational architecture of InternLM-XComposer while focusing on particular multimodal challenges or applications.

For information about the core model architecture, see [Model Architecture](#2).

## Project Overview

```mermaid
graph TD
    subgraph "InternLM-XComposer-2.5 Projects"
        ShareGPT4V["ShareGPT4V - Multimodal Enhancement<br>with Better Captions"]
        ShareGPT4Video["ShareGPT4Video - Video Understanding<br>with Better Captions"]
        DualFocus["DualFocus - Macro-Micro<br>Perspective Integration"]
        OmniLive["InternLM-XComposer-2.5-OmniLive<br>Streaming Multimodal System"]
        Reward["InternLM-XComposer-2.5-Reward<br>Multimodal Reward Model"]
    end
    
    ShareGPT4V --> ShareGPT4Video["extends to video domain"]
    ShareGPT4V --> |"enhances"| VisionCapability["Image Understanding"]
    ShareGPT4Video --> |"enhances"| VideoCapability["Video Understanding"]
    DualFocus --> |"improves"| DetailedUnderstanding["Detailed Object Understanding"]
    OmniLive --> |"enables"| StreamingCapability["Streaming Video/Audio Processing"]
    Reward --> |"improves"| ModelQuality["Model Quality through Feedback"]
```

Sources: [README.md:31-60](), [projects/ShareGPT4V/README.md:1-27](), [projects/ShareGPT4Video/README.md:1-26](), [projects/DualFocus/README.md:1-20](), [InternLM-XComposer-2.5-OmniLive/README.md:1-40]()

## Project Architecture and Relationships

```mermaid
graph TD
    subgraph "Core Repository"
        CoreModel["InternLM-XComposer-2.5<br>Base Model"]
    end

    subgraph "Project Modules"
        P1["ShareGPT4V"]
        P2["ShareGPT4Video"]
        P3["DualFocus"]
        P4["OmniLive"]
        P5["Reward"]
    end

    subgraph "Components"
        C1["ShareCaptioner<br>Image Captioning"]
        C2["ShareCaptioner-Video<br>Video Captioning"]
        C3["Dual Perspective<br>Processing"]
        C4["Streaming Processing"]
        C5["Reward Modeling"]
    end

    CoreModel --> P1
    CoreModel --> P2
    CoreModel --> P3
    CoreModel --> P4
    CoreModel --> P5

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
    P5 --> C5

    P1 --> |"enhanced by"| P3
    P1 --> |"extended to"| P2
    P4 --> |"uses"| P2
    P5 --> |"improves"| P1
    P5 --> |"improves"| P2
    P5 --> |"improves"| P4
```

Sources: [README.md:40-60](), [README.md:125-140]()

## ShareGPT4V

ShareGPT4V is a project focused on improving large multi-modal models through better image captions. It provides both a high-quality image captioning dataset and pretrained models for vision-language tasks.

### Key Features

- Large-scale highly descriptive image-text dataset
- 100K GPT4-Vision-generated captions and 1.2M high-quality captions
- General image captioner (ShareCaptioner) approaching GPT4-Vision's captioning capability
- Superior large multi-modal models (ShareGPT4V-7B and ShareGPT4V-13B)

### Architecture and Implementation

```mermaid
graph TD
    subgraph "ShareGPT4V System"
        Dataset["ShareGPT4V Dataset"]
        Captioner["ShareCaptioner"]
        Model["ShareGPT4V Model"]
    end

    subgraph "Dataset Components"
        GPT4V["100K GPT4V Captions"]
        HighQuality["1.2M High-Quality Captions"]
    end

    subgraph "Model Implementation"
        VisionEncoder["CLIP-L-336px-ft-l12"]
        Projection["MLP-2x Projector"]
        LLM["Vicuna LLM"]
        PretrainStage["Feature Alignment Stage"]
        TuningStage["Visual Instruction Tuning Stage"]
    end

    Dataset --> GPT4V
    Dataset --> HighQuality
    Dataset --> PretrainStage
    Captioner --> HighQuality

    Model --> VisionEncoder
    Model --> Projection
    Model --> LLM
    
    PretrainStage --> TuningStage
    
    VisionEncoder --> |"processes"| ImageInput["Image Input"]
    ImageInput --> Projection
    Projection --> |"connects to"| LLM
```

Sources: [projects/ShareGPT4V/README.md:1-60](), [projects/ShareGPT4V/README.md:134-154]()

### Training Methodology

ShareGPT4V model training consists of two stages:

1. **Feature Alignment Stage**: Uses the ShareGPT4V-PT dataset with 1.2M ShareCaptioner-generated high-quality image-text pairs to finetune the vision encoder, projector, and the LLM to align textual and visual modalities.

2. **Visual Instruction Tuning Stage**: Finetunes the projector and LLM to teach the model to follow multimodal instructions.

Training hyperparameters:

| Stage | Global Batch Size | Learning Rate | Epochs | Max Length | Weight Decay |
|-------|------------------|---------------|--------|------------|--------------|
| Pretraining | 256 | 2e-5 | 1 | 2048 | 0 |
| Finetuning | 128 | 2e-5 | 1 | 2048 | 0 |

Sources: [projects/ShareGPT4V/README.md:134-154](), [projects/ShareGPT4V/docs/ModelZoo.md:1-30]()

## ShareGPT4Video

ShareGPT4Video is an extension of ShareGPT4V focused on video understanding and generation with better captions. It applies the insights and methodologies from ShareGPT4V to the video domain.

### Key Features

- Large-scale highly descriptive video-text dataset with 40K GPT4-Vision-generated video captions
- General video captioner (ShareCaptioner-Video) for various video durations, resolutions, and aspect ratios
- Superior large video-language model (ShareGPT4Video-8B)
- Improved Text-to-Video performance with high-quality captions

### Implementation Details

```mermaid
graph TD
    subgraph "ShareGPT4Video System"
        Dataset["ShareGPT4Video Dataset"]
        Captioner["ShareCaptioner-Video"]
        Model["ShareGPT4Video-8B Model"]
    end

    subgraph "Dataset Components"
        GPT4VVideoCap["40K GPT4V Video Captions"]
        ImplicitSplit["400K Implicit Video Split Captions"]
    end

    subgraph "Inference Modes"
        QualityMode["Quality-Focused Mode"]
        EfficiencyMode["Efficiency-Focused Mode"]
    end

    Dataset --> GPT4VVideoCap
    Dataset --> ImplicitSplit

    Captioner --> QualityMode
    Captioner --> EfficiencyMode

    Model --> |"trained on"| Dataset
    Captioner --> |"generates"| HighQualityCaptions["High-Quality Video Captions"]
    HighQualityCaptions --> |"improves"| T2V["Text-to-Video Generation"]
```

Sources: [projects/ShareGPT4Video/README.md:1-43]()

## DualFocus

DualFocus is a framework for integrating macro and micro perspectives within multi-modal large language models to enhance vision-language task performance. It improves the model's ability to focus on both the overall image context and specific details.

### Architecture

```mermaid
graph TD
    subgraph "DualFocus Framework"
        MacroView["Macro Perspective"]
        MicroView["Micro Perspective"]
        Integration["Perspective Integration"]
    end

    subgraph "Implementation"
        ExpandBox["dualfocus.misc.expand_box()"]
        EnlargeBox["dualfocus.misc.enlarge_box()"]
        FindBoxes["dualfocus.misc.find_boxes()"]
        ModelEval["dualfocus.eval.model_vqa_*.py"]
    end

    subgraph "Base Models"
        LLaVA["LLaVA-1.5"]
        ShareGPT4V["ShareGPT4V"]
    end

    MacroView --> |"implemented via"| ExpandBox
    MicroView --> |"implemented via"| EnlargeBox
    Integration --> |"uses"| FindBoxes
    
    LLaVA --> |"enhanced with"| DualFocus["DualFocus Framework"]
    ShareGPT4V --> |"enhanced with"| DualFocus
    
    DualFocus --> |"evaluated via"| ModelEval
```

Sources: [projects/DualFocus/README.md:1-40](), [projects/DualFocus/dualfocus/misc.py]() (inferred), [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py:1-70](), [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py:1-70](), [projects/DualFocus/dualfocus/eval/model_vqa_seed.py:1-70](), [projects/DualFocus/dualfocus/eval/model_vqa_gqa.py:1-70]()

### Performance Improvements

DualFocus significantly improves performance across multiple benchmark datasets:

| Base Model | Enhanced Model | SEED Benchmark | MMBench | GQA | TextVQA |
|------------|----------------|----------------|---------|-----|---------|
| LLaVA-1.5-7B | DualFocus-LLaVA-1.5-7B | +2.7% | +2.5% | +2.2% | +3.9% |
| LLaVA-1.5-13B | DualFocus-LLaVA-1.5-13B | +2.8% | +3.7% | +5.2% | +4.4% |
| ShareGPT4V-13B | DualFocus-ShareGPT4V-13B | +2.1% | +3.5% | +4.6% | +4.5% |

Sources: [projects/DualFocus/README.md:27-40]()

## InternLM-XComposer-2.5-OmniLive

InternLM-XComposer-2.5-OmniLive (IXC2.5-OL) is a comprehensive multimodal system for long-term streaming video and audio interactions. It extends the capabilities of InternLM-XComposer-2.5 to handle real-time multimodal content streams.

### Architecture and Components

```mermaid
graph TD
    subgraph "OmniLive System"
        Audio["Audio Understanding"]
        Image["Image Understanding"]
        Video["Video Understanding with Memory"]
        Interactive["Interactive Demos"]
    end

    subgraph "Code Implementation"
        AudioModel["Audio Processing Module"]
        VideoModel["Video Processing with Memory"]
        StreamingProcessor["Streaming Content Processor"]
        DemoAPI["Frontend + FastAPI Backend"]
    end

    subgraph "Benchmarks"
        ASR["ASR: WenetSpeech, LibriSpeech"]
        VideoQA["Video QA: MLVU, Video-MME"]
        Streaming["StreamingBench"]
        VidBench["MVBench, MMBench-Video"]
    end

    Audio --> AudioModel
    Image --> ImageModel["Image Processing Module"]
    Video --> VideoModel
    Interactive --> DemoAPI

    AudioModel --> |"evaluated on"| ASR
    VideoModel --> |"evaluated on"| VideoQA
    VideoModel --> |"evaluated on"| VidBench
    StreamingProcessor --> |"evaluated on"| Streaming
    
    AudioModel --> StreamingProcessor
    ImageModel --> StreamingProcessor
    VideoModel --> StreamingProcessor
```

Sources: [InternLM-XComposer-2.5-OmniLive/README.md:1-60](), [InternLM-XComposer-2.5-OmniLive/README.md:130-160](), [InternLM-XComposer-2.5-OmniLive/README.md:160-190](), [InternLM-XComposer-2.5-OmniLive/README.md:190-220]()

### Implementation and Deployment

The OmniLive system can be deployed in two ways:

1. **SRS Server + Frontend based on JavaScript + Backend with FastAPI**: Supports real-time interruption
2. **Frontend based on Gradio + Backend with FastAPI**: Simpler setup without the need for an SRS Server

Code examples for various capabilities:

1. **Audio Understanding**:
```python
import os
os.environ['USE_HF'] = 'True'

import torch
from swift.llm import get_model_tokenizer, get_template, ModelType, get_default_template_type, inference
from swift.utils import seed_everything

# Initialize model
model_type = ModelType.qwen2_audio_7b_instruct
model_id_or_path = 'internlm/internlm-xcomposer2d5-ol-7b'
# Process audio input
query = '<audio>Detect the language and recognize the speech.'
response, _ = inference(model, template, query, audios='examples/audios/chinese.mp3')
```

2. **Video Understanding**:
```python
import torch
from transformers import AutoModel, AutoTokenizer

# Initialize model
model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-ol-7b', ...)
tokenizer = AutoTokenizer.from_pretrained('internlm/internlm-xcomposer2d5-ol-7b', ...)

# Process video input
query = 'Describe this video in detail'
image = ['./examples/liuxiang.mp4']
response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [InternLM-XComposer-2.5-OmniLive/README.md:54-120](), [InternLM-XComposer-2.5-OmniLive/README.md:130-375]()

### Benchmark Performance

OmniLive demonstrates superior performance across multiple benchmarks:

**MLVU (Video Understanding):**
| Model | Topic Reasoning | Anomaly Recognition | Needle QA | Ego Reasoning | Plot QA | Action Order | Action Count | Average |
|-------|----------------|-------------------|-----------|--------------|---------|--------------|--------------|---------|
| IXC2.5-OL | 84.1% | 68.5% | 76.6% | 60.8% | 75.1% | 57.1% | 41.3% | 66.2% |

**StreamingBench:**
| Model | Overall Performance |
|-------|---------------------|
| OmniLive | 73.79% |
| Human | 91.46% |
| Gemini 1.5 Pro | 75.69% |
| GPT-4o | 73.28% |

Sources: [InternLM-XComposer-2.5-OmniLive/README.md:166-217](), [InternLM-XComposer-2.5-OmniLive/README.md:267-315]()

## InternLM-XComposer-2.5-Reward

InternLM-XComposer2.5-Reward is a simple yet effective multi-modal reward model. It's designed to enhance the quality of the InternLM-XComposer-2.5 system by providing feedback signals for training.

```mermaid
graph TD
    subgraph "Reward Model System"
        Input["Multimodal Input<br>(Text + Vision)"]
        RewardModel["Reward Model"]
        QualityScoring["Quality Scoring"]
        Feedback["Training Feedback"]
    end

    subgraph "Integration"
        CoreModels["IXC Models"]
        TrainingPipeline["Model Training Pipeline"]
    end

    Input --> RewardModel
    RewardModel --> QualityScoring
    QualityScoring --> Feedback
    Feedback --> TrainingPipeline
    TrainingPipeline --> CoreModels
```

Sources: [README.md:31-33]()

## Installation and Usage

All projects share common installation requirements:

- Python 3.8+
- PyTorch 1.12+ (2.0+ recommended)
- CUDA 11.4+ (for GPU users)
- flash-attention2 (for high-resolution processing)

For detailed installation instructions, refer to the [installation instructions](docs/install.md).

Each project has specific dependencies and setup steps:

- **ShareGPT4V**:
  ```bash
  git clone https://github.com/InternLM/InternLM-XComposer --depth=1
  cd projects/ShareGPT4V
  conda create -n share4v python=3.10 -y
  conda activate share4v
  pip install -e .
  pip install -e ".[train]"
  pip install flash-attn --no-build-isolation
  ```

- **DualFocus**:
  ```bash
  git clone https://github.com/InternLM/InternLM-XComposer --depth=1
  cd projects/DualFocus
  conda create -n DualFocus python=3.9 -y
  conda activate DualFocus
  pip install -e .
  pip install -e ".[train]"
  pip install flash-attn --no-build-isolation
  ```

- **OmniLive**: Offers a Docker image to simplify setup:
  ```bash
  docker pull yhcao6/ixc2.5-ol:latest
  ```

Sources: [docs/install.md:1-47](), [projects/ShareGPT4V/README.md:109-121](), [projects/DualFocus/README.md:41-53](), [InternLM-XComposer-2.5-OmniLive/README.md:35-52]()

## Project Integration and Extensions

The projects in the InternLM-XComposer ecosystem are designed to complement each other and can be integrated for enhanced functionality:

- **ShareGPT4V** + **DualFocus**: Improves the detailed understanding of images with both global and local perspectives.
- **ShareGPT4V** → **ShareGPT4Video**: Extends high-quality captioning techniques from images to videos.
- **OmniLive** + **ShareGPT4Video**: Leverage video understanding capabilities for streaming content processing.
- **Reward Model** applied to any of the other systems: Enhances the quality of generated content through feedback.

For evaluation metrics and benchmarking across projects, refer to the detailed benchmark results in each project's documentation.

Sources: [README.md:125-145](), [README.md:141-157]()

---

# Page: ShareGPT4V

# ShareGPT4V

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/ShareGPT4V/README.md](projects/ShareGPT4V/README.md)
- [projects/ShareGPT4V/docs/Data.md](projects/ShareGPT4V/docs/Data.md)
- [projects/ShareGPT4V/docs/Evaluation.md](projects/ShareGPT4V/docs/Evaluation.md)
- [projects/ShareGPT4V/docs/ModelZoo.md](projects/ShareGPT4V/docs/ModelZoo.md)

</details>



## Purpose and Scope

ShareGPT4V is a specialized project within the InternLM-XComposer-2.5 ecosystem that focuses on improving large multi-modal models with better captions. This document provides a detailed explanation of the ShareGPT4V system, its components, datasets, models, training methodology, and evaluation metrics. For information about the broader InternLM-XComposer-2.5 system, see [Overview](#1). For OmniLive, which builds upon ShareGPT4V's technology for streaming content, see [OmniLive](#3.2).

Sources: [projects/ShareGPT4V/README.md:1-27]()

## System Architecture

ShareGPT4V addresses the challenge of improving multi-modal understanding by generating better image and video captions. The system consists of several interconnected components that work together to enhance large language models' ability to understand and describe visual content.

```mermaid
graph TD
    subgraph "ShareGPT4V System"
        A["ShareGPT4V"] --> B["Datasets"]
        A --> C["Models"]
        A --> D["Training Pipeline"]
        A --> E["Evaluation Framework"]
        
        B --> B1["ShareGPT4V-Dataset<br>100K GPT4V-generated captions"]
        B --> B2["ShareGPT4V-PT<br>1.2M high-quality captions"]
        B --> B3["SFT Dataset<br>mixed instruction data"]
        
        C --> C1["ShareGPT4V-7B"]
        C --> C2["ShareGPT4V-13B"]
        C --> C3["ShareCaptioner<br>image captioning tool"]
        
        D --> D1["Feature Alignment Stage"]
        D --> D2["Visual Instruction Tuning Stage"]
        
        E --> E1["12 Multi-modal Benchmarks"]
    end
```

Sources: [projects/ShareGPT4V/README.md:9-27](), [projects/ShareGPT4V/README.md:134-169]()

### Integration with InternLM-XComposer-2.5

ShareGPT4V serves as one of the core projects within the InternLM-XComposer-2.5 ecosystem, specifically focused on image and video understanding through high-quality captioning.

```mermaid
graph TD
    subgraph "InternLM-XComposer-2.5"
        A["Core Model"] --> A1["Vision Encoder"]
        A --> A2["LLM Backend"]
        
        B["Projects"] --> B1["ShareGPT4V"]
        B --> B2["OmniLive"]
        B --> B3["DualFocus"]
        
        B1 --> C1["ShareGPT4V Dataset"]
        B1 --> C2["ShareCaptioner"]
        B1 --> C3["ShareGPT4V Models"]
        
        B2 -->|"Builds on"| B1
        
        C1 --> D1["100K GPT4V Captions"]
        C1 --> D2["1.2M High-quality Captions"]
        
        C2 -->|"Generates"| D2
        C2 -->|"Supports"| B2
        
        C3 --> E1["ShareGPT4V-7B"]
        C3 --> E2["ShareGPT4V-13B"]
    end
```

Sources: [projects/ShareGPT4V/README.md:1-27]()

## Datasets

ShareGPT4V introduces several high-quality datasets that are crucial for training multi-modal models:

### ShareGPT4V Dataset

This dataset contains 100K high-quality image-text pairs with captions generated by GPT-4 Vision. It's curated from multiple sources including LAION, CC, SBU, SAM, COCO, web-landmark, web-celebrity, and wikiart.

### ShareGPT4V-PT Dataset

The pretraining dataset contains 1.2M image-text pairs with high-quality captions generated by ShareCaptioner. It's a mixture of images from LAION, CC, SBU, SAM, and COCO datasets.

### SFT Dataset

The Supervised Fine-Tuning dataset includes 665K image-text pairs for instruction tuning. It replaces 23K image-text pairs related to image captioning in the LLaVA-mix-665K dataset with a subset from the GPT4V-generated high-quality image-text pairs.

| Dataset | Size | Content | Primary Use |
|---------|------|---------|-------------|
| ShareGPT4V Dataset | 100K pairs | GPT4-Vision-generated captions | Image understanding |
| ShareGPT4V-PT | 1.2M pairs | ShareCaptioner-generated captions | Pretraining |
| SFT Dataset | 665K pairs | Mixed instruction data | Fine-tuning |

Sources: [projects/ShareGPT4V/docs/Data.md:1-16](), [projects/ShareGPT4V/README.md:22-25]()

## Models

ShareGPT4V offers several models specialized in multi-modal understanding:

### ShareGPT4V-7B and ShareGPT4V-13B

These are the main multi-modal models with 7B and 13B parameters respectively. They use Vicuna as their base LLM and are designed to understand visual content and respond to text instructions.

### ShareCaptioner

ShareCaptioner is a specialized image captioning tool developed to generate high-quality, detailed descriptions of images. It approaches GPT4-Vision's captioning capability but can be run locally without API calls.

| Model | Base LLM | Vision Encoder | Performance Highlights |
|-------|----------|---------------|------------------------|
| ShareGPT4V-7B | Vicuna-7B | CLIP-L-336px-ft-l12 | Strong performance across 12 multi-modal benchmarks |
| ShareGPT4V-13B | Vicuna-13B | CLIP-L-336px-ft-l12 | Higher performance than 7B variant on most benchmarks |
| ShareCaptioner | - | - | Focused on generating detailed image descriptions |

Sources: [projects/ShareGPT4V/docs/ModelZoo.md:1-30](), [projects/ShareGPT4V/README.md:17-20]()

## Training Process

The ShareGPT4V training methodology consists of two main stages:

```mermaid
flowchart TD
    subgraph "ShareGPT4V Training Pipeline"
        A["Initial State"] --> B["Feature Alignment Stage"]
        B --> C["Visual Instruction Tuning Stage"]
        C --> D["Final Model"]
        
        subgraph "Feature Alignment"
            B1["Input: ShareGPT4V-PT Dataset<br>1.2M image-text pairs"] --> B2["Process: Finetune vision encoder,<br>projector, and LLM"]
            B2 --> B3["Output: Aligned visual and<br>textual representations"]
        end
        
        subgraph "Visual Instruction Tuning"
            C1["Input: SFT Dataset<br>Mixed instruction data"] --> C2["Process: Finetune projector<br>and LLM only"]
            C2 --> C3["Output: Model that follows<br>visual instructions"]
        end
    end
```

### Pretraining Stage (Feature Alignment)

In this stage, the system fine-tunes the vision encoder, projector, and LLM using the ShareGPT4V-PT dataset with 1.2M high-quality image-text pairs. This aligns the visual and textual modalities.

Key hyperparameters:
- Global Batch Size: 256
- Learning Rate: 2e-5
- Epochs: 1
- Max Length: 2048
- Weight Decay: 0

### Fine-tuning Stage (Visual Instruction Tuning)

In this stage, only the projector and LLM are fine-tuned using the SFT dataset, teaching the model to follow multi-modal instructions.

Key hyperparameters:
- Global Batch Size: 128
- Learning Rate: 2e-5
- Epochs: 1
- Max Length: 2048
- Weight Decay: 0

Sources: [projects/ShareGPT4V/README.md:134-169]()

## Evaluation Framework

ShareGPT4V models are evaluated on 12 diverse multi-modal benchmarks to assess their performance across different visual understanding tasks.

```mermaid
graph LR
    subgraph "ShareGPT4V Evaluation"
        A["ShareGPT4V Models"] --> B["Evaluation Framework"]
        
        B --> C1["VQA Tasks"]
        B --> C2["Perception Tasks"]
        B --> C3["Reasoning Tasks"]
        
        C1 --> D1["VQA-v2"]
        C1 --> D2["GQA"]
        C1 --> D3["TextVQA"]
        C1 --> D4["VizWiz"]
        C1 --> D5["SQA-image"]
        
        C2 --> E1["MME-perception"]
        C2 --> E2["SEED-image"]
        
        C3 --> F1["MME-cognition"]
        C3 --> F2["MMBench"]
        C3 --> F3["MMBench-CN"]
        C3 --> F4["MM-Vet"]
        C3 --> F5["QBench"]
        C3 --> F6["LLaVA-Bench-Wild"]
    end
```

The performance of ShareGPT4V models on these benchmarks is summarized in the following table:

| Benchmark | ShareGPT4V-7B | ShareGPT4V-13B |
|-----------|---------------|----------------|
| LLaVA-Bench-Wild | 72.6 | 79.9 |
| MME-perception | 1567.4 | 1618.7 |
| MME-cognition | 376.4 | 303.2 |
| MMBench | 68.8 | 68.5 |
| MMBench-CN | 62.2 | 63.7 |
| SEED-image | 69.7 | 70.8 |
| MM-Vet | 37.6 | 43.1 |
| QBench | 63.4 | 65.2 |
| SQA-image | 68.4 | 71.2 |
| VQA-v2 | 80.6 | 81.0 |
| VizWiz | 57.2 | 55.6 |
| GQA | 63.3 | 64.8 |
| TextVQA | 60.4 | 62.2 |

Sources: [projects/ShareGPT4V/docs/ModelZoo.md:7-12](), [projects/ShareGPT4V/docs/Evaluation.md:1-12]()

## Usage and Implementation

ShareGPT4V can be used for various multi-modal tasks such as image captioning, visual question answering, and more.

### Usage Example

Here's a basic example of how to use the ShareGPT4V model:

```python
from share4v.model.builder import load_pretrained_model
from share4v.mm_utils import get_model_name_from_path
from share4v.eval.run_share4v import eval_model

model_path = "Lin-Chen/ShareGPT4V-7B"

tokenizer, model, image_processor, context_len = load_pretrained_model(
    model_path=model_path,
    model_base=None,
    model_name=get_model_name_from_path(model_path)
)
```

For processing images and generating responses:

```python
model_path = "Lin-Chen/ShareGPT4V-7B"
prompt = "Describe this image in detail."
image_file = "path/to/image.jpg"

args = type('Args', (), {
    "model_path": model_path,
    "model_base": None,
    "model_name": get_model_name_from_path(model_path),
    "query": prompt,
    "conv_mode": None,
    "image_file": image_file,
    "sep": ",",
    "temperature": 0,
    "top_p": None,
    "num_beams": 1,
    "max_new_tokens": 512
})()

eval_model(args)
```

Sources: [projects/ShareGPT4V/README.md:64-106]()

## Relationship to Other Components

ShareGPT4V serves as a foundation for other projects in the InternLM-XComposer-2.5 ecosystem:

```mermaid
flowchart TD
    subgraph "Component Relationships"
        A["ShareGPT4V"] -->|"Provides datasets to"| B["InternLM-XComposer-2.5<br>Core Model"]
        A -->|"Provides captioning technology to"| C["OmniLive"]
        A -->|"Provides visual understanding to"| D["DualFocus"]
        
        A1["ShareGPT4V Dataset"] -->|"Enhances"| A
        A2["ShareCaptioner"] -->|"Powers"| A
        A3["ShareGPT4V Models"] -->|"Implements"| A
        
        A2 -->|"Generates captions for"| E["ShareGPT4Video"]
        
        C -->|"Extends for streaming"| A
        D -->|"Enhances with region focus"| A
    end
```

ShareGPT4V has also led to a follow-up project called ShareGPT4Video, which extends the captioning capabilities to video content, creating a large-scale video-caption dataset with 40K GPT4V-annotated captions and 4.8M ShareCaptioner-Video captions.

Sources: [projects/ShareGPT4V/README.md:28-33]()

## Conclusion

ShareGPT4V represents a significant advancement in multi-modal understanding by improving the quality of image and video captions. Through its high-quality datasets, specialized models, and comprehensive training methodology, it enhances the ability of large language models to understand and generate descriptions of visual content. As a core component of the InternLM-XComposer-2.5 ecosystem, it provides foundational capabilities that other projects build upon for streaming content understanding, region-focused analysis, and more.

---

# Page: OmniLive

# OmniLive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-OmniLive/README.md](InternLM-XComposer-2.5-OmniLive/README.md)
- [InternLM-XComposer-2.5-OmniLive/README_CN.md](InternLM-XComposer-2.5-OmniLive/README_CN.md)
- [InternLM-XComposer-2.5-OmniLive/__init__.py](InternLM-XComposer-2.5-OmniLive/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/SimHei.ttf](InternLM-XComposer-2.5-OmniLive/benchmarks/SimHei.ttf)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/__init__.py](InternLM-XComposer-2.5-OmniLive/benchmarks/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/__init__.py](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/1_plotQA.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/1_plotQA.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/2_needle.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/2_needle.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/3_ego.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/3_ego.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/4_count.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/4_count.json)
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py](InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/gradio_img.py](InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/gradio_img.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/vs_deploy/video_streaming.py](InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/vs_deploy/video_streaming.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo/README.md](InternLM-XComposer-2.5-OmniLive/online_demo/README.md)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/SimHei.ttf](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/SimHei.ttf)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/UI.jpg](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/UI.jpg)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.sh](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.sh)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_llm.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_llm.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_vs.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_vs.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/configs_vs/__init__.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/configs_vs/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/configs_vs/config_ground_qwen.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/configs_vs/config_ground_qwen.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/configs_vs/rewrite_ground_qwen.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/configs_vs/rewrite_ground_qwen.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/frontend.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/frontend.py)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/webdemo.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/webdemo.py)

</details>



OmniLive is a comprehensive multimodal system within InternLM-XComposer-2.5 for processing and understanding streaming audio, images, and video content in real-time. It extends the capabilities of the base InternLM-XComposer-2.5 model to handle continuous media streams with memory mechanisms for maintaining context over time.

## Overview

InternLM-XComposer-2.5-OmniLive (IXC2.5-OL) integrates audio recognition, image understanding, and video processing capabilities into a unified system that allows for natural interactions with streaming content. Unlike standard multimodal models that primarily work with static inputs, OmniLive is designed to handle continuous streams of data, making it suitable for real-time applications like live video analysis and interactive conversations.

```mermaid
graph TD
    subgraph "OmniLive System"
        A["Frontend Interface"] --> B["Media Stream Management"]
        B --> C["Backend Processing"]
        
        subgraph "Backend Processing"
            C1["Audio Understanding<br>(ASR)"] 
            C2["Image Processing"]
            C3["Video Understanding<br>with Memory"]
            C4["LLM Response<br>Generation"]
            C5["Text-to-Speech<br>(TTS)"]
        end
        
        C --> D["Multimodal Response"]
        
        B1["Stream Capture"] --> B
        B2["Stream Segmentation"] --> B
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:28-51]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:1-42]()

## Key Features

OmniLive provides several key capabilities that differentiate it from standard multimodal models:

1. **Real-time Audio Processing**: Supports automatic speech recognition (ASR) and audio classification for streaming audio inputs.
2. **Video Memory Mechanism**: Maintains context across video frames using a sophisticated memory system.
3. **Streaming Analysis**: Processes continuous streams rather than just static content.
4. **Interactive Response**: Provides conversational responses based on multimodal inputs.
5. **Text-to-Speech Output**: Converts generated text responses to speech for natural interactions.

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:59-128]()
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py:31-48]()

## System Architecture

OmniLive's architecture consists of several interconnected components that work together to process streaming multimodal inputs and generate appropriate responses.

```mermaid
flowchart TD
    subgraph "OmniLive Architecture"
        User([User]) <--> Frontend["Frontend Interface"]
        
        Frontend -- "Audio/Video Stream" --> SRS["SRS Server<br>(Stream Processing)"]
        SRS -- "Processed Stream" --> Backend["Backend System"]
        
        subgraph "Backend System"
            AudioModule["Audio Module<br>(VAD + ASR)"]
            VideoModule["Video Module<br>(Frame Extraction + Memory)"]
            LLM["Multimodal LLM<br>(IXC2.5-OL Model)"]
            TTS["Text-to-Speech<br>(MeloTTS/F5-TTS)"]
            
            AudioModule --> |"Text Query"| VideoModule
            VideoModule --> |"Text + Images"| LLM
            LLM --> |"Generated Text"| TTS
        end
        
        Backend -- "Audio Response" --> Frontend
    end
    
    style User fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Frontend fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SRS fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Backend fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AudioModule fill:#f5f5f5,stroke:#333,stroke-width:1px
    style VideoModule fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LLM fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TTS fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo/README.md:1-42]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:1-46]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.sh:1-10]()

### Frontend Interfaces

OmniLive supports two types of frontend interfaces:

1. **JavaScript-based Frontend + SRS Server**: Provides full-featured streaming with real-time interruption capabilities.
2. **Gradio-based Frontend**: Simpler setup without requiring an SRS server, but lacks real-time interruption support.

Both interfaces handle capturing audio and video inputs from the user and displaying the system's responses.

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:131-151]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:1-48]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/frontend.py:21-328]()

### Audio Processing Pipeline

The audio pipeline in OmniLive handles the processing of streaming audio inputs:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Voice Activity Detection<br>(VAD)"]
    B --> C["Audio Segmentation"]
    C --> D{"Audio Classification"}
    D -- "Speech" --> E["Speech Recognition<br>(ASR)"]
    D -- "Non-speech" --> F["Sound Classification"]
    E --> G["Transcript"]
    F --> H["Sound Class + Transcript"]
    G --> I["LLM Input"]
    H --> I
```

Key components in the audio pipeline:

1. **Voice Activity Detection (VAD)**: Uses the `fsmn-vad` model to detect speech segments in the audio stream.
2. **Audio Segmentation**: Chunks audio into processable segments based on VAD output.
3. **Audio Classification**: Determines if the audio contains speech or other sounds.
4. **Speech Recognition**: Converts speech to text using either Whisper or a custom audio model.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py:411-530]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.py:78-104]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/frontend.py:133-199]()

### Video Processing and Memory System

The video system in OmniLive manages the extraction, encoding, and memory storage of video frames:

```mermaid
flowchart TD
    A["Video Stream"] --> B["Frame Extraction"]
    B --> C["Frame Processing<br>(Resize, Normalize)"]
    C --> D["Visual Feature Extraction<br>(Vision Encoder)"]
    D --> E["Segment Detection<br>(Change Detection)"]
    
    subgraph "Memory System"
        F["Local Memory<br>(Frame-level Features)"]
        G["Global Memory<br>(Clip-level Features)"]
        H["Memory Retrieval<br>(Query-based)"]
    end
    
    E --> F
    F --> G
    H -- "Query" --> F
    H -- "Query" --> G
    H --> I["Retrieved Images"]
    I --> J["LLM Input"]
```

The video memory system consists of several key components:

1. **Frame Extraction**: Periodically captures frames from the video stream.
2. **Visual Feature Extraction**: Encodes frames using a vision model.
3. **Segment Detection**: Identifies significant changes in the video to segment it.
4. **Memory System**:
   - **Local Memory**: Stores frame-level features.
   - **Global Memory**: Aggregates clip-level features for broader context.
   - **Memory Retrieval**: Retrieves relevant frames based on user queries.

The `VS_Client` class (in `backend_vs.py`) and `VSModel` class (in `video_streaming.py`) are the main components that handle video processing and memory management.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_vs.py:35-392]()
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/vs_deploy/video_streaming.py:1-200]()
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py:235-317]()

### LLM Processing and Response Generation

The multimodal LLM component processes the combined text and image inputs to generate appropriate responses:

```mermaid
flowchart LR
    A["Text Query"] --> C["Query Processing"]
    B["Retrieved Images"] --> D["Image Processing<br>(img_process)"]
    
    C --> E["Instruction Detection"]
    E -- "Is Instruction" --> F["LLM Inference<br>(pipe.stream_infer)"]
    
    D --> F
    
    F --> G["Response Generation"]
    G --> H["Text-to-Speech<br>(TTS)"]
    
    H --> I["Audio Response"]
```

Key components in the LLM pipeline:

1. **Query Processing**: Preprocesses the text query.
2. **Image Processing**: Formats and combines retrieved images using the `img_process` function.
3. **Instruction Detection**: Determines if the query is an instruction.
4. **LLM Inference**: Uses the IXC2.5-OL model to generate a response.
5. **Text-to-Speech**: Converts the text response to speech using MeloTTS or F5-TTS.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py:132-211]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_llm.py:32-104]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.py:69-87]()

## Implementation Details

### Backend System

The backend system consists of three main components that work together to process multimodal inputs and generate responses:

1. **Video Streaming Backend (`backend_vs.py`)**:
   - Manages video frame extraction and processing
   - Implements memory mechanisms for maintaining context
   - Handles query-based retrieval from video memory

2. **LLM Backend (`backend_llm.py`)**:
   - Loads and manages the IXC2.5-OL model
   - Processes text queries and images
   - Generates responses based on multimodal inputs

3. **Audio Backend (`backend.py`)**:
   - Handles audio processing including ASR and TTS
   - Manages audio streams and segmentation
   - Integrates with the other backend components

These components run as separate processes and communicate with each other to form the complete OmniLive system.

```mermaid
flowchart TD
    subgraph "Backend System"
        A["backend_vs.py<br>(Video Processing)"]
        B["backend_llm.py<br>(LLM Inference)"]
        C["backend.py<br>(Audio Processing)"]
        
        A <--> D["Memory Storage<br>(tmp/mem)"]
        B <--> D
        
        A -- "Memory Results" --> B
        B -- "Generated Text" --> C
        C -- "Audio Query" --> A
    end
    
    E["Frontend"] <--> A
    E <--> B
    E <--> C
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

The backend components are started together using the `backend.sh` script, which launches each process with appropriate GPU allocation.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.sh:1-10]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:16-24]()

### Memory Mechanism

OmniLive's memory system is a key component that allows it to maintain context over time in streaming video. The memory system consists of:

1. **Session Management**: The `Session` class in `backend_vs.py` manages video session state including:
   - Frame tracking
   - Segment management
   - Memory storage and retrieval

2. **Memory Types**:
   - `full_memory`: Stores frame-level features for local context.
   - `global_memory`: Stores aggregated features for global context.
   - `full_img`: Stores actual image frames for retrieval.

3. **Memory Retrieval**:
   - The `select_memory` method in `VS_Client` handles query-based retrieval from memory.
   - Uses similarity-based matching to find relevant frames.
   - Stores results in the shared memory folder (`tmp/mem`).

The memory system enables OmniLive to refer to past content and maintain context in long-running interactions.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_vs.py:58-405]()
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/vs_deploy/video_streaming.py:30-95]()

### Model Architecture

OmniLive uses a modified version of the InternLM-XComposer-2.5 model with specialized components for handling streaming content:

```mermaid
flowchart LR
    subgraph "Model Components"
        A["Vision Encoder<br>(ViT-based)"]
        B["Audio Encoder"]
        C["LLM Backend<br>(Qwen2-based)"]
        D["Memory Module<br>(GroundQwenForCausalLM)"]
        
        A --> C
        B --> C
        D <--> C
    end
    
    E["Video Input"] --> A
    F["Audio Input"] --> B
    G["Text Query"] --> C
    
    C --> H["Generated Response"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
    style H fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Key model components:

1. **Vision Encoder**: Processes images and video frames.
2. **Audio Encoder**: Handles audio inputs for ASR and classification.
3. **LLM Backend**: The core language model (based on Qwen2 architecture).
4. **Memory Module**: Custom module for maintaining and retrieving context.

The model is loaded and managed using LMDeploy for efficient inference, with support for tensor parallelism for large models.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_vs.py:198-248]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend_llm.py:86-103]()
- [InternLM-XComposer-2.5-OmniLive/online_demo/Backend/backend_ixc/client.py:132-145]()

## Deployment Options

OmniLive can be deployed in several ways:

### 1. Gradio-based Demo

The Gradio-based demo provides a simpler deployment option without requiring an SRS server:

```bash
# Launch backend components
sh backend.sh

# Launch frontend
python frontend.py --backend_ip <your_backend_ip>
```

This setup uses Gradio for the frontend interface and FastAPI for backend services.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:11-42]()
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/backend.sh:1-10]()

### 2. SRS Server + JavaScript Frontend

The full-featured deployment option uses an SRS server for streaming and a JavaScript-based frontend:

1. **SRS Server**: Handles real-time streaming of audio and video.
2. **Backend**: Processes streams and generates responses.
3. **Frontend**: Captures user input and displays system responses.

This setup provides additional capabilities like real-time interruption.

Sources:
- [InternLM-XComposer-2.5-OmniLive/online_demo/README.md:1-75]()

### 3. Docker Deployment

OmniLive is also available as a Docker image for simplified deployment:

```bash
docker pull yhcao6/ixc2.5-ol:latest
```

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:47-52]()

## Performance and Benchmarks

OmniLive has been evaluated on various multimodal benchmarks, including:

### Audio Benchmarks: WenetSpeech and LibriSpeech

| Method | LLM | Wenetspeech Test_Net | Test_Meeting | Librispeech Dev_Clean | Dev_Other | Test_Clean | Test_Other |
|--------|-----|----------------------|--------------|------------------------|-----------|------------|------------|
| Qwen2-Audio | Qwen2-7B | 7.8 | 8.4 | 1.3 | 3.4 | 1.6 | 3.6 |
| Mini-Omni | Qwen2-0.5B | - | - | 4.5 | 9.7 | 4.6 | 9.2 |
| VITA | Mixtral-8x7B | 12.2 | 16.5 | 7.6 | 16.6 | 8.1 | 18.4 |
| IXC2.5-OL | Qwen2-1.5B | 9.0 | 9.2 | 2.5 | 5.7 | 2.6 | 5.8 |

### Video Benchmarks

OmniLive achieved state-of-the-art results on several video understanding benchmarks:

1. **MLVU Benchmark**: 66.2% average accuracy (higher than competing models).
2. **Video-MME**: 60.6% overall accuracy.
3. **StreamingBench**: 73.79% overall score (highest among open-source models).
4. **MVBench**: 68.7% average accuracy.
5. **MMBench-Video**: 1.42 overall score.

These benchmark results demonstrate OmniLive's strong performance in real-time multimodal understanding tasks.

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:154-415]()
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py:1-32]()

## Integration with Other Components

OmniLive is part of the broader InternLM-XComposer-2.5 ecosystem and can be integrated with other components:

1. **ShareGPT4V**: OmniLive builds on the image and video captioning capabilities of ShareGPT4V.
2. **DualFocus**: OmniLive can be used alongside DualFocus for enhanced region-focused understanding.
3. **Base IXC2.5 Model**: OmniLive extends the base model with streaming capabilities.

For more information about these components, see:
- ShareGPT4V: [ShareGPT4V](#3.1)
- DualFocus: [DualFocus](#3.3)

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:10-15]()

## Usage Examples

### Audio Understanding

```python
import os
os.environ['USE_HF'] = 'True'

import torch
from swift.llm import (
    get_model_tokenizer, get_template, ModelType,
    get_default_template_type, inference
)
from swift.utils import seed_everything

model_type = ModelType.qwen2_audio_7b_instruct
model_id_or_path = 'internlm/internlm-xcomposer2d5-ol-7b'
template_type = get_default_template_type(model_type)

model, tokenizer = get_model_tokenizer(model_type, torch.float16, model_id_or_path=model_id_or_path, model_dir='audio',
                                      model_kwargs={'device_map': 'cuda:0'})
model.generation_config.max_new_tokens = 256
template = get_template(template_type, tokenizer)
seed_everything(42)

# Chinese ASR
query = '<audio>Detect the language and recognize the speech.'
response, _ = inference(model, template, query, audios='examples/audios/chinese.mp3')
print(f'query: {query}')
print(f'response: {response}')
```

### Image Understanding

```python
import torch
from transformers import AutoModel, AutoTokenizer

# init model and tokenizer
model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-ol-7b', model_dir='base', torch_dtype=torch.bfloat16, trust_remote_code=True).cuda().eval().half()
tokenizer = AutoTokenizer.from_pretrained('internlm/internlm-xcomposer2d5-ol-7b', model_dir='base', trust_remote_code=True)
model.tokenizer = tokenizer

query = 'Analyze the given image in a detail manner'
image = ['examples/images/dubai.png']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
print(response)
```

### Video Understanding

For video understanding with memory, refer to the `infer_llm_with_memory.py` script in the examples directory.

Sources:
- [InternLM-XComposer-2.5-OmniLive/README.md:54-128]()

## Conclusion

OmniLive (InternLM-XComposer-2.5-OmniLive) represents a significant advancement in multimodal models by extending capabilities to streaming content. Its memory mechanisms and real-time processing abilities enable more natural and contextual interactions with audio and video streams. The system's modular architecture allows for flexible deployment options ranging from simple Gradio interfaces to full-featured streaming setups with SRS servers.

By achieving state-of-the-art performance on multiple benchmarks, OmniLive demonstrates the effectiveness of its approach to streaming multimodal understanding.

---

# Page: DualFocus

# DualFocus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/DualFocus/README.md](projects/DualFocus/README.md)
- [projects/DualFocus/dualfocus/constants.py](projects/DualFocus/dualfocus/constants.py)
- [projects/DualFocus/dualfocus/conversation.py](projects/DualFocus/dualfocus/conversation.py)
- [projects/DualFocus/dualfocus/eval/eval_textvqa.py](projects/DualFocus/dualfocus/eval/eval_textvqa.py)
- [projects/DualFocus/dualfocus/eval/m4c_evaluator.py](projects/DualFocus/dualfocus/eval/m4c_evaluator.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_gqa.py](projects/DualFocus/dualfocus/eval/model_vqa_gqa.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py](projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_seed.py](projects/DualFocus/dualfocus/eval/model_vqa_seed.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py](projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py)

</details>



This document describes the DualFocus project, which enhances multi-modal understanding in Large Language Models (LLMs) by integrating both macro (whole image) and micro (region-specific) perspectives. DualFocus is designed to improve performance on visual question answering and similar tasks by focusing on relevant regions within images while maintaining context from the entire visual field.

## 1. Introduction

DualFocus is a methodology that addresses a fundamental limitation in multi-modal understanding systems: the challenge of simultaneously capturing both broad context and fine-grained details in visual inputs. Traditional vision-language models typically process entire images at once, which can dilute attention to critical details, or they focus too narrowly on specific regions without adequate context.

The project introduces a two-stage inference approach that explicitly captures both macro and micro perspectives to achieve better visual understanding and reasoning.

Sources: [projects/DualFocus/README.md:1-16]()

## 2. Core Concept and Architecture

DualFocus employs a sequential processing workflow that integrates both holistic and focused visual analysis. This approach is visualized in the following diagram:

```mermaid
flowchart TD
    subgraph "DualFocus Workflow"
        A["Input<br>(Image + Question)"] --> B["Stage 1:<br>Macro Perspective"]
        B --> C["Region Identification<br>(Bounding Box Detection)"]
        C --> D["Image Cropping"]
        D --> E["Stage 2:<br>Micro Perspective"]
        B --> F["Macro Answer"]
        E --> G["Micro Answer"]
        F --> H["Answer Selection<br>(Validity Check/PPL)"]
        G --> H
        H --> I["Final Output"]
    end

    class A,B,C,D,E,F,G,H,I primary
    classDef primary stroke-width:2px
```

The workflow involves:

1. **Initial Processing**: The model receives an image and a question
2. **Macro Perspective**: Standard inference using the whole image
3. **Region Identification**: Model identifies a bounding box of the specific region relevant to the question
4. **Region Extraction**: The identified region is cropped from the original image
5. **Micro Perspective**: Second inference using both the original and cropped images
6. **Answer Selection**: A selection mechanism chooses between macro and micro answers

Sources: [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py:92-187](), [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py:135-187]()

## 3. Technical Implementation

The implementation of DualFocus consists of several key components that work together to enable the dual-perspective reasoning:

```mermaid
classDiagram
    class ImageProcessor {
        process_images()
    }
    
    class RegionDetector {
        find_boxes()
        denorm_bbox()
        expand_box()
        enlarge_box()
    }
    
    class ModelInference {
        generate()
        tokenizer_image_token()
    }
    
    class AnswerSelector {
        validate_answers()
        process_outputs()
        perplexity_selection()
    }
    
    ImageProcessor --> ModelInference: Provides processed image tensors
    RegionDetector --> ImageProcessor: Defines regions for micro focus
    ModelInference --> AnswerSelector: Produces candidate answers
    
    note for ImageProcessor "Handles image resizing and normalization"
    note for RegionDetector "Extracts bounding box coordinates from model output"
    note for ModelInference "Executes generation with the language model"
    note for AnswerSelector "Selects optimal answer using validity and perplexity"
```

### 3.1 Region Detection and Processing

The core functionality of DualFocus relies on its ability to identify and extract relevant regions from images. This is implemented in the following workflow:

1. The model is prompted to provide bounding box coordinates of the region relevant to the question
2. The `find_boxes()` function extracts these coordinates from the model's output
3. The coordinates are normalized using `denorm_bbox()` to match image dimensions
4. The region is expanded using `expand_box()` and `enlarge_box()` to include sufficient context
5. The resulting sub-image is extracted and processed for the second inference stage

```python
# Simplified region detection workflow
round1_question = f'<image>\nPlease provide the bounding box coordinate of the region this question asks: {question}'
round1_outputs = generate(model, prompt, image_tensor, tokenizer, device)

boxes = find_boxes(round1_outputs)
sub_area = denorm_bbox(boxes, img_h, img_w)[0]
sub_area = expand_box(sub_area, img_h, img_w)[0]
sub_area = enlarge_box(sub_area, img_h, img_w)[0]
sub_area = sub_area.astype(np.int32)
x1, y1, x2, y2 = sub_area
sub_img_np = img_np[y1:y2, x1:x2]
sub_img_pil = Image.fromarray(sub_img_np).convert('RGB')
```

Sources: [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py:120-142](), [projects/DualFocus/dualfocus/eval/model_vqa_seed.py:130-140]()

### 3.2 Dual-Perspective Integration

The DualFocus approach integrates information from both perspectives by:

1. Processing the original image to get a macro-perspective answer
2. Processing both the original and cropped images together to get a micro-perspective answer
3. Combining the conversation history to maintain context between stages
4. Using the `conv_templates` system to format prompts properly

The integration is done through a conversational approach where the model's own output from the region identification stage is included in the context for the second stage.

Sources: [projects/DualFocus/dualfocus/conversation.py:16-102](), [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py:150-187]()

### 3.3 Answer Selection Mechanism

DualFocus employs a sophisticated answer selection mechanism that chooses between macro and micro perspective answers:

1. **Validity Check**: First checks if answers are in the expected format (e.g., option letter for multiple-choice questions)
2. **Selection Logic**:
   - If only one answer is valid, use that answer
   - If both are valid, use perplexity (PPL) to select the better answer
   - If neither is valid, default to the macro answer

For perplexity-based selection, the model computes the likelihood of generating each answer given the question and selects the answer with lower perplexity (higher likelihood).

Sources: [projects/DualFocus/dualfocus/eval/model_vqa_seed.py:165-209](), [projects/DualFocus/dualfocus/eval/model_vqa_gqa.py:166-211]()

## 4. Performance and Evaluation

DualFocus has been evaluated on several visual understanding benchmarks, showing consistent improvements over baseline models:

| Model | LLM Base | SEED-Bench (Image) | MMBench | GQA | TextVQA |
|-------|----------|-------------------|---------|-----|---------|
| LLaVA-1.5-7B | Vicuna-7B | 66.2 | 64.3 | 67.2 | 58.2 |
| DualFocus-LLaVA-1.5-7B | Vicuna-7B | 68.9 (+2.7) | 66.8 (+2.5) | 69.4 (+2.2) | 62.3 (+3.9) |
| LLaVA-1.5-13B | Vicuna-13B | 68.2 | 67.7 | 69.3 | 61.3 |
| DualFocus-LLaVA-1.5-13B | Vicuna-13B | 71.0 (+2.8) | 71.4 (+3.7) | 74.5 (+5.2) | 65.7 (+4.4) |
| ShareGPT4V-13B | Vicuna-13B | 70.8 | 68.5 | 71.1 | 62.2 |
| DualFocus-ShareGPT4V-13B | Vicuna-13B | 72.9 (+2.1) | 71.0 (+3.5) | 75.7 (+4.6) | 66.7 (+4.5) |

The evaluation process for each benchmark follows a similar pattern with specific adaptations for each dataset format. The evaluations are conducted using specialized scripts for each benchmark.

Sources: [projects/DualFocus/README.md:27-38](), [projects/DualFocus/dualfocus/eval/eval_textvqa.py:1-66]()

### 4.1 Benchmark Evaluation Process

```mermaid
flowchart LR
    A["Dataset"] --> B{"Benchmark Type"}
    B -->|"MMBench"| C["mmbench_eval.sh"]
    B -->|"SEED-Bench"| D["seed_eval.sh"]
    B -->|"TextVQA"| E["textvqa_eval.sh"]
    B -->|"GQA"| F["gqa_eval.sh"]
    
    C --> G["model_vqa_mmbench.py"]
    D --> H["model_vqa_seed.py"]
    E --> I["model_vqa_textvqa.py"]
    F --> J["model_vqa_gqa.py"]
    
    G & H & I & J --> K["Generate Answers"]
    K --> L["Answer Processing"]
    L --> M["Evaluation Metrics"]
    
    M -->|"TextVQA"| N["TextVQAAccuracyEvaluator"]
    M -->|"Multiple Choice"| O["Option Selection Accuracy"]
```

Each evaluation script follows these general steps:
1. Load the pretrained model and tokenizer
2. Process questions and images from the benchmark dataset
3. Generate answers using the DualFocus approach
4. Process and format the answers according to benchmark requirements
5. Evaluate performance using benchmark-specific metrics

Sources: [projects/DualFocus/README.md:64-118](), [projects/DualFocus/dualfocus/eval/m4c_evaluator.py:221-257]()

## 5. Usage

To use DualFocus, you need to:

1. Install the required dependencies:
```bash
git clone https://github.com/InternLM/InternLM-XComposer --depth=1
cd projects/DualFocus
conda create -n DualFocus python=3.9 -y
conda activate DualFocus
pip install -e .
pip install -e ".[train]"
pip install flash-attn --no-build-isolation
```

2. Download the appropriate model weights:
   - [DualFocus-LLaVA-1.5-7B](https://huggingface.co/yhcao/DualFocus-LLaVA-1.5-7B)
   - [DualFocus-LLaVA-1.5-13B](https://huggingface.co/yhcao/DualFocus-LLaVA-1.5-13B)
   - [DualFocus-ShareGPT4V-13B](https://huggingface.co/yhcao/DualFocus-ShareGPT4V-13B)

3. Run inference using the appropriate script for your benchmark or use the model in custom applications.

Sources: [projects/DualFocus/README.md:41-53]()

## 6. Integration with InternLM-XComposer

DualFocus is one of several projects within the InternLM-XComposer ecosystem. It complements other projects like ShareGPT4V (for improved captions) and OmniLive (for streaming content). While these other projects focus on different aspects of multi-modal understanding, DualFocus specifically addresses the challenge of integrating macro and micro perspectives.

For more information about the overall InternLM-XComposer framework, see [Overview](#1).

Sources: [projects/DualFocus/README.md:1-16]()

## 7. Future Developments

According to the project's TODO list, the following developments are planned:

- [x] Release evaluation code and checkpoints
- [x] Release paper
- [ ] Release training code
- [ ] Speed up inference

These improvements will make DualFocus more accessible and efficient for users.

Sources: [projects/DualFocus/README.md:21-25]()

---

# Page: Usage and Deployment

# Usage and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-Reward/README.md](InternLM-XComposer-2.5-Reward/README.md)
- [InternLM-XComposer-2.5-Reward/README_CN.md](InternLM-XComposer-2.5-Reward/README_CN.md)
- [InternLM-XComposer-2.5-Reward/assets/logo_cn.png](InternLM-XComposer-2.5-Reward/assets/logo_cn.png)
- [InternLM-XComposer-2.5-Reward/assets/logo_en.png](InternLM-XComposer-2.5-Reward/assets/logo_en.png)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [example_code/4bit/README.md](example_code/4bit/README.md)
- [example_code/4bit/lmdeploy_chat.py](example_code/4bit/lmdeploy_chat.py)
- [example_code/4bit/lmdeploy_chat_4bit.py](example_code/4bit/lmdeploy_chat_4bit.py)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page provides comprehensive guidance on how to use and deploy the InternLM-XComposer-2.5 (IXC-2.5) model. It covers installation requirements, basic and advanced usage patterns, deployment options including optimizations, and fine-tuning approaches. For information about the model architecture, refer to [Model Architecture](#2), and for specific projects built with IXC-2.5, see [Projects](#3).

## Installation and Environment Setup

Before using InternLM-XComposer-2.5, you need to set up the appropriate environment with all necessary dependencies.

### System Requirements

- Python 3.8 and above
- PyTorch 1.12 and above (PyTorch 2.0+ recommended)
- CUDA 11.4 and above (for GPU users)
- flash-attention2 (required for high-resolution image processing)

### Installation Steps

1. Create and activate a conda environment:

```bash
conda create -n intern_clean python=3.9 -y
conda activate intern_clean
```

2. Install PyTorch:

```bash
pip3 install torch torchvision torchaudio
# For specific version to replicate results:
# pip install torch==2.0.1+cu117 torchvision==0.15.2+cu117 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu117
```

3. Install required packages:

```bash
pip install transformers==4.33.2 timm==0.4.12 sentencepiece==0.1.99 gradio==4.13.0 markdown2==2.4.10 xlsxwriter==3.1.2 einops
```

4. Install flash-attention2 (strongly recommended for memory efficiency):
   Follow installation instructions at: https://github.com/Dao-AILab/flash-attention

Sources: [docs/install.md:1-31](), [README.md:176-182]()

## Basic Usage

InternLM-XComposer-2.5 offers a simple yet powerful interface through 🤗 Transformers for various multimodal tasks.

### Data Flow During Inference

```mermaid
flowchart TD
    A["User Input"] --> B["Text Query"]
    A --> C["Images/Videos"]
    
    B --> D["Tokenizer Processing"]
    C --> E["Visual Processing"]
    
    D --> F["Model Inference with torch.autocast"]
    E --> F
    
    F --> G["Response Generation"]
    
    class A,B,C,D,E,F,G highlight
```

Sources: [README.md:189-438]()

### Loading the Model

```python
import torch
from transformers import AutoModel, AutoTokenizer

# Initialize model and tokenizer
model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-7b', torch_dtype=torch.bfloat16, trust_remote_code=True).cuda().eval().half()
tokenizer = AutoTokenizer.from_pretrained('internlm/internlm-xcomposer2d5-7b', trust_remote_code=True)
model.tokenizer = tokenizer
```

Sources: [README.md:196-208](), [README.md:236-232]()

### Video Understanding

```python
query = 'Here are some frames of a video. Describe this video in detail'
image = ['./examples/liuxiang.mp4',]
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, history = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [README.md:210-214]()

### Multi-Image Multi-Turn Dialog

```python
# First turn with multiple images
query = 'Image1 <ImageHere>; Image2 <ImageHere>; Image3 <ImageHere>; I want to buy a car from the three given cars, analyze their advantages and weaknesses one by one'
image = [
    './examples/cars1.jpg',
    './examples/cars2.jpg',
    './examples/cars3.jpg',
]
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, history = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)

# Follow-up turn with additional image
query = 'Image4 <ImageHere>; How about the car in Image4'
image.append('./examples/cars4.jpg')        
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, history=history, use_meta=True)
```

Sources: [README.md:234-256]()

### High Resolution Image Understanding

```python
query = 'Analyze the given image in a detail manner'
image = ['./examples/dubai.png']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [README.md:276-281]()

## Advanced Usage

InternLM-XComposer-2.5 provides specialized capabilities beyond basic image and video understanding.

### Model APIs for Different Tasks

```mermaid
graph LR
    A["Model APIs"] --> B["model.chat()"]
    A --> C["model.write_webpage()"]
    A --> D["model.resume_2_webpage()"]
    A --> E["model.screen_2_webpage()"]
    A --> F["model.write_artical()"]
    
    B --> G["Video/Image Understanding"]
    B --> H["Multi-Image Dialog"]
    
    C --> I["Instruction-to-Webpage"]
    D --> J["Resume-to-Webpage"]
    E --> K["Screenshot-to-Webpage"]
    F --> L["Article Writing"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L highlight
```

Sources: [README.md:305-437]()

### Webpage Generation

#### Instruction to Webpage

```python
query = 'A website for Research institutions. The name is Shanghai AI lab. Top Navigation Bar is blue. Below left, an image shows the logo of the lab. In the right, there is a passage of text below that describes the mission of the laboratory. There are several images to show the research projects of Shanghai AI lab.'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.write_webpage(query, seed=202, task='Instruction-aware Webpage Generation', repetition_penalty=3.0)
```

#### Resume to Webpage

```python
# Input should be a resume in markdown format
query = './examples/resume.md'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.resume_2_webpage(query, seed=202, repetition_penalty=3.0)
```

#### Screenshot to Webpage

```python
query = 'Generate the HTML code of this web image with Tailwind CSS.'
image = ['./examples/screenshot.jpg']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.screen_2_webpage(query, image, seed=202, repetition_penalty=3.0)
```

Sources: [README.md:305-366]()

### Article Writing

```python
query = 'Please write a blog based on the title: French Pastries: A Sweet Indulgence'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.write_artical(query, seed=8192)
```

Sources: [README.md:417-421]()

## Deployment Options

InternLM-XComposer-2.5 offers several deployment options to match various hardware configurations and performance requirements.

### Deployment Strategies Overview

```mermaid
graph TD
    A["InternLM-XComposer-2.5 Deployment"] --> B["Standard Inference"]
    A --> C["Multi-GPU Inference"]
    A --> D["LMDeploy Optimization"]
    
    B --> B1["Single GPU with torch.autocast"]
    
    C --> C1["Accelerate Library"]
    C --> C2["example_chat.py --num_gpus 2"]
    
    D --> D1["Full Precision Pipeline"]
    D --> D2["4-bit Quantization"]
    
    D1 --> D1a["31.81GB GPU Memory"]
    D2 --> D2a["23.21GB GPU Memory"]
    
    class A,B,C,D,B1,C1,C2,D1,D2,D1a,D2a highlight
```

Sources: [README.md:439-480](), [example_code/4bit/README.md:1-9]()

### Standard Inference

The default mode is using the model with a single GPU through the Transformers API as shown in the basic usage section.

### Multi-GPU Inference

For systems with multiple GPUs where the memory of a single GPU is insufficient:

1. Install accelerate package: `pip install accelerate`
2. Run the multi-GPU inference script:

```
python example_code/example_chat.py --num_gpus 2
```

Sources: [README.md:439-447]()

### Inference Acceleration with LMDeploy

LMDeploy provides optimized inference for InternLM-XComposer-2.5, particularly useful for memory-constrained systems.

#### Full Precision Inference

```python
from lmdeploy import pipeline
from lmdeploy.vl import load_image

pipe = pipeline('internlm/internlm-xcomposer2d5-7b')
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
print(response.text)
```

#### 4-Bit Quantized Inference

```python
from lmdeploy import TurbomindEngineConfig, pipeline
from lmdeploy.vl import load_image

engine_config = TurbomindEngineConfig(model_format='awq')
pipe = pipeline('internlm/internlm-xcomposer2d5-7b-4bit', backend_config=engine_config)
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
print(response.text)
```

### Memory Usage Comparison

| Model Configuration | GPU Memory (GB) |
|---------------------|-----------------|
| LMDeploy Standard   | 31.81           |
| LMDeploy 4-bit      | 23.21           |

Sources: [README.md:448-480](), [example_code/4bit/README.md:1-9](), [example_code/4bit/lmdeploy_chat.py:1-19](), [example_code/4bit/lmdeploy_chat_4bit.py:1-19]()

## Fine-tuning

InternLM-XComposer-2.5 supports both full parameter fine-tuning and LoRA (Low-Rank Adaptation) fine-tuning approaches.

### Fine-tuning Process Overview

```mermaid
graph TD
    A["Training Data (JSON + Images)"] --> B["data_mix.py (Mix_dataset)"]
    
    subgraph "Fine-tuning Options"
        C["Full Parameter (finetune.sh)"]
        D["LoRA (finetune_lora.sh)"]
    end
    
    B --> C
    B --> D
    
    E["Pretrained Model (internlm-xcomposer2d5-7b)"] --> C
    E --> D
    
    C --> F["Finetuned Full Model"]
    
    D --> G["LoRA Adapter"]
    G --> H["merge_peft_adapter.py"]
    E --> H
    H --> I["Merged Model"]
    
    class A,B,C,D,E,F,G,H,I highlight
```

### Requirements for Fine-tuning

Fine-tuning requires additional dependencies:
```bash
# Install DeepSpeed
pip install deepspeed==0.12.3

# For LoRA fine-tuning, install PEFT
pip install peft==0.8.2
```

### Fine-tuning Approaches

1. **Full Parameter Fine-tuning**: Uses `finetune.sh` script to update all model parameters. Requires more GPU memory but can achieve better results for substantial task adaptations.

2. **LoRA Fine-tuning**: Uses `finetune_lora.sh` script with the PEFT library to fine-tune only a small set of additional adapter parameters while keeping the base model frozen. More memory-efficient and faster.

The fine-tuning scripts use DeepSpeed for distributed training with Zero-2 optimization, as configured in `ds_config_zero2.json`.

Sources: [docs/install.md:37-47](), [README.md:481-484](), [finetune/ds_config_zero2.json:1-34]()

## Troubleshooting

Common issues and their solutions:

1. **Memory Errors**: If encountering CUDA out of memory errors, consider:
   - Using the 4-bit quantized model
   - Enabling multi-GPU inference
   - Reducing batch size or image resolution

2. **Performance Issues**: For slow inference:
   - Ensure you're using flash-attention2
   - Use LMDeploy for optimized inference
   - Consider using GPU with higher CUDA compute capability

3. **Installation Problems**:
   - Ensure Python and CUDA versions match requirements
   - For flash-attention2 issues, consult the project's installation guide 

Sources: [README.md:176-182](), [docs/install.md:26-31](), [README.md:448-480]()

---

# Page: Finetuning

# Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_zh-CN.md](finetune/README_zh-CN.md)
- [finetune/data.txt](finetune/data.txt)
- [finetune/data/images/Bk1GhQQ1RR_Cj8wVTPjD_1.jpg](finetune/data/images/Bk1GhQQ1RR_Cj8wVTPjD_1.jpg)
- [finetune/data/images/Bk1GhXY06hYCpDhD8y9l_1.jpg](finetune/data/images/Bk1GhXY06hYCpDhD8y9l_1.jpg)
- [finetune/data/images/Bk1Ghbw1SynAoDP7VS3B_1.jpg](finetune/data/images/Bk1Ghbw1SynAoDP7VS3B_1.jpg)
- [finetune/data/images/Bk1GhqA1RhyCKaOWwxKT_1.jpg](finetune/data/images/Bk1GhqA1RhyCKaOWwxKT_1.jpg)
- [finetune/data/images/panda.jpeg](finetune/data/images/panda.jpeg)
- [finetune/data/multi_turn_multi_images_example.json](finetune/data/multi_turn_multi_images_example.json)
- [finetune/data/only_text_example.json](finetune/data/only_text_example.json)
- [finetune/data/single_turn_single_image_example.json](finetune/data/single_turn_single_image_example.json)
- [finetune/data_mix.py](finetune/data_mix.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune.sh](finetune/finetune.sh)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/ixc_utils.py](finetune/ixc_utils.py)
- [finetune/merge_peft_adapter.py](finetune/merge_peft_adapter.py)

</details>



This document provides technical instructions for finetuning the InternLM-XComposer-2.5 model on downstream tasks. It covers data preparation, finetuning approaches (full-parameter and LoRA), and implementation details. For information about optimizing inference with the finetuned models, see [Inference Optimization](#4.2).

## Environment Requirements

The finetuning scripts require the following environment:

```
torch==2.0.1
transformers==4.33.2
peft==0.8.2
deepspeed==0.12.3
```

Sources: [finetune/README.md:11-18]()

## Data Preparation

Finetuning data must follow a specific JSON format with three possible variations:

1. Text-only conversations (no images)
2. Single-turn, single-image conversations
3. Multi-turn, multi-image conversations

### Data Format

```mermaid
graph TD
    A["JSON_Data_Format"] --> B["List_of_Conversation_Objects"]
    B --> C1["Conversation_Object"]
    C1 --> D1["id: integer"]
    C1 --> D2["conversations: array"]
    C1 --> D3["image: string or array (optional)"]
    
    D2 --> E1["Message 1: {from: 'human', value: 'Q'}"]
    D2 --> E2["Message 2: {from: 'bot', value: 'A'}"]
    
    subgraph "Image_Format_Examples"
        F1["Single Image: 'path/to/image.jpg'"]
        F2["Multiple Images: ['path1.jpg', 'path2.jpg']"]
    end
    
    D3 --> F1
    D3 --> F2
```

For multi-image conversations, use the placeholder `Image x <ImageHere>;` in the instruction text to specify image order and position, where x starts counting from 1.

After preparing the JSON files, create a text file (e.g., `data.txt`) listing all JSON files with sample counts:

```
<json_file_path> <sample_number_in_thousands>
```

Example:
```
data/only_text_example.json 0.02
data/single_turn_single_image_example.json 0.01
data/multi_turn_multi_images_example.json 0.01
```

This configures the system to sample 20 samples from the first file, and 10 samples each from the second and third files per epoch (either upsampling or downsampling as needed).

Sources: [finetune/README.md:23-97](), [finetune/data.txt:1-4]()

## Finetuning Approaches

InternLM-XComposer-2.5 supports two finetuning approaches:

### Full-Parameter Finetuning

Full-parameter finetuning updates all model parameters during training, providing optimal performance at the cost of higher computational requirements.

To launch full-parameter finetuning:
```
sh finetune.sh
```

Sources: [finetune/README.md:99-105](), [finetune/finetune.sh:1-51]()

### LoRA Finetuning

LoRA (Low-Rank Adaptation) finetuning updates only a small subset of parameters, significantly reducing memory requirements while maintaining reasonable performance.

To launch LoRA finetuning:
```
sh finetune_lora.sh
```

After training, you can either:

1. Load the LoRA adapter directly:
```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,
    device_map="auto",
    trust_remote_code=True
).eval()
```

2. Merge the adapter with the base model:
```
python3 merge_peft_adapter.py \
    --adapter_model_name=path_to_adapter \
    --base_model_name=path_to_base_model \
    --output_name=path_to_output_name
```

Sources: [finetune/README.md:107-135](), [finetune/finetune_lora.sh:1-51](), [finetune/merge_peft_adapter.py:1-46]()

## Data Processing Architecture

The data processing pipeline is implemented in `data_mix.py` and handles both text-only and multimodal data formats.

```mermaid
graph TD
    A["Training_Data_JSON_Files"] --> B["make_supervised_data_module"]
    B --> C["Mix_dataset"]
    
    C --> D1["datasets_text (text-only data)"]
    C --> D2["datasets_multi (image-text data)"]
    
    D1 --> E1["Sample_dataset (text)"]
    D2 --> E2["Sample_dataset (multimodal)"]
    
    E2 --> F["ImageProcessorHD"]
    F --> G["R560_HD18_Identity_transform"]
    
    E1 --> H1["text_input processing"]
    E2 --> H2["text_input + image processing"]
    
    H1 --> I["DataCollatorForSupervisedDataset"]
    H2 --> I
    
    I --> J["Trainer"]
```

The key components are:

- `Mix_dataset`: Manages multiple datasets with different formats (text-only and multimodal)
- `Sample_dataset`: Loads individual examples from raw data files
- `ImageProcessorHD`: Processes images using the `R560_HD18_Identity_transform` function
- `conv2text`: Converts conversation data to the format expected by the model

The system dynamically samples from text-only and multimodal datasets based on configured ratios.

Sources: [finetune/data_mix.py:10-192](), [finetune/ixc_utils.py:8-51](), [finetune/finetune.py:133-152]()

## Training Process

The training process is implemented in the `train()` function in `finetune.py`:

```mermaid
graph TD
    A["train()"] --> B["Parse Arguments"]
    B --> C["Load Model and Tokenizer"]
    
    C --> D{"use_lora?"}
    
    D -->|"Yes"| E1["Freeze Base Model Parameters"]
    E1 --> E2["Apply LoRA Config"]
    E2 --> E3["Initialize LoRA Adapter"]
    
    D -->|"No"| F1["Full Parameter Unfreezing"]
    
    E3 --> G["Make Supervised Data Module"]
    F1 --> G
    
    G --> H["Initialize Trainer"]
    H --> I["Start Training"]
    I --> J["Save Model"]
    
    subgraph "LoRA_Configuration"
        E2 --> K["lora_r=64, lora_alpha=64"]
        E2 --> L["Target Modules:
        attention.wqkv
        attention.wo
        feed_forward.w1/w2/w3"]
    end
```

The key steps are:
1. Parse arguments through `HfArgumentParser`
2. Load model and tokenizer via `AutoModelForCausalLM` and `AutoTokenizer`
3. Configure training based on approach:
   - For LoRA: freeze most parameters and apply LoRA configuration
   - For Full: unfreeze parameters except those explicitly frozen
4. Prepare data with `make_supervised_data_module`
5. Initialize and start `Trainer`
6. Save the model or adapter weights

Sources: [finetune/finetune.py:214-311](), [finetune/finetune.py:52-66]()

## Key Training Parameters

| Parameter | Description | Full-parameter | LoRA |
|-----------|-------------|----------------|------|
| `model_name_or_path` | Base model path | `internlm/internlm-xcomposer2d5-7b` | `internlm/internlm-xcomposer2d5-7b` |
| `fix_vit` | Freeze ViT encoder | `False` | `True` |
| `fix_sampler` | Freeze projection layer | `False` | `True` |
| `use_lora` | Enable LoRA fine-tuning | `False` | `True` |
| `hd_num` | Sub-image patches count | 18 | 18 |
| `max_length` | Maximum sequence length | 16384 | 16384 |
| `learning_rate` | Learning rate | 1e-5 | 5e-5 |
| `batch_size` | Global batch size | 2 | 2 |
| `gradient_accumulation_steps` | Gradient accumulation steps | 8 | 8 |

Sources: [finetune/README.md:137-148](), [finetune/finetune.sh:23-50](), [finetune/finetune_lora.sh:23-50]()

## Complete Finetuning Workflow

The complete workflow for finetuning InternLM-XComposer-2.5 is illustrated below:

```mermaid
graph TD
    A["Prepare_JSON_Data"] --> B["Create_data.txt"]
    B --> C["Configure_Training_Parameters"]
    
    C --> D{"Finetuning_Approach"}
    
    D -->|"Full-parameter"| E1["finetune.sh"]
    D -->|"LoRA"| E2["finetune_lora.sh"]
    
    E1 --> F1["torchrun + finetune.py + DeepSpeed"]
    E2 --> F1
    
    subgraph "finetune.py::train()"
        F1 --> G1["Load Model"]
        G1 --> G2["Load Data"]
        G2 --> G3["Configure Trainer"]
        G3 --> G4["Train"]
        G4 --> G5["Save Model"]
    end
    
    G5 -->|"Full-parameter"| H1["Complete Finetuned Model"]
    G5 -->|"LoRA"| H2["LoRA Adapter"]
    
    H2 --> I["Optional: merge_peft_adapter.py"]
    I --> J["Merged Model"]
```

To finetune:

1. Prepare training data following the specified JSON format
2. Create a data configuration file listing JSON paths and sample sizes
3. Choose between full-parameter or LoRA finetuning
4. Run the appropriate script (`finetune.sh` or `finetune_lora.sh`)
5. For LoRA, optionally merge the adapter with the base model using `merge_peft_adapter.py`

Sources: [finetune/README.md:96-135](), [finetune/finetune.py:214-311]()

---

# Page: Inference Optimization

# Inference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [example_code/4bit/README.md](example_code/4bit/README.md)
- [example_code/4bit/lmdeploy_chat.py](example_code/4bit/lmdeploy_chat.py)
- [example_code/4bit/lmdeploy_chat_4bit.py](example_code/4bit/lmdeploy_chat_4bit.py)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page covers various techniques for optimizing inference with InternLM-XComposer-2.5 models, enabling efficient deployment on different hardware configurations. We'll explore methods to reduce memory requirements, accelerate inference speed, and deploy models on hardware with limited resources.

## Overview of Optimization Methods

InternLM-XComposer-2.5 provides several approaches to optimize inference:

```mermaid
flowchart TD
    A["InternLM-XComposer-2.5 Inference Optimization"] --> B["Multi-GPU Inference"]
    A --> C["LMDeploy Integration"]
    A --> D["4-bit Quantization"]
    A --> E["Flash Attention"]
    
    B --> B1["accelerate Library"]
    B --> B2["Model Parallel Execution"]
    
    C --> C1["TurbomindEngine"]
    C --> C2["Pipeline API"]
    
    D --> D1["AWQ Quantization"]
    D --> D2["Memory Reduction: ~27%"]
    
    E --> E1["Optimized Attention Computation"]
    E --> E2["Memory Efficiency"]
```

Sources: [README.md:439-480]()

## Multi-GPU Inference

When a single GPU lacks sufficient memory for the entire model, you can distribute the model across multiple GPUs using the `accelerate` library.

```mermaid
flowchart TD
    A["InternLM-XComposer-2.5"] --> B["accelerate.infer_on_task()"]
    B --> C["GPU_0: Device(type='cuda', index=0)"]
    B --> D["GPU_1: Device(type='cuda', index=1)"]
    C --> E["model.layers[0:N]"]
    D --> F["model.layers[N:M]"]
    E & G --> G["chat(tokenizer, query, image)"]
    G --> H["response, history"]
```

To use multi-GPU inference:

1. Install the accelerate library:
   ```
   pip install accelerate
   ```

2. Run the chat example with multiple GPUs:
   ```
   python example_code/example_chat.py --num_gpus 2
   ```

According to the documentation, two NVIDIA 4090 GPUs are sufficient for deploying the InternLM-XComposer-2.5 demo.

Sources: [README.md:439-446]()

## LMDeploy Integration

LMDeploy is the recommended framework for InternLM-XComposer-2.5 inference optimization. It provides optimized execution through its TurbomindEngine and supports various acceleration techniques.

### Installation

Install LMDeploy using pip:
```
pip install lmdeploy
```

For CUDA 11.x environments, refer to the installation guide in the LMDeploy documentation.

Sources: [README.md:448-454](), [docs/install.md:32-35]()

### Offline Inference Pipeline

LMDeploy's pipeline API provides a straightforward way to run inference:

```python
from lmdeploy import pipeline
from lmdeploy.vl import load_image

pipe = pipeline('internlm/internlm-xcomposer2d5-7b')
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
print(response.text)
```

The pipeline handles all the necessary optimizations behind the scenes, including efficient memory management and execution.

Sources: [README.md:458-465]()

## 4-Bit Quantization

4-bit quantization significantly reduces memory requirements while maintaining model performance. LMDeploy provides AWQ (Activation-aware Weight Quantization) support for InternLM-XComposer-2.5.

```mermaid
flowchart LR
    A["internlm-xcomposer2d5-7b-4bit"] --> B["TurbomindEngineConfig(model_format='awq')"]
    B --> C["lmdeploy.pipeline()"]
    C --> D["23.21GB Memory Usage"]
    
    E["internlm-xcomposer2d5-7b"] --> F["TurbomindEngineConfig()"]
    F --> G["lmdeploy.pipeline()"]
    G --> H["31.81GB Memory Usage"]
```

### Memory Usage Comparison

The table below compares GPU memory usage between standard and 4-bit models:

| Model | GPU Memory (GB) |
|---------------|-----------------|
| internlm-xcomposer2d5-7b | 31.81 |
| internlm-xcomposer2d5-7b-4bit | 23.21 |

This represents approximately 27% memory reduction, which can be crucial for deployment on hardware with limited GPU memory.

### Using the 4-bit Model

```python
from lmdeploy import TurbomindEngineConfig, pipeline
from lmdeploy.vl import load_image

engine_config = TurbomindEngineConfig(model_format='awq')
pipe = pipeline('internlm/internlm-xcomposer2d5-7b-4bit', backend_config=engine_config)
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
print(response.text)
```

The key difference when using a 4-bit model is setting `model_format='awq'` in the TurbomindEngineConfig, which tells LMDeploy to use the AWQ quantization format.

Sources: [README.md:467-480](), [example_code/4bit/README.md:1-9](), [example_code/4bit/lmdeploy_chat_4bit.py:1-19]()

## Memory Optimization Techniques

### Flash Attention Integration

Flash-attention2 is strongly recommended for memory efficiency when running InternLM-XComposer models. It optimizes attention computation, reducing both memory usage and inference time.

Flash-attention2 uses a more efficient algorithm for computing attention that reduces the memory footprint by avoiding storing the full attention matrix. This is particularly important for long context lengths.

To install flash-attention2:
```
pip install flash-attn --no-build-isolation
```

For detailed installation instructions, refer to the Flash Attention repository.

Sources: [docs/install.md:26-30](), [README.md:181-182]()

### Cache Configuration

LMDeploy's TurbomindEngine allows configuring the cache size to balance between performance and memory usage. The `cache_max_entry_count` parameter controls the amount of memory allocated for KV caching:

```python
from lmdeploy import TurbomindEngineConfig, pipeline

engine_config = TurbomindEngineConfig(cache_max_entry_count=0.1)
pipe = pipeline('internlm/internlm-xcomposer2d5-7b', backend_config=engine_config)
```

In the benchmark examples, the cache was set to 0.1 to reduce memory usage and provide a fair comparison between different model configurations. Smaller values reduce memory usage but might affect performance for long conversations.

Sources: [example_code/4bit/lmdeploy_chat.py:9-10](), [example_code/4bit/lmdeploy_chat_4bit.py:9-10]()

## DeepSpeed Integration

For training optimization that can also benefit inference in some scenarios, InternLM-XComposer-2.5 supports DeepSpeed with ZeRO-2 optimization. This is configured through a JSON configuration file that defines parameters like:

- Precision settings (FP16/BF16)
- ZeRO optimization stage
- Gradient accumulation
- Gradient clipping

While primarily used for training, these optimizations can be leveraged in inference scenarios where the model needs to be fine-tuned or adapted.

Sources: [finetune/ds_config_zero2.json:1-34]()

## Optimization Strategy Selection

When choosing an optimization strategy, consider the following factors:

1. **Available Hardware**:
   - Single powerful GPU → Standard inference with Flash Attention
   - Multiple smaller GPUs → Multi-GPU inference with accelerate
   - Limited GPU memory → 4-bit quantization

2. **Performance Requirements**:
   - Latency-sensitive applications → LMDeploy with optimized cache settings
   - Batch processing → Standard pipeline with larger batch sizes

3. **Deployment Environment**:
   - Edge or consumer devices → 4-bit quantization
   - Server environments → Multi-GPU or standard inference

The optimization techniques can be combined for maximum efficiency. For example, you can use 4-bit quantization with multi-GPU inference for extremely large models.

Sources: [README.md:439-480]()

## Future Optimization Directions

The InternLM-XComposer team is actively working on additional optimization techniques, including:

- Integration with more efficient attention mechanisms
- Support for 2-bit and 3-bit quantization
- Optimized inference for specific hardware accelerators
- Pruning techniques to reduce model size

These optimizations will be made available in future releases of the framework.

---

# Page: Interactive Demos

# Interactive Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md)
- [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/webdemo.py](InternLM-XComposer-2.5-OmniLive/online_demo_gradio/webdemo.py)
- [demo_asset/assets/UI_en.png](demo_asset/assets/UI_en.png)
- [demo_asset/assets/css_html_js.py](demo_asset/assets/css_html_js.py)
- [demo_asset/assets/image_edit1.png](demo_asset/assets/image_edit1.png)
- [demo_asset/assets/image_edit2.png](demo_asset/assets/image_edit2.png)
- [demo_asset/assets/input.png](demo_asset/assets/input.png)
- [demo_asset/assets/text_edit1.png](demo_asset/assets/text_edit1.png)
- [demo_asset/assets/text_edit2.png](demo_asset/assets/text_edit2.png)
- [demo_asset/conversation.py](demo_asset/conversation.py)
- [demo_asset/demo.md](demo_asset/demo.md)
- [demo_asset/download.py](demo_asset/download.py)
- [demo_asset/gradio_patch.py](demo_asset/gradio_patch.py)
- [demo_asset/serve_utils.py](demo_asset/serve_utils.py)
- [examples/gradio_demo_gaokaozuowen.py](examples/gradio_demo_gaokaozuowen.py)

</details>



This page documents the interactive demos available in the InternLM-XComposer repository. These demos provide user-friendly interfaces for interacting with the InternLM-XComposer models, allowing users to experience the model's capabilities in text generation, multimodal understanding, and content creation. For information about inference optimization techniques, see [Inference Optimization](#4.2).

## Demo Overview

InternLM-XComposer provides several interactive demos implemented using the Gradio framework. These demos showcase different capabilities of the model:

1. **Chat Demo**: A general-purpose multimodal chat interface
2. **Essay Writing Demo**: Specialized for creating essays based on prompts
3. **OmniLive Demo**: Advanced demo supporting real-time streaming audio/video processing
4. **Static Web Demo**: A simplified web interface for multimodal interaction

```mermaid
flowchart TD
    subgraph "InternLM-XComposer Demos"
        Chat["Chat Demo"]
        Essay["Essay Writing Demo"]
        OmniLive["OmniLive Demo"]
        Web["Static Web Demo"]
    end
    
    User([User]) <--> Chat & Essay & OmniLive & Web
    
    Chat --> Features1["- Text & image input
                      - Conversation history
                      - Streaming responses"]
                      
    Essay --> Features2["- Essay prompt input
                        - Outline generation
                        - Full essay composition"]
                        
    OmniLive --> Features3["- Video/audio streaming
                          - Real-time processing
                          - Speech recognition/synthesis"]
                          
    Web --> Features4["- Simplified interface
                      - Static image processing
                      - Text generation"]
```

Sources: [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md](), [examples/gradio_demo_gaokaozuowen.py](), [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/webdemo.py](), [demo_asset/demo.md]()

## Common Components

All demos share several common components that provide the foundation for user interaction with the model.

### Conversation Management

The `Conversation` class in `demo_asset/conversation.py` handles conversation history, formatting for the model, and display in the UI. It supports different separator styles and processes both text and image inputs.

```mermaid
classDiagram
    class Conversation {
        +String system
        +List roles
        +List messages
        +Int offset
        +SeparatorStyle sep_style
        +String sep
        +String sep2
        +Boolean single
        +get_prompt()
        +append_message(role, message)
        +to_gradio_chatbot()
        +copy()
    }
    
    class SeparatorStyle {
        SINGLE
        TWO
        7132
        raw
        intern2
    }
    
    Conversation --> SeparatorStyle: uses
```

Sources: [demo_asset/conversation.py:18-158]()

### Stream Handling

For streaming responses, the demos use utility classes that enable real-time output of model generations:

```mermaid
classDiagram
    class Stream {
        +callback_func
        +__call__(input_ids, scores)
    }
    
    class Iteratorize {
        +mfunc
        +c_callback
        +kwargs
        +queue
        +__iter__()
        +__next__()
        +__enter__()
        +__exit__()
    }
    
    Stream --> "used by" Iteratorize
```

Sources: [demo_asset/serve_utils.py:32-95]()

## Chat Demo

The chat demo is a fundamental interface that allows users to interact with the model through text and image inputs. It supports conversation history and streaming text output.

### Architecture

```mermaid
flowchart TD
    subgraph "Chat Demo Architecture"
        UI["Gradio UI Components"]
        ConvMgr["Conversation Manager"]
        ModelInf["Model Inference"]
        Stream["Stream Handler"]
        
        UI <--> ConvMgr
        ConvMgr --> ModelInf
        ModelInf --> Stream
        Stream --> UI
    end
    
    UI --> UIComponents["- Chatbot component
                        - Text input
                        - Image upload
                        - Parameter controls"]
                        
    ConvMgr --> ConvFunctions["- Message formatting
                              - History tracking
                              - Image processing"]
                              
    ModelInf --> ModelFunctions["- Text generation
                                - Multimodal understanding
                                - Parameter application"]
                                
    Stream --> StreamFunctions["- Token streaming
                              - Callback handling
                              - Progressive display"]
```

Sources: [demo_asset/conversation.py](), [demo_asset/serve_utils.py]()

### Implementation Details

The chat demo uses the `Conversation` class to format inputs properly before sending them to the model. It processes images using a specialized `ImageProcessor` and handles streaming responses through the `Iteratorize` and `Stream` classes.

Key components:
- `CONV_VISION_INTERN2` - A conversation template specific to InternLM-XComposer visual conversation
- `ImageProcessor` - Handles image resizing and normalization
- `StoppingCriteriaSub` - Controls when generation should stop

Sources: [demo_asset/conversation.py:196-203](), [examples/gradio_demo_gaokaozuowen.py:71-87]()

## Essay Writing Demo

The Essay Writing Demo (`gradio_demo_gaokaozuowen.py`) provides an interface specifically designed for composing structured essays based on given prompts. It implements a two-stage generation process that first creates an outline and then expands it into a complete essay.

### Architecture and Implementation

```mermaid
flowchart TD
    subgraph "Essay Demo Components"
        DemoUI["Demo_UI class"]
        GradioUI["Gradio Interface"]
        
        DemoUI <--> GradioUI
        DemoUI <--> Model["InternLM-XComposer Model"]
    end
    
    GradioUI --> UIElements["- Instruction input
                           - Outline display
                           - Essay output
                           - Parameter controls"]
                           
    DemoUI --> Methods["- text2instruction()
                        - generate()
                        - generate_article()
                        - generate_with_emb()
                        - generate_with_streaming()"]
```

The demo implements a `Demo_UI` class that handles:
1. Converting user instructions to proper model prompts
2. Processing generation parameters (beam size, repetition penalty, etc.)
3. Streaming response generation
4. Managing the two-stage essay writing process

Key functions:
- `text2instruction()` - Formats the user input into a model prompt
- `generate_article()` - Triggers both outline and essay generation
- `generate_with_streaming()` - Enables real-time output display

Sources: [examples/gradio_demo_gaokaozuowen.py:89-262]()

### User Interface

The Essay Writing Demo uses a clean interface with:
- Essay title/prompt input area
- Parameter controls (seed, beam size, etc.)
- Outline display area
- Final essay output area
- Example prompts (e.g., national college entrance exam topics)

Sources: [examples/gradio_demo_gaokaozuowen.py:274-338]()

## OmniLive Demo

The OmniLive Demo is an advanced interface that supports streaming audio and video processing, enabling real-time interaction with the model through multiple modalities.

### Architecture

```mermaid
flowchart TB
    subgraph "OmniLive Demo Architecture"
        FE["Frontend (Gradio)"]
        BE["Backend Services"]
        
        FE <--> BE
        
        BE --> BE_VS["backend_vs.py
                      (Video Service)"]
        BE --> BE_LLM["backend_llm.py
                       (MLLM Service)"]
        BE --> BE_MAIN["backend.py
                        (ASR/TTS Service)"]
    end
    
    BE_VS --> VideoFunctions["- Video processing
                             - Memory construction
                             - Memory retrieval"]
                             
    BE_LLM --> LLMFunctions["- Multimodal understanding
                            - Response generation"]
                            
    BE_MAIN --> ASRTTSFunctions["- Speech recognition
                                - Text-to-speech conversion"]
                                
    FE --> FrontendFunctions["- Video/audio streaming
                             - VAD segmentation
                             - Backend communication"]
```

Sources: [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:10-38]()

### Deployment and Usage

The OmniLive demo requires launching both backend and frontend components:

1. **Backend**:
   ```shell
   sh backend.sh
   ```
   
   This launches three services:
   - `backend_vs.py` - Video service for processing video data
   - `backend_llm.py` - LLM service using InternLM-XComposer-2.5
   - `backend.py` - ASR/TTS service for audio processing

2. **Frontend**:
   ```shell
   python frontend.py --backend_ip 0.0.0.0
   ```

Usage flow:
1. Click "Push Video" to start video stream
2. Wait for video snapshot to display
3. Click "Record Audio" to start the chat
4. Interact with the model in real-time

Sources: [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/README.md:11-42]()

## Static Web Demo

The Static Web Demo provides a simplified web interface that supports multimodal interaction without streaming capabilities. It's implemented in `webdemo.py` and offers a more lightweight alternative to the OmniLive demo.

### Implementation

```mermaid
flowchart TD
    subgraph "Web Demo Architecture"
        UI["Gradio UI"]
        Pipeline["LMDeploy Pipeline"]
        AudioEngine["Audio Engine (PtEngine)"]
        TTS["Text-to-Speech (TTS)"]
        
        UI <--> Pipeline
        UI <--> AudioEngine
        UI <--> TTS
    end
    
    UI --> UIComponents["- Chatbot
                        - Text input
                        - File upload
                        - Video recording
                        - Audio recording"]
                        
    Pipeline --> PipelineFunctions["- Model initialization
                                   - Inference
                                   - Response formatting"]
                                   
    AudioEngine --> AudioFunctions["- Audio understanding
                                   - Speech recognition
                                   - Audio classification"]
                                   
    TTS --> TTSFunctions["- Response voicing
                         - Audio output"]
```

Key components:
- `pipe` - LMDeploy pipeline for model inference
- `engine` - Audio engine for speech processing
- `t2s_model` - Text-to-speech model for audio responses

The demo implements several input handling functions:
- `add_text()` - Processes text input
- `add_file()` - Handles file uploads
- `add_audio()` - Processes audio input
- `add_video()` - Manages video recordings

Sources: [InternLM-XComposer-2.5-OmniLive/online_demo_gradio/webdemo.py:144-429]()

## User Interface Guide

The demo UIs offer several interaction patterns and features:

### Input Methods

1. **Text Input**: Enter instructions or prompts in the text box
2. **Image Upload**: Upload images to supplement text input
3. **Video Recording**: Record video for real-time processing
4. **Audio Recording**: Record or upload audio for analysis

### Content Editing Features

The demos support editing generated content:

1. **Paragraph Editing**:
   - Rewrite paragraphs
   - Expand content
   - Abbreviate text
   - Insert new paragraphs

2. **Image Editing**:
   - View image captions
   - Search for alternative images
   - Replace images in content
   - Remove images

### Output and Saving

- **Streaming Output**: See responses appear in real-time
- **Audio Responses**: Listen to synthesized speech responses
- **Save Article**: Export the final content as a document

Sources: [demo_asset/demo.md:5-59]()

## Summary

The interactive demos provide user-friendly interfaces to experience InternLM-XComposer's capabilities. These range from basic chat interfaces to advanced streaming multimodal applications. The demos leverage the Gradio framework for creating intuitive UIs and implement various utilities for managing conversations, processing inputs, and handling outputs.

For advanced deployment scenarios or performance optimization techniques, see [Inference Optimization](#4.2).

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/4k.png](assets/4k.png)
- [assets/Benchmark_radar.png](assets/Benchmark_radar.png)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [evaluation/README.md](evaluation/README.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page documents the comprehensive evaluation methodology for InternLM-XComposer-2.5, covering the benchmarks used to assess the model's multimodal capabilities, performance results, and procedures for running evaluations. For information about specific model capabilities, see [Model Architecture](#2).

## Evaluation Overview

InternLM-XComposer-2.5 is evaluated on 28 diverse multimodal benchmarks spanning image understanding, video comprehension, document analysis, and structured data interpretation. The evaluation framework is designed to thoroughly assess the model's performance across various types of visual and multimodal content.

```mermaid
flowchart TD
    A["InternLM-XComposer-2.5 Evaluation Framework"] --> B["Image Understanding"]
    A --> C["Video Understanding"]
    A --> D["Document/Structural Understanding"]
    A --> E["General Visual QA"]
    
    B --> B1["General Perception"]
    B --> B2["Multi-Image Dialog"]
    B --> B3["Visual Reasoning"]
    
    B1 --> B1a["MMBench/MMBench-CN"]
    B1 --> B1b["SEED-Bench"]
    B1 --> B1c["MME"]
    
    B2 --> B2a["MMDU"]
    B2 --> B2b["MMStar"]
    
    B3 --> B3a["MM-Vet"]
    B3 --> B3b["MathVista/MMMU"]
    B3 --> B3c["HallusionBench"]
    
    C --> C1["Action Recognition (MVBench)"]
    C --> C2["Temporal Reasoning (TempCompass)"]
    C --> C3["Video QA (MLVU/Video-MME)"]
    
    D --> D1["Document QA (DocVQA/InfoVQA)"]
    D --> D2["Chart Understanding (ChartQA)"]
    D --> D3["Table Understanding (WTQ/TabFact)"]
    D --> D4["OCR Tasks (TextVQA/OCRBench)"]
    
    E --> E1["VLMEvalKit Integration"]
    E --> E2["Custom Evaluation Scripts"]
```

Sources: [README.md:141-145]()

## Benchmark Categories

### Image Understanding Benchmarks

These benchmarks evaluate the model's ability to comprehend static images, including multi-image dialog and reasoning capabilities:

| Benchmark | Description | Type |
|-----------|-------------|------|
| MMDU | Multi-turn Multi-Image Dialog Understanding | Multi-image Dialog |
| MMStar | Multi-modal benchmark for conversational AI | Multi-image Dialog |
| MMBench/MMBench-CN | Foundational vision-language benchmark | General Perception |
| SEED-Bench | Structured evaluation for visual understanding | General Perception |
| MME | Multimodal evaluation suite | General Perception |
| MM-Vet | Visual expert thinking | Reasoning |
| MathVista | Mathematical reasoning with visual inputs | Reasoning |
| MMMU | Massive Multi-discipline Multimodal Understanding | Reasoning |
| AI2D | Diagram understanding | Reasoning |
| HallusionBench | Evaluates visual hallucination | Reasoning |
| RealWorldQA | Real-world question-answering | General |
| Design2Code | Converting visual designs to code | Application |

Sources: [README.md:143]()

### Video Understanding Benchmarks

These benchmarks assess the model's ability to comprehend dynamic video content, including temporal relationships and action recognition:

```mermaid
graph TD
    A["Video Understanding Benchmarks"] --> B["MVBench"]
    A --> C["MLVU"]
    A --> D["Video-MME"]
    A --> E["MMBench-Video"]
    A --> F["TempCompass"]
    
    B["MVBench"] --> B1["Action Recognition"]
    B --> B2["Video-based QA"]
    
    C["MLVU"] --> C1["Multi-domain Video Understanding"]
    
    D["Video-MME"] --> D1["Video Extension of MME Benchmark"]
    
    E["MMBench-Video"] --> E1["Video Extension of MMBench"]
    
    F["TempCompass"] --> F1["Temporal Reasoning"]
```

Sources: [README.md:144](), [projects/ShareGPT4Video/README.md:16-17]()

### Document and Structural Understanding Benchmarks

These benchmarks evaluate the model's ability to extract and reason about information from structured documents, charts, and tables:

| Benchmark | Description | Key Capability Tested |
|-----------|-------------|----------------------|
| DocVQA | Document Visual Question Answering | Document text understanding |
| Infographics VQA | Question answering on infographics | Visual+textual information extraction |
| TextVQA | Question answering requiring text recognition | OCR integration |
| ChartQA | Question answering on charts | Chart interpretation |
| OCRBench | Optical Character Recognition evaluation | Text recognition in images |
| DeepForm | Understanding structured documents | Form comprehension |
| WTQ | WikiTableQuestions | Table reasoning |
| VisualMRC | Visual Machine Reading Comprehension | Document comprehension |
| TabFact | Table fact verification | Tabular fact checking |

Sources: [README.md:143]()

## Performance Results

InternLM-XComposer-2.5 demonstrates strong performance across various benchmarks, often outperforming previous state-of-the-art open-source models and competing with closed-source alternatives like GPT-4V and Gemini Pro.

### Performance on Video and Structural Understanding Tasks

| Model | MVBench | MLVU | MME-Video | MMBench-Video | TempCompass | DocVQA | ChartVQA | InfoVQA | TextVQA | OCRBench | DeepForm | WTQ | VisualMRC | TabFact |
|-------|---------|------|-----------|---------------|-------------|--------|----------|---------|----------|----------|----------|-----|-----------|---------|
| Previous SOTA | 60.4 | 50.4 | 59.0 | 42.0 | 52.9 | 90.9 | 83.8 | 72.5 | 80.6 | 77.6 | 68.8 | 40.6 | 246.4 | 80.2 |
| GPT-4V | 43.5 | 49.2 | 59.9 | 56.0 | --- | 88.4 | 78.5 | 75.1 | 78.0 | 51.6 | --- | --- | --- | --- |
| Gemini-Pro | --- | --- | 75.0 | 49.3 | 67.1 | 88.1 | 74.1 | 75.2 | 74.6 | 68.0 | --- | --- | --- | --- |
| InternLM-XComposer-2.5 | 69.1 | 58.8 | 55.8 | 46.9 | 67.1 | 90.9 | 82.2 | 69.9 | 78.2 | 69.0 | 71.2 | 53.6 | 307.5 | 85.2 |

Key performance highlights include:
- Superior video understanding on MVBench (69.1 vs 60.4 previous SOTA)
- State-of-the-art document understanding on DocVQA (90.9) and TabFact (85.2)
- Significant improvement on table-based tasks like WTQ (53.6 vs 40.6 previous SOTA)
- Exceptional performance on VisualMRC (307.5 vs 246.4 previous SOTA)

For a complete visual comparison of performance across all benchmarks, refer to the benchmark radar chart in the repository assets.

Sources: [README.md:148-157](), [assets/Benchmark_radar.png]()

## Evaluation Tools and Methods

### VLMEvalKit Integration

The evaluation of InternLM-XComposer-2.5 on general visual QA tasks utilizes [VLMEvalKit](https://github.com/open-compass/VLMEvalKit), a standardized framework that ensures consistent evaluation across different benchmarks.

```mermaid
sequenceDiagram
    participant User as "Evaluator"
    participant VLMEvalKit as "VLMEvalKit"
    participant Model as "InternLM-XComposer-2.5"
    participant Dataset as "Benchmark Dataset"
    participant Results as "Evaluation Results"
    
    User ->> VLMEvalKit: Configure evaluation parameters
    VLMEvalKit ->> Dataset: Load benchmark samples
    Dataset -->> VLMEvalKit: Provide test images & questions
    
    loop For each sample
        VLMEvalKit ->> Model: Send image & question
        Model -->> VLMEvalKit: Return prediction
        VLMEvalKit ->> VLMEvalKit: Compare with ground truth
    end
    
    VLMEvalKit ->> Results: Compile metrics
    Results -->> User: Present performance statistics
```

Sources: [evaluation/README.md:9-11]()

### Specialized Evaluation Pipelines

For specific benchmark categories, InternLM-XComposer-2.5 employs specialized evaluation pipelines:

1. **Video Evaluation**: A dedicated pipeline for evaluating video understanding capabilities across benchmarks like MVBench, MLVU, and TempCompass (coming soon)

2. **High-Resolution Evaluation**: Specialized evaluation methods for testing the model's ability to process high-resolution images, particularly for document and chart understanding benchmarks (coming soon)

3. **Multi-Image Dialog Evaluation**: Custom evaluation procedures for assessing performance on multi-turn, multi-image dialog benchmarks like MMDU

Sources: [evaluation/README.md:3-7]()

## Running Evaluations

To evaluate InternLM-XComposer-2.5 on the supported benchmarks, follow these general steps:

### Using VLMEvalKit for General Visual QA

For general visual QA benchmarks (MMBench, SEED-Bench, etc.), follow these steps:

1. Set up VLMEvalKit according to its documentation
2. Configure the model connection settings for InternLM-XComposer-2.5
3. Select the target benchmark and run the evaluation

Example configuration (conceptual):
```python
# VLMEvalKit configuration for InternLM-XComposer-2.5 (example)
config = {
    "model_name": "internlm-xcomposer2d5-7b",
    "benchmark": "MMBench",
    "batch_size": 1,
    "output_dir": "./eval_results"
}
```

### Running Specific Benchmark Evaluations

For specific benchmark evaluations, consult the evaluation directory:

```
evaluation/
  ├── README.md
  └── (Additional scripts and configurations)
```

Detailed instructions for running benchmark-specific evaluations are expected in future updates to the evaluation documentation.

Sources: [evaluation/README.md:9-11]()

## Evaluation Infrastructure Requirements

The evaluation of InternLM-XComposer-2.5 has different hardware requirements depending on the benchmark:

- **Basic Visual QA**: Requires at least one GPU with 24GB VRAM
- **Video Evaluation**: May require multiple GPUs or higher VRAM for processing video frames
- **High-Resolution Document Evaluation**: Benefits from GPUs with larger VRAM (32GB+) for processing high-resolution images

For running with limited GPU resources, consider using the 4-bit quantized model version which reduces memory requirements while maintaining reasonable performance.

```mermaid
graph TD
    A["Evaluation Hardware Setup"] --> B["Single GPU (24GB+)"]
    A --> C["Multi-GPU Configuration"]
    A --> D["4-bit Quantization"]
    
    B --> B1["For basic image benchmarks"]
    C --> C1["For video & high-resolution evaluations"]
    D --> D1["For resource-constrained setups"]
    
    B1 --> B1a["MMBench, MME, etc."]
    C1 --> C1a["MVBench, DocVQA, ChartQA"]
    D1 --> D1a["23.21GB vs 31.81GB memory usage"]
```

Sources: [README.md:175-176](), [docs/install.md:25-30]()

---

# Page: Audio Evaluation

# Audio Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/cn_tn.py](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/cn_tn.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/data/librispeech_eval.jsonl](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/data/librispeech_eval.jsonl)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/data/wenet_test_meeting.jsonl](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/data/wenet_test_meeting.jsonl)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/data/wenet_test_net.jsonl](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/data/wenet_test_net.jsonl)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/eval.sh](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/eval.sh)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/evaluate_asr.py](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/evaluate_asr.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/evaluate_tokenizer.py](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/evaluate_tokenizer.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/whisper_normalizer/basic.py](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/whisper_normalizer/basic.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/whisper_normalizer/english.json](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/whisper_normalizer/english.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/whisper_normalizer/english.py](InternLM-XComposer-2.5-OmniLive/benchmarks/eval_audio/whisper_normalizer/english.py)

</details>



This document covers the audio evaluation system used to assess the speech recognition capabilities of the InternLM-XComposer-2.5-OmniLive model. The system evaluates Automatic Speech Recognition (ASR) performance by measuring Word Error Rate (WER) across multiple datasets in both English and Chinese languages. For information about visual evaluation metrics and benchmarks, see [Visual Evaluation](#5.2).

## Overview of the Audio Evaluation System

The audio evaluation system is designed to measure how accurately the InternLM-XComposer model can transcribe spoken language. It processes audio files through the model, compares the generated transcripts against reference transcripts, and calculates Word Error Rate (WER) as the primary metric.

```mermaid
flowchart TD
    subgraph "Audio Evaluation Process"
        A["Audio Datasets"] --> B["Model Inference"]
        B --> C["Text Normalization"]
        C --> D["Tokenization"]
        D --> E["WER Calculation"]
        E --> F["Results Analysis"]
    end
    
    subgraph "Supported Languages"
        L1["English"] -.-> A
        L2["Chinese"] -.-> A
    end
    
    subgraph "Evaluation Datasets"
        D1["LibriSpeech"] -.-> L1
        D2["WeNet Test Meeting"] -.-> L2
        D3["WeNet Test Net"] -.-> L2
    end
```

Sources: [evaluate_asr.py](), [eval.sh]()

## Evaluation Components

### Datasets and Data Handling

The evaluation uses three main datasets to test speech recognition performance across different languages and contexts:

| Dataset | Language | Description | Size | Source |
|---------|----------|-------------|------|--------|
| LibriSpeech | English | Clean, read speech from audiobooks | ~5 hours | librispeech_eval.jsonl |
| WeNet Test Meeting | Chinese | Meeting speech with multiple speakers | ~2 hours | wenet_test_meeting.jsonl |
| WeNet Test Net | Chinese | Internet-sourced speech recordings | ~3 hours | wenet_test_net.jsonl |

Each dataset is structured as a JSON list with the following fields:
- `audio`: Path to the audio file
- `gt`: Ground truth transcription
- `source`: Dataset identifier
- `prompt`: Input prompt for the model

The `AudioDataset` class handles loading and preprocessing these datasets:

```mermaid
classDiagram
    class AudioDataset {
        +data_root
        +datas
        +__init__(ds)
        +__len__()
        +__getitem__(idx)
    }
    
    class InferenceSampler {
        +_size
        +_rank
        +_world_size
        +_local_indices
        +__init__(size)
        +__iter__()
        +__len__()
    }
    
    AudioDataset -- InferenceSampler: used with
```

Sources: [evaluate_asr.py:44-77](), [evaluate_asr.py:98-123]()

### Text Normalization

Text normalization is a critical step in the evaluation process to ensure fair comparison between reference and model-generated transcriptions. The system employs language-specific normalizers:

```mermaid
flowchart TD
    subgraph "Text Normalization"
        direction LR
        A["Generated/Reference Text"] --> B{"Language Detection"}
        B -->|"English"| C["EnglishTextNormalizer"]
        B -->|"Chinese"| D["ChineseTextNormalizer (TextNorm)"]
        B -->|"Other"| E["BasicTextNormalizer"]
        
        C --> F["Normalized Text"]
        D --> F
        E --> F
    end
    
    subgraph "English Normalization Features"
        EN1["Remove punctuation"]
        EN2["Standardize spellings"]
        EN3["Convert numbers to text"]
        EN4["Remove filler words"]
        EN5["Handle contractions"]
    end
    
    subgraph "Chinese Normalization Features"
        CN1["Character conversion"]
        CN2["Punctuation handling"]
        CN3["Number normalization"]
        CN4["Remove erhua sounds"]
    end
    
    C --- EN1
    C --- EN2
    C --- EN3
    C --- EN4
    C --- EN5
    
    D --- CN1
    D --- CN2
    D --- CN3
    D --- CN4
```

Sources: [whisper_normalizer/english.py](), [cn_tn.py](), [whisper_normalizer/basic.py](), [evaluate_asr.py:18-29]()

### Tokenization and Metric Calculation

After normalization, the text is tokenized for fair comparison, and Word Error Rate (WER) is calculated:

```mermaid
flowchart LR
    A["Normalized Text"] --> B["EvaluationTokenizer"]
    B --> C["Tokenized Text"]
    
    D["Reference Tokens"] --> E["Edit Distance Calculation"]
    F["Hypothesis Tokens"] --> E
    
    E --> G["Word Error Rate (WER)"]
    
    subgraph "EvaluationTokenizer Features"
        T1["sacreBLEU-based tokenization"]
        T2["Optional lowercase conversion"]
        T3["Optional punctuation removal"]
        T4["Optional character tokenization"]
    end
    
    B --- T1
    B --- T2
    B --- T3
    B --- T4
```

The WER calculation uses the `editdistance` library to compute the minimum edit distance between reference and hypothesis token sequences, normalized by the reference length.

Sources: [evaluate_tokenizer.py](), [evaluate_asr.py:135-171]()

## Implementation Details

### Audio Processing Pipeline

The complete audio evaluation pipeline involves multiple steps from audio loading to metric calculation:

```mermaid
flowchart TD
    A["Audio Files (.wav, .flac)"] --> B["Audio Processing via ffmpeg_read"]
    C["Model Input Text (Prompt)"] --> D["Processor"]
    B --> D
    
    D --> E["Qwen2AudioForConditionalGeneration"]
    E --> F["Generated Text"]
    
    G["Reference Text"] --> H["Text Normalization"]
    F --> H
    
    H --> I["Tokenization"]
    I --> J["WER Calculation"]
    
    K["Results JSON"] --> L["Final Report"]
```

Sources: [evaluate_asr.py:79-96](), [evaluate_asr.py:174-285]()

### Distributed Evaluation

The evaluation system supports distributed processing to speed up evaluation across multiple GPUs:

```mermaid
flowchart TD
    A["Main Process"] --> B["Initialize Distributed Group"]
    B --> C["Split Dataset Across Processes"]
    C --> D["Process Local Subset"]
    D --> E["Gather Results"]
    E --> F["Calculate Final Metrics"]
    
    subgraph "Per-Process Workflow"
        D1["Load Model Shard"]
        D2["Process Audio Batch"]
        D3["Generate Transcriptions"]
        D4["Store Local Results"]
        
        D1 --> D2 --> D3 --> D4
    end
    
    D --- D1
```

The `InferenceSampler` class handles proper dataset sharding across multiple processes, ensuring each GPU processes a different subset of the data.

Sources: [evaluate_asr.py:98-123](), [evaluate_asr.py:183-244]()

## Model Integration

The audio evaluation integrates with the InternLM-XComposer-2.5-OmniLive model using the Transformers library:

```mermaid
flowchart TD
    A["Transformers Library"] --> B["AutoProcessor"]
    A --> C["Qwen2AudioForConditionalGeneration"]
    
    B --> D["Input Processing"]
    C --> E["Model Inference"]
    
    D --> F["Formatted Inputs"]
    F --> E
    E --> G["Generated Transcriptions"]
    
    H["Dataset"] --> I["Audio Files"]
    I --> D
    H --> J["Reference Transcripts"]
    J --> K["WER Calculation"]
    G --> K
```

Sources: [evaluate_asr.py:194-198](), [evaluate_asr.py:218-222]()

## Running Audio Evaluations

The evaluation system can be run using the provided `eval.sh` script, which sets up the environment and launches the distributed evaluation:

```bash
export TOKENIZERS_PARALLELISM=False
ds=wenet_test_net  # or librispeech, wenet_test_meeting
checkpoint='internlm-xcomposer2d5-ol-7b/audio'
NPROC_PER_NODE=8

python -m torch.distributed.launch --use_env \
    --nproc_per_node ${NPROC_PER_NODE:-8} --nnodes 1 \
    evaluate_asr.py \
    --checkpoint $checkpoint \
    --dataset $ds \
    --batch-size 20 \
    --num-workers 4
```

The main script accepts the following parameters:
- `--checkpoint`: Path to the model checkpoint
- `--dataset`: Which dataset to evaluate
- `--batch-size`: Batch size for inference
- `--num-workers`: Number of data loading workers
- `--seed`: Random seed for reproducibility

Sources: [eval.sh](), [evaluate_asr.py:176-182]()

## Results and Analysis

The evaluation outputs a JSON file with detailed per-sample results and a summary of WER metrics grouped by source. Results are saved with a timestamp in the format `{dataset_name}_{timestamp}.json`.

For each source within a dataset, the system reports:
- Number of samples evaluated
- Word Error Rate (WER)

Lower WER values indicate better performance, with state-of-the-art systems typically achieving:
- English LibriSpeech: WER < 5%
- Chinese WeNet Test Meeting: WER < 15%
- Chinese WeNet Test Net: WER < 10%

Sources: [evaluate_asr.py:264-282]()

## Language-Specific Considerations

### English ASR Evaluation

For English ASR evaluation, the system applies:
- English-specific text normalization (contractions, spellings, numbers)
- Standard tokenization via sacreBLEU
- Word-level error rate calculation

### Chinese ASR Evaluation 

For Chinese ASR evaluation, the system applies:
- Chinese-specific text normalization (removing erhua sounds, handling special characters)
- Character-level tokenization
- Character Error Rate calculation (functionally equivalent to WER but at character level)

Sources: [whisper_normalizer/english.py](), [cn_tn.py](), [evaluate_asr.py:152-163]()

---

# Page: Visual Evaluation

# Visual Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/4k.png](assets/4k.png)
- [assets/Benchmark_radar.png](assets/Benchmark_radar.png)
- [evaluation/README.md](evaluation/README.md)
- [projects/ShareGPT4V/docs/Data.md](projects/ShareGPT4V/docs/Data.md)
- [projects/ShareGPT4V/docs/Evaluation.md](projects/ShareGPT4V/docs/Evaluation.md)

</details>



This document provides a comprehensive overview of the visual evaluation methods and benchmarks used in the InternLM-XComposer framework. It covers the evaluation process, supported benchmarks, and instructions for running evaluations to assess the model's visual understanding capabilities.

## Overview of Visual Evaluation Framework

InternLM-XComposer supports a broad range of visual evaluation benchmarks to thoroughly assess different aspects of multimodal capabilities, including visual question answering, high-resolution image understanding, and complex reasoning tasks.

```mermaid
graph TD
    A["InternLM-XComposer Visual Evaluation"] --> B["Evaluation Frameworks"]
    A --> C["Benchmark Categories"]
    A --> D["Evaluation Methodologies"]
    A --> E["Custom Evaluation"]
    
    B --> B1["VLMEvalKit Integration"]
    B --> B2["Model-specific Evaluation"]
    
    C --> C1["VQA Benchmarks"]
    C --> C2["High-Resolution Evaluation"]
    C --> C3["Video Benchmarks"]
    C --> C4["Multimodal Understanding"]
    
    C1 --> C1_1["VQAv2"]
    C1 --> C1_2["GQA"]
    C1 --> C1_3["VisWiz"]
    C1 --> C1_4["ScienceQA"]
    C1 --> C1_5["TextVQA"]
    
    C4 --> C4_1["MME"]
    C4 --> C4_2["MMBench"]
    C4 --> C4_3["LLaVA-Bench"]
    C4 --> C4_4["MM-Vet"]
    C4 --> C4_5["Q-Bench"]
    
    D --> D1["Greedy Decoding"]
    D --> D2["Benchmark-Specific Metrics"]
    
    E --> E1["Custom Dataset Conversion"]
    E --> E2["Evaluation Templates"]
```

Sources: [evaluation/README.md:1-12](), [projects/ShareGPT4V/docs/Evaluation.md:1-35]()

## Evaluation Methodology

### Inference Configuration

To ensure reproducibility and consistency with real-world usage, all evaluations in InternLM-XComposer follow these principles:

- **Greedy decoding**: All models are evaluated using greedy decoding rather than beam search
- **Real-time consistency**: The evaluation process mirrors the inference approach used in interactive demos
- **Standardized toolkits**: Wherever possible, official evaluation toolkits or servers are utilized for consistent measurement

### Evaluation Process Flow

The typical evaluation workflow follows these stages:

```mermaid
graph LR
    A["Prepare Data"] --> B["Run Evaluation Script"]
    B --> C["Generate Predictions"]
    C --> D["Compute Metrics"]
    D --> E["Analyze Results"]
    
    subgraph "Data Preparation"
    A1["Download Benchmark Data"] --> A2["Set Up Directory Structure"]
    A2 --> A3["Prepare Model Checkpoint"]
    A3 --> A
    end
    
    subgraph "Execution Options"
    B1["Single-GPU Inference"]
    B2["Multi-GPU Inference"] 
    B3["Slurm-based Inference"]
    B1 -.-> B
    B2 -.-> B
    B3 -.-> B
    end
    
    subgraph "Result Processing"
    C1["Raw Model Outputs"]
    C2["Processed Answers"]
    C1 --> C2
    C2 --> C
    end
    
    subgraph "Evaluation Methods"
    D1["Official Toolkit"]
    D2["Custom Evaluation Script"]
    D3["External Evaluation Server"]
    D1 -.-> D
    D2 -.-> D
    D3 -.-> D
    end
```

Sources: [projects/ShareGPT4V/docs/Evaluation.md:3-4]()

## Supported Benchmarks

The InternLM-XComposer, particularly through the ShareGPT4V project, supports evaluation on a diverse set of 12 visual benchmarks that test different visual processing capabilities:

| Benchmark Category | Benchmark Name | Focus Area |
|-------------------|----------------|------------|
| Visual QA | VQAv2 | General visual question answering |
| Visual QA | GQA | Compositional reasoning |
| Visual QA | VisWiz | Accessibility-focused visual questions |
| Visual QA | ScienceQA | Scientific reasoning with images |
| Visual QA | TextVQA | Text understanding in images |
| Multimodal Evaluation | MME | Comprehensive multimodal capabilities |
| Multimodal Evaluation | MMBench-EN | English multimodal benchmarking |
| Multimodal Evaluation | MMBench-CN | Chinese multimodal benchmarking |
| Multimodal Evaluation | SEED-Bench-Image | High-resolution image understanding |
| Multimodal Evaluation | LLaVA-Bench | In-the-wild visual conversational abilities |
| Multimodal Evaluation | MM-Vet | Multimodal veterinary evaluation toolkit |
| Multimodal Evaluation | Q-Bench | Quality assessment capabilities |

Sources: [projects/ShareGPT4V/docs/Evaluation.md:1-35](), [evaluation/README.md:3-10]()

## Custom Dataset Evaluation

InternLM-XComposer provides flexible mechanisms for evaluating models on custom datasets. This is done by converting the custom dataset to a compatible format and using the model_vqa.py script.

### Evaluation Templates

Depending on the type of evaluation task, different prompt templates are recommended:

#### 1. Short-answer Format (e.g., VQAv2, MME)
```
<question>
Answer the question using a single word or phrase.
```

#### 2. Multiple-choice Format (e.g., MMBench, SEED-Bench)
```
<question>
A. <option_1>
B. <option_2>
C. <option_3>
D. <option_4>
Answer with the option's letter from the given choices directly.
```

#### 3. Natural QA Format (e.g., LLaVA-Bench, MM-Vet)
```
<question>
```

```mermaid
graph TD
    A["model_vqa.py"] --> B["Evaluation Core"]
    C["Benchmark Datasets"] --> B
    D["Prompt Templates"] --> B
    E["Model Checkpoint"] --> B
    
    B --> F["Predictions"]
    F --> G["Metrics Calculation"]
    G --> H["Results"]
    
    subgraph "Evaluation Components"
    B1["Data Loading"]
    B2["Model Inference"]
    B3["Answer Processing"]
    B1 --> B
    B2 --> B
    B3 --> B
    end
    
    subgraph "Task Templates"
    D1["Short-answer (VQAv2, MME)"]
    D2["Multiple-choice (MMBench)"]
    D3["Natural QA (LLaVA-Bench)"]
    D1 --> D
    D2 --> D
    D3 --> D
    end
    
    subgraph "Benchmark Examples"
    C1["VQAv2"]
    C2["GQA"]
    C3["MMBench"]
    C4["Q-Bench"]
    C1 --> C
    C2 --> C
    C3 --> C
    C4 --> C
    end
```

Sources: [projects/ShareGPT4V/docs/Evaluation.md:7-34]()

## Evaluation Scripts and Resources

The repository provides comprehensive scripts for evaluating on all supported benchmarks. Before running evaluations, users need to download and set up the playground directory that contains required annotations, scripts, and prediction files.

### Required Setup

1. Download the [playground.zip](https://drive.google.com/file/d/1tdbFb1Q4WXvBzab2o0B6sVvDJY0lQGUp/view?usp=sharing) file
2. Extract it to `./projects/ShareGPT4V/playground`
3. Download benchmark-specific datasets following the instructions for each benchmark

### Running Evaluations

Each benchmark has dedicated scripts that can be run either on a single GPU or with multi-GPU configurations:

**Example for VQAv2:**
```shell
# Single node, multi-GPU inference
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 bash scripts/sharegpt4v/eval/vqav2.sh

# Slurm-based inference
srun -p Your_partition --gres gpu:8 bash scripts/sharegpt4v/eval/vqav2.sh
```

**Example for MME (single GPU):**
```shell
# Single node, single-GPU inference
CUDA_VISIBLE_DEVICES=0 bash scripts/sharegpt4v/eval/mme.sh

# Slurm-based inference
srun -p Your_partition --gres gpu:1 bash scripts/sharegpt4v/eval/mme.sh
```

The results from these evaluations can often be submitted to official evaluation servers for comparison with other models on public leaderboards.

Sources: [projects/ShareGPT4V/docs/Evaluation.md:36-204]()

## Future Evaluation Areas

According to the repository documentation, several additional evaluation areas are planned for future implementation:

1. **Video Benchmarks**: Comprehensive evaluation of video understanding capabilities
2. **High Resolution Evaluation**: Detailed assessment of ultra-high resolution image understanding

These upcoming evaluations will further extend the framework's ability to assess multimodal capabilities.

Sources: [evaluation/README.md:3-5]()

## Evaluation Integration in Framework

The visual evaluation components are integrated with the broader InternLM-XComposer framework as follows:

```mermaid
graph TD
    A["InternLM-XComposer Framework"] --> B["Core Model Components"]
    A --> C["Projects"]
    A --> D["Evaluation"]
    
    B --> B1["Vision Encoder"]
    B --> B2["Language Model"]
    
    C --> C1["ShareGPT4V"]
    C --> C2["Other Projects"]
    
    D --> D1["Visual Evaluation"]
    D --> D2["Audio Evaluation"]
    D --> D3["Text Evaluation"]
    
    D1 --> E1["VLMEvalKit Integration"]
    D1 --> E2["Custom Benchmarks"]
    D1 --> E3["Evaluation Scripts"]
    
    C1 --> F1["ShareGPT4V Evaluation"]
    F1 --> E2
    
    E2 --> G1["VQA Tasks"]
    E2 --> G2["Multimodal Tasks"]
    E2 --> G3["High-resolution Tasks"]
    
    E3 --> H1["Benchmark Scripts"]
    H1 --> H2["Result Processing"]
```

Sources: [evaluation/README.md:1-12](), [projects/ShareGPT4V/docs/Evaluation.md:1-35]()

## Conclusion

The visual evaluation system in InternLM-XComposer provides a comprehensive framework for assessing the model's capabilities across a wide range of visual understanding tasks. By supporting both standard benchmarks and custom evaluations, it enables thorough assessment of model performance and facilitates ongoing improvements to the underlying architecture. The evaluation results help identify strengths and weaknesses, guiding further development of the model's visual capabilities.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page provides guidelines and instructions for developers who want to contribute to the InternLM-XComposer repository. It covers environment setup, codebase understanding, contribution workflow, and best practices for development.

## Purpose and Scope

This document focuses on the technical aspects of contributing to the InternLM-XComposer codebase. For information about the model architecture, see [Model Architecture](#2), and for usage information, see [Usage and Deployment](#4).

## Development Environment Setup

### Prerequisites

- Python 3.8 or above
- CUDA 11.4 or above (recommended for GPU development)
- Git for version control

### Environment Setup Steps

1. **Clone the repository**

```bash
git clone https://github.com/InternLM/InternLM-XComposer.git
cd InternLM-XComposer
```

2. **Create and activate a conda environment**

```bash
conda create -n intern_clean python=3.9 -y
conda activate intern_clean
```

3. **Install PyTorch**

```bash
# For best compatibility:
pip install torch==2.0.1+cu117 torchvision==0.15.2+cu117 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu117
```

4. **Install required packages**

```bash
pip install transformers==4.33.2 timm==0.4.12 sentencepiece==0.1.99 gradio==4.13.0 markdown2==2.4.10 xlsxwriter==3.1.2 einops
```

5. **Install flash-attention2 (recommended)**

Flash-attention2 is strongly recommended to save GPU memory, especially when working with high-resolution images or videos.

6. **Install additional packages for specific development tasks**

```bash
# For 4-bit inference
pip install lmdeploy

# For fine-tuning
pip install deepspeed==0.12.3 peft==0.8.2
```

Sources: [docs/install.md:4-47](docs/install.md:4-47), [docs/install_CN.md:4-40](docs/install_CN.md:4-40)

## Repository Structure

Understanding the repository structure is crucial for effective development and contribution.

### Development Repository Structure

```mermaid
graph TD
    Root["Root Directory"] --> Finetune["finetune/"]
    Root --> Evaluation["evaluation/"]
    Root --> Projects["projects/"]
    Root --> ExampleCode["example_code/"]
    Root --> Docs["docs/"]
    
    Finetune --> Configs["Config Files (ds_config_zero2.json)"]
    Finetune --> Scripts["Training Scripts"]
    
    Evaluation --> Benchmarks["Benchmark Scripts"]
    Evaluation --> Metrics["Evaluation Metrics"]
    
    Projects --> ShareGPT4V["ShareGPT4V/"]
    Projects --> OmniLive["InternLM-XComposer-2.5-OmniLive/"]
    Projects --> DualFocus["DualFocus/"]
    
    ExampleCode --> Usage["Usage Examples"]
    ExampleCode --> FourBit["4bit/"]
    
    Docs --> Install["install.md"]
    Docs --> OtherDocs["Other Documentation"]
```

Sources: [README.md:125-140](README.md:125-140), [finetune/ds_config_zero2.json:1-34](finetune/ds_config_zero2.json:1-34)

## Contribution Workflow

### Contribution Process

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Setup["Set Up Environment"]
    Setup --> Branch["Create Feature Branch"]
    Branch --> Changes["Make Changes"]
    Changes --> Test["Run Tests"]
    Test --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    Issue["Report Issue"] -.-> Branch
```

### Step-by-Step Contribution Guide

1. **Fork the repository**
   - Fork the [InternLM-XComposer](https://github.com/InternLM/InternLM-XComposer) repository to your GitHub account.

2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/InternLM-XComposer.git
   cd InternLM-XComposer
   ```

3. **Set up upstream remote**
   ```bash
   git remote add upstream https://github.com/InternLM/InternLM-XComposer.git
   ```

4. **Create a new branch for your feature or bugfix**
   ```bash
   git checkout -b feature-name
   ```

5. **Make your changes**
   - Implement your feature or fix
   - Add or update tests as necessary
   - Update documentation if needed

6. **Commit your changes with clear commit messages**
   ```bash
   git add .
   git commit -m "Brief description of changes"
   ```

7. **Pull the latest changes from upstream**
   ```bash
   git pull upstream main
   ```

8. **Push your changes to your fork**
   ```bash
   git push origin feature-name
   ```

9. **Submit a pull request**
   - Go to the original repository
   - Click "New pull request"
   - Select your fork and branch
   - Add a detailed description of your changes

Sources: [README.md:22-23](README.md:22-23)

## Development Areas

Developers can contribute to multiple aspects of the InternLM-XComposer project. Understanding which areas you want to focus on will help you navigate the codebase more effectively.

### Development Areas Map

```mermaid
graph TD
    subgraph "Development Components"
        CoreModel["Core Model Development"] --> VisionEncoder["Vision Encoder (ViT)"]
        CoreModel --> LLMBackend["LLM Backend (7B Parameters)"]
        CoreModel --> ModelIntegration["Modality Integration"]
        
        Projects["Project Development"] --> ShareGPT4VDev["ShareGPT4V Development"]
        Projects --> OmniLiveDev["OmniLive Development"]
        Projects --> DualFocusDev["DualFocus Development"]
        
        Tools["Tool Development"] --> FinetuningTools["Finetuning Tools"]
        Tools --> InferenceOpt["Inference Optimization"]
        Tools --> EvalFramework["Evaluation Framework"]
        Tools --> DemoApps["Demo Applications"]
    end
    
    subgraph "Technical Areas"
        DataProc["Data Processing"] --> DataLoaders["DataLoaders"]
        DataProc --> DataMixing["Data Mixing"]
        
        Training["Training Methods"] --> FullFinetuning["Full Parameter Finetuning"]
        Training --> LoRAFinetuning["LoRA Finetuning"]
        
        Inference["Inference Techniques"] --> BitQuantization["4-bit Quantization"]
        Inference --> MultiGPU["Multi-GPU Inference"]
        Inference --> LMDeploy["LMDeploy Integration"]
    end
```

Sources: [README.md:62-76](README.md:62-76), [README.md:439-480](README.md:439-480)

## Common Development Tasks

### Working with Model Variants

InternLM-XComposer has multiple variants that a developer might need to work with:

| Model Variant | Primary Purpose | Memory Requirements |
|---------------|-----------------|---------------------|
| InternLM-XComposer-2.5 | Video understanding, multi-image dialog | Standard (7B) |
| InternLM-XComposer-2.5-4bit | Memory-efficient version | Reduced (4-bit quantized) |
| InternLM-XComposer-2.5-OmniLive | Streaming video and audio | Standard (7B) |
| InternLM-XComposer-2.5-Reward | Multi-modal reward model | Standard (7B) |

Sources: [README.md:128-140](README.md:128-140)

### Finetuning Development

When working on finetuning capabilities, be aware of these components:

1. **Configuration Files**: Located in the `finetune/` directory, including DeepSpeed configuration in `ds_config_zero2.json`
2. **Training Methods**:
   - Full parameter finetuning
   - LoRA finetuning (more memory efficient)
3. **Data Handling**: Data mixing for different modalities

Sources: [finetune/ds_config_zero2.json:1-34](finetune/ds_config_zero2.json:1-34), [README.md:482-483](README.md:482-483)

### Inference Optimization Development

For developers working on inference optimization:

1. **4-bit Quantization**: Using LMDeploy for quantization
2. **Multi-GPU Inference**: Using the `accelerate` library
3. **Memory Optimizations**: Flash-attention2 integration

Sources: [README.md:439-480](README.md:439-480)

### Project Development

When contributing to specific projects like ShareGPT4Video:

1. **Project Structure**: Each project has its dedicated directory under `projects/`
2. **README Files**: Contain project-specific information
3. **Evaluation**: Project-specific evaluation methods and metrics

Sources: [projects/ShareGPT4Video/README.md:1-43](projects/ShareGPT4Video/README.md:1-43)

## Testing and Evaluation

### Testing Approaches

1. **For model changes**:
   - Run the appropriate evaluation benchmarks (see `evaluation/` directory)
   - Test with various input types (images, videos, text)

2. **For utility scripts and tools**:
   - Test edge cases and error handling
   - Ensure compatibility with different environments

### Evaluation Benchmarks

The project uses multiple benchmarks for evaluation:

- Image benchmarks (MMDU, MMStar, RealWorldQA, etc.)
- Video benchmarks (MVBench, MLVU, Video-MME, etc.)
- Structural understanding benchmarks (DocVQA, ChartQA, etc.)

Sources: [README.md:141-157](README.md:141-157)

## Best Practices for Development

### Code Style

1. **Follow the project's existing style**
2. **Add proper docstrings to new functions and classes**
3. **Use meaningful variable and function names**
4. **Keep the codebase clean by including entries in `.gitignore` for:
   - Python cache files (`__pycache__/`, `*.pyc`)
   - Model weights (`.pth` files)
   - Build artifacts
   - Local environment files

Sources: [.gitignore:1-130](.gitignore:1-130)

### Memory Management

Working with large multimodal models requires careful memory management:

1. **Use flash-attention2 when possible**
2. **Consider 4-bit quantization for testing large models**
3. **Use gradient checkpointing and other memory optimization techniques**
4. **Multi-GPU distribution for large workloads**

Sources: [README.md:439-451](README.md:439-451)

## Community and Support

For questions or discussions about contributing:

- Join the community on [Discord](https://discord.gg/xa29JuW87d)
- Connect on [WeChat](https://r.vansin.top/?r=internwx)

Contributions are welcome in all areas, from model improvements to documentation updates.

Sources: [README.md:22-23](README.md:22-23)

## Resources for Development

### Model Checkpoints

For development and testing, you can access model checkpoints from:

- HuggingFace: [internlm/internlm-xcomposer2d5-7b](https://huggingface.co/internlm/internlm-xcomposer2d5-7b)
- ModelScope: [Shanghai_AI_Laboratory/internlm-xcomposer2d5-7b](https://modelscope.cn/models/Shanghai_AI_Laboratory/internlm-xcomposer2d5-7b)

### Documentation

Refer to these documentation sources when developing:

- Installation guide: [docs/install.md](docs/install.md)
- Technical reports: See references in [README.md](README.md)
- Evaluation details: [evaluation/README.md](evaluation/README.md)

Sources: [README.md:125-140](README.md:125-140), [README.md:187-189](README.md:187-189)