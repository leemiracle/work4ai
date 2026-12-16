<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-XComposer · page 1 Overview · fetched 2026-11-19 -->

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

