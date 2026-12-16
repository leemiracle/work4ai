# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/img/fig/pipeline.svg](site/img/fig/pipeline.svg)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Web Stable Diffusion system architecture, describing how the system enables Stable Diffusion models to run entirely within web browsers without server support. It covers the end-to-end pipeline from model import to web deployment, including the build process, optimization techniques, and runtime components.

For information about the specific technologies used in the system, see [Key Technologies](#1.2).

## High-Level Architecture Overview

Web Stable Diffusion consists of two main phases: a build phase that processes and optimizes models, and a runtime phase that executes these models in the browser.

### High-Level System Diagram

```mermaid
graph TD
    subgraph "Build Phase (Python)"
        HF["Hugging Face Models\nrunwayml/stable-diffusion-v1-5"]
        PyTorch["PyTorch Components\nCLIP, UNet, VAE"]
        Dynamo["TorchDynamo/Torch FX\nModel Tracing"]
        TVM["TVM IRModules"]
        Optimize["TensorIR & MetaSchedule\nOptimization"]
        WebBuild["build.py\nWebGPU/WASM Compilation"]
    end

    subgraph "Runtime Phase (Browser)"
        WebRT["TVM Web Runtime\nWASM Module"]
        Tokenizer["Tokenizers\nWASM Module"]
        SDLogic["stable_diffusion.js\nDiffusion Controller"]
        WebGPU["WebGPU Shaders\nModel Execution"]
        UI["Web UI\nUser Interface"]
    end

    HF --> PyTorch
    PyTorch --> Dynamo
    Dynamo --> TVM
    TVM --> Optimize
    Optimize --> WebBuild
    
    WebBuild --> WebRT
    WebRT --> WebGPU
    Tokenizer --> SDLogic
    SDLogic --> WebRT
    UI --> SDLogic
```

Sources: [README.md:96-109]()

## Build Pipeline

The build pipeline is responsible for transforming PyTorch Stable Diffusion models into WebGPU-compatible modules that can run in a browser.

### Model Import and Tracing

The first step in the build pipeline is importing pretrained models from Hugging Face and tracing them to create TVM IRModules:

```mermaid
flowchart TD
    subgraph "Model Import"
        HFImport["Hugging Face Import\nrunwayml/stable-diffusion-v1-5"]
        CLIPModel["CLIP Text Encoder"]
        UNetModel["UNet Denoiser"]
        VAEModel["VAE Decoder"] 
    end

    subgraph "Model Tracing & Conversion"
        Dynamo["TorchDynamo\nDynamic Tracing"]
        FX["Torch FX\nComputation Graph"]
        IRModule["TVM IRModule\nIntermediate Representation"]
    end
    
    HFImport --> CLIPModel & UNetModel & VAEModel
    CLIPModel & UNetModel & VAEModel --> Dynamo
    Dynamo --> FX
    FX --> IRModule
```

Sources: [README.md:99-100]()

The system uses TorchDynamo and Torch FX to capture the computation graphs of the three main Stable Diffusion components:
- CLIP Text Encoder: Converts text prompts to embeddings
- UNet Denoiser: Core diffusion component that predicts noise
- VAE Decoder: Converts latent representations to images

### Optimization Process

Once the models are represented as TVM IRModules, several optimization techniques are applied:

```mermaid
flowchart TD
    subgraph "Optimization Pipeline"
        IRModule["TVM IRModule\nIntermediate Representation"]
        TensorIR["TensorIR\nTensor Operation Optimization"]
        MetaSchedule["MetaSchedule\nHardware-specific Tuning"]
        MemPlanning["Memory Planning\nBuffer Allocation & Reuse"]
        Compilation["Compilation\nWebGPU Shaders & WASM"]
    end
    
    IRModule --> TensorIR
    TensorIR --> MetaSchedule
    MetaSchedule --> MemPlanning
    MemPlanning --> Compilation
```

Sources: [README.md:101-103]()

Key optimization techniques include:
1. **TensorIR Transformations**: Low-level optimizations of tensor operations
2. **MetaSchedule**: Automated generation of optimized programs tuned for specific hardware targets
3. **Memory Planning**: Static memory allocation strategies to reuse memory across layers and minimize memory usage

These optimizations are crucial for running large Stable Diffusion models within browser memory constraints.

### WebGPU and WASM Compilation

The final step in the build pipeline is compiling the optimized models for web deployment:

```mermaid
flowchart TD
    subgraph "Compilation Process"
        MemPlanning["Memory-Optimized IRModules"]
        WGShaders["WebGPU Shader Generation"]
        WASMCompile["WebAssembly Compilation\nvia Emscripten"]
        ParamExport["Parameter Export\nSeparated from Logic"]
        Artifacts["Deployable Artifacts\nWASM + Shaders + Parameters"]
    end
    
    MemPlanning --> WGShaders & WASMCompile & ParamExport
    WGShaders & WASMCompile & ParamExport --> Artifacts
```

Sources: [README.md:103-104]()

This process includes:
1. **WebGPU Shader Generation**: Generating optimized WebGPU shaders from TVM IRModules
2. **WASM Module Creation**: Compiling the TVM runtime and model execution logic to WebAssembly using Emscripten
3. **Parameter Export**: Exporting model parameters separately from model logic for efficient loading

## Runtime Architecture

The runtime architecture defines how the compiled models are loaded and executed in the web browser.

### Runtime Components

```mermaid
graph TD
    subgraph "JavaScript Frontend"
        UI["Web UI\nHTML/CSS Components"]
        SDJS["stable_diffusion.js\nMain Controller"]
        Settings["Diffusion Settings\nSteps, Guidance Scale"]
    end
    
    subgraph "WASM Modules"
        TokenWASM["Tokenizer\nWASM Module"]
        TVMRT["TVM Runtime\nWASM Module"]
    end
    
    subgraph "Model Components"
        CLIPMod["CLIP Text Encoder\nWebGPU Module"]
        UNetMod["UNet Denoiser\nWebGPU Module"]
        VAEMod["VAE Decoder\nWebGPU Module"]
        SchedMod["Diffusion Schedulers\nPNDM, DPM-Solver, Euler"]
    end
    
    subgraph "WebGPU Layer"
        WGPU["WebGPU API"]
        Shaders["WGSL Shaders"]
        GPUMem["GPU Memory Buffers"]
    end
    
    UI --> SDJS
    Settings --> SDJS
    
    SDJS --> TokenWASM
    TokenWASM --> SDJS
    
    SDJS --> TVMRT
    SDJS --> SchedMod
    
    TVMRT --> CLIPMod & UNetMod & VAEMod
    
    TVMRT --> WGPU
    WGPU --> Shaders
    Shaders --> GPUMem
    GPUMem --> WGPU
    WGPU --> TVMRT
    
    TVMRT --> SDJS
```

Sources: [README.md:104-106]()

The runtime consists of these key components:
1. **TVM Web Runtime**: A WebAssembly module that provides the execution environment for the compiled models
2. **Tokenizer**: A WebAssembly port of the Hugging Face tokenizers library
3. **Stable Diffusion Controller**: JavaScript code that orchestrates the diffusion process
4. **WebGPU Interface**: API for dispatching shaders to the GPU

### Execution Flow

The following diagram illustrates the execution flow during image generation:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI"
    participant SDJS as "stable_diffusion.js"
    participant Token as "WASM Tokenizer"
    participant TVM as "TVM Runtime"
    participant GPU as "WebGPU"
    
    User->>UI: Enter prompt & settings
    UI->>SDJS: Generate image request
    
    SDJS->>Token: Tokenize prompt
    Token->>SDJS: Return token IDs
    
    SDJS->>TVM: Execute CLIP module
    TVM->>GPU: Dispatch CLIP shaders
    GPU->>TVM: Return text embeddings
    TVM->>SDJS: Return embeddings
    
    SDJS->>SDJS: Initialize latent tensors
    
    loop For each diffusion step
        SDJS->>TVM: Execute UNet module
        TVM->>GPU: Dispatch UNet shaders
        GPU->>TVM: Return noise prediction
        TVM->>SDJS: Return noise prediction
        
        SDJS->>SDJS: Apply scheduler step
        
        opt If showing intermediate results
            SDJS->>TVM: Execute VAE module
            TVM->>GPU: Dispatch VAE shaders
            GPU->>TVM: Return intermediate image
            TVM->>SDJS: Return intermediate image
            SDJS->>UI: Update preview
        end
    end
    
    SDJS->>TVM: Execute VAE module
    TVM->>GPU: Dispatch VAE shaders
    GPU->>TVM: Return final image
    TVM->>SDJS: Return final image
    SDJS->>UI: Display result
    UI->>User: Show generated image
```

Sources: [README.md:97](), [README.md:104-106]()

## Memory Management

Memory management is critical for running large models in browser environments. Web Stable Diffusion employs several strategies to work within browser memory constraints.

### Memory Architecture

```mermaid
graph TD
    subgraph "Model Parameters"
        CLIPParams["CLIP Parameters\nStatic, Read-only"]
        UNetParams["UNet Parameters\nStatic, Read-only"]
        VAEParams["VAE Parameters\nStatic, Read-only"]
    end
    
    subgraph "Runtime Memory"
        InputBuf["Input Buffers\nText, Settings"]
        WorkMem["Working Memory\nReused across modules"]
        Latents["Latent Representation\nPersistent during diffusion"]
        OutputBuf["Output Buffers\nGenerated Image"]
    end
    
    subgraph "Execution Stages"
        CLIPExec["CLIP Text Encoder\nSequential Execution"]
        UNetExec["UNet Denoiser\nIterative Execution"]
        VAEExec["VAE Decoder\nFinal Execution"]
    end
    
    CLIPParams --> CLIPExec
    UNetParams --> UNetExec
    VAEParams --> VAEExec
    
    InputBuf --> CLIPExec
    CLIPExec --> WorkMem
    
    WorkMem --> UNetExec
    UNetExec --> WorkMem
    UNetExec <--> Latents
    
    Latents --> VAEExec
    VAEExec --> OutputBuf
```

Sources: [README.md:102]()

Key memory management strategies include:
1. **Parameter Separation**: Model parameters are separated from model logic
2. **Buffer Reuse**: Memory buffers are reused across different components
3. **Static Memory Planning**: Memory allocation is planned at compile time
4. **Sequential Execution**: Components execute sequentially to minimize peak memory usage

## Build and Deployment Workflow

The complete build and deployment workflow consists of these main stages:

```mermaid
flowchart LR
    subgraph "Model Processing"
        Import["Import from HuggingFace"]
        Trace["Trace with TorchDynamo"]
        Convert["Convert to TVM IRModules"]
        Optimize["Apply Optimizations"]
        Build["Build with build.py"]
    end
    
    subgraph "Deployment"
        PrepDeps["Prepare Dependencies\nscripts/prep_deps.sh"]
        LocalDeploy["Local Deployment\nscripts/local_deploy_site.sh"]
        GHDeploy["GitHub Pages Deployment\nscripts/gh_deploy_site.sh"]
    end
    
    Import --> Trace --> Convert --> Optimize --> Build
    Build --> PrepDeps
    PrepDeps --> LocalDeploy
    PrepDeps --> GHDeploy
```

Sources: [README.md:42-92]()

## Performance Considerations

Several factors affect the performance of Web Stable Diffusion:

1. **WebGPU Implementation**: Chrome's WebGPU implementation impacts performance due to safety features like array bounds checking
2. **Hardware Requirements**: A GPU with at least 8GB of RAM is recommended
3. **Future Optimizations**: Potential improvements include support for FP16 operations, advanced attention mechanisms, and quantization

The architecture allows for continuous improvement as WebGPU and browser technologies mature.

Sources: [README.md:113-125]()

## Summary

The Web Stable Diffusion system architecture enables running Stable Diffusion models entirely in web browsers without server support. Key innovations include:

- Python-first development workflow using TVM Unity
- Comprehensive memory optimization techniques
- WebGPU-based execution for GPU acceleration in the browser
- Component-based design that separates model logic, parameters, and execution control

This architecture bridges the gap between complex ML models and web browser environments, enabling client-side AI applications with benefits for cost reduction, personalization, and privacy.

| Component | Role | Technology |
|-----------|------|------------|
| Build Pipeline | Model processing and optimization | TVM Unity, TorchDynamo, MetaSchedule |
| Runtime | Model execution in browser | WebGPU, WebAssembly, JavaScript |
| Model Components | Image generation pipeline | CLIP, UNet, VAE |
| Memory Management | Efficient memory usage | Static memory planning, buffer reuse |

Sources: [README.md:9-21](), [README.md:95-111]()

---

# Page: Key Technologies

# Key Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)
- [web_stable_diffusion/__init__.py](web_stable_diffusion/__init__.py)

</details>



This page provides an overview of the core technologies that power Web Stable Diffusion, explaining how they work together to enable running computationally intensive Stable Diffusion models entirely in web browsers without server support. For details on the overall system architecture, see [System Architecture](#1.1).

## Foundation Technologies

Web Stable Diffusion relies on several foundational technologies that make browser-based ML inference possible:

```mermaid
flowchart TD
    subgraph "ML Foundation"
        SD["Stable Diffusion Models"]
        PyTorch["PyTorch/Hugging Face"]
        Tokenizers["Tokenizers (Rust)"]
    end
    
    subgraph "Compilation & Optimization"
        TVM["Apache TVM Unity"]
        TorchDynamo["TorchDynamo & Torch FX"]
        TensorIR["TensorIR & MetaSchedule"]
        ParamOpt["Parameter Management"]
    end
    
    subgraph "Web Runtime"
        WebGPU["WebGPU API"]
        WASM["WebAssembly"]
        Emscripten["Emscripten"]
    end
    
    PyTorch --> TorchDynamo
    TorchDynamo --> TVM
    SD --> PyTorch
    
    TVM --> TensorIR
    TVM --> ParamOpt
    
    TVM --> WASM
    Tokenizers --> WASM
    
    WASM --> WebGPU
```

Sources: [README.md:95-110](), [walkthrough.ipynb:92-110]()

### WebGPU

WebGPU is a critical technology that enables GPU-accelerated computing directly in the browser. Unlike previous technologies like WebGL which were primarily designed for graphics, WebGPU provides a more general-purpose compute API similar to native GPU programming interfaces like Metal, Vulkan, or DirectX.

Key aspects of WebGPU in this project:
- Provides access to GPU compute shaders via WGSL (WebGPU Shading Language)
- Enables parallel processing for compute-intensive ML workloads
- Makes client-side ML inference feasible without server support
- Still evolving (Chrome Canary required at time of development)
- Has some limitations (e.g., currently only supports FP32 precision)

Sources: [README.md:12-15](), [README.md:115-126]()

### Apache TVM Unity

TVM Unity serves as the machine learning compilation framework that powers the entire pipeline. It enables:

1. Capturing PyTorch models as graph-level IR (Intermediate Representation)
2. Optimizing these models with TensorIR and MetaSchedule
3. Building efficient deployable artifacts for various targets (including WebGPU)
4. Creating a "Python-first" development experience for ML optimization

TVM Unity is an ongoing development in the Apache TVM project that facilitates the interactive development and deployment of ML models.

```mermaid
flowchart LR
    subgraph "TVM Unity Pipeline"
        direction LR
        PyTorch["PyTorch Model"] --> |"TorchDynamo\nCapture"| TVMIR["TVM IRModule"]
        TVMIR --> |"Optimization\nPipeline"| OptIR["Optimized IRModule"]
        OptIR --> |"Parameter\nManagement"| DeployIR["Deployable IR"]
        DeployIR --> |"Target-specific\nCodegen"| Artifacts["Deployable Artifacts"]
    end
    
    PyTorch --> |"import"| SD["SD Model Components"]
    Artifacts --> |"deploy to"| Web["Web Browser"]
    Artifacts --> |"deploy to"| Native["Native Runtime"]
```

Sources: [README.md:97-111](), [walkthrough.ipynb:113-116]()

### WebAssembly and Emscripten

WebAssembly (WASM) is a binary instruction format that enables high-performance execution of code in web browsers. In Web Stable Diffusion:

- WASM allows running the compiled TVM runtime in the browser
- Emscripten compiles C/C++ code (including TVM runtime) to WebAssembly
- The tokenizer is ported to WASM via Rust
- WASM bridges the gap between native code performance and web browser environments

Sources: [README.md:13](), [README.md:104](), [walkthrough.ipynb:57-63]()

## Machine Learning Components

The Stable Diffusion model architecture consists of several specialized neural networks working together to generate images from text:

```mermaid
flowchart LR
    subgraph "Stable Diffusion Pipeline"
        Tokenizer["Tokenizer"] --> |"tokens"| CLIP["CLIP Text Encoder"]
        CLIP --> |"text embeddings"| UNet["UNet Denoiser"]
        UNet --> |"denoised latents"| VAE["VAE Decoder"]
        VAE --> |"decoded image"| Image["Final Image"]
        
        Scheduler["Diffusion Scheduler"] --> |"control denoising"| UNet
    end
```

Sources: [walkthrough.ipynb:93-99](), [walkthrough.ipynb:221-224]()

### CLIP Text Encoder

CLIP (Contrastive Language-Image Pre-training) is a neural network trained on a variety of image-text pairs. In Stable Diffusion, the text encoder component of CLIP:

- Takes tokenized text (prompt) as input
- Transforms the tokens into text embeddings (768-dimensional vectors)
- Creates a representation of the text that guides the image generation process

The CLIP encoder is imported using a wrapper that captures the entire computational graph via TorchDynamo.

Sources: [walkthrough.ipynb:141-186]()

### UNet Denoiser

The UNet is the core component of the diffusion process:

- Gradually denoises random latent representations over multiple steps
- Uses text embeddings to guide the denoising toward matching the input prompt
- Implements classifier-free guidance to enhance adherence to the prompt
- Consumes the bulk of the computation in the Stable Diffusion pipeline

Implementation in Web Stable Diffusion captures the UNet along with latent concatenation and classifier-free guidance in a single computational graph.

Sources: [walkthrough.ipynb:221-261]()

### VAE Decoder

The Variational Autoencoder (VAE) decoder:

- Transforms the final denoised latent representation into an RGB image
- Includes scaling and normalization operations
- Outputs the final generated image

The VAE module is imported together with image normalization to simplify the pipeline.

Sources: [walkthrough.ipynb:325-364]()

### Diffusion Schedulers

Schedulers control the diffusion process by determining how noise is added and removed at each step:

- DPM-Solver Multistep Scheduler - An efficient solver used as default
- PNDM Scheduler - Original scheduler for Stable Diffusion v1.5
- Both maintain history of previous outputs to guide future steps

The scheduler implementations are manually created in Relax due to their dependency on state history.

Sources: [walkthrough.ipynb:267-318]()

## Optimization Techniques

Web Stable Diffusion employs several optimization techniques to make running large ML models in browsers feasible:

### Parameter Management

A key optimization is separating model parameters from computational graphs:

```mermaid
flowchart TB
    subgraph "Parameter Management"
        PyTorchModel["PyTorch Model"] --> |"Trace"| IRModule["IRModule with params"]
        IRModule --> |"detach_params"| SplitModule["IRModule without params"]
        IRModule --> |"detach_params"| Params["Separate Parameters"]
        
        SplitModule --> |"LiftTransformParams"| OptModule["Optimized IRModule"]
        Params --> |"transform_params"| TransformedParams["Transformed Parameters"]
        
        OptModule --> Deploy["Deployment"]
        TransformedParams --> Deploy
    end
```

This approach:
- Reduces the size of compiled artifacts
- Enables optimizing parameter-related computations at build time
- Facilitates memory planning for browser environments

Sources: [walkthrough.ipynb:472-486](), [walkthrough.ipynb:683-696]()

### Memory Optimization

Several memory optimization techniques are employed:

1. **Parameter Lifting** - Precomputing parameter transformations at build time
2. **Static Memory Planning** - Reusing memory across different operations
3. **Build-time Computation** - Moving computations from runtime to build time, including scheduler constants

These optimizations are critical for running within browser memory constraints.

Sources: [README.md:102-103](), [walkthrough.ipynb:805-815]()

### Kernel Fusion and Optimization

The system uses TVM's automatic optimization capabilities:

1. **Default optimization pipeline** - Includes constant folding and kernel fusion
2. **MetaSchedule** - Applies pre-tuned optimizations for tensor operations
3. **Target-specific code generation** - Generates optimized GPU shaders for WebGPU

These optimizations significantly improve runtime performance.

Sources: [walkthrough.ipynb:629-652](), [walkthrough.ipynb:981-1001]()

## Technology Integration Flow

The complete flow from model import to web deployment involves several stages:

```mermaid
sequenceDiagram
    participant PyTorch as "PyTorch Models"
    participant TRIR as "TVM IR & Optimization"
    participant Build as "Build System"
    participant Web as "Web Runtime"
    
    PyTorch->>TRIR: TorchDynamo capture
    TRIR->>TRIR: Optimize (fusion, memory planning)
    TRIR->>TRIR: Parameter lifting
    TRIR->>Build: Generate deployable IRModule
    TRIR->>Build: Transform parameters
    
    Build->>Build: Compute scheduler constants
    Build->>Build: Apply MetaSchedule optimizations
    Build->>Build: Build for target (WebGPU/native)
    
    Build->>Web: WASM module
    Build->>Web: Transformed parameters
    Build->>Web: Scheduler constants
    
    Web->>Web: Load models & constants
    Web->>Web: Execute inference pipeline
```

Sources: [README.md:107](), [walkthrough.ipynb:843-858]()

### Implementation Details

The key technologies are implemented across several components:

| Component | Technologies | Role |
|-----------|--------------|------|
| Model Tracing | TorchDynamo, Torch FX | Capture PyTorch models into TVM IR |
| Optimization | TVM Relax, TensorIR | Transform and optimize computation graphs |
| Parameter Management | Parameter lifting, transformation | Separate and optimize model weights |
| Compilation | MetaSchedule, TVM Codegen | Generate efficient code for targets |
| Web Runtime | WebGPU, WebAssembly, JavaScript | Execute models in browser |

Sources: [README.md:95-111](), [walkthrough.ipynb:1055-1073]()

## Limitations and Future Opportunities

The current implementation has some limitations but also opportunities for improvement:

### Limitations

- Requires Chrome Canary with WebGPU flags enabled
- Performance gap with native when robustness checks are enabled
- Limited to FP32 precision (FP16 not implemented in WebGPU yet)
- Requires significant GPU memory (8GB recommended)
- Currently primarily tested on Apple Silicon

### Future Opportunities

- Advanced optimizations like FlashAttention
- Quantization for better performance and memory usage
- Broader hardware support
- WebGPU maturation and performance improvements

Sources: [README.md:115-127]()

## Conclusion

Web Stable Diffusion represents a significant achievement in bringing compute-intensive ML models to web browsers through a combination of machine learning compilation, web technologies, and optimizations. The project demonstrates how modern browsers can run advanced AI workloads entirely on the client side, opening new possibilities for privacy-preserving and offline-capable AI applications.

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.py](build.py)
- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)

</details>



The Build Pipeline transforms PyTorch-based Stable Diffusion models into optimized WebGPU-compatible modules that can run entirely in the browser without server support. This page details the process of importing models from HuggingFace, optimizing them through TVM (Apache TVM Unity), and compiling them for web deployment. For details on using the compiled modules, see [Web Runtime](#3).

## Overview of the Build Process

The build pipeline handles the conversion of machine learning models into browser-deployable artifacts through a series of transformations.

```mermaid
flowchart TD
    subgraph "Input"
        PyTorch["PyTorch SD Models"]
        HF["HuggingFace Diffusers"]
    end
    
    subgraph "Build Pipeline"
        Trace["trace_models()"]
        Detach["relax.frontend.detach_params()"]
        Optimize["relax.pipeline.get_pipeline()"]
        Lift["relax.transform.LiftTransformParams()"]
        Split["split_transform_deploy_mod()"]
        BuildFunc["build()"]
        SaveParams["transform_params() & save_params()"]
        SaveScheduler["compute_save_scheduler_consts()"]
    end
    
    subgraph "Output"
        WASM["WebGPU WASM Module"]
        Params["Transformed Parameters"]
        SchedConst["Scheduler Constants"]
    end
    
    PyTorch --> HF
    HF --> Trace
    Trace --> Detach
    Detach --> Optimize
    Optimize --> Lift
    Lift --> Split
    Split --> BuildFunc
    Split --> SaveParams
    Split --> SaveScheduler
    BuildFunc --> WASM
    SaveParams --> Params
    SaveScheduler --> SchedConst
```

**Diagram Title: Build Pipeline Workflow**

Sources: [build.py:74-95](), [build.py:98-125](), [build.py:128-147](), [walkthrough.ipynb]()

## Build Process Components

The build process consists of several key stages, implemented in `build.py`:

| Stage | Description | Key Function |
|-------|-------------|--------------|
| Tracing Models | Imports models from HuggingFace and converts to TVM IRModules | `trace_models()` |
| Parameter Management | Separates model weights from computational graph | `legalize_and_lift_params()` |
| Optimization | Applies TVM optimization passes | `build()` |
| Compilation | Compiles for target platform (WebGPU/CUDA/Metal) | `relax.build()` |

Sources: [build.py:74-169]()

## Model Tracing and Import

The first step imports PyTorch models from HuggingFace's Stable Diffusion implementation and converts them to TVM's intermediate representation (IRModule).

```mermaid
flowchart LR
    subgraph "PyTorch Models"
        CLIP["CLIP Text Encoder"]
        UNet["UNet Denoiser"]
        VAE["VAE Decoder"]
    end
    
    subgraph "Additional Components"
        Concat["concat_embeddings"]
        ImageRGBA["image_to_rgba"]
        Schedulers["scheduler_steps"]
    end
    
    subgraph "TVM Integration"
        Merge["utils.merge_irmodules()"]
        IRMod["IRModule"]
        Detach["relax.frontend.detach_params()"]
        IRParams["IRModule + Parameters"]
    end
    
    CLIP --> Merge
    UNet --> Merge
    VAE --> Merge
    Concat --> Merge
    ImageRGBA --> Merge
    Schedulers --> Merge
    Merge --> IRMod
    IRMod --> Detach
    Detach --> IRParams
```

**Diagram Title: Model Tracing Process**

The model tracing process captures:

1. CLIP Text Encoder: Processes tokenized text prompts into embeddings
2. UNet: The core denoising network that predicts noise
3. VAE: Decoder that converts latent representations to images
4. Various utility functions and scheduler implementations

Sources: [build.py:74-95](), [walkthrough.ipynb:80-486]()

## Parameter Management

A critical aspect of the build pipeline is separating model parameters (weights) from computation. This optimization makes the browser deployment more efficient.

```mermaid
flowchart TD
    subgraph "Parameter Management"
        IRMod["Original IRModule"]
        Params["Model Parameters"]
        DCE["DeadCodeElimination"]
        LiftParams["LiftTransformParams"]
        Bundle["BundleModelParams"]
        Split["split_transform_deploy_mod"]
        ModTransform["mod_transform"]
        ModDeploy["mod_deploy"]
        TransformParams["transform_params()"]
        SaveParams["save_params()"]
    end
    
    IRMod --> DCE
    DCE --> LiftParams
    LiftParams --> Bundle
    Bundle --> Split
    Split --> ModTransform
    Split --> ModDeploy
    ModTransform --> TransformParams
    TransformParams --> SaveParams
```

**Diagram Title: Parameter Lifting and Transformation**

The parameter management process:

1. Separates model weights from computation
2. Lifts parameter transformations to build time
3. Creates two separate modules:
   - A transform module for build-time parameter computation
   - A deploy module that will be compiled for the browser

Sources: [build.py:98-125](), [walkthrough.ipynb:684-837]()

## Optimization and Compilation

After separating and transforming parameters, the pipeline applies TVM's optimization passes to the deploy module.

```mermaid
flowchart LR
    subgraph "Optimization & Compilation"
        ModDeploy["mod_deploy"]
        DB["meta_schedule.database"]
        MSApply["MetaScheduleApplyDatabase"]
        OptModule["Optimized Module"]
        Build["relax.build"]
        Target["Target (WebGPU/CUDA/Metal)"]
        Executable["Compiled Executable"]
        Export["export_library"]
        WASM["WASM/SO Output"]
    end
    
    ModDeploy --> MSApply
    DB --> MSApply
    MSApply --> OptModule
    OptModule --> Build
    Target --> Build
    Build --> Executable
    Executable --> Export
    Export --> WASM
```

**Diagram Title: Module Optimization and Compilation**

The optimization and compilation process:

1. Applies a pre-tuned optimization database to the IRModule
2. Compiles the module for the target platform (WebGPU for browser deployment)
3. Exports the compiled module as a WebAssembly file (.wasm) for web deployment or native library (.so) for local testing

Sources: [build.py:128-147](), [walkthrough.ipynb:983-1112]()

## Build Artifacts and Output

The build pipeline produces several artifacts that are used by the web runtime:

| Artifact | Description | Format | Purpose |
|----------|-------------|--------|---------|
| WebGPU Module | Compiled model code | .wasm | Core computation for browser |
| Transformed Parameters | Model weights | JSON+Binary | Model weights in optimized format |
| Scheduler Constants | Diffusion coefficients | JSON | Control diffusion process |

These artifacts are later loaded by the JavaScript runtime in the browser to execute the Stable Diffusion pipeline.

Sources: [build.py:147-169](), [walkthrough.ipynb:1113-1124]()

## Command-Line Interface

The build pipeline can be executed via command line using `build.py` with the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `--target` | Target platform (auto/webgpu) | auto |
| `--db-path` | Path to optimization database | log_db/ |
| `--artifact-path` | Output directory | dist |
| `--use-cache` | Whether to use cached IRModule | 1 |
| `--debug-dump` | Enable debug dumps | False |

Example usage:
```
python build.py --target webgpu --artifact-path dist
```

Sources: [build.py:14-43](), [build.py:150-169]()

## Build Process Execution Flow

The complete execution flow of the build pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Build as build.py
    participant Trace as trace.py
    participant TVM as tvm/relax
    participant Filesystem
    
    User->>Build: Execute build.py
    Build->>Build: Parse arguments
    
    alt use_cache=0 or no cache exists
        Build->>Trace: trace_models()
        Trace->>TVM: Convert PyTorch models to IRModules
        TVM-->>Build: IRModule + Parameters
        Build->>Build: legalize_and_lift_params()
        Build->>Filesystem: Save cached module
    else use_cache=1 and cache exists
        Build->>Filesystem: Load cached module
    end
    
    Build->>Build: build()
    Build->>TVM: Apply optimization database
    TVM-->>Build: Optimized module
    Build->>TVM: relax.build()
    TVM-->>Build: Compiled executable
    Build->>Filesystem: Save artifacts (WASM, parameters, constants)
    Build-->>User: Build complete
```

**Diagram Title: Build Pipeline Execution Flow**

Sources: [build.py:150-169](), [walkthrough.ipynb:852-1124]()

## Technical Details and Optimizations

The build pipeline incorporates several key optimizations to make Stable Diffusion viable in a browser environment:

1. **Parameter Separation**: Moves model weights out of the computational graph for efficient loading
2. **Computation Lifting**: Performs parameter transformations at build time instead of runtime
3. **Dead Code Elimination**: Removes unused parts of the model
4. **Meta Schedule Optimization**: Applies platform-specific optimizations for WebGPU
5. **Parameter Bundling**: Combines and organizes parameters for faster loading

For more details on specific optimization techniques used in the build pipeline, see [Memory Optimization Techniques](#6.3).

Sources: [build.py:98-125](), [walkthrough.ipynb:684-837]()

## Integration with the Web Runtime

The build pipeline produces artifacts that are consumed by the [Web Runtime](#3) component. The handoff between build and runtime happens through:

1. **WASM Module**: Loaded by TVM.js in the browser
2. **Parameter Files**: Loaded on demand using cached shards
3. **Scheduler Constants**: Loaded at initialization to control the diffusion process

Understanding this interface is critical for maintaining compatibility between build and runtime components.

Sources: [walkthrough.ipynb:1125-1148]()

---

# Page: Model Tracing and Conversion

# Model Tracing and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)
- [web_stable_diffusion/trace/__init__.py](web_stable_diffusion/trace/__init__.py)
- [web_stable_diffusion/trace/model_trace.py](web_stable_diffusion/trace/model_trace.py)

</details>



## Purpose and Scope

This document details the process of tracing and converting PyTorch models into TVM IRModules within the Web Stable Diffusion system. This is the initial phase of the build pipeline where PyTorch Stable Diffusion models are imported, traced, and converted into a representation that can be further optimized and compiled for browser execution.

For information about how the converted parameters are managed and processed, see [Parameter Management](#2.2). For details on optimization techniques applied after conversion, see [Optimization and Compilation](#2.3).

## Process Overview

The model tracing and conversion process transforms PyTorch Stable Diffusion models into TVM's intermediate representation (IRModule). This critical step prepares the models for optimization and compilation to WebGPU-compatible code.

### PyTorch to TVM Conversion Flow

```mermaid
flowchart TB
    subgraph "Conversion Process"
        PyTorch["PyTorch Models\n(HuggingFace)"] --> WrapperModules["Wrapper nn.Modules"]
        WrapperModules --> TorchDynamo["TorchDynamo/FX\nCapture"]
        TorchDynamo --> RelaxFunctions["Relax Functions"]
        RelaxFunctions --> IRModule["TVM IRModule"]
        IRModule --> Separated["IRModule + Separated Params"]
    end

    subgraph "Components Converted"
        CLIP["CLIP Text Encoder"]
        UNet["UNet Denoiser"]
        VAE["VAE Decoder"]
        Utilities["Utility Functions"]
    end

    CLIP --> WrapperModules
    UNet --> WrapperModules
    VAE --> WrapperModules
    Utilities --> RelaxFunctions
```

Sources: [walkthrough.ipynb:93-129](), [web_stable_diffusion/trace/model_trace.py:1-11]()

## Key Concepts

### TorchDynamo and Torch FX

TorchDynamo and Torch FX are PyTorch tools used to capture computational graphs from PyTorch models:

- **TorchDynamo**: Dynamically captures the execution of a PyTorch model and represents it as a graph
- **Torch FX**: Provides a graph-level intermediate representation (IR) of PyTorch models

These tools are essential for converting PyTorch's imperative execution model into a graph-based representation that TVM can optimize and compile.

### TVM IRModule

The IRModule is TVM's container for holding multiple functions in its graph-level IR called Relax. Each PyTorch model component is converted into a Relax function within this IRModule.

### Parameter Detachment

After conversion, parameters (weights) are detached from the IRModule to:
1. Reduce artifact size
2. Enable separate optimization of computation graph and parameters
3. Facilitate weight loading at runtime

Sources: [walkthrough.ipynb:112-148](), [walkthrough.ipynb:472-487]()

## Conversion Approach

Due to the constraints of web browser environments (no Python, PyTorch, etc.), two key approaches guide the conversion process:

```mermaid
flowchart LR
    subgraph "Conversion Principles"
        direction LR
        A["Capture Maximum\nComputation"] --> |"Less JavaScript\nat runtime"| C["Efficient Web Execution"]
        B["Separate Weights\nfrom Computation"] --> |"Smaller artifacts,\nflexible loading"| C
    end
```

Sources: [walkthrough.ipynb:112-129]()

## Component Tracing Implementation

The Web Stable Diffusion system traces and converts four main components from the Stable Diffusion pipeline:

```mermaid
flowchart TD
    subgraph "Stable Diffusion Components"
        direction TB
        Tokenizer["Text Tokenizer\n(skipped - using WASM)"]
        CLIP["CLIP Text Encoder"]
        UNet["UNet Denoiser"]
        VAE["VAE Decoder"]
    end

    subgraph "Traced Functions"
        direction TB
        clip_func["clip_to_text_embeddings()"]
        concat_func["concat_embeddings()"]
        unet_func["unet_latents_to_noise_pred()"]
        scheduler_func["scheduler_steps()"]
        vae_func["vae_to_image()"]
        rgba_func["image_to_rgba()"]
    end

    CLIP --> clip_func
    UNet --> unet_func
    VAE --> vae_func
    
    clip_func --> |"Output"| concat_func
    concat_func --> |"Input"| unet_func
    unet_func --> |"Output"| scheduler_func
    scheduler_func --> |"Loop back to\nUNet or continue"| vae_func
    vae_func --> |"Output"| rgba_func
```

Sources: [walkthrough.ipynb:94-107](), [web_stable_diffusion/trace/model_trace.py:13-148]()

### 1. CLIP Text Encoder Tracing

The CLIP text encoder converts tokenized input text to text embeddings:

```mermaid
flowchart LR
    subgraph "CLIP Tracing Process"
        CLIPWrapper["CLIPModelWrapper\nclass"] --> DynamoCapture["dynamo_capture_subgraphs()"]
        DynamoCapture --> IRModule["TVM IRModule\nwith 'clip' function"]
    end
```

Implementation details:
- Creates a wrapper class `CLIPModelWrapper` to encapsulate CLIP functionality
- Uses `dynamo_capture_subgraphs` with `keep_params_as_input=True` to preserve parameter structure
- Captures graph with a synthetic input tensor of shape `(1, 77)` (maximum token length)

Sources: [web_stable_diffusion/trace/model_trace.py:13-34](), [walkthrough.ipynb:147-186]()

### 2. UNet Latent-to-Noise Prediction Tracing

The UNet denoiser is the core component of the diffusion process, converting latent representations to noise predictions:

```mermaid
flowchart LR
    subgraph "UNet Tracing Process"
        GetUNet["get_unet()"] --> UNetWrapper["UNetModelWrapper\nclass"]
        UNetWrapper --> SymbolicTrace["fx.symbolic_trace()"]
        SymbolicTrace --> FromFX["from_fx()"]
        FromFX --> IRModule["TVM IRModule\nwith 'unet' function"]
    end
```

Implementation details:
- Creates a wrapper that includes:
  - Latent concatenation (duplicating the input for conditional and unconditional paths)
  - UNet forward pass
  - Classifier-free guidance computation (combining conditional and unconditional predictions)
- Uses `symbolic_trace` to capture the graph
- Includes inputs for latents, timestep tensor, and text embeddings

Sources: [web_stable_diffusion/trace/model_trace.py:37-72](), [walkthrough.ipynb:222-261]()

### 3. VAE Decoder Tracing

The VAE decoder converts the final latent representation to an image:

```mermaid
flowchart LR
    subgraph "VAE Tracing Process"
        GetVAE["get_vae()"] --> VAEWrapper["VAEModelWrapper\nclass"]
        VAEWrapper --> SymbolicTrace["fx.symbolic_trace()"]
        SymbolicTrace --> FromFX["from_fx()"]
        FromFX --> IRModule["TVM IRModule\nwith 'vae' function"]
    end
```

Implementation details:
- Creates a wrapper that includes:
  - Latent scaling (by factor 1/0.18215)
  - VAE decoding
  - Image normalization (scaling to [0,255] range and permuting dimensions)
- Captures the entire pipeline to minimize JavaScript processing

Sources: [web_stable_diffusion/trace/model_trace.py:75-108](), [walkthrough.ipynb:324-364]()

### 4. Utility Functions Implementation

Several utility functions are implemented directly in Relax without going through PyTorch tracing:

1. **Image to RGBA Conversion**
   - Converts the normalized image to RGBA format for web display
   - Implemented using TVM's tensor expression (te) API
   - Uses bit operations to pack RGB values into a single uint32 value

2. **Embedding Concatenation**
   - Concatenates conditional and unconditional embeddings for batched processing
   - Implemented directly as a Relax function

3. **Scheduler Step Functions**
   - Implemented as separate Relax functions (covered in the [Schedulers and Diffusion Process](#3.2) page)

Sources: [web_stable_diffusion/trace/model_trace.py:111-148](), [walkthrough.ipynb:366-403](), [walkthrough.ipynb:188-215]()

## Merging Components

After tracing all components, they are merged into a single TVM IRModule:

```python
mod: tvm.IRModule = utils.merge_irmodules(
    clip,
    unet,
    vae,
    concat_embeddings,
    image_to_rgba,
    *schedulers,
)
```

The resulting IRModule contains all the functions needed for the Stable Diffusion pipeline:

| Function Name | Purpose | Source |
|---------------|---------|--------|
| `clip` | Text encoding | CLIP model |
| `unet` | Denoising | UNet model |
| `vae` | Image decoding | VAE model |
| `concat_embeddings` | Embedding preparation | Utility |
| `image_to_rgba` | Image formatting | Utility |
| `*_scheduler_*` | Diffusion process control | Scheduler |

Sources: [walkthrough.ipynb:444-465]()

## Parameter Detachment

After the combined IRModule is created, parameters are detached from the module to reduce artifact size and enable separate optimization:

```python
mod, params = relax.frontend.detach_params(mod)
```

This returns two objects:
1. A modified IRModule with parameters replaced by placeholders
2. A dictionary of parameter tensors organized by function name

This separation enables:
- Smaller compiled artifacts
- Separate optimization of computation and parameters
- Flexible parameter loading strategies at runtime

Sources: [walkthrough.ipynb:472-487]()

## Conversion Result

After the conversion process, the system has:

```mermaid
flowchart TB
    PyTorch["PyTorch Models\n(from HuggingFace)"] --> Conversion["Tracing &\nConversion"]
    Conversion --> IRModule["TVM IRModule\n(Computation Graph)"]
    Conversion --> Params["Detached\nParameters"]
    
    subgraph "IRModule Contents"
        clip["CLIP Function"]
        unet["UNet Function"]
        vae["VAE Function"]
        utils["Utility Functions"]
        sched["Scheduler Functions"]
    end
    
    IRModule --> clip
    IRModule --> unet
    IRModule --> vae
    IRModule --> utils
    IRModule --> sched
    
    Params --> |"Used by"| clip
    Params --> |"Used by"| unet
    Params --> |"Used by"| vae
```

The next step in the pipeline is parameter transformation and optimization, covered in [Parameter Management](#2.2).

Sources: [walkthrough.ipynb:530-567]()

## Developer Notes

When implementing new model versions or architectures:
- The VAE decoder wrapper requires manual modification based on model version
- Proper configuration of cross-attention dimensions is critical for UNet tracing
- Custom operations not supported in WebGPU may require direct Relax implementation

Sources: [web_stable_diffusion/trace/model_trace.py:93-99](), [web_stable_diffusion/trace/model_trace.py:53-63]()

---

# Page: Parameter Management

# Parameter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [log_db/database_tuning_record.json](log_db/database_tuning_record.json)
- [log_db/database_workload.json](log_db/database_workload.json)
- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)
- [web_stable_diffusion/utils.py](web_stable_diffusion/utils.py)

</details>



This document explains how model parameters (weights) are handled, transformed, and optimized in the Web Stable Diffusion system. Parameter management is a critical component for efficiently deploying large machine learning models like Stable Diffusion to web browsers, as it directly impacts model size, load times, and runtime performance. For information about how these parameters are used during model execution, see [Web Runtime](#3).

## Overview of Parameter Management

Web Stable Diffusion employs a sophisticated parameter management strategy that separates model logic from model weights. This separation is fundamental to making these large models run efficiently in browser environments with limited resources.

```mermaid
flowchart TD
    subgraph "Build-time Parameter Management"
        A["PyTorch Models"] -->|"Import"| B["IRModule with embedded weights"]
        B -->|"detach_params"| C["IRModule with placeholders"]
        B -->|"detach_params"| D["Parameter dictionary"]
        C -->|"LiftTransformParams"| E["IRModule with transform functions"]
        E -->|"Split"| F["Transform IRModule"]
        E -->|"Split"| G["Deploy IRModule"]
        F -->|"transform_params"| H["Transformed parameters"]
        D -->|"Input to"| F
        H -->|"save_params"| I["Parameter cache files"]
    end
    
    subgraph "Runtime Parameter Management"
        I -->|"load at runtime"| J["Web application"]
        G -->|"Compile to WebGPU"| K["Compiled model"]
        K -->|"load at runtime"| J
    end
```

Sources: [walkthrough.ipynb:472-496](), [web_stable_diffusion/utils.py:86-106]()

## Parameter Separation

The first key aspect of parameter management is separating model weights from the computational graph (IRModule). This separation is implemented using the `relax.frontend.detach_params` function:

```
mod, params = relax.frontend.detach_params(mod)
```

This function transforms the IRModule by:
1. Removing constant tensors (weights) from the IRModule
2. Replacing them with placeholder variables
3. Storing the weights separately in a parameters dictionary

The separation offers several benefits:
- Reduces the size of the IRModule
- Enables more efficient memory planning
- Allows for separate optimization of weights and computation
- Facilitates deployment to web environments

```mermaid
flowchart LR
    subgraph "Before Separation"
        A["IRModule"] --> B["Computational Graph"]
        A --> C["Weight Parameters"]
    end
    
    subgraph "After Separation"
        D["IRModule"] --> E["Computational Graph"]
        D --> F["Parameter Placeholders"]
        G["Parameter Dictionary"] --> H["Actual Weight Values"]
    end
    
    A -->|"detach_params"| D
    A -->|"detach_params"| G
```

Sources: [walkthrough.ipynb:472-496]()

## Parameter Transformation

After separation, the system performs transformations on the model parameters. This is implemented through the `LiftTransformParams` pass and the `transform_params` function.

### Lifting Parameter Transformations

The `LiftTransformParams` pass identifies computations that can be performed on constant parameters ahead of time and creates separate functions for these computations:

```
mod = relax.transform.LiftTransformParams()(mod)
```

This creates new functions with names ending in `_transform_params` (like `clip_transform_params`, `unet_transform_params`, and `vae_transform_params`) that compute transformed versions of the parameters during the build stage rather than at runtime.

```mermaid
flowchart TD
    subgraph "Original IRModule"
        A["clip function"] --> B["Computation on input"]
        A --> C["Computation on weights"]
        D["unet function"] --> E["Computation on input"]
        D --> F["Computation on weights"]
        G["vae function"] --> H["Computation on input"]
        G --> I["Computation on weights"]
    end
    
    subgraph "After LiftTransformParams"
        J["clip function"] --> K["Computation on input"]
        J --> L["Use transformed weights"]
        M["clip_transform_params function"] --> N["Computation on weights"]
        
        O["unet function"] --> P["Computation on input"]
        O --> Q["Use transformed weights"]
        R["unet_transform_params function"] --> S["Computation on weights"]
        
        T["vae function"] --> U["Computation on input"]
        T --> V["Use transformed weights"]
        W["vae_transform_params function"] --> X["Computation on weights"]
    end
    
    A -->|"transform"| J
    C -->|"lift to"| M
    D -->|"transform"| O
    F -->|"lift to"| R
    G -->|"transform"| T
    I -->|"lift to"| W
```

Sources: [walkthrough.ipynb:686-696](), [walkthrough.ipynb:704-736]()

### Applying Parameter Transformations

The actual transformation is performed by the `transform_params` function from `utils.py`:

```python
new_params = utils.transform_params(mod_transform, params)
```

This function:
1. Builds the transform module for execution
2. Creates a virtual machine to run the transformations
3. Executes each transformation function with the corresponding parameters
4. Returns a dictionary of transformed parameters

Sources: [web_stable_diffusion/utils.py:86-94](), [walkthrough.ipynb:835-836]()

## Parameter Storage and Loading

### Saving Parameters

After transformation, parameters are saved to disk using the `save_params` function:

```python
utils.save_params(new_params, artifact_path="dist")
```

This function:
1. Organizes parameters by model (CLIP, UNet, VAE)
2. Creates a dictionary with unique identifiers for each parameter tensor
3. Saves them to a parameter cache file using `tvmjs.dump_ndarray_cache`
4. Stores metadata about the number of parameters for each model

The output is stored in two files:
- `ndarray-cache.json`: Contains parameter metadata and storage information
- `ndarray-cache-b16.json`: A BF16 (brain floating point) version for reduced size

```mermaid
flowchart TD
    A["Transformed Parameters Dictionary"] --> B["save_params function"]
    B --> C["Meta-data creation"]
    C --> D["Parameter dictionary creation"]
    D --> E["tvmjs.dump_ndarray_cache"]
    E --> F["ndarray-cache.json"]
    E --> G["ndarray-cache-b16.json (BF16 format)"]
```

Sources: [web_stable_diffusion/utils.py:97-106](), [walkthrough.ipynb:824-828]()

### Loading Parameters

At runtime, parameters are loaded using the `load_params` function:

```python
params = utils.load_params(artifact_path, device)
```

This function:
1. Loads parameters from the cache file using `tvmjs.load_ndarray_cache`
2. Reconstructs the parameter dictionary structure for each model
3. Returns a dictionary organized by model with lists of parameter arrays

Sources: [web_stable_diffusion/utils.py:109-120]()

## Scheduler Constants

In addition to model weights, the system also precomputes constants used by the diffusion schedulers. These constants are computed during the build phase and saved alongside the model parameters:

```python
trace.compute_save_scheduler_consts(artifact_path="dist")
```

This approach ensures that complex mathematical computations related to the diffusion process don't need to be performed at runtime in the browser.

Sources: [walkthrough.ipynb:832-834]()

## Parameter Management in the Build Pipeline

Parameter management is integrated into the overall build pipeline of Web Stable Diffusion. The complete workflow involves several steps:

```mermaid
flowchart TD
    A["PyTorch Models (HuggingFace)"] -->|"Import"| B["IRModule with embedded weights"]
    B -->|"Default optimization pipeline"| C["Optimized IRModule"]
    C -->|"detach_params"| D["IRModule with placeholders"]
    C -->|"detach_params"| E["Original parameters dict"]
    D -->|"LiftTransformParams"| F["IRModule with transform functions"]
    F -->|"split_transform_deploy_mod"| G["Transform IRModule"]
    F -->|"split_transform_deploy_mod"| H["Deploy IRModule"]
    
    E -->|"transform_params"| I["Transformed parameters"]
    G -->|"transform_params"| I
    
    subgraph "Artifact Generation"
        I -->|"save_params"| J["Parameter cache files"]
        K["Scheduler constants"] -->|"compute_save_scheduler_consts"| L["Scheduler constant files"]
        H -->|"Compilation"| M["WebGPU module"]
    end
    
    subgraph "Web Deployment"
        J --> N["Web Runtime"]
        L --> N
        M --> N
    end
```

This workflow demonstrates how parameter management in Web Stable Diffusion optimizes build-time operations to minimize runtime computational load in the browser environment.

Sources: [walkthrough.ipynb:621-845]()

## Parameter Management Benefits

The parameter management approach in Web Stable Diffusion provides several key benefits:

| Benefit | Description |
|---------|-------------|
| Reduced Model Size | By separating and optimizing parameters, the deployable model size is minimized |
| Ahead-of-time Computation | Parameter transformations are performed during build, not at runtime |
| Memory Efficiency | Parameters can be loaded and managed more efficiently in memory-constrained environments |
| Simplified Runtime | The web runtime only needs to load parameters rather than compute transformations |
| Cross-platform Portability | Parameter files can be universally deployed to different environments |
| Optimized Data Types | Parameters can be stored in different precision formats (like BF16) to reduce size |

Sources: [walkthrough.ipynb:804-813]()

## Summary

Parameter management in Web Stable Diffusion is a sophisticated system that:

1. Separates model weights from computational graphs
2. Lifts computations on parameters to build time
3. Transforms parameters for more efficient runtime use
4. Stores parameters in optimized formats
5. Provides efficient loading mechanisms at runtime

This approach is crucial for enabling the deployment of large-scale diffusion models to web browsers, where computational resources and memory are limited compared to server environments.

---

# Page: Optimization and Compilation

# Optimization and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.py](build.py)
- [log_db/database_tuning_record.json](log_db/database_tuning_record.json)
- [log_db/database_workload.json](log_db/database_workload.json)
- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)

</details>



This document details the optimization and compilation process used in Web Stable Diffusion to transform PyTorch models into efficient WebGPU-compatible modules. It covers the optimization techniques employed to make large machine learning models run in web browsers and explains the compilation pipeline that produces the final deployable artifacts.

For information about the initial model tracing and conversion from PyTorch, see [Model Tracing and Conversion](#2.1). For details on how model parameters are handled, see [Parameter Management](#2.2).

## Optimization Pipeline Overview

The optimization process transforms imported TVM IRModules (Intermediate Representation Modules) containing Stable Diffusion model components into optimized forms suitable for web deployment. This process involves several key steps:

```mermaid
flowchart TB
    subgraph "Traced IRModule"
        A["Raw IRModule"]
    end
    
    subgraph "Optimization Pipeline"
        B["Default Optimization\n(Kernel Fusion, Constant Folding)"]
        C["Dead Code Elimination\n(Remove Unused Components)"]
        D["Parameter Computation Lifting\n(Extract Weight Transformations)"]
        E["Transform/Deploy Module Split\n(Separate Build-time from Runtime)"]
    end
    
    subgraph "Compilation"
        F["Meta Schedule Application\n(Hardware-specific Optimizations)"]
        G["Library Export\n(Target-specific Artifacts)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [build.py:97-126](), [walkthrough.ipynb:110-167]()

## Default Optimization Pipeline

The first stage in the optimization process applies TVM Relax's standard optimization passes to the IRModule:

```python
# Apply the default optimization pipeline.
mod = relax.pipeline.get_pipeline()(mod)
```

This pipeline primarily includes:

1. **Constant folding** - Evaluates constant expressions at compile time
2. **Kernel fusion** - Combines multiple operations into single kernels to reduce memory transfers

Sources: [walkthrough.ipynb:630-651]()

## Dead Code Elimination

After the initial optimization, unused elements may exist in the IRModule. The dead code elimination pass removes these elements by keeping only the referenced functions:

```python
model_names = ["clip", "unet", "vae"]
scheduler_func_names = [
    name
    for scheduler in trace.schedulers
    for name in scheduler.scheduler_steps_func_names()
]
entry_funcs = (
    model_names + scheduler_func_names + ["image_to_rgba", "concat_embeddings"]
)

# Clean up unused parts of the IRModule.
mod = relax.transform.DeadCodeElimination(entry_funcs)(mod)
```

This pass ensures that only the necessary components are kept in the compilation pipeline, reducing the final artifact size.

Sources: [walkthrough.ipynb:655-677](), [build.py:103-110]()

## Parameter Computation Lifting

A key optimization for the web deployment of Stable Diffusion is to precompute as much as possible during the build phase rather than at runtime:

```mermaid
flowchart TB
    subgraph "Original Model"
        A["Model with\nEmbedded Parameter\nComputations"]
    end
    
    subgraph "After Lifting"
        B["transform_params\nFunction for Build-time"]
        C["Optimized Model\nFunction for Runtime"]
    end
    
    subgraph "Execution Phase"
        D["Build Time"]
        E["Runtime (Browser)"]
    end
    
    A -->|"LiftTransformParams Pass"| B
    A -->|"LiftTransformParams Pass"| C
    
    B -->|"Executed during"| D
    C -->|"Executed during"| E
    
    D -->|"Generates"| F["Precomputed\nParameter Values"]
    
    F -->|"Loaded by"| E
```

The `LiftTransformParams` pass is crucial for web deployment because:

1. It separates weight parameter-related computations from the runtime model
2. These computations can be performed once during build time instead of every time the model is run
3. It significantly reduces the computational load on the browser

After applying this pass, new functions with names ending in `_transform_params` are created in the IRModule. These functions compute the parameter transformations at build time.

Sources: [walkthrough.ipynb:681-731](), [build.py:112-119]()

## Splitting Build and Runtime Modules

Once parameter computation is lifted, the IRModule is split into two parts:

```python
mod_transform, mod_deploy = utils.split_transform_deploy_mod(
    mod, model_names, entry_funcs
)
```

This creates:
1. `mod_transform` - Contains parameter transformation functions executed during build
2. `mod_deploy` - Contains the runtime model functions executed in the browser

The split approach separates build-time computation from runtime execution, enabling a more efficient web deployment.

Sources: [walkthrough.ipynb:745-798](), [build.py:116-118]()

## Computing and Storing Constants

Two types of constants are precomputed and saved:

1. **Model Parameter Constants**: Weight parameters and related computations that were lifted
2. **Scheduler Constants**: Coefficients used by the Stable Diffusion schedulers at each UNet iteration

```python
# Compute and save the scheduler constants.
trace.compute_save_scheduler_consts(artifact_path="dist")
# Compute and save the models's weight parameters.
new_params = utils.transform_params(mod_transform, params)
utils.save_params(new_params, artifact_path="dist")
```

Precomputing these values eliminates the need for complex computations in the web environment.

Sources: [walkthrough.ipynb:801-837](), [build.py:122-124]()

## Meta-Scheduling for Hardware Optimization

The final optimization step involves applying TVM's meta-scheduler to optimize the code for specific hardware targets:

```mermaid
flowchart LR
    subgraph "Target Detection"
        A["Auto Target Detection"]
        B["Manual Target Specification"]
    end
    
    subgraph "Target Options"
        C["WebGPU"]
        D["CUDA"]
        E["Metal (Apple)"]
        F["LLVM (CPU)"]
    end
    
    subgraph "Meta-Scheduling"
        G["Apply Optimized Kernels\nfrom Database"]
        H["Build for Target"]
    end
    
    subgraph "Output"
        I["WASM for WebGPU"]
        J["Native Libraries\nfor Other Targets"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H
    
    H -->|"WebGPU Target"| I
    H -->|"Native Targets"| J
```

The meta-scheduler applies hardware-specific optimizations from a database of tuned kernels. This process adapts the computation patterns to the specific characteristics of each target platform:

```python
def build(mod: tvm.IRModule, args: Dict) -> None:
    from tvm import meta_schedule as ms

    db = ms.database.create(work_dir=args.db_path)
    with args.target, db, tvm.transform.PassContext(opt_level=3):
        mod_deploy = relax.transform.MetaScheduleApplyDatabase(enable_warning=True)(mod)

    debug_dump_script(mod_deploy, "mod_build_stage.py", args)

    ex = relax.build(mod_deploy, args.target)

    target_kind = args.target.kind.default_keys[0]

    if target_kind == "webgpu":
        output_filename = f"stable_diffusion_{target_kind}.wasm"
    else:
        output_filename = f"stable_diffusion_{target_kind}.so"

    debug_dump_shader(ex, f"stable_diffusion_{target_kind}", args)
    ex.export_library(os.path.join(args.artifact_path, output_filename))
```

This function:
1. Creates a meta-schedule database
2. Applies optimizations from the database to the module
3. Builds the module for the specified target
4. Exports the library in the appropriate format (.wasm for WebGPU, .so for native targets)

Sources: [build.py:128-147](), [walkthrough.ipynb:844-869]()

## Target Detection and Specification

The build process includes automatic target detection or allows manual specification:

```python
def _parse_args():
    args = argparse.ArgumentParser()
    args.add_argument("--target", type=str, default="auto")
    # ... other arguments ...

    parsed = args.parse_args()

    if parsed.target == "auto":
        if system() == "Darwin":
            target = tvm.target.Target("apple/m1-gpu")
        else:
            has_gpu = tvm.cuda().exist
            target = tvm.target.Target("cuda" if has_gpu else "llvm")
        print(f"Automatically configuring target: {target}")
        parsed.target = tvm.target.Target(target, host="llvm")
    elif parsed.target == "webgpu":
        parsed.target = tvm.target.Target(
            "webgpu", host="llvm -mtriple=wasm32-unknown-unknown-wasm"
        )
    else:
        parsed.target = tvm.target.Target(parsed.target, host="llvm")
    return parsed
```

For WebGPU targets, the compiler uses WASM as the host with appropriate triplet specification.

Sources: [build.py:14-43]()

## Output Artifacts

The compilation process produces different artifacts based on the target:

| Target | Output | Description |
|--------|--------|-------------|
| WebGPU | `stable_diffusion_webgpu.wasm` | WebAssembly module for browser execution |
| CUDA | `stable_diffusion_cuda.so` | Shared library for NVIDIA GPUs |
| Metal (Apple) | `stable_diffusion_metal.so` | Shared library for Apple GPUs |
| LLVM (CPU) | `stable_diffusion_llvm.so` | Shared library for CPU execution |

Additionally, the build process outputs:
- Transformed parameters (`dist/params` directory)
- Scheduler constants
- Debug artifacts if debug dumping is enabled

Sources: [build.py:46-52](), [build.py:140-147]()

## Complete Build Process

The complete build process combines all these steps:

```mermaid
sequenceDiagram
    participant Models as PyTorch Models
    participant Trace as Tracing
    participant Optimize as Optimization
    participant ParamSplit as Parameter Splitting
    participant MetaSchedule as Meta-scheduling
    participant Build as Building
    participant Export as Exporting

    Models->>Trace: Import models from PyTorch
    Trace->>Optimize: Apply default optimization pipeline
    Optimize->>Optimize: Eliminate dead code
    Optimize->>ParamSplit: Lift parameter computations
    ParamSplit->>ParamSplit: Split transform/deploy modules
    ParamSplit->>ParamSplit: Compute and save constants
    ParamSplit->>MetaSchedule: Apply meta-schedule database
    MetaSchedule->>Build: Build for target
    Build->>Export: Export library for target
```

The main function in `build.py` orchestrates this process:

```python
if __name__ == "__main__":
    ARGS = _parse_args()
    os.makedirs(ARGS.artifact_path, exist_ok=True)
    os.makedirs(os.path.join(ARGS.artifact_path, "debug"), exist_ok=True)
    torch_dev_key = utils.detect_available_torch_device()
    cache_path = os.path.join(ARGS.artifact_path, "mod_cache_before_build.pkl")
    use_cache = ARGS.use_cache and os.path.isfile(cache_path)
    if not use_cache:
        mod, params = trace_models(torch_dev_key)
        mod = legalize_and_lift_params(mod, params, ARGS)
        with open(cache_path, "wb") as outfile:
            pickle.dump(mod, outfile)
        print(f"Save a cached module to {cache_path}.")
    else:
        print(
            f"Load cached module from {cache_path} and skip tracing. "
            "You can use --use-cache=0 to retrace"
        )
        mod = pickle.load(open(cache_path, "rb"))
    build(mod, ARGS)
```

This process can also use caching to avoid retracing models during development.

Sources: [build.py:150-169]()

## Performance Considerations

The optimization and compilation pipeline makes several performance-focused design decisions:

1. **Minimize Runtime Computation**: Shifts as much computation as possible to build time
2. **Reduce Memory Transfers**: Fuses kernels to minimize data movement
3. **Hardware-specific Optimization**: Uses meta-scheduling to generate optimized code for each target
4. **Parameter Transformation Offloading**: Precomputes transformed parameters to reduce runtime workload
5. **Efficient Memory Usage**: Eliminates dead code and optimizes data layout

These optimizations are crucial for running compute-intensive Stable Diffusion models in browser environments with limited resources.

Sources: [walkthrough.ipynb:119-129](), [walkthrough.ipynb:801-816]()

## Debugging Support

The build process includes mechanisms for debugging:

```python
def debug_dump_script(mod, name, args):
    """Debug dump mode"""
    if not args.debug_dump:
        return
    dump_path = os.path.join(args.artifact_path, "debug", name)
    with open(dump_path, "w") as outfile:
        outfile.write(mod.script(show_meta=True))
    print(f"Dump mod to {dump_path}")


def debug_dump_shader(ex, name, args):
    """Debug dump mode"""
    if not args.debug_dump:
        return
    target_kind = args.target.kind.default_keys[0]
    suffix_map = {
        "webgpu": ".wgsl",
        "cuda": ".cu",
        "metal": ".mtl",
    }
    suffix = suffix_map.get(target_kind, ".txt")
    dump_path = os.path.join(args.artifact_path, "debug", name + suffix)
    source = ex.mod.imported_modules[0].imported_modules[0].get_source()
    with open(dump_path, "w") as outfile:
        outfile.write(source)
    print(f"Dump shader to {dump_path}")
```

These functions dump the IRModule script and generated shaders to files when debug mode is enabled, helping developers understand each transformation step.

Sources: [build.py:46-71]()

The optimization and compilation pipeline represents a critical component of the Web Stable Diffusion system, enabling large machine learning models to run efficiently in web browsers by maximizing build-time computation and applying hardware-specific optimizations.

---

# Page: Web Runtime

# Web Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/local-config.json](web/local-config.json)
- [web/stable_diffusion.html](web/stable_diffusion.html)
- [web/stable_diffusion.js](web/stable_diffusion.js)

</details>



The Web Runtime component represents the browser-side execution environment responsible for loading and running the compiled Stable Diffusion models. This page documents the JavaScript implementation that orchestrates model execution, memory management, and GPU-accelerated inference through WebGPU. For information about how models are compiled for this runtime, see [Build Pipeline](#2).

## Runtime Architecture Overview

The Web Runtime consists of several integrated components that work together to enable Stable Diffusion image generation directly in the browser:

```mermaid
graph TD
    subgraph "Web Runtime Components"
        SDJS["StableDiffusionInstance"] --> Pipeline["Pipeline Classes"]
        Pipeline --> PNDM["TVMPNDMScheduler"]
        Pipeline --> DPM["TVMDPMSolverMultistepScheduler"]
        Pipeline --> Euler["EulerDiscreteScheduler"]
        Pipeline --> ModelFuncs["Model Functions"]
        
        ModelFuncs --> CLIP["clipToTextEmbeddings"]
        ModelFuncs --> UNET["unetLatentsToNoisePred"]
        ModelFuncs --> VAE["vaeToImage"]
        
        TVM["TVM.js Runtime"] --> WebGPU["WebGPU Execution"]
        TVM --> MemoryMgmt["Memory Management"]
        TVM --> ParamCache["Parameter Cache"]
        
        Pipeline --> TVM
    end
    
    User["Browser User"] --> HTML["HTML Interface"]
    HTML --> SDJS
    
    WebGPU --> GPU["GPU Hardware"]
```

Sources: [web/stable_diffusion.js:250-493](), [web/stable_diffusion.js:737-988]()

The Web Runtime employs two main pipeline implementations:
- `StableDiffusionPipeline` for Stable Diffusion 1.5
- `DiffusionXLPipeline` for Stable Diffusion XL

Both are orchestrated by the `StableDiffusionInstance` class which handles initialization, model loading, and execution flow.

## Initialization Sequence

The runtime follows a multi-stage initialization process to prepare the environment for inference:

```mermaid
sequenceDiagram
    participant User
    participant Instance as "StableDiffusionInstance"
    participant TVM as "TVM Runtime"
    participant WebGPU
    participant Cache as "Parameter Cache"
    participant Tokenizer

    User->>Instance: asyncInit()
    Note over Instance: Start initialization
    
    Instance->>Instance: asyncInitConfig()
    Note over Instance: Load configuration from JSON
    
    Instance->>TVM: asyncInitTVM(wasmUrl, cacheUrl)
    TVM->>WebGPU: initWebGPU(device)
    Note over WebGPU: Initialize WebGPU device
    
    TVM->>Cache: fetchNDArrayCache(cacheUrl)
    Note over Cache: Load model parameters
    
    Instance->>Instance: asyncInitPipeline(schedulerConstUrl, tokenizer)
    Instance->>Tokenizer: getTokenizer(tokenizerName)
    Note over Tokenizer: Initialize CLIP tokenizer
    
    Instance->>TVM: createVirtualMachine(device)
    Note over TVM: Create TVM virtual machine
    
    TVM->>TVM: getParamsFromCache(...)
    Note over TVM: Fetch model parameters
    
    TVM->>WebGPU: asyncLoadWebGPUPipelines()
    Note over WebGPU: Prepare WebGPU pipelines
    
    Instance->>User: Ready for inference
```

Sources: [web/stable_diffusion.js:752-898]()

## Scheduler Implementations

The Web Runtime includes three different schedulers that control the diffusion process:

### 1. PNDM Scheduler

The PNDM scheduler (Pseudo Numerical Methods for Diffusion Models) implements a multi-step denoising process with an internal history of noise prediction.

```mermaid
graph TD
    subgraph "TVMPNDMScheduler"
        Input["Sample + Model Output"] --> History["History Management"]
        History --> Step["Step Function"]
        
        Step --> SelectFunc["Select Function Based on Counter"]
        SelectFunc --> Predict["Calculate New Latents"]
        
        Predict --> Output["New Latents"]
    end
```

Sources: [web/stable_diffusion.js:4-102]()

### 2. DPM-Solver Multistep Scheduler

The DPM-Solver Multistep scheduler provides a faster generation process with fewer steps while maintaining quality.

```mermaid
graph TD
    subgraph "TVMDPMSolverMultistepScheduler"
        Input["Sample + Model Output"] --> Convert["Convert Model Output"]
        Convert --> Step["Step Function"]
        
        Step --> ApplyCoefficients["Apply c0, c1, c2 Coefficients"]
        ApplyCoefficients --> SaveHistory["Save Current Output"]
        
        SaveHistory --> Output["New Latents"]
    end
```

Sources: [web/stable_diffusion.js:107-181]()

### 3. Euler Discrete Scheduler

The Euler Discrete scheduler implements a simpler approach with direct stepping based on sigma values.

```mermaid
graph TD
    subgraph "EulerDiscreteScheduler"
        Input["Sample + Model Output"] --> Scale["Scale Model Input"]
        Scale --> Step["Step Function"]
        
        Step --> ApplySigma["Apply Sigma Transition"]
        
        ApplySigma --> Output["New Latents"]
    end
```

Sources: [web/stable_diffusion.js:183-248]()

## Inference Pipeline Execution Flow

The generation process follows a precise sequence of steps, orchestrated by the pipeline classes:

```mermaid
sequenceDiagram
    participant User
    participant SD as "StableDiffusionInstance"
    participant Pipeline as "Pipeline Class"
    participant CLIP as "CLIP Text Encoder"
    participant UNet as "UNet Denoiser"
    participant Scheduler
    participant VAE as "VAE Decoder"
    
    User->>SD: generate()
    
    SD->>Pipeline: generate(prompt, negPrompt, ...)
    
    Note over Pipeline: Text Embedding Stage
    Pipeline->>CLIP: tokenize(prompt)
    Pipeline->>CLIP: clipToTextEmbeddings(tokens)
    CLIP-->>Pipeline: text embeddings
    
    Note over Pipeline: Initial Latent Generation
    Pipeline->>Pipeline: Generate initial random latents
    
    Note over Pipeline: Denoising Loop
    loop For each step in scheduler
        Pipeline->>UNet: unetLatentsToNoisePred(latents, timestep, embeddings)
        UNet-->>Pipeline: noise prediction
        
        Pipeline->>Scheduler: step(modelOutput, sample, counter)
        Scheduler-->>Pipeline: updated latents
        
        opt If rendering intermediate steps
            Pipeline->>VAE: vaeToImage(latents)
            VAE-->>Pipeline: intermediate image
            Pipeline-->>User: Display intermediate image
        end
    end
    
    Note over Pipeline: Final Image Generation
    Pipeline->>VAE: vaeToImage(latents)
    VAE-->>Pipeline: final image
    Pipeline-->>User: Display final image
```

Sources: [web/stable_diffusion.js:344-488](), [web/stable_diffusion.js:591-727]()

## Memory Management

A critical aspect of the Web Runtime is efficient memory management, which is particularly important for browser environments where memory is constrained.

```mermaid
graph TD
    subgraph "Memory Management Techniques"
        BeginScope["tvm.beginScope()"] --> Allocation["Temporary Allocations"]
        Allocation --> EndScope["tvm.endScope()"]
        EndScope --> Recycle["Recycle Memory"]
        
        Detach["tvm.detachFromCurrentScope()"] --> Persist["Persistent Objects"]
        Persist --> ManualDispose["dispose() Method"]
        
        WithScope["tvm.withNewScope(function)"] --> AutoScope["Automatic Scope Management"]
    end
```

The Web Runtime employs several techniques for efficient memory management:

1. **Scoped Memory Management**: Using `beginScope()`/`endScope()` pairs to automatically recycle temporary allocations
2. **Object Detachment**: Using `detachFromCurrentScope()` to preserve objects beyond their allocation scope
3. **Manual Disposal**: Explicit `dispose()` methods on long-lived objects like scheduler instances
4. **Scope Function**: The `withNewScope()` helper that automatically manages the scope for a function execution

Sources: [web/stable_diffusion.js:358-395](), [web/stable_diffusion.js:426-437](), [web/stable_diffusion.js:51-69]()

## WebGPU Integration

The Web Runtime leverages WebGPU for GPU-accelerated model execution:

```mermaid
graph TD
    subgraph "WebGPU Execution Path"
        Init["TVM WebGPU Initialization"] --> Device["WebGPU Device Detection"]
        Device --> Pipelines["WebGPU Pipeline Compilation"]
        Pipelines --> Execution["Model Function Execution"]
        
        Execution --> Sync["Device Synchronization"]
        Sync --> Canvas["Canvas Rendering"]
    end
```

Key aspects of WebGPU integration include:

| Component | Purpose |
|-----------|---------|
| Device Detection | Detects and initializes the WebGPU device |
| Pipeline Compilation | Pre-compiles shader pipelines for efficient execution |
| Function Execution | Executes model functions on GPU |
| Synchronization | Manages GPU/CPU coordination with `device.sync()` |
| Canvas Rendering | Directly renders generated images to HTML canvas |

Sources: [web/stable_diffusion.js:774-800](), [web/stable_diffusion.js:328-330](), [web/stable_diffusion.js:456-457]()

## Pipeline Configuration

The Web Runtime can be configured for different models and schedulers through the user interface:

```mermaid
graph TD
    subgraph "Runtime Configuration"
        Config["stable-diffusion-config.json"] --> Models["Model Selection"]
        Models --> SD15["Stable Diffusion 1.5"]
        Models --> SDXL["Stable Diffusion XL"]
        
        Config --> Schedulers["Scheduler Selection"]
        Schedulers --> DPMSolver["DPM-Solver Multistep"]
        Schedulers --> PNDM["PNDM Scheduler"]
        Schedulers --> Euler["Euler Discrete"]
        
        Config --> Tokenizers["Tokenizer Configuration"]
    end
```

The configuration specifies:
- Available models (SD 1.5, SDXL)
- Scheduler constants and implementations
- WebAssembly module locations
- Parameter cache locations
- Tokenizer sources

Sources: [web/local-config.json:1-17](), [web/stable_diffusion.html:20-50]()

## User Interface Integration

The Web Runtime integrates with the HTML user interface to provide control over the generation process:

```mermaid
graph TD
    subgraph "HTML Interface Integration"
        Interface["stable_diffusion.html"] --> Canvas["canvas Element"]
        Interface --> PromptInput["Prompt Inputs"]
        Interface --> Controls["Generation Controls"]
        
        PromptInput --> Positive["Positive Prompt"]
        PromptInput --> Negative["Negative Prompt"]
        
        Controls --> ModelSelector["Model Selection"]
        Controls --> SchedulerSelector["Scheduler Selection"]
        Controls --> VaeCycle["Intermediate Rendering"]
        
        GlobalEnv["tvmjsGlobalEnv"] --> Instance["StableDiffusionInstance"]
        Interface --> GenerateButton["Generate Button"]
        GenerateButton --> AsyncCall["asyncOnGenerate()"]
    end
```

The user interface provides:
- Text input for prompts and negative prompts
- Model selection dropdown
- Scheduler selection with appropriate options per model
- Progress tracking during generation
- Canvas for displaying the generated image

Sources: [web/stable_diffusion.html:20-96](), [web/stable_diffusion.js:969-988]()

## Performance Considerations

The Web Runtime implements several techniques to optimize performance in the browser environment:

1. **Pipeline Preloading**: Pre-compiles WebGPU pipelines with `asyncLoadWebGPUPipelines()`
2. **Asynchronous Execution**: Uses asynchronous patterns with `await device.sync()` to avoid UI blocking
3. **Selective Rendering**: Only renders intermediate VAE results when explicitly requested
4. **Parameter Caching**: Loads model parameters from optimized cache format
5. **Scope-based Memory Management**: Recycles temporary allocations promptly

These optimizations balance generation quality with browser performance constraints.

Sources: [web/stable_diffusion.js:328-330](), [web/stable_diffusion.js:436-457]()

---

# Page: JavaScript Implementation

# JavaScript Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/_includes/head.html](site/_includes/head.html)
- [tests/debug/rpc_run.py](tests/debug/rpc_run.py)
- [web/stable_diffusion.html](web/stable_diffusion.html)
- [web/stable_diffusion.js](web/stable_diffusion.js)

</details>



This document provides a detailed explanation of the JavaScript implementation that orchestrates the Stable Diffusion pipeline in the web browser. The JavaScript code serves as the central orchestration layer that coordinates the execution of the various machine learning models (CLIP, UNet, VAE) through WebGPU via the TVM runtime.

For information about scheduler implementations, see [Schedulers and Diffusion Process](#3.2). For WebGPU integration details, see [WebGPU Integration](#3.3).

## 1. Class Structure Overview

The JavaScript implementation consists of several key classes that work together to provide a complete Stable Diffusion experience in the browser.

```mermaid
classDiagram
    class "TVMPNDMScheduler" {
        +constructor(schedulerConsts, latentShape, tvm, device, vm)
        +dispose()
        +step(modelOutput, sample, counter)
    }
    
    class "TVMDPMSolverMultistepScheduler" {
        +constructor(schedulerConsts, latentShape, tvm, device, vm)
        +dispose()
        +step(modelOutput, sample, counter)
    }
    
    class "EulerDiscreteScheduler" {
        +constructor(schedulerConsts, latentShape, tvm, device, vm)
        +dispose()
        +step(modelOutput, sample, counter)
        +scaleModelInput(sample, counter)
    }
    
    class "StableDiffusionPipeline" {
        +constructor(tvm, tokenizer, schedulerConsts, cacheMetadata)
        +dispose()
        +tokenize(prompt)
        +asyncLoadWebGPUPipelines()
        +generate(prompt, negPrompt, progressCallback, schedulerId, vaeCycle, beginRenderVae)
        +clearCanvas()
    }
    
    class "DiffusionXLPipeline" {
        +constructor(tvm, tokenizer1, tokenizer2, schedulerConsts, cacheMetadata)
        +dispose()
        +tokenize(prompt, tokenizer)
        +asyncLoadWebGPUPipelines()
        +generate(prompt, negPrompt, progressCallback, schedulerId, vaeCycle, beginRenderVae)
        +clearCanvas()
    }
    
    class "StableDiffusionInstance" {
        +constructor()
        -asyncInitTVM(wasmUrl, cacheUrl)
        -asyncInitPipeline(schedulerConstUrl, tokenizerName, tokenizerName2)
        -asyncInitConfig()
        -getProgressCallback()
        +asyncInit()
        +asyncInitOnRPCServerLoad(tvmInstance)
        +generate()
        +reset()
    }
    
    StableDiffusionInstance --> StableDiffusionPipeline : uses
    StableDiffusionInstance --> DiffusionXLPipeline : uses
    StableDiffusionPipeline --> TVMPNDMScheduler : uses
    StableDiffusionPipeline --> TVMDPMSolverMultistepScheduler : uses
    DiffusionXLPipeline --> EulerDiscreteScheduler : uses
```

Sources: [web/stable_diffusion.js:4-987]()

## 2. Scheduler Implementations

The JavaScript implementation includes three different scheduler algorithms that control the diffusion process:

### 2.1 PNDM Scheduler

The PNDM (Pseudo-Numerical Diffusion Methods) scheduler implements a multi-step process for guiding the diffusion process:

```mermaid
flowchart LR
    A["Input Sample"] --> B["modelOutput"]
    B --> C["Collect History (ets)"]
    C --> D["Apply Coefficients"]
    D --> E["Output New Sample"]
    
    subgraph "Step Function"
        B
        C
        D
    end
```

The PNDM scheduler maintains a history of the last four model outputs and uses this history along with precomputed coefficients to calculate the next latent state.

Sources: [web/stable_diffusion.js:4-102]()

### 2.2 DPM-Solver Multistep Scheduler

The DPM-Solver Multistep scheduler uses a different approach with conversion of model output and stepped updates:

```mermaid
flowchart LR
    A["Input Sample"] --> B["Convert Model Output"]
    B --> C["Apply Step Function"]
    C --> D["Store Model Output"]
    D --> E["Output New Sample"]
    
    subgraph "Step Function"
        B
        C
        D
    end
```

This scheduler is more efficient, requiring fewer steps to achieve similar quality results compared to PNDM.

Sources: [web/stable_diffusion.js:107-181]()

### 2.3 Euler Discrete Scheduler

The Euler Discrete scheduler implements a simpler approach based on Euler method for solving differential equations:

```mermaid
flowchart LR
    A["Input Sample"] --> B["Scale Model Input"]
    B --> C["Apply Step Function"]
    C --> D["Output New Sample"]
    
    subgraph "Step Function"
        B
        C
    end
```

This scheduler is specifically used for the Stable Diffusion XL model.

Sources: [web/stable_diffusion.js:183-248]()

## 3. Pipeline Implementation

The system implements two main pipeline classes to handle different versions of Stable Diffusion models:

### 3.1 StableDiffusionPipeline

This class handles the standard Stable Diffusion 1.5 pipeline. Its core responsibilities include:

1. Managing TVM functions for CLIP, UNet, and VAE models
2. Tokenizing prompts
3. Orchestrating the generation process
4. Memory management through TVM scope mechanisms

Key methods:

- `tokenize(prompt)`: Converts text prompts to token IDs
- `generate(...)`: Main generation function that orchestrates the entire diffusion process

Sources: [web/stable_diffusion.js:250-493]()

### 3.2 DiffusionXLPipeline

This class extends the functionality to support Stable Diffusion XL models, with notable differences:

1. Uses two separate CLIP text encoders
2. Handles additional embedding types (pooled embeddings)
3. Uses different input scaling and parameters

Sources: [web/stable_diffusion.js:495-732]()

## 4. Generation Process

The generation process is the core workflow of the Stable Diffusion implementation:

```mermaid
sequenceDiagram
    participant User
    participant StableDiffusionInstance as "StableDiffusionInstance"
    participant Pipeline as "SD Pipeline"
    participant Tokenizer as "Tokenizer"
    participant CLIP as "CLIP Function"
    participant UNet as "UNet Function"
    participant Scheduler as "Scheduler"
    participant VAE as "VAE Function"
    
    User->>StableDiffusionInstance: generate()
    StableDiffusionInstance->>Pipeline: generate(prompt, negPrompt, ...)
    
    Note over Pipeline: Stage 0: Text Encoding
    Pipeline->>Tokenizer: tokenize(prompt)
    Tokenizer->>Pipeline: token IDs
    Pipeline->>CLIP: clipToTextEmbeddings(tokens, params)
    CLIP->>Pipeline: text embeddings
    
    Note over Pipeline: Stage 1: Diffusion Process
    Pipeline->>Pipeline: Create initial random latents
    
    loop For each diffusion step
        Pipeline->>UNet: unetLatentsToNoisePred(latents, timestep, embeddings, params)
        UNet->>Pipeline: noise prediction
        Pipeline->>Scheduler: step(noisePred, latents, counter)
        Scheduler->>Pipeline: new latents
        
        opt If intermediate rendering enabled
            Pipeline->>VAE: vaeToImage(latents, params)
            VAE->>Pipeline: intermediate image
            Pipeline->>User: Display intermediate image
        end
    end
    
    Note over Pipeline: Stage 2: Final Image Generation
    Pipeline->>VAE: vaeToImage(latents, params)
    VAE->>Pipeline: final image
    Pipeline->>User: Display final image
```

### 4.1 Memory Management

A key aspect of the JavaScript implementation is careful memory management using TVM's scope mechanisms:

- `tvm.beginScope()` / `tvm.endScope()`: Define a memory scope where temporary tensors are automatically released
- `tvm.withNewScope(() => {...})`: Execute a function within a new memory scope
- `tvm.detachFromCurrentScope()`: Detach tensors from the current scope to keep them alive beyond scope boundaries
- `tvm.attachToCurrentScope()`: Re-attach previously detached tensors to the current scope

These mechanisms are crucial for managing GPU memory efficiently in the browser environment.

Sources: [web/stable_diffusion.js:355-396](), [web/stable_diffusion.js:426-434]()

## 5. StableDiffusionInstance

The `StableDiffusionInstance` class serves as the primary interface between the user interface and the Stable Diffusion pipeline:

```mermaid
flowchart TD
    A["User Interface"] -->|"asyncOnGenerate()"| B["StableDiffusionInstance"]
    B -->|"#asyncInitConfig()"| C["Load Configuration"]
    B -->|"#asyncInitTVM(wasmUrl, cacheUrl)"| D["Initialize TVM"]
    B -->|"#asyncInitPipeline(schedulerConstUrl, tokenizerName)"| E["Create Pipeline"]
    B -->|"generate()"| F["Pipeline.generate()"]
    
    subgraph "Initialization Steps"
        C
        D
        E
    end
    
    F -->|"Display Progress"| G["Progress Callback"]
    F -->|"Display Result"| H["Canvas Update"]
```

### 5.1 Initialization Process

The initialization process involves several asynchronous steps:

1. **Config Initialization**: Loads model and scheduler configuration from JSON
2. **TVM Initialization**: 
   - Initializes the WebGPU device
   - Loads the WASM module
   - Loads the model parameter cache
3. **Pipeline Initialization**:
   - Initializes the tokenizer(s)
   - Creates the appropriate pipeline based on the selected model
   - Preloads WebGPU pipelines

Sources: [web/stable_diffusion.js:752-812](), [web/stable_diffusion.js:820-844](), [web/stable_diffusion.js:850-865]()

### 5.2 Progress Tracking

The instance provides progress tracking through a callback mechanism:

```javascript
function progressCallback(stage, counter, numSteps, totalNumSteps) {
  // Update progress UI based on current stage and progress
}
```

This callback is used to provide visual feedback during the generation process.

Sources: [web/stable_diffusion.js:871-887]()

## 6. HTML Integration

The JavaScript implementation integrates with an HTML interface through several entry points:

```mermaid
flowchart LR
    A["stable_diffusion.html"] -->|"Script Import"| B["stable_diffusion.js"]
    A -->|"Elements"| C["UI Elements"]
    
    subgraph "UI Elements"
        D["inputPrompt"]
        E["negativePrompt"]
        F["schedulerId"]
        G["vaeCycle"]
        H["progress-tracker"]
        I["canvas"]
    end
    
    subgraph "Entry Points"
        J["asyncOnGenerate()"]
        K["handle_model_change()"]
    end
    
    C --> J
    B --> J
    B --> K
```

### 6.1 Entry Points

- `tvmjsGlobalEnv.asyncOnGenerate()`: Called when the user clicks the "Generate" button
- `handle_model_change()`: Handles changes to the selected model

Sources: [web/stable_diffusion.js:969-971](), [web/stable_diffusion.js:978-987](), [web/stable_diffusion.html:65]()

### 6.2 Canvas Integration

The pipeline binds to a canvas element for displaying generated images:

```javascript
this.tvm.bindCanvas(document.getElementById("canvas"));
```

The image is displayed using the `tvm.showImage()` method after processing through the VAE.

Sources: [web/stable_diffusion.js:260](), [web/stable_diffusion.js:480-482](), [web/stable_diffusion.html:95]()

## 7. Tables of Key Functions and Methods

### 7.1 Pipeline Methods

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `tokenize()` | Convert text to token IDs | Handles token padding/truncation |
| `asyncLoadWebGPUPipelines()` | Preload WebGPU pipelines | Improves initial generation speed |
| `generate()` | Main generation function | Orchestrates the entire pipeline |
| `clearCanvas()` | Clear the output canvas | Simple utility function |

### 7.2 Memory Management Functions

| Function | Purpose |
|----------|---------|
| `tvm.beginScope()` | Begin a new memory scope |
| `tvm.endScope()` | End a memory scope, releasing resources |
| `tvm.withNewScope()` | Execute a function with a new scope |
| `tvm.detachFromCurrentScope()` | Keep a tensor alive beyond scope boundaries |
| `tvm.attachToCurrentScope()` | Re-attach a tensor to the current scope |

### 7.3 Scheduler Methods

| Method | Purpose |
|--------|---------|
| `constructor()` | Initialize scheduler with constants |
| `step()` | Advance the diffusion process by one step |
| `dispose()` | Clean up resources |
| `scaleModelInput()` | Scale inputs for the model (Euler scheduler only) |

Sources: [web/stable_diffusion.js:4-248](), [web/stable_diffusion.js:250-732]()

---

# Page: Schedulers and Diffusion Process

# Schedulers and Diffusion Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/rpc_debug_deploy.sh](scripts/rpc_debug_deploy.sh)
- [web/stable_diffusion.js](web/stable_diffusion.js)
- [web_stable_diffusion/runtime/__init__.py](web_stable_diffusion/runtime/__init__.py)
- [web_stable_diffusion/runtime/scheduler_runtime.py](web_stable_diffusion/runtime/scheduler_runtime.py)
- [web_stable_diffusion/trace/scheduler_trace.py](web_stable_diffusion/trace/scheduler_trace.py)

</details>



## Purpose and Scope

This document explains the scheduler implementations in Web Stable Diffusion and their role in controlling the diffusion process. It covers the three supported scheduler types, their implementation details, and how they interact with the overall diffusion pipeline. For details on the build pipeline that generates these schedulers, see [Build Pipeline](#2).

## Introduction to Diffusion Schedulers

Diffusion schedulers are mathematical algorithms that control the step-by-step denoising process in Stable Diffusion models. They determine:

1. How many steps to use in the diffusion process
2. How to transform the latent representation at each step
3. How to process the UNet model's output to produce the next latent representation

The scheduler implementation impacts both image quality and generation speed, with different schedulers offering different trade-offs.

Sources: [web/stable_diffusion.js:4-248]()

## Supported Schedulers

Web Stable Diffusion implements three scheduler types:

| Scheduler | Class Name | Description | Typical Steps | Advantages |
|-----------|------------|-------------|--------------|------------|
| DPM-Solver Multistep | `TVMDPMSolverMultistepScheduler` | Higher-order solver based on diffusion ODEs | 20 | Good quality-speed balance |
| PNDM | `TVMPNDMScheduler` | Pseudo numerical method with history tracking | 50 | Higher quality results |
| Euler Discrete | `EulerDiscreteScheduler` | Simple first-order ODE solver | Variable | Efficient for specific cases |

### Scheduler Workflow in Diffusion Process

```mermaid
flowchart TD
    subgraph "Diffusion Process"
        InitLatents["Generate initial latents\n(random noise)"]
        UNet["UNet Model\npredicts noise"]
        Scheduler["Scheduler Step\n(updates latents)"]
        VAE["VAE Decoder\n(generates image)"]
        
        InitLatents --> |"latents"|UNet
        UNet -->|"model_output\n(noise prediction)"| Scheduler
        Scheduler -->|"updated latents"| UNet
        Scheduler -->|"final latents"| VAE
    end
    
    subgraph "Scheduler Internals"
        SchConst["Scheduler Constants\n(pre-computed values)"]
        SchFunc["TVM Compiled Functions\n(mathematical operations)"]
        SchState["Scheduler State\n(history tracking)"]
        
        SchConst --> Scheduler
        SchFunc --> Scheduler
        SchState --> Scheduler
    end
```

Sources: [web/stable_diffusion.js:344-488](), [web_stable_diffusion/trace/scheduler_trace.py:1-34]()

## Scheduler Implementation Architecture

Each scheduler in Web Stable Diffusion follows a common architecture pattern:

```mermaid
classDiagram
    class BaseScheduler {
        timestep[]
        step(modelOutput, sample, counter)
        dispose()
    }
    
    class TVMPNDMScheduler {
        sampleCoeff[]
        alphaDiff[]
        modelOutputDenomCoeff[]
        ets[]
        schedulerFunc[]
        step(modelOutput, sample, counter)
    }
    
    class TVMDPMSolverMultistepScheduler {
        alpha[]
        sigma[]
        c0[], c1[], c2[]
        lastModelOutput
        step(modelOutput, sample, counter)
    }
    
    class EulerDiscreteScheduler {
        sigma[]
        ScaleModelInputFunc
        stepFunc
        step(modelOutput, sample, counter)
        scaleModelInput(sample, counter)
    }
    
    BaseScheduler <|-- TVMPNDMScheduler
    BaseScheduler <|-- TVMDPMSolverMultistepScheduler
    BaseScheduler <|-- EulerDiscreteScheduler
```

Sources: [web/stable_diffusion.js:4-248]()

### Key Components

1. **Pre-computed Constants**: Constants like alphas, sigmas, and coefficients are pre-computed during build time and loaded as JSON.
2. **TVM Functions**: Each scheduler uses TVM-compiled functions for mathematical operations.
3. **Memory Management**: All schedulers implement a `dispose()` method to clean up TVM tensors.

Sources: [web/stable_diffusion.js:5-69](), [web/stable_diffusion.js:108-163](), [web/stable_diffusion.js:184-227]()

## Deep Dive: Scheduler Types

### PNDM Scheduler

The PNDM (Pseudo Numerical Methods for Diffusion Models) scheduler uses a multi-step approach that maintains a history of previous model outputs to improve prediction quality.

Key features:
- Maintains a history of 4 previous model outputs (`ets` array)
- Uses 5 different step functions depending on the current iteration
- Longer default process (50 steps) for higher quality

```mermaid
flowchart TD
    Input["Inputs:\nsample, modelOutput, counter"]
    History["Update history\nthis.ets.shift()\nthis.ets.push(modelOutput)"]
    FuncSelect["Select function based on counter\nfindex = min(counter, 4)"]
    Compute["Apply selected function\nschedulerFunc[findex]()"]
    Output["Return new latents"]
    
    Input --> History
    History --> FuncSelect
    FuncSelect --> Compute
    Compute --> Output
```

Sources: [web/stable_diffusion.js:4-102](), [web_stable_diffusion/trace/scheduler_trace.py:24-203]()

### DPM-Solver Multistep Scheduler

DPM-Solver uses a multistep ODE solver approach that can achieve good results with fewer steps (typically 20 vs. PNDM's 50).

Key features:
- Two-stage process: converting model output, then applying step function
- Maintains only the last model output as history
- Uses pre-computed coefficients (c0, c1, c2) for each step

```mermaid
flowchart TD
    Input["Inputs:\nsample, modelOutput, counter"]
    Convert["Convert model output\nconvertModelOutputFunc()"]
    Step["Apply step function\nstepFunc()"]
    SaveHistory["Save current output as history\nlastModelOutput = modelOutput"]
    Output["Return new latents"]
    
    Input --> Convert
    Convert --> Step
    Step --> SaveHistory
    SaveHistory --> Output
```

Sources: [web/stable_diffusion.js:107-181](), [web_stable_diffusion/trace/scheduler_trace.py:206-324]()

### Euler Discrete Scheduler

The Euler Discrete scheduler uses a simpler approach based on first-order ODE solving.

Key features:
- Additional `scaleModelInput` method
- Simple step function using only current sigma values
- No history tracking

Sources: [web/stable_diffusion.js:183-248]()

## Integration with Diffusion Pipeline

The scheduler is a core component in the diffusion process. Here's how it integrates with the overall pipeline:

```mermaid
sequenceDiagram
    participant Pipeline as StableDiffusionPipeline
    participant UNet
    participant Scheduler
    participant VAE
    
    Note over Pipeline: Generate initial random latents
    
    loop For each diffusion step
        Pipeline->>UNet: unetLatentsToNoisePred(latents, timestep, embeddings)
        UNet->>Pipeline: noisePred
        Pipeline->>Scheduler: step(noisePred, latents, counter)
        Scheduler->>Pipeline: newLatents
        
        opt If vaeCycle condition is met
            Pipeline->>VAE: vaeToImage(latents)
            VAE->>Pipeline: intermediate image
        end
    end
    
    Pipeline->>VAE: vaeToImage(latents)
    VAE->>Pipeline: final image
```

The diffusion process begins by creating random latent noise, then iteratively:
1. The UNet model predicts noise based on current latents
2. The scheduler uses this prediction to update the latents
3. This continues for a preset number of steps
4. Finally, the VAE decodes the latents into an image

Sources: [web/stable_diffusion.js:344-488]()

## Technical Implementation Details

### Scheduler Constants

The scheduler constants are pre-computed during the build process and saved as JSON files:
- `scheduler_pndm_consts.json`
- `scheduler_dpm_solver_multistep_consts.json`

These constants include:
- timesteps
- alphas, sigmas, betas
- Various coefficients specific to each scheduler

Sources: [web_stable_diffusion/trace/scheduler_trace.py:133-203](), [web_stable_diffusion/trace/scheduler_trace.py:256-324]()

### Memory Management

All schedulers implement careful memory management through:
1. Explicit tensor creation and disposal
2. `detachFromCurrentScope` to manage tensor lifetimes
3. A `dispose()` method to clean up resources

Sources: [web/stable_diffusion.js:51-69](), [web/stable_diffusion.js:150-163](), [web/stable_diffusion.js:218-227]()

### Scheduler Selection

The diffusion pipeline selects schedulers based on an ID parameter:

```javascript
if (schedulerId == 0) {
  scheduler = new TVMDPMSolverMultistepScheduler(
    this.schedulerConsts[0], latentShape, this.tvm, this.device, this.vm);
  unetNumSteps = this.schedulerConsts[0]["num_steps"];
} else {
  scheduler = new TVMPNDMScheduler(
    this.schedulerConsts[1], latentShape, this.tvm, this.device, this.vm);
  unetNumSteps = this.schedulerConsts[1]["num_steps"];
}
```

For SDXL, Euler Discrete scheduler (ID 2) is used:

```javascript
if (schedulerId == 2) {
  scheduler = new EulerDiscreteScheduler(
    this.schedulerConsts[2], latentShape, this.tvm, this.device, this.vm);
  unetNumSteps = this.schedulerConsts[2]["num_steps"];
}
```

Sources: [web/stable_diffusion.js:363-371](), [web/stable_diffusion.js:604-611]()

## Build Process for Schedulers

The build system:
1. Defines the scheduler classes in Python
2. Generates TVM IRModules for the mathematical operations
3. Pre-computes constants and saves them as JSON
4. Includes these in the web deployment

Sources: [web_stable_diffusion/trace/scheduler_trace.py:332-338](), [scripts/rpc_debug_deploy.sh:17-18]()

## Performance Considerations

The choice of scheduler significantly impacts both generation quality and performance:

| Scheduler | Steps | Quality | Speed | Memory Usage |
|-----------|-------|---------|-------|-------------|
| DPM-Solver Multistep | 20 | Good | Fast | Medium |
| PNDM | 50 | Better | Slower | Higher (history) |
| Euler Discrete | Variable | Variable | Fastest | Low |

For web deployment, the DPM-Solver Multistep scheduler (ID 0) is the default for standard Stable Diffusion, offering a good balance of quality and performance.

Sources: [web/stable_diffusion.js:344-351]()

---

# Page: WebGPU Integration

# WebGPU Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/index.md](site/index.md)
- [tests/debug/compare_lib.py](tests/debug/compare_lib.py)
- [web_stable_diffusion/rpc_testing.py](web_stable_diffusion/rpc_testing.py)

</details>



This page details how WebGPU is integrated into the Web Stable Diffusion system to enable GPU acceleration directly in the browser. WebGPU serves as the core technology that allows the Stable Diffusion pipeline to run efficiently without server support. For information about the overall web runtime components, see [Web Runtime](#3) and for JavaScript implementation details, see [JavaScript Implementation](#3.1).

## WebGPU Overview

WebGPU is a modern web API that provides low-level access to GPU computation capabilities from JavaScript. It serves as a critical component in Web Stable Diffusion, enabling the execution of computationally intensive machine learning models directly in the browser.

```mermaid
flowchart LR
    subgraph "WebGPU Position in System"
        JS["JavaScript Application"]
        WASM["WebAssembly Module"]
        WebGPU["WebGPU API"]
        GPU["Client GPU Hardware"]
        
        JS -->|"Invokes\nML functions"| WASM
        WASM -->|"Executes\nGPU shaders"| WebGPU
        WebGPU -->|"Translates to\nnative commands"| GPU
    end
```

Sources: [README.md:12-13](), [site/index.md:15-16]()

## Architecture and Integration

WebGPU is integrated into the system as the primary compute backend for executing machine learning models. It connects the WebAssembly module compiled from TVM with the actual GPU hardware, translating WebGPU Shading Language (WGSL) shaders into native GPU commands.

```mermaid
flowchart TD
    subgraph "WebGPU Integration Architecture"
        direction LR
        subgraph "ML Models"
            CLIP["CLIP Text Encoder"]
            UNet["UNet Denoiser"]
            VAE["VAE Decoder"]
        end
        
        subgraph "TVM Compilation Pipeline"
            PyTorchModels["PyTorch Models"]
            TVMIRModules["TVM IRModules"]
            ShaderGen["WGSL Shader Generation"]
        end
        
        subgraph "Web Runtime Components"
            WebAssembly["WebAssembly Module"]
            WebGPURuntime["WebGPU Runtime"]
            JSApp["stable_diffusion.js"]
        end
        
        PyTorchModels -->|"Imported via\nTorchDynamo"| TVMIRModules
        TVMIRModules -->|"Optimized with\nTensorIR/MetaSchedule"| ShaderGen
        ShaderGen -->|"Compiled to\nWASM+WGSL"| WebAssembly
        
        WebAssembly -->|"Execute\nfunctions"| WebGPURuntime
        WebGPURuntime -->|"Run on\nGPU"| CLIP
        WebGPURuntime -->|"Run on\nGPU"| UNet
        WebGPURuntime -->|"Run on\nGPU"| VAE
        
        JSApp -->|"Invoke"| WebAssembly
    end
```

Sources: [README.md:97-105]()

## Implementation Flow

The execution flow involving WebGPU shows how browser JavaScript code interacts with WebGPU through the WebAssembly module to perform the computations needed for Stable Diffusion:

```mermaid
sequenceDiagram
    participant Browser as "Browser UI"
    participant JSApp as "stable_diffusion.js"
    participant WASM as "WebAssembly Module"
    participant WebGPU as "WebGPU API"
    participant GPU as "Client GPU"
    
    Browser->>JSApp: User clicks "Generate"
    JSApp->>WASM: Tokenize text prompt
    JSApp->>WASM: Run CLIP model
    WASM->>WebGPU: Execute CLIP shaders
    WebGPU->>GPU: Run CLIP computation
    GPU->>WebGPU: Return text embeddings
    WebGPU->>WASM: Return embeddings
    WASM->>JSApp: Return embeddings
    
    JSApp->>JSApp: Initialize latent
    
    loop For each diffusion step
        JSApp->>WASM: Run UNet model
        WASM->>WebGPU: Execute UNet shaders
        WebGPU->>GPU: Run UNet computation
        GPU->>WebGPU: Return noise prediction
        WebGPU->>WASM: Return results
        WASM->>JSApp: Return noise prediction
        
        JSApp->>JSApp: Update latents via scheduler
        
        opt If rendering intermediate steps
            JSApp->>WASM: Run VAE model
            WASM->>WebGPU: Execute VAE shaders
            WebGPU->>GPU: Run VAE computation
            GPU->>WebGPU: Return intermediate image
            WebGPU->>WASM: Return results
            WASM->>JSApp: Return image
            JSApp->>Browser: Display intermediate image
        end
    end
    
    JSApp->>WASM: Run VAE model
    WASM->>WebGPU: Execute VAE shaders
    WebGPU->>GPU: Run VAE computation
    GPU->>WebGPU: Return final image
    WebGPU->>WASM: Return results
    WASM->>JSApp: Return image
    JSApp->>Browser: Display final image
```

Sources: [README.md:97-105](), [site/index.md:32-36]()

## WebGPU Debugging Support

The codebase includes utilities for debugging and testing WebGPU execution, primarily through the `WebGPUDebugSession` class which facilitates remote procedure calls (RPC) for testing WebGPU implementations:

```mermaid
classDiagram
    class RPCBaseDebugSession {
        +remote
        +vm
        +device
        +get_wrapper(func_name, nparam_cached, time_eval)
    }
    
    class WebGPUDebugSession {
        +__init__(wasm_path)
    }
    
    RPCBaseDebugSession <|-- WebGPUDebugSession
```

This debug infrastructure allows for RPC-based testing of WebGPU modules, enabling verification of shader execution and performance comparison.

Sources: [web_stable_diffusion/rpc_testing.py:142-155](), [tests/debug/compare_lib.py:45-70]()

## Performance Considerations

### WebGPU vs Native GPU Performance

WebGPU performance is influenced by several factors compared to native GPU execution:

| Factor | WebGPU | Native GPU | Notes |
|--------|--------|------------|-------|
| Precision | FP32 only | FP32 and FP16 | WebGPU spec includes FP16 but not yet implemented |
| Memory Usage | ~7GB | Lower | Higher due to FP32-only support |
| Array Bounds Checking | Yes (by default) | No | Can be disabled with Chrome flags |
| Performance Gap | 3x slower (with bounds checking) | Baseline | Gap disappears when bounds checking disabled |

### Optimization Strategies

The integration implements several strategies to optimize WebGPU performance:

1. **Shader Optimization**: TVM's TensorIR and MetaSchedule are used to generate optimized WebGPU shaders
2. **Memory Planning**: Static memory planning to reuse memory across model layers
3. **Bounds Check Disabling**: Using Chrome's `--enable-dawn-features=disable_robustness` flag to eliminate bounds checking overhead

Sources: [README.md:114-127](), [site/index.md:42-44]()

## Current Limitations and Future Opportunities

### Limitations

- WebGPU is only available in development browsers like Chrome Canary
- Only FP32 precision is supported, increasing memory requirements
- Requires a GPU with at least 8GB of RAM
- Currently tested primarily on Apple Silicon Macs

### Future Opportunities

- FP16 support when implemented in WebGPU will reduce memory requirements
- Advanced optimizations like FlashAttention could be implemented
- Quantization techniques could further improve performance
- WebGPU implementation maturity will improve compatibility across devices

Sources: [README.md:122-127](), [site/index.md:42-44]()

## Setup and Configuration

To leverage WebGPU for Stable Diffusion, users need to:

1. Install Chrome Canary browser
2. Launch Chrome Canary with specific flags to optimize performance:
   ```
   /Applications/Google\ Chrome\ Canary.app/Contents/MacOS/Google\ Chrome\ Canary --enable-dawn-features=disable_robustness
   ```
3. Navigate to the Web Stable Diffusion application

This configuration ensures optimal performance by disabling the array bounds checking that would otherwise significantly slow down execution.

Sources: [site/index.md:27-32](), [README.md:57-91]()

## WebGPU Integration in Build Process

The WebGPU integration begins at build-time when the TVM compilation pipeline generates WebGPU-compatible code:

```mermaid
flowchart TD
    subgraph "WebGPU Build Process"
        PreReqs["Install Prerequisites\n(emscripten, Rust, wasm-pack)"]
        PrepDeps["Run prep_deps.sh"]
        Build["python3 build.py --target webgpu"]
        DeploySite["Run local_deploy_site.sh"]
        BrowserExec["Launch Chrome Canary with\ndisable_robustness flag"]
        
        PreReqs --> PrepDeps
        PrepDeps --> Build
        Build --> DeploySite
        DeploySite --> BrowserExec
    end
```

The build process specifically targets WebGPU by generating appropriate WGSL shaders that will be executed through the WebGPU API at runtime.

Sources: [README.md:57-91]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build_site.sh](scripts/build_site.sh)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [scripts/local_deploy_site.sh](scripts/local_deploy_site.sh)

</details>



This document provides a comprehensive overview of the deployment options and processes for the Web Stable Diffusion project. It covers both local deployment (for development and testing) and GitHub Pages deployment (for public access). For information about the build pipeline that creates the deployable artifacts, see [Build Pipeline](#2).

## Deployment Overview

Web Stable Diffusion offers two main deployment methods, both using a common build process but with different final destinations. The deployment process takes the compiled WebAssembly modules, JavaScript files, and other assets produced by the build pipeline and prepares them for serving through a web server.

```mermaid
flowchart TD
    subgraph "Build Process"
        A["build_site.sh"] -->|"Copy assets"| B["Site Directory"]
        B -->|"Jekyll build"| C["Static Site Files"]
    end
    
    subgraph "Deployment Options"
        C --> D["Local Deployment"]
        C --> E["GitHub Pages Deployment"]
        
        D -->|"local_deploy_site.sh"| F["Jekyll Server\n(localhost:8889)"]
        E -->|"gh_deploy_site.sh"| G["GitHub Pages\n(websd.mlc.ai)"]
    end
    
    H["Model Parameters"] -->|"Symlink"| F
    H -->|"Copy"| G
```

Sources: [scripts/build_site.sh](), [scripts/local_deploy_site.sh](), [scripts/gh_deploy_site.sh]()

## Build Site Process

The site building process is the common foundation for both deployment methods, handled by the `build_site.sh` script. This script performs the following operations:

1. Takes a configuration file path as input (different for local vs. GitHub Pages)
2. Clears existing site distribution files
3. Creates necessary directories
4. Copies configuration, web assets, model files, and runtime dependencies
5. Builds the site using Jekyll

```mermaid
flowchart TD
    subgraph "Source Files"
        A["Configuration\n(local or gh-page config)"] 
        B["Web Files\n(HTML, JS)"]
        C["Model Files\n(WASM, scheduler constants)"]
        D["Runtime Files\n(TVM JS, tokenizers)"]
    end
    
    subgraph "build_site.sh"
        E["Copy Files"]
    end
    
    subgraph "Site Structure"
        F["_includes/\n(HTML templates)"]
        G["dist/\n(JS, WASM, assets)"]
        H["Configuration JSON"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    I["Jekyll Build"] --> J["_site/\n(Final Static Site)"]
    
    F --> I
    G --> I
    H --> I
```

Sources: [scripts/build_site.sh:1-28]()

### Key Files for Deployment

The following files are essential components deployed by the build process:

| File | Description | Destination |
|------|-------------|------------|
| stable_diffusion.html | Main HTML template | site/_includes |
| stable_diffusion.js | Core JavaScript implementation | site/dist |
| scheduler_*.json | Scheduler constants | site/dist |
| stable_diffusion_webgpu.wasm | WebGPU WebAssembly module | site/dist |
| stable_diffusion_xl.wasm | SDXL WebAssembly module | site/dist |
| tvmjs_*.js | TVM JavaScript runtime | site/dist |
| tokenizers-wasm | WebAssembly tokenizer | site/dist |
| configuration JSON | Site-specific config | site/ |

Sources: [scripts/build_site.sh:11-26]()

## Local Deployment

Local deployment is primarily used during development and testing. It builds the site with local-specific configurations and serves it using Jekyll's built-in web server.

### Local Deployment Process

```mermaid
flowchart TD
    A["local_deploy_site.sh"] -->|"Invoke"| B["build_site.sh with\nlocal-config.json"]
    B --> C["Build Site Files"]
    A -->|"Create Symlinks"| D["Link Parameters\n(to web-sd-shards-v1-5)"]
    A -->|"Create Symlinks"| E["Link Parameters\n(to web-sd-shards-xl)"]
    A -->|"Start Server"| F["Jekyll Server\n(localhost:8889)"]
    
    C --> F
    D --> F
    E --> F
```

Sources: [scripts/local_deploy_site.sh:1-11]()

The `local_deploy_site.sh` script performs these key steps:

1. Calls `build_site.sh` with the local configuration file (`web/local-config.json`)
2. Creates symbolic links from the parameter directories to the site directory:
   - `dist/params` → `site/_site/web-sd-shards-v1-5`
   - `dist/params_xl` → `site/_site/web-sd-shards-xl`
3. Starts a Jekyll server on localhost port 8889

To deploy locally, run:

```bash
./scripts/local_deploy_site.sh
```

The local deployment uses symbolic links to the parameter files instead of copying them, which saves disk space and build time during development.

Sources: [scripts/local_deploy_site.sh:1-11]()

## GitHub Pages Deployment

GitHub Pages deployment publishes the application to the public web. It builds the site with GitHub Pages-specific configurations and pushes the built files to the `gh-pages` branch.

### GitHub Pages Deployment Process

```mermaid
flowchart TD
    A["gh_deploy_site.sh"] -->|"Invoke"| B["build_site.sh with\ngh-page-config.json"]
    B --> C["Build Site Files"]
    
    A -->|"Git Operations"| D["Checkout gh-pages Branch"]
    A -->|"Copy Files"| E["Copy site/_site/* to docs/"]
    A -->|"Create Files"| F["Create .nojekyll and CNAME"]
    A -->|"Git Operations"| G["Commit and Push"]
    A -->|"Git Operations"| H["Return to main Branch"]
    
    C --> E
    D --> E
    E --> F
    F --> G
```

Sources: [scripts/gh_deploy_site.sh:1-19]()

The `gh_deploy_site.sh` script performs these key steps:

1. Calls `build_site.sh` with the GitHub Pages configuration file (`web/gh-page-config.json`)
2. Checks out the `gh-pages` branch
3. Cleans the `docs` directory
4. Copies the built site to the `docs` directory
5. Creates necessary GitHub Pages files:
   - `.nojekyll` to disable GitHub's Jekyll processing
   - `CNAME` with the domain name `websd.mlc.ai`
6. Commits and pushes the changes to GitHub
7. Returns to the main branch

To deploy to GitHub Pages, run:

```bash
./scripts/gh_deploy_site.sh
```

This will build and publish the site to the URL specified in the CNAME file (websd.mlc.ai).

Sources: [scripts/gh_deploy_site.sh:1-19]()

## Deployment Configuration Comparison

The following table highlights key differences between the two deployment options:

| Feature | Local Deployment | GitHub Pages Deployment |
|---------|------------------|------------------------|
| Configuration file | web/local-config.json | web/gh-page-config.json |
| Parameter handling | Symbolic links | Copied to docs directory |
| Access URL | http://localhost:8889 | https://websd.mlc.ai |
| Execution | Jekyll server (dynamic) | Static GitHub Pages hosting |
| Primary purpose | Development and testing | Public access |
| Script | local_deploy_site.sh | gh_deploy_site.sh |

Sources: [scripts/local_deploy_site.sh:1-11](), [scripts/gh_deploy_site.sh:1-19](), [scripts/build_site.sh:1-28]()

## Deployment Summary

The deployment system in Web Stable Diffusion is designed to be flexible, supporting both local development and public web hosting through GitHub Pages. Both deployment methods share a common build process, with specific optimizations for each target environment. The local deployment optimizes for development efficiency with symbolic links, while the GitHub Pages deployment ensures proper static site hosting for public access.

---

# Page: Local Deployment

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build_site.sh](scripts/build_site.sh)
- [scripts/local_deploy_site.sh](scripts/local_deploy_site.sh)
- [scripts/prep_deps.sh](scripts/prep_deps.sh)
- [setup.py](setup.py)

</details>



This document explains how to deploy the Web Stable Diffusion project locally for development and testing purposes. Local deployment allows you to run the entire system on your own machine, test changes, and experiment with different configurations without affecting production deployments. For information about deploying to GitHub Pages, see [GitHub Pages Deployment](#4.2).

## Overview of Local Deployment Process

The local deployment process for Web Stable Diffusion involves several key steps:

1. Setting up the required dependencies
2. Building the necessary files and assets
3. Deploying the site locally with parameter links
4. Running a local web server to serve the application

```mermaid
flowchart TD
    A["Setup Dependencies
    (prep_deps.sh)"] --> B["Build Site
    (build_site.sh)"]
    B --> C["Local Deployment
    (local_deploy_site.sh)"]
    C --> D["Jekyll Server
    (localhost:8889)"]
    
    subgraph "Key Processes"
        A
        B
        C
        D
    end
```

Sources: [scripts/prep_deps.sh:1-30](), [scripts/build_site.sh:1-28](), [scripts/local_deploy_site.sh:1-11]()

## Prerequisites

Before deploying locally, ensure you have the following dependencies installed:

| Dependency | Purpose | Verification Command |
|------------|---------|---------------------|
| Emscripten | WebAssembly compilation | `emcc --version` |
| Node.js & npm | JavaScript dependencies | `npm --version` |
| Cargo | Rust package manager | `cargo --version` |
| Python | Building and scripting | `python --version` |
| Jekyll | Local site serving | `jekyll -v` |
| Required Python packages | Model processing | See `setup.py` |

The system also requires TVM (Tensor Virtual Machine), which can either be provided via the `TVM_HOME` environment variable or will be automatically cloned from the repository during the setup process.

Sources: [scripts/prep_deps.sh:5-17](), [setup.py:7-28]()

## Deployment Process Architecture

```mermaid
graph TD
    subgraph "Configuration"
        LC["local-config.json"]
    end
    
    subgraph "Build Scripts"
        BS["build_site.sh"]
        PD["prep_deps.sh"]
        LD["local_deploy_site.sh"]
    end
    
    subgraph "Generated Assets"
        SD["stable_diffusion.js"]
        WASM["stable_diffusion_webgpu.wasm
        stable_diffusion_xl.wasm"]
        SC["scheduler_*.json files"]
        TW["tokenizers-wasm/"]
        TV["tvmjs runtime files"]
    end
    
    subgraph "Parameters"
        P1["dist/params/ (SD 1.5)"]
        P2["dist/params_xl/ (SDXL)"]
    end
    
    subgraph "Site Structure"
        SS["site/_site/"]
        SL1["site/_site/web-sd-shards-v1-5/"]
        SL2["site/_site/web-sd-shards-xl/"]
    end
    
    PD --> TV
    PD --> TW
    
    LD --> BS
    LC --> BS
    BS --> SS
    
    SD --> SS
    WASM --> SS
    SC --> SS
    TW --> SS
    TV --> SS
    
    P1 -.->|"symlink"| SL1
    P2 -.->|"symlink"| SL2
```

Sources: [scripts/build_site.sh:1-28](), [scripts/local_deploy_site.sh:1-11]()

## Step 1: Preparing Dependencies

The first step is to prepare all necessary dependencies using the `prep_deps.sh` script. This script:

1. Verifies required tools (emcc, npm, cargo)
2. Sets up TVM (either from environment variable or by cloning)
3. Builds and bundles TVM web runtime
4. Sets up tokenizers-wasm
5. Exports TVM JavaScript runtime files

```mermaid
flowchart TD
    A["Check Tool Versions"] --> B["Set up TVM"]
    B --> C["Build TVM Web Runtime"]
    C --> D["Setup Tokenizers-WASM"]
    D --> E["Export TVMJS Runtime"]
    
    subgraph "TVM Setup"
        B
        C
    end
    
    subgraph "WASM Components"
        D
        E
    end
```

Sources: [scripts/prep_deps.sh:1-30]()

## Step 2: Building the Site

The site building process is handled by the `build_site.sh` script, which accepts a configuration file as input (in this case, `web/local-config.json`). The script:

1. Cleans and creates necessary directories
2. Copies the local configuration file to the site directory
3. Copies HTML, JavaScript, and other web assets
4. Copies scheduler constants, WebAssembly modules, and runtime files
5. Builds the Jekyll site

This process creates a fully packaged site in the `site/_site` directory.

Sources: [scripts/build_site.sh:1-28]()

## Step 3: Local Deployment

The final deployment step is executed by the `local_deploy_site.sh` script, which:

1. Runs the build script with the local configuration
2. Creates symbolic links from the parameter directories to the site directory
3. Starts the Jekyll server on localhost port 8889

```mermaid
flowchart LR
    subgraph "Deployment Script"
        A["local_deploy_site.sh"]
    end
    
    subgraph "Build Process"
        B["build_site.sh"]
        C["web/local-config.json"]
    end
    
    subgraph "Parameter Linking"
        D["Create Symlinks:
        dist/params → site/_site/web-sd-shards-v1-5
        dist/params_xl → site/_site/web-sd-shards-xl"]
    end
    
    subgraph "Local Server"
        E["Jekyll Serve:
        localhost:8889"]
    end
    
    A --> B
    C --> B
    A --> D
    A --> E
```

Sources: [scripts/local_deploy_site.sh:1-11]()

## Directory Structure After Deployment

The following shows the key directories and files in the deployed site:

```mermaid
graph TD
    ROOT["site/_site/"] --> DIST["dist/"]
    ROOT --> HTML["stable_diffusion.html"]
    ROOT --> CONFIG["stable-diffusion-config.json"]
    ROOT --> PARAMS1["web-sd-shards-v1-5/"]
    ROOT --> PARAMS2["web-sd-shards-xl/"]
    
    DIST --> JS["stable_diffusion.js"]
    DIST --> WASM1["stable_diffusion_webgpu.wasm"]
    DIST --> WASM2["stable_diffusion_xl.wasm"]
    DIST --> SCHED1["scheduler_pndm_consts.json"]
    DIST --> SCHED2["scheduler_dpm_solver_multistep_consts.json"]
    DIST --> SCHED3["scheduler_euler_discrete_consts.json"]
    DIST --> TVM1["tvmjs_runtime.wasi.js"]
    DIST --> TVM2["tvmjs.bundle.js"]
    DIST --> TOKEN["tokenizers-wasm/"]
    
    PARAMS1 -.->|"symlink to"| ORIG1["dist/params/"]
    PARAMS2 -.->|"symlink to"| ORIG2["dist/params_xl/"]
```

Sources: [scripts/build_site.sh:8-27](), [scripts/local_deploy_site.sh:6-9]()

## Running the Local Deployment

To deploy the site locally, follow these steps:

1. Ensure all prerequisites are installed
2. Run the deployment script:
   ```bash
   ./scripts/local_deploy_site.sh
   ```
3. Open your browser and navigate to `http://localhost:8889`

The script handles all the necessary steps automatically, including building the site and creating symbolic links for the model parameters.

Sources: [scripts/local_deploy_site.sh:1-11]()

## Configuration Options

The local deployment uses a specific configuration file (`web/local-config.json`) that can be customized to control various aspects of the application. This file is copied to the site directory during the build process and is used by the web interface to configure the Stable Diffusion models.

Sources: [scripts/build_site.sh:11-12](), [scripts/local_deploy_site.sh:4]()

## Troubleshooting Common Issues

### Missing Parameters

If you encounter errors related to missing model parameters, ensure:
- The parameter files have been generated and are in the correct location (`dist/params/` and `dist/params_xl/`)
- The symbolic links have been correctly created
- You have sufficient permissions to create symbolic links on your system

### Server Port Conflicts

If port 8889 is already in use, you can modify the `local_deploy_site.sh` script to use a different port.

### TVM Setup Issues

If you encounter issues with TVM:
- Ensure the `TVM_HOME` environment variable is set correctly, or
- Let the script clone the repository by not setting `TVM_HOME`

Sources: [scripts/prep_deps.sh:9-17](), [scripts/local_deploy_site.sh:10]()

## Related Pages

- For information about building the models and generating parameters, see [Build Pipeline](#2)
- For deployment to GitHub Pages, see [GitHub Pages Deployment](#4.2)
- For understanding the web runtime implementation, see [Web Runtime](#3)

---

# Page: GitHub Pages Deployment

# GitHub Pages Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [site/_config.yml](site/_config.yml)

</details>



This document explains the process of deploying the Web Stable Diffusion application to GitHub Pages, making it publicly accessible at `websd.mlc.ai`. For information about local deployment for development and testing, see [Local Deployment](#4.1).

## 1. Deployment Process Overview

The GitHub Pages deployment is automated through the `gh_deploy_site.sh` script, which builds the site and pushes it to the `gh-pages` branch of the repository.

```mermaid
flowchart TD
    A["scripts/build_site.sh"] -->|"Executes with web/gh-page-config.json"| B["site/_site/ directory"]
    B --> C["scripts/gh_deploy_site.sh"]
    C -->|"Creates and populates docs/"| D["docs/ directory"]
    D -->|"git add docs"| E["Staged Changes"]
    E -->|"git commit with timestamp"| F["Committed Changes"]
    F -->|"git push origin gh-pages"| G["gh-pages branch"]
    G -->|"GitHub Pages processing"| H["websd.mlc.ai"]
```

Sources: [scripts/gh_deploy_site.sh:1-19]()

## 2. Configuration Files

### 2.1 Jekyll Configuration

The Jekyll configuration in `_config.yml` defines the site structure and properties:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `name` | "Web Stable Diffusion" | Site title |
| `short_name` | "WebSD" | Abbreviated title |
| `url` | https://websd.mlc.ai | Public URL |
| `remote_theme` | mlc-ai/jekyll-theme-mlc | Jekyll theme repository |
| `highlighter` | rouge | Code syntax highlighting |
| `base` | '' | Base URL path |
| `navigation` | Home, Github | Navigation menu items |

Sources: [site/_config.yml:1-42]()

## 3. Deployment Script Analysis

The `gh_deploy_site.sh` script orchestrates the deployment process through several distinct phases:

```mermaid
sequenceDiagram
    participant BS as "build_site.sh"
    participant GH as "gh_deploy_site.sh"
    participant Git as "Git Operations"
    participant Pages as "GitHub Pages"
    
    GH->>BS: "scripts/build_site.sh web/gh-page-config.json"
    BS->>GH: "Return with built site"
    GH->>Git: "git fetch"
    GH->>Git: "git checkout -B gh-pages origin/gh-pages"
    GH->>Git: "rm -rf docs .gitignore"
    GH->>Git: "mkdir -p docs"
    GH->>Git: "cp -rf site/_site/* docs"
    GH->>Git: "touch docs/.nojekyll"
    GH->>Git: "echo 'websd.mlc.ai' >> docs/CNAME"
    GH->>Git: "git add docs"
    GH->>Git: "git commit with timestamp"
    GH->>Git: "git push origin gh-pages"
    GH->>Git: "git checkout main"
    GH->>Git: "git submodule update"
    Git->>Pages: "Trigger deployment"
    Pages->>Pages: "Serve from docs/ at websd.mlc.ai"
```

Sources: [scripts/gh_deploy_site.sh:1-19]()

### 3.1 Script Execution Phases

1. **Build Phase**
   ```bash
   scripts/build_site.sh web/gh-page-config.json
   ```
   This command builds the site using the GitHub Pages-specific configuration.

2. **Branch Preparation Phase**
   ```bash
   git fetch
   git checkout -B gh-pages origin/gh-pages
   ```
   Creates or updates the local `gh-pages` branch from the remote.

3. **Content Preparation Phase**
   ```bash
   rm -rf docs .gitignore
   mkdir -p docs
   cp -rf site/_site/* docs
   ```
   Cleans existing content and copies the newly built site files.

4. **GitHub Pages Configuration Phase**
   ```bash
   touch docs/.nojekyll
   echo "websd.mlc.ai" >> docs/CNAME
   ```
   Creates special files for GitHub Pages:
   - `.nojekyll`: Tells GitHub not to process the site with Jekyll
   - `CNAME`: Sets the custom domain to `websd.mlc.ai`

5. **Deployment Phase**
   ```bash
   git add docs && git commit -am "Build at ${DATE}"
   git push origin gh-pages
   ```
   Commits and pushes the changes to the `gh-pages` branch.

6. **Cleanup Phase**
   ```bash
   git checkout main && git submodule update
   ```
   Returns to the `main` branch and updates submodules.

Sources: [scripts/gh_deploy_site.sh:1-19]()

## 4. Deployment in the Build Pipeline Context

The GitHub Pages deployment is the final stage in the Web Stable Diffusion build pipeline:

```mermaid
flowchart TD
    subgraph "Model Processing"
        A["PyTorch ML Models"] -->|"TVM Tracing"| B["TVM IRModules"]
        B -->|"Optimization"| C["Optimized IRModules"]
        C -->|"WASM Compilation"| D["WebAssembly Modules"]
    end
    
    subgraph "Web Asset Preparation"
        E["HTML/CSS/JS Source"] -->|"Jekyll Processing"| F["Processed Web Assets"]
        G["Model Parameters"] -->|"Transformation"| H["Web-Compatible Parameters"]
        D --> I["Asset Integration"]
        F --> I
        H --> I
    end
    
    subgraph "Deployment Process"
        I -->|"build_site.sh"| J["site/_site/"]
        J -->|"gh_deploy_site.sh"| K["gh-pages branch"]
        K -->|"GitHub Pages"| L["websd.mlc.ai"]
    end
```

Sources: [scripts/gh_deploy_site.sh:1-19](), [site/_config.yml:1-42]()

## 5. Repository Structure for Deployment

The deployment interacts with specific paths in the repository:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        A["Repository Root"] --> B["site/"]
        A --> C["scripts/"]
        A --> D["web/"]
        
        B --> E["_config.yml"]
        B --> F["_site/"]
        
        C --> G["build_site.sh"]
        C --> H["gh_deploy_site.sh"]
        
        D --> I["gh-page-config.json"]
    end
    
    subgraph "Deployment Result"
        H -->|"Execution"| J["gh-pages branch"]
        J --> K["docs/"]
        K --> L[".nojekyll"]
        K --> M["CNAME"]
        K --> N["index.html"]
        K --> O["js/"]
        K --> P["css/"]
        K --> Q["wasm/"]
    end
```

Sources: [scripts/gh_deploy_site.sh:1-19](), [site/_config.yml:1-42]()

## 6. Executing a Deployment

To deploy the Web Stable Diffusion project to GitHub Pages:

1. Ensure you have appropriate repository permissions
2. Make sure all changes are committed to the `main` branch
3. Run the deployment script:
   ```bash
   ./scripts/gh_deploy_site.sh
   ```
4. Verify the deployment at `https://websd.mlc.ai`

The script handles all necessary steps automatically, including building the site, updating the `gh-pages` branch, and configuring GitHub Pages.

Sources: [scripts/gh_deploy_site.sh:1-19]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [site/img/fig/pipeline.svg](site/img/fig/pipeline.svg)
- [walkthrough.ipynb](walkthrough.ipynb)

</details>



This page provides an overview of the tutorials and examples available for Web Stable Diffusion. These resources will help you learn how to build, deploy, and use Stable Diffusion models entirely inside web browsers with no server support.

For detailed step-by-step guidance, see the [Walkthrough Guide](#5.1). For specific usage examples with different prompts and settings, see [Example Usage](#5.2).

## Walkthrough Overview

The main walkthrough tutorial is available as a Jupyter notebook that guides you through the entire Web Stable Diffusion pipeline, from model import to web deployment.

### Tutorial Structure Diagram

```mermaid
graph TD
    A["Install Prerequisites"] --> B["Import SD Models"]
    B --> C["Transform Models to TVM IRModule"]
    C --> D["Optimize IRModule"]
    D --> E["Build for Target"]
    E --> F["Deploy Locally/Web"]

    C1["clip_to_text_embeddings()"] --> C
    C2["unet_latents_to_noise_pred()"] --> C
    C3["vae_to_image()"] --> C
    C4["concat_embeddings()"] --> C
    C5["image_to_rgba()"] --> C
    
    D1["relax.pipeline.get_pipeline()"] --> D
    D2["relax.transform.LiftTransformParams()"] --> D
    
    E1["relax.build()"] --> E
    E2["export_library()"] --> E
```

Sources: [walkthrough.ipynb:7-18](), [walkthrough.ipynb:93-105]()

### 1. Installation and Setup

The tutorial begins with installing necessary packages and setting up the environment:

```python
# Install PyTorch and dependencies
python3 -m pip install --pre torch --upgrade --index-url https://download.pytorch.org/whl/nightly/cpu
python3 -m pip install -r requirements.txt

# Install TVM Unity (MLC AI package)
python3 -m pip install mlc-ai-nightly -f https://mlc.ai/wheels
```

Sources: [walkthrough.ipynb:29-41](), [requirements.txt:1-4]()

### 2. Model Import Process

The tutorial explains how to import standard Stable Diffusion models from Hugging Face and transform them into TVM's IRModule format:

```python
# Import from Hugging Face
pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")

# Transform components to TVM format
clip = clip_to_text_embeddings(pipe)
unet = unet_latents_to_noise_pred(pipe, torch_dev_key)
vae = vae_to_image(pipe)

# Combine into a single IRModule
mod = utils.merge_irmodules(clip, unet, vae, concat_embeddings, image_to_rgba, *schedulers)
```

Sources: [walkthrough.ipynb:444-465]()

### 3. Optimization and Model Building

The tutorial covers model optimization and separation of weights from computation graph:

```python
# Separate weights from computation
mod, params = relax.frontend.detach_params(mod)

# Apply optimization pipeline
mod = relax.pipeline.get_pipeline()(mod)
mod = relax.transform.DeadCodeElimination(entry_funcs)(mod)
mod = relax.transform.LiftTransformParams()(mod)

# Split into build and deployment modules
mod_transform, mod_deploy = utils.split_transform_deploy_mod(mod, model_names, entry_funcs)
```

Sources: [walkthrough.ipynb:485-486](), [walkthrough.ipynb:650-678](), [walkthrough.ipynb:695-696](), [walkthrough.ipynb:754-756]()

### 4. Model Building and Parameter Transformation

The walkthrough demonstrates building the model and saving parameters:

```python
# Compute and save constants
trace.compute_save_scheduler_consts(artifact_path="dist")
new_params = utils.transform_params(mod_transform, params)
utils.save_params(new_params, artifact_path="dist")

# Build the model
ex = relax.build(mod=mod_deploy, target=target)
ex.export_library("dist/stable_diffusion.so")
```

Sources: [walkthrough.ipynb:832-836](), [walkthrough.ipynb:1074](), [walkthrough.ipynb:1110]()

### 5. Local Deployment and Testing

The tutorial shows how to load and test the model locally:

```python
# Load model and parameters
const_params_dict = utils.load_params(artifact_path="dist", device=device)
ex = tvm.runtime.load_module("dist/stable_diffusion.so")
vm = relax.VirtualMachine(rt_mod=ex, device=device)

# Create a scheduler and pipeline
scheduler = DPMSolverMultistepScheduler(artifact_path="dist", device=device)
pipeline = StableDiffusionPipeline(vm, tokenizer, scheduler, const_params_dict, device)

# Generate an image
image = pipeline("a photo of an astronaut riding a horse on the moon")
```

Sources: [walkthrough.ipynb:1145-1157](), [walkthrough.ipynb:1173](), [walkthrough.ipynb:1206-1252](), [walkthrough.ipynb:1443]()

## Web Runtime Architecture

The Web Stable Diffusion application runs entirely in the browser using WebGPU for GPU acceleration.

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User"
    participant WebUI as "Web UI"
    participant SDJS as "stable_diffusion.js"
    participant WASM as "WebAssembly Module"
    participant WebGPU as "WebGPU API"

    User->>WebUI: "Enter prompt"
    User->>WebUI: "Click Generate"
    WebUI->>SDJS: "Call asyncOnGenerate()"
    SDJS->>WASM: "Load model & tokenizer"
    SDJS->>WASM: "Tokenize prompt"
    WASM->>SDJS: "Return token IDs"
    
    SDJS->>WASM: "clipToTextEmbeddings(tokens)"
    WASM->>WebGPU: "Execute CLIP model"
    WebGPU->>WASM: "Return text embeddings"
    WASM->>SDJS: "Return embeddings"
    
    SDJS->>SDJS: "Generate initial latents"
    
    loop "For each diffusion step"
        SDJS->>WASM: "unetLatentsToNoisePred(latents, timestep, embeddings)"
        WASM->>WebGPU: "Execute UNet model"
        WebGPU->>WASM: "Return noise prediction"
        WASM->>SDJS: "Return noise prediction"
        
        SDJS->>WASM: "scheduler.step(...)"
        WASM->>WebGPU: "Execute scheduler step"
        WebGPU->>WASM: "Return updated latents"
        WASM->>SDJS: "Return updated latents"
        
        opt "If showing intermediate results"
            SDJS->>WASM: "vaeToImage(latents)"
            WASM->>WebGPU: "Execute VAE model"
            WebGPU->>WASM: "Return intermediate image"
            WASM->>WebUI: "Display intermediate image"
        end
    end
    
    SDJS->>WASM: "vaeToImage(latents)"
    WASM->>WebGPU: "Execute VAE model"
    WebGPU->>WASM: "Return generated image"
    WASM->>SDJS: "Return image data"
    SDJS->>WebUI: "Display final image"
    WebUI->>User: "Show generated image"
```

Sources: [walkthrough.ipynb:9-18]()

## Example Usage

This section covers examples of how to use Web Stable Diffusion both via the Python API for local testing and via the web interface.

### Basic Text-to-Image Generation

The simplest example is generating an image from a text prompt:

```python
# Local Python API
image = pipeline("a photo of an astronaut riding a horse on the moon")

# Displayed image will be a 512x512 pixel RGB image
image.save("astronaut_on_moon.png")
```

For the web interface, simply type the prompt into the text field and click "Generate".

Sources: [walkthrough.ipynb:1443]()

### Parameters and Configuration

Web Stable Diffusion supports various parameters to control the generation process:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `prompt` | Text description of the desired image | "a photo of an astronaut riding a horse on the moon" |
| `negative_prompt` | Text describing what to avoid | "blurry, bad quality, distorted" |
| `num_inference_steps` | Number of denoising steps | 20-50 (higher = better quality but slower) |
| `guidance_scale` | How closely to follow the prompt | 7.0-9.0 (higher = more faithful but less creative) |
| `seed` | Random seed for reproducibility | Any integer |

Example with advanced parameters:

```python
image = pipeline(
    prompt="a beautiful landscape with mountains and a lake at sunset",
    negative_prompt="blurry, oversaturated, text, watermarks",
    num_inference_steps=30,
    guidance_scale=8.5,
    seed=42
)
```

Sources: [walkthrough.ipynb:1270-1443]()

### Schedulers

The tutorial implements multiple diffusion schedulers, which control how the denoising process works:

| Scheduler | Characteristics |
|-----------|-----------------|
| DPM-Solver Multistep | Fast convergence, good quality |
| PNDM | Default scheduler for SD 1.5, balanced speed/quality |

The scheduler is selected during pipeline initialization:

```python
# Use DPM-Solver Multistep scheduler
scheduler = DPMSolverMultistepScheduler(artifact_path="dist", device=device)
pipeline = StableDiffusionPipeline(vm, tokenizer, scheduler, const_params_dict, device)
```

Sources: [walkthrough.ipynb:280-318](), [walkthrough.ipynb:1206-1252]()

## Performance Tips

When using Web Stable Diffusion, consider these performance considerations:

1. **Memory Usage**: The model requires significant GPU memory, especially on WebGPU
   - Parameter separation techniques help minimize memory footprint
   - Browser memory limits may restrict model size

2. **Computation Time**:
   - Generation time scales approximately linearly with the number of inference steps
   - WebGPU performance varies by device and browser

3. **Browser Compatibility**:
   - Requires a browser with WebGPU support
   - Chrome/Edge with appropriate flags or Chrome Canary recommended

Sources: [walkthrough.ipynb:122-129](), [walkthrough.ipynb:472-477](), [walkthrough.ipynb:813-829]()

## Next Steps

After working through the tutorials and examples, you can:

1. Experiment with different prompts and settings to understand how they affect the generated images
2. Build your own web application using the Web Stable Diffusion framework
3. Explore modifying the model pipeline to support different variants (like inpainting or image-to-image)
4. Contribute optimizations to the codebase to improve performance

For more detailed step-by-step guidance, see the [Walkthrough Guide](#5.1). For specific usage examples with different prompts and settings, see [Example Usage](#5.2).

Sources: [walkthrough.ipynb:1-18]()

---

# Page: Walkthrough Guide

# Walkthrough Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy.py](deploy.py)
- [requirements.txt](requirements.txt)
- [site/img/gif/direct-run.gif](site/img/gif/direct-run.gif)
- [site/img/gif/intermediate-render.gif](site/img/gif/intermediate-render.gif)
- [walkthrough.ipynb](walkthrough.ipynb)

</details>



This guide provides a step-by-step walkthrough of Web Stable Diffusion, a project that brings Stable Diffusion models to web browsers with everything running inside the browser without server support. You'll learn how to import models from Hugging Face and PyTorch, optimize and build them locally, and deploy them to both native GPU runtime and WebGPU runtime. For detailed system architecture information, see [System Architecture](#1.1).

## Overview of Web Stable Diffusion

Web Stable Diffusion is a groundbreaking implementation that runs the complete Stable Diffusion pipeline entirely within a web browser. This is achieved by converting PyTorch models to TVM IRModules, optimizing them, and deploying them using WebGPU for GPU acceleration directly in the browser.

```mermaid
flowchart TD
    subgraph "Input/Output"
        Prompt["Text Prompt"]
        Image["Generated Image"]
    end
    
    subgraph "Pipeline Stages"
        Tokenizer["Tokenizer (WASM)"]
        CLIP["CLIP Text Encoder"]
        UNet["UNet Denoiser"]
        VAE["VAE Decoder"]
        Scheduler["Diffusion Scheduler"]
    end
    
    subgraph "Runtime"
        WebGPU["WebGPU"]
        WASM["WebAssembly"]
        TVMJs["TVM.js Runtime"]
    end
    
    Prompt --> Tokenizer
    Tokenizer --> CLIP
    CLIP --> UNet
    UNet <--> Scheduler
    UNet --> VAE
    VAE --> Image
    
    WebGPU -.-> UNet
    WebGPU -.-> CLIP
    WebGPU -.-> VAE
    WASM -.-> Tokenizer
    TVMJs -.-> WebGPU
```

Sources: [walkthrough.ipynb:2-17]()

## System Requirements and Installation

Before getting started, you'll need to install TVM Unity and other dependencies.

```bash
# Install PyTorch
python3 -m pip install --pre torch --upgrade --index-url https://download.pytorch.org/whl/nightly/cpu

# Install requirements
python3 -m pip install -r requirements.txt

# Check for GPU and install appropriate TVM version
python3 -m pip install mlc-ai-nightly -f https://mlc.ai/wheels
```

Required Python packages include:
- accelerate
- diffusers
- transformers

Sources: [walkthrough.ipynb:23-41](), [requirements.txt:1-3]()

## Stable Diffusion Pipeline Components

A standard text-to-image stable diffusion pipeline consists of four main stages:

```mermaid
flowchart LR
    subgraph "text_processing"
        Tokenizer["1. Tokenizer
        Converts text to tokens"]
        
        CLIP["2. CLIP Text Encoder
        Encodes tokens to embeddings"]
    end
    
    subgraph "image_generation"
        UNet["3. UNet Denoiser
        Denoises latents in steps"]
        
        VAE["4. VAE Decoder
        Converts latents to image"]
    end
    
    Tokenizer --> CLIP
    CLIP --> UNet
    UNet --> VAE
```

Sources: [walkthrough.ipynb:93-107]()

### Component Details

1. **Text Tokenizer**: Converts input text prompts to tokens (implemented with a WebAssembly port of Hugging Face's tokenizers library)
2. **Text Encoder (CLIP)**: Encodes tokenized text to embeddings
3. **Denoising Model (UNet)**: Performs iterative denoising on random latents, guided by the encoded text
4. **Image Decoder (VAE)**: Decodes the final latents to produce an image

In Web Stable Diffusion, we only need to import CLIP, UNet, and VAE models from PyTorch to TVM since tokenization is handled by the WASM port of the tokenizers library.

Sources: [walkthrough.ipynb:93-115]()

## Model Import Process

The model import process converts PyTorch models to TVM IRModules. This involves capturing computational graphs using TorchDynamo and then translating them to Relax functions (TVM Unity's graph-level IR).

```mermaid
flowchart TD
    subgraph "PyTorch Models"
        PyTorchCLIP["CLIP Model"]
        PyTorchUNet["UNet Model"]
        PyTorchVAE["VAE Model"]
    end
    
    subgraph "Capture Process"
        Dynamo["TorchDynamo Capture"]
        FX["PyTorch FX GraphModule"]
        Relax["TVM Relax Function"]
    end
    
    subgraph "TVM IRModules"
        CLIP_IRModule["CLIP IRModule"]
        UNet_IRModule["UNet IRModule"]
        VAE_IRModule["VAE IRModule"]
        Concat["Concat Embeddings"]
        Scheduler["Scheduler Steps"]
        ImageConv["Image Conversion"]
    end
    
    PyTorchCLIP --> Dynamo
    PyTorchUNet --> Dynamo
    PyTorchVAE --> Dynamo
    
    Dynamo --> FX
    FX --> Relax
    
    Relax --> CLIP_IRModule
    Relax --> UNet_IRModule
    Relax --> VAE_IRModule
    
    CLIP_IRModule --> MergedModule["Merged IRModule"]
    UNet_IRModule --> MergedModule
    VAE_IRModule --> MergedModule
    Concat --> MergedModule
    Scheduler --> MergedModule
    ImageConv --> MergedModule
```

Sources: [walkthrough.ipynb:113-415]()

### Capturing Computation in TVM IRModules

In web runtime, we need to simplify the JavaScript pipeline by capturing as much computation as possible within TVM IRModules. For each component, we use one of two approaches:

1. Implement operations manually with existing Relax infrastructure
2. Write wrapper `torch.nn.Module` classes that contain both the ML model and any additional operations

For example, the CLIP text encoder is wrapped in a `CLIPModelWrapper` class before capturing:

```python
class CLIPModelWrapper(torch.nn.Module):
    def __init__(self, clip):
        super().__init__()
        self.clip = clip

    def forward(self, text_input_ids):
        text_embeddings = self.clip(text_input_ids)[0]
        return text_embeddings
```

Sources: [walkthrough.ipynb:122-186]()

Each component of the pipeline is captured differently:

1. **CLIP Text Encoder**: Using a wrapper `nn.Module` to capture the CLIP forward pass
2. **Embedding Concatenation**: Implemented manually in Relax
3. **UNet with Classifier-Free Guidance**: Using a wrapper `nn.Module` that includes latent concatenation, UNet forward, and classifier-free guidance
4. **Scheduler Step**: Implemented manually in Relax due to its history dependency
5. **VAE and Image Normalization**: Using a wrapper `nn.Module`
6. **Image Conversion to RGBA**: Implemented manually in Relax as it requires `uint32` dtype not supported by PyTorch

Sources: [walkthrough.ipynb:134-403]()

### Separating Weights from IRModule

To reduce the size of the built artifact and make it deployable to web browsers, the model weights are separated from the IRModule using `relax.frontend.detach_params`:

```python
mod, params = relax.frontend.detach_params(mod)
```

This creates placeholders in the IRModule instead of embedding constant tensors directly. The separated weights are saved to disk and loaded at the beginning of deployment.

Sources: [walkthrough.ipynb:472-486]()

## Model Optimization

After importing the models, several optimization steps are applied to make them run efficiently in a web browser.

```mermaid
flowchart TD
    ImportedModule["Imported IRModule"]
    
    subgraph "Optimization Steps"
        DefaultPipeline["Default Optimization Pipeline"]
        CleanUp["Clean Up Unused Elements"]
        LiftParams["Lift Weight Parameter Computation"]
        Split["Split IRModule for Build/Deploy"]
    end
    
    subgraph "Results"
        ModTransform["Build-time IRModule
        (Parameter Computation)"]
        
        ModDeploy["Deploy-time IRModule
        (Runtime Computation)"]
        
        ParamCache["Parameter Cache
        (Transformed Weights)"]
        
        SchConstants["Scheduler Constants"]
    end
    
    ImportedModule --> DefaultPipeline
    DefaultPipeline --> CleanUp
    CleanUp --> LiftParams
    LiftParams --> Split
    
    Split --> ModTransform
    Split --> ModDeploy
    
    ModTransform -->|"transform_params()"| ParamCache
    ModTransform -->|"compute_save_scheduler_consts()"| SchConstants
```

Sources: [walkthrough.ipynb:619-845]()

### Default Optimization Pipeline

The default Relax optimization pipeline includes constant folding and kernel fusion optimizations:

```python
mod = relax.pipeline.get_pipeline()(mod)
```

After this, a cleanup is performed to remove unused elements:

```python
mod = relax.transform.DeadCodeElimination(entry_funcs)(mod)
```

Sources: [walkthrough.ipynb:628-677]()

### Lifting Weight Parameter Computation

Since the model weights are constant at deployment time, computations involving them can be performed ahead of time during the build stage. This is done using the `LiftTransformParams` pass:

```python
mod = relax.transform.LiftTransformParams()(mod)
```

This creates separate functions for weight parameter computation (identified by names ending with `_transform_params`).

Sources: [walkthrough.ipynb:684-737]()

### Splitting for Build and Deployment

After lifting parameter computations, the IRModule is split into two parts:
1. Build-stage IRModule: Contains functions for weight parameter computation
2. Deployment-stage IRModule: Contains functions for the actual model execution

```python
mod_transform, mod_deploy = utils.split_transform_deploy_mod(mod, model_names, entry_funcs)
```

The build-stage IRModule includes functions like `clip_transform_params`, `unet_transform_params`, and `vae_transform_params`, while the deployment-stage IRModule includes the main model functions (`clip`, `unet`, `vae`) and utility functions.

Sources: [walkthrough.ipynb:746-798]()

### Computing and Saving Constants

The final preparation for building involves computing and saving all constants needed at deployment:

```python
# Compute and save the scheduler constants
trace.compute_save_scheduler_consts(artifact_path="dist")

# Compute and save the models's weight parameters
new_params = utils.transform_params(mod_transform, params)
utils.save_params(new_params, artifact_path="dist")
```

This minimizes the workload during deployment and allows for easy deployment across different platforms.

Sources: [walkthrough.ipynb:802-837]()

## Model Deployment

Once the model is built, it can be deployed either to a native runtime (for local testing) or to WebGPU runtime (for web browsers).

```mermaid
flowchart TD
    subgraph "Built Artifacts"
        CompiledModule["Compiled Module (.so)"]
        ParamCache["Parameter Cache"]
        SchConstants["Scheduler Constants"]
    end
    
    subgraph "Native Deployment"
        TVMRuntime["TVM Runtime"]
        CLIPTokenizer["CLIP Tokenizer"]
        PipelineClass["TVMSDPipeline Class"]
    end
    
    subgraph "Web Deployment"
        WASM["WebAssembly Module"]
        JavaScript["stable_diffusion.js"]
        TokenizerWASM["Tokenizer WASM"]
        WebGPU["WebGPU API"]
    end
    
    CompiledModule --> TVMRuntime
    CompiledModule --> WASM
    ParamCache --> TVMRuntime
    ParamCache --> JavaScript
    SchConstants --> TVMRuntime
    SchConstants --> JavaScript
    
    TVMRuntime --> PipelineClass
    CLIPTokenizer --> PipelineClass
    
    WASM --> JavaScript
    TokenizerWASM --> JavaScript
    WebGPU --> JavaScript
```

Sources: [walkthrough.ipynb:846-857](), [deploy.py:1-169]()

### Native Deployment

The `deploy.py` script provides functionality for native deployment and testing:

```python
# Load parameters and compiled module
const_params_dict = utils.load_params(args.artifact_path, device)
ex = tvm.runtime.load_module(f"{args.artifact_path}/stable_diffusion_{args.device_name}.so")
vm = relax.VirtualMachine(ex, device)

# Create pipeline
pipe = TVMSDPipeline(
    vm=vm,
    tokenizer=CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14"),
    scheduler=get_scheduler_type(args.scheduler)(args.artifact_path, device),
    tvm_device=device,
    param_dict=const_params_dict,
    debug_dump_dir=debug_dump_dir,
)

# Generate image
image = pipe(args.prompt, args.negative_prompt)
```

The `TVMSDPipeline` class provides methods to:
1. Load the compiled module and parameters
2. Tokenize text using CLIPTokenizer
3. Generate text embeddings using CLIP
4. Iteratively denoise latents using UNet and the scheduler
5. Decode the final latents to an image using VAE

Sources: [deploy.py:46-163]()

### Web Deployment

For web deployment, the compiled WebAssembly module, parameter cache, and scheduler constants are integrated into a JavaScript application using:

- WebGPU for GPU acceleration
- WebAssembly for running the compiled models
- TVM.js runtime for managing the execution

The web interface allows users to:
1. Enter text prompts
2. Select a scheduler algorithm
3. Generate images using the in-browser Stable Diffusion pipeline

## Putting it All Together: End-to-End Pipeline

Here's a visualization of the complete end-to-end pipeline, from model import to image generation:

```mermaid
sequenceDiagram
    participant User
    participant Build as Build Process
    participant Deploy as Deployment (WebGPU/Native)
    participant Scheduler as Scheduler

    User->>Build: Run build.py
    
    Build->>Build: Import models from PyTorch
    Build->>Build: Capture computation into TVM IRModules
    Build->>Build: Apply optimizations
    Build->>Build: Lift and transform parameters
    Build->>Build: Generate scheduler constants
    Build->>Build: Compile for target (WebGPU/Native)
    
    Build-->>Deploy: Compiled modules
    Build-->>Deploy: Transformed parameters
    Build-->>Deploy: Scheduler constants
    
    User->>Deploy: Provide text prompt
    Deploy->>Deploy: Tokenize text (WASM tokenizer)
    Deploy->>Deploy: Generate text embeddings (CLIP)
    Deploy->>Deploy: Initialize random latents
    
    loop For each diffusion step
        Deploy->>Deploy: Prepare latent input
        Deploy->>Deploy: Run UNet prediction
        Deploy->>Deploy: Apply classifier-free guidance
        Deploy->>Scheduler: Request latent update
        Scheduler->>Deploy: Updated latents
    end
    
    Deploy->>Deploy: Decode latents to image (VAE)
    Deploy->>Deploy: Convert image to RGBA
    Deploy->>User: Display generated image
```

Sources: [walkthrough.ipynb:1-857](), [deploy.py:1-169]()

## Example Usage

Here's how to use Web Stable Diffusion with a native deployment for testing:

1. Build the model:
   ```bash
   python3 build.py
   ```

2. Deploy and test the model:
   ```bash
   python3 deploy.py --device-name cuda --prompt "A photo of an astronaut riding a horse on mars."
   ```

You can customize the deployment with the following arguments:
- `--device-name`: The device to run on (e.g., "cuda", "metal")
- `--prompt`: The text prompt for image generation
- `--negative-prompt`: Negative prompt to guide the generation away from certain concepts
- `--scheduler`: The scheduler to use (e.g., "dpm_solver_multistep", "pndm")
- `--debug-dump`: Enable debugging output
- `--artifact-path`: Path to the built artifacts (default: "dist")

Sources: [deploy.py:20-43](), [deploy.py:137-169]()

## Common Challenges and Solutions

When working with Web Stable Diffusion, you might encounter these common challenges:

| Challenge | Solution |
|-----------|----------|
| Large model size | Parameters are separated and organized into shards for efficient loading |
| Browser memory limitations | Optimizations like parameter lifting reduce runtime memory usage |
| WebGPU compatibility | The code includes fallbacks for different environments |
| Slow performance | Multiple scheduler options with different speed/quality tradeoffs |
| Tokenization in browser | Using WebAssembly-compiled tokenizer for efficient text processing |

## Conclusion

This walkthrough guide has covered the entire pipeline of Web Stable Diffusion, from importing PyTorch models to deploying them in web browsers or native environments. The key innovations that make this possible include:

1. Converting PyTorch models to TVM IRModules using TorchDynamo and Relax
2. Separating model parameters from computation graphs
3. Moving parameter-related computations to the build stage
4. Optimizing the compiled modules for efficient execution
5. Leveraging WebGPU for GPU acceleration directly in the browser

For more advanced usage and customization, see [Example Usage](#5.2) and [Technical Details](#6).

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/img/fig/pipeline.svg](site/img/fig/pipeline.svg)
- [site/img/gif/direct-run.gif](site/img/gif/direct-run.gif)
- [site/img/gif/intermediate-render.gif](site/img/gif/intermediate-render.gif)
- [site/index.md](site/index.md)

</details>



This page provides practical examples of how to use Web Stable Diffusion in a browser environment. It demonstrates how to generate images with different prompts and settings, offering concrete use cases for the system. For understanding the underlying architecture, see [System Architecture](#1.1), and for a step-by-step guide, see [Walkthrough Guide](#5.1).

## Basic Usage Flow

The fundamental workflow for using Web Stable Diffusion involves entering a text prompt, configuring optional settings, and generating an image. Here's the basic process:

1. Ensure you have Chrome Canary installed with WebGPU enabled
2. Enter your text prompt in the prompt field
3. Optionally enter a negative prompt to guide what the image should not contain
4. Click "Generate" to start the image generation process
5. Wait for the model to download (first run only) and the image to be generated

### User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant SD as "StableDiffusionJS"
    participant ML as "ML Components"
    
    User->>UI: Enter text prompt
    User->>UI: Enter negative prompt (optional)
    User->>UI: Configure settings (optional)
    User->>UI: Click "Generate"
    UI->>SD: asyncOnGenerate()
    SD->>ML: Load models (if first run)
    SD->>ML: Process prompt
    SD->>ML: Run diffusion process
    Note over SD,ML: Iterative denoising steps
    ML->>SD: Return generated image
    SD->>UI: Display image
    UI->>User: Show final result
```

Sources: [site/index.md:19-41]()

## Prompt Examples

The quality and style of generated images depend heavily on the prompt you provide. Here are some example prompts and their effects:

| Prompt Type | Example | Effect |
|-------------|---------|--------|
| Simple | "a cat sitting on a windowsill" | Generates a basic image matching the description |
| Detailed | "a fluffy orange cat sitting on a wooden windowsill, sunlight streaming in, detailed fur, cozy atmosphere" | More specific and detailed output |
| Stylistic | "a cat sitting on a windowsill, in the style of Van Gogh, oil painting, vibrant colors" | Applies artistic style to the generation |
| Fantastical | "a magical cat with glowing eyes sitting on a floating crystal windowsill in a space castle" | Creates imaginative, non-realistic scenes |

### Negative Prompts

Negative prompts help control what should not appear in the generated image. They're particularly useful for avoiding common artifacts or unwanted elements.

| Purpose | Negative Prompt Example | Effect |
|---------|-------------------------|--------|
| Improve quality | "blurry, low quality, distorted, deformed" | Reduces common quality issues |
| Remove elements | "humans, text, watermark" | Helps avoid these elements appearing |
| Refine style | "photorealistic, black and white" | Avoids specific stylistic elements |

```mermaid
graph TD
    subgraph "User Input"
        P["Prompt"]
        NP["Negative Prompt"]
    end
    
    subgraph "Web-Stable-Diffusion Pipeline"
        TE["Text Encoder<br/>(CLIP)"]
        DM["Diffusion Model<br/>(UNet)"]
        SCHED["Scheduler"]
        VAE["Image Decoder<br/>(VAE)"]
    end
    
    P --> TE
    NP --> TE
    TE --> DM
    DM --> SCHED
    SCHED --> DM
    DM --> VAE
    VAE --> IMG["Final Image"]
    
    style P fill:#f9f9f9,stroke:#666
    style NP fill:#f9f9f9,stroke:#666
    style IMG fill:#f9f9f9,stroke:#666
```

Sources: [site/index.md:32-35]()

## Configuration Options

The Web Stable Diffusion interface provides several configuration options that affect the generation process:

### Render Intermediate Steps

You can configure the system to display intermediate results during the image generation process by selecting "Run VAE every two UNet steps after step 10" in the "Render intermediate steps" option. This allows you to visualize how the image evolves through the diffusion process.

```mermaid
sequenceDiagram
    participant UNet
    participant Scheduler
    participant VAE
    participant UI as "User Interface"
    
    Note over UNet,UI: When intermediate rendering is enabled
    
    loop For each diffusion step
        UNet->>Scheduler: Predict noise
        Scheduler->>UNet: Update latents
        alt Step > 10 and Step % 2 == 0
            UNet->>VAE: Send current latents
            VAE->>UI: Render intermediate image
        end
    end
    
    UNet->>VAE: Send final latents
    VAE->>UI: Render final image
```

Sources: [site/index.md:36-37]()

### Scheduler Options

The system supports different scheduling algorithms for the diffusion process. Each scheduler has different characteristics that affect generation quality and speed:

| Scheduler | Characteristics | Use Case |
|-----------|-----------------|----------|
| PNDM | Balanced quality and speed | General purpose |
| DPM-Solver Multistep | Faster generation with fewer steps | When speed is important |
| Euler Discrete | High-quality results | When quality is priority |

## Code Integration

When using Web Stable Diffusion, your interactions trigger specific JavaScript functions that orchestrate the ML pipeline. Here's how user actions map to the underlying code:

```mermaid
graph TD
    subgraph "User Actions"
        P["Enter Prompt"]
        NP["Enter Negative Prompt"]
        GEN["Click Generate Button"]
    end
    
    subgraph "stable_diffusion.js"
        ONL["onModelLoaded()"]
        AGEN["asyncOnGenerate()"]
        TTE["clipToTextEmbeddings()"]
        ULN["unetLatentsToNoisePred()"]
        SS["scheduler.step()"]
        VTI["vaeToImage()"]
    end
    
    subgraph "WebGPU Execution"
        CLIP["CLIP Text Encoder"]
        UNET["UNet Denoiser"]
        VAE["VAE Decoder"]
    end
    
    P --> AGEN
    NP --> AGEN
    GEN --> AGEN
    
    AGEN --> ONL
    ONL --> TTE
    TTE --> CLIP
    
    AGEN --> ULN
    ULN --> UNET
    UNET --> SS
    
    AGEN --> VTI
    VTI --> VAE
    
    VAE --> IMG["Display Image"]
```

Sources: [site/index.md:19-41]()

## Example Generation Process

Here's an example of the complete image generation process when you click the "Generate" button:

1. The system tokenizes your text prompt and negative prompt
2. The CLIP text encoder converts tokens to text embeddings
3. Random latent noise is generated as a starting point
4. For each diffusion step:
   - The UNet model predicts noise based on current latents and text embeddings
   - The scheduler updates the latents based on the predicted noise
   - If intermediate rendering is enabled, the VAE may convert current latents to an image
5. The VAE decoder converts the final latents into the output image

```mermaid
sequenceDiagram
    participant User
    participant JS as "stable_diffusion.js"
    participant CLIP as "CLIP Text Encoder"
    participant UNet as "UNet Denoiser"
    participant Scheduler
    participant VAE as "VAE Decoder"
    
    User->>JS: Enter prompt & click Generate
    JS->>JS: tokenize prompt
    JS->>CLIP: process tokens
    CLIP->>JS: return text embeddings
    JS->>JS: generate initial random latents
    
    loop For each diffusion step
        JS->>UNet: unetLatentsToNoisePred(latents, timestep, embeddings)
        UNet->>JS: return noise prediction
        JS->>Scheduler: step(latents, timestep, noise_pred)
        Scheduler->>JS: return updated latents
        
        opt If rendering intermediates
            JS->>VAE: vaeToImage(latents)
            VAE->>JS: return current image
            JS->>User: display intermediate result
        end
    end
    
    JS->>VAE: vaeToImage(latents)
    VAE->>JS: return final image
    JS->>User: display final generated image
```

Sources: [site/index.md:19-41]()

## Tips for Optimal Results

1. **Detailed prompts** tend to give better results. Be specific about style, lighting, and composition.

2. **Use negative prompts** to avoid common artifacts like "distorted faces", "blurry", or "low quality".

3. **Browser compatibility**: For best performance, launch Chrome Canary with robustness checks disabled:
   ```shell
   /Applications/Google\ Chrome\ Canary.app/Contents/MacOS/Google\ Chrome\ Canary --enable-dawn-features=disable_robustness
   ```

4. **First run**: The first time you run the application, it will download model weights which may take several minutes. Subsequent runs will be faster as the models are cached.

5. **Memory usage**: Be aware that the current implementation uses approximately 7GB of memory, so devices with limited memory may experience slower performance.

Sources: [site/index.md:25-33](), [site/index.md:42-44]()

## Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Generation is very slow | Ensure you've launched Chrome with the recommended flags |
| Out of memory error | Close other browser tabs and applications to free memory |
| Image has artifacts or distortions | Add more specific negative prompts to avoid common issues |
| Browser crashes | Your device may not have enough memory; try running on hardware with at least 8GB RAM |

Remember that WebGPU is still a developing technology, and browser support is evolving. Performance and compatibility will improve over time.

Sources: [site/index.md:21-41]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_stable_diffusion/models/attention.py](web_stable_diffusion/models/attention.py)
- [web_stable_diffusion/models/autoencoder_kl.py](web_stable_diffusion/models/autoencoder_kl.py)
- [web_stable_diffusion/models/embeddings.py](web_stable_diffusion/models/embeddings.py)
- [web_stable_diffusion/models/unet_2d_condition.py](web_stable_diffusion/models/unet_2d_condition.py)
- [web_stable_diffusion/models/unet_blocks.py](web_stable_diffusion/models/unet_blocks.py)

</details>



This document provides in-depth technical details of the components that make up the Web Stable Diffusion system. It focuses on the neural network architectures, attention mechanisms, and embedding systems that enable Stable Diffusion to function in a web browser environment.

For a high-level overview of the system architecture, see [System Architecture](#1.1). For details on the build pipeline that converts PyTorch models to WebGPU-compatible modules, see [Build Pipeline](#2).

## Model Components Overview

The Web Stable Diffusion implementation consists of several key neural network components that work together to generate images from text prompts:

1. **CLIP Text Encoder** - Converts text into embeddings that guide the image generation process
2. **UNet Denoiser** - The core diffusion model that iteratively removes noise from a latent representation
3. **VAE Decoder** - Converts the final latent representation into an image

```mermaid
graph TD
    subgraph "Stable Diffusion Pipeline"
        TextPrompt["Text Prompt"] --> CLIP["CLIP Text Encoder"]
        CLIP --> TextEmbeddings["Text Embeddings"]
        
        NoiseGenerator["Random Noise Generator"] --> InitialLatents["Initial Latent Noise"]
        
        subgraph "Diffusion Process"
            InitialLatents --> UNet["UNet Denoiser"]
            TextEmbeddings --> UNet
            Timestep["Timestep t"] --> UNet
            UNet --> NoisePrediction["Noise Prediction"]
            NoisePrediction --> Scheduler["Diffusion Scheduler"]
            Scheduler --> UpdatedLatents["Updated Latents"]
            UpdatedLatents --> UNet
        end
        
        FinalLatents["Final Denoised Latents"] --> VAE["VAE Decoder"]
        VAE --> GeneratedImage["Generated Image"]
    end
    
    class UNet,VAE,CLIP important;
```

Sources:
- [web_stable_diffusion/models/unet_2d_condition.py:102-362]()
- [web_stable_diffusion/models/autoencoder_kl.py:41-453]()

## UNet Architecture

The UNet is the core component of the Stable Diffusion model, responsible for the iterative denoising process. It is a conditional 2D UNet that takes a noisy sample, conditional state (text embeddings), and a timestep as input and outputs a denoised sample.

### UNet Model Structure

The `TVMUNet2DConditionModel` class implements a U-shaped architecture with skip connections:

```mermaid
graph TD
    subgraph "TVMUNet2DConditionModel"
        Input["Input Latents"] --> ConvIn["Convolutional Input"]
        Timestep["Timestep"] --> TimeProj["Time Projection"]
        TimeProj --> TimeEmbed["Time Embedding"]
        
        ConvIn --> DownBlocks["Downsampling Blocks"]
        TimeEmbed --> DownBlocks
        TextEmbed["Text Embeddings"] --> DownBlocks
        
        DownBlocks --> MidBlock["UNetMidBlock2DCrossAttn"]
        TimeEmbed --> MidBlock
        TextEmbed --> MidBlock
        
        MidBlock --> UpBlocks["Upsampling Blocks"]
        TimeEmbed --> UpBlocks
        TextEmbed --> UpBlocks
        SkipConnections["Skip Connections"] --> UpBlocks
        
        UpBlocks --> ConvOut["Convolutional Output"]
        ConvOut --> Output["Output Latents"]
    end
    
    class DownBlocks,MidBlock,UpBlocks important;
```

Sources:
- [web_stable_diffusion/models/unet_2d_condition.py:102-362]()

The UNet model is composed of three main parts:
1. **Downsampling path**: Series of blocks that reduce spatial dimensions
2. **Middle block**: Processes features at the lowest resolution
3. **Upsampling path**: Series of blocks that increase spatial dimensions with skip connections

### UNet Blocks

The UNet uses several types of blocks for its architecture:

- **DownBlock2D**: Basic downsampling block without cross-attention
- **CrossAttnDownBlock2D**: Downsampling block with cross-attention to text embeddings
- **UNetMidBlock2DCrossAttn**: Middle block with cross-attention
- **UpBlock2D**: Basic upsampling block without cross-attention
- **CrossAttnUpBlock2D**: Upsampling block with cross-attention to text embeddings

```mermaid
graph TD
    subgraph "Block Types"
        DB["DownBlock2D"] -->|Contains| DB_Resnets["ResnetBlock2D"]
        DB -->|Optional| DB_Downsample["Downsample2D"]
        
        CAD["CrossAttnDownBlock2D"] -->|Contains| CAD_Resnets["ResnetBlock2D"]
        CAD -->|Contains| CAD_Attn["SpatialTransformer"]
        CAD -->|Optional| CAD_Downsample["Downsample2D"]
        
        Mid["UNetMidBlock2DCrossAttn"] -->|Contains| Mid_Resnets["ResnetBlock2D"]
        Mid -->|Contains| Mid_Attn["SpatialTransformer"]
        
        UB["UpBlock2D"] -->|Contains| UB_Resnets["ResnetBlock2D"]
        UB -->|Optional| UB_Upsample["Upsample2D"]
        
        CAU["CrossAttnUpBlock2D"] -->|Contains| CAU_Resnets["ResnetBlock2D"]
        CAU -->|Contains| CAU_Attn["SpatialTransformer"]
        CAU -->|Optional| CAU_Upsample["Upsample2D"]
    end
    
    class CAD_Attn,Mid_Attn,CAU_Attn important;
```

Sources:
- [web_stable_diffusion/models/unet_blocks.py:9-659]()

## Attention Mechanisms

Attention mechanisms are a critical component of the Stable Diffusion architecture, enabling the model to focus on relevant parts of the input. The implementation includes several types of attention mechanisms:

### Attention Types

```mermaid
graph TD
    subgraph "Attention Mechanisms"
        AB["AttentionBlock"] -->|Self-attention| AB_QKV["QKV Projection"]
        AB_QKV --> AB_Attn["Attention Computation"]
        AB_Attn --> AB_Proj["Output Projection"]
        
        CA["CrossAttention"] -->|Cross-attention| CA_Query["Query From Hidden States"]
        CA -->|Cross-attention| CA_Context["Context (Conditioning)"]
        CA_Query --> CA_Attn["Cross-Attention Computation"]
        CA_Context --> CA_Attn
        CA_Attn --> CA_Proj["Output Projection"]
        
        BTB["BasicTransformerBlock"] -->|Contains| BTB_SA["Self-Attention (CrossAttention)"]
        BTB -->|Contains| BTB_CA["Cross-Attention (CrossAttention)"]
        BTB -->|Contains| BTB_FF["Feed-Forward (FeedForward)"]
        
        ST["SpatialTransformer"] -->|2D Input| ST_ProjIn["Input Projection"]
        ST_ProjIn --> ST_Reshape["Reshape to Sequence"]
        ST_Reshape --> ST_Blocks["Transformer Blocks"]
        ST_Blocks --> ST_ProjOut["Output Projection"]
    end
    
    class CA,ST important;
```

Sources:
- [web_stable_diffusion/models/attention.py:9-419]()

Key attention implementations include:

1. **AttentionBlock**: Used for self-attention within the UNet to allow different spatial positions to attend to each other.

2. **CrossAttention**: Used for both self-attention (when `context` is None) and cross-attention between different feature representations. It's a multi-head attention mechanism that computes query, key, and value projections.

3. **SpatialTransformer**: A specialized transformer for image-like data that first projects the input and reshapes to a sequence, applies transformer operations, and then reshapes back to an image.

4. **BasicTransformerBlock**: A transformer block with sequential self-attention, cross-attention, and feed-forward layers, each with a residual connection.

## Variational Autoencoder (VAE)

The Variational Autoencoder is responsible for encoding images into latent space representations and decoding latent vectors back into images.

### VAE Architecture

```mermaid
graph TD
    subgraph "AutoencoderKL"
        subgraph "Encoder Path"
            Input["Input Image"] --> Encoder["Encoder"]
            Encoder --> QuantConv["Quant Conv"]
            QuantConv --> LatentDist["Latent Distribution"]
            LatentDist --> Sampling["Sampling"]
        end
        
        subgraph "Decoder Path"
            Latents["Latent Vectors"] --> PostQuantConv["Post Quant Conv"]
            PostQuantConv --> Decoder["Decoder"]
            Decoder --> Output["Output Image"]
        end
    end
    
    class Encoder,Decoder important;
```

Sources:
- [web_stable_diffusion/models/autoencoder_kl.py:41-453]()

The `AutoencoderKL` class implements a VAE with KL divergence loss. Key components include:

1. **Encoder**: Compresses the input image into a latent representation
2. **Quant Conv**: Projects the encoder output to parameters of a diagonal Gaussian distribution
3. **Sampling**: Samples from the latent distribution (or takes its mode)
4. **Post Quant Conv**: Projects the sampled latent vector
5. **Decoder**: Decompresses the latent representation into an image

The VAE also supports tiled processing for handling large images with limited memory:

```mermaid
graph TD
    subgraph "Tiled Processing"
        Image["Large Image"] --> Split["Split Into Tiles"]
        Split --> ProcessTiles["Process Each Tile"]
        ProcessTiles --> Blend["Blend Overlapping Regions"]
        Blend --> Combine["Combine Into Result"]
    end
```

Sources:
- [web_stable_diffusion/models/autoencoder_kl.py:299-370]()
- [web_stable_diffusion/models/autoencoder_kl.py:372-423]()

## Embedding Systems

The embedding systems convert various inputs (timesteps, class labels, etc.) into vectors that can be processed by the neural networks.

### Timestep Embeddings

```mermaid
graph TD
    subgraph "Timestep Embedding System"
        Time["Timestep t"] --> TimeProj["Timesteps Module (sinusoidal)"]
        TimeProj --> TEmbedding["TimestepEmbedding Module"]
        TEmbedding --> Linear1["Linear Layer 1"]
        Linear1 --> Activation["Activation (SiLU)"]
        Activation --> Linear2["Linear Layer 2"]
        Linear2 --> EmbeddedTime["Embedded Timestep"]
    end
```

Sources:
- [web_stable_diffusion/models/embeddings.py:8-52]()
- [web_stable_diffusion/models/embeddings.py:55-69]()
- [web_stable_diffusion/models/embeddings.py:72-113]()

The timestep embedding system uses sinusoidal embeddings followed by MLP layers:

1. **Timesteps**: Creates sinusoidal embeddings for the diffusion timesteps
2. **TimestepEmbedding**: Processes the sinusoidal embeddings through linear layers with activation

### Position and Patch Embeddings

```mermaid
graph TD
    subgraph "Position and Patch Embedding"
        Image["Image"] --> Conv["Convolutional Projection"]
        Conv --> Flatten["Flatten Spatial Dimensions"]
        Flatten --> Optional["Optional Layer Norm"]
        
        Grid["Position Grid"] --> SinCos["Sinusoidal Encoding"]
        SinCos --> PosEmbed["Position Embedding"]
        
        Optional --> AddPos["Add Position Embedding"]
        PosEmbed --> AddPos
        AddPos --> Output["Embedded Patches"]
    end
```

Sources:
- [web_stable_diffusion/models/embeddings.py:116-203]()

The `PatchEmbed` class:
1. Projects image patches using a convolutional layer
2. Optionally applies layer normalization
3. Adds sinusoidal position embeddings

### Combined Embeddings

```mermaid
graph TD
    subgraph "Combined Embeddings"
        Time["Timestep"] --> TimeProj["Time Projection"]
        TimeProj --> TimeEmbed["Timestep Embedding"]
        
        ClassLabels["Class Labels"] --> ClassEmbed["Label Embedding"]
        ClassEmbed -->|Optional Dropout| DroppedLabels["Labels with Dropout"]
        
        TimeEmbed --> Combine["Combine Embeddings"]
        DroppedLabels --> Combine
        Combine --> Conditioning["Conditioning Vector"]
    end
```

Sources:
- [web_stable_diffusion/models/embeddings.py:206-257]()

The `CombinedTimestepLabelEmbeddings` and `LabelEmbedding` classes:
1. Process timesteps and class labels separately
2. Apply optional dropout to labels for classifier-free guidance
3. Combine the embeddings into a conditioning vector

## Data Flow Through UNet

```mermaid
flowchart TD
    subgraph "UNet Forward Pass"
        Input["Input: Noisy Latents, Timestep, Encoder Hidden States"]
        
        Input --> TimeEmbedding["1. Time Embedding"]
        Input --> Preprocess["2. Pre-process (Conv)"]
        
        TimeEmbedding --> DownBlocks["3. Down Blocks"]
        Preprocess --> DownBlocks
        Input --> |"Encoder States"|DownBlocks

        DownBlocks --> |"Features + Skip Connections"|MidBlock["4. Mid Block"]
        TimeEmbedding --> MidBlock
        Input --> |"Encoder States"|MidBlock
        
        MidBlock --> UpBlocks["5. Up Blocks"]
        TimeEmbedding --> UpBlocks
        Input --> |"Encoder States"|UpBlocks
        DownBlocks --> |"Skip Connections"|UpBlocks
        
        UpBlocks --> Postprocess["6. Post-process (Norm, Activation, Conv)"]
        Postprocess --> Output["Output: Denoised Latents"]
    end
```

Sources:
- [web_stable_diffusion/models/unet_2d_condition.py:280-362]()

The data flow through the UNet model occurs in 6 main steps:
1. Time embedding: Convert timestep to embedding via projection and MLP
2. Pre-processing: Initial convolution on input latents
3. Down blocks: Process features with progressively lower resolution, storing skip connections
4. Mid block: Process features at lowest resolution with cross-attention
5. Up blocks: Process features with progressively higher resolution, using skip connections
6. Post-processing: Final normalization, activation, and convolution

## Cross-Attention Mechanism Detail

```mermaid
flowchart TD
    subgraph "Cross-Attention Mechanism"
        Hidden["Hidden States (Query)"] --> ToQ["Linear Projection to Q"]
        Context["Context (e.g., Text Embeddings)"] --> ToK["Linear Projection to K"]
        Context --> ToV["Linear Projection to V"]
        
        ToQ --> Reshape1["Reshape to Heads"]
        ToK --> Reshape2["Reshape to Heads"]
        ToV --> Reshape3["Reshape to Heads"]
        
        Reshape1 --> Attn["Matrix Multiply & Scale"]
        Reshape2 --> Attn
        Attn --> AttnProbs["Softmax"]
        
        AttnProbs --> ValueMul["Matrix Multiply"]
        Reshape3 --> ValueMul
        
        ValueMul --> Reshape4["Reshape from Heads"]
        Reshape4 --> Project["Linear Projection"]
        Project --> Dropout["Dropout"]
        Dropout --> Output["Output"]
    end
```

Sources:
- [web_stable_diffusion/models/attention.py:276-358]()

The cross-attention mechanism in the `CrossAttention` class:
1. Projects hidden states to query vectors
2. Projects context (e.g., text embeddings) to key and value vectors
3. Reshapes for multi-head attention
4. Computes scaled dot-product attention
5. Projects the attention output to the desired dimension

## Memory Optimization Techniques

The Web Stable Diffusion implementation includes several memory optimization techniques to enable running large models in browser environments:

1. **Tiled processing in VAE**: Processes large images in tiles with blending to maintain constant memory usage
   
2. **Sliced processing**: Allows batch processing by splitting inputs along the batch dimension

3. **Parameter management**: Efficient handling of model parameters to reduce memory requirements

4. **Diffusion scheduler optimization**: Mathematical optimizations that reduce the number of diffusion steps needed

Sources:
- [web_stable_diffusion/models/autoencoder_kl.py:152-179]()
- [web_stable_diffusion/models/autoencoder_kl.py:299-423]()

## Technical Integration Points

The model components integrate at several key points in the generation pipeline:

1. **Text Encoding**: CLIP text encoder produces embeddings from text prompts
2. **Noise Prediction**: UNet predicts noise to remove in each diffusion step
3. **Latent to Image Conversion**: VAE decoder converts final latents to images

These integration points are bridged by the schedulers, which determine how noise is added and removed during the diffusion process.

## Component Size and Performance Characteristics

| Component | Parameter Count (approx.) | Primary Operations | Memory Usage |
|-----------|---------------------------|-------------------|--------------|
| UNet      | ~860M                     | Conv2D, Attention | High         |
| VAE       | ~84M                      | Conv2D            | Medium       |
| CLIP      | ~123M                     | Transformer       | Medium       |

These characteristics inform the memory optimization strategies employed in the Web Stable Diffusion implementation, which are critical for enabling browser-based execution.

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_stable_diffusion/models/activations.py](web_stable_diffusion/models/activations.py)
- [web_stable_diffusion/models/attention.py](web_stable_diffusion/models/attention.py)
- [web_stable_diffusion/models/attention_processor.py](web_stable_diffusion/models/attention_processor.py)
- [web_stable_diffusion/models/autoencoder_kl.py](web_stable_diffusion/models/autoencoder_kl.py)
- [web_stable_diffusion/models/embeddings.py](web_stable_diffusion/models/embeddings.py)
- [web_stable_diffusion/models/unet_2d_condition.py](web_stable_diffusion/models/unet_2d_condition.py)
- [web_stable_diffusion/models/unet_blocks.py](web_stable_diffusion/models/unet_blocks.py)

</details>



This page provides a technical overview of the core neural network components that make up the Stable Diffusion model in the web-stable-diffusion project. The focus is on the architecture and implementation of the three main model components: the CLIP text encoder, UNet denoiser, and VAE decoder. For information about the diffusion schedulers that control the sampling process, see [Scheduler Implementations](#6.2).

## Overview of Model Components

Stable Diffusion consists of three primary neural network components that work together in a pipeline:

```mermaid
flowchart LR
    subgraph "Stable Diffusion Pipeline"
        A["Text Prompt"] --> B["CLIP Text Encoder"]
        B --> |"Text Embeddings"| C["UNet Denoiser"]
        D["Random Noise + Timestep"] --> C
        C --> |"Denoised Latents"| E["VAE Decoder"]
        E --> F["Generated Image"]
    end

    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class B,C,E component;
```

Sources: [web_stable_diffusion/models/unet_2d_condition.py](), [web_stable_diffusion/models/autoencoder_kl.py]()

1. **CLIP Text Encoder**: Transforms the text prompt into a vector representation that guides the image generation.

2. **UNet Denoiser**: The core component that performs the denoising diffusion process, conditioning on the text embeddings.

3. **VAE Decoder**: Converts the final denoised latent representation into an actual image.

## CLIP Text Encoder

The CLIP Text Encoder converts text prompts into embeddings that guide the image generation process. These embeddings encode semantic information about the prompt that the UNet can use for conditioning.

In the web-stable-diffusion project, the CLIP Text Encoder is used through its output embeddings, which have a dimension of 768 (for SD 1.5) or 1024/1280 (for SDXL) and are passed directly to the UNet's cross-attention layers.

The text encoder processes tokenized text input through a transformer architecture to produce these embeddings.

Sources: [web_stable_diffusion/models/unet_2d_condition.py:135-164]()

## UNet Denoiser

The UNet is the central component of the diffusion model, responsible for predicting noise in the latent space given a noisy input, a timestep, and conditioning information.

### UNet Architecture

The UNet architecture follows an encoder-decoder structure with skip connections:

```mermaid
flowchart TD
    subgraph "UNet2DConditionModel"
        Input["Input Latents"] --> ConvIn["conv_in"]
        Timestep["Timestep"] --> TimeProj["time_proj"]
        TimeProj --> TimeEmbed["time_embedding"]
        
        ConvIn --> Down1["Down Block 1"]
        TimeEmbed --> Down1
        TextEmbed["Text Embeddings"] --> Down1
        
        Down1 --> Down2["Down Block 2"] 
        TimeEmbed --> Down2
        TextEmbed --> Down2
        
        Down2 --> Down3["Down Block 3"]
        TimeEmbed --> Down3
        TextEmbed --> Down3
        
        Down3 --> Down4["Down Block 4"]
        TimeEmbed --> Down4
        
        Down4 --> Mid["Middle Block"]
        TimeEmbed --> Mid
        TextEmbed --> Mid
        
        Mid --> Up1["Up Block 1"]
        TimeEmbed --> Up1
        Down4 ---> |"Skip Connection"| Up1
        
        Up1 --> Up2["Up Block 2"]
        TimeEmbed --> Up2
        Down3 ---> |"Skip Connection"| Up2
        TextEmbed --> Up2
        
        Up2 --> Up3["Up Block 3"]
        TimeEmbed --> Up3
        Down2 ---> |"Skip Connection"| Up3
        TextEmbed --> Up3
        
        Up3 --> Up4["Up Block 4"]
        TimeEmbed --> Up4
        Down1 ---> |"Skip Connection"| Up4
        TextEmbed --> Up4
        
        Up4 --> ConvNormOut["conv_norm_out"]
        ConvNormOut --> ConvAct["conv_act"]
        ConvAct --> ConvOut["conv_out"]
        ConvOut --> Output["Output (Noise Prediction)"]
    end
```

Sources: [web_stable_diffusion/models/unet_2d_condition.py:102-362]()

### Key Components of the UNet

#### TimeStep Embedding

The timestep is a crucial input that indicates the noise level. It's processed through:

```mermaid
flowchart LR
    T["Timestep"] --> TP["Timesteps (time_proj)"]
    TP --> TE["TimestepEmbedding (time_embedding)"]
    TE --> EMB["Embedding Output"]
```

Sources: [web_stable_diffusion/models/unet_2d_condition.py:13-99](), [web_stable_diffusion/models/embeddings.py:8-52]()

The timestep embedding uses a sinusoidal position embedding followed by an MLP:

```python
# Timestep embedding process
timesteps = timestep.expand(sample.shape[0])
t_emb = self.time_proj(timesteps)        # Sinusoidal embedding
emb = self.time_embedding(t_emb)         # MLP processing
```

Sources: [web_stable_diffusion/models/unet_2d_condition.py:301-305]()

#### Down Blocks

The UNet uses two types of down blocks:

1. **CrossAttnDownBlock2D**: Down blocks with cross-attention to text embeddings
2. **DownBlock2D**: Basic down blocks without cross-attention

Each down block contains:
- ResNet blocks for feature processing
- Optional cross-attention layers (for CrossAttnDownBlock2D)
- Downsampling layer (except the final block)

Sources: [web_stable_diffusion/models/unet_blocks.py:262-419]()

#### Middle Block

The middle block (`UNetMidBlock2DCrossAttn`) connects the encoder and decoder parts:

```python
self.mid_block = UNetMidBlock2DCrossAttn(
    in_channels=block_out_channels[-1],
    temb_channels=time_embed_dim,
    resnet_eps=norm_eps,
    resnet_act_fn=act_fn,
    output_scale_factor=mid_block_scale_factor,
    resnet_time_scale_shift="default",
    cross_attention_dim=cross_attention_dim,
    attn_num_head_channels=attention_head_dim[-1],
    resnet_groups=norm_num_groups,
    use_linear_projection=use_linear_projection,
)
```

Sources: [web_stable_diffusion/models/unet_blocks.py:422-502]()

#### Up Blocks

Similar to down blocks, up blocks come in two varieties:

1. **CrossAttnUpBlock2D**: Up blocks with cross-attention to text embeddings
2. **UpBlock2D**: Basic up blocks without cross-attention

The up blocks use skip connections from corresponding down blocks and include:
- ResNet blocks for feature processing
- Optional cross-attention layers (for CrossAttnUpBlock2D)
- Upsampling layer (except the final block)

Sources: [web_stable_diffusion/models/unet_blocks.py:505-659]()

### Attention Mechanisms

The UNet's cross-attention mechanism is a key component that allows the text embeddings to guide the denoising process:

```mermaid
flowchart TD
    subgraph "CrossAttention"
        Q["Query from UNet Features"]
        K["Key from Text Embeddings"]
        V["Value from Text Embeddings"]
        
        Q --> QProj["to_q (Linear)"]
        K --> KProj["to_k (Linear)"]
        V --> VProj["to_v (Linear)"]
        
        QProj --> QH["Reshape to Heads"]
        KProj --> KH["Reshape to Heads"]
        VProj --> VH["Reshape to Heads"]
        
        QH --> Attn["Attention Scores (QK^T)"]
        KH --> Attn
        
        Attn --> AttnProbs["Attention Probabilities (softmax)"]
        
        AttnProbs --> WeightedV["Weighted Values"]
        VH --> WeightedV
        
        WeightedV --> ReshapeOut["Reshape from Heads"]
        
        ReshapeOut --> OutProj["to_out (Linear + Dropout)"]
        
        OutProj --> Output["Output Features"]
    end
```

Sources: [web_stable_diffusion/models/attention.py:276-368]()

The UNet also uses self-attention in spatial transformers to capture long-range dependencies within feature maps:

```python
class SpatialTransformer(nn.Module):
    """
    Transformer block for image-like data. First, project the input (aka embedding) 
    and reshape to b, t, d. Then apply standard transformer action. 
    Finally, reshape to image.
    """
```

Sources: [web_stable_diffusion/models/attention.py:186-273]()

## VAE Decoder

The Variational Autoencoder (VAE) converts between the pixel space and latent space. In the Stable Diffusion pipeline, we primarily use the decoder part to convert the final denoised latents into images.

### VAE Architecture

```mermaid
flowchart TD
    subgraph "AutoencoderKL"
        subgraph "Encoder (used during training)"
            InputImg["Input Image"] --> Encoder["Encoder Layers"]
            Encoder --> QuantConv["quant_conv"]
            QuantConv --> Posterior["DiagonalGaussianDistribution"]
            Posterior --> Latents["Latent Representation"]
        end
        
        subgraph "Decoder (used during inference)"
            LatentIn["Latent Input"] --> PostQuantConv["post_quant_conv"]
            PostQuantConv --> Decoder["Decoder Layers"]
            Decoder --> OutputImg["Output Image"]
        end
    end
```

Sources: [web_stable_diffusion/models/autoencoder_kl.py:41-453]()

### Key Components of the VAE

The VAE has two main components:

1. **Encoder**: Compresses images into a latent space (used during training)
   - DownEncoderBlock2D layers for downsampling
   - DiagonalGaussianDistribution to produce latent distribution
   
2. **Decoder**: Reconstructs images from latent representations (used during inference)
   - post_quant_conv to process latent inputs
   - UpDecoderBlock2D layers for upsampling
   
During inference in Stable Diffusion, we only use the decoder part:

```python
# VAE decoding process
z = self.post_quant_conv(z)        # Process latent input
dec = self.decoder(z)              # Decode to image
```

Sources: [web_stable_diffusion/models/autoencoder_kl.py:274-281]()

## Model Components Interaction

The full pipeline for generating an image from a text prompt involves all three components working together:

```mermaid
sequenceDiagram
    participant User
    participant CLIP as "CLIP Text Encoder"
    participant UNet as "UNet Denoiser"
    participant VAE as "VAE Decoder"
    participant Scheduler as "Diffusion Scheduler"
    
    User->>CLIP: Text Prompt
    CLIP->>UNet: Text Embeddings
    
    loop Diffusion Steps (t=T to t=1)
        Note over UNet,Scheduler: Current latent state x_t
        UNet->>Scheduler: Predict noise ε_θ(x_t, t, embedding)
        Scheduler->>Scheduler: Sample x_{t-1} using prediction
    end
    
    Scheduler->>VAE: Final latent x_0
    VAE->>User: Generated Image
```

Sources: [web_stable_diffusion/models/unet_2d_condition.py:102-362](), [web_stable_diffusion/models/autoencoder_kl.py:41-453]()

### Data Flow and Dimensions

The following table summarizes the typical data shapes and dimensions through the pipeline for a 512×512 image:

| Component | Input Shape | Output Shape | Notes |
|-----------|-------------|--------------|-------|
| CLIP Text Encoder | [batch_size, seq_length] | [batch_size, seq_length, 768] | Text embeddings |
| UNet Denoiser | [batch_size, 4, 64, 64] | [batch_size, 4, 64, 64] | Latent dimensions are 1/8 of image size |
| VAE Decoder | [batch_size, 4, 64, 64] | [batch_size, 3, 512, 512] | Converts latents to RGB image |

Sources: [web_stable_diffusion/models/unet_2d_condition.py:280-362](), [web_stable_diffusion/models/autoencoder_kl.py:269-297]()

## Implementation Details

### UNet Configuration

The UNet is configured with a specific structure:

```python
TVMUNet2DConditionModel(
    sample_size=None,
    in_channels=4,                   # Latent channels
    out_channels=4,                  # Output latent channels
    down_block_types=(               # Down blocks configuration
        "CrossAttnDownBlock2D",      # With cross-attention
        "CrossAttnDownBlock2D", 
        "CrossAttnDownBlock2D", 
        "DownBlock2D"                # Without cross-attention
    ),
    up_block_types=(                 # Up blocks configuration
        "UpBlock2D",                 # Without cross-attention
        "CrossAttnUpBlock2D",        # With cross-attention
        "CrossAttnUpBlock2D", 
        "CrossAttnUpBlock2D"
    ),
    block_out_channels=(320, 640, 1280, 1280),  # Channel dimensions
    layers_per_block=2,              # ResNet blocks per down/up block
    cross_attention_dim=768,         # Dimension of text embeddings
    attention_head_dim=8             # Number of attention heads
)
```

Sources: [web_stable_diffusion/models/unet_2d_condition.py:134-164]()

### VAE Configuration

The VAE typically uses the following configuration:

```python
AutoencoderKL(
    in_channels=3,                   # RGB image input
    out_channels=3,                  # RGB image output
    down_block_types=("DownEncoderBlock2D",),
    up_block_types=("UpDecoderBlock2D",),
    block_out_channels=(128, 256, 512, 512),  # Channel dimensions
    layers_per_block=2,
    latent_channels=4,               # Dimension of latent space
    scaling_factor=0.18215           # Scaling factor for latents
)
```

Sources: [web_stable_diffusion/models/autoencoder_kl.py:71-84]()

## Summary

The Web Stable Diffusion implementation efficiently combines these three neural network components to enable browser-based text-to-image generation. The UNet denoiser forms the core of the system, with the CLIP text encoder providing semantic guidance and the VAE decoder transforming latent representations into viewable images.

For details on how these model components are compiled and optimized for browser execution, see the [Build Pipeline](#2) documentation.

---

# Page: Scheduler Implementations

# Scheduler Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/rpc_debug_deploy.sh](scripts/rpc_debug_deploy.sh)
- [web_stable_diffusion/runtime/__init__.py](web_stable_diffusion/runtime/__init__.py)
- [web_stable_diffusion/runtime/scheduler_runtime.py](web_stable_diffusion/runtime/scheduler_runtime.py)
- [web_stable_diffusion/trace/scheduler_trace.py](web_stable_diffusion/trace/scheduler_trace.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the diffusion scheduler implementations in the web-stable-diffusion project. Schedulers control how the diffusion process evolves during image generation by determining the sampling trajectory from random noise to the final image. The document covers the architecture of the scheduler system, the specific scheduler implementations available, and their underlying mathematical principles.

For information about the overall diffusion process, see [Schedulers and Diffusion Process](#3.2).

Sources: [web_stable_diffusion/trace/scheduler_trace.py:1-339]()

## Scheduler Architecture

The web-stable-diffusion project implements a modular scheduler architecture with two main components:

1. **Tracing Component**: Defines how schedulers are traced and compiled into TVM IR modules
2. **Runtime Component**: Implements the runtime behavior of schedulers during execution

### Scheduler Class Hierarchy

```mermaid
classDiagram
    class "Scheduler (Abstract)" {
        +consts_json_file_name: str
        +scheduler_steps(): IRModule
        +scheduler_steps_func_names(): List[str]
        +compute_const_dict(): Dict[str, List[NDArray]]
    }
    
    class "PNDMScheduler" {
        +consts_json_file_name = "scheduler_pndm_consts.json"
        -get_prev_sample()
        -get_scheduler_step_functions()
        -scheduler_step_wrapper()
        +scheduler_steps()
        +scheduler_steps_func_names()
        +compute_const_dict()
    }
    
    class "DPMSolverMultistepScheduler" {
        +consts_json_file_name = "scheduler_dpm_solver_multistep_consts.json"
        +scheduler_steps()
        +scheduler_steps_func_names()
        +compute_const_dict()
    }
    
    class "Runtime Scheduler (Abstract)" {
        +scheduler_name: str
        +timesteps: List[NDArray]
        +__init__(artifact_path, device)
        +step(vm, model_output, sample, counter): NDArray
    }
    
    class "Runtime PNDMScheduler" {
        +scheduler_name = "pndm"
        +__init__(artifact_path, device)
        +step(vm, model_output, sample, counter): NDArray
    }
    
    class "Runtime DPMSolverMultistepScheduler" {
        +scheduler_name = "multistep-dpm-solver"
        +__init__(artifact_path, device)
        +step(vm, model_output, sample, counter): NDArray
    }
    
    "Scheduler (Abstract)" <|-- "PNDMScheduler"
    "Scheduler (Abstract)" <|-- "DPMSolverMultistepScheduler"
    "Runtime Scheduler (Abstract)" <|-- "Runtime PNDMScheduler"
    "Runtime Scheduler (Abstract)" <|-- "Runtime DPMSolverMultistepScheduler"
```

Sources: [web_stable_diffusion/trace/scheduler_trace.py:8-22](), [web_stable_diffusion/runtime/scheduler_runtime.py:10-25]()

### Scheduler Workflow

```mermaid
flowchart TD
    subgraph "Build Time"
        A["Scheduler.compute_const_dict()"] --> B["Constants JSON"]
        C["Scheduler.scheduler_steps()"] --> D["TVM IRModule"]
    end
    
    subgraph "Runtime"
        E["Load Scheduler Constants"] --> F["Initialize Scheduler"]
        F --> G["Scheduler.step() Loop"]
    end
    
    B --> E
    D --> G
```

Sources: [web_stable_diffusion/trace/scheduler_trace.py:332-338](), [web_stable_diffusion/runtime/scheduler_runtime.py:27-125]()

## PNDM Scheduler

The PNDM (Pseudo Numerical Methods for Diffusion Models) Scheduler implements a linear multistep method for solving the diffusion process ODE (Ordinary Differential Equation).

### Principles

PNDM uses the Plms method (Pseudo Linear Multistep), which maintains a history of previous model outputs to make higher-order approximations of the ODE. The scheduler progresses through different orders of approximation as more history becomes available:

1. First step: Uses the model output directly (1st order)
2. Second step: Uses a 2nd order approximation
3. Third step: Uses a 3rd order approximation 
4. Fourth and later steps: Uses a 4th order approximation

### Implementation Details

The PNDM scheduler consists of:

1. **Constants Generation**: Precomputes the timesteps and coefficients needed for the diffusion process
2. **Step Functions**: Implements different orders of multistep methods
3. **Runtime History Management**: Manages a history of model outputs for higher-order steps

#### Constant Generation

The scheduler precomputes several constant arrays:

```
- timesteps: Timestep values to sample from the diffusion process
- sample_coeff: Coefficient for the current sample
- alpha_diff: Difference in alpha values between timesteps
- model_output_denom_coeff: Denominator coefficient for model output
```

Sources: [web_stable_diffusion/trace/scheduler_trace.py:133-203]()

#### Step Functions

The PNDM scheduler implements 5 different step functions, each representing a different order approximation:

```mermaid
flowchart TD
    subgraph "PNDM Step Functions"
        F0["pndm_scheduler_step_0 (1st order)"]
        F1["pndm_scheduler_step_1 (2nd order)"]
        F2["pndm_scheduler_step_2 (3rd order)"]
        F3["pndm_scheduler_step_3 (4th order)"]
        F4["pndm_scheduler_step_4 (4th order with history)"]
    end
    
    subgraph "Core Functions"
        G["get_prev_sample()"]
    end
    
    F0 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    F4 --> G
```

Each step function takes the current sample, model output, coefficients, and history of model outputs (`ets0` through `ets3`), and computes the previous sample in the diffusion process.

Sources: [web_stable_diffusion/trace/scheduler_trace.py:39-59](), [web_stable_diffusion/trace/scheduler_trace.py:81-126]()

#### Runtime Implementation

At runtime, the PNDM scheduler:

1. Loads the precomputed constants from JSON
2. Maintains a list of 4 model outputs (`ets`) for historical context
3. Selects the appropriate step function based on the current step number
4. Applies the step function to get the previous sample

Sources: [web_stable_diffusion/runtime/scheduler_runtime.py:27-78]()

## DPM-Solver Multistep Scheduler

The DPM-Solver Multistep Scheduler implements a more efficient solver for the diffusion ODE, allowing for fewer steps while maintaining quality.

### Principles

DPM-Solver uses a different approach to solving the diffusion ODE:

1. It converts model outputs to a different space using `convert_model_output`
2. It uses a multistep method with carefully designed coefficients
3. It can achieve good results with fewer steps (typically 20-25 vs. 50 for PNDM)

### Implementation Details

The DPM-Solver scheduler consists of:

1. **Constants Generation**: Precomputes timesteps and coefficients
2. **Two Core Functions**: 
   - `convert_model_output`: Transforms the model output
   - `step`: Performs the multistep update

#### Constant Generation

The scheduler precomputes several constant arrays:

```
- timesteps: Timestep values to sample from the diffusion process
- alpha: Alpha values (related to noise schedule)
- sigma: Sigma values (related to noise schedule)
- c0, c1, c2: Coefficients for the multistep method
```

Sources: [web_stable_diffusion/trace/scheduler_trace.py:256-324]()

#### Step Functions

The DPM-Solver implements two main functions:

```mermaid
flowchart TD
    subgraph "DPM-Solver Functions"
        F1["dpm_solver_multistep_scheduler_convert_model_output"]
        F2["dpm_solver_multistep_scheduler_step"]
    end
    
    F1 --> F2
```

1. `convert_model_output`: Transforms the model output using:
   ```
   (sample - sigma * model_output) / alpha
   ```

2. `step`: Computes the previous sample using:
   ```
   c0 * sample - c1 * model_output - c2 * (model_output - last_model_output)
   ```

Sources: [web_stable_diffusion/trace/scheduler_trace.py:210-246]()

#### Runtime Implementation

At runtime, the DPM-Solver scheduler:

1. Loads the precomputed constants from JSON
2. Maintains only the last model output (not a full history like PNDM)
3. First converts the model output using `convert_model_output`
4. Then applies the step function to get the previous sample

Sources: [web_stable_diffusion/runtime/scheduler_runtime.py:81-124]()

## Scheduler Comparison

| Feature | PNDM Scheduler | DPM-Solver Multistep |
|---------|---------------|----------------------|
| Default Steps | 50 | 20 |
| History Length | 4 model outputs | 1 model output |
| Approximation | Linear multistep method | Specialized multistep solver |
| Step Functions | 5 different step functions | 2 functions (convert + step) |
| Constants | sample_coeff, alpha_diff, model_output_denom_coeff | alpha, sigma, c0, c1, c2 |
| File Name | scheduler_pndm_consts.json | scheduler_dpm_solver_multistep_consts.json |

Sources: [web_stable_diffusion/trace/scheduler_trace.py:24-327](), [web_stable_diffusion/runtime/scheduler_runtime.py:27-124]()

## Integration with Web Stable Diffusion

The schedulers are integrated into the Web Stable Diffusion system through:

1. **Build Process**: Precomputed constants are saved to JSON files and included in the web distribution
2. **JavaScript Interface**: The JavaScript code selects the appropriate scheduler based on user configuration
3. **WebGPU Execution**: The scheduler step functions are compiled to WebGPU-compatible code via TVM

```mermaid
sequenceDiagram
    participant User
    participant JavaScript
    participant WASM as "WebAssembly Module"
    participant Scheduler as "Scheduler Implementation"
    participant UNet as "UNet Model"
    
    User->>JavaScript: Select scheduler type
    JavaScript->>WASM: Initialize scheduler
    
    loop For each diffusion step
        JavaScript->>UNet: Get model prediction
        UNet->>JavaScript: Return noise prediction
        JavaScript->>Scheduler: step(model_output, sample, counter)
        Scheduler->>JavaScript: Return updated latents
    end
```

Sources: [scripts/rpc_debug_deploy.sh:17-18](), [web_stable_diffusion/runtime/scheduler_runtime.py:10-129]()

## How to Add a New Scheduler

To add a new scheduler to the system:

1. Implement a new class inheriting from `Scheduler` in `web_stable_diffusion/trace/scheduler_trace.py`
2. Implement the required methods:
   - `scheduler_steps()`: Define the TVM IR functions for the scheduler
   - `scheduler_steps_func_names()`: Return the names of the scheduler functions
   - `compute_const_dict()`: Compute the necessary constants for the scheduler
3. Add a corresponding runtime class in `web_stable_diffusion/runtime/scheduler_runtime.py`
4. Add the new scheduler to the `schedulers` list in both files

Sources: [web_stable_diffusion/trace/scheduler_trace.py:329](), [web_stable_diffusion/runtime/scheduler_runtime.py:129]()

## Conclusion

The scheduler implementations in web-stable-diffusion provide efficient algorithms for controlling the diffusion process during image generation. The modular design allows different schedulers to be selected based on performance or quality requirements. The DPM-Solver Multistep scheduler generally provides better efficiency with fewer steps, while the PNDM scheduler offers a well-tested alternative with more historical precedent in diffusion models.

---

# Page: Memory Optimization Techniques

# Memory Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [log_db/database_tuning_record.json](log_db/database_tuning_record.json)
- [log_db/database_workload.json](log_db/database_workload.json)
- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)
- [web_stable_diffusion/utils.py](web_stable_diffusion/utils.py)

</details>



This page documents the memory optimization techniques used in Web Stable Diffusion to enable large Stable Diffusion models to run efficiently within browser memory constraints. Memory optimization is critical for web execution as browsers have stricter memory limitations compared to native applications.

## Overview of Memory Challenges

Running Stable Diffusion in a web browser presents several unique memory challenges:

- Limited browser memory allocation compared to native applications
- WebGPU memory constraints and buffer management requirements
- JavaScript overhead for data management
- Large model size (>1GB for Stable Diffusion models)
- Need to minimize network transfer size for model weights

```mermaid
flowchart TD
    subgraph "Memory Challenges in Web Context"
        BrowserLimit["Browser Memory Limitations"]
        WebGPUConstraints["WebGPU Memory Management"]
        ModelSize["Large Model Size (>1GB)"]
        JSOverhead["JavaScript Memory Overhead"]
        Transfer["Network Transfer Size"]
    end
    
    BrowserLimit --> Optimization("Memory Optimization\nTechniques")
    WebGPUConstraints --> Optimization
    ModelSize --> Optimization
    JSOverhead --> Optimization
    Transfer --> Optimization
```

Sources: [walkthrough.ipynb:126-129]()

## Parameter Separation Strategy

A fundamental optimization in Web Stable Diffusion is separating the model parameters (weights) from the computation graph (IRModule). This separation enables independent optimization of each component.

```mermaid
flowchart LR
    subgraph "Before Separation"
        OriginalIR["IRModule"] --> CompGraph["Computation Graph"]
        OriginalIR --> ModelWeights["Embedded Model Weights"]
    end
    
    subgraph "After Separation"
        SeparatedIR["IRModule"] --> PureCompGraph["Pure Computation Graph"]
        SeparatedParams["Separated Parameters"] -.-> Runtime["Runtime Loading"]
    end
    
    OriginalIR --> SeparatedIR
    ModelWeights --> SeparatedParams
```

The parameter separation is implemented using TVM's `relax.frontend.detach_params` function:

```python
mod, params = relax.frontend.detach_params(mod)
```

This creates a parameter-free IRModule and a separate dictionary of parameters, reducing the compiled module size and allowing for more flexible parameter handling.

Sources: [walkthrough.ipynb:474-486]()

## Computation Lifting with Parameter Transformation

The computation lifting technique moves parameter-related computations from runtime to build time through the `LiftTransformParams` pass.

### How Computation Lifting Works

1. Identifies computations that operate on constant parameters
2. Extracts these computations into separate functions with `_transform_params` suffix
3. Executes these transformations during build time instead of runtime

```mermaid
flowchart TD
    subgraph "Computation Lifting Process"
        Original["Original IRModule"] --> LiftPass["LiftTransformParams Pass"]
        LiftPass --> ModifiedIR["Modified IRModule"]
        
        subgraph "Added Transform Functions"
            ClipTransform["clip_transform_params"]
            UNetTransform["unet_transform_params"]
            VAETransform["vae_transform_params"]
        end
        
        subgraph "Original Functions"
            Clip["clip"]
            UNet["unet"]
            VAE["vae"]
        end
        
        ModifiedIR --> ClipTransform
        ModifiedIR --> UNetTransform
        ModifiedIR --> VAETransform
        ModifiedIR --> Clip
        ModifiedIR --> UNet
        ModifiedIR --> VAE
    end
```

This optimization dramatically reduces runtime memory requirements by performing parameter computations ahead of time.

Sources: [walkthrough.ipynb:685-737]()

## IRModule Splitting for Build and Deployment

After applying the `LiftTransformParams` pass, the IRModule is split into two parts:

1. **Build-time IRModule**: Contains parameter transformation functions
2. **Deploy-time IRModule**: Contains runtime model execution functions

```mermaid
flowchart TD
    subgraph "IRModule Splitting"
        ModWithTransform["IRModule with Transform Functions"] --> SplitFunction["split_transform_deploy_mod"]
        
        SplitFunction --> BuildMod["mod_transform\n(Parameter Transformation)"]
        SplitFunction --> DeployMod["mod_deploy\n(Runtime Execution)"]
        
        BuildMod --> B1["clip_transform_params"]
        BuildMod --> B2["unet_transform_params"]
        BuildMod --> B3["vae_transform_params"]
        
        DeployMod --> D1["clip"]
        DeployMod --> D2["unet"]
        DeployMod --> D3["vae"]
        DeployMod --> D4["scheduler functions"]
        DeployMod --> D5["utility functions"]
    end
```

The split is implemented in [web_stable_diffusion/utils.py:61-83](), which separates functions based on their purpose and applies dead code elimination to each module.

Sources: [walkthrough.ipynb:747-798](), [web_stable_diffusion/utils.py:61-83]()

## Parameter Transformation and Storage

The transformed parameters are computed during the build phase and saved in an optimized format for deployment.

### Parameter Transformation Process

```mermaid
flowchart LR
    subgraph "Parameter Transformation Pipeline"
        A["Original Parameters"] --> B["Execute transform_params Functions"]
        B --> C["Transformed Parameters"]
        C --> D["Parameter Sharding"]
        D --> E["Compressed Storage"]
    end
```

The parameter transformation executes the lifted computation functions:

```python
new_params = utils.transform_params(mod_transform, params)
utils.save_params(new_params, artifact_path="dist")
```

This creates optimized parameters in `dist/params/ndarray-cache.json` and `dist/params/ndarray-cache-b16.json` (brain floating point format).

Sources: [walkthrough.ipynb:829-837](), [web_stable_diffusion/utils.py:86-106]()

## Memory Planning and Optimization

Several additional techniques are used to optimize memory usage:

### 1. Precomputation of Scheduler Constants

Diffusion schedulers require constants for each denoising step. These are precomputed during build:

```python
trace.compute_save_scheduler_consts(artifact_path="dist")
```

This eliminates runtime computation of these constants, saving memory and improving performance.

### 2. Kernel Fusion Optimization

The default TVM optimization pipeline includes kernel fusion to reduce memory usage:

```python
mod = relax.pipeline.get_pipeline()(mod)
```

Kernel fusion combines multiple operations into a single kernel, reducing intermediate memory allocations.

### 3. Dead Code Elimination

After optimizations, unused elements are removed from the IRModule:

```python
mod = relax.transform.DeadCodeElimination(entry_funcs)(mod)
```

This ensures the final module contains only necessary functions.

Sources: [walkthrough.ipynb:632-633](), [walkthrough.ipynb:669-677]()

## WebGPU Memory Management Optimizations

WebGPU presents specific memory management challenges and opportunities for optimization:

```mermaid
flowchart TD
    subgraph "WebGPU Memory Optimization"
        MemAlloc["Memory Allocation Strategy"]
        BufferReuse["Buffer Reuse"]
        TensorLayout["Optimized Tensor Layout"]
        MemTransfer["Minimized Host-Device Transfers"]
    end
    
    MemAlloc --> Runtime["Efficient WebGPU Execution"]
    BufferReuse --> Runtime
    TensorLayout --> Runtime
    MemTransfer --> Runtime
```

The WebGPU backend incorporates memory planning optimizations to:

1. Reuse memory buffers across operations
2. Minimize host-device transfers
3. Optimize tensor layout for WebGPU execution

These optimizations are critical for staying within WebGPU memory limits while maintaining performance.

Sources: [walkthrough.ipynb:126-142]()

## Build vs. Runtime Memory Optimization

The overall memory optimization strategy can be summarized as "build-time heavy, runtime light," shifting as much computation as possible to the build phase:

```mermaid
flowchart LR
    subgraph "Build Time (Python)"
        PyTorchModel["PyTorch Model"] --> IRImport["TVM IRModule Import"]
        IRImport --> ParamSeparation["Parameter Separation"]
        ParamSeparation --> CompLifting["Computation Lifting"]
        CompLifting --> ParamTransform["Parameter Transformation"]
        ParamTransform --> Constants["Scheduler Constants Computation"]
        Constants --> WebAssembly["WebAssembly Compilation"]
    end
    
    subgraph "Runtime (JavaScript)"
        ParamLoading["Parameter Loading"] --> WebGPUExecution["WebGPU Execution"]
        PrecomputedConstants["Precomputed Constants"] --> WebGPUExecution
        OptimizedGraph["Optimized Computation Graph"] --> WebGPUExecution
    end
    
    WebAssembly --> OptimizedGraph
    ParamTransform --> ParamLoading
    Constants --> PrecomputedConstants
```

This approach minimizes the runtime memory footprint and computational requirements, enabling Stable Diffusion to run within browser memory constraints.

Sources: [walkthrough.ipynb:122-129]()

## Memory Usage in the Pipeline

The stable diffusion pipeline has different memory requirements across its components:

| Component | Memory Intensive? | Optimization Technique |
|-----------|-------------------|------------------------|
| CLIP Text Encoder | Moderate | Parameter transformation, single forward pass |
| UNet Denoiser | Very High | Parameter transformation, memory-efficient scheduler |
| VAE Decoder | High | Parameter transformation, optimized decode process |
| Scheduler | Low | Precomputed constants |

The UNet denoiser is the most memory-intensive component, requiring multiple iterations during the denoising process. Special attention is given to optimizing its memory usage.

Sources: [walkthrough.ipynb:92-107]()

## Practical Impact of Memory Optimizations

These memory optimization techniques enable Web Stable Diffusion to:

1. Run with a significantly reduced memory footprint
2. Operate within browser memory constraints
3. Minimize network transfer size for model weights
4. Execute efficiently on consumer hardware via WebGPU
5. Provide interactive generation speeds with optimized memory usage

Without these optimizations, running Stable Diffusion in a web browser would be impractical due to memory limitations.

Sources: [walkthrough.ipynb:7-9]()