# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



HART (Hybrid Autoregressive Transformer) is an efficient visual generation system designed to produce high-quality 1024×1024 images from text prompts. This page introduces the HART system, its architecture, and key advantages over traditional diffusion and autoregressive models.

For detailed implementation specifics, see [Technical Implementation](#3), and for getting started with using HART, see [Getting Started](#2).

## What is HART?

HART is a novel approach to text-to-image generation that combines the strengths of autoregressive (AR) models with diffusion models. Unlike traditional AR approaches that struggle with image reconstruction quality, or diffusion models that require iterative sampling, HART employs a hybrid architecture that delivers high-quality images with significantly improved computational efficiency.

```mermaid
graph TD
    subgraph "HART System"
        TextPrompt["Text Prompt"] --> SafetyFilter["Safety Filter\n(ShieldGemma-2B)"]
        SafetyFilter --> TextEncoder["Text Encoder\n(Qwen2-VL-1.5B)"]
        TextEncoder --> HARTGenerator["HART Generator"]
        
        subgraph "HART Generator"
            HybridTokenizer["Hybrid Tokenizer"]
            ARModel["Discrete AR Model"]
            DiffusionModule["Residual Diffusion\nModule (37M params)"]
            ImageDecoder["Image Decoder"]
            
            HybridTokenizer --> |"Discrete Tokens"| ARModel
            HybridTokenizer --> |"Continuous Tokens"| DiffusionModule
            ARModel --> ImageDecoder
            DiffusionModule --> ImageDecoder
        end
        
        HARTGenerator --> GeneratedImage["Generated Image\n(1024×1024)"]
    end
```

Sources: [README.md:1-14]()

## Key Innovations

The core innovation in HART is the **hybrid tokenizer** which decomposes autoencoder latents into two components:

1. **Discrete tokens**: Represent the "big picture" elements of the image
2. **Continuous tokens**: Capture fine details that cannot be represented by discrete tokens alone

This hybrid approach solves a fundamental limitation of traditional autoregressive models by significantly improving reconstruction quality. Compared to discrete-only tokenizers, HART's hybrid approach improves reconstruction FID from 2.11 to 0.30 on benchmark datasets.

```mermaid
graph LR
    subgraph "Traditional AR Models"
        DiscreteOnly["Discrete-Only\nTokenizer"]
        DiscreteOnly --> PoorReconstruction["Poor Reconstruction\n(FID: 2.11)"]
    end
    
    subgraph "HART Approach"
        Autoencoder["Autoencoder\nLatents"] --> HybridTokenizer["Hybrid Tokenizer"]
        HybridTokenizer --> DiscreteTokens["Discrete Tokens\n(Big Picture)"]
        HybridTokenizer --> ContinuousTokens["Continuous Tokens\n(Fine Details)"]
        DiscreteTokens --> ARModel["Discrete AR Model"]
        ContinuousTokens --> DiffusionModule["Residual Diffusion\n(37M params)"]
        ARModel & DiffusionModule --> ImprovedReconstruction["Improved Reconstruction\n(FID: 0.30)"]
    end
```

Sources: [README.md:12-14]()

## System Components

HART consists of several integrated components, each with specific responsibilities:

| Component | Purpose | Details |
|-----------|---------|---------|
| Safety Filter | Filter unsafe prompts | Uses ShieldGemma-2B |
| Text Encoder | Process text prompts | Uses Qwen2-VL-1.5B-Instruct |
| Hybrid Tokenizer | Decompose latents | Creates discrete and continuous tokens |
| Discrete AR Model | Generate discrete tokens | Scalable-resolution architecture |
| Residual Diffusion | Refine continuous tokens | Lightweight (37M parameters) |
| Image Decoder | Convert tokens to image | Produces 1024×1024 output |

The system provides multiple interfaces for interaction:

1. **Gradio Demo**: Interactive web interface for single image generation
2. **Command Line Interface**: For batch processing and advanced options
3. **Benchmarking Tools**: For performance evaluation

Sources: [README.md:49-93]()

## Data Flow During Image Generation

The following diagram illustrates how data flows through the system during image generation:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (Gradio/CLI)"
    participant Safety as "ShieldGemma-2B"
    participant TextModel as "Qwen2-VL-1.5B"
    participant HART as "HART Generator"
    
    User->>Interface: Enter text prompt
    Interface->>Safety: Check prompt safety
    
    alt Unsafe prompt
        Safety->>Interface: Replace with safe prompt
    else Safe prompt
        Safety->>TextModel: Process prompt
    end
    
    TextModel->>HART: Text embedding
    
    Note over HART: Hybrid tokenization
    Note over HART: Parallel processing of discrete<br/>and continuous tokens
    
    HART->>Interface: Generated 1024x1024 image
    Interface->>User: Display image
```

Sources: [README.md:64-84]()

## Performance Advantages

HART offers significant performance advantages over existing approaches:

- **Quality**: Outperforms state-of-the-art diffusion models in both FID and CLIP score
- **Throughput**: 4.5-7.7× higher throughput than comparable diffusion models
- **Efficiency**: 6.9-13.4× lower MACs (Multiply-Accumulate Operations)
- **Resolution**: Directly generates 1024×1024 images without upscaling

This combination of quality and efficiency makes HART particularly suitable for applications requiring high-quality visual generation with limited computational resources.

```mermaid
graph LR
    subgraph "Performance Comparison"
        HART["HART"] -->|"Throughput"| HARTThroughput["4.5-7.7× Higher"]
        HART -->|"Computational Cost"| HARTMACs["6.9-13.4× Lower MACs"]
        HART -->|"Quality"| HARTQuality["Improved FID & CLIP"]
        
        DiffusionModels["Diffusion Models"] -->|"Throughput"| DMThroughput["Lower"]
        DiffusionModels -->|"Computational Cost"| DMMACs["Higher MACs"]
        DiffusionModels -->|"Quality"| DMQuality["High Quality"]
        
        TraditionalAR["Traditional AR"] -->|"Throughput"| ARThroughput["Higher"]
        TraditionalAR -->|"Computational Cost"| ARMACs["Lower MACs"]
        TraditionalAR -->|"Quality"| ARQuality["Lower Quality"]
    end
```

Sources: [README.md:12-14]()

## System Usage

HART provides multiple interfaces for different use cases:

1. **Gradio Demo**: For interactive exploration
   ```bash
   python app.py --model_path /path/to/model --text_model_path /path/to/Qwen2 --shield_model_path /path/to/ShieldGemma2B
   ```

2. **Command Line**: For batch processing
   ```bash
   python sample.py --model_path /path/to/model --text_model_path /path/to/Qwen2 --prompt "YOUR_PROMPT" --sample_folder_dir /path/to/save_dir
   ```

3. **Benchmarking**: For performance evaluation
   ```bash
   python latency_profile.py --model_path /path/to/model --text_model_path /path/to/Qwen2
   ```

For full installation instructions and detailed usage guidelines, see [Getting Started](#2).

Sources: [README.md:52-93]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the architectural design of HART (Hybrid Autoregressive Transformer), focusing on its core components and how they interact to enable efficient high-resolution image generation. For information about HART's specific features and capabilities, see [Features and Capabilities](#1.2).

## Overview of HART's Architecture

HART represents a novel approach to visual generation that combines the strengths of both autoregressive (AR) models and diffusion models. The system employs a hybrid architecture with these key components:

1. **Hybrid Tokenizer**: Decomposes autoencoder latents into discrete and continuous tokens
2. **Discrete Autoregressive Model**: Generates the discrete tokens representing the image's "big picture"
3. **Residual Diffusion Module**: Refines the continuous tokens for detail enhancement
4. **Image Decoder**: Combines the outputs to produce the final high-resolution image

```mermaid
graph TD
    subgraph "HART System Architecture"
        User([User]) -->|"Text Prompt"| Safety["Safety Filter\n(ShieldGemma-2B)"]
        Safety -->|"Safe Prompt"| TextEncoder["Text Encoder\n(Qwen2-VL-1.5B)"]
        TextEncoder -->|"Text Embedding"| ARModel["Discrete AR Model"]
        
        subgraph "Hybrid Generation Process"
            HybridTokenizer["Hybrid Tokenizer"]
            ARModel -->|"Generate Discrete Tokens"| HybridTokenizer
            HybridTokenizer -->|"Discrete Component"| ImageLatent["Image Latent Representation"]
            HybridTokenizer -->|"Continuous Component"| DiffusionModule["Residual Diffusion Module"]
            DiffusionModule -->|"Refined Continuous Tokens"| ImageLatent
        end
        
        ImageLatent --> Decoder["Image Decoder"]
        Decoder -->|"1024x1024 Image"| Output["Generated Image"]
    end
```

Sources: [README.md:11-13](https://github.com/mit-han-lab/hart)

## Hybrid Tokenization Approach

The key innovation in HART is its hybrid tokenizer approach, which overcomes limitations in traditional discrete tokenization methods. This approach significantly improves reconstruction quality, which directly translates to better generation quality.

```mermaid
graph LR
    subgraph "Hybrid Tokenizer Mechanism"
        Latent["Autoencoder Latents"] --> TokenizerProcess["Hybrid Tokenizer"]
        TokenizerProcess --> DiscreteTokens["Discrete Tokens\n(Big Picture)"]
        TokenizerProcess --> ContinuousTokens["Continuous Tokens\n(Residual Details)"]
        
        DiscreteTokens --> ARProcessing["Autoregressive Modeling"]
        ContinuousTokens --> DiffusionProcessing["Residual Diffusion"]
        
        ARProcessing --> CombinedRepresentation["Combined Latent Representation"]
        DiffusionProcessing --> CombinedRepresentation
        
        CombinedRepresentation --> Decoder["Image Decoder"]
    end
```

Sources: [README.md:13](https://github.com/mit-han-lab/hart)

### Decomposition of Latents

The hybrid tokenizer decomposes the continuous latents from the autoencoder into two complementary components:

1. **Discrete tokens**: Represent the main structural and semantic content of the image (the "big picture")
2. **Continuous tokens**: Capture the fine details and nuances that cannot be adequately represented through discrete tokenization

This decomposition allows HART to achieve a reconstruction FID of 0.30 on MJHQ-30K (compared to 2.11 with discrete-only tokenization), leading to a substantial 31% improvement in generation FID.

Sources: [README.md:13](https://github.com/mit-han-lab/hart)

## Scalable-Resolution Discrete Autoregressive Model

The discrete component of HART is handled by a scalable-resolution discrete autoregressive model. This model is specifically designed to efficiently process the discrete tokens that represent the structural elements of the image.

### Key characteristics:

- Processes tokens in an autoregressive manner (generating one token at a time)
- Designed to scale efficiently to high resolutions (1024x1024 pixels)
- Uses a transformer-based architecture for sequence modeling

Sources: [README.md:13](https://github.com/mit-han-lab/hart)

## Lightweight Residual Diffusion Module

The continuous component of the image is refined using a lightweight residual diffusion module with only 37M parameters. This module:

- Focuses specifically on the residual continuous tokens
- Uses diffusion techniques to iteratively refine these tokens
- Is much smaller and more efficient than full diffusion models (which typically have hundreds of millions to billions of parameters)

Sources: [README.md:13](https://github.com/mit-han-lab/hart)

## Integration with External Models

HART integrates with two external models to enhance its capabilities:

```mermaid
graph TD
    subgraph "External Model Integration"
        UserPrompt["User Prompt"] --> SafetyModel["ShieldGemma-2B\n(Safety Filter)"]
        SafetyModel --> TextModel["Qwen2-VL-1.5B\n(Text Encoder)"]
        TextModel --> HARTCore["HART Core Generation"]
        
        subgraph "HART Core Generation" 
            DiscreteAR["Discrete AR Model\n(0.7B parameters)"]
            DiffModule["Residual Diffusion Module\n(37M parameters)"]
            DiscreteAR --> ImageGen["Image Generation"]
            DiffModule --> ImageGen
        end
    end
```

### Text Processing Pipeline

1. **Safety Filtering**: User prompts are first processed by ShieldGemma-2B to filter out unsafe content
2. **Text Encoding**: Safe prompts are then encoded by Qwen2-VL-1.5B-Instruct, which produces embeddings that guide the generation process
3. **Generation**: The text embeddings are fed into the HART generation pipeline

Sources: [README.md:29-45](https://github.com/mit-han-lab/hart)

## Data Flow During Generation

The following sequence diagram illustrates the data flow during the image generation process:

```mermaid
sequenceDiagram
    participant User
    participant Safety as "Safety Filter"
    participant TextEnc as "Text Encoder"
    participant AR as "Discrete AR Model"
    participant Diffusion as "Residual Diffusion"
    participant Decoder as "Image Decoder"
    
    User->>Safety: Input text prompt
    Safety->>TextEnc: Filtered safe prompt
    TextEnc->>AR: Text embeddings
    
    AR->>AR: Generate discrete tokens
    AR->>Diffusion: Pass generated context
    Diffusion->>Diffusion: Refine continuous tokens
    
    AR->>Decoder: Discrete token output
    Diffusion->>Decoder: Refined continuous tokens
    Decoder->>User: 1024x1024 output image
```

Sources: [README.md:49-84](https://github.com/mit-han-lab/hart)

## Model Loading and Interaction

HART's architecture allows for both interactive usage through a Gradio demo and command-line inference. The system loads different model components as needed:

```mermaid
graph TD
    subgraph "Model Loading Architecture"
        ModelPath["Model Path (LLM)"] --> ARModel["Autoregressive Model"]
        TextModelPath["Text Model Path"] --> TextEncoder["Qwen2-VL-1.5B"]
        ShieldModelPath["Shield Model Path"] --> ShieldModel["ShieldGemma-2B"]
        
        ARModel --> DiffusionModule["Residual Diffusion Module"]
        ARModel --> Tokenizer["Hybrid Tokenizer"]
        
        Interfaces["User Interfaces"]
        
        Interfaces -->|"Gradio Demo"| AppPy["app.py"]
        Interfaces -->|"Command Line"| SamplePy["sample.py"]
        Interfaces -->|"Benchmarking"| LatencyPy["latency_profile.py"]
        
        AppPy & SamplePy & LatencyPy --> ModelComponents["Model Components"]
        
        subgraph "Model Components"
            ARModel
            DiffusionModule
            TextEncoder
            ShieldModel
            Tokenizer
        end
    end
```

Sources: [README.md:55-93](https://github.com/mit-han-lab/hart)

## Performance Characteristics

HART's hybrid architecture delivers several significant performance benefits:

| Characteristic | HART | Traditional Diffusion Models |
|----------------|------|------------------------------|
| Resolution | 1024x1024 | 1024x1024 |
| Throughput | 4.5-7.7x higher | Baseline |
| MACs (Compute) | 6.9-13.4x lower | Baseline |
| Image Quality | Comparable or better FID and CLIP scores | Baseline |

The architectural design choices enable HART to maintain high image quality while significantly reducing computational requirements and increasing throughput compared to diffusion-only approaches.

Sources: [README.md:13](https://github.com/mit-han-lab/hart)

## Conclusion

HART's architecture represents an innovative hybrid approach that combines the strengths of autoregressive and diffusion models. The hybrid tokenizer is the key innovation, decomposing image representation into discrete and continuous components that can be processed by specialized models. This approach enables HART to achieve high-quality 1024x1024 image generation with significantly better computational efficiency than traditional methods.

For more details about HART's features and capabilities, see [Features and Capabilities](#1.2). For information about how to use HART, see [Getting Started](#2).

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the key capabilities and performance characteristics of HART (Hybrid Autoregressive Transformer). It covers image generation quality, resolution, throughput, and computational efficiency compared to other approaches. For information about the overall system architecture, see [Architecture](#1.1).

## High-Resolution Image Generation

HART is capable of directly generating high-quality images at 1024x1024 pixel resolution, matching or exceeding the visual quality of current diffusion models while offering significantly improved efficiency. This capability is achieved through its hybrid architecture approach.

The system supports:
- Direct generation of 1024×1024 pixel images
- High visual fidelity, particularly with detailed textures and coherent compositions
- End-to-end generation from text prompts

```mermaid
flowchart LR
    subgraph "HART Image Generation Capabilities"
        TextPrompt["Text Prompt"] --> HART
        HART --> Images["1024×1024px Images"]
        
        subgraph "Quality Dimensions"
            Photorealism["Photorealism"]
            Composition["Coherent Composition"]
            Detail["Fine Details/Textures"]
        end
    end
```

Sources: README.md

## Performance Metrics

HART demonstrates impressive performance metrics compared to other state-of-the-art models:

### Image Quality

When compared to discrete-only VAR tokenizer, HART's hybrid approach achieves:
- Improved reconstruction FID from 2.11 to 0.30 on MJHQ-30K dataset
- 31% generation FID improvement from 7.85 to 5.38

Additionally, HART outperforms state-of-the-art diffusion models on key quality metrics:
- Better FID scores (indicating higher fidelity to reference images)
- Higher CLIP scores (indicating better text-image alignment)

### Efficiency Metrics

HART delivers exceptional computational efficiency:
- 4.5-7.7× higher throughput compared to diffusion models
- 6.9-13.4× lower MACs (Multiply-Accumulate Operations)
- Lower memory requirements during generation

```mermaid
graph LR
    subgraph "Performance Comparison"
        subgraph "Image Quality"
            Q1["FID Score"]
            Q2["CLIP Score"]
        end
        
        subgraph "Computational Efficiency"
            E1["Throughput (4.5-7.7× faster)"]
            E2["MACs (6.9-13.4× lower)"]
            E3["Memory Usage"]
        end
    end
    
    Q1 --- HART{{"HART"}}
    Q2 --- HART
    E1 --- HART
    E2 --- HART
    E3 --- HART
```

Sources: README.md

## Hybrid Architecture Advantages

The core innovation enabling HART's capabilities is its hybrid tokenizer approach, which provides significant advantages over traditional methods:

| Component | Role | Advantage |
|-----------|------|-----------|
| Discrete Tokens | Represent the "big picture" | Efficient encoding of overall structure |
| Continuous Tokens | Represent residual details | Preserve fine details that discrete tokens miss |
| Autoregressive Model | Generates discrete tokens | Enables scalable resolution |
| Residual Diffusion Module | Refines continuous tokens | Lightweight (37M parameters) yet effective |

This hybrid approach resolves key limitations of previous models:
- Overcomes poor image reconstruction quality of discrete-only tokenizers
- Avoids prohibitive training costs associated with generating 1024px images
- Maintains manageable computational requirements while preserving image quality

```mermaid
graph TD
    subgraph "Hybrid Tokenizer System"
        Latents["Autoencoder Latents"] --> Decomposition["Latent Decomposition"]
        Decomposition --> DiscreteTokens["Discrete Tokens"]
        Decomposition --> ContinuousTokens["Continuous Tokens"]
        
        DiscreteTokens --> ARModel["Autoregressive Model"]
        ContinuousTokens --> DiffusionModule["Residual Diffusion Module\n(37M Parameters)"]
        
        ARModel --> ImageDecoder["Image Decoder"]
        DiffusionModule --> ImageDecoder
        ImageDecoder --> FinalImage["Final 1024×1024 Image"]
    end
```

Sources: README.md

## Sampling Capabilities

HART offers flexible sampling capabilities, supporting:

1. Single-prompt image generation
2. Multi-prompt batch generation
3. Variable generation parameters to control output characteristics

The system provides both a visual interface (Gradio demo) and command-line options for batch processing:

```mermaid
graph TD
    subgraph "Sampling Methods"
        SinglePrompt["Single Prompt\nGeneration"]
        BatchPrompt["Batch Prompt\nGeneration"]
        
        SinglePrompt --> OutputOptions
        BatchPrompt --> OutputOptions
        
        subgraph "OutputOptions"
            Individual["Individual Images"]
            Grid["Image Grid"]
        end
    end
    
    subgraph "Interfaces"
        Gradio["Gradio Demo\napp.py"]
        CLI["Command Line\nsample.py"]
    end
    
    SinglePrompt -.-> Gradio
    SinglePrompt -.-> CLI
    BatchPrompt -.-> CLI
```

Sources: README.md:52-84

## Latency and Throughput

HART's design prioritizes computational efficiency, resulting in impressive throughput compared to diffusion models. The system includes a benchmarking utility (`latency_profile.py`) that can measure:

- End-to-end generation time
- Component-specific latency
- Throughput under various conditions

This makes HART particularly suitable for applications requiring real-time or near-real-time image generation.

```mermaid
graph LR
    subgraph "Efficiency Comparison"
        direction TB
        HART --> |"4.5-7.7× faster"| DiffusionModels["Diffusion Models"]
        HART --> |"6.9-13.4× fewer MACs"| DiffusionModels
    end
    
    subgraph "Benchmarking Tools"
        LatencyProfiler["latency_profile.py"]
    end
    
    LatencyProfiler --> MeasuresLatency["Measures Latency\nand Throughput"]
```

Sources: README.md:86-93

## Integration Capabilities

HART integrates with external models to provide a complete image generation pipeline:

- Text encoding via Qwen2-VL-1.5B-Instruct for high-quality text understanding
- Safety filtering via ShieldGemma-2B to ensure appropriate content generation
- Supports both interactive and programmatic interfaces

This integration approach allows for flexible deployment across various use cases while maintaining consistent performance characteristics.

```mermaid
graph TD
    subgraph "HART Integration"
        TextPrompt["Text Prompt"] --> ShieldGemma["ShieldGemma-2B\nSafety Filter"]
        ShieldGemma --> Qwen["Qwen2-VL-1.5B-Instruct\nText Encoder"]
        Qwen --> HARTCore["HART Core Generator"]
        HARTCore --> Image["1024×1024 Output Image"]
    end
    
    subgraph "Interface Options"
        GradioDemo["Gradio Demo Interface"]
        CommandLine["Command Line Tool"]
        API["Programmatic API"]
    end
    
    HARTCore -.-> GradioDemo
    HARTCore -.-> CommandLine
    HARTCore -.-> API
```

Sources: README.md:28-48

## Practical Applications

HART's combination of high resolution, image quality, and computational efficiency makes it suitable for a wide range of practical applications:

- Real-time creative tools
- Content generation for marketing and media
- Visual prototyping
- Educational illustration generation
- Design visualization

The balance of quality and efficiency positions HART as a practical solution for deployment in both consumer and professional contexts where other models might be prohibitively expensive to operate.

Sources: README.md

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This guide will walk you through the process of setting up and using the HART (Hybrid Autoregressive Transformer) system for visual generation. You'll learn how to install the required dependencies, download pre-trained models, and generate high-quality 1024x1024 images using different interfaces.

For a general introduction to the HART system and its architecture, see [Overview](#1). For detailed technical implementation details, see [Technical Implementation](#3).

## System Requirements

HART is designed to run on GPU-accelerated systems. While a CPU-only setup is possible, it is not recommended for performance reasons.

### Hardware Requirements
- CUDA-compatible GPU with at least 16GB VRAM (recommended)
- Sufficient disk space for model storage (~10GB)

### Software Requirements
- Python 3.10
- CUDA Toolkit
- Git LFS (for downloading models)

Sources: [README.md:15-27]()

## Installation

### 1. Setting Up the Environment

First, clone the repository and set up a dedicated conda environment:

```bash
git clone https://github.com/mit-han-lab/hart
cd hart
conda create -n hart python=3.10
conda activate hart
conda install -c nvidia cuda-toolkit -y
pip install -e .
cd hart/kernels && python setup.py install
```

### 2. Downloading Required Models

HART depends on three main models that need to be downloaded:

#### Text Encoder (Qwen2-VL-1.5B-Instruct)
```bash
git clone https://huggingface.co/mit-han-lab/Qwen2-VL-1.5B-Instruct
```

#### HART Model
```bash
git clone https://huggingface.co/mit-han-lab/hart-0.7b-1024px
```

#### Safety Filter (ShieldGemma-2B)
```bash
git clone https://huggingface.co/google/shieldgemma-2b
```

> **Note**: The safety filter (ShieldGemma-2B) is strongly recommended if you plan to distribute the demo publicly, as it helps filter out unsafe prompts.

Sources: [README.md:15-47]()

## Installation Process Diagram

```mermaid
flowchart TD
    A["Clone HART Repository"] --> B["Create conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Install CUDA Kernels"]
    
    subgraph "Download Models"
        E["Download Qwen2-VL-1.5B-Instruct\n(Text Encoder)"]
        F["Download HART Model\n(Image Generator)"]
        G["Download ShieldGemma-2B\n(Safety Filter)"]
    end
    
    D --> E
    E --> F
    F --> G
    G --> H["Ready to Use HART"]
```

Sources: [README.md:15-47]()

## System Components

HART consists of several key components that work together to generate images from text prompts:

```mermaid
graph TD
    subgraph "User Interfaces"
        GradioDemo["Gradio Demo\n(app.py)"]
        CLI["Command Line Interface\n(sample.py)"]
        Benchmark["Latency Benchmarking\n(latency_profile.py)"]
    end
    
    subgraph "Core Models"
        TextEncoder["Qwen2-VL-1.5B-Instruct\nText Encoder"]
        HART["HART Generator\n(HARTForT2I)"]
        Safety["ShieldGemma-2B\nSafety Filter"]
    end
    
    User["User"] -->|"Provides text prompt"| GradioDemo
    User -->|"Provides text prompt"| CLI
    User -->|"Runs benchmark"| Benchmark
    
    GradioDemo & CLI -->|"Filters prompt"| Safety
    Safety -->|"Safe prompt"| TextEncoder
    TextEncoder -->|"Encoded text"| HART
    HART -->|"Generated image"| GradioDemo
    HART -->|"Generated image"| CLI
    HART -->|"Performance metrics"| Benchmark
    
    Benchmark --> HART
```

Sources: [README.md:49-93](), [app.py:22-24](), [app.py:152-173]()

## Running HART

HART offers three main interfaces:

1. **Gradio Demo**: An interactive web interface for image generation
2. **Command Line Interface**: For batch generation of images
3. **Latency Benchmarking**: For evaluating the system's performance

### Gradio Demo

The Gradio demo provides an intuitive web interface for generating images from text prompts:

```bash
python app.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --shield_model_path /path/to/shieldgemma-2b
```

> **Important**: For `model_path`, point to the `llm` folder under the pretrained checkpoint. For example, if your model is stored at `checkpoints/hart-0.7b-1024px`, then `model_path` should be `checkpoints/hart-0.7b-1024px/llm`.

Sources: [README.md:51-61](), [app.py:117-255]()

### Command Line Inference

For programmatic image generation, use the command line interface:

#### Single Prompt Generation
```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b
```

#### Multiple Prompt Generation
```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt_list "[Prompt1, Prompt2, ..., PromptN]" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b \
   --store_separately  # Optional: store each image individually
```

Sources: [README.md:63-84]()

### Latency Benchmarking

To evaluate the performance of HART:

```bash
python latency_profile.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct
```

Sources: [README.md:86-93]()

## Image Generation Process

The following diagram illustrates the flow of data during image generation with HART:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (app.py/sample.py)"
    participant Safety as "safety_check (ShieldGemma-2B)"
    participant TextEncoder as "text_model (Qwen2-VL)"
    participant HART as "model (HARTForT2I)"
    participant ImageDecoder as "Image Processing"
    
    User->>Interface: Input text prompt
    Interface->>Safety: Check prompt safety
    
    alt Unsafe prompt
        Safety->>Interface: Replace with safe prompt
    else Safe prompt
        Safety->>Interface: Return original prompt
    end
    
    Interface->>TextEncoder: Encode prompt
    TextEncoder->>Interface: Return context_tensor, position_ids, mask
    Interface->>HART: Call autoregressive_infer_cfg()
    
    HART->>HART: Generate image tokens
    HART->>ImageDecoder: Process raw output
    ImageDecoder->>Interface: Return PIL Image
    Interface->>User: Display generated image
```

Sources: [app.py:44-114]()

## Common Parameters and Options

When running HART, several parameters can be adjusted to control the generation process:

| Parameter | Description | Default | File Reference |
|-----------|-------------|---------|----------------|
| `model_path` | Path to the HART model | - | [app.py:119-124]() |
| `text_model_path` | Path to the text encoder model | - | [app.py:125-129]() |
| `shield_model_path` | Path to the safety filter model | - | [app.py:130-135]() |
| `seed` | Random seed for reproducibility | 42 | [app.py:137]() |
| `cfg` | Classifier-free guidance scale | 4.5 | [app.py:141-143]() |
| `more_smooth` | Enable more visually smooth samples | True | [app.py:144-148]() |
| `max_token_length` | Maximum token length for text encoder | 300 | [app.py:139]() |

Sources: [app.py:117-150](), [README.md:51-93]()

## HART Components and Code Structure

```mermaid
graph LR
    subgraph "User Interfaces"
        app["app.py\nGradio Interface"]
        sample["sample.py\nCLI Interface"]
        latency["latency_profile.py\nBenchmarking"]
    end
    
    subgraph "Core HART Modules"
        HARTForT2I["HARTForT2I\nMain Model Class"]
        encode_prompts["encode_prompts()\nText Encoding"]
        safety_check["safety_check()\nPrompt Safety"]
        autoregressive_infer_cfg["autoregressive_infer_cfg()\nImage Generation"]
    end
    
    app & sample & latency -->|"Import and use"| HARTForT2I
    app & sample -->|"Call"| encode_prompts
    app & sample -->|"Call"| safety_check
    HARTForT2I -->|"Implements"| autoregressive_infer_cfg
```

Sources: [app.py:22-24](), [app.py:65-114]()

## Next Steps

Now that you have HART set up and running, you may want to explore:

- [Architecture](#1.1) for a deeper understanding of HART's hybrid tokenizer approach
- [Features and Capabilities](#1.2) to learn about HART's image quality and computational efficiency
- [Technical Implementation](#3) for details on the core components and CUDA optimizations

Sources: [README.md:1-14]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides instructions for installing the HART (Hybrid Autoregressive Transformer) system and its dependencies. HART is a system for high-quality 1024x1024 image generation from text prompts. For usage information after installation, see [Usage Guide](#2.2).

## System Requirements

Before installing HART, ensure your system meets the following requirements:

- NVIDIA GPU with CUDA support (tested on NVIDIA A100 and A6000)
- CUDA Toolkit (installed as part of the setup process)
- Python 3.10
- Git
- Sufficient disk space (approximately 20GB) for models and code

```mermaid
graph LR
    subgraph "Hardware Requirements"
        GPU["NVIDIA GPU"]
        VRAM["GPU VRAM (≥16GB recommended)"]
        Storage["Storage (≥20GB)"]
    end
    
    subgraph "Software Requirements"
        Python["Python 3.10"]
        CUDA["CUDA Toolkit"]
        Git["Git"]
    end
    
    GPU --- VRAM
    CUDA --- GPU
```

Sources: [README.md:15-27]()

## Installation Steps

### 1. Clone Repository

First, clone the HART repository from GitHub and navigate to the project directory:

```bash
git clone https://github.com/mit-han-lab/hart
cd hart
```

### 2. Set Up Conda Environment

Create and activate a new conda environment with Python 3.10:

```bash
conda create -n hart python=3.10
conda activate hart
```

### 3. Install CUDA Toolkit and Dependencies

Install CUDA toolkit via conda and set up the project:

```bash
conda install -c nvidia cuda-toolkit -y
pip install -e .
```

### 4. Build and Install Custom CUDA Kernels

HART uses optimized CUDA kernels for improved performance. Install them with:

```bash
cd hart/kernels && python setup.py install
```

```mermaid
flowchart TD
    Start["Start Installation"] --> CloneRepo["Clone Repository"]
    CloneRepo --> SetupEnv["Create Conda Environment"]
    SetupEnv --> InstallCUDA["Install CUDA Toolkit"]
    InstallCUDA --> InstallDependencies["Install Python Dependencies"]
    InstallDependencies --> BuildKernels["Build CUDA Kernels"]
    BuildKernels --> DownloadModels["Download Required Models"]
    DownloadModels --> Complete["Installation Complete"]
```

Sources: [README.md:15-27]()

## Download Required Models

HART requires several pre-trained models that must be downloaded separately.

### 1. Qwen2-VL Text Encoder

The Qwen2-VL-1.5B-Instruct model is used for processing text prompts:

```bash
git clone https://huggingface.co/mit-han-lab/Qwen2-VL-1.5B-Instruct
```

### 2. HART Tokenizer and Model Weights

Download the HART model weights:

```bash
git clone https://huggingface.co/mit-han-lab/hart-0.7b-1024px
```

### 3. Safety Check Model (Recommended)

ShieldGemma-2B is used to filter out unsafe prompts:

```bash
git clone https://huggingface.co/google/shieldgemma-2b
```

```mermaid
graph TD
    subgraph "Required Model Components"
        TextEncoder["Text Encoder (Qwen2-VL)"]
        HARTModel["HART Model"]
        SafetyFilter["Safety Filter (ShieldGemma)"]
    end
    
    subgraph "Model Files"
        QwenRepo["Qwen2-VL-1.5B-Instruct repository"]
        HARTRepo["hart-0.7b-1024px repository"]
        ShieldRepo["shieldgemma-2b repository"]
    end
    
    QwenRepo --> TextEncoder
    HARTRepo --> HARTModel
    ShieldRepo --> SafetyFilter
    
    TextEncoder --> |"Processes text\nprompts"| HARTSystem
    HARTModel --> |"Generates\nimages"| HARTSystem
    SafetyFilter --> |"Filters unsafe\nprompts"| HARTSystem
    
    HARTSystem["Complete HART System"]
```

Sources: [README.md:28-47]()

## Directory Structure After Installation

After completing the installation, your directory structure should look like this:

```
hart/                          # Main repository
├── hart/                      # Source code
│   ├── kernels/               # CUDA kernel implementations
│   └── ...                    # Other source files
├── Qwen2-VL-1.5B-Instruct/    # Text encoder model
├── hart-0.7b-1024px/          # HART model weights
│   └── llm/                   # LLM submodel (referenced in commands)
└── shieldgemma-2b/            # Safety filtering model
```

## Verification

To verify your installation was successful, you can run the Gradio demo or command-line inference:

### Verify with Gradio Demo

```bash
python app.py --model_path /path/to/hart-0.7b-1024px/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --shield_model_path /path/to/shieldgemma-2b
```

### Verify with Command Line

```bash
python sample.py --model_path /path/to/hart-0.7b-1024px/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt "A scenic landscape with mountains" \
   --sample_folder_dir ./samples \
   --shield_model_path /path/to/shieldgemma-2b
```

Note: When specifying the `--model_path`, always point to the `llm` folder within the downloaded HART model checkpoint.

Sources: [README.md:49-84]()

## Troubleshooting

Here are solutions to common installation issues:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| CUDA error during kernel installation | Incompatible CUDA version | Ensure your NVIDIA driver supports the CUDA version you installed |
| Model loading fails | Incorrect path to model files | Verify paths point to the correct directories; for HART models, ensure you're pointing to the `llm` subdirectory |
| Package dependencies conflict | Environment contamination | Create a fresh conda environment and reinstall |
| GPU out of memory | Insufficient VRAM | Reduce batch size or image resolution |

If you encounter persistent issues, check the GitHub repository for updated installation instructions or known issues.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document provides a comprehensive guide to using HART (Hybrid Autoregressive Transformer) for image generation. It covers the three main methods of interacting with HART: the Gradio web interface, command-line interface, and benchmarking tools. For installation instructions, see [Installation](#2.1). For more detailed information about individual components, see the [Technical Implementation](#3) section.

## Overview of Usage Methods

HART offers three primary ways to generate images:

```mermaid
graph TD
    subgraph "HART Usage Methods"
        A["Gradio Demo Interface"] --> |"Interactive web UI"| D["Image Generation"]
        B["Command Line Interface"] --> |"Single or batch generation"| D
        C["Benchmarking Tool"] --> |"Performance measurement"| E["Latency Reports"]
    end
    
    D --> F["1024x1024 Images"]
    
    subgraph "Common Components Used"
        G["Text Encoder<br>(Qwen2-VL-1.5B)"]
        H["Safety Filter<br>(ShieldGemma-2B)"]
        I["HART Generator<br>(Hybrid Model)"]
    end
    
    A & B --> G
    G --> I
    A & B --> H
    H --> G
    I --> D
```

Sources: [README.md:49-93](), [app.py:1-115]()

## Common Parameters

Regardless of which interface you use, HART requires these common parameters:

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `model_path` | Path to the HART model (should point to the `llm` folder) | None | Yes |
| `text_model_path` | Path to the text encoder model (Qwen2-VL-1.5B-Instruct) | None | Yes |
| `shield_model_path` | Path to the safety filter model (optional but recommended) | None | No |
| `seed` | Random seed for generation | 42 | No |
| `cfg` | Classifier-free guidance scale | 4.5 | No |

**Important Note**: When specifying `model_path`, you must point it to the `llm` folder under your pretrained checkpoint. For example, if your model is stored at `checkpoints/hart-0.7b-1024px`, then `model_path` should be `checkpoints/hart-0.7b-1024px/llm`.

Sources: [README.md:60-61](), [app.py:119-149]()

## Using the Gradio Demo

The Gradio demo provides a user-friendly web interface for interacting with HART. This is the easiest way to get started with image generation.

### Launching the Demo

To launch the Gradio demo, use the following command:

```bash
python app.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2 \
   --shield_model_path /path/to/ShieldGemma2B
```

This will start a local web server, and you can access the interface through your web browser.

### Interface Components

```mermaid
graph TD
    subgraph "Gradio Interface Components"
        A["Text Input"] --> |"Enter prompt"| B["Run Button"]
        B --> C["Image Gallery"]
        D["Advanced Options"] --> E["Seed Control"]
        D --> F["Randomize Seed Checkbox"]
        D --> G["Guidance Scale Slider"]
    end
    
    subgraph "Backend Processing"
        H["encode_prompts()"]
        I["safety_check()"]
        J["model.autoregressive_infer_cfg()"]
    end
    
    A --> I
    I --> H
    H --> J
    J --> C
    E & F & G --> J
```

The Gradio interface includes:

1. **Prompt Input**: A text field to enter your image generation prompt
2. **Run Button**: Click to generate the image
3. **Gallery**: Displays the generated image(s)
4. **Advanced Options**:
   - **Seed**: Control randomness (0 to 2,147,483,647)
   - **Randomize Seed**: Toggle to use a different random seed for each generation
   - **Guidance Scale**: Adjust how closely the image follows the prompt (0.1 to 20)
5. **Examples**: Pre-defined prompts you can try

Sources: [app.py:184-255]()

### Behind the Scenes

When you submit a prompt:

1. The safety filter (ShieldGemma-2B) checks for unsafe content
2. If unsafe, it replaces with a safe default prompt ("A red heart")
3. The text encoder (Qwen2-VL) converts the prompt to embeddings
4. HART generates the image using its hybrid autoregressive approach
5. The image is displayed in the gallery

Sources: [app.py:52-114]()

## Command Line Usage

For more programmatic usage or batch processing, HART provides a command-line interface through `sample.py`.

### Single Prompt Generation

To generate an image from a single prompt:

```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2 \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/ShieldGemma2B
```

### Multiple Prompt Generation

To generate images from multiple prompts:

```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2 \
   --prompt_list "[Prompt1, Prompt2, ..., PromptN]" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/ShieldGemma2B
```

Add the `--store_separately` flag to save each image in a separate file. Without this flag, all images will be combined into a single grid.

```mermaid
graph TD
    subgraph "Command Line Processing Flow"
        A["sample.py"] --> |"Single prompt"| B["model.autoregressive_infer_cfg()"]
        A --> |"Multiple prompts"| C["Batch processing"]
        C --> B
        B --> D["Images"]
        D --> |"--store_separately"| E["Individual files"]
        D --> |"Default"| F["Grid image"]
    end
    
    subgraph "Processing Components"
        G["Safety Filter<br>(ShieldGemma)"]
        H["Text Encoder<br>(Qwen2-VL)"]
        I["HART Generator"]
    end
    
    A --> G
    G --> H
    H --> I
    I --> B
```

Sources: [README.md:63-84]()

## Benchmarking

To evaluate HART's performance on your hardware, use the latency profiling tool:

```bash
python latency_profile.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2
```

This tool measures generation speed and reports metrics such as tokens per second and total generation time.

Sources: [README.md:86-93]()

## Advanced Configuration Options

Both the Gradio demo and command-line interfaces support these additional parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_token_length` | Maximum number of tokens for text encoding | 300 |
| `use_llm_system_prompt` | Whether to use a system prompt for the LLM | True |
| `more_smooth` | Enable for visually smoother samples | True |
| `use_ema` | Use Exponential Moving Average model weights | True |

Sources: [app.py:137-149]()

## Data Flow During Image Generation

The following diagram illustrates how data flows through the system during image generation:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface (Gradio/CLI)"
    participant Safety as "ShieldGemma Safety Filter"
    participant Encoder as "Qwen2-VL Text Encoder"
    participant HART as "HART Generator"
    participant Output as "Image Output"
    
    User->>Interface: Enter prompt
    Interface->>Safety: Check prompt
    
    alt Unsafe Prompt
        Safety->>Interface: Replace with safe prompt
    else Safe Prompt
        Safety->>Encoder: Process prompt
    end
    
    Encoder->>HART: Text embeddings
    
    Note over HART: encode_prompts() from hart.utils
    
    HART->>HART: Process with hybrid autoregressive approach
    
    Note over HART: model.autoregressive_infer_cfg()
    
    HART->>Output: Generate 1024x1024 image
    Output->>Interface: Display/save image
    Interface->>User: View result
```

Sources: [app.py:52-114](), [README.md:49-93]()

## Usage Tips

1. **Prompt Engineering**: HART responds well to detailed prompts that specify style, composition, and subject matter.

2. **Guidance Scale**: 
   - Lower values (1-3): More creative but less prompt-adherent results
   - Medium values (4-7): Good balance of creativity and prompt adherence
   - Higher values (8+): Stronger adherence to prompt but potentially less natural results

3. **Seed Control**: Use the same seed value to achieve consistent results across multiple runs with the same prompt.

4. **Safety Filter**: For public-facing applications, always use the ShieldGemma safety filter to prevent generating unsafe content.

5. **Resource Requirements**: HART requires a GPU with at least 16GB of VRAM for optimal performance at 1024x1024 resolution.

---

# Page: Gradio Demo

# Gradio Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document explains how to use the interactive Gradio web interface for generating images with HART (Hybrid Autoregressive Transformer). The Gradio demo provides a user-friendly way to interact with the HART model through a browser, allowing users to input text prompts and generate high-quality 1024×1024 images. For command-line usage options, see [Command Line Usage](#2.2.2).

## Overview

The HART Gradio demo creates a simple web interface where users can:
- Enter text prompts to generate images
- Adjust generation parameters (seed, guidance scale)
- View generated images in the browser
- Try predefined example prompts

The demo includes an integrated safety filter that automatically replaces unsafe prompts with a safe default prompt.

```mermaid
graph TD
    User["User"] --> |"Enters text prompt"| UI["Gradio Web Interface"]
    UI --> |"Sends prompt"| Safety["Safety Check\n(ShieldGemma-2B)"]
    Safety --> |"Safe prompt"| TextEnc["Text Encoder\n(Qwen2-VL-1.5B)"]
    Safety --> |"Unsafe prompt"| Default["Default Safe Prompt"]
    Default --> TextEnc
    TextEnc --> |"Text embeddings"| HART["HART Generator"]
    HART --> |"Generated image"| UI
    UI --> |"Displays image"| User
```

Sources: [app.py:51-114](), [README.md:52-59]()

## Setup Requirements

Before running the Gradio demo, you need to install the HART system and download the required models:

1. **HART Model** - The main image generation model
2. **Qwen2-VL-1.5B-Instruct** - Used for text encoding
3. **ShieldGemma-2B** - Used for safety filtering (optional but recommended)

Follow the installation instructions from the main [Installation](#2.1) guide before proceeding.

## Running the Demo

The Gradio demo can be launched using the `app.py` script with the following command:

```bash
python app.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2 \
   --shield_model_path /path/to/ShieldGemma2B 
```

Important: The `model_path` should point to the `llm` folder within your HART checkpoint directory. For example, if your model is at `checkpoints/hart-0.7b-1024px`, use `--model_path checkpoints/hart-0.7b-1024px/llm`.

### Command-line Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--model_path` | Path to the HART model | `"pretrained_models/HART-1024"` |
| `--text_model_path` | Path to the text encoding model | `"Qwen2-VL-1.5B-Instruct"` |
| `--shield_model_path` | Path to the safety model | `"google/shieldgemma-2b"` |
| `--seed` | Default random seed | `42` |
| `--cfg` | Classifier-free guidance scale | `4.5` |
| `--max_token_length` | Maximum token length for text encoding | `300` |
| `--more_smooth` | Enable smoother visual samples | `True` |

Sources: [app.py:117-150]()

## Using the Interface

Once launched, the Gradio interface provides a straightforward way to generate images:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Backend as "HART Backend"
    
    User->>Interface: Enter text prompt
    User->>Interface: (Optional) Adjust parameters
    User->>Interface: Click "Run" or press Enter
    Interface->>Backend: Send prompt and parameters
    Backend->>Backend: Check prompt safety
    Backend->>Backend: Encode text with Qwen2
    Backend->>Backend: Generate image with HART
    Backend->>Interface: Return generated image
    Interface->>User: Display image
```

Sources: [app.py:184-253]()

### Interface Components

The Gradio demo includes the following UI components:

| Component | Description | Location in Code |
|-----------|-------------|------------------|
| Prompt text input | Main text input for describing the image to generate | [app.py:198-204]() |
| Run button | Initiates the generation process | [app.py:205]() |
| Gallery | Displays the generated image(s) | [app.py:207-212]() |
| Advanced options | Expandable section with additional parameters | [app.py:213]() |
| Seed slider | Controls the random seed for generation | [app.py:214-220]() |
| Randomize seed checkbox | Toggles automatic randomization of seeds | [app.py:221]() |
| Guidance Scale slider | Controls the classifier-free guidance strength | [app.py:223-229]() |
| Examples | Pre-defined prompts that users can try | [app.py:231-237]() |

Sources: [app.py:184-253]()

## Implementation Details

The Gradio demo integrates several components of the HART system to provide a seamless image generation experience:

### Loading Models

When starting the app, three main models are loaded:

1. **HART Model** - The main image generation model loaded from the specified path
2. **Text Model (Qwen2-VL)** - Used to encode text prompts into embeddings for HART
3. **Safety Checker Model (ShieldGemma)** - Used to filter unsafe prompts

```mermaid
graph TD
    subgraph "Model Initialization"
        LoadHART["Load HART Model"]
        LoadText["Load Qwen2-VL Model"]
        LoadSafety["Load ShieldGemma Model"]
    end
    
    subgraph "Generation Pipeline"
        Prompt["User Prompt"] --> SafetyCheck["Check Safety"]
        SafetyCheck --> |"Safe"| TextEncode["Encode Text"]
        SafetyCheck --> |"Unsafe"| DefaultPrompt["Default Prompt: 'A red heart'"]
        DefaultPrompt --> TextEncode
        TextEncode --> GenerateImage["Generate Image"]
        GenerateImage --> DisplayImage["Display Image"]
    end
    
    LoadHART --> GenerateImage
    LoadText --> TextEncode
    LoadSafety --> SafetyCheck
```

Sources: [app.py:151-173]()

### Generation Process

The image generation process follows these steps:

1. **Safety Check** - The prompt is checked for safety using ShieldGemma
2. **Text Encoding** - The safe prompt is encoded using Qwen2-VL
3. **Context Preparation** - The encoded text is prepared for the model
4. **Image Generation** - The HART model generates the image
5. **Post-Processing** - The generated image is processed for display

This is implemented in the `generate()` function which is annotated with `@spaces.GPU(enable_queue=True)` to ensure proper GPU queuing when multiple users access the demo.

Sources: [app.py:51-114]()

## Example Prompts

The demo includes several example prompts that showcase HART's capabilities:

- "melting apple"
- "neon holography crystal cat"
- "A dog that has been meditating all the time"
- "An astronaut riding a horse on the moon, oil painting by Van Gogh."
- "8k uhd A man looks up at the starry sky, lonely and ethereal, Minimalism, Chaotic composition Op Art"
- "Full body shot, a French woman, Photography, French Streets background, backlighting, rim light, Fujifilm."
- "Steampunk makeup, in the style of vray tracing, colorful impasto, uhd image, indonesian art, fine feather details..."

Sources: [app.py:175-183]()

## Safety Filtering

The demo integrates ShieldGemma-2B to filter unsafe prompts. When an unsafe prompt is detected, it's automatically replaced with the safe default prompt "A red heart." This helps ensure that the demo cannot be used to generate harmful or inappropriate content.

The safety check is implemented in the `generate()` function by calling `safety_check.is_dangerous()` with the prompt:

```python
if safety_check.is_dangerous(safety_checker_tokenizer, safety_checker_model, prompt):
    prompt = "A red heart."
```

Sources: [app.py:66-69](), [README.md:43-47]()

## Troubleshooting

- **CPU Warning**: The demo will display a warning if running on CPU as this will likely result in poor performance
- **Path Configuration**: Ensure that model paths point to the correct locations as described in the setup section
- **CUDA Requirements**: The demo requires CUDA for efficient operation

If you encounter issues with the Gradio demo, check that all required models are properly downloaded and that paths are correctly specified in the command-line arguments.

---

# Page: Command Line Usage

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed instructions for using HART's command line interface for generating images. The command line tools allow for efficient batch generation without the need for a graphical interface. For using the interactive web interface, see [Gradio Demo](#2.2.1).

## Overview

HART provides a Python script (`sample.py`) that enables image generation from text prompts via command line. This interface supports both single prompt and batch processing modes, with various customization options.

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["sample.py"]
    end
    
    subgraph "Core Components"
        TEncoder["Text Encoder\n(Qwen2-VL-1.5B)"]
        Safety["Safety Filter\n(ShieldGemma-2B)"]
        HART["HART Generator"]
    end
    
    Input["User Input\n(Text Prompts)"] --> CLI
    CLI --> Safety
    Safety --> TEncoder
    TEncoder --> HART
    HART --> Output["Generated Images"]
    Output --> OutputDir["Output Directory"]
```

Sources: [README.md:63-84]()

## Basic Usage

### Single Prompt Generation

To generate an image from a single text prompt:

```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b
```

> **Important**: The `--model_path` should point to the `llm` folder under the HART checkpoint directory. For example, if your model is stored at `checkpoints/hart-0.7b-1024px`, then `model_path` should be `checkpoints/hart-0.7b-1024px/llm`.

Sources: [README.md:65-73]()

### Multiple Prompt Generation

To generate images from multiple prompts:

```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt_list ["Prompt1", "Prompt2", "Prompt3"] \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b
```

By default, the generated images will be combined into a grid. To save each image separately, add the `--store_separately` flag.

Sources: [README.md:75-84]()

## Command Line Parameters

The following table lists all available parameters for `sample.py`:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--model_path` | string | Path to the HART model directory (should point to the `llm` folder) | Required |
| `--text_model_path` | string | Path to the Qwen2-VL-1.5B-Instruct model | Required |
| `--prompt` | string | Single text prompt for image generation | Required if not using `--prompt_list` |
| `--prompt_list` | list | List of text prompts for batch image generation | Required if not using `--prompt` |
| `--sample_folder_dir` | string | Directory to save generated images | Required |
| `--shield_model_path` | string | Path to ShieldGemma-2B model for safety filtering | Optional but recommended |
| `--store_separately` | flag | Store each image separately rather than in a grid | False |

Sources: [README.md:65-84]()

## Workflow Diagram

The following diagram illustrates the data flow during command line image generation:

```mermaid
sequenceDiagram
    participant User
    participant Sample as "sample.py"
    participant Safety as "ShieldGemma-2B"
    participant TextEncoder as "Qwen2-VL-1.5B"
    participant HART as "HART Generator"
    participant Filesystem
    
    User->>Sample: Execute with prompt(s)
    
    alt Safety filtering enabled
        Sample->>Safety: Check prompt safety
        Safety-->>Sample: Return safe prompt
    end
    
    Sample->>TextEncoder: Process text prompt
    TextEncoder-->>Sample: Return text embedding
    
    Sample->>HART: Generate image with embedding
    HART-->>Sample: Return generated image
    
    alt Multiple prompts without --store_separately
        Sample->>Sample: Combine images into grid
    end
    
    Sample->>Filesystem: Save image(s) to sample_folder_dir
    Filesystem-->>User: Image(s) available in output directory
```

Sources: [README.md:63-84]()

## Code Architecture

The following diagram shows how the command line parameters map to HART system components:

```mermaid
graph TD
    subgraph "Command Line Parameters"
        ModelPath["--model_path"]
        TextModelPath["--text_model_path"]
        Prompt["--prompt/--prompt_list"]
        ShieldPath["--shield_model_path"]
        OutputDir["--sample_folder_dir"]
        StoreSeparately["--store_separately"]
    end
    
    subgraph "System Components"
        HARTModel["HARTGenerator"]
        TextEncoder["TextEncoder\n(Qwen2-VL)"]
        SafetyFilter["SafetyFilter\n(ShieldGemma)"]
        ImageSaver["ImageSaver"]
    end
    
    ModelPath -->|Initializes| HARTModel
    TextModelPath -->|Initializes| TextEncoder
    ShieldPath -->|Initializes| SafetyFilter
    Prompt -->|Input to| SafetyFilter
    SafetyFilter -->|Filtered prompt| TextEncoder
    TextEncoder -->|Text embedding| HARTModel
    HARTModel -->|Generated image| ImageSaver
    OutputDir -->|Save location| ImageSaver
    StoreSeparately -->|Save mode| ImageSaver
```

Sources: [README.md:65-84]()

## Example Use Cases

### Generating a Nature Scene

```bash
python sample.py --model_path hart-0.7b-1024px/llm \
   --text_model_path Qwen2-VL-1.5B-Instruct \
   --prompt "A serene mountain landscape with a lake reflecting the sunset" \
   --sample_folder_dir ./outputs \
   --shield_model_path shieldgemma-2b
```

### Batch Generation for an Art Project

```bash
python sample.py --model_path hart-0.7b-1024px/llm \
   --text_model_path Qwen2-VL-1.5B-Instruct \
   --prompt_list ["A cubist painting of a city", "An impressionist painting of a garden", "A surrealist painting of dreams"] \
   --sample_folder_dir ./art_project \
   --store_separately \
   --shield_model_path shieldgemma-2b
```

## Safety Considerations

While the `--shield_model_path` parameter is technically optional, it is strongly recommended for filtering out potentially unsafe prompts. HART uses ShieldGemma-2B from Google DeepMind for safety filtering.

Sources: [README.md:40-47]()

## Related Tools

For measuring the performance of HART, you can use the latency profiling tool. For more information on performance benchmarking, see [Benchmarking](#2.2.3).

Sources: [README.md:85-93]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to benchmark the HART system's performance, particularly focusing on latency and throughput measurements. For information about using HART for image generation through the Gradio interface, see [Gradio Demo](#2.2.1). For command line usage, see [Command Line Usage](#2.2.2).

## Purpose

Benchmarking is crucial for understanding the performance characteristics of HART compared to other image generation models. As highlighted in HART's architecture, one of its key advantages is efficiency - claiming **4.5-7.7x** higher throughput and **6.9-13.4x** lower MACs compared to state-of-the-art diffusion models. The benchmarking tools provided in this repository allow you to verify these performance claims and evaluate HART's performance on your own hardware.

Sources: [README.md:1-13]()

## Running Benchmarks

HART provides a dedicated script for latency benchmarking. This script measures the time taken for various stages of the generation process, helping you understand where time is spent during image generation.

### Basic Usage

To run a benchmark, use the `latency_profile.py` script with the required parameters:

```bash
python latency_profile.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2
```

Where:
- `--model_path` should point to the `llm` folder under the pretrained checkpoint (e.g., `checkpoints/hart-0.7b-1024px/llm`)
- `--text_model_path` should point to the Qwen2-VL-1.5B-Instruct model directory

Sources: [README.md:86-93]()

## Benchmark Process

The benchmark process measures key performance metrics across the HART pipeline. Below is a visual representation of what components are being measured:

```mermaid
flowchart TD
    Start["Benchmark Start"] --> TextEnc["Text Encoding\n(Qwen2-VL-1.5B-Instruct)"]
    TextEnc --> ARModel["Autoregressive Model\n(Discrete Token Generation)"]
    ARModel --> DiffModule["Residual Diffusion Module\n(Continuous Token Refinement)"]
    DiffModule --> ImgDec["Image Decoder\n(Final Image Generation)"]
    ImgDec --> End["Benchmark End"]
    
    subgraph "Timing Metrics Collected"
        TextEncTime["Text Encoding Time"]
        ARGenTime["Autoregressive Generation Time"]
        DiffTime["Diffusion Refinement Time"]
        DecTime["Decoding Time"]
        TotalTime["Total Generation Time"]
    end
    
    TextEnc -.-> TextEncTime
    ARModel -.-> ARGenTime
    DiffModule -.-> DiffTime
    ImgDec -.-> DecTime
    Start -- "Measures" --> TotalTime
    End -- "Measures" --> TotalTime
```

Sources: [README.md:86-93]()

## Interpreting Results

When you run the benchmark, you'll receive performance metrics for each component in the HART generation pipeline. These metrics help you understand:

1. **Text Encoding Latency**: Time spent encoding the text prompt using Qwen2-VL-1.5B-Instruct
2. **Autoregressive Generation Latency**: Time spent generating discrete tokens with the AR model
3. **Diffusion Refinement Latency**: Time spent refining continuous tokens with the residual diffusion module
4. **Decoding Latency**: Time spent converting tokens to the final image
5. **Total Generation Time**: End-to-end latency for the complete generation process
6. **Throughput**: Images generated per second (derived from total generation time)

The benchmark results also help you compare HART's performance to other image generation approaches, particularly diffusion models which typically have significantly higher computational requirements.

## Hardware Considerations

Benchmark results will vary significantly based on your hardware configuration. For optimal performance, HART should be run on a CUDA-capable GPU. The custom CUDA kernels in HART (including optimized layer normalization and rotary position embeddings) are designed to maximize performance on NVIDIA GPUs.

```mermaid
graph TD
    subgraph "Hardware Requirements"
        GPU["CUDA-capable GPU"]
        VRAM["Sufficient VRAM"]
        CPU["CPU (for text encoding)"]
        RAM["System RAM"]
    end
    
    subgraph "Performance Factors"
        GPUCompute["GPU Compute Capability"]
        MemBandwidth["Memory Bandwidth"]
        CPUSpeed["CPU Speed (affects text encoding)"]
        PCIe["PCIe Bandwidth"]
    end
    
    GPU --> GPUCompute
    GPU --> MemBandwidth
    CPU --> CPUSpeed
    GPU -- "Data transfer" --> PCIe
    CPU -- "Data transfer" --> PCIe
    
    GPUCompute --> BenchResults["Benchmark Results"]
    MemBandwidth --> BenchResults
    CPUSpeed --> BenchResults
    PCIe --> BenchResults
```

Sources: [README.md:15-27]()

## Comparing with Diffusion Models

A primary benefit of HART is its efficiency compared to diffusion models for high-resolution (1024x1024) image generation. The benchmark results can be used to verify the claims that HART provides:

- **4.5-7.7x** higher throughput
- **6.9-13.4x** lower MACs (Multiply-Accumulate Operations)
- Comparable or better FID (Fréchet Inception Distance) and CLIP scores

When interpreting your benchmark results, consider these factors to evaluate whether HART is delivering the expected performance improvements on your hardware.

Sources: [README.md:11-13]()

## Best Practices for Accurate Benchmarking

To ensure accurate benchmarking results:

1. **Run multiple trials**: Performance can vary between runs, so average across multiple benchmark runs.
2. **Consider warm-up runs**: The first run may include initialization time that subsequent runs don't require.
3. **Monitor GPU utilization**: Ensure other processes aren't competing for GPU resources.
4. **Control for thermal throttling**: Extended benchmarking may cause thermal throttling on some hardware.
5. **Test with representative prompts**: Performance may vary slightly based on prompt complexity.
6. **Run without safety filtering**: For pure performance benchmarking, the latency_profile.py script doesn't include the safety checking step to better isolate the core model performance.

Sources: [README.md:86-93]()

## Troubleshooting

If you encounter issues when benchmarking:

1. **CUDA errors**: Ensure you have installed the CUDA toolkit and properly built the custom CUDA kernels.
2. **Out of memory errors**: HART requires substantial GPU memory; try reducing batch size or using a GPU with more VRAM.
3. **Unexpected latency spikes**: Check for background processes or thermal throttling affecting performance.
4. **Initialization issues**: Verify paths to the model and text encoder are correctly specified.

Sources: [README.md:15-27]()

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a detailed overview of HART's technical implementation, focusing on the core components, architecture, and optimizations that enable efficient high-resolution image generation. It covers the internal workings of the hybrid tokenizer, autoregressive model, residual diffusion module, and CUDA optimizations. For usage instructions, see [Getting Started](#2), and for high-level concepts, see [Overview](#1).

## System Architecture

HART uses a hybrid approach combining autoregressive (AR) modeling with lightweight diffusion to achieve both high quality and efficiency. The system integrates several specialized components working together to transform text prompts into 1024×1024 images.

```mermaid
flowchart TD
    subgraph "External Models"
        ShieldGemma["ShieldGemma-2B\nSafety Filter"]
        Qwen["Qwen2-VL-1.5B-Instruct\nText Encoder"]
    end

    subgraph "HART System"
        HybridTokenizer["HybridTokenizer\nDiscrete + Continuous"]
        ARModel["AutoregressiveModel\nDiscrete token prediction"]
        DiffusionModule["ResidualDiffusionModule\nContinuous refinement"]
        Decoder["ImageDecoder\nLatent to pixel space"]
    end

    TextPrompt["Text Prompt"] --> ShieldGemma
    ShieldGemma --> |"Safe prompt"| Qwen
    Qwen --> |"Text embeddings"| ARModel
    
    ARModel --> |"Discrete tokens"| Decoder
    DiffusionModule --> |"Continuous refinements"| Decoder
    HybridTokenizer --> |"Token decomposition"| ARModel
    HybridTokenizer --> |"Token decomposition"| DiffusionModule
    
    Decoder --> GeneratedImage["1024x1024 Image"]
```

Sources: README.md

## Core Components

HART's implementation consists of three primary technical components that work together to generate high-quality images efficiently.

### Hybrid Tokenizer

The hybrid tokenizer is a key innovation in HART that decomposes autoencoder latents into two components:

1. **Discrete tokens**: Representing the "big picture" aspects of the image
2. **Continuous tokens**: Capturing residual details that cannot be accurately represented by discrete tokens alone

This hybrid approach significantly improves reconstruction quality compared to discrete-only tokenizers, reducing FID from 2.11 to 0.30 on the MJHQ-30K dataset.

```mermaid
flowchart LR
    AutoencoderLatents["Autoencoder Latents"] --> TokenDecomposition["Token Decomposition"]
    TokenDecomposition --> DiscreteTokens["Discrete Tokens\n(Major image features)"]
    TokenDecomposition --> ContinuousTokens["Continuous Tokens\n(Residual details)"]
    DiscreteTokens --> ARModel["Autoregressive Model"]
    ContinuousTokens --> DiffusionModule["Residual Diffusion Module"]
```

Sources: README.md

### Autoregressive Model

The autoregressive model generates discrete tokens sequentially, forming the foundation of the image. This model is designed with a scalable-resolution architecture that can efficiently produce high-resolution (1024×1024) images.

The model architecture includes:

- Transformer-based architecture with causal attention
- Specialized positional encoding for 2D token sequences
- Efficient implementation optimized for long sequences

```mermaid
flowchart TD
    TextEmbeddings["Text Embeddings"] --> Transformer["Transformer Layers"]
    Transformer --> TokenPrediction["Token Prediction Head"]
    TokenPrediction --> DiscretePredictions["Discrete Token Predictions"]
    
    subgraph "Transformer Layer Components"
        SelfAttention["Self-Attention\nwith RoPE"]
        FeedForward["Feed-Forward Network"]
        LayerNorm["Layer Normalization"]
    end
```

Sources: README.md

### Residual Diffusion Module

The residual diffusion module is a lightweight component (only 37M parameters) that refines the continuous tokens to capture fine details that the discrete tokens cannot represent. This module is significantly more efficient than full diffusion models while still providing the detail enhancement benefits.

```mermaid
flowchart LR
    ContinuousTokens["Continuous Tokens"] --> DiffusionProcess["Diffusion Process"]
    DiscreteTokens["Discrete Tokens"] --> ConditioningModule["Conditioning Module"]
    ConditioningModule --> DiffusionProcess
    DiffusionProcess --> RefinedContinuous["Refined Continuous Representation"]
```

Sources: README.md

## CUDA Optimizations

HART implements several CUDA-based optimizations to achieve efficient inference on GPUs, particularly for operations that would otherwise become bottlenecks.

### Layer Normalization and Rotary Position Embeddings

Custom CUDA kernels are implemented for critical operations in the transformer architecture:

1. **Layer Normalization**: Optimized implementation that reduces memory transfers and increases throughput
2. **Rotary Position Embeddings (RoPE)**: Fused implementation that efficiently applies positional information to attention computations

```mermaid
flowchart TD
    subgraph "CUDA Kernel Components"
        LayerNorm["LayerNorm Kernel"]
        RoPE["Rotary Position Embedding Kernel"]
        DispatchUtils["Dispatch Utilities"]
        ReductionUtils["Reduction Utilities"]
        TypeConversion["Type Conversion Utilities"]
    end
    
    DispatchUtils --> LayerNorm
    ReductionUtils --> LayerNorm
    TypeConversion --> LayerNorm
    TypeConversion --> RoPE
    
    LayerNorm --> TransformerLayers["Transformer Layers"]
    RoPE --> TransformerLayers
```

Sources: README.md

### CUDA Utilities

The implementation includes several utility components for efficient CUDA operations:

| Utility Component | Purpose |
|-------------------|---------|
| Dispatch Utilities | Specialized templates for dispatching operations with different data types |
| Reduction Utilities | Efficient parallel reduction operations common in deep learning |
| Type Conversion | Utilities for handling different precision formats (FP16, FP32, BF16) |

These optimizations significantly contribute to HART's performance advantages, enabling 4.5-7.7x higher throughput and 6.9-13.4x lower MACs compared to state-of-the-art diffusion models.

Sources: README.md

## Integration with External Models

HART integrates with two external models to provide a complete image generation pipeline:

```mermaid
flowchart LR
    subgraph "External Components"
        Qwen["Qwen2-VL-1.5B-Instruct"]
        ShieldGemma["ShieldGemma-2B"]
    end
    
    subgraph "Internal Components"
        HARTCore["HART Core System"]
    end
    
    UserPrompt["User Prompt"] --> ShieldGemma
    ShieldGemma --> |"Safe prompt"| Qwen
    Qwen --> |"Text embeddings"| HARTCore
    HARTCore --> GeneratedImage["Generated Image"]
```

### Text Encoding (Qwen2-VL)

Text prompts are encoded using the Qwen2-VL-1.5B-Instruct model, which provides rich text embeddings for conditioning the image generation process. This model is loaded separately and integrated with HART at runtime.

Setup command:
```
git clone https://huggingface.co/mit-han-lab/Qwen2-VL-1.5B-Instruct
```

Sources: README.md

### Safety Filtering (ShieldGemma)

For public deployment, HART integrates with Google DeepMind's ShieldGemma-2B model to filter out potentially unsafe prompts. This is an optional but recommended component for responsible AI deployment.

Setup command:
```
git clone https://huggingface.co/google/shieldgemma-2b
```

Sources: README.md

## Generation Process Data Flow

The following diagram illustrates the complete data flow during the image generation process, from text prompt to final image:

```mermaid
sequenceDiagram
    participant User
    participant Safety as SafetyFilter (ShieldGemma)
    participant TextEnc as TextEncoder (Qwen2-VL)
    participant AR as AutoregressiveModel
    participant Diff as ResidualDiffusion
    participant Decoder as ImageDecoder
    
    User->>Safety: Text prompt
    Safety->>TextEnc: Filtered safe prompt
    TextEnc->>AR: Text embeddings
    
    loop Token Generation
        AR->>AR: Generate discrete tokens autoregressively
    end
    
    AR->>Diff: Condition on discrete tokens
    
    loop Diffusion Steps
        Diff->>Diff: Refine continuous tokens
    end
    
    AR->>Decoder: Discrete tokens
    Diff->>Decoder: Continuous tokens
    Decoder->>User: 1024x1024 image
```

The process works through several stages:
1. The user's text prompt is filtered for safety
2. The filtered prompt is encoded into embeddings by Qwen2-VL
3. The autoregressive model generates discrete tokens sequentially
4. The residual diffusion module refines the continuous tokens
5. Both token types are combined and decoded into the final high-resolution image

Sources: README.md

## Performance Characteristics

HART achieves state-of-the-art performance while maintaining high efficiency:

| Metric | HART Performance | Comparison to Diffusion Models |
|--------|------------------|--------------------------------|
| FID on MJHQ-30K | 5.38 (improved from 7.85) | Outperforms SOTA diffusion models |
| CLIP Score | Higher | Outperforms SOTA diffusion models |
| Throughput | - | 4.5-7.7x higher |
| MACs | - | 6.9-13.4x lower |
| Resolution | 1024x1024 | Comparable to high-end diffusion models |

These metrics demonstrate HART's ability to maintain high visual quality while achieving significant computational efficiency improvements.

Sources: README.md

## Workflow Integration

HART provides several interfaces for integration into different workflows:

```mermaid
flowchart TD
    HARTCore["HART Core System"] --> GradioDemo["Gradio Demo\n(app.py)"]
    HARTCore --> CommandLine["Command Line Interface\n(sample.py)"]
    HARTCore --> Benchmark["Latency Benchmarking\n(latency_profile.py)"]
    
    GradioDemo --> WebInterface["Web Interface\n(Interactive Usage)"]
    CommandLine --> BatchProcessing["Batch Processing\n(Multiple Prompts)"]
    Benchmark --> PerformanceMetrics["Performance Metrics\n(Throughput Analysis)"]
```

Each of these interfaces provides different functionality while using the same underlying HART implementation, making the system versatile for different use cases from interactive demos to batch processing.

Sources: README.md

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the main components that comprise the HART (Hybrid Autoregressive Transformer) system. HART is an innovative approach to image generation that combines autoregressive modeling with a lightweight diffusion module to efficiently generate high-resolution (1024x1024) images. 

For installation instructions, see [Getting Started](#2), and for detailed explanations of individual components, see the respective subsections: [Hybrid Tokenizer](#3.1.1), [Autoregressive Model](#3.1.2), and [Residual Diffusion Module](#3.1.3).

## System Architecture Overview

```mermaid
graph TD
    subgraph "HART Core Components"
        HybridTokenizer["Hybrid Tokenizer"]
        ARModel["Discrete Autoregressive Model (AR-LLM)"]
        DiffusionModule["Residual Diffusion Module (37M params)"]
        ImageDecoder["Image Decoder"]
        
        TextEmbed["Text Embedding"] --> HybridTokenizer
        
        HybridTokenizer --> |"Discrete Tokens"| ARModel
        HybridTokenizer --> |"Continuous Tokens"| DiffusionModule
        
        ARModel --> |"Predicted Discrete Tokens"| ImageDecoder
        DiffusionModule --> |"Refined Continuous Values"| ImageDecoder
        
        ImageDecoder --> OutputImage["Generated 1024x1024 Image"]
    end
    
    subgraph "External Dependencies"
        TextEncoder["Text Encoder\n(Qwen2-VL-1.5B-Instruct)"]
        SafetyFilter["Safety Filter\n(ShieldGemma-2B)"]
    end
    
    UserPrompt["Text Prompt"] --> SafetyFilter
    SafetyFilter --> |"Filtered Safe Prompt"| TextEncoder
    TextEncoder --> |"Encoded Text"| TextEmbed
```

Sources: README.md

## Component Details

### Hybrid Tokenizer

The Hybrid Tokenizer is a key innovation in HART that decomposes autoencoder latents into two components:

1. **Discrete tokens**: Representing the "big picture" elements of the image
2. **Continuous tokens**: Capturing residual details that cannot be represented by discrete tokens

This hybrid approach significantly improves reconstruction fidelity compared to discrete-only tokenizers, reducing FID from 2.11 to 0.30 on the MJHQ-30K dataset.

For detailed implementation, see [Hybrid Tokenizer](#3.1.1).

Sources: README.md

### Autoregressive Model (AR-LLM)

The Autoregressive Model is a transformer-based architecture that generates discrete tokens representing the overall structure and main elements of the image. This model:

- Predicts tokens sequentially in an autoregressive manner
- Utilizes a scalable-resolution approach for 1024px image generation
- Handles the "big picture" elements of the generated image

For detailed implementation, see [Autoregressive Model](#3.1.2).

Sources: README.md

### Residual Diffusion Module

The Residual Diffusion Module is a lightweight component (only 37M parameters) designed to refine the continuous tokens that represent residual details. Key features:

- Much smaller than traditional diffusion models
- Focuses only on enhancing details missed by the discrete representation
- Works in concert with the autoregressive model for optimal image quality

For detailed implementation, see [Residual Diffusion Module](#3.1.3).

Sources: README.md

### Image Decoder

The Image Decoder transforms the combined output from the autoregressive model (discrete tokens) and the residual diffusion module (continuous tokens) into the final high-resolution 1024x1024 pixel image.

## Data Flow During Image Generation

```mermaid
sequenceDiagram
    participant User
    participant SafetyFilter as "ShieldGemma-2B"
    participant TextEncoder as "Qwen2-VL-1.5B-Instruct"
    participant HybridTokenizer as "Hybrid Tokenizer"
    participant ARModel as "Autoregressive Model"
    participant DiffModel as "Residual Diffusion Module"
    participant Decoder as "Image Decoder"
    
    User->>SafetyFilter: Text prompt
    SafetyFilter->>TextEncoder: Filtered safe prompt
    TextEncoder->>HybridTokenizer: Text embedding
    
    Note over HybridTokenizer: Decompose into discrete<br>and continuous tokens
    
    HybridTokenizer->>ARModel: Discrete tokens
    HybridTokenizer->>DiffModel: Continuous tokens
    
    ARModel->>Decoder: Predicted discrete tokens
    DiffModel->>Decoder: Refined continuous values
    
    Decoder->>User: Generated 1024x1024 image
```

Sources: README.md

## Technical Implementation

### Integration with External Models

HART integrates with two key external models:

1. **Text Encoder (Qwen2-VL-1.5B-Instruct)**
   - Used to encode text prompts into embeddings
   - Initialized from the model downloaded from HuggingFace
   - Integration is handled in the sampling workflow

2. **Safety Filter (ShieldGemma-2B)**
   - Filters out potentially unsafe text prompts
   - Optional but recommended for public deployments
   - Integration is handled in the sampling workflow

Sources: README.md

## Code Organization and Performance

The HART model is structured for efficient inference with several key performance characteristics:

- **Throughput**: 4.5-7.7x higher throughput compared to state-of-the-art diffusion models
- **Computational Efficiency**: 6.9-13.4x lower MACs than comparable diffusion models
- **Image Quality**: Competitive or better FID and CLIP scores compared to diffusion models

```mermaid
graph LR
    subgraph "Main Inference Components"
        Sample["sample.py\n(Command-line inference)"]
        App["app.py\n(Gradio demo interface)"]
        LatencyProfile["latency_profile.py\n(Benchmarking)"]
    end
    
    subgraph "Core Model Components"
        HT["Hybrid Tokenizer"]
        AR["Autoregressive Model"]
        DM["Diffusion Module"]
        ID["Image Decoder"]
    end
    
    Sample --> HT
    App --> HT
    LatencyProfile --> HT
    
    HT --> AR
    HT --> DM
    AR --> ID
    DM --> ID
```

Sources: README.md

## Component Interaction Examples

### Command Line Inference

When using HART through the command line interface, components are initialized and interact as follows:

```bash
python sample.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2 \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/ShieldGemma2B
```

The workflow follows these steps:
1. Safety filter checks and filters the prompt
2. Text encoder converts the prompt to embeddings
3. HART components (tokenizer, AR model, diffusion module) generate the image
4. The output is saved to the specified directory

Sources: README.md

### Gradio Demo

The interactive Gradio interface initializes the same core components:

```bash
python app.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2 \
   --shield_model_path /path/to/ShieldGemma2B 
```

This provides a user-friendly web interface while utilizing the same underlying components as the command-line version.

Sources: README.md

## Performance Benchmarking

For performance evaluation, HART provides a benchmarking tool that measures latency across all components:

```bash
python latency_profile.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2
```

This tool helps users understand the performance characteristics of each component in the pipeline and their combined effect on overall system latency.

Sources: README.md

## Summary Table of Core Components

| Component | Main Function | Key Characteristics |
|-----------|--------------|---------------------|
| Hybrid Tokenizer | Decompose autoencoder latents into discrete and continuous tokens | Key innovation for improved reconstruction quality |
| Autoregressive Model | Generate discrete tokens representing image structure | Scalable-resolution for 1024px generation |
| Residual Diffusion Module | Refine continuous tokens for detail enhancement | Lightweight (37M parameters) |
| Image Decoder | Convert tokens to final image | Produces 1024x1024 output images |
| Text Encoder (External) | Convert text prompts to embeddings | Uses Qwen2-VL-1.5B-Instruct model |
| Safety Filter (External) | Filter unsafe prompts | Uses ShieldGemma-2B model |

Sources: README.md

---

# Page: Hybrid Tokenizer

# Hybrid Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Hybrid Tokenizer is a core innovation in HART (Hybrid Autoregressive Transformer) that decomposes autoencoder latents into discrete and continuous components. It directly addresses the key limitation of previous autoregressive image generation models: poor image reconstruction quality due to information loss in discrete tokenization. This page covers the tokenizer's architecture, working mechanism, and role in the HART image generation pipeline. For information about how these tokens are processed, see [Autoregressive Model](#3.1.2) and [Residual Diffusion Module](#3.1.3).

## Concept and Technical Approach

The Hybrid Tokenizer solves a fundamental problem in visual generation: discrete tokens alone cannot faithfully represent the fine details of an image. Instead of using only discrete tokens (as in traditional methods like VAR), the Hybrid Tokenizer uses a dual representation approach:

```mermaid
graph TD
    ImageLatents["Image Latents"] --> HybridTokenizer["Hybrid Tokenizer"]
    HybridTokenizer --> DiscreteTokens["Discrete Tokens<br>(Big Picture Information)"]
    HybridTokenizer --> ContinuousTokens["Continuous Tokens<br>(Residual Fine Details)"]
    
    DiscreteTokens --> ARModel["Autoregressive Model"]
    ContinuousTokens --> DiffusionModule["Residual Diffusion Module"]
```

Sources: README.md

## Working Mechanism

During training, the Hybrid Tokenizer learns to separate image information into:

1. **Discrete Tokens**: These capture the major structural elements and semantic features of the image (the "big picture")
2. **Continuous Tokens**: These preserve the residual fine details that cannot be adequately represented by discrete tokens

During inference, this process enables HART to generate high-quality images by modeling both token types simultaneously:

```mermaid
sequenceDiagram
    participant TextEncoder as "Text Encoder (Qwen2-VL)"
    participant HybridTokenizer as "HybridTokenizer"
    participant DiscreteAR as "Discrete AR Model"
    participant ResidualDiffusion as "Residual Diffusion Module"
    participant ImageDecoder as "Image Decoder"
    
    TextEncoder->>HybridTokenizer: "Text Embeddings"
    HybridTokenizer->>DiscreteAR: "Discrete Tokens"
    HybridTokenizer->>ResidualDiffusion: "Continuous Tokens"
    DiscreteAR->>ImageDecoder: "Discrete Token Predictions" 
    ResidualDiffusion->>ImageDecoder: "Refined Continuous Values"
    ImageDecoder->>Output: "Generated 1024×1024 Image"
```

Sources: README.md

## Performance Improvements

The hybrid tokenization approach provides substantial quantitative improvements over discrete-only approaches:

| Metric | Discrete-Only (VAR) | HART Hybrid Tokenizer | Improvement |
|--------|---------------------|------------------------|-------------|
| Reconstruction FID (MJHQ-30K) | 2.11 | 0.30 | 85.8% better |
| Generation FID | 7.85 | 5.38 | 31% better |

These improvements directly translate to:
- Higher image quality at the same resolution
- Ability to generate 1024×1024 images with quality rivaling diffusion models
- 4.5-7.7× higher throughput than diffusion models
- 6.9-13.4× lower computational requirements (MACs)

Sources: README.md

## Integration in the HART System

The Hybrid Tokenizer serves as a critical bridge in the HART architecture, connecting text understanding with high-quality image generation:

```mermaid
graph TD
    TextPrompt["Text Prompt"] --> TextEncoder["Text Encoder<br>Qwen2-VL-1.5B-Instruct"]
    TextEncoder --> TextEmbeddings["Text Embeddings"]
    TextEmbeddings --> HybridTokenizer["Hybrid Tokenizer"]
    
    HybridTokenizer --> DiscreteTokens["Discrete Tokens"]
    HybridTokenizer --> ContinuousTokens["Continuous Tokens"]
    
    DiscreteTokens --> ARModel["Autoregressive Model"]
    ContinuousTokens --> DiffusionModule["Residual Diffusion Module<br>(37M parameters)"]
    
    ARModel --> ImageDecoder["Image Decoder"]
    DiffusionModule --> ImageDecoder
    
    ImageDecoder --> GeneratedImage["Generated 1024×1024 Image"]
```

Sources: README.md

## Technical Innovation

The Hybrid Tokenizer's approach of splitting information into discrete and continuous components represents a significant advancement in visual generation by:

1. Leveraging the computational efficiency of autoregressive models for the main image structure
2. Using a lightweight diffusion module (only 37M parameters) for the fine details
3. Combining these complementary approaches to achieve both high quality and computational efficiency

This approach overcomes the inherent limitations of both pure autoregressive models (quality issues) and pure diffusion models (computational efficiency issues), enabling HART to generate high-resolution images faster and with less computational resources while maintaining competitive image quality.

Sources: README.md

---

# Page: Autoregressive Model

# Autoregressive Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the discrete autoregressive (AR) model component of the HART system, which is responsible for generating discrete tokens that represent the "big picture" aspects of the image. The AR model is a key component of HART's hybrid approach, working alongside the residual diffusion module to enable high-quality image generation. For information about the hybrid tokenizer that feeds into this model, see [Hybrid Tokenizer](#3.1.1). For details about the residual diffusion module that complements this model, see [Residual Diffusion Module](#3.1.3).

## Position in HART Architecture

```mermaid
graph TD
    subgraph "HART System"
        TextEncoder["Text Encoder\n(Qwen2-VL-1.5B)"] --> |"Text Embedding"| AR["Autoregressive Model"]
        
        subgraph "Hybrid Tokenizer"
            HT["Tokenizer"] --> |"Discrete Tokens"| AR
            HT --> |"Continuous Tokens"| RD["Residual Diffusion\nModule"]
        end
        
        AR --> |"Discrete Token\nPredictions"| ID["Image Decoder"]
        RD --> |"Refined Continuous\nValues"| ID
        
        ID --> |"Generated Image"| Output["1024x1024 Image"]
    end

    style AR fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: README.md

## Autoregressive Model Design

The autoregressive model in HART is designed to generate discrete tokens that capture the main structural elements of the image. It follows a sequential generation approach, predicting each token based on previously generated tokens.

```mermaid
graph TD
    subgraph "Autoregressive Model Architecture"
        Input["Text Embedding + Previous Tokens"] --> |"Input"| Transformer["Transformer Architecture"]
        Transformer --> Prediction["Token Prediction"]
        Prediction --> |"Next Token"| Output["Generated Discrete Tokens"]
        Output --> |"Feedback Loop\n(For Next Position)"| Input
    end

    subgraph "Key Components"
        Transformer --- Attention["Multi-head\nAttention Layers"]
        Transformer --- FFN["Feed-Forward\nNetworks"]
        Transformer --- RoPE["Rotary Position\nEmbedding"]
        Transformer --- LN["Layer Normalization"]
    end
```

Sources: README.md

## Scalable Resolution Design

A distinctive feature of HART's autoregressive model is its scalable-resolution design, which allows it to efficiently generate high-resolution (1024x1024) images while managing computational complexity.

### Token Grid Representation

The autoregressive model operates on a grid of tokens, where each token represents a portion of the image. The model generates these tokens in a predefined sequence.

```mermaid
graph TD
    subgraph "Token Generation Process"
        TextEmb["Text Embedding"] --> TokenGeneration["Token Generation Process"]
        TokenGeneration --> |"Sequential Generation"| TokenGrid["Token Grid (Image Representation)"]
        
        subgraph "Grid Structure"
            T1["Token 1"] --> T2["Token 2"]
            T2 --> T3["Token 3"]
            T3 --> T4["..."]
            T4 --> TN["Token N"]
        end
    end
```

Sources: README.md

## Integration with Other Components

The autoregressive model integrates closely with other HART components to enable efficient image generation:

| Component | Interface with AR Model | Purpose |
|-----------|-------------------------|---------|
| Hybrid Tokenizer | Provides discrete tokens | Splits autoencoder latents into discrete and continuous representations |
| Text Encoder (Qwen2-VL) | Provides text embeddings | Processes text prompts into embeddings that guide image generation |
| Image Decoder | Receives discrete token predictions | Combines discrete and continuous information to generate the final image |
| CUDA Kernels | Optimization for operations | Accelerates key operations like layer normalization and position embeddings |

Sources: README.md

## Technical Implementation Details

### Generation Process

The autoregressive model generates discrete tokens in a sequential manner, following these steps:

```mermaid
sequenceDiagram
    participant Text as "Text Encoder"
    participant AR as "Autoregressive Model"
    participant Decoder as "Image Decoder"
    
    Text->>AR: Text embedding
    Note over AR: Initialize with start token
    
    loop For each position in token grid
        AR->>AR: Generate probability distribution over vocabulary
        AR->>AR: Sample next token
        Note over AR: Update context with new token
    end
    
    AR->>Decoder: Complete set of discrete tokens
```

Sources: README.md

### Performance Characteristics

The autoregressive model is designed for computational efficiency, which is crucial for HART's overall performance advantages compared to diffusion models:

- Enables direct generation of 1024x1024 images
- Contributes to HART's 4.5-7.7x higher throughput compared to diffusion models
- Helps achieve 6.9-13.4x lower MACs (Multiply-Accumulate Operations)
- Works with optimized CUDA operations for layer normalization and rotary position embeddings

Sources: README.md

## Architectural Innovations

The autoregressive model in HART represents an advancement over previous approaches by addressing key limitations:

1. **Image Quality**: By working with the hybrid tokenizer approach, it overcomes the poor reconstruction quality typical of pure discrete tokenizers
2. **Resolution Scalability**: The scalable design allows generation of 1024x1024 images without prohibitive computational costs
3. **Efficiency**: The model architecture enables fast inference while maintaining high image quality

Sources: README.md

## Conclusion

The autoregressive model is a fundamental component of HART's hybrid approach to image generation. By focusing on generating discrete tokens that capture the big picture aspects of the image, it provides the structural foundation that is later refined by the residual diffusion module. This hybrid approach enables HART to achieve high-quality image generation with significantly better computational efficiency than pure diffusion models.

---

# Page: Residual Diffusion Module

# Residual Diffusion Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the Residual Diffusion Module, a key component in HART's hybrid architecture for visual generation. The module is responsible for refining continuous tokens, complementing the discrete token processing handled by the Autoregressive Model (detailed in [Autoregressive Model](#3.1.2)).

## Overview

The Residual Diffusion Module is a lightweight diffusion-based neural network that processes and refines the continuous token components from the Hybrid Tokenizer. Unlike traditional diffusion models that handle the entire image generation process, this module focuses exclusively on modeling residual information that cannot be effectively captured by discrete tokens.

At just 37M parameters, this module is significantly smaller than full diffusion models while still providing critical refinement capabilities that improve the overall image quality of HART's outputs.

```mermaid
graph TD
    subgraph "Hybrid Approach in HART"
        direction LR
        
        Input["Text Embedding"] --> HT["Hybrid Tokenizer"]
        
        HT --> |"Discrete Tokens"| ARM["Discrete Autoregressive Model"]
        HT --> |"Continuous Tokens"| RDM["Residual Diffusion Module"]
        
        ARM --> |"Discrete Token Predictions"| ID["Image Decoder"]
        RDM --> |"Refined Continuous Values"| ID
        
        ID --> Output["Generated Image"]
    end
```

Sources: README.md

## Architecture and Integration

The Residual Diffusion Module works in parallel with the Autoregressive Model and forms a critical part of HART's hybrid approach. This module enables HART to overcome a fundamental limitation of pure autoregressive models: the poor reconstruction quality when using only discrete tokenization.

```mermaid
graph TD
    subgraph "Residual Diffusion Module Flow"
        direction TB
        
        CT["Continuous Tokens\nfrom Hybrid Tokenizer"] --> Diffusion["Diffusion Process"]
        Diffusion --> RCV["Refined Continuous Values"]
        RCV --> IC["Image Construction\n(with Image Decoder)"]
        
        subgraph "Diffusion Process Details"
            direction LR
            Noise["Initial Noise"] --> |"Denoising Steps"| RefVal["Refined Values"]
            TextCond["Text Conditioning"] --> RefVal
        end
    end
```

Sources: README.md

## Technical Specifications

The Residual Diffusion Module is designed to be highly efficient while still providing significant improvements to image quality:

| Characteristic | Specification |
|----------------|---------------|
| Parameter Count | 37 million |
| Primary Function | Refining continuous token components |
| Integration | Parallel processing with Autoregressive Model |
| Input | Continuous tokens from Hybrid Tokenizer |
| Output | Refined continuous values for Image Decoder |
| Architecture Type | Lightweight diffusion model |

The module's small size (37M parameters) is particularly notable when compared to conventional diffusion models which typically have hundreds of millions of parameters. This efficiency contributes significantly to HART's overall speed advantages over pure diffusion approaches.

Sources: README.md

## Performance Contribution

The Residual Diffusion Module plays a crucial role in achieving HART's impressive image quality while maintaining high computational efficiency:

1. **Reconstruction Quality**: Improves reconstruction FID from 2.11 (with discrete-only VAR tokenizer) to 0.30 on MJHQ-30K dataset
2. **Generation Quality**: Contributes to a 31% generation FID improvement (from 7.85 to 5.38)
3. **Computational Efficiency**: Part of HART's overall efficiency advantage with 4.5-7.7x higher throughput and 6.9-13.4x lower MACs compared to state-of-the-art diffusion models

The module demonstrates that modeling residual continuous information, even with a small network, provides substantial improvements to the overall image fidelity while maintaining the speed benefits of the autoregressive approach.

```mermaid
graph LR
    subgraph "Quality Contribution of Residual Diffusion Module"
        direction TB
        
        D["Discrete-only\nApproach"] --> |"FID: 7.85"| Quality1["Lower Quality\nGeneration"]
        
        H["Hybrid Approach\n(with Residual Diffusion)"] --> |"FID: 5.38\n(31% improvement)"| Quality2["Higher Quality\nGeneration"]
        
        R["Reconstruction\nQuality"] --> |"Without RDM:\nFID 2.11"| RQ1["Poor Reconstruction"]
        R --> |"With RDM:\nFID 0.30"| RQ2["Excellent Reconstruction"]
    end
```

Sources: README.md

## Implementation Details

The Residual Diffusion Module uses a specialized architecture that's significantly more lightweight than traditional diffusion models. While maintaining the iterative denoising concept from conventional diffusion models, it focuses exclusively on refining the continuous token components that represent fine details and texture information that discrete tokens cannot effectively capture.

```mermaid
graph TD
    subgraph "Residual Diffusion Module in HART Pipeline"
        direction LR
        
        TE["Text Encoder"] --> |"Text Embeddings"| HT["Hybrid Tokenizer"]
        
        HT --> |"Discrete Tokens"| ARM["Discrete AR Model\n(Main structure)"]
        HT --> |"Continuous Tokens"| RDM["Residual Diffusion Module\n(37M params)"]
        
        ARM --> |"Primary Image Structure"| DEC["Decoder"]
        RDM --> |"Fine Details & Texture"| DEC
        
        DEC --> IMG["1024x1024 Output Image"]
    end
```

Sources: README.md

## Key Benefits

The Residual Diffusion Module exemplifies HART's hybrid approach to achieving the best of both worlds:

1. **Quality**: Achieves diffusion-like image quality with the help of continuous token refinement
2. **Speed**: Maintains the throughput advantages of autoregressive models by limiting diffusion to just the residual components
3. **Efficiency**: Uses far fewer parameters (37M) than typical diffusion models
4. **Reconstruction**: Dramatically improves reconstruction quality (FID from 2.11 to 0.30)

This module is a key innovation that enables HART to achieve state-of-the-art results in visual generation while maintaining significant efficiency advantages.

Sources: README.md

## Summary

The Residual Diffusion Module in HART represents an elegant solution to the limitations of pure autoregressive image generation models. By focusing a small diffusion model exclusively on refining continuous token components (representing details that discrete tokens struggle to capture), HART achieves excellent image quality while maintaining the computational efficiency advantages of autoregressive approaches.

The module's design demonstrates that the hybrid approach can successfully combine the strengths of both autoregressive models (efficiency and throughput) and diffusion models (image quality and fidelity) while minimizing their respective weaknesses.

---

# Page: CUDA Optimizations

# CUDA Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hart/kernels/csrc/common/dispatch_utils.h](hart/kernels/csrc/common/dispatch_utils.h)
- [hart/kernels/csrc/common/reduction_utils.cuh](hart/kernels/csrc/common/reduction_utils.cuh)
- [hart/kernels/csrc/common/utils.cuh](hart/kernels/csrc/common/utils.cuh)
- [hart/kernels/csrc/pybind.cpp](hart/kernels/csrc/pybind.cpp)

</details>



This page provides an overview of the CUDA optimizations implemented in the HART system to achieve efficient high-resolution image generation. These optimizations are critical for achieving the performance targets of the model while maintaining high-quality outputs. For specific details about Layer Normalization and Rotary Position Embedding (RoPE) implementations, see [Layer Normalization and RoPE](#3.2.1). For information about utility functions, see [CUDA Utilities](#3.2.2).

## CUDA Optimization Architecture

The HART system leverages custom CUDA kernels to accelerate computationally intensive operations, particularly in the autoregressive and diffusion components of the model. These optimizations are built on a foundation of utilities for type dispatching, reduction operations, and type conversions.

```mermaid
graph TD
    subgraph "HART System"
        direction TB
        HARTCore["HART Core Model"]
        AR["Discrete Autoregressive Model"]
        Diffusion["Residual Diffusion Module"]
        HARTCore --> AR
        HARTCore --> Diffusion
    end
    
    subgraph "CUDA Optimization Layer"
        direction TB
        CUDAKernels["Custom CUDA Kernels"]
        DispatchUtils["Dispatch Utilities\ndispatch_utils.h"]
        ReductionUtils["Reduction Utilities\nreduction_utils.cuh"]
        TypeConversions["Type Conversions\nutils.cuh"]
        RoPE["Rotary Position Embedding\nfused_rope.h"]
        LayerNorm["Layer Normalization\nlayernorm.h"]
        
        CUDAKernels --> DispatchUtils
        CUDAKernels --> ReductionUtils
        CUDAKernels --> TypeConversions
        CUDAKernels --> RoPE
        CUDAKernels --> LayerNorm
    end
    
    subgraph "Python Interface"
        direction TB
        PyBindInterface["PyBind Interface\npybind.cpp"]
    end
    
    AR --> CUDAKernels
    Diffusion --> CUDAKernels
    CUDAKernels --> PyBindInterface
```

Sources: [hart/kernels/csrc/pybind.cpp]()

## Key CUDA Components

### 1. Dispatch Utilities

The dispatch utilities provide a type-safe way to handle different floating-point types (Float, Half, BFloat16) in CUDA kernels. This is crucial for maintaining flexibility in precision while optimizing for performance.

```mermaid
graph LR
    subgraph "Dispatch Utilities"
        direction TB
        DispatchMacros["VLLM_DISPATCH_* Macros"]
        FloatingTypes["Floating Point Types"]
        
        DispatchMacros --> FloatingTypes
        FloatingTypes --> Float["Float (32-bit)"]
        FloatingTypes --> Half["Half (16-bit)"]
        FloatingTypes --> BFloat16["BFloat16 (16-bit)"]
    end
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h]()

The dispatch utilities are implemented through macros that provide a consistent interface for handling different data types:

- `VLLM_DISPATCH_CASE_FLOATING_TYPES`: Handles Float, Half, and BFloat16 types
- `VLLM_DISPATCH_FLOATING_TYPES`: Dispatches kernels based on the input type

These utilities enable the HART system to leverage lower precision types (Half and BFloat16) for improved memory efficiency and computational throughput when appropriate, while maintaining the option for higher precision (Float) when needed for numerical stability.

### 2. Reduction Utilities

Reduction operations (like sum and max) are common in deep learning models, especially for normalization layers. The `reduction_utils.cuh` file provides optimized implementations of these operations for CUDA.

```mermaid
graph TD
    subgraph "Reduction Utilities"
        direction TB
        WarpReductions["Warp-Level Reductions"]
        BlockReductions["Block-Level Reductions"]
        
        WarpReductions --> WarpReduceSum["warpReduceSum"]
        WarpReductions --> WarpReduceSumV2["warpReduceSumV2"]
        WarpReductions --> WarpReduceMax["warpReduceMax"]
        
        BlockReductions --> BlockReduceSum["blockReduceSum"]
        BlockReductions --> BlockAllReduceSum["blockAllReduceSum"]
        BlockReductions --> BlockReduceSumV2["blockReduceSumV2"]
        BlockReductions --> BlockReduceMax["blockReduceMax"]
        BlockReductions --> BlockAllReduceMax["blockAllReduceMax"]
        
        WarpReductions --> BlockReductions
    end
```

Sources: [hart/kernels/csrc/common/reduction_utils.cuh]()

Key reduction utilities include:

- **Warp-level reductions**: Optimized for reducing values within a CUDA warp (32 threads)
  - `warpReduceSum`: Sums values across a warp
  - `warpReduceMax`: Finds maximum value across a warp

- **Block-level reductions**: Optimized for reducing values across a CUDA block
  - `blockReduceSum`: Sums values across a block
  - `blockReduceMax`: Finds maximum value across a block
  - `blockAllReduceSum`/`blockAllReduceMax`: Variants that store the result in all threads

These utilities leverage CUDA's shared memory and warp-level primitives (like `__shfl_xor_sync`) to efficiently perform reduction operations with minimal synchronization overhead.

### 3. Type Conversions

The `utils.cuh` file provides utilities for converting between different data types, which is essential for mixed-precision operations:

```mermaid
graph LR
    subgraph "Type Conversion Utilities"
        direction TB
        FloatTypeConverter["FloatTypeConverter"]
        CUDACast["cuda_cast<T_OUT, T_IN>"]
        CUDASum["cuda_sum<To, Ti>"]
        CUDAMax["cuda_max<To, Ti>"]
        CUDAAbs["cuda_abs<T>"]
        
        FloatTypeConverter --> HalfConv["at::Half → half"]
        FloatTypeConverter --> BF16Conv["at::BFloat16 → __nv_bfloat16"]
        FloatTypeConverter --> FloatConv["float → float"]
        
        CUDACast --> TypeConversions["Various Type Conversions"]
    end
```

Sources: [hart/kernels/csrc/common/utils.cuh]()

Key type conversion utilities include:

- `FloatTypeConverter`: Converts between PyTorch and CUDA types
- `cuda_cast`: Template function for casting between different CUDA types
- `cuda_sum`: Computes the sum of elements in vector types and casts to the output type
- `cuda_max`: Finds the maximum value in vector types and casts to the output type
- `cuda_abs`: Computes the absolute value for different types

These utilities handle conversions between various types including:
- Single precision (float)
- Half precision (half)
- BFloat16 (__nv_bfloat16)
- Vector types (float2, half2, __nv_bfloat162)
- Integer types (int8_t, int16_t)

## Python Interface

The CUDA optimizations are exposed to Python through PyBind11 bindings, allowing the HART system to seamlessly integrate high-performance CUDA kernels with the Python codebase.

```mermaid
graph TD
    subgraph "Python Binding Layer"
        direction TB
        PyBindModule["TORCH_EXTENSION_NAME Module"]
        FusedRopeFwd["fused_rope_forward_func"]
        FusedRopePos["fused_rope_with_pos_forward_func"]
        FusedRopeBwd["fused_rope_backward_func"]
        RMSNorm["rms_norm"]
        
        PyBindModule --> FusedRopeFwd
        PyBindModule --> FusedRopePos
        PyBindModule --> FusedRopeBwd
        PyBindModule --> RMSNorm
    end
    
    subgraph "CUDA Implementation"
        direction TB
        RoPEImpl["RoPE Implementation"]
        LayerNormImpl["LayerNorm Implementation"]
    end
    
    FusedRopeFwd --> RoPEImpl
    FusedRopePos --> RoPEImpl
    FusedRopeBwd --> RoPEImpl
    RMSNorm --> LayerNormImpl
```

Sources: [hart/kernels/csrc/pybind.cpp]()

The Python bindings expose the following CUDA-optimized functions:

| Function | Description |
|----------|-------------|
| `fused_rope_forward_func` | Forward pass for fused Rotary Position Embedding |
| `fused_rope_with_pos_forward_func` | Forward pass for fused RoPE with B,S,D embedding |
| `fused_rope_backward_func` | Backward pass for fused Rotary Position Embedding |
| `rms_norm` | Root Mean Square Normalization with optional quantization |

## Performance Impact

The CUDA optimizations in HART provide significant performance benefits:

1. **Fusion of Operations**: Fused operations like `fused_rope_forward_func` reduce memory bandwidth requirements by combining multiple operations into a single kernel.

2. **Efficient Reduction Operations**: The optimized reduction utilities ensure efficient computation of statistics needed for normalization layers.

3. **Type Flexibility**: Support for different precision types allows for memory-efficient computations with lower precision types when appropriate.

4. **Kernel Specialization**: Custom CUDA kernels are specialized for the specific operations needed in HART, avoiding overhead from more general implementations.

These optimizations are particularly important for the autoregressive component of HART, where computational efficiency directly impacts generation speed and throughput.

## Integration with HART Architecture

```mermaid
graph TD
    subgraph "HART Pipeline"
        direction TB
        TextEncoder["Text Encoder\nQwen2-VL-1.5B-Instruct"]
        HybridTokenizer["Hybrid Tokenizer"]
        ARModel["Discrete Autoregressive Model"]
        DiffusionModule["Residual Diffusion Module"]
        ImageDecoder["Image Decoder"]
        
        TextEncoder --> HybridTokenizer
        HybridTokenizer --> ARModel
        HybridTokenizer --> DiffusionModule
        ARModel --> ImageDecoder
        DiffusionModule --> ImageDecoder
    end
    
    subgraph "CUDA Optimization Impact"
        direction TB
        RoPEOptimization["RoPE Optimization"]
        LayerNormOptimization["Layer Norm Optimization"]
        ReductionOptimization["Reduction Optimization"]
    end
    
    ARModel --> RoPEOptimization
    ARModel --> LayerNormOptimization
    ARModel --> ReductionOptimization
    DiffusionModule --> LayerNormOptimization
    DiffusionModule --> ReductionOptimization
```

Sources: [hart/kernels/csrc/pybind.cpp](), [hart/kernels/csrc/common/reduction_utils.cuh]()

The CUDA optimizations are integrated into the HART architecture to accelerate key components:

1. The autoregressive model benefits from optimized RoPE and layer normalization operations, which are critical for transformer-based architectures.

2. The residual diffusion module leverages the efficient reduction operations and layer normalization for processing continuous tokens.

3. Both components benefit from the type conversion utilities that enable flexible precision handling throughout the pipeline.

By targeting these computationally intensive operations with custom CUDA kernels, HART achieves efficient high-resolution image generation with high throughput.

---

# Page: Layer Normalization and RoPE

# Layer Normalization and RoPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hart/kernels/csrc/layernorm/layernorm.h](hart/kernels/csrc/layernorm/layernorm.h)
- [hart/kernels/csrc/layernorm/layernorm_kernels.cu](hart/kernels/csrc/layernorm/layernorm_kernels.cu)
- [hart/kernels/csrc/pybind.cpp](hart/kernels/csrc/pybind.cpp)

</details>



This document covers the CUDA-optimized implementations of Layer Normalization (specifically Root Mean Square Normalization) and Rotary Position Embedding (RoPE) in the HART system. These optimizations are critical components for improving the performance of the transformer architecture while maintaining computational efficiency.

For information about other CUDA utilities, see [CUDA Utilities](#3.2.2).

## Overview

Layer Normalization and Rotary Position Embeddings are essential components in modern transformer architectures:

- **RMS Normalization**: A variant of layer normalization that normalizes by the root mean square of the activations, helping stabilize training and inference in deep neural networks.
- **Rotary Position Embedding (RoPE)**: A technique that encodes positional information directly into the attention mechanism through a rotation matrix, providing better position awareness without separate position embeddings.

Both of these operations are performance-critical in transformer inference, especially for generative tasks, and have been optimized using custom CUDA kernels in HART.

Sources: [hart/kernels/csrc/pybind.cpp:8-18]()

## RMS Normalization

### Implementation Details

RMS Normalization is implemented as a CUDA kernel for maximum performance. Unlike traditional layer normalization, RMS norm only normalizes by the root mean square of the activations without centering the data, making it more computationally efficient.

```mermaid
graph TD
    subgraph "RMS Normalization Process"
        direction TB
        Input["Input Tensor\n[num_tokens, hidden_size]"] --> SquareSum["Square Each Value"]
        SquareSum --> MeanCalculation["Calculate Mean of Squared Values"]
        MeanCalculation --> RootOperation["Apply Root Operation\nwith Epsilon Added"]
        RootOperation --> NormalizeTensor["Normalize Input by\nRoot Mean Square"]
        NormalizeTensor --> ScaleByWeight["Scale by Weight Parameter"]
        ScaleByWeight --> Output["Output Tensor\n[num_tokens, hidden_size]"]
    end
```

The CUDA kernel implementation follows these steps:
1. Calculate the sum of squares for each token across the hidden dimension
2. Compute the root mean square with an epsilon added for numerical stability
3. Normalize the input by this value
4. Scale by the weight parameter

The optimization includes using shared memory for the variance calculation and block reduction for efficient parallel summation.

Sources: [hart/kernels/csrc/layernorm/layernorm_kernels.cu:21-50](), [hart/kernels/csrc/layernorm/layernorm.h:12-15]()

### Kernel Implementation

The RMS norm kernel supports both standard floating-point output and quantized output (to int8), which is controlled by a template parameter. This flexibility allows for further optimization in quantized models.

```mermaid
flowchart LR
    subgraph "RMS Norm Function Call Flow"
        direction TB
        PyCall["Python API Call\nrms_norm()"] --> CppBinding["Python Binding\npybind.cpp"]
        CppBinding --> Dispatch["Type Dispatch\nVLLM_DISPATCH_FLOATING_TYPES"]
        Dispatch --> KernelLaunch["CUDA Kernel Launch\nrms_norm_kernel"]
        KernelLaunch --> Execution["Kernel Execution\non CUDA Stream"]
    end
```

Key elements of the implementation:
- Uses block reduction for efficient parallel summation
- Supports both floating-point and quantized (int8) outputs
- Thread block size is dynamically determined based on hidden size (capped at 1024)
- Inputs and outputs are organized as `[num_tokens, hidden_size]` tensors

Sources: [hart/kernels/csrc/layernorm/layernorm_kernels.cu:53-74]()

## Rotary Position Embedding (RoPE)

### Implementation Overview

Rotary Position Embedding (RoPE) applies a rotation matrix to query and key tensors in the attention mechanism, which encodes relative positional information. HART implements fused versions of RoPE operations that combine position embedding with other operations for better performance.

```mermaid
graph TD
    subgraph "RoPE Operations in HART"
        direction TB
        Input["Input: Query/Key\nTensors"] --> FusedRoPE["Fused RoPE Forward\nOperation"]
        FusedRoPE --> Output["Output: Position-aware\nQuery/Key Tensors"]
        
        Grad["Gradient from Next Layer"] --> BackwardRoPE["Fused RoPE Backward\nOperation"]
        BackwardRoPE --> InputGrad["Gradient for Input"]
        
        Input2["Input Tensor"] --> PosRoPE["RoPE with Explicit\nPosition Information"]
        PosRoPE --> Output2["Position-Encoded Output"]
    end
```

The HART system provides three main RoPE operations:
1. `fused_rope_forward_func`: Main forward function for applying RoPE
2. `fused_rope_backward_func`: Backward function for gradient calculation
3. `fused_rope_with_pos_forward_func`: Forward function that works with explicit position information in a B,S,D embedding format

Sources: [hart/kernels/csrc/pybind.cpp:9-12]()

## Python API

The CUDA implementations are exposed to Python through PyBind11, making them accessible from the rest of the HART codebase.

```mermaid
graph TD
    subgraph "Integration with Python"
        direction TB
        PythonCode["HART Python\nModel Code"] --> PythonAPI["Python API Functions"]
        PythonAPI --> PyBind["PyBind11 Interface\npybind.cpp"]
        
        subgraph "CUDA Kernel Implementations"
            RMSNorm["RMS Norm Implementation\nlayernorm_kernels.cu"]
            RoPEImpl["RoPE Implementation\nfused_rope.h/fused_rope_with_pos.h"]
        end
        
        PyBind --> RMSNorm
        PyBind --> RoPEImpl
    end
```

### Python API Functions

The exported functions through PyBind11 are:

| Function Name | Purpose | Parameters |
|---------------|---------|------------|
| `rms_norm` | Apply Root Mean Square Normalization | `out`: output tensor<br>`input`: input tensor<br>`weight`: weight parameter<br>`epsilon`: numerical stability term<br>`use_quant`: whether to use int8 quantization |
| `fused_rope_forward_func` | Forward pass for RoPE | Applies rotary position embedding |
| `fused_rope_backward_func` | Backward pass for RoPE | Computes gradients for RoPE |
| `fused_rope_with_pos_forward_func` | RoPE with explicit position info | Applies RoPE with B,S,D embedding format |

Sources: [hart/kernels/csrc/pybind.cpp:8-18]()

## Performance Considerations

These optimized implementations provide several performance benefits:

1. **Reduced Memory Bandwidth Usage**: Fused operations reduce the number of memory reads/writes
2. **Parallelism**: Efficient use of CUDA threads for parallelization
3. **Quantization Support**: Optional int8 quantization in RMS norm for further optimization
4. **CUDA Stream Integration**: Operations use the current CUDA stream for proper scheduling

The RMS normalization kernel in particular uses shared memory for the intermediate variance calculation, which reduces global memory access and improves performance.

Sources: [hart/kernels/csrc/layernorm/layernorm_kernels.cu:27-38]()

## Usage Example

To use these optimized functions in Python code:

```python
# Import the CUDA kernels module
from hart.kernels import cuda_kernels

# Example of using RMS Normalization
output_tensor = torch.empty_like(input_tensor)  # or torch.empty_like(input_tensor, dtype=torch.int8) for quantized
cuda_kernels.rms_norm(
    out=output_tensor,
    input=input_tensor,
    weight=weight_tensor,
    epsilon=1e-5,
    use_quant=False  # Set to True for int8 quantization
)

# Example of using RoPE
position_embedded_tensor = cuda_kernels.fused_rope_forward_func(input_tensor, ...)
```

The actual usage in the HART codebase likely wraps these functions in PyTorch modules or operations for easier integration with the overall model architecture.

Sources: [hart/kernels/csrc/pybind.cpp:14-17]()

---

# Page: CUDA Utilities

# CUDA Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hart/kernels/csrc/common/dispatch_utils.h](hart/kernels/csrc/common/dispatch_utils.h)
- [hart/kernels/csrc/common/reduction_utils.cuh](hart/kernels/csrc/common/reduction_utils.cuh)
- [hart/kernels/csrc/common/utils.cuh](hart/kernels/csrc/common/utils.cuh)

</details>



This page documents the CUDA utility functions and optimizations employed in the HART system. These utilities provide foundational support for efficient GPU execution of the HART model's computational components. For information on the specific Layer Normalization and RoPE implementations that use these utilities, see [Layer Normalization and RoPE](#3.2.1).

## Overview

The HART system uses several CUDA optimization utilities organized into three main categories:

1. **Dispatch Utilities**: Type-aware dispatching mechanisms for creating specialized CUDA kernels
2. **Reduction Utilities**: Efficient algorithms for parallel reduction operations across threads
3. **Type Conversion Utilities**: Functions for converting between different numeric types with minimal overhead

These utilities form the foundation for implementing high-performance CUDA kernels throughout the HART codebase.

```mermaid
graph TD
    subgraph "HART CUDA Utilities"
        direction TB
        DispatchUtils["Dispatch Utilities\n(dispatch_utils.h)"]
        ReductionUtils["Reduction Utilities\n(reduction_utils.cuh)"]
        TypeConvUtils["Type Conversion Utilities\n(utils.cuh)"]
    end
    
    subgraph "Kernel Implementations"
        LayerNorm["Layer Normalization\n(layernorm_kernels.cu)"]
        RoPE["Rotary Position Embedding\n(fused_rope.h)"]
    end
    
    subgraph "Python Interface"
        PyBind["PyBind Interface\n(pybind.cpp)"]
        PyModels["HART Python Models"]
    end
    
    DispatchUtils --> LayerNorm
    ReductionUtils --> LayerNorm
    TypeConvUtils --> LayerNorm
    TypeConvUtils --> RoPE
    
    LayerNorm & RoPE --> PyBind
    PyBind --> PyModels
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h](), [hart/kernels/csrc/common/reduction_utils.cuh](), [hart/kernels/csrc/common/utils.cuh]()

## Dispatch Utilities

The dispatch utilities provide macros for creating specialized CUDA kernels for different data types without duplicating code. They are adapted from PyTorch's dispatching system.

### Key Components

- `VLLM_DISPATCH_CASE_FLOATING_TYPES`: Macro that handles dispatching for different floating-point types (Float, Half, BFloat16)
- `VLLM_DISPATCH_FLOATING_TYPES`: Higher-level macro that creates a switch statement for type-based dispatching

### Implementation

The dispatch utilities are implemented in [hart/kernels/csrc/common/dispatch_utils.h:7-13](), providing a clean way to create specialized kernels for different data types:

```mermaid
graph TD
    subgraph "VLLM_DISPATCH_FLOATING_TYPES"
        Dispatcher["Type Switch\n(based on input tensor type)"]
        Float["Float Implementation"]
        Half["Half Implementation"]
        BFloat16["BFloat16 Implementation"]
        
        Dispatcher --> Float
        Dispatcher --> Half
        Dispatcher --> BFloat16
    end
    
    KernelTemplate["Kernel Template Code"] --> Dispatcher
    Float & Half & BFloat16 --> CompiledKernel["Specialized Compiled Kernel"]
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h]()

## Reduction Utilities

Reduction utilities provide efficient parallel algorithms for operations like sum and max across threads in a CUDA block or warp. These are critical for operations like layer normalization that need to compute statistics across tensor dimensions.

### Key Functions

| Function | Purpose | Level |
|----------|---------|-------|
| `warpReduceSum` | Sum values across threads in a warp | Warp |
| `blockReduceSum` | Sum values across all threads in a block | Block |
| `blockAllReduceSum` | Sum values and make result available to all threads | Block |
| `warpReduceMax` | Find maximum value across threads in a warp | Warp |
| `blockReduceMax` | Find maximum value across all threads in a block | Block |
| `blockAllReduceMax` | Find maximum value and make it available to all threads | Block |
| `warpReduceSumV2` | Sum multiple values across threads in a warp | Warp |
| `blockReduceSumV2` | Sum multiple values across all threads in a block | Block |

### Implementation Details

The reduction utilities use CUDA's warp-level primitives like `__shfl_xor_sync` for efficient communication between threads. For block-level reductions, they use a two-step approach:

1. First reduce within each warp
2. Then reduce across warps using shared memory

This approach minimizes thread synchronization overhead and maximizes parallel efficiency.

```mermaid
flowchart TD
    subgraph "Block Reduction Pattern"
        direction TB
        Thread1["Thread Values"] --> WarpRed1["Warp Reduction\n(warpReduceSum)"]
        Thread2["Thread Values"] --> WarpRed2["Warp Reduction\n(warpReduceSum)"]
        Thread3["Thread Values"] --> WarpRed3["Warp Reduction\n(warpReduceSum)"]
        
        WarpRed1 & WarpRed2 & WarpRed3 --> SharedMem["Shared Memory\n(warp results)"]
        
        SharedMem --> FinalRed["Final Reduction\n(first threads of each warp)"]
        FinalRed --> Result["Reduction Result"]
    end
```

Sources: [hart/kernels/csrc/common/reduction_utils.cuh:22-153]()

## Type Conversion Utilities

The type conversion utilities provide functions for efficiently converting between different numeric types in CUDA kernels. These are essential for mixed-precision operations and for handling different input tensor types.

### Key Components

- `FloatTypeConverter`: Converts between PyTorch and CUDA data types
- `num_elems`: Indicates the number of elements in a vector type 
- `packed_as`: Facilitates packing and unpacking of types (e.g., half to half2)
- `cuda_cast`: Template functions for type conversions with special handling for different combinations
- `ldg`: Wrapper around CUDA's `__ldg` for efficient global memory access

### Type Conversion Paths

```mermaid
graph TD
    subgraph "CUDA Type Conversion System"
        direction TB
        PyTorchTypes["PyTorch Types\n(at::Half, at::BFloat16, float)"]
        CUDATypes["CUDA Types\n(half, __nv_bfloat16, float)"]
        VectorTypes["Vector Types\n(half2, __nv_bfloat162, float2)"]
        
        PyTorchTypes <--"FloatTypeConverter"--> CUDATypes
        CUDATypes <--"packed_as"--> VectorTypes
        VectorTypes <--"cuda_cast"--> CUDATypes
    end
```

### Common Operations

The utility file also provides template implementations for common operations on different data types:

- `cuda_sum`: Computes the sum of elements in a vector type
- `cuda_max`: Finds the maximum value in a vector type or between two values
- `cuda_abs`: Computes the absolute value for various types

These operations handle the nuances of different data types, including vector types like half2 and float2.

Sources: [hart/kernels/csrc/common/utils.cuh:14-495]()

## Usage in HART System

The CUDA utilities are primarily used in the implementation of performance-critical operations in the HART model:

1. **Layer Normalization**: Uses reduction utilities to compute mean and variance, and type conversion utilities to handle different precision levels.

2. **Rotary Position Embeddings (RoPE)**: Uses dispatch and type conversion utilities to implement efficient position encoding.

3. **Autoregressive Model**: The discrete autoregressive model component relies on these optimizations for efficient processing of discrete tokens.

4. **Residual Diffusion Module**: The continuous token processing in the residual diffusion module also benefits from these optimizations.

```mermaid
graph TD
    subgraph "HART Core Components"
        ARModel["Discrete Autoregressive Model"]
        DiffusionModule["Residual Diffusion Module"]
    end
    
    subgraph "CUDA Optimized Operations"
        LayerNorm["Layer Normalization"]
        RoPE["Rotary Position Embedding"]
    end
    
    subgraph "CUDA Utilities"
        DispatchUtils["Dispatch Utilities"]
        ReductionUtils["Reduction Utilities"]
        TypeConvUtils["Type Conversion Utilities"]
    end
    
    ARModel --> LayerNorm & RoPE
    DiffusionModule --> LayerNorm
    
    LayerNorm --> DispatchUtils & ReductionUtils & TypeConvUtils
    RoPE --> DispatchUtils & TypeConvUtils
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h](), [hart/kernels/csrc/common/reduction_utils.cuh](), [hart/kernels/csrc/common/utils.cuh]()

## Performance Considerations

These CUDA utilities contribute to HART's overall performance in several ways:

1. **Reduced Memory Bandwidth**: Through efficient type conversion and packing operations
2. **Minimized Thread Synchronization**: Using warp-level primitives and optimized reduction patterns
3. **Precision Flexibility**: Supporting multiple precision levels (float, half, bfloat16) with minimal overhead
4. **Compiler Optimization**: Using templates and macros to allow for compiler optimizations and specializations

By building on these foundational utilities, HART achieves high-performance image generation while maintaining computational efficiency.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the external models and libraries that HART relies on to function. It focuses on the key dependencies required for text processing, safety filtering, and image generation. For information about installation and setup, see [Getting Started](#2).

## Overview

HART requires several external components to operate fully, particularly for text processing and safety filtering. The system architecture is designed to be modular, allowing these external models to be integrated seamlessly with the core HART image generation pipeline.

```mermaid
graph TD
    subgraph "External Dependencies"
        Qwen["Qwen2-VL-1.5B-Instruct Text Encoder"]
        Shield["ShieldGemma-2B Safety Filter"]
        PyT["PyTorch"]
        Grad["Gradio"]
        Trans["Transformers"]
    end

    subgraph "HART Core Components"
        Tok["Hybrid Tokenizer"]
        AR["Autoregressive Model"]
        Diff["Residual Diffusion Module"]
        Dec["Image Decoder"]
    end

    User["User"] -->|"Text Prompt"| UI["User Interface"]
    UI --> Shield
    Shield -->|"Safe Prompt"| Qwen
    Qwen -->|"Text Embeddings"| Tok
    Tok --> AR
    Tok --> Diff
    AR --> Dec
    Diff --> Dec
    Dec -->|"Generated Image"| UI
    UI --> User
```

Sources: [README.md:29-45](), [app.py:66-90]()

## Key External Models

HART integrates two main external models to handle text processing and safety filtering before image generation occurs.

### Text Encoding: Qwen2-VL-1.5B-Instruct

The Qwen2-VL-1.5B-Instruct model serves as the text encoder for HART, converting user text prompts into embeddings that the HART model can process.

**Role in HART:**
- Processes and encodes user text prompts
- Generates embeddings that serve as conditioning for the image generation process
- Acts as the interface between natural language and HART's visual generation capabilities

**Integration Details:**
- Loaded using HuggingFace's Transformers library
- Operates in half-precision (float16) to optimize memory usage
- Maximum token length configurable (default: 300)

```mermaid
sequenceDiagram
    participant User
    participant TextEncoder as "Qwen2-VL-1.5B-Instruct"
    participant HART as "HART Generator"
    
    User->>TextEncoder: Text Prompt
    Note over TextEncoder: Tokenization
    Note over TextEncoder: Embedding Generation
    TextEncoder->>HART: Text Embeddings
    Note over HART: Image Generation Process
    HART->>User: Generated Image
```

Sources: [app.py:160-166](), [README.md:29-33]()

### Safety Filtering: ShieldGemma-2B

HART uses Google DeepMind's ShieldGemma-2B model to filter out potentially unsafe prompts before they are processed.

**Role in HART:**
- Analyzes user prompts for unsafe content
- Replaces unsafe prompts with a safe default ("A red heart")
- Acts as a gatekeeper to ensure responsible use of the system

**Integration Details:**
- Loaded using HuggingFace's Transformers library
- Operates in bfloat16 precision
- Implemented as an optional but recommended component for public-facing deployments

```mermaid
flowchart TD
    UserPrompt["User Prompt"] --> Safety["ShieldGemma-2B\nsafety_check.is_dangerous()"]
    Safety -->|"Safe"| TextEncoder["Qwen2-VL-1.5B-Instruct"]
    Safety -->|"Unsafe"| DefaultPrompt["Default Safe Prompt:\n'A red heart'"]
    DefaultPrompt --> TextEncoder
    TextEncoder --> HART["HART Generator"]
```

Sources: [app.py:168-173](), [app.py:66-69](), [README.md:41-47]()

## Integration Workflow

The diagram below shows how external dependencies are initialized and integrated into the HART workflow:

```mermaid
sequenceDiagram
    participant App as "Gradio App/CLI"
    participant Safety as "ShieldGemma-2B"
    participant Text as "Qwen2-VL-1.5B"
    participant HART as "HART Model"
    
    Note over App,HART: Initialization Phase
    App->>Safety: Load tokenizer & model
    App->>Text: Load tokenizer & model
    App->>HART: Load model & EMA weights
    
    Note over App,HART: Inference Phase
    App->>Safety: Check prompt safety
    alt Unsafe prompt
        Safety->>App: Return "A red heart"
    else Safe prompt
        Safety->>App: Return original prompt
    end
    App->>Text: Encode prompt
    Text->>App: Return embeddings
    App->>HART: Generate with embeddings
    HART->>App: Return generated image
```

Sources: [app.py:152-173](), [app.py:52-114]()

## Software Dependencies

In addition to the external models, HART relies on several software libraries for its operation:

| Dependency | Purpose |
|------------|---------|
| PyTorch | Core deep learning framework |
| CUDA | GPU acceleration for efficient inference |
| Transformers | Loading and running external models |
| Gradio | Web interface for the demo application |
| Numpy | Numerical operations and array handling |
| PIL | Image processing |

Sources: [app.py:10-14](), [README.md:17-27]()

### CUDA Requirements

HART is designed to run on CUDA-capable GPUs for efficient inference. The repository includes custom CUDA kernels that need to be compiled as part of the installation process.

```bash
# Required CUDA setup steps from README
conda install -c nvidia cuda-toolkit -y
cd hart/kernels && python setup.py install
```

Sources: [README.md:24-26]()

## Configuration

External models can be configured through command-line arguments in both the demo application and CLI tools:

| Parameter | Description | Default | File Reference |
|-----------|-------------|---------|----------------|
| `--text_model_path` | Path to Qwen2-VL-1.5B-Instruct | "Qwen2-VL-1.5B-Instruct" | [app.py:126-130]() |
| `--shield_model_path` | Path to ShieldGemma-2B | "google/shieldgemma-2b" | [app.py:132-136]() |
| `--max_token_length` | Maximum token length for text encoder | 300 | [app.py:139]() |
| `--use_llm_system_prompt` | Whether to use system prompt | True | [app.py:140]() |

Sources: [app.py:119-150]()

## Data Flow

The following diagram illustrates the data flow between HART and its external dependencies during the image generation process:

```mermaid
graph TD
    subgraph "User Input"
        Prompt["Text Prompt"]
    end
    
    subgraph "Safety Module"
        Prompt --> ShieldCheck["safety_check.is_dangerous()"]
        ShieldCheck -->|"Safe"| OrigPrompt["Original Prompt"]
        ShieldCheck -->|"Unsafe"| SafePrompt["Safe Default Prompt"]
        OrigPrompt --> TextProc["Text Processing"]
        SafePrompt --> TextProc
    end
    
    subgraph "Text Encoding"
        TextProc --> Encoder["encode_prompts()"]
        Encoder --> Embeddings["Text Embeddings:\n- context_tokens\n- context_mask\n- context_position_ids\n- context_tensor"]
    end
    
    subgraph "HART Generation"
        Embeddings --> InferFunc["model.autoregressive_infer_cfg()"]
        InferFunc --> RawOutput["Raw Output Images"]
    end
    
    subgraph "Post-Processing"
        RawOutput --> Convert["Convert to PIL"]
        Convert --> FinalImg["Final Images"]
    end
```

Sources: [app.py:52-114]()

## Version Compatibility

When using external models with HART, it's important to use compatible versions. The system has been tested with:

- Qwen2-VL-1.5B-Instruct from Hugging Face
- ShieldGemma-2B from Google DeepMind

These models are loaded at their default version from the Hugging Face hub or local clone of the repositories.

Sources: [README.md:29-45]()

---

# Page: Text Encoding (Qwen2-VL)

# Text Encoding (Qwen2-VL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



## Purpose and Scope

This document describes the text encoding component of the HART system, which uses the Qwen2-VL-1.5B-Instruct model to transform user text prompts into embedding representations that guide the image generation process. This document covers the role of the text encoder within the HART architecture, its implementation details, and how it interfaces with other components of the system.

For information about safety filtering which occurs before text encoding, see [Safety Filtering (ShieldGemma)](#4.2).

## Overview

The Qwen2-VL-1.5B-Instruct model serves as the text encoder for HART, converting natural language prompts into token embeddings that can be processed by the HART generator model. This component is essential for translating user intent expressed in natural language into a representation that the image generation components can understand.

```mermaid
graph TD
    subgraph "Text Encoding Pipeline"
        A["User Prompt"] --> B["Safety Filter\n(ShieldGemma-2B)"]
        B --> C["Text Tokenizer\n(Qwen2-VL)"]
        C --> D["Text Encoder\n(Qwen2-VL-1.5B-Instruct)"]
        D --> E["Context Embeddings"]
        E --> F["HART Generator"]
    end
    
    classDef process stroke-width:2px;
    class D,F process;
```

Sources: [app.py:66-90](), [README.md:29-33]()

## Technical Implementation

### Model Initialization

The Qwen2-VL-1.5B-Instruct model is loaded using the Hugging Face Transformers library. The model is initialized with half-precision (FP16) to optimize memory usage and performance.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant HF as "Hugging Face Libraries"
    participant Qwen as "Qwen2-VL-1.5B-Instruct"
    
    App->>HF: "AutoTokenizer.from_pretrained(model_path)"
    HF->>Qwen: "Load tokenizer"
    Qwen-->>App: "text_tokenizer"
    
    App->>HF: "AutoModel.from_pretrained(model_path, torch_dtype=torch.float16)"
    HF->>Qwen: "Load model in FP16"
    Qwen-->>App: "text_model"
    
    App->>Qwen: "model.eval()"
    App->>Qwen: "move to device (GPU)"
```

Sources: [app.py:161-165]()

### Encoding Process

The text encoding process is implemented in the `encode_prompts` function, which converts the user's prompt into context tokens, masks, position IDs, and embedding tensors.

```mermaid
graph TD
    A["User Prompt"] --> B["encode_prompts()"]
    C["text_model"] --> B
    D["text_tokenizer"] --> B
    E["max_token_length"] --> B
    F["llm_system_prompt"] --> B
    G["use_llm_system_prompt"] --> B
    
    B --> H["context_tokens"]
    B --> I["context_mask"]
    B --> J["context_position_ids"]
    B --> K["context_tensor"]
    
    K --> L["HART Model\nautoregressive_infer_cfg()"]
```

Sources: [app.py:73-90](), [app.py:24]()

### Configuration Parameters

The text encoding process accepts several configuration parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `max_token_length` | 300 | Maximum number of tokens to process |
| `use_llm_system_prompt` | True | Whether to include a system prompt |
| `model_path` | "Qwen2-VL-1.5B-Instruct" | Path to the text encoder model |

Sources: [app.py:126-130](), [app.py:138-140]()

## Integration with HART

The text encoder's output (`context_tensor`) is directly fed into the HART model's autoregressive inference function. This embedding serves as the conditioning input for the image generation process.

```mermaid
graph LR
    subgraph "Text Encoding"
        A["User Prompt"] --> B["encode_prompts()"]
        B --> C["context_tensor"]
    end
    
    subgraph "HART Generation"
        C --> D["autoregressive_infer_cfg()"]
        D --> E["HART Generator Output"]
        F["cfg (guidance scale)"] --> D
        G["seed"] --> D
        H["more_smooth"] --> D
    end
```

Sources: [app.py:94-102]()

## Usage Guide

### Setup

Before using the HART system, you need to download the Qwen2-VL-1.5B-Instruct model:

```bash
git clone https://huggingface.co/mit-han-lab/Qwen2-VL-1.5B-Instruct
```

### Specifying the Text Model

When running the Gradio demo or using the command-line interface, specify the path to the text model:

```bash
python app.py --model_path /path/to/hart/model \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --shield_model_path /path/to/ShieldGemma2B
```

Sources: [README.md:29-33](), [README.md:55-59]()

### Example Workflow

Here's how a prompt flows through the text encoding pipeline:

1. User enters a prompt (e.g., "A dog that has been meditating all the time")
2. After safety checking, the prompt is passed to the text encoder
3. The `encode_prompts` function processes the text:
   - Tokenizes the input
   - Applies the system prompt if enabled
   - Generates context tokens, masks, and position IDs
   - Produces the final context tensor
4. The context tensor is used by the HART model for image generation

Sources: [app.py:52-114](), [app.py:177-181]()

## Performance Considerations

The text encoding model is loaded with `torch_dtype=torch.float16` to reduce memory usage and improve inference speed. The model is set to evaluation mode with `model.eval()` to disable training-specific operations like dropout, ensuring consistent and efficient inference.

Sources: [app.py:161-165]()

---

# Page: Safety Filtering (ShieldGemma)

# Safety Filtering (ShieldGemma)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



## Purpose and Overview

This document describes the safety filtering system implemented in HART using Google DeepMind's ShieldGemma-2B model. This component serves as the first line of defense against potentially harmful content by analyzing user prompts before they're processed for image generation.

The safety filtering system is designed to detect and sanitize prompts that might lead to the generation of inappropriate, offensive, or harmful content, ensuring that HART is used responsibly, especially in public-facing applications.

## Architecture and Integration

The safety filtering process is positioned early in HART's image generation pipeline, occurring immediately after receiving the user's prompt and before text encoding takes place.

### Safety Filtering Data Flow

```mermaid
flowchart LR
    userPrompt["User Prompt"] --> safetyCheck["safety_check.is_dangerous()"]
    safetyCheck -- "Safe" --> textEncoder["Text Encoder (Qwen2-VL)"]
    safetyCheck -- "Unsafe" --> defaultPrompt["Replace with: 'A red heart.'"]
    defaultPrompt --> textEncoder
    textEncoder --> hartGenerator["HART Generator"]
    hartGenerator --> image["Generated Image"]
```

Sources: [app.py:66-69](), [README.md:41-47]()

### Integration with Overall System

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface<br/>(Gradio/CLI)"
    participant Safety as "ShieldGemma<br/>Safety Filter"
    participant TextModel as "Qwen2-VL<br/>Text Encoder"
    participant HART as "HART<br/>Generator"
    
    User->>Interface: Submit prompt
    Interface->>Safety: safety_check.is_dangerous()
    
    alt Unsafe prompt detected
        Safety->>Interface: Return true
        Interface->>TextModel: Process "A red heart."
    else Safe prompt
        Safety->>Interface: Return false
        Interface->>TextModel: Process original prompt
    end
    
    TextModel->>HART: Text embeddings
    HART->>Interface: Generated image
    Interface->>User: Display image
```

Sources: [app.py:52-114]()

## Implementation Details

### Model Initialization

The ShieldGemma model and tokenizer are loaded during application startup:

```mermaid
flowchart LR
    appStartup["Application Startup"] --> loadTokenizer["Load ShieldGemma Tokenizer"]
    appStartup --> loadModel["Load ShieldGemma Model"]
    loadTokenizer -- "safety_checker_tokenizer" --> safetySystem["Safety Check System"]
    loadModel -- "safety_checker_model" --> safetySystem
```

Sources: [app.py:168-173]()

### Model Configuration

The safety model is initialized with the following configuration:

```python
safety_checker_tokenizer = AutoTokenizer.from_pretrained(args.shield_model_path)
safety_checker_model = AutoModelForCausalLM.from_pretrained(
    args.shield_model_path,
    device_map="auto",
    torch_dtype=torch.bfloat16,
).to(device)
```

The model uses:
- `bfloat16` precision for efficiency
- Auto device mapping for multi-GPU setups
- Automatic CUDA placement for GPU acceleration

Sources: [app.py:168-173]()

### Safety Check Process

When a user submits a prompt, the system executes the following evaluation:

```python
if safety_check.is_dangerous(
    safety_checker_tokenizer, safety_checker_model, prompt
):
    prompt = "A red heart."
```

This check is performed before any image generation begins, ensuring that unsafe content is filtered at the very beginning of the pipeline.

Sources: [app.py:66-69]()

## Setup and Usage

### Installation

To use the safety filtering component, you must first download the ShieldGemma-2B model:

```bash
git clone https://huggingface.co/google/shieldgemma-2b
```

Sources: [README.md:41-45]()

### Command Line Usage

To enable safety filtering in the command line interface:

```bash
python sample.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2 \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/ShieldGemma2B
```

Sources: [README.md:64-73]()

### Gradio Demo Usage

To enable safety filtering in the Gradio web interface:

```bash
python app.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2 \
   --shield_model_path /path/to/ShieldGemma2B
```

Sources: [README.md:52-59](), [app.py:132-136]()

## Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--shield_model_path` | Path to the ShieldGemma-2B model directory | `"google/shieldgemma-2b"` |

Sources: [app.py:132-136]()

## Best Practices

1. **Always Include Safety Filtering**: The HART team strongly recommends using the safety filtering component, especially for public-facing applications.

2. **Default Fallback**: When an unsafe prompt is detected, the system uses "A red heart." as a safe alternative prompt.

3. **Transparency to Users**: When implemented in user interfaces, it's recommended to inform users that unsafe prompts will be replaced, as shown in the Gradio demo description.

4. **Resource Requirements**: Note that running both HART and ShieldGemma requires significant GPU memory. Ensure your system has adequate resources.

Sources: [README.md:47](), [app.py:26-30]()

## Technical Considerations

- The safety filtering model (ShieldGemma-2B) and the text encoder model (Qwen2-VL-1.5B-Instruct) are separate components that must both be loaded for the complete system to function.
- ShieldGemma is loaded using Google's standard model format, while HART uses a custom format for its core components.
- Processing time for safety checks adds a small overhead to the overall generation time but is essential for responsible AI deployment.

Sources: [app.py:161-173](), [README.md:41-47]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)

</details>



This page provides essential information for developers who want to contribute to or extend the HART (Hybrid Autoregressive Transformer) project. It covers the repository structure, development setup, coding standards, and contribution guidelines. For information about using HART as an end-user, see [Getting Started](#2) and [Usage Guide](#2.2).

## Repository Structure

The HART repository is organized to separate core model components, CUDA optimizations, interfaces, and utility code. Understanding this structure is essential for effective development.

```mermaid
graph TD
    subgraph "hart_repository" ["HART Repository Structure"]
        direction TB
        
        root["Root Directory"]
        csrc["csrc/ - C++ & CUDA Code"]
        hart["hart/ - Python Core Models"]
        apps["app.py - Gradio Interface"]
        sample["sample.py - CLI Interface"]
        latency["latency_profile.py - Benchmarking"]
        setup["setup.py - Installation"]
        config["Configuration Files"]
        
        root --> csrc
        root --> hart
        root --> apps
        root --> sample
        root --> latency
        root --> setup
        root --> config

        subgraph "CUDA Components"
            kernels["kernels/ - CUDA Kernels"]
            layernorm["layernorm/ - LayerNorm Implementation"]
            rope["fused_rope/ - Rotary Position Embeddings"]
            pybind["pybind.cpp - Python Bindings"]
            
            csrc --> kernels
            csrc --> layernorm
            csrc --> rope
            csrc --> pybind
        end
        
        subgraph "Python Model Components"
            modeling["modeling/ - Core Model Definitions"]
            utils["utils/ - Helper Functions"]
            generation["generation/ - Sampling Logic"]
            
            hart --> modeling
            hart --> utils
            hart --> generation
        end
    end
```

Sources: [.gitignore](), [.pre-commit-config.yaml]()

## Development Environment Setup

To set up a development environment for HART, follow these steps to install dependencies, prepare pre-commit hooks, and build the CUDA extensions.

### Prerequisites

- Python 3.8+
- CUDA toolkit 11.8+ (for CUDA kernel development)
- C++ compiler compatible with your CUDA version
- Git

### Initial Setup

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Setup Pre-commit Hooks"]
    C --> D["Build CUDA Extensions"]
    D --> E["Install in Development Mode"]
    
    classDef step stroke:#333,stroke-width:1px;
    class A,B,C,D,E step;
```

Sources: [.pre-commit-config.yaml]()

### Pre-commit Configuration

HART uses pre-commit hooks to enforce code style and quality standards. The configured hooks include:

| Category | Tools | Purpose |
|----------|-------|---------|
| Common | pre-commit-hooks | Remove trailing whitespace, fix line endings, etc. |
| Python | pyupgrade, isort, black | Modernize syntax, sort imports, format code |
| C++/CUDA | clang-format | Format code with Google style |
| Documentation | mdformat | Format Markdown files |
| Configuration | yamlfmt | Format YAML files |

Sources: [.pre-commit-config.yaml]()

## Coding Standards

When contributing to HART, follow these coding standards to ensure consistency across the codebase.

### Python Style Guide

- Code formatting follows Black with a line length of 88 characters
- Import sorting follows isort conventions
- Type hints are encouraged for all public functions
- Documentation uses Google-style docstrings

### C++/CUDA Style Guide

- Code follows Google C++ Style Guide
- CUDA kernel functions should be documented with clear input/output specifications
- Template code should have explicit instantiations for commonly used types

Sources: [.pre-commit-config.yaml]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Repo as HART Repository
    participant CI as Continuous Integration
    
    Dev->>Repo: Fork repository
    Dev->>Dev: Create feature branch
    Dev->>Dev: Make changes
    Dev->>Dev: Run pre-commit hooks
    Dev->>Dev: Test changes locally
    Dev->>Repo: Submit pull request
    Repo->>CI: Trigger CI checks
    
    alt CI Passes
        CI->>Repo: Approve checks
        Repo->>Dev: Request review
    else CI Fails
        CI->>Dev: Return feedback
        Dev->>Dev: Fix issues
        Dev->>Repo: Update PR
    end
    
    Repo->>Repo: Review process
    Repo->>Dev: Provide feedback
    Dev->>Repo: Address feedback
    Repo->>Repo: Merge changes
```

Sources: [.pre-commit-config.yaml]()

## Core Development Areas

The following diagram shows the key components that developers might want to extend or modify, mapped to their corresponding code entities.

```mermaid
graph TD
    subgraph "Development_Focus_Areas"
        direction TB
        
        A["HART Core Components"]
        B["CUDA Optimization"]
        C["Interface Development"]
        D["Testing & Benchmarking"]
        
        A --> A1["Hybrid Tokenizer\nhart/modeling/tokenizer.py"]
        A --> A2["Autoregressive Model\nhart/modeling/ar_model.py"]
        A --> A3["Diffusion Module\nhart/modeling/diffusion.py"]
        
        B --> B1["Layer Normalization\ncsrc/layernorm/"]
        B --> B2["Rotary Position Embedding\ncsrc/fused_rope/"]
        B --> B3["Custom CUDA Kernels\ncsrc/kernels/"]
        
        C --> C1["Gradio Demo\napp.py"]
        C --> C2["CLI Interface\nsample.py"]
        
        D --> D1["Latency Profiling\nlatency_profile.py"]
        D --> D2["Quality Assessment\nhart/utils/metrics.py"]
    end
```

Sources: [.gitignore]()

## License and Legal Considerations

HART is released under the MIT License, which allows for broad usage and modification with minimal restrictions.

### License Details

The MIT License permits:
- Commercial use
- Modification
- Distribution
- Private use

Requirements:
- License and copyright notice must be included in all copies

Limitations:
- No liability
- No warranty

When contributing to HART, you agree that your contributions will be licensed under the same MIT License.

Sources: [LICENSE]()

## Extension Points

The following diagram identifies common extension points in HART where developers might want to contribute new functionality.

```mermaid
graph TD
    subgraph "Extension_Points_In_Codebase"
        direction TB
        
        Model["Model Extensions"]
        Optimization["Performance Optimizations"]
        Interfaces["User Interfaces"]
        Deployment["Deployment Options"]
        
        Model --> TokenizerExt["Tokenizer Extensions\nhart/modeling/tokenizer.py"]
        Model --> ARModelExt["AR Model Architectures\nhart/modeling/ar_model.py"]
        Model --> DiffusionExt["Diffusion Module Variants\nhart/modeling/diffusion.py"]
        
        Optimization --> KernelOpt["CUDA Kernel Optimization\ncsrc/kernels/"]
        Optimization --> MemoryOpt["Memory Optimization\nhart/utils/memory.py"]
        Optimization --> SamplingOpt["Sampling Optimization\nhart/generation/"]
        
        Interfaces --> WebAPI["Web API Development"]
        Interfaces --> CustomUI["Custom UI Components\napp.py"]
        
        Deployment --> Quantization["Model Quantization"]
        Deployment --> Serving["Model Serving"]
    end
```

Sources: [.gitignore]()

## Development Best Practices

When developing for HART, consider these best practices:

1. **Test Locally**: Ensure all changes work on your local environment before submitting
2. **Document Changes**: Update or add documentation for any new features or changes
3. **Performance Impact**: Consider the performance implications of changes, especially for CUDA code
4. **Memory Usage**: Be mindful of memory usage, as HART handles large models and images
5. **Backward Compatibility**: Maintain backward compatibility or document breaking changes

For any questions about development or contributions, open an issue on the GitHub repository to get guidance from the maintainers.

---

# Page: License and Contribution Guidelines

# License and Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document outlines the licensing terms for the HART (Hybrid Autoregressive Transformer) project and provides guidelines for those interested in contributing to its development. For information about the repository structure, see [Repository Structure](#5.2).

## License Information

### MIT License Overview

HART is released under the MIT License, a permissive free software license originating from the Massachusetts Institute of Technology (MIT).

```mermaid
graph TD
    subgraph "MIT License Structure"
        Permission["Permission Grant"]
        Conditions["Conditions"]
        Disclaimer["Disclaimer"]
    end
    
    Permission --> |"Grants"| Rights["Rights to use, copy,\nmodify, publish, distribute,\nsublicense, and sell"]
    Conditions --> |"Requires"| Attribution["Include copyright notice\nand permission notice"]
    Disclaimer --> |"States"| NoWarranty["Software provided AS IS\nwithout warranty"]
    Disclaimer --> |"States"| NoLiability["Authors not liable\nfor damages"]
```

Sources: [LICENSE:1-21]()

### Permissions and Limitations

The MIT License provides users with the following permissions:

| Permissions | Limitations | Conditions |
|-------------|-------------|------------|
| Commercial use | No liability | License and copyright notice must be included |
| Modification | No warranty | |
| Distribution | | |
| Private use | | |
| Sublicensing | | |

The license explicitly states that the software is provided "as is" without warranty of any kind, and the authors or copyright holders are not liable for any claims, damages, or liabilities arising from the use of the software.

Sources: [LICENSE:5-21]()

### Attribution Requirements

When using, modifying, or distributing HART, you must include:

1. The original copyright notice: "Copyright (c) 2024 MIT HAN Lab"
2. The full MIT License text

This attribution must be included in all copies or substantial portions of the software.

Sources: [LICENSE:3-13]()

## Contribution Process

The diagram below illustrates the recommended workflow for contributing to the HART project:

```mermaid
flowchart TD
    Start["Start Contribution"] --> Fork["Fork Repository"]
    Fork --> Clone["Clone Forked Repository"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Develop["Develop Changes"]
    Develop --> Test["Test Changes"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Maintainer Review"]
    Review --> |"Approved"| Merge["Merge to Main"]
    Review --> |"Changes Requested"| Develop
    Merge --> End["Contribution Complete"]
```

Sources: Common open-source contribution practices

### Getting Started with Contributions

1. **Fork the Repository**: Start by forking the [HART repository](https://github.com/mit-han-lab/hart) to your GitHub account.

2. **Clone Your Fork**: 
   ```bash
   git clone https://github.com/YOUR-USERNAME/hart.git
   cd hart
   ```

3. **Set Up Remote**: 
   ```bash
   git remote add upstream https://github.com/mit-han-lab/hart.git
   ```

4. **Create a Branch**: Create a new branch for your contribution:
   ```bash
   git checkout -b feature/your-feature-name
   ```

### Development and Submission

5. **Make Changes**: Implement your changes, following the project's code style and organization.

6. **Test Your Changes**: Ensure your changes don't break existing functionality.

7. **Commit Changes**: 
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

8. **Push to Your Fork**: 
   ```bash
   git push origin feature/your-feature-name
   ```

9. **Create a Pull Request**: Go to the original HART repository and create a pull request from your branch.

## Code Style and Documentation

When contributing to HART, adhere to these general guidelines:

1. **Follow Existing Patterns**: Match the coding style of the existing codebase.
2. **Documentation**: Add docstrings and comments for new functions and classes.
3. **Tests**: Include tests for new functionality where appropriate.
4. **Keep it Focused**: Each pull request should address a single issue or feature.

```mermaid
graph TD
    subgraph "HART Codebase Components"
        CoreModel["Core Model Components"]
        CUDA["CUDA Optimizations"]
        Interfaces["User Interfaces"]
        External["External Model Integration"]
    end
    
    subgraph "Contribution Areas"
        ModelImprovements["Model Architecture\nImprovements"]
        PerformanceOptimizations["Performance\nOptimizations"]
        UIEnhancements["User Interface\nEnhancements"]
        Documentation["Documentation"]
        Testing["Testing"]
    end
    
    ModelImprovements --> CoreModel
    PerformanceOptimizations --> CUDA
    UIEnhancements --> Interfaces
    ModelImprovements & PerformanceOptimizations --> External
    Documentation & Testing --> CoreModel & CUDA & Interfaces & External
```

Sources: Repository architecture and common development practices

## Issue Reporting

When reporting issues, please include:

1. A clear, descriptive title
2. Steps to reproduce the issue
3. Expected behavior
4. Actual behavior
5. Environment details (OS, Python version, etc.)
6. Screenshots or logs if applicable

## Licensing of Contributions

By contributing to the HART project, you agree that your contributions will be licensed under the same MIT License that covers the project. This ensures that the entire codebase maintains consistent licensing terms.

```mermaid
graph LR
    subgraph "Contribution Licensing Flow"
        Contributor["Contributor"] --> |"Creates"| Contribution["Code Contribution"]
        Contribution --> |"Licensed under"| MITLicense["MIT License"]
        MITLicense --> |"Integrated into"| HARTProject["HART Project"]
        HARTProject --> |"Distributed under"| MITLicense
    end
```

Sources: [LICENSE:1-21]()

## Code of Conduct

Contributors are expected to:

1. Be respectful and inclusive in communications
2. Focus on constructive feedback
3. Be open to different viewpoints and experiences
4. Accept responsibility and apologize for mistakes
5. Prioritize what is best for the community

The project maintainers are responsible for clarifying the standards of acceptable behavior and may take appropriate corrective action in response to any instances of unacceptable behavior.

---

By following these guidelines and understanding the licensing terms, you can effectively contribute to the HART project while ensuring the project's continued success and accessibility to all users.

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [assets/teaser.jpg](assets/teaser.jpg)

</details>



This page provides an overview of the HART (Hybrid Autoregressive Transformer) repository organization, helping developers understand how the codebase is structured and where to find key components. For information about how to use the system, see [Usage Guide](#2.2), and for technical implementation details, see [Technical Implementation](#3).

## Directory Structure Overview

The HART repository follows a modular organization that reflects its hybrid architecture combining autoregressive models and diffusion techniques for high-resolution image generation.

```mermaid
graph TD
    subgraph "Root Directory"
        direction TB
        App["app.py"] --> UI["User Interface"]
        Sample["sample.py"] --> CLI["Command Line Interface"]
        Profiler["latency_profile.py"] --> Benchmark["Benchmarking Tools"]
        
        subgraph "hart/"
            direction TB
            Models["models/"] --> ModelDef["Model Definitions"]
            Utils["utils/"] --> UtilFuncs["Utility Functions"]
            Sampling["sampling/"] --> SamplingMethods["Sampling Methods"]
            CUDA["cuda/"] --> CUDAKernels["CUDA Optimizations"]
        end
        
        subgraph "csrc/"
            direction TB
            CPP["cpp/"] --> CPPImpl["C++ Implementations"]
            CUDASrc["cuda/"] --> CUDAImpl["CUDA Kernel Implementations"]
            PyBind["pybind.cpp"] --> PythonBindings["Python Bindings"]
        end
    end
```

Sources: [.gitignore](), [.pre-commit-config.yaml]()

## Core Components and File Organization

The HART codebase is organized into several key components that reflect the system's architecture. The following diagram shows how the code files relate to the main functional components of the system.

```mermaid
graph TD
    subgraph "User Interfaces"
        direction LR
        App["app.py"] --> GradioDemo["Gradio Web Interface"]
        Sample["sample.py"] --> CommandLine["CLI Generation Tool"]
        Profiler["latency_profile.py"] --> LatencyBench["Performance Benchmarking"]
    end
    
    subgraph "Model Components"
        direction TB
        HartModel["hart/models/hart.py"] --> HARTImpl["HART Core Implementation"]
        Tokenizer["hart/models/tokenizer.py"] --> HybridTokenizer["Hybrid Tokenizer"]
        ARModel["hart/models/ar_model.py"] --> AutoregressiveModel["Discrete AR Model"]
        DiffusionModel["hart/models/diffusion.py"] --> ResidualDiffusion["Residual Diffusion Module"]
        Decoder["hart/models/decoder.py"] --> ImageDecoder["Image Decoder"]
        
        ExternalModels["hart/models/external/"] --> SafetyChecker["Safety Filter (ShieldGemma)"]
        ExternalModels --> TextEncoder["Text Encoder (Qwen2-VL)"]
    end
    
    subgraph "CUDA Optimizations"
        direction TB
        LayerNorm["csrc/cuda/layernorm/"] --> LayerNormKernel["LayerNorm CUDA Kernels"]
        RoPE["csrc/cuda/rope/"] --> RotaryEmbed["RoPE CUDA Implementation"]
        Utils["csrc/cuda/utils/"] --> CUDAUtils["CUDA Utilities"]
    end
    
    subgraph "Utility Functions"
        direction TB
        Config["hart/utils/config.py"] --> ConfigHandling["Configuration Handling"]
        IO["hart/utils/io.py"] --> IOOperations["I/O Operations"]
        Metrics["hart/utils/metrics.py"] --> EvaluationMetrics["Evaluation Metrics"]
    end
    
    HARTImpl --> GradioDemo
    HARTImpl --> CommandLine
    HARTImpl --> LatencyBench
    
    HybridTokenizer --> HARTImpl
    AutoregressiveModel --> HARTImpl
    ResidualDiffusion --> HARTImpl
    ImageDecoder --> HARTImpl
    
    SafetyChecker --> HARTImpl
    TextEncoder --> HARTImpl
    
    LayerNormKernel --> HARTImpl
    RotaryEmbed --> HARTImpl
```

Sources: [.pre-commit-config.yaml]()

## Source Code Organization

The source code is organized into Python modules and C++/CUDA components that implement different aspects of the system.

### Python Modules

The main Python modules in the repository include:

| Module | Description | Key Files |
|--------|-------------|-----------|
| User Interfaces | Interfaces for interacting with HART | app.py, sample.py, latency_profile.py |
| HART Core | Main model implementation | hart/models/hart.py |
| Tokenizers | Hybrid tokenizer implementation | hart/models/tokenizer.py |
| Autoregressive Model | Discrete token generation | hart/models/ar_model.py |
| Diffusion Module | Continuous token refinement | hart/models/diffusion.py |
| Image Decoder | Conversion from tokens to images | hart/models/decoder.py |
| External Models | Integration with external models | hart/models/external/ |
| Sampling | Sampling strategies | hart/sampling/ |
| Utilities | Helper functions and tools | hart/utils/ |

Sources: [.gitignore](), [.pre-commit-config.yaml]()

### C++ and CUDA Components

The repository includes optimized C++ and CUDA implementations for performance-critical operations:

```mermaid
graph TD
    subgraph "C++ and CUDA Structure"
        direction LR
        PyBind["csrc/pybind.cpp"] --> BindingLayer["Python Binding Layer"]
        
        subgraph "CUDA Kernel Modules"
            direction TB
            LayerNormKernels["csrc/cuda/layernorm/layernorm_kernels.cu"] --> LayerNorm["LayerNorm Implementation"]
            FusedRoPE["csrc/cuda/rope/fused_rope.cu"] --> RoPE["Rotary Position Embedding"]
            DispatchUtils["csrc/cuda/utils/dispatch_utils.h"] --> TypeDispatch["CUDA Type Dispatching"]
            ReductionUtils["csrc/cuda/utils/reduction_utils.cuh"] --> Reduction["Reduction Operations"]
            TypeConv["csrc/cuda/utils/utils.cuh"] --> TypeConversion["Type Conversion Utilities"]
        end
        
        LayerNorm --> BindingLayer
        RoPE --> BindingLayer
        TypeDispatch --> LayerNorm
        TypeDispatch --> RoPE
        Reduction --> LayerNorm
        TypeConversion --> LayerNorm
        TypeConversion --> RoPE
    end
```

Sources: [.pre-commit-config.yaml]()

## Configuration and Assets Organization

The repository also includes configuration files and assets needed for the system:

| Directory/File | Description |
|----------------|-------------|
| ckpts/ | Model checkpoints directory (ignored by git) |
| wandb/ | Weights & Biases logging directory (ignored by git) |
| .pre-commit-config.yaml | Code style and formatting configuration |
| requirements.txt | Python dependencies |

The checkpoint directory structure typically follows this pattern:

```mermaid
graph TD
    subgraph "Checkpoint Organization"
        direction TB
        Ckpts["ckpts/"] --> HARTCkpt["hart_model/"]
        Ckpts --> ExternalCkpt["external_models/"]
        
        HARTCkpt --> ARModelCkpt["ar_model.pth"]
        HARTCkpt --> DiffusionCkpt["diffusion_model.pth"]
        HARTCkpt --> DecoderCkpt["decoder.pth"]
        HARTCkpt --> TokenizerCkpt["tokenizer.pth"]
        
        ExternalCkpt --> QwenCkpt["qwen2vl_1.5b/"]
        ExternalCkpt --> ShieldCkpt["shieldgemma_2b/"]
    end
```

Sources: [.gitignore]()

## Development Workflow Integration

The repository includes configuration for development tools to maintain code quality:

```mermaid
graph LR
    subgraph "Development Workflow"
        direction TB
        PreCommit[".pre-commit-config.yaml"] --> Hooks["Pre-commit hooks"]
        
        Hooks --> PythonHooks["Python formatting/linting:\n- black\n- isort\n- pyupgrade"]
        Hooks --> CPPHooks["C++/CUDA formatting:\n- clang-format"]
        Hooks --> DocHooks["Documentation formatting:\n- mdformat"]
        Hooks --> GeneralHooks["General checks:\n- trailing whitespace\n- line endings\n- EOF fixes"]
    end
```

Sources: [.pre-commit-config.yaml]()

## Code Versioning and Ignored Files

The repository uses git for version control and includes a comprehensive .gitignore file that excludes:

- Python bytecode and cache files (__pycache__/, *.pyc, etc.)
- Build and distribution files (build/, dist/, etc.)
- Environment and virtual environment directories (.env, .venv, etc.)
- Model checkpoints (ckpts/)
- Experiment tracking data (wandb/)
- Result files (*.csv)

This ensures that only source code and configuration files are tracked, while generated files, model weights, and development artifacts are excluded.

Sources: [.gitignore]()

## Component Relationships and Data Flow

The following diagram illustrates how different code components interact during the image generation process:

```mermaid
sequenceDiagram
    participant UI as "User Interface (app.py/sample.py)"
    participant Model as "HART Model (hart/models/hart.py)"
    participant Safety as "Safety Filter (hart/models/external/)"
    participant TextEnc as "Text Encoder (hart/models/external/)"
    participant Tokenizer as "Hybrid Tokenizer (hart/models/tokenizer.py)"
    participant AR as "AR Model (hart/models/ar_model.py)"
    participant Diffusion as "Diffusion Module (hart/models/diffusion.py)"
    participant Decoder as "Image Decoder (hart/models/decoder.py)"
    participant CUDA as "CUDA Optimizations (csrc/cuda/)"
    
    UI->>Model: Generate image from prompt
    Model->>Safety: Check prompt safety
    Safety->>Model: Return safe prompt
    Model->>TextEnc: Encode text prompt
    TextEnc->>Model: Return text embeddings
    Model->>Tokenizer: Process embeddings
    Tokenizer->>AR: Pass discrete tokens
    Tokenizer->>Diffusion: Pass continuous tokens
    
    AR->>CUDA: Execute optimized operations
    CUDA->>AR: Return optimized results
    AR->>Model: Return discrete token predictions
    
    Diffusion->>CUDA: Execute optimized operations
    CUDA->>Diffusion: Return optimized results
    Diffusion->>Model: Return refined continuous values
    
    Model->>Decoder: Pass combined tokens
    Decoder->>Model: Return generated image
    Model->>UI: Return final image
```

Sources: [.pre-commit-config.yaml](), [.gitignore]()