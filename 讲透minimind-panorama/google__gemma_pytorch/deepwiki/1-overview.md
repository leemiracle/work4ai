<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemma_pytorch · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Gemma PyTorch repository, a comprehensive implementation of the Gemma family of large language models. The repository includes model architectures, inference scripts, and deployment configurations for running Gemma models on various hardware platforms.

## What is Gemma?

Gemma is a family of lightweight, state-of-the-art open models built from research and technology used to create Google Gemini models. The implementation includes both text-only and multimodal decoder-only large language models, with open weights, pre-trained variants, and instruction-tuned variants.

The repository supports multiple versions and sizes of Gemma models:

- **Gemma 3**: 
  - Text-only: 1B
  - Multimodal: 4B, 12B, 27B_v3
- **Gemma 2**: 
  - Text-only: 2B-v2, 9B, 27B
- **Gemma 1**: 
  - Text-only: 2B, 7B

```mermaid
graph TD
    subgraph "Gemma Model Family"
        Gemma1["Gemma 1\n2B, 7B"]
        Gemma2["Gemma 2\n2B-v2, 9B, 27B"]
        Gemma3Text["Gemma 3 Text\n1B"]
        Gemma3MM["Gemma 3 Multimodal\n4B, 12B, 27B_v3"]
    end
    
    subgraph "Repository Features"
        PyTorch["PyTorch Implementation"]
        XLA["PyTorch/XLA Support"]
        MM["Multimodal Capabilities"]
        Hardware["Multi-hardware Support\nCPU, GPU, TPU"]
    end
    
    Gemma1 --> PyTorch
    Gemma2 --> PyTorch
    Gemma3Text --> PyTorch
    Gemma3MM --> PyTorch
    Gemma3MM --> MM
    
    PyTorch --> Hardware
    XLA --> Hardware
```

Sources: [README.md:1-46]()

## System Architecture

The Gemma PyTorch implementation is organized into several core components that work together to provide a complete system for model inference:

```mermaid
graph TD
    subgraph "Core Components"
        Config["GemmaConfig\n(config.py)"]
        Model["GemmaForCausalLM\n(model.py)"]
        ModelXLA["GemmaForCausalLM XLA\n(model_xla.py)"]
        Tokenizer["Tokenizer\n(tokenizer.py)"]
    end
    
    subgraph "Runtime Scripts"
        RunScript["run.py\n(PyTorch)"]
        RunXLA["run_xla.py\n(PyTorch/XLA)"]
        RunMultimodal["run_multimodal.py"]
    end
    
    subgraph "Deployment"
        DockerCPUGPU["Dockerfile\n(CPU/GPU)"]
        DockerXLA["xla.Dockerfile\n(TPU)"]
        DockerXLAGPU["xla_gpu.Dockerfile\n(XLA on GPU)"]
    end
    
    Config --> Model
    Config --> ModelXLA
    Tokenizer --> Model
    Tokenizer --> ModelXLA
    
    Model --> RunScript
    ModelXLA --> RunXLA
    Model --> RunMultimodal
    
    RunScript -.-> DockerCPUGPU
    RunXLA -.-> DockerXLA
    RunXLA -.-> DockerXLAGPU
    RunMultimodal -.-> DockerCPUGPU
```

Sources: [README.md:9-10]()

The system provides both standard PyTorch implementations and optimized PyTorch/XLA implementations for different hardware targets:

- Standard PyTorch implementation for CPU and GPU inference
- PyTorch/XLA implementation for TPU and optimized GPU inference
- Multimodal capability for processing both text and images (Gemma 3)

For a detailed explanation of the model architecture, see [Model Architecture](#2).

## Multimodal Capabilities

The Gemma 3 multimodal variants can process both text and image inputs, enabling tasks such as image captioning, visual question answering, and reasoning about visual content.

```mermaid
graph TD
    subgraph "Multimodal Pipeline"
        TextInput["Text Input"]
        ImageInput["Image Input"]
        Preprocessor["gemma3_preprocessor.py"]
        SiglipVision["SiglipVisionModel"]
        GemmaModel["GemmaModel"]
        Output["Generated Text"]
    end
    
    TextInput --> Preprocessor
    ImageInput --> Preprocessor
    Preprocessor --> |"tokenized text"| GemmaModel
    Preprocessor --> |"image data"| SiglipVision
    SiglipVision --> |"image embeddings"| GemmaModel
    GemmaModel --> Output
```

Sources: [README.md:77-87](), [README.md:91-103]()

For more details on the multimodal capabilities, see [Multimodal Capabilities](#3).

## Deployment Options

The repository provides several deployment options to run Gemma models on different hardware platforms:

| Hardware | Docker Image | Runtime Script |
|----------|--------------|---------------|
| CPU | Dockerfile | run.py / run_xla.py / run_multimodal.py |
| GPU | Dockerfile | run.py / run_multimodal.py |
| GPU with XLA | xla_gpu.Dockerfile | run_xla.py |
| TPU | xla.Dockerfile | run_xla.py |

The deployment process typically involves:
1. Building the appropriate Docker image
2. Running inference with the corresponding script
3. Passing the appropriate model checkpoint path and variant

For detailed deployment instructions, see [Deployment](#5).

Sources: [README.md:59-170]()

## Inference Workflow

The typical inference workflow with Gemma models follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py/run_xla.py/run_multimodal.py"
    participant GemmaModel as "GemmaForCausalLM"
    participant Tokenizer
    
    User->>RunScript: Execute with arguments<br>(variant, checkpoint, device)
    RunScript->>GemmaModel: Initialize model
    RunScript->>GemmaModel: Load weights
    RunScript->>Tokenizer: Initialize tokenizer
    
    User->>RunScript: Provide input prompt<br>(+ image for multimodal)
    RunScript->>Tokenizer: Tokenize input
    RunScript->>GemmaModel: Forward pass with tokens
    
    loop Generation Process
        GemmaModel->>GemmaModel: Generate next token
        GemmaModel->>RunScript: Return token
        RunScript->>RunScript: Add to sequence
    end
    
    RunScript->>Tokenizer: Decode output tokens
    RunScript->>User: Return generated text
```

Sources: [README.md:84-87](), [README.md:98-103](), [README.md:133-137](), [README.md:148-153](), [README.md:166-170]()

For more detailed information on running inference, see [Usage & Inference](#4).

## Additional Resources

The repository includes several advanced features and optimizations:

- **Model Parallelism**: For running large models across multiple devices
- **Quantization**: Support for int8 quantized models with the `--quant` flag
- **Tokenizer Customization**: Including 99 unused tokens reserved for fine-tuning

For more information about these advanced features, refer to the specific wiki pages:
- [Model Parallelism](#2.4)
- [XLA Inference](#4.2)
- [Tokenization](#2.5)

Sources: [README.md:172-182]()

---

