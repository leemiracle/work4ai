<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-stable-diffusion · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/index.md](site/index.md)

</details>



This document provides an introduction to Web Stable Diffusion, a groundbreaking project that enables Stable Diffusion models to run completely within web browsers without any server support. This represents the first implementation of Stable Diffusion running entirely client-side in a browser environment, leveraging WebGPU for GPU acceleration.

For detailed information about the system architecture, see [System Architecture](#1.1). For an exploration of the key technologies that make this possible, see [Key Technologies](#1.2).

## Introduction

Web Stable Diffusion demonstrates that complex generative AI models can run directly in modern web browsers, eliminating the need for server-side computation. This approach offers several advantages:

- Reduced operational costs for service providers
- Enhanced user privacy as data stays client-side
- Improved personalization opportunities
- Elimination of server dependency

The project utilizes machine learning compilation techniques to optimize Stable Diffusion models for browser execution, specifically targeting WebGPU as the acceleration backend. By compiling PyTorch models into optimized WebGPU shaders, Web Stable Diffusion overcomes the significant technical challenges of running computationally intensive AI workloads in resource-constrained browser environments.

Sources: [README.md:1-21](), [site/index.md:1-17]()

## High-Level Architecture

### System Component Overview

```mermaid
graph TD
    subgraph "User Interface"
        WebInterface["HTML/CSS UI"]
        SDJSRuntime["stable_diffusion.js Runtime"]
    end
    
    subgraph "WebAssembly Components"
        WASM["TVM WebAssembly Module"]
        TokenizerWASM["HF Tokenizer WASM"]
    end
    
    subgraph "Model Components"
        CLIP["CLIP Text Encoder"]
        UNet["UNet Denoiser"]
        VAE["VAE Decoder"]
        Schedulers["Diffusion Schedulers"]
    end
    
    subgraph "Acceleration Layer"
        WebGPU["WebGPU API"]
        Shaders["WGSL Shaders"]
    end
    
    WebInterface --> SDJSRuntime
    SDJSRuntime --> WASM
    SDJSRuntime --> TokenizerWASM
    
    WASM --> CLIP
    WASM --> UNet
    WASM --> VAE
    WASM --> Schedulers
    
    CLIP --> WebGPU
    UNet --> WebGPU
    VAE --> WebGPU
    Schedulers --> WebGPU
    
    WebGPU --> Shaders
```

The system consists of four main layers:
1. **User Interface**: Browser-based UI that interacts with the JavaScript runtime
2. **WebAssembly Components**: TVM runtime and tokenizer compiled to WebAssembly
3. **Model Components**: The core ML models of Stable Diffusion
4. **Acceleration Layer**: WebGPU API and optimized shaders for GPU execution

Sources: [README.md:95-111]()

## Build and Execution Pipeline

Web Stable Diffusion follows a Python-first development approach with universal deployment capabilities:

```mermaid
flowchart LR
    subgraph "Build Pipeline"
        direction LR
        HF["HuggingFace\nSD Models"] --> PyTorch["PyTorch\nModel Import"]
        PyTorch --> Dynamo["TorchDynamo\nTracing"]
        Dynamo --> TVMIR["TVM IRModule\nConversion"]
        TVMIR --> Optimize["TensorIR\nOptimization"]
        Optimize --> MemPlan["Memory Planning\nOptimization"]
        MemPlan --> TargetCode["Target Code\nGeneration"]
    end
    
    subgraph "Deployment"
        direction LR
        TargetCode --> WASM["WebAssembly\nCompilation"]
        WASM --> WebRuntime["TVM Web\nRuntime"]
        WebRuntime --> Browser["Browser\nExecution"]
    end
```

The pipeline involves:
1. **Model Import**: Starting with Hugging Face's Stable Diffusion models
2. **Model Tracing**: Using TorchDynamo and Torch FX to capture model components
3. **Conversion**: Transforming to TVM's IRModule representation
4. **Optimization**: Applying TensorIR and memory planning optimizations
5. **Code Generation**: Creating efficient code for the target platform
6. **Deployment**: Compiling to WebAssembly and executing in the browser via WebGPU

Sources: [README.md:95-111]()

## Runtime Execution Flow

The runtime execution of a text-to-image generation task follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant SDJS as "stable_diffusion.js"
    participant WASM as "TVM WebAssembly"
    participant WebGPU
    
    User->>Browser: Enter prompt + click Generate
    Browser->>SDJS: asyncOnGenerate()
    
    SDJS->>WASM: Load models & tokenizer
    SDJS->>WASM: Tokenize prompt
    WASM->>SDJS: Return token IDs
    
    SDJS->>WASM: clipToTextEmbeddings(tokens)
    WASM->>WebGPU: Execute CLIP text encoder
    WebGPU->>WASM: Return text embeddings
    WASM->>SDJS: Return embeddings
    
    SDJS->>SDJS: Generate initial latents
    
    loop For each diffusion step
        SDJS->>WASM: unetLatentsToNoisePred(latents, timestep, embeddings)
        WASM->>WebGPU: Execute UNet model
        WebGPU->>WASM: Return noise prediction
        WASM->>SDJS: Return noise prediction
        
        SDJS->>WASM: scheduler.step(...)
        WASM->>SDJS: Return updated latents
        
        opt If rendering intermediate steps
            SDJS->>WASM: vaeToImage(latents)
            WASM->>WebGPU: Execute VAE decoder
            WebGPU->>WASM: Return intermediate image
            WASM->>Browser: Display intermediate image
        end
    end
    
    SDJS->>WASM: vaeToImage(final_latents)
    WASM->>WebGPU: Execute VAE decoder
    WebGPU->>WASM: Return generated image
    WASM->>SDJS: Return image data
    SDJS->>Browser: Display final image
    Browser->>User: Show generated image
```

This sequence highlights the interaction between components during text-to-image generation:

1. The user provides a text prompt
2. The tokenizer converts the prompt to token IDs
3. The CLIP text encoder generates embeddings from tokens
4. The diffusion process iterates through timesteps:
   - UNet predicts noise
   - Scheduler updates latents
   - Optionally, intermediate results are displayed
5. The VAE decoder converts the final latents to an image

Sources: [README.md:95-111](), [site/index.md:34-36]()

## Core Technologies

Web Stable Diffusion is built on several key technologies:

| Technology | Role |
|------------|------|
| **Apache TVM Unity** | Machine learning compilation framework for optimizing models |
| **WebGPU** | Browser API for GPU acceleration |
| **Hugging Face** | Source of pre-trained diffusion models and tokenizers |
| **PyTorch** | Original framework for Stable Diffusion models |
| **TensorIR** | IR abstractions for tensor computation |
| **WebAssembly** | Binary instruction format for browser execution |
| **Emscripten** | Compiler toolchain for generating WebAssembly |

Sources: [README.md:95-111]()

## Technical Challenges and Solutions

Web Stable Diffusion overcomes several technical challenges:

| Challenge | Solution |
|-----------|----------|
| **Browser GPU Access** | Utilizes WebGPU API for direct GPU access |
| **Model Size** | Implements strategic memory planning and reuse |
| **Performance Optimization** | Employs TensorIR and MetaSchedule for optimized GPU shaders |
| **Framework Dependencies** | Compiles models to standalone WebAssembly modules without dependencies |
| **Memory Constraints** | Carefully plans static memory allocation to reuse buffers across layers |

The result is a system that can run Stable Diffusion models directly in the browser with reasonable performance, though with some limitations compared to native execution.

Sources: [README.md:114-127]()

## Current Limitations

The current implementation has several limitations:

1. **WebGPU Maturity**: As WebGPU is still evolving, there may be performance and compatibility issues
2. **Hardware Requirements**: Requires a GPU with significant RAM (approximately 7GB)
3. **Platform Support**: Primarily tested on Apple Silicon Macs
4. **Precision Limitations**: Limited to FP32 as WebGPU doesn't yet fully support FP16 operations
5. **Performance Gap**: Some overhead compared to native execution due to WebGPU implementation details

Future development will likely address these limitations as WebGPU matures and optimization techniques improve.

Sources: [README.md:114-127](), [site/index.md:41-44]()

## Relationship to Other Systems

Web Stable Diffusion is related to other projects in the MLC.AI ecosystem:

```mermaid
graph TD
    WebSD["Web Stable Diffusion\n(Client-side Image Generation)"]
    WebLLM["Web LLM\n(Client-side Text Generation)"]
    MLCAI["MLC.AI\n(Machine Learning Compilation)"]
    TVM["Apache TVM Unity\n(Compiler Framework)"]
    
    MLCAI --> WebSD
    MLCAI --> WebLLM
    TVM --> WebSD
    TVM --> WebLLM
```

The project demonstrates a broader vision of bringing AI to the client side, similar to companion projects like Web LLM that focus on language models.

Sources: [README.md:5](), [README.md:95-111]()

## Summary

Web Stable Diffusion represents a significant advancement in web-based AI, demonstrating that even computationally intensive models can run directly in the browser. By leveraging WebGPU and sophisticated ML compilation techniques, it enables users to generate images from text prompts entirely client-side, eliminating the need for server infrastructure.

This approach opens new possibilities for privacy-preserving AI applications, reduced operational costs, and improved accessibility of advanced generative models.

Sources: [README.md:1-21](), [site/index.md:1-17]()

---

