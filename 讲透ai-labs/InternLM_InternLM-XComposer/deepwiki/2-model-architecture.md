<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-XComposer · page 2 Model Architecture · fetched 2026-11-19 -->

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

