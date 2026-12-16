<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · page 1 Overview · fetched 2026-11-22 -->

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

