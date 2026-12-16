<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vila-u · page 6 Usage and Deployment · fetched 2026-11-22 -->

# Usage and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment_setup.sh](environment_setup.sh)

</details>



This document provides a comprehensive guide for deploying and using the VILA-U unified foundation model. It covers deployment options, inference workflows, and practical usage instructions. For detailed installation steps, see [Installation and Setup](#6.1).

## Deployment Architecture Overview

VILA-U offers multiple deployment options to accommodate different use cases:

```mermaid
graph TD
    subgraph "VILA-U Deployment Architecture"
        A["User Input"] --> B["Interface Layer"]
        
        subgraph "Interface Layer"
            B1["inference.py\nCommand Line Interface"] 
            B2["app.py\nGradio Web Demo"]
            B3["vila_u Model Classes\nProgrammatic API"]
        end
        
        B --> C["Model Loading and Initialization"]
        
        C --> D["VILA-U Model"]
        
        subgraph "Model Components"
            D1["Vision Tower"]
            D2["Multimodal Projector"]
            D3["Language Model"]
        end
        
        D --> E["Task Handler"]
        
        subgraph "Task Handlers"
            E1["Image Understanding"]
            E2["Video Understanding"]
            E3["Image Generation"]
            E4["Video Generation"]
        end
        
        E --> F["Output Processing"]
        F --> G["Results"]
    end
```

Sources: [README.md:52-81]()

## Deployment Options

The following table summarizes the available deployment options for VILA-U:

| Deployment Option | Implementation | Use Cases | Features |
|-------------------|----------------|-----------|----------|
| Command Line Interface | `inference.py` | Batch processing, scripting, evaluation | All model capabilities (understanding and generation) |
| Gradio Web Demo | `app.py` | Interactive exploration, demonstrations | User-friendly interface for all capabilities |
| Programmatic API | VILA-U model classes | Application integration, custom workflows | Direct access to model functions |

### Command Line Interface

The primary command-line tool for VILA-U is `inference.py`, which supports all model capabilities:

```bash
# Image Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --image_path assets/example_image1.jpg --query "Can you describe what is happening?"

# Video Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --video_path assets/example_video1.mp4 --query "Describe this video."

# Image Generation
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --prompt "A snowy mountain." --save_path path/to/save_images --generation_nums 8

# Video Generation
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --prompt "Fireworks in the air." --video_generation True --save_path path/to/save_videos
```

For detailed CLI documentation, see [Command Line Interface](#6.2).

Sources: [README.md:64-81]()

### Gradio Web Demo

The Gradio-based web interface provides an interactive experience for exploring VILA-U's capabilities:

```bash
CUDA_VISIBLE_DEVICES=0 python app.py --model_path path/to/vila-u-7b-256
```

For detailed web demo instructions, see [Web Demo](#6.3).

Sources: [README.md:56-59]()

### Programmatic API

For integration into other applications, VILA-U provides a programmatic API via its model classes. For details, see [API Usage](#6.4).

## Inference Workflow

The following sequence diagram illustrates the typical workflow for using VILA-U:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Interface" as Interface
    participant "ModelLoader" as ModelLoader
    participant "VisionTower" as VisionTower
    participant "LanguageModel" as LLM
    participant "OutputHandler" as OutputHandler
    
    User->>Interface: Provide Input & Task Type
    Interface->>ModelLoader: Initialize Model
    
    ModelLoader->>VisionTower: Load Vision Tower
    ModelLoader->>LLM: Load Language Model
    
    alt Image/Video Understanding
        Interface->>VisionTower: Process Visual Input
        VisionTower->>LLM: Pass Visual Embeddings
        Interface->>LLM: Process Query with Visual Context
        LLM->>OutputHandler: Generate Text Response
        OutputHandler->>Interface: Return Formatted Response
    else Image Generation
        Interface->>LLM: Process Text Prompt
        LLM->>OutputHandler: Generate Image Tokens
        OutputHandler->>VisionTower: Decode Image Tokens
        VisionTower->>Interface: Return Generated Image
    else Video Generation
        Interface->>LLM: Process Text Prompt
        LLM->>OutputHandler: Generate Video Tokens
        OutputHandler->>VisionTower: Decode Video Frames
        VisionTower->>Interface: Return Generated Video
    end
    
    Interface->>User: Present Results
```

Sources: [README.md:64-81]()

## Quick Start Guide

### 1. Environment Setup

```bash
git clone https://github.com/mit-han-lab/vila-u
cd vila-u
./environment_setup.sh vila-u
```

The `environment_setup.sh` script:
- Creates a conda environment with Python 3.10
- Installs CUDA toolkit
- Installs FlashAttention2
- Installs VILA-U and its dependencies
- Installs evaluation tools (lmms-eval)
- Replaces specific transformers files for compatibility

Sources: [README.md:36-41](), [environment_setup.sh:1-35]()

### 2. Download Models

```bash
git lfs install
git clone https://huggingface.co/mit-han-lab/vila-u-7b-256
```

Sources: [README.md:43-50]()

### 3. Run Inference

```bash
# Example: Image Understanding
CUDA_VISIBLE_DEVICES=0 python inference.py --model_path path/to/vila-u-7b-256 --image_path assets/example_image1.jpg --query "Can you describe what is happening?"
```

Sources: [README.md:64-66]()

## Evaluation

VILA-U provides a dedicated command-line tool for evaluating model performance on visual language benchmarks:

```bash
vila_u-eval -m path/to/model -c vicuna_v1 -ti local
```

For more details on the evaluation process and available options, refer to `vila_u/cli/eval.py`.

Sources: [README.md:84-89]()

## System Requirements

### Hardware Requirements
- CUDA-compatible GPU
- Recommended minimum 24GB GPU memory for the 7B model
- Sufficient disk space for model weights (~15GB)

### Software Requirements
- Python 3.10
- CUDA Toolkit
- Git LFS for model downloads
- Dependencies installed by environment_setup.sh, including:
  - FlashAttention2
  - Transformers (v4.36.2)
  - lmms-eval

Sources: [environment_setup.sh:1-35]()

## Model Variants

The primary model variant available on HuggingFace is:
- `vila-u-7b-256`: 7B parameter model with 256 visual tokens

Check the [HuggingFace collection](https://huggingface.co/collections/mit-han-lab/vila-u-7b-6716f7dd5331e4bdf944ffa6) for additional model variants.

Sources: [README.md:43-50]()

## Common Usage Patterns

The following diagram illustrates common usage patterns for each task type supported by VILA-U:

```mermaid
graph TD
    subgraph "VILA-U Usage Patterns"
        A["Input Type"] --> B["Image Understanding"]
        A --> C["Video Understanding"]
        A --> D["Image Generation"]
        A --> E["Video Generation"]
        
        B --> B1["1. Load image\n2. Formulate query\n3. Run inference.py with --image_path\n4. Get text response"]
        
        C --> C1["1. Load video\n2. Formulate query\n3. Run inference.py with --video_path\n4. Get text response"]
        
        D --> D1["1. Create text prompt\n2. Run inference.py with --prompt\n3. Specify --save_path\n4. Get generated images"]
        
        E --> E1["1. Create text prompt\n2. Run inference.py with --prompt\n3. Enable --video_generation\n4. Get generated video"]
    end
```

Sources: [README.md:64-81]()

For detailed instructions on specific deployment approaches, refer to the dedicated pages:
- [Installation and Setup](#6.1)
- [Command Line Interface](#6.2)
- [Web Demo](#6.3)
- [API Usage](#6.4)

---

