# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive technical overview of the FramePack system, a next-frame prediction video generation framework that enables progressive video generation using large-scale diffusion models on consumer hardware. This page covers the fundamental concepts, system architecture, and key innovations that make FramePack distinct from traditional video diffusion approaches.

For detailed installation procedures, see [Installation & Setup](#3). For usage instructions and parameter configuration, see [Usage Guide](#4). For technical implementation details of individual components, see [Core Components](#5).

## System Purpose

FramePack is a desktop software implementation of a next-frame-section prediction neural network that generates videos progressively by predicting subsequent frame sections rather than entire video sequences at once. The system addresses the fundamental memory and computational limitations of traditional video diffusion models by implementing constant context compression and sophisticated memory management techniques.

**Sources:** [README.md:11-19]()

## Core Innovation: Next-Frame-Section Prediction

Unlike traditional video diffusion models that process entire video sequences, FramePack employs a next-frame-section prediction approach where video generation occurs progressively in sections. The system compresses input frame contexts to a constant length, ensuring that generation workload remains invariant to total video length.

This architectural choice enables:
- **Constant Memory Usage**: Memory consumption remains stable regardless of video duration
- **Progressive Generation**: Users receive immediate visual feedback as frames are generated sequentially  
- **Large Model Support**: 13B parameter models can run on consumer GPUs with as little as 6GB VRAM
- **Scalable Training**: Batch sizes similar to image diffusion training become feasible

The system can generate 60-second videos (1800 frames at 30fps) using 13B models on laptop GPUs, making it "video diffusion, but feels like image diffusion."

**Sources:** [README.md:11-19](), [README.md:41]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "User Interface Layer"
        GradioMain["demo_gradio.py<br/>Main Gradio Interface"]
        GradioF1["demo_gradio_f1.py<br/>FramePack-F1 Interface"]
    end
    
    subgraph "Core Generation Engine"
        Engine["FramePack Engine<br/>Progressive Video Generation"]
        Pipeline["K-Diffusion Pipeline<br/>sample_hunyuan integration"]
        Memory["DynamicSwapInstaller<br/>Memory Management System"]
    end
    
    subgraph "AI Model Stack"
        Transformer["HunyuanVideoTransformer3D<br/>13B Parameter Model"]
        TextEnc["Text Encoders<br/>LLaMA + CLIP"]
        ImageEnc["SiglipVision<br/>Image Encoder"]
        VAE["HunyuanVideo VAE<br/>Latent Space Codec"]
    end
    
    subgraph "Optimization Systems"
        TeaCache["TeaCache<br/>Skip Redundant Computation"]
        Attention["Attention Backends<br/>Flash/Sage/PyTorch/xformers"]
        Quantization["Mixed Precision<br/>FP16/BF16 Support"]
    end
    
    subgraph "Infrastructure"
        HuggingFace["HuggingFace Integration<br/>Model Downloads"]
        Utils["Utility Functions<br/>Image/Video Processing"]
        Threading["AsyncStream<br/>Threading Management"]
    end
    
    GradioMain --> Engine
    GradioF1 --> Engine
    Engine --> Pipeline
    Engine --> Memory
    Pipeline --> Transformer
    Pipeline --> TextEnc
    Pipeline --> ImageEnc
    Pipeline --> VAE
    
    Transformer --> TeaCache
    Transformer --> Attention
    Engine --> Quantization
    Engine --> HuggingFace
    Engine --> Utils
    GradioMain --> Threading
```

**Sources:** [README.md:68-70](), [README.md:25](), [README.md:74-81]()

## Component Architecture Mapping

```mermaid
graph TB
    subgraph "File System Organization"
        DemoFiles["demo_gradio.py<br/>demo_gradio_f1.py"]
        Requirements["requirements.txt<br/>Dependency Management"]
        BatchFiles["run.bat / update.bat<br/>Windows Automation"]
    end
    
    subgraph "Model Management"
        ModelLoader["Model Loading System<br/>HunyuanVideo 13B"]
        SwapSystem["DynamicSwapInstaller<br/>CPU↔GPU Model Swapping"]
        HFDownload["Automatic Downloads<br/>>30GB from HuggingFace"]
    end
    
    subgraph "Generation Pipeline"
        NextFramePred["Next-Frame-Section Prediction"]
        ContextCompress["Constant Context Compression"]
        ProgressiveDiff["Progressive Diffusion Process"]
    end
    
    subgraph "Hardware Adaptation"
        MemoryMgmt["Memory Management<br/>6GB minimum requirement"]
        AttentionOpt["Attention Optimization<br/>PyTorch/Flash/Sage/xformers"]
        TeaCacheOpt["TeaCache System<br/>1.5s vs 2.5s per frame"]
    end
    
    DemoFiles --> ModelLoader
    Requirements --> SwapSystem
    BatchFiles --> HFDownload
    
    ModelLoader --> NextFramePred
    SwapSystem --> ContextCompress
    HFDownload --> ProgressiveDiff
    
    NextFramePred --> MemoryMgmt
    ContextCompress --> AttentionOpt
    ProgressiveDiff --> TeaCacheOpt
```

**Sources:** [README.md:49-81](), [README.md:59](), [README.md:43]()

## Performance Characteristics

FramePack's performance profile demonstrates the effectiveness of its optimization strategies:

| Hardware Configuration | Generation Speed | Memory Usage | Optimization Level |
|------------------------|------------------|--------------|-------------------|
| RTX 4090 Desktop | 1.5s/frame (TeaCache) | >60GB: All models on GPU | High VRAM Mode |
| RTX 4090 Desktop | 2.5s/frame (Full diffusion) | >60GB: All models on GPU | High VRAM Mode |
| RTX 3070Ti Laptop | 6-12s/frame (4x-8x slower) | ≤60GB: Dynamic loading | Low VRAM Mode |
| RTX 3060 Laptop | 6-12s/frame (4x-8x slower) | ≤60GB: Dynamic loading | Low VRAM Mode |

The system automatically adapts to available hardware resources, dynamically adjusting model loading strategies and optimization techniques based on detected VRAM capacity.

**Sources:** [README.md:43](), [README.md:41]()

## Memory Management Strategy

FramePack implements a sophisticated memory management system that enables large model execution on consumer hardware through several key mechanisms:

- **Constant Context Compression**: Input frame contexts are compressed to fixed length regardless of video duration
- **Dynamic Model Swapping**: `DynamicSwapInstaller` manages CPU↔GPU model transfers based on memory pressure
- **Progressive Section Processing**: Videos are generated in sections, maintaining constant memory footprint
- **Adaptive Loading**: High VRAM systems (>60GB) keep all models on GPU; lower VRAM systems use dynamic loading

This approach allows 13B parameter models to operate effectively on GPUs with as little as 6GB VRAM while generating videos up to 60 seconds in length.

**Sources:** [README.md:41](), [README.md:13](), [README.md:15]()

## Hardware Requirements

| Component | Specification | Notes |
|-----------|---------------|-------|
| GPU | RTX 30XX/40XX/50XX series | FP16 and BF16 support required |
| VRAM | Minimum 6GB | Supports 60-second video generation |
| Operating System | Windows or Linux | One-click Windows package available |
| Storage | >30GB free space | For automatic model downloads |
| Memory | System RAM varies | Depends on dynamic swapping usage |

The system has not been tested on GTX 10XX/20XX series GPUs due to precision support limitations.

**Sources:** [README.md:35-41](), [README.md:59]()

## User Experience Design

FramePack prioritizes immediate visual feedback through its progressive generation approach. Users upload an input image and text prompt, then observe real-time generation progress with latent previews for each section. The system displays progress bars for individual sections and provides immediate visual feedback as frames are generated, distinguishing it from traditional batch processing video generation systems.

The Gradio-based interface supports standard web server parameters including `--share`, `--port`, and `--server` for flexible deployment configurations.

**Sources:** [README.md:45](), [README.md:72](), [README.md:84-95]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the key features of FramePack that enable efficient next-frame prediction video generation on consumer hardware. These features address the core challenges of video diffusion models: memory requirements, generation speed, and user experience.

For installation procedures, see [Installation & Setup](#3). For detailed usage instructions, see [Usage Guide](#4). For technical implementation details, see [Core Components](#5).

## Progressive Video Generation Architecture

FramePack's core innovation is its progressive generation approach using next-frame-section prediction. Unlike traditional video diffusion models that generate entire videos at once, FramePack generates videos in sections, providing constant memory usage regardless of video length.

### Next-Frame-Section Prediction

The system implements a next-frame-section prediction neural network structure that generates videos progressively by predicting subsequent frame sections rather than individual frames or entire videos.

**Key Benefits:**
- **Constant Memory Usage**: Memory requirements remain fixed regardless of video length
- **Real-time Feedback**: Users see generation progress as each section completes
- **Scalable Generation**: Can generate 1-minute videos (1800 frames) with same memory as short clips
- **Training Efficiency**: Enables large batch sizes similar to image diffusion training

```mermaid
graph TB
    subgraph "Traditional Video Diffusion"
        A["Input Image"] --> B["Full Video Generation<br/>(All frames at once)"]
        B --> C["Complete Video Output<br/>(High memory usage)"]
    end
    
    subgraph "FramePack Progressive Generation"
        D["Input Image"] --> E["Section 1 Generation<br/>(First frame section)"]
        E --> F["Section 2 Generation<br/>(Next frame section)"]
        F --> G["Section N Generation<br/>(Continue until target length)"]
        G --> H["Progressive Video Output<br/>(Constant memory usage)"]
        
        E --> I["Real-time Preview<br/>(Latent visualization)"]
        F --> I
        G --> I
    end
    
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:11-19]()

### Context Compression System

FramePack implements a constant context length compression technique that maintains fixed memory usage regardless of input video length.

**Technical Implementation:**
- Compresses accumulated frame context to constant length
- Maintains temporal coherence across sections
- Enables processing of very large frame sequences
- Supports generation workload invariant to video length

```mermaid
graph LR
    subgraph "Context Compression Pipeline"
        A["Previous Frames<br/>(Variable length)"] --> B["Context Compression<br/>(Constant length output)"]
        B --> C["Current Section Input<br/>(Fixed size)"]
        C --> D["Next Section Generation<br/>(HunyuanVideoTransformer3D)"]
        D --> E["New Frame Section<br/>(Added to context)"]
        E --> A
    end
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:13]()

## Performance Optimization Features

### TeaCache Optimization System

FramePack includes a TeaCache optimization system that significantly reduces generation time by skipping redundant computations when frame changes are below a threshold.

**Performance Impact:**
- **Speed Improvement**: ~1.5 seconds/frame vs 2.5 seconds/frame (unoptimized)
- **Quality Trade-off**: May slightly impact generation quality
- **Selective Usage**: Recommended for idea iteration, full diffusion for final quality

**Configuration Options:**
- Toggle on/off through Gradio interface
- Automatic threshold detection
- Hardware-adaptive performance scaling

```mermaid
graph TD
    subgraph "TeaCache Decision Flow"
        A["Current Frame Generation Request"] --> B["Calculate Frame Difference<br/>(vs previous frame)"]
        B --> C{"Difference < Threshold?"}
        C -->|Yes| D["Skip Computation<br/>(Use cached result)"]
        C -->|No| E["Full Diffusion Process<br/>(Generate new frame)"]
        D --> F["Frame Output<br/>(~1.5s generation time)"]
        E --> F
        E --> G["Update Cache<br/>(Store for future comparison)"]
    end
    
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:43](), [README.md:179-205]()

### Memory Management System

The system implements sophisticated memory management to run 13B parameter models on consumer hardware with as little as 6GB GPU memory.

**Memory Management Components:**
- **Dynamic Model Swapping**: `DynamicSwapInstaller` for CPU↔GPU model transfer
- **Progressive Loading**: Models loaded/unloaded based on current generation phase
- **Adaptive Allocation**: Automatic detection of available GPU memory
- **Precision Optimization**: Mixed precision support (FP16/BF16)

**Hardware Scaling:**
- **High VRAM Mode**: >60GB GPU memory - all models remain on GPU
- **Standard Mode**: 6-60GB GPU memory - dynamic model swapping
- **Laptop Mode**: Minimum 6GB - 4x-8x slower but functional

```mermaid
graph TB
    subgraph "Memory Management Architecture"
        A["GPU Memory Detection<br/>(Available VRAM)"] --> B{"Memory >= 60GB?"}
        B -->|Yes| C["High VRAM Mode<br/>(All models on GPU)"]
        B -->|No| D["Dynamic Swap Mode<br/>(CPU↔GPU transfer)"]
        
        D --> E["DynamicSwapInstaller<br/>(Memory manager)"]
        E --> F["Model Loading<br/>(As needed)"]
        E --> G["Model Unloading<br/>(When not needed)"]
        
        C --> H["Optimal Performance<br/>(No swap overhead)"]
        F --> I["Functional Performance<br/>(Swap overhead)"]
        G --> I
    end
    
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:39-43]()

### Multiple Attention Backend Support

FramePack supports multiple attention computation backends for optimal performance across different hardware configurations.

**Supported Backends:**
- **PyTorch Attention**: Default implementation, universally compatible
- **Flash Attention**: Optimized for modern GPUs
- **Sage Attention**: Advanced optimization with minimal quality impact
- **xFormers**: Memory-efficient attention implementation

**Backend Selection:**
- Automatic fallback to PyTorch if specialized backends unavailable
- Optional installation of optimized backends
- Performance/quality trade-offs documented for each backend

Sources: [README.md:74-81]()

## User Experience Features

### Real-Time Visual Feedback

FramePack provides immediate visual feedback during generation, distinguishing it from traditional video diffusion workflows.

**Feedback Components:**
- **Progressive Preview**: Each section displayed as it completes
- **Latent Visualization**: Preview of upcoming sections during generation
- **Progress Tracking**: Section-by-section progress bars
- **Generation Status**: Real-time generation speed and timing information

```mermaid
graph LR
    subgraph "Real-Time Feedback System"
        A["Generation Start"] --> B["Section 1 Processing<br/>(Progress bar + latent preview)"]
        B --> C["Section 1 Complete<br/>(Video preview update)"]
        C --> D["Section 2 Processing<br/>(Updated progress + latent)"]
        D --> E["Section 2 Complete<br/>(Extended video preview)"]
        E --> F["Continue until target length<br/>(Real-time feedback loop)"]
    end
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:45](), [README.md:90-94]()

### Gradio Web Interface

The system includes a comprehensive Gradio-based web interface for easy interaction and parameter control.

**Interface Components:**
- **Image Upload**: Drag-and-drop image input
- **Prompt Controls**: Text input for positive/negative prompts
- **Parameter Configuration**: Generation settings and optimization toggles
- **Real-Time Preview**: Video output and latent previews
- **Progress Monitoring**: Generation status and timing information

**Key Interface Files:**
- `demo_gradio.py`: Main Gradio interface implementation
- `demo_gradio_f1.py`: FramePack-F1 specialized interface

Sources: [README.md:84-94]()

## Hardware Compatibility Features

### Consumer Hardware Optimization

FramePack is specifically designed to run large-scale video generation models on consumer hardware, making advanced video generation accessible to a broader audience.

**Hardware Requirements:**
- **Minimum GPU**: 6GB VRAM (RTX 30XX/40XX/50XX series)
- **Supported OS**: Windows and Linux
- **Memory Scaling**: Automatic adaptation to available hardware
- **Laptop Support**: Functional on laptop GPUs with performance scaling

**Performance Characteristics:**
| Hardware Type | Performance | Memory Usage | Generation Speed |
|---------------|-------------|--------------|------------------|
| RTX 4090 Desktop | Optimal | 6GB+ | 1.5-2.5s/frame |
| RTX 3070Ti Laptop | 4x slower | 6GB+ | 6-10s/frame |
| RTX 3060 Laptop | 8x slower | 6GB+ | 12-20s/frame |

```mermaid
graph TB
    subgraph "Hardware Adaptation System"
        A["Hardware Detection<br/>(GPU model, VRAM, compute capability)"] --> B["Performance Profile Selection<br/>(Desktop vs Laptop optimization)"]
        B --> C["Memory Strategy<br/>(High/Standard/Low VRAM modes)"]
        C --> D["Attention Backend<br/>(PyTorch/Flash/Sage selection)"]
        D --> E["Generation Parameters<br/>(Batch size, precision, swap frequency)"]
        
        E --> F["Optimal Performance<br/>(Hardware-specific configuration)"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:37-43]()

### One-Click Installation

FramePack provides streamlined installation options to reduce setup complexity.

**Windows Installation:**
- Pre-compiled package with CUDA 12.6 + PyTorch 2.6
- Automatic dependency resolution
- Update mechanism via `update.bat`
- Launch via `run.bat`

**Linux Installation:**
- Standard pip-based installation
- Requirements file for dependency management
- Support for custom Python environments
- Optional attention backend installation

**Automatic Model Management:**
- HuggingFace integration for model downloads
- >30GB automatic model acquisition
- Authentication support via `HF_TOKEN`
- Model caching and version management

Sources: [README.md:49-80]()

## Feature Integration Overview

All features work together to create a unified video generation system that balances performance, quality, and accessibility.

```mermaid
graph TB
    subgraph "Core Architecture"
        A["Progressive Generation<br/>(Next-frame-section prediction)"]
        B["Context Compression<br/>(Constant memory usage)"]
    end
    
    subgraph "Performance Optimization"
        C["TeaCache<br/>(Skip redundant computation)"]
        D["Memory Management<br/>(Dynamic model swapping)"]
        E["Multi-Backend Attention<br/>(Hardware optimization)"]
    end
    
    subgraph "User Experience"
        F["Real-Time Feedback<br/>(Progressive previews)"]
        G["Gradio Interface<br/>(Web-based control)"]
    end
    
    subgraph "Hardware Compatibility"
        H["Consumer GPU Support<br/>(6GB minimum)"]
        I["One-Click Installation<br/>(Simplified setup)"]
    end
    
    A --> C
    B --> D
    A --> F
    B --> F
    C --> G
    D --> G
    E --> G
    F --> G
    
    H --> D
    H --> E
    I --> G
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:11-19](), [README.md:31-43](), [README.md:84-94]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document specifies the hardware, software, and system requirements needed to run FramePack effectively. It covers minimum specifications, recommended configurations, and platform compatibility for the next-frame prediction video generation system.

For installation procedures, see [Installation & Setup](#3). For performance optimization strategies, see [Performance Optimization](#4.4).

## Hardware Requirements

### GPU Compatibility

FramePack requires specific NVIDIA GPU architectures with modern precision support:

| GPU Series | Support Status | Notes |
|------------|----------------|-------|
| RTX 50XX | ✅ Supported | Latest generation, optimal performance |
| RTX 40XX | ✅ Supported | Recommended for desktop use |
| RTX 30XX | ✅ Supported | Minimum supported generation |
| GTX 20XX | ⚠️ Untested | May work but not verified |
| GTX 10XX | ❌ Not supported | Lacks required precision formats |

**Critical Requirements:**
- Must support both `fp16` and `bf16` precision formats
- Minimum 6GB VRAM for basic operation
- CUDA compute capability 6.1 or higher

### Memory Requirements

```mermaid
graph TD
    subgraph "Memory Architecture"
        A[HunyuanVideoTransformer3D] --> B["13B Parameters"]
        B --> C["GPU Memory Usage"]
        C --> D["6GB Minimum"]
        C --> E["60GB+ High-End Mode"]
        
        F[DynamicSwapInstaller] --> G["CPU-GPU Swapping"]
        G --> H["Low VRAM Optimization"]
        
        I[VAE] --> J["Additional Memory"]
        K[TextEncoders] --> J
        L[ImageEncoder] --> J
    end
    
    D --> M["Laptop Compatible"]
    E --> N["All Models on GPU"]
    H --> O["Progressive Loading"]
```

**Memory Specifications:**

| Configuration | GPU VRAM | System RAM | Use Case |
|---------------|----------|------------|----------|
| Minimum | 6GB | 16GB | Basic generation, laptop use |
| Recommended | 12GB+ | 32GB+ | Smooth desktop experience |
| High-end | 60GB+ | 64GB+ | All models resident on GPU |

Sources: [README.md:29-43]()

## Software Dependencies

### Core Dependencies

The system requires specific versions of key machine learning libraries:

```mermaid
graph TB
    subgraph "Core ML Stack"
        A[torch] --> B["PyTorch 2.6+"]
        B --> C["CUDA 12.6 Support"]
        
        D[transformers] --> E["4.46.2"]
        E --> F["HuggingFace Models"]
        
        G[diffusers] --> H["0.33.1"]
        H --> I["K-Diffusion Pipeline"]
    end
    
    subgraph "UI Framework"
        J[gradio] --> K["5.23.0"]
        K --> L["Web Interface"]
        L --> M[demo_gradio.py]
    end
    
    subgraph "Media Processing"
        N[av] --> O["Video Encoding"]
        P[pillow] --> Q["Image Processing"]
        R[opencv-contrib-python] --> S["Computer Vision"]
    end
    
    subgraph "Numerical Computing"
        T[numpy] --> U["1.26.2"]
        V[scipy] --> W["1.12.0"]
        X[torchsde] --> Y["Stochastic Differential Equations"]
    end
```

**Required Packages:**

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | Latest | Core tensor operations |
| `transformers` | 4.46.2 | Model loading and inference |
| `diffusers` | 0.33.1 | Diffusion pipeline |
| `gradio` | 5.23.0 | Web interface |
| `accelerate` | 1.6.0 | Distributed training support |

Sources: [requirements.txt:1-16]()

### Optional Optimization Libraries

FramePack supports multiple attention backends for performance optimization:

```mermaid
graph LR
    subgraph "Attention Backends"
        A[PyTorchAttention] --> B["Default Backend"]
        C[FlashAttention] --> D["Memory Efficient"]
        E[SageAttention] --> F["High Performance"] 
        G[xformers] --> H["Facebook Research"]
    end
    
    subgraph "Installation Commands"
        I["pip install sageattention==1.0.6"]
        J["pip install flash-attn"]
        K["pip install xformers"]
    end
    
    F --> I
    D --> J
    H --> K
```

**Performance Impact:**
- Default PyTorch attention: Baseline performance
- Flash attention: ~20% memory reduction
- Sage attention: ~15% speed improvement with minimal quality impact
- xformers: Cross-platform compatibility

Sources: [README.md:74-81]()

## Operating System Support

### Platform Compatibility

| OS | Support Level | Installation Method |
|----|--------------|--------------------|
| Windows 10/11 | ✅ Full Support | One-click package |
| Linux (Ubuntu/Debian) | ✅ Full Support | Manual pip install |
| macOS | ❌ Not Supported | No CUDA support |

### Windows Installation Requirements

```mermaid
graph TD
    A[framepack_cu126_torch26.7z] --> B["One-Click Package"]
    B --> C[update.bat]
    B --> D[run.bat]
    
    C --> E["Update Dependencies"]
    D --> F["Launch Application"]
    
    G["HuggingFace Models"] --> H[">30GB Download"]
    H --> I["Automatic on First Run"]
    
    F --> I
```

**Windows Package Contents:**
- Pre-configured Python 3.10 environment
- CUDA 12.6 runtime
- PyTorch 2.6 with CUDA support
- All required dependencies

### Linux Installation Requirements

**System Prerequisites:**
- Python 3.10 (recommended for independent environment)
- CUDA 12.6 toolkit
- Git for repository cloning
- Sufficient disk space (>50GB recommended)

**Manual Installation Steps:**
1. Install PyTorch with CUDA support: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126`
2. Install dependencies: `pip install -r requirements.txt`
3. Launch interface: `python demo_gradio.py`

Sources: [README.md:49-78]()

## Performance Characteristics

### Generation Speed Benchmarks

| Hardware | Speed (seconds/frame) | Optimization |
|----------|----------------------|--------------|
| RTX 4090 Desktop | 1.5s | TeaCache enabled |
| RTX 4090 Desktop | 2.5s | Full diffusion |
| RTX 3070Ti Laptop | 6-12s | TeaCache enabled |
| RTX 3060 Laptop | 10-20s | Full diffusion |

### Memory Usage Patterns

```mermaid
graph TB
    subgraph "Memory Scaling"
        A["Video Length"] --> B["Constant Memory"]
        B --> C["Context Compression"]
        
        D["1 minute (1800 frames)"] --> E["6GB VRAM"]
        F["5 minutes (9000 frames)"] --> E
        G["10 minutes (18000 frames)"] --> E
    end
    
    subgraph "Memory Optimization"
        H[DynamicSwapInstaller] --> I["Model Swapping"]
        I --> J["CPU ↔ GPU Transfer"]
        
        K[TeaCache] --> L["Skip Redundant Computation"]
        L --> M["~40% Speed Improvement"]
    end
```

**Key Performance Features:**
- Constant memory usage regardless of video length
- Progressive generation with visual feedback
- Real-time latent previews during generation
- Adaptive performance based on available hardware

Sources: [README.md:41-45](), [README.md:94-95]()

## Authentication and Network Requirements

### HuggingFace Integration

```mermaid
graph LR
    subgraph "Model Downloads"
        A[HuggingFace Hub] --> B[">30GB Models"]
        B --> C["Automatic Download"]
        
        D[HF_TOKEN] --> E["Authentication"]
        E --> F["Gated Model Access"]
    end
    
    subgraph "Network Requirements"
        G["Stable Internet"] --> H["Initial Setup"]
        I["Bandwidth"] --> J["~5-10 Mbps recommended"]
    end
    
    C --> G
    F --> G
```

**Authentication Setup:**
- Optional `HF_TOKEN` environment variable
- Required for accessing gated models
- Automatic fallback to public models when unavailable

**Network Requirements:**
- Stable internet connection for initial model downloads
- ~30GB total download size
- Resumable downloads supported

Sources: [README.md:59]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This page provides a comprehensive overview of FramePack's system architecture, explaining the core components, data flow, and key innovations. The architecture is designed to enable efficient video generation with constant memory usage regardless of output video length, a key innovation that distinguishes FramePack from other video generation systems.

For details on installing and setting up FramePack, see [Installation & Setup](#3). For usage guidelines, refer to [Usage Guide](#4).

## System Components Overview

FramePack implements a layered architecture with the core `HunyuanVideoTransformer3DModelPacked` transformer handling next-frame-section prediction. The system is designed around progressive video generation with constant context compression to maintain memory efficiency regardless of video length.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        GradioUI[demo_gradio.py]
        F1UI[demo_gradio_f1.py]
    end
    
    subgraph "Core FramePack Engine"
        Engine[FramePack Engine]
        Memory[DynamicSwapInstaller]
        Pipeline[sample_hunyuan]
    end
    
    subgraph "AI Models & Processing"
        Transformer[HunyuanVideoTransformer3DModelPacked]
        TextEnc[LlamaModel + CLIPTextModel]
        ImgEnc[SiglipVisionModel]
        VAE[AutoencoderKLHunyuanVideo]
    end
    
    subgraph "Optimization Systems"
        TeaCache[TeaCache Optimization]
        Attention[Flash/Sage/PyTorch Attention]
        Quant[Mixed Precision Support]
    end
    
    subgraph "Infrastructure"
        HF[HuggingFace Integration]
        Utils[Utility Functions]
        Threading[AsyncStream]
    end
    
    GradioUI --> Engine
    F1UI --> Engine
    Engine --> Memory
    Engine --> Pipeline
    Pipeline --> Transformer
    Pipeline --> TextEnc
    Pipeline --> ImgEnc
    Pipeline --> VAE
    
    Transformer --> TeaCache
    Transformer --> Attention
    Engine --> Quant
    
    Engine --> HF
    Engine --> Utils
    GradioUI --> Threading
    F1UI --> Threading
```

Sources: [README.md:1-50](), [diffusers_helper/models/hunyuan_video_packed.py:727-804]()

The diagram above illustrates the main components of FramePack:

1. **Gradio Web Interface**: Provides user interaction for uploading images, entering prompts, and configuring generation parameters.
2. **Demo Orchestrator**: Manages the overall generation process, including model loading and memory management.
3. **Model Loader**: Handles loading pre-trained models from Hugging Face.
4. **Pre-trained Models**: Includes text encoders, VAE, image encoder, and the video transformer.
5. **Video Generation Pipeline**: Coordinates the generation process using the FramePack architecture.
6. **Helper Systems**: Provide auxiliary functionality like Hugging Face authentication, utility functions, image bucket system, TeaCache optimization, and memory management.

The architecture is implemented to work efficiently across different hardware configurations, with special optimizations for low-VRAM environments.

## Core Models and Their Functions

FramePack integrates multiple specialized models through the `HunyuanVideoTransformer3DModelPacked` architecture. Each model handles specific aspects of the video generation pipeline:

| Model Component | Implementation Class | Primary Function | Code Location |
|----------------|---------------------|------------------|---------------|
| **Video Transformer** | `HunyuanVideoTransformer3DModelPacked` | Next-frame-section prediction with context compression | [diffusers_helper/models/hunyuan_video_packed.py:727-1036]() |
| **Text Encoder 1** | `LlamaModel` | Encodes prompts into Llama embeddings | Loaded from `hunyuanvideo-community/HunyuanVideo` |
| **Text Encoder 2** | `CLIPTextModel` | Encodes prompts into CLIP embeddings | Loaded from `hunyuanvideo-community/HunyuanVideo` |
| **VAE** | `AutoencoderKLHunyuanVideo` | Latent space encoding/decoding | Loaded from `hunyuanvideo-community/HunyuanVideo` |
| **Image Encoder** | `SiglipVisionModel` | Visual context encoding | Loaded from `lllyasviel/flux_redux_bfl` |

### Core Transformer Architecture

The `HunyuanVideoTransformer3DModelPacked` implements several key innovations:

```mermaid
graph TD
    Input[Input] --> PatchEmbed[HunyuanVideoPatchEmbed]
    PatchEmbed --> ContextEmbed[HunyuanVideoTokenRefiner]
    ContextEmbed --> TimeEmbed[CombinedTimestepGuidanceTextProjEmbeddings]
    
    subgraph "Dual Stream Processing"
        DualBlocks[HunyuanVideoTransformerBlock]
        DualBlocks --> Attention1[HunyuanAttnProcessorFlashAttnDouble]
    end
    
    subgraph "Single Stream Processing"
        SingleBlocks[HunyuanVideoSingleTransformerBlock]
        SingleBlocks --> Attention2[HunyuanAttnProcessorFlashAttnSingle]
    end
    
    TimeEmbed --> DualBlocks
    DualBlocks --> SingleBlocks
    SingleBlocks --> NormOut[AdaLayerNormContinuous]
    NormOut --> ProjOut[proj_out]
    ProjOut --> Output[Output]
    
    subgraph "Optimization Components"
        TeaCacheOpt[TeaCache System]
        RoPE[HunyuanVideoRotaryPosEmbed]
        CleanEmbed[HunyuanVideoPatchEmbedForCleanLatents]
    end
    
    TeaCacheOpt -.-> DualBlocks
    TeaCacheOpt -.-> SingleBlocks
    RoPE -.-> Attention1
    RoPE -.-> Attention2
    CleanEmbed -.-> PatchEmbed
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:727-804](), [diffusers_helper/models/hunyuan_video_packed.py:534-605](), [diffusers_helper/models/hunyuan_video_packed.py:608-681]()

## Generation Pipeline

The video generation process in FramePack follows a sequential pipeline that progressively creates video frames:

```mermaid
flowchart LR
    Input["Input Image + Text Prompt"] --> Encoding["Encoding"]
    
    subgraph "Encoding"
        IMG["image_encoder (SiglipVisionModel)"] --> LatentImage["Image Embeddings"]
        TXT1["text_encoder (LlamaModel)"] --> TextEmbeddings1["Llama Embeddings"]
        TXT2["text_encoder_2 (CLIPTextModel)"] --> TextEmbeddings2["CLIP Embeddings"]
        InpImg["Input Image"] --> VAEEnc["vae_encode()"]
        VAEEnc --> StartLatent["start_latent"]
    end
    
    subgraph "FramePack Generation"
        StartLatent --> FirstFrame["First Frame"]
        TextEmbeddings1 --> NextFramePredictor["sample_hunyuan()"]
        TextEmbeddings2 --> NextFramePredictor
        LatentImage --> NextFramePredictor
        FirstFrame --> NextFramePredictor
        NextFramePredictor --> LatentFrames["Generated Latent Frames"]
    end
    
    LatentFrames --> VAEDecode["vae_decode()"]
    VAEDecode --> PixelFrames["Pixel Space Frames"]
    PixelFrames --> MP4Encoding["save_bcthw_as_mp4()"]
    MP4Encoding --> FinalVideo["Final Video"]
    
    LatentPreview["Latent Preview"] -.-> NextFramePredictor
    LatentPreview -.-> UI["User Interface"]
```

Sources: [demo_gradio.py:120-134](), [demo_gradio.py:140-165](), [demo_gradio.py:241-270](), [demo_gradio.py:284-301]()

The generation pipeline consists of these key steps:

1. **Encoding**: The input image and text prompt are encoded using specialized encoders:
   - The input image is encoded by the VAE to obtain the starting latent representation
   - The text prompt is encoded by both LlamaModel and CLIPTextModel
   - The input image is also encoded by SiglipVisionModel to obtain visual context

2. **Next-Frame-Section Prediction**: The core of FramePack's innovation, where the transformer model generates the next section of frames based on the previous frames and text guidance.

3. **Progressive Generation**: The system generates video frames section by section, maintaining a history of generated frames to provide context for subsequent sections.

4. **Decoding and Output**: The generated latent frames are decoded through the VAE and encoded as an MP4 file for display to the user.

## Memory Management System

FramePack implements a sophisticated memory management architecture that adapts to available GPU memory, enabling operation from 6GB consumer GPUs to 60GB+ workstation cards. The system uses the `DynamicSwapInstaller` pattern for intelligent model loading/unloading.

### Memory Architecture

```mermaid
flowchart TD
    MemInit[Memory Initialization] --> VRAMCheck{VRAM Detection}
    
    VRAMCheck -->|">60GB"| HighMode[High VRAM Mode]
    VRAMCheck -->|"≤60GB"| LowMode[Low VRAM Mode]
    
    subgraph "High VRAM Strategy"
        HighMode --> LoadAll[Load All Models to GPU]
        LoadAll --> KeepResident[Keep Models GPU-Resident]
        KeepResident --> FastExecution[Fast Execution Path]
    end
    
    subgraph "Low VRAM Strategy"  
        LowMode --> DynamicSwap[DynamicSwapInstaller]
        DynamicSwap --> VAESlicing[vae.enable_slicing]
        DynamicSwap --> VAETiling[vae.enable_tiling]
        
        VAESlicing --> SeqLoad[Sequential Model Loading]
        VAETiling --> SeqLoad
        
        SeqLoad --> TextEncoders[load_model_as_complete - Text]
        TextEncoders --> ProcessText[encode_prompt_conds]
        ProcessText --> UnloadText[unload_complete_models - Text]
        
        UnloadText --> VAELoad[load_model_as_complete - VAE]
        VAELoad --> EncodeImg[vae_encode]
        EncodeImg --> UnloadVAE1[unload_complete_models - VAE]
        
        UnloadVAE1 --> ImgEncLoad[load_model_as_complete - ImageEnc]
        ImgEncLoad --> ProcessVision[hf_clip_vision_encode]
        ProcessVision --> UnloadImgEnc[unload_complete_models - ImageEnc]
        
        UnloadImgEnc --> TransLoad[load_model_as_complete - Transformer]
        TransLoad --> SampleGen[sample_hunyuan]
        SampleGen --> UnloadTrans[unload_complete_models - Transformer]
        
        UnloadTrans --> VAELoad2[load_model_as_complete - VAE]
        VAELoad2 --> DecodeLatents[vae_decode]
        DecodeLatents --> UnloadVAE2[unload_complete_models - VAE]
    end
    
    FastExecution --> VideoOutput[MP4 Generation]
    UnloadVAE2 --> VideoOutput
```

### Progressive Generation Memory Pattern

The constant context compression mechanism maintains fixed memory usage:

```mermaid
graph LR
    subgraph "Traditional Approach"
        T1[Frame 1] --> T2[Frame 1-2]
        T2 --> T3[Frame 1-3]
        T3 --> T4[Frame 1-4]
        T4 --> TN[Frame 1-N]
        TMemory[Memory: O(N)]
    end
    
    subgraph "FramePack Approach"
        F1[Source Frame] --> FC1[Constant Context]
        FC1 --> FS1[Section 1]
        FS1 --> FC2[Constant Context]
        FC2 --> FS2[Section 2]
        FS2 --> FC3[Constant Context]
        FC3 --> FSN[Section N]
        FMemory[Memory: O(1)]
    end
```

Sources: [README.md:32-46](), [diffusers_helper/models/hunyuan_video_packed.py:794-830]()

FramePack detects available VRAM and automatically switches between two memory management strategies:

1. **High-VRAM Mode** (>60GB):
   - All models are loaded into GPU memory simultaneously
   - Maximum speed but requires high-end GPUs

2. **Low-VRAM Mode** (<60GB):
   - Dynamic model swapping using `DynamicSwapInstaller`
   - Models are loaded only when needed and unloaded afterward
   - VAE slicing and tiling for memory-efficient processing
   - Allows running on GPUs with as little as 6GB VRAM

The implementation uses the `unload_complete_models()` and `load_model_as_complete()` functions to manage model loading and unloading, ensuring that only the necessary models are in GPU memory at any given time.

## FramePack's Context Compression Mechanism

The cornerstone of FramePack's architecture is its innovative context compression mechanism, which enables the generation of videos of arbitrary length with constant memory usage:

```mermaid
graph TD
    subgraph "Traditional Video Diffusion Models"
        A["Source Frame"] --> B["Frame 2"]
        B --> C["Frame 3"]
        C --> D["Frame 4"]
        D --> E["Frame 5"]
        E --> F["..."]
        F --> G["Frame N"]
        
        H["VRAM usage increases with video length"]
    end
    
    subgraph "FramePack Architecture"
        I["Source Frame"] --> J["Context Compression"]
        J --> K["Constant-size Context"]
        K --> L["Next Frame Section 1"]
        
        M["Next Frame Section 1"] --> N["Context Compression"]
        N --> O["Constant-size Context"]
        O --> P["Next Frame Section 2"]
        
        Q["Next Frame Section 2"] --> R["Context Compression"]
        R --> S["Constant-size Context"]
        S --> T["Next Frame Section 3"]
        
        U["VRAM usage remains constant regardless of video length"]
    end
```

Sources: [demo_gradio.py:183-195](), [demo_gradio.py:206-212]()

FramePack's approach differs from traditional video diffusion models in several key ways:

1. **Section-based Processing**: Instead of generating frames sequentially, FramePack generates sections of frames (controlled by the `latent_window_size` parameter).

2. **Context Compression**: Previous frames are compressed into a constant-size context, represented by `history_latents` in the code.

3. **Padding and Indices**: The system uses sophisticated padding and indexing mechanisms to maintain context between sections, as shown in the code with `latent_padding_size` and various indices.

This approach allows FramePack to generate videos of arbitrary length while maintaining constant memory usage, making it possible to create minute-long videos even on consumer-grade GPUs.

## User Interaction and Workflow

The user interaction with FramePack follows a specific workflow, managed through the Gradio interface:

```mermaid
sequenceDiagram
    actor User
    participant UI as "Gradio UI"
    participant Process as "process() function"
    participant Worker as "worker() function"
    participant Models as "ML Models"
    
    User->>UI: Upload image
    User->>UI: Enter text prompt
    User->>UI: Configure parameters
    User->>UI: Click "Start Generation"
    
    UI->>Process: Call process() function
    Process->>Worker: Create AsyncStream
    Process->>Worker: Launch worker thread
    
    Worker->>Models: Load models if needed
    Worker->>Models: Encode input image & prompt
    
    loop For each video section
        Worker->>Models: Generate next section of frames
        Models-->>Worker: Return latent frames
        Worker->>Worker: Decode latent frames
        Worker->>UI: Update progress & preview
        UI-->>User: Show current progress
    end
    
    Worker->>Worker: Create final video file
    Worker-->>Process: Return video path
    Process-->>UI: Display completed video
    UI-->>User: Show final result
    
    alt User wants to stop early
        User->>UI: Click "End Generation"
        UI->>Worker: Send termination signal
        Worker->>Worker: Clean up resources
        Worker-->>Process: Return partial result
    end
```

Sources: [demo_gradio.py:318-347](), [demo_gradio.py:102-315]()

The workflow is implemented through two main functions:

1. **`process()`**: Handles user inputs from the Gradio interface, creates an `AsyncStream` for communication, and launches the worker function asynchronously.

2. **`worker()`**: Performs the actual video generation, encodes the input image and text, generates video sections, and provides progress updates to the user interface.

The system also provides a mechanism for users to terminate the generation process early, implemented through the `end_process()` function.

## TeaCache Optimization System

FramePack implements a sophisticated TeaCache system within `HunyuanVideoTransformer3DModelPacked` that provides computational skipping based on relative L1 distance thresholds. This optimization can reduce generation time from ~2.5s to ~1.5s per frame.

### TeaCache Implementation

```mermaid
flowchart TD
    InitCache[initialize_teacache] --> SetParams{Set Parameters}
    SetParams --> EnableFlag[enable_teacache = True]
    SetParams --> StepCount[num_steps = 25]
    SetParams --> Threshold[rel_l1_thresh = 0.15]
    
    EnableFlag --> ForwardPass[transformer.forward]
    
    subgraph "TeaCache Forward Logic"
        ForwardPass --> ModulatedInput[modulated_inp = norm1]
        ModulatedInput --> StepCheck{cnt == 0 or cnt == num_steps-1?}
        
        StepCheck -->|Yes| ForceCalc[should_calc = True]
        StepCheck -->|No| L1Calc[curr_rel_l1 = abs distance]
        
        L1Calc --> Accumulate[accumulated_rel_l1_distance += rescale_func]
        Accumulate --> ThreshCheck{distance >= rel_l1_thresh?}
        
        ThreshCheck -->|Yes| DoCalc[should_calc = True]
        ThreshCheck -->|No| SkipCalc[should_calc = False]
        
        ForceCalc --> FullCompute[Run Transformer Blocks]
        DoCalc --> FullCompute
        SkipCalc --> ReuseResult[hidden_states += previous_residual]
        
        FullCompute --> SaveResidual[previous_residual = delta]
        ReuseResult --> NextStep[Continue Generation]
        SaveResidual --> NextStep
    end
    
    NextStep --> IncrementCount[cnt += 1]
    IncrementCount --> ForwardPass
```

### TeaCache Configuration Parameters

| Parameter | Default | Function | Impact |
|-----------|---------|----------|---------|
| `enable_teacache` | `False` | Enables/disables system | Speed vs Quality trade-off |
| `num_steps` | `25` | Number of diffusion steps | Step counting for cache decisions |
| `rel_l1_thresh` | `0.15` | L1 distance threshold | Higher = more skipping, less quality |
| `teacache_rescale_func` | Polynomial | Rescaling function | Calibrates distance measurements |

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-996](), [README.md:142-207]()

The TeaCache optimization is controlled through a user-configurable checkbox in the Gradio interface. When enabled, it initializes the transformer's TeaCache system with the specified number of steps, which can provide approximately 40% faster generation speed at the cost of occasional quality degradation, particularly in fine details like hands and fingers.

## Memory Requirements and Performance

FramePack's architecture is designed to work efficiently across a wide range of hardware configurations:

| Configuration | VRAM Required | Performance |
|---------------|--------------|-------------|
| High-VRAM Mode | >60GB | Fastest (~1.5s/frame with TeaCache) |
| Low-VRAM Mode | 6GB-60GB | Variable speed depending on VRAM |
| TeaCache Enabled | Same as above | ~40% speedup, slight quality reduction |
| TeaCache Disabled | Same as above | Highest quality, standard speed |

Sources: [demo_gradio.py:43-46](), [README.md:32-37]()

The system automatically detects available VRAM and adjusts its memory management strategy accordingly. Even on a laptop GPU with 6GB VRAM, FramePack can generate minute-long videos at 30fps, though at a reduced speed compared to high-end GPUs.

## Attention Mechanisms and Backend Support

FramePack supports multiple attention backends for optimal performance across different hardware configurations. The system automatically detects and configures available attention implementations.

### Attention Backend Architecture

```mermaid
graph TD
    AttentionInit[Attention Initialization] --> BackendDetect[Detect Available Backends]
    
    BackendDetect --> NativeSDPCheck[torch.backends.cuda checks]
    BackendDetect --> XformersCheck[Import xformers.ops]
    BackendDetect --> FlashAttnCheck[Import flash_attn]
    BackendDetect --> SageAttnCheck[Import sageattention]
    
    subgraph "Backend Priority Order"
        Priority1[sageattn / sageattn_varlen]
        Priority2[flash_attn_func / flash_attn_varlen_func]
        Priority3[xformers_attn_func]
        Priority4[torch.nn.functional.scaled_dot_product_attention]
    end
    
    subgraph "Attention Processors"
        FlashDouble[HunyuanAttnProcessorFlashAttnDouble]
        FlashSingle[HunyuanAttnProcessorFlashAttnSingle]
        VarlenFunc[attn_varlen_func]
    end
    
    Priority1 --> VarlenFunc
    Priority2 --> VarlenFunc
    Priority3 --> VarlenFunc
    Priority4 --> VarlenFunc
    
    VarlenFunc --> FlashDouble
    VarlenFunc --> FlashSingle
    
    FlashDouble --> DualStreamAttn[Dual Stream Transformer Blocks]
    FlashSingle --> SingleStreamAttn[Single Stream Transformer Blocks]
```

### Supported Attention Backends

| Backend | Implementation | Performance | Hardware Requirements |
|---------|----------------|-------------|----------------------|
| **SageAttention** | `sageattn`, `sageattn_varlen` | Highest performance | Modern CUDA GPUs |
| **Flash Attention** | `flash_attn_func`, `flash_attn_varlen_func` | High performance | CUDA GPUs with compute capability 7.5+ |
| **xFormers** | `memory_efficient_attention` | Good performance | Most CUDA GPUs |
| **PyTorch Native** | `scaled_dot_product_attention` | Baseline performance | All PyTorch installations |

Sources: [diffusers_helper/models/hunyuan_video_packed.py:21-59](), [diffusers_helper/models/hunyuan_video_packed.py:108-141](), [diffusers_helper/models/hunyuan_video_packed.py:143-217]()

The system uses Hugging Face's model repositories to load the necessary pre-trained models. The models are cached locally in the `./hf_download` directory, set through the `HF_HOME` environment variable, to avoid redownloading models on subsequent runs.

The authentication is handled by the `login()` function from the `diffusers_helper.hf_login` module, which manages the credentials for accessing the Hugging Face model repositories.

## Summary

FramePack's architecture represents a significant innovation in video generation, enabling the creation of long videos with constant memory usage. The key architectural components include:

1. A modular system with clearly defined components for user interaction, model management, and video generation
2. A sophisticated memory management system that adapts to available hardware resources
3. A novel context compression mechanism that maintains constant memory usage regardless of video length
4. Integration with external services like Hugging Face for model loading and authentication
5. Optional optimizations like TeaCache for improved performance

This architecture allows FramePack to generate high-quality videos up to 60 seconds long at 30fps, even on consumer-grade GPUs with limited memory.

Sources: [demo_gradio.py](), [README.md]()

---

# Page: Video Generation Pipeline

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_gradio.py](demo_gradio.py)
- [diffusers_helper/hunyuan.py](diffusers_helper/hunyuan.py)
- [diffusers_helper/pipelines/k_diffusion_hunyuan.py](diffusers_helper/pipelines/k_diffusion_hunyuan.py)

</details>



This document covers the core video generation pipeline in FramePack, detailing how input images and text prompts are processed through progressive frame-section prediction to produce extended video sequences. The pipeline implements FramePack's key innovation of constant context compression and memory-efficient progressive generation.

For information about memory management strategies, see [Memory Management](#2.2). For details about the next-frame-section prediction algorithm, see [Next-Frame-Section Prediction](#2.3).

## Pipeline Overview

The FramePack video generation pipeline orchestrates multiple AI models through a sophisticated progressive generation process. The pipeline is implemented primarily in the `worker` function and processes videos in discrete sections to maintain constant memory usage regardless of final video length.

```mermaid
graph TD
    Input["Input Image + Text Prompt"] --> TextEnc["Text Encoding Stage<br/>encode_prompt_conds"]
    Input --> ImgProc["Image Processing<br/>resize_and_center_crop"]
    
    TextEnc --> LLaMA["LLaMA Text Encoder<br/>llama_vec, llama_attention_mask"]
    TextEnc --> CLIP["CLIP Text Encoder<br/>clip_l_pooler"]
    
    ImgProc --> VAEEnc["VAE Encoding<br/>vae_encode → start_latent"]
    ImgProc --> CLIPVis["CLIP Vision Encoding<br/>hf_clip_vision_encode"]
    
    LLaMA --> Progressive["Progressive Section Generation<br/>Loop: latent_paddings"]
    CLIP --> Progressive
    VAEEnc --> Progressive
    CLIPVis --> Progressive
    
    Progressive --> Sampling["K-Diffusion Sampling<br/>sample_hunyuan"]
    Sampling --> VAEDec["VAE Decoding<br/>vae_decode"]
    VAEDec --> VideoOut["MP4 Video Output<br/>save_bcthw_as_mp4"]
    
    Progressive --> HistoryMgmt["History Management<br/>history_latents, history_pixels"]
    HistoryMgmt --> Sampling
```

**Pipeline Execution Flow**

```mermaid
sequenceDiagram
    participant Worker as "worker function"
    participant TextEnc as "Text Encoders"
    participant VAE as "VAE"
    participant CLIPVis as "CLIP Vision"
    participant Transformer as "HunyuanVideoTransformer3D"
    participant Output as "Video Output"
    
    Worker->>TextEnc: "encode_prompt_conds(prompt)"
    TextEnc-->>Worker: "llama_vec, clip_l_pooler"
    
    Worker->>VAE: "vae_encode(input_image_pt)"
    VAE-->>Worker: "start_latent"
    
    Worker->>CLIPVis: "hf_clip_vision_encode(input_image_np)"
    CLIPVis-->>Worker: "image_encoder_last_hidden_state"
    
    loop "Progressive Section Generation"
        Worker->>Transformer: "sample_hunyuan(...)"
        Transformer-->>Worker: "generated_latents"
        Worker->>VAE: "vae_decode(real_history_latents)"
        VAE-->>Worker: "current_pixels"
        Worker->>Output: "save_bcthw_as_mp4(...)"
    end
```

Sources: [demo_gradio.py:102-315](), [diffusers_helper/hunyuan.py:8-58](), [diffusers_helper/pipelines/k_diffusion_hunyuan.py:27-120]()

## Input Processing Stage

The pipeline begins by processing text prompts and input images through specialized encoders to create the conditioning information required for video generation.

### Text Encoding

Text conditioning uses dual encoders to capture both semantic and stylistic information:

| Encoder | Purpose | Output | Function |
|---------|---------|---------|----------|
| LLaMA | Semantic understanding | `llama_vec`, `llama_attention_mask` | Primary text conditioning |
| CLIP | Style/aesthetic encoding | `clip_l_pooler` | Secondary conditioning |

The text encoding process applies the HunyuanVideo prompt template and handles attention masking:

```mermaid
graph LR
    Prompt["Text Prompt"] --> Template["DEFAULT_PROMPT_TEMPLATE"]
    Template --> LLaMAToken["LlamaTokenizerFast<br/>tokenize + pad"]
    LLaMAToken --> LLaMAEnc["LlamaModel<br/>encode with attention_mask"]
    LLaMAEnc --> CropMask["crop_or_pad_yield_mask<br/>length=512"]
    
    Prompt --> CLIPToken["CLIPTokenizer<br/>max_length=77"]
    CLIPToken --> CLIPEnc["CLIPTextModel<br/>pooler_output"]
    
    CropMask --> Output["llama_vec<br/>llama_attention_mask"]
    CLIPEnc --> Output2["clip_l_pooler"]
```

Sources: [demo_gradio.py:118-134](), [diffusers_helper/hunyuan.py:8-58]()

### Image Processing and Encoding

Input images undergo resolution adjustment and dual encoding for both latent initialization and visual conditioning:

**Image Processing Pipeline:**
1. **Resolution Matching**: `find_nearest_bucket` determines optimal dimensions
2. **VAE Encoding**: `vae_encode` creates the initial latent state
3. **CLIP Vision Encoding**: `hf_clip_vision_encode` provides visual conditioning

```mermaid
graph TD
    InputImg["Input Image<br/>H×W×C numpy array"] --> Bucket["find_nearest_bucket<br/>resolution=640"]
    Bucket --> Resize["resize_and_center_crop<br/>target_width, target_height"]
    
    Resize --> VAEPath["VAE Encoding Path"]
    Resize --> CLIPPath["CLIP Vision Path"]
    
    VAEPath --> Normalize["Normalize: /127.5 - 1<br/>Permute: CHW format"]
    Normalize --> VAEEnc["vae_encode<br/>→ start_latent"]
    
    CLIPPath --> CLIPPreproc["SiglipImageProcessor<br/>feature_extractor"]
    CLIPPreproc --> CLIPEnc["SiglipVisionModel<br/>→ last_hidden_state"]
```

Sources: [demo_gradio.py:136-175](), [diffusers_helper/hunyuan.py:108-111]()

## Progressive Generation Strategy

FramePack's core innovation lies in its progressive section-based generation strategy, which maintains constant memory usage by processing videos in overlapping sections rather than generating entire sequences at once.

### Section Calculation and Padding Strategy

The pipeline calculates the number of latent sections based on video length and applies a sophisticated padding strategy:

```python
total_latent_sections = (total_second_length * 30) / (latent_window_size * 4)
total_latent_sections = int(max(round(total_latent_sections), 1))
```

**Padding Strategy Logic:**
- For `total_latent_sections ≤ 4`: Use `reversed(range(total_latent_sections))`
- For `total_latent_sections > 4`: Use `[3] + [2] * (total_latent_sections - 3) + [1, 0]`

```mermaid
graph TD
    VideoLength["total_second_length"] --> CalcSections["Calculate total_latent_sections<br/>(length * 30) / (window_size * 4)"]
    
    CalcSections --> PaddingDecision{"total_latent_sections > 4?"}
    
    PaddingDecision -->|"≤ 4"| SimplePadding["reversed(range(sections))<br/>e.g., [2,1,0] for 3 sections"]
    PaddingDecision -->|"> 4"| ComplexPadding["[3] + [2] * (n-3) + [1,0]<br/>e.g., [3,2,2,2,1,0] for 6 sections"]
    
    SimplePadding --> ProcessSections["Process each section<br/>with calculated padding"]
    ComplexPadding --> ProcessSections
```

### History Management and Latent Indices

Each section maintains context through sophisticated history management and latent indexing:

**Key Variables:**
- `history_latents`: Accumulates generated latent frames across sections
- `history_pixels`: Stores decoded video frames with overlap handling
- `latent_indices`: Defines which latents to generate in current section
- `clean_latent_indices`: Specifies pre-existing context latents

```mermaid
graph TD
    SectionStart["Section Processing Start"] --> CalcIndices["Calculate Latent Indices<br/>torch.arange(sum([1, padding, window, 1, 2, 16]))"]
    
    CalcIndices --> SplitIndices["Split indices into:<br/>pre(1), blank(padding), latent(window),<br/>post(1), 2x(2), 4x(16)"]
    
    SplitIndices --> PrepareClean["Prepare Clean Latents<br/>start_latent + history_latents"]
    
    PrepareClean --> Sampling["K-Diffusion Sampling<br/>sample_hunyuan"]
    Sampling --> UpdateHistory["Update history_latents<br/>Concatenate new results"]
    
    UpdateHistory --> DecodeSection["VAE Decode Section<br/>Handle overlapped frames"]
    DecodeSection --> SoftAppend["soft_append_bcthw<br/>Merge with history_pixels"]
```

Sources: [demo_gradio.py:183-315]()

## Sampling and Denoising

The sampling stage uses k-diffusion methods with the `sample_hunyuan` function to generate latent frames through progressive denoising.

### K-Diffusion Sampling Configuration

The sampling process uses UniPC algorithm with flux-style time scheduling:

| Parameter | Purpose | Default | Source |
|-----------|---------|---------|---------|
| `sampler` | Algorithm selection | `'unipc'` | Fixed |
| `real_guidance_scale` | CFG strength | `cfg` parameter | User setting |
| `distilled_guidance_scale` | Distilled CFG | `gs` parameter | User setting |
| `num_inference_steps` | Denoising steps | `steps` parameter | User setting |

**Sampling Flow:**
```mermaid
graph TD
    InitLatent["Initial Noise Latent<br/>torch.randn(B,16,T,H,W)"] --> CalcSigmas["Calculate Flux Sigmas<br/>get_flux_sigmas_from_mu"]
    
    CalcSigmas --> WrapModel["Wrap Transformer<br/>fm_wrapper(transformer)"]
    
    WrapModel --> PrepareKwargs["Prepare Sampler Kwargs<br/>positive/negative conditioning"]
    PrepareKwargs --> UniPC["sample_unipc<br/>Progressive denoising"]
    
    UniPC --> Callback["Callback Function<br/>vae_decode_fake for preview"]
    Callback --> Results["Generated Latents"]
```

**Time Scheduling:**
The pipeline uses flux-style time shifting with context-length-dependent mu calculation:
```python
mu = calculate_flux_mu(seq_length, exp_max=7.0)
sigmas = get_flux_sigmas_from_mu(num_inference_steps, mu)
```

Sources: [diffusers_helper/pipelines/k_diffusion_hunyuan.py:27-120](), [demo_gradio.py:241-270]()

## Output Processing and Video Assembly

The final stage processes generated latents into video frames and assembles the complete video sequence with proper frame overlap handling.

### VAE Decoding Strategy

Video frames are decoded using two approaches depending on generation stage:

**Preview Decoding:**
- Uses `vae_decode_fake` for real-time previews during generation
- Applies RGB approximation without full VAE computation
- Faster performance for user feedback

**Final Decoding:**
- Uses full `vae_decode` for final video quality
- Processes latents through complete VAE decoder
- Higher quality but slower processing

```mermaid
graph TD
    LatentOutput["Generated Latents<br/>from sample_hunyuan"] --> DecisionPoint{"Final or Preview?"}
    
    DecisionPoint -->|"Preview"| FakeDecode["vae_decode_fake<br/>RGB approximation"]
    DecisionPoint -->|"Final"| FullDecode["vae_decode<br/>Full VAE processing"]
    
    FakeDecode --> PreviewUpdate["Update Progress Bar<br/>Real-time feedback"]
    
    FullDecode --> OverlapCheck{"First Section?"}
    OverlapCheck -->|"Yes"| DirectAssign["history_pixels = decoded"]
    OverlapCheck -->|"No"| SoftAppend["soft_append_bcthw<br/>Handle frame overlap"]
    
    DirectAssign --> SaveVideo["save_bcthw_as_mp4<br/>Export final video"]
    SoftAppend --> SaveVideo
```

### Frame Overlap and Continuity Management

The pipeline ensures smooth transitions between sections through sophisticated overlap handling:

**Overlap Parameters:**
- `section_latent_frames`: Number of frames to decode per section
- `overlapped_frames`: `latent_window_size * 4 - 3` frames for smooth transitions
- `soft_append_bcthw`: Blends overlapping regions for continuity

Sources: [demo_gradio.py:272-305](), [diffusers_helper/hunyuan.py:94-111]()

## Memory Management Integration

The video generation pipeline integrates closely with FramePack's memory management system to enable processing of large models on consumer hardware.

### Dynamic Model Loading

The pipeline coordinates with `DynamicSwapInstaller` and memory preservation functions:

**High VRAM Mode** (`> 60GB`):
- All models remain on GPU throughout generation
- No dynamic loading/unloading required
- Optimal performance with maximum memory usage

**Low VRAM Mode** (`≤ 60GB`):
- Models loaded on-demand using `load_model_as_complete`
- `unload_complete_models` frees GPU memory between stages  
- `move_model_to_device_with_memory_preservation` manages transformer loading

```mermaid
graph TD
    MemCheck{"free_mem_gb > 60?"}
    
    MemCheck -->|"High VRAM"| StaticLoad["All models to GPU<br/>No dynamic loading"]
    MemCheck -->|"Low VRAM"| DynamicLoad["Dynamic Loading Strategy"]
    
    DynamicLoad --> TextStage["Text Encoding:<br/>load_model_as_complete(text_encoder)"]
    TextStage --> VAEStage["VAE Encoding:<br/>load_model_as_complete(vae)"]
    VAEStage --> CLIPStage["CLIP Vision:<br/>load_model_as_complete(image_encoder)"]
    CLIPStage --> TransformerStage["Sampling:<br/>move_model_to_device_with_memory_preservation"]
    
    TransformerStage --> Unload["unload_complete_models<br/>Free GPU memory"]
```

### TeaCache Integration

The pipeline supports TeaCache optimization for faster inference:

```python
if use_teacache:
    transformer.initialize_teacache(enable_teacache=True, num_steps=steps)
else:
    transformer.initialize_teacache(enable_teacache=False)
```

Sources: [demo_gradio.py:85-95](), [demo_gradio.py:214-222](), [demo_gradio.py:278-281]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/memory.py](diffusers_helper/memory.py)

</details>



FramePack's memory management system enables 13B parameter models to run on consumer hardware with as little as 6GB of GPU memory. The system implements sophisticated dynamic model swapping, memory preservation strategies, and adaptive loading mechanisms to make advanced video generation accessible on a wide range of hardware configurations. For information about the core video generation pipeline itself, see [Video Generation Pipeline](#2.1).

## Overview of Memory Architecture

FramePack's memory management centers around the `DynamicSwapInstaller` system and adaptive model loading strategies. The key innovation is maintaining constant memory usage regardless of video length through context compression (see [Next-Frame-Section Prediction](#2.3)) and intelligent model swapping between CPU and GPU memory.

**Core Memory Management Architecture**

```mermaid
flowchart TD
    subgraph "FramePack Memory Management"
        MemoryDetection["get_cuda_free_memory_gb()"] --> SwapInstaller["DynamicSwapInstaller"]
        
        SwapInstaller --> DynamicSwap["Dynamic Model Swapping\nCPU ↔ GPU"]
        SwapInstaller --> MemoryPreservation["Memory Preservation\nPreserved Memory Threshold"]
        
        DynamicSwap --> ModelTracking["gpu_complete_modules\nGlobal Model Tracking"]
        MemoryPreservation --> LoadFunctions["Model Load/Unload\nFunctions"]
        
        LoadFunctions --> load_model_as_complete["load_model_as_complete()"]
        LoadFunctions --> unload_complete_models["unload_complete_models()"]
        LoadFunctions --> move_model_to_device_with_memory_preservation["move_model_to_device_with_memory_preservation()"]
        LoadFunctions --> offload_model_from_device_for_memory_preservation["offload_model_from_device_for_memory_preservation()"]
    end
```

Sources: [diffusers_helper/memory.py:1-135](), [README.md:29-43]()

## Memory Management Strategy

FramePack implements an adaptive memory management approach that dynamically loads and unloads models based on available GPU memory. The system can operate effectively on hardware ranging from 6GB consumer GPUs to high-end workstations.

**Memory Management Decision Flow**

```mermaid
flowchart TD
    Start["System Initialization"] --> MemCheck["get_cuda_free_memory_gb()"]
    MemCheck --> Strategy{"Memory Strategy\nDecision"}
    
    Strategy --> HighMem["High Memory Available\nLoad models as needed"]
    Strategy --> LowMem["Low Memory Available\nAggressive swapping"]
    
    HighMem --> OptionalSwap["Optional Dynamic Swapping\nFor memory efficiency"]
    LowMem --> MandatorySwap["Mandatory Dynamic Swapping\nFor OOM prevention"]
    
    OptionalSwap --> ModelExecution["Model Execution\nWith Memory Monitoring"]
    MandatorySwap --> ModelExecution
    
    ModelExecution --> MemoryCheck{"Memory\nPressure?"}
    MemoryCheck -->|"Yes"| OffloadModels["offload_model_from_device_for_memory_preservation()"]
    MemoryCheck -->|"No"| ContinueExecution["Continue Execution"]
    
    OffloadModels --> ContinueExecution
```

### Hardware Adaptation

The system automatically adapts to different hardware configurations:

| Hardware Type | Memory Approach | Performance Characteristics |
|---------------|-----------------|----------------------------|
| High-end GPU (>60GB) | Minimal swapping, models stay in GPU | Maximum speed |
| Mid-range GPU (12-60GB) | Selective swapping based on memory pressure | Balanced performance |
| Consumer GPU (6-12GB) | Aggressive swapping, sequential model loading | 4x-8x slower but functional |
| Laptop GPU (6GB+) | Maximum memory preservation | Slower but accessible |

Sources: [diffusers_helper/memory.py:71-135](), [README.md:37-43]()

## Dynamic Model Swapping System

The `DynamicSwapInstaller` class provides the core mechanism for dynamic model swapping between CPU and GPU memory. This system modifies PyTorch modules at runtime to enable transparent parameter movement on-demand.

**DynamicSwapInstaller Architecture**

```mermaid
flowchart TD
    subgraph "DynamicSwapInstaller Implementation"
        InstallModule["_install_module()\nModule Modification"] --> ClassHacking["Class Replacement\nDynamicSwap_ClassName"]
        ClassHacking --> AttributeHooking["__getattr__ Override\nParameter Interception"]
        
        AttributeHooking --> ParameterCheck{"Parameter or\nBuffer Access?"}
        ParameterCheck -->|"Parameter"| ParamMove["torch.nn.Parameter\nto(**kwargs)"]
        ParameterCheck -->|"Buffer"| BufferMove["Buffer.to(**kwargs)"]
        ParameterCheck -->|"Other"| SuperCall["super().__getattr__()"]
        
        ParamMove --> DeviceTransfer["Dynamic Device Transfer"]
        BufferMove --> DeviceTransfer
        
        UninstallModule["_uninstall_module()\nRestore Original Class"] --> RestoreClass["forge_backup_original_class"]
    end
```

**Core Memory Management Functions**

The memory management system provides several key functions for model lifecycle management:

| Function | Purpose | Memory Impact |
|----------|---------|---------------|
| `load_model_as_complete()` | Load entire model to target device | High GPU memory usage |
| `unload_complete_models()` | Unload all tracked models from GPU | Frees GPU memory completely |
| `move_model_to_device_with_memory_preservation()` | Gradual model loading with memory monitoring | Controlled GPU memory usage |
| `offload_model_from_device_for_memory_preservation()` | Gradual model unloading with memory monitoring | Controlled GPU memory release |
| `get_cuda_free_memory_gb()` | Query available GPU memory | Memory monitoring |

**Dynamic Swapping Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Installer as "DynamicSwapInstaller"
    participant Module as "PyTorch Module"
    participant GPU as "GPU Memory"
    participant CPU as "CPU Memory"
    
    App->>Installer: install_model(model, device=gpu)
    Installer->>Module: _install_module() for each submodule
    Module->>Module: Replace __class__ with DynamicSwap_ClassName
    
    Note over Module: Module is now swap-enabled
    
    App->>Module: Access model.weight
    Module->>Module: Intercepted __getattr__ call
    Module->>GPU: Move parameter to GPU on-demand
    GPU-->>Module: Return GPU parameter
    Module-->>App: Return GPU parameter for computation
    
    App->>App: Computation complete
    App->>Installer: unload_complete_models()
    Installer->>CPU: Move all models to CPU
    CPU-->>Installer: Models stored in CPU
    
    Note over GPU: GPU memory freed
```

Sources: [diffusers_helper/memory.py:12-58](), [diffusers_helper/memory.py:116-135]()

## Memory Optimization Techniques

### Memory Preservation Strategy

FramePack implements a sophisticated memory preservation system that monitors GPU memory usage and prevents out-of-memory conditions through gradual model loading and unloading.

**Memory Preservation Implementation**

```mermaid
flowchart TD
    subgraph "Memory Preservation Process"
        StartOp["Start Operation"] --> CheckMem["get_cuda_free_memory_gb()"]
        CheckMem --> CompareThreshold{"Free Memory >\nPreserved Threshold?"}
        
        CompareThreshold -->|"Yes"| ProceedLoad["Proceed with\nModel Loading"]
        CompareThreshold -->|"No"| EmptyCache["torch.cuda.empty_cache()"]
        
        EmptyCache --> RecheckMem["Recheck Available Memory"]
        RecheckMem --> CompareAgain{"Memory\nSufficient?"}
        
        CompareAgain -->|"Yes"| ProceedLoad
        CompareAgain -->|"No"| OffloadOther["Offload Other Models\nto Free Memory"]
        
        ProceedLoad --> LoadModule["Load Next Module\nto GPU"]
        LoadModule --> MonitorMem["Monitor Memory Usage\nDuring Loading"]
        
        MonitorMem --> MemoryCheck{"Memory Pressure\nDetected?"}
        MemoryCheck -->|"Yes"| StopLoading["Stop Loading\nReturn Early"]
        MemoryCheck -->|"No"| ContinueLoad["Continue Loading\nNext Module"]
        
        OffloadOther --> ProceedLoad
        StopLoading --> CleanupCache["torch.cuda.empty_cache()"]
        ContinueLoad --> CleanupCache
    end
```

The `move_model_to_device_with_memory_preservation()` and `offload_model_from_device_for_memory_preservation()` functions implement this strategy by checking available memory before each module transfer.

### Global Model Tracking

The system maintains a global registry of loaded models through the `gpu_complete_modules` list, enabling efficient bulk operations:

```python
# Global tracking of models loaded to GPU
gpu_complete_modules = []

def load_model_as_complete(model, target_device, unload=True):
    if unload:
        unload_complete_models()  # Clear existing models first
    
    model.to(device=target_device)
    gpu_complete_modules.append(model)  # Track loaded model

def unload_complete_models(*args):
    for m in gpu_complete_modules + list(args):
        m.to(device=cpu)  # Move all tracked models to CPU
    
    gpu_complete_modules.clear()  # Clear tracking list
    torch.cuda.empty_cache()  # Free GPU memory
```

### Memory Monitoring and Device Management

The system provides utility functions for memory monitoring and device management:

| Function | Implementation | Purpose |
|----------|----------------|---------|
| `get_cuda_free_memory_gb()` | Uses `torch.cuda.memory_stats()` and `torch.cuda.mem_get_info()` | Calculate total available GPU memory including inactive reserved memory |
| `fake_diffusers_current_device()` | Moves specific model components to target device | Handle special model attributes like `scale_shift_table` |
| Device variables | `cpu = torch.device('cpu')`, `gpu = torch.device(f'cuda:{torch.cuda.current_device()}')` | Centralized device management |

Sources: [diffusers_helper/memory.py:71-135](), [diffusers_helper/memory.py:7-10](), [diffusers_helper/memory.py:60-69]()

## Progressive Memory Management

FramePack's memory management operates on a progressive basis, where models are loaded and unloaded as needed for each frame section. This approach maintains constant memory usage regardless of video length.

**Progressive Generation Memory Pattern**

```mermaid
flowchart TD
    subgraph "Frame Section Generation Cycle"
        StartSection["Start Frame Section"] --> MemoryCheck["get_cuda_free_memory_gb()"]
        MemoryCheck --> LoadRequired["Load Required Models\nload_model_as_complete()"]
        
        LoadRequired --> ProcessSection["Process Frame Section\nConstant Memory Usage"]
        ProcessSection --> UnloadModels["Unload Models\nunload_complete_models()"]
        
        UnloadModels --> ClearCache["torch.cuda.empty_cache()"]
        ClearCache --> NextSection{"More Sections?"}
        
        NextSection -->|"Yes"| StartSection
        NextSection -->|"No"| FinalCleanup["Final Memory Cleanup"]
    end
    
    subgraph "Memory Usage Pattern"
        ConstantMem["Constant Memory Usage\nPer Section"] --> IndependentLength["Independent of\nVideo Length"]
        IndependentLength --> ScalableGeneration["Scalable Video Generation\n6GB → 60+ second videos"]
    end
```

### Model Loading Strategies

The system implements different loading strategies based on model type and memory requirements:

| Model Type | Loading Strategy | Memory Footprint | Unloading Timing |
|------------|------------------|------------------|------------------|
| Text Encoders | Sequential loading when needed | Low-Medium | After text processing |
| Image Encoder | Load for image processing only | Medium | After image encoding |
| VAE | Load for encode/decode operations | High | After each encode/decode |
| Transformer (13B) | Careful loading with memory preservation | Very High | Immediately after frame generation |
| Context Data | Constant in-memory representation | Constant | Persistent (compressed) |

### Memory Efficiency Through Context Compression

One of FramePack's key innovations is maintaining constant memory usage through context compression, implemented in the next-frame-section prediction architecture:

```mermaid
flowchart LR
    subgraph "Traditional Video Models"
        TradInput["Input Frames\n(Growing Context)"] --> TradMem["Memory Usage\n(Increases with Length)"]
        TradMem --> TradLimit["Memory Limit\nReached Quickly"]
    end
    
    subgraph "FramePack Context Compression"
        FPInput["Input Frames\n(Any Length)"] --> FPCompress["Context Compression\n(Constant Size)"]
        FPCompress --> FPMem["Memory Usage\n(Constant)"]
        FPMem --> FPScale["Unlimited Length\nGeneration"]
    end
```

Sources: [diffusers_helper/memory.py:84-135](), [README.md:11-19]()

## System Requirements and Performance Characteristics

FramePack's memory management enables video generation across a wide range of hardware configurations through adaptive resource utilization.

### Hardware Requirements and Performance

| Hardware Configuration | Memory Requirements | Performance Characteristics | Optimization Strategy |
|------------------------|-------------------|----------------------------|----------------------|
| Minimal (6GB GPU) | 6GB VRAM minimum | 4x-8x slower than desktop | Aggressive model swapping |
| Consumer (8-12GB GPU) | 8GB+ VRAM recommended | 2x-4x slower than desktop | Balanced swapping strategy |
| Enthusiast (16-24GB GPU) | 16GB+ VRAM optimal | Near-desktop performance | Minimal swapping needed |
| Workstation (24GB+ GPU) | 24GB+ VRAM | Maximum performance | Models can stay resident |

### GPU Architecture Support

The memory management system requires specific GPU capabilities:

- **NVIDIA RTX 30XX, 40XX, 50XX series**: Full support with fp16/bf16 acceleration
- **Laptop GPUs**: Supported but with 4x-8x performance reduction
- **Older architectures (GTX 10XX/20XX)**: Not tested, may have compatibility issues

Sources: [README.md:35-43]()

## Implementation Architecture

The memory management system is centralized in the `diffusers_helper.memory` module, providing a comprehensive toolkit for GPU memory management.

**Memory Module Architecture**

```mermaid
classDiagram
    class DynamicSwapInstaller {
        +_install_module(module, **kwargs)
        +_uninstall_module(module)
        +install_model(model, **kwargs)
        +uninstall_model(model)
    }
    
    class MemoryManagement {
        +get_cuda_free_memory_gb(device)
        +move_model_to_device_with_memory_preservation(model, target_device, preserved_memory_gb)
        +offload_model_from_device_for_memory_preservation(model, target_device, preserved_memory_gb)
        +load_model_as_complete(model, target_device, unload)
        +unload_complete_models(*args)
        +fake_diffusers_current_device(model, target_device)
    }
    
    class GlobalState {
        +cpu: torch.device
        +gpu: torch.device  
        +gpu_complete_modules: List[torch.nn.Module]
    }
    
    DynamicSwapInstaller --> MemoryManagement : "Enables dynamic loading"
    MemoryManagement --> GlobalState : "Uses global tracking"
```

### Key Implementation Components

**Device Management**
```python
cpu = torch.device('cpu')
gpu = torch.device(f'cuda:{torch.cuda.current_device()}')
gpu_complete_modules = []  # Global model tracking
```

**Memory Detection Algorithm**
The `get_cuda_free_memory_gb()` function calculates truly available memory by considering:
- Active GPU memory usage
- Reserved but inactive memory
- Free CUDA memory
- Total available memory = free CUDA + inactive reserved

**Dynamic Module Installation Process**
1. Backup original class reference in `forge_backup_original_class`
2. Create new class inheriting from original with custom `__getattr__`
3. Intercept parameter/buffer access to enable on-demand device transfer
4. Restore original class during uninstallation

Sources: [diffusers_helper/memory.py:1-135]()

## Memory Usage Across Video Generation

One of FramePack's key innovations is maintaining constant memory usage regardless of video length. This is accomplished through the context compression technique, which ensures that the generation of any video section requires the same amount of memory.

```mermaid
graph LR
    subgraph "Traditional Video Generation"
        A["Memory Usage"] --> B["Increases with\nVideo Length"]
    end
    
    subgraph "FramePack Video Generation"
        C["Memory Usage"] --> D["Constant Regardless\nof Video Length"]
    end
    
    subgraph "Memory Usage Pattern"
        E["Start"] --> F["Initial Load"]
        F --> G["Spike During\nGeneration"]
        G --> H["Memory Release"]
        H --> I["Repeat for\nNext Section"]
        I --> G
    end
```

Sources: [README.md:179-196]()

## Minimum System Requirements

Thanks to its efficient memory management, FramePack can run on systems with as little as 6GB of VRAM. This enables video generation on a wide range of consumer GPUs, including laptop models:

- **Minimum VRAM**: 6GB
- **Recommended GPU Series**: NVIDIA RTX 30XX, 40XX, 50XX (support for fp16 and bf16 required)
- **Operating Systems**: Linux or Windows

Sources: [README.md:29-33]()

## Troubleshooting Memory Issues

If you encounter out-of-memory errors during video generation, try these approaches:

1. **Increase GPU Inference Preserved Memory**: Adjust the slider to a higher value if you encounter OOM errors.
2. **Reduce Video Resolution**: Lower resolution inputs require less memory.
3. **Decrease Latent Window Size**: While not exposed in the default UI, a smaller latent window size can reduce memory requirements.
4. **Enable TeaCache**: While primarily a speed optimization, TeaCache can also reduce peak memory usage in some cases.

Sources: [demo_gradio.py:386](), [demo_gradio.py:373]()

---

# Page: Next-Frame-Section Prediction

# Next-Frame-Section Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This document explains FramePack's core innovation: next-frame-section prediction with constant context compression. This technique enables generating arbitrarily long videos with fixed memory usage by predicting video content section-by-section while maintaining a compressed representation of historical context.

For information about the overall video generation pipeline, see [Video Generation Pipeline](#2.1). For memory management strategies, see [Memory Management](#2.2).

## Overview

Next-frame-section prediction is FramePack's fundamental approach to video generation that differs significantly from traditional video diffusion models. Instead of generating entire videos at once or individual frames sequentially, FramePack generates video content in sections while maintaining a constant-length compressed representation of all previous frames.

**Traditional Video Diffusion:**
```mermaid
graph LR
    Input["Input Frame"] --> Model["Diffusion Model"] --> Output["Complete Video"]
    Model --> Memory["Memory Usage ∝ Video Length"]
```

**FramePack Next-Frame-Section Prediction:**
```mermaid
graph LR
    Input["Input Frame"] --> Section1["Section 1"] --> Section2["Section 2"] --> SectionN["Section N"]
    Context["Compressed Context"] --> Section1
    Section1 --> Context1["Updated Context"]
    Context1 --> Section2
    Section2 --> Context2["Updated Context"]
    Context2 --> SectionN
    Context --> Memory["Constant Memory Usage"]
```

Sources: [README.md:11-19](), [README.md:138-141]()

## Context Compression Mechanism

The key innovation is maintaining a constant-length context regardless of video length. This is achieved through a hierarchical compression system that preserves essential information from previous frames while discarding redundant details.

### Multi-Scale Context Representation

FramePack maintains context at multiple temporal scales using "clean latents":

```mermaid
graph TB
    subgraph "Context Compression Pipeline"
        Current["Current Latents<br/>full resolution"] 
        Clean1x["Clean Latents 1x<br/>recent frames"]
        Clean2x["Clean Latents 2x<br/>compressed 2x temporal"]
        Clean4x["Clean Latents 4x<br/>compressed 4x temporal"]
    end
    
    subgraph "Processing in HunyuanVideoTransformer3DModelPacked"
        ProcessInput["process_input_hidden_states()"]
        Proj1x["clean_x_embedder.proj()"]
        Proj2x["clean_x_embedder.proj_2x()"]
        Proj4x["clean_x_embedder.proj_4x()"]
    end

    Current --> ProcessInput
    Clean1x --> Proj1x
    Clean2x --> Proj2x  
    Clean4x --> Proj4x
    
    ProcessInput --> ConcatFeatures["Concatenated Features"]
    Proj1x --> ConcatFeatures
    Proj2x --> ConcatFeatures
    Proj4x --> ConcatFeatures
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:839-896](), [diffusers_helper/models/hunyuan_video_packed.py:700-725]()

### Technical Implementation

The context compression is implemented in the `process_input_hidden_states` method:

| Context Type | Compression Kernel | Purpose |
|--------------|-------------------|---------|
| Current Latents | (1, 2, 2) | Current frame section being generated |
| Clean Latents 1x | (1, 2, 2) | Recent historical frames at full temporal resolution |
| Clean Latents 2x | (2, 4, 4) | Medium-term history with 2x temporal compression |
| Clean Latents 4x | (4, 8, 8) | Long-term history with 4x temporal compression |

```mermaid
graph TD
    subgraph "process_input_hidden_states Implementation"
        Input["Input Latents"] --> XEmbedder["x_embedder.proj()"]
        XEmbedder --> HiddenStates["hidden_states"]
        
        CleanLatents["clean_latents"] --> CleanProj["clean_x_embedder.proj()"]
        CleanLatents2x["clean_latents_2x"] --> Pad2x["pad_for_3d_conv(kernel=(2,4,4))"]
        Pad2x --> CleanProj2x["clean_x_embedder.proj_2x()"]
        
        CleanLatents4x["clean_latents_4x"] --> Pad4x["pad_for_3d_conv(kernel=(4,8,8))"]
        Pad4x --> CleanProj4x["clean_x_embedder.proj_4x()"]
        
        RopeFreqs["Rotary Position Embeddings"] --> RopeConcat["torch.cat()"]
        
        HiddenStates --> FinalConcat["torch.cat()"]
        CleanProj --> FinalConcat
        CleanProj2x --> FinalConcat
        CleanProj4x --> FinalConcat
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:839-896](), [diffusers_helper/models/hunyuan_video_packed.py:64-79]()

## Progressive Generation Flow

The next-frame-section prediction process follows a specific sequence that maintains temporal coherence while enabling infinite video generation:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "K-Diffusion Pipeline"
    participant Transformer as "HunyuanVideoTransformer3DModelPacked"
    participant Context as "Context Manager"
    
    User->>Pipeline: "Initial frame + prompt"
    Pipeline->>Transformer: "Generate section 1"
    Transformer->>Context: "Update context with section 1"
    Context-->>Transformer: "Compressed context"
    
    loop "For each additional section"
        Pipeline->>Transformer: "Generate next section"
        Note over Transformer: "Uses current noise + compressed context"
        Transformer->>Transformer: "forward() with clean_latents"
        Transformer->>Context: "Update compressed context"
        Context-->>Pipeline: "Section complete"
    end
    
    Pipeline-->>User: "Progressive video output"
```

Sources: [README.md:90-95](), [diffusers_helper/models/hunyuan_video_packed.py:898-1035]()

## Core Algorithm Components

### Transformer Architecture

The `HunyuanVideoTransformer3DModelPacked` class implements the core prediction logic:

```mermaid
graph TB
    subgraph "HunyuanVideoTransformer3DModelPacked.forward()"
        InputProcessing["process_input_hidden_states()"]
        TimeEmbed["time_text_embed()"]
        ContextEmbed["context_embedder()"]
        
        subgraph "Dual Stream Processing"
            TransformerBlocks["transformer_blocks[]<br/>HunyuanVideoTransformerBlock"]
            SingleBlocks["single_transformer_blocks[]<br/>HunyuanVideoSingleTransformerBlock"]
        end
        
        NormOut["norm_out()"]
        ProjOut["proj_out()"]
        
        InputProcessing --> TransformerBlocks
        TimeEmbed --> TransformerBlocks
        ContextEmbed --> TransformerBlocks
        TransformerBlocks --> SingleBlocks
        SingleBlocks --> NormOut
        NormOut --> ProjOut
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:898-1035](), [diffusers_helper/models/hunyuan_video_packed.py:727-804]()

### Attention Mechanism

The attention system processes both current latents and compressed historical context:

```mermaid
graph LR
    subgraph "Attention Processing"
        HiddenStates["hidden_states<br/>(current + compressed)"]
        EncoderStates["encoder_hidden_states<br/>(text embeddings)"]
        
        HiddenStates --> FlashAttnDouble["HunyuanAttnProcessorFlashAttnDouble"]
        EncoderStates --> FlashAttnDouble
        
        FlashAttnDouble --> AttnOutput["Joint attention output"]
        
        HiddenStates --> FlashAttnSingle["HunyuanAttnProcessorFlashAttnSingle"]  
        EncoderStates --> FlashAttnSingle
        FlashAttnSingle --> SingleOutput["Single stream output"]
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:143-217](), [diffusers_helper/models/hunyuan_video_packed.py:608-681]()

## Benefits and Performance Characteristics

### Memory Efficiency

The constant context compression provides several key advantages:

| Aspect | Traditional Video Diffusion | FramePack Next-Frame-Section |
|--------|----------------------------|------------------------------|
| Memory Usage | O(video_length) | O(1) constant |
| Maximum Video Length | Limited by GPU memory | Theoretically unlimited |
| Batch Size | Decreases with video length | Constant, similar to image diffusion |
| Consumer Hardware Support | Limited to short videos | 60+ seconds on 6GB GPUs |

### Computational Characteristics

```mermaid
graph LR
    subgraph "Performance Profile"
        Speed["~1.5-2.5s per frame<br/>on RTX 4090"]
        Scaling["4x-8x slower<br/>on laptop GPUs"]
        Memory["6GB minimum<br/>for 60s video"]
        
        TeaCache["TeaCache optimization<br/>~40% speedup"]
        TeaCache --> Speed
    end
```

Sources: [README.md:41-45](), [README.md:202-206]()

## Integration with Optimization Systems

The next-frame-section prediction works seamlessly with FramePack's optimization systems:

- **TeaCache**: Skips redundant computation when context changes are minimal ([TeaCache Optimization](#6.1))
- **Dynamic Memory Swapping**: Enables larger models through CPU-GPU swapping ([Memory Management](#2.2))
- **Multiple Attention Backends**: Flash attention, Sage attention, and xformers support

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-831](), [diffusers_helper/models/hunyuan_video_packed.py:950-996]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the installation and initial setup of FramePack on Windows and Linux systems. It includes system requirements, platform-specific installation procedures, initial configuration, and verification steps. For detailed usage instructions after installation, see [Basic Usage](#4.1). For performance optimization after setup, see [Performance Optimization](#4.4).

## System Requirements

FramePack requires specific hardware and software configurations to function properly:

| Component | Requirement | Notes |
|-----------|------------|-------|
| GPU | NVIDIA RTX 30XX, 40XX, 50XX series | Must support fp16 and bf16 |
| GPU Memory | Minimum 6GB VRAM | For 1-minute video generation with 13B model |
| Operating System | Windows or Linux | GTX 10XX/20XX series not tested |
| Python | 3.10 recommended (Linux) | Pre-packaged for Windows |
| Storage | 30GB+ free space | For model downloads from HuggingFace |

**Performance Expectations:**
- RTX 4090 Desktop: 1.5-2.5 seconds per frame
- Laptop GPUs (3060/3070ti): 4x-8x slower than desktop
- 6GB VRAM sufficient for 60-second videos at 30fps (1800 frames)

Sources: [README.md:29-44]()

## Installation Methods Overview

FramePack provides two primary installation approaches based on your operating system:

```mermaid
flowchart TD
    Start["Start Installation"] --> OS{"Operating System?"}
    OS -->|Windows| WinPath["Windows One-Click Package"]
    OS -->|Linux| LinuxPath["Linux Manual Installation"]
    
    WinPath --> WinDownload["Download framepack_cu126_torch26.7z"]
    WinDownload --> WinExtract["Extract Archive"]
    WinExtract --> WinUpdate["Run update.bat"]
    WinUpdate --> WinRun["Run run.bat"]
    
    LinuxPath --> LinuxPython["Setup Python 3.10"]
    LinuxPython --> LinuxTorch["Install PyTorch + CUDA 12.6"]
    LinuxTorch --> LinuxReqs["Install requirements.txt"]
    LinuxReqs --> LinuxStart["Run demo_gradio.py"]
    
    WinRun --> ModelDownload["Automatic Model Download"]
    LinuxStart --> ModelDownload
    ModelDownload --> HFDownload["Download 30GB+ from HuggingFace"]
    HFDownload --> Complete["Installation Complete"]
```

Sources: [README.md:47-82]()

## Windows Installation

### One-Click Package Method

Windows users can use the pre-packaged installation that includes CUDA 12.6 and PyTorch 2.6:

1. **Download Package**: Download `framepack_cu126_torch26.7z` from the official release
2. **Extract**: Uncompress the archive to your preferred directory
3. **Update**: Execute `update.bat` to ensure you have the latest version
4. **Launch**: Run `run.bat` to start the application

```mermaid
sequenceDiagram
    participant User
    participant System as "Windows System"
    participant Package as "FramePack Package"
    participant HF as "HuggingFace"
    
    User->>System: "Download framepack_cu126_torch26.7z"
    User->>System: "Extract archive"
    User->>Package: "Execute update.bat"
    Package->>Package: "Update codebase to latest version"
    User->>Package: "Execute run.bat"
    Package->>HF: "Download models (30GB+)"
    HF->>Package: "Model files"
    Package->>System: "Launch demo_gradio.py"
    System->>User: "FramePack GUI available"
```

**Important Notes:**
- Running `update.bat` is critical to avoid using outdated versions with potential bugs
- Models download automatically on first run, requiring 30GB+ of storage
- The package includes all necessary dependencies pre-configured

Sources: [README.md:49-60]()

## Linux Installation

### Manual Installation Process

Linux installation requires manual dependency management:

#### Step 1: Environment Setup
```bash
# Recommended: Use Python 3.10 in isolated environment
python3.10 -m venv framepack_env
source framepack_env/bin/activate
```

#### Step 2: PyTorch Installation
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126
```

#### Step 3: FramePack Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Launch Application
```bash
python demo_gradio.py
```

### Optional Components

FramePack supports multiple attention mechanisms that can be installed optionally:

| Component | Installation Command | Impact |
|-----------|---------------------|---------|
| Sage Attention | `pip install sageattention==1.0.6` | May influence results minimally |
| Flash Attention | Manual installation required | Performance optimization |
| xformers | Manual installation required | Memory optimization |

**Default Behavior**: PyTorch attention is used by default if no optimized attention kernels are installed.

Sources: [README.md:62-81]()

## Configuration & First Run

### Gradio Interface Configuration

The `demo_gradio.py` script supports several command-line options for customization:

```mermaid
graph LR
    DemoScript["demo_gradio.py"] --> ShareFlag["--share"]
    DemoScript --> PortFlag["--port"]
    DemoScript --> ServerFlag["--server"]
    
    ShareFlag --> PublicAccess["Public URL Generation"]
    PortFlag --> CustomPort["Custom Port Configuration"]
    ServerFlag --> ServerMode["Server Binding Options"]
```

### Model Download Process

On first launch, FramePack automatically downloads required models from HuggingFace:

```mermaid
sequenceDiagram
    participant App as "FramePack Application"
    participant HF as "HuggingFace Hub"
    participant Storage as "Local Storage"
    
    App->>HF: "Request HunyuanVideo models"
    HF->>App: "Authenticate (if required)"
    App->>HF: "Download transformer models"
    App->>HF: "Download VAE models"
    App->>HF: "Download text encoders"
    HF->>Storage: "Save models (30GB+)"
    Storage->>App: "Models ready for inference"
```

### Authentication Setup

For models requiring authentication:
1. Obtain HuggingFace token from your account settings
2. Set environment variable: `export HF_TOKEN=your_token_here`
3. Or configure through HuggingFace CLI: `huggingface-cli login`

Sources: [README.md:59-72]()

## Installation Verification

### Sanity Check Process

FramePack includes built-in sanity checks to verify proper installation and hardware compatibility:

#### Basic Functionality Test

1. **Test Image**: Use the provided dancing man image
2. **Test Prompt**: `"The man dances energetically, leaping mid-air with fluid arm swings and quick footwork."`
3. **Expected Duration**: 5-second video output
4. **Configuration**: Default parameters with TeaCache disabled

#### TeaCache Verification

Test with and without TeaCache optimization to understand performance vs. quality trade-offs:

| Configuration | Expected Performance | Quality Impact |
|---------------|---------------------|----------------|
| TeaCache OFF | 2.5 seconds/frame (RTX 4090) | Full quality |
| TeaCache ON | 1.5 seconds/frame (RTX 4090) | Possible quality reduction |

### Performance Benchmarking

Expected performance characteristics by hardware:

```mermaid
graph TD
    Hardware["Hardware Configuration"] --> Desktop["Desktop RTX 4090"]
    Hardware --> LaptopHigh["Laptop RTX 3070ti"]
    Hardware --> LaptopMid["Laptop RTX 3060"]
    
    Desktop --> PerfDesktop["1.5-2.5 sec/frame"]
    LaptopHigh --> PerfLaptopHigh["6-10 sec/frame"]
    LaptopMid --> PerfLaptopMid["10-20 sec/frame"]
    
    PerfDesktop --> QualityCheck["Quality Verification"]
    PerfLaptopHigh --> QualityCheck
    PerfLaptopMid --> QualityCheck
```

### Troubleshooting Common Issues

**Slower than Expected Performance**: Hardware-specific optimizations may be needed
**Model Download Failures**: Check internet connection and HuggingFace authentication
**Memory Errors**: Verify 6GB+ VRAM availability and close other GPU-intensive applications
**Version Conflicts**: Ensure `update.bat` was executed on Windows installations

Sources: [README.md:96-142]()

---

# Page: Windows Installation

# Windows Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides step-by-step instructions for installing FramePack on Windows systems using the official one-click package. This method is the recommended approach for Windows users as it includes all necessary dependencies and provides a simplified setup process.

For Linux installation instructions, see [Linux Installation](#3.2). For post-installation configuration and first-time usage, refer to [Configuration & First Run](#3.3).

## System Requirements

Before installing FramePack on Windows, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Windows 10/11 |
| GPU | NVIDIA RTX 30XX, 40XX, or 50XX series |
| GPU Memory | Minimum 6GB VRAM |
| Storage | At least 50GB free space (30GB+ for models) |
| GPU Features | fp16 and bf16 support required |

**Important Notes:**
- GTX 10XX/20XX series GPUs are not tested and may not work properly
- Laptop GPUs are supported but will be 4x-8x slower than desktop equivalents
- The system can generate 60-second videos (1800 frames) with just 6GB VRAM

Sources: [README.md:35-43]()

## Download Process

FramePack provides a one-click Windows package that includes CUDA 12.6 and PyTorch 2.6 pre-configured.

### Installation Package Download

```mermaid
flowchart LR
    User["User"] --> Download["Download Package"]
    Download --> Package["framepack_cu126_torch26.7z"]
    Package --> Extract["Extract Archive"]
    Extract --> Directory["FramePack Directory"]
    
    Package -.-> Size["~Several GB<br/>Self-contained"]
    Directory -.-> Contents["Contains all<br/>dependencies"]
```

**Download the official package:**
- Package name: `framepack_cu126_torch26.7z`
- Contains: CUDA 12.6 + PyTorch 2.6 + FramePack
- Location: Available from the official GitHub releases

Sources: [README.md:49-53]()

## Installation Steps

The Windows installation process is straightforward and requires no manual dependency management.

### Step-by-Step Installation

```mermaid
sequenceDiagram
    participant User
    participant Archive as "7z Archive"
    participant Directory as "Installation Dir"
    participant UpdateBat as "update.bat"
    participant RunBat as "run.bat"
    
    User->>Archive: Download framepack_cu126_torch26.7z
    User->>Archive: Extract to desired location
    Archive->>Directory: Create installation directory
    User->>UpdateBat: Run update.bat (CRITICAL)
    UpdateBat->>Directory: Update to latest version
    User->>RunBat: Run run.bat
    RunBat->>Directory: Launch FramePack
```

**Installation Procedure:**

1. **Extract the Package**
   - Uncompress `framepack_cu126_torch26.7z` to your desired location
   - Choose a directory with sufficient free space (50GB+ recommended)

2. **Run Initial Update**
   - Execute `update.bat` immediately after extraction
   - This step is critical to avoid using outdated versions with potential bugs

3. **Launch FramePack**
   - Execute `run.bat` to start the application
   - The first run will trigger automatic model downloads

Sources: [README.md:53-56]()

## Directory Structure

After successful extraction, the installation directory contains several key components:

### Installation Directory Layout

```mermaid
graph TD
    Root["FramePack Root Directory"] --> UpdateBat["update.bat"]
    Root --> RunBat["run.bat"]
    Root --> Python["Python Environment"]
    Root --> Scripts["Script Files"]
    Root --> Models["Models Cache"]
    
    UpdateBat --> UpdateFunc["Updates codebase<br/>Pulls latest changes"]
    RunBat --> LaunchFunc["Launches demo_gradio.py<br/>Starts web interface"]
    Python --> PyTorch["PyTorch 2.6"]
    Python --> CUDA["CUDA 12.6"]
    Models --> HFCache["HuggingFace Cache<br/>30GB+ model files"]
    
    Scripts --> DemoGradio["demo_gradio.py"]
    Scripts --> Requirements["requirements.txt"]
```

**Key Files and Their Purposes:**

| File/Directory | Purpose |
|----------------|---------|
| `update.bat` | Updates FramePack to the latest version |
| `run.bat` | Launches the FramePack web interface |
| `demo_gradio.py` | Main application entry point |
| `requirements.txt` | Python dependencies list |
| Models cache | Downloaded HuggingFace models (30GB+) |

Sources: [README.md:53-59]()

## Model Download Process

FramePack automatically downloads required models on first run, which involves downloading over 30GB of data from HuggingFace.

### Automatic Model Management

```mermaid
flowchart TD
    FirstRun["First Run: run.bat"] --> CheckModels["Check Model Cache"]
    CheckModels --> ModelsExist{"Models<br/>Exist?"}
    
    ModelsExist -->|No| DownloadStart["Begin HuggingFace Downloads"]
    ModelsExist -->|Yes| LaunchUI["Launch Gradio Interface"]
    
    DownloadStart --> HFDownload["Download 30GB+ Models"]
    HFDownload --> ModelTypes["HunyuanVideoTransformer3D<br/>Text Encoders<br/>VAE Models"]
    ModelTypes --> CacheStore["Store in Local Cache"]
    CacheStore --> LaunchUI
    
    LaunchUI --> WebInterface["Web Interface Available<br/>localhost:7860"]
```

**Model Download Details:**
- **Total Size:** Over 30GB of model files
- **Source:** HuggingFace model hub
- **Components:** Transformer models, encoders, VAE
- **Storage:** Local cache for subsequent runs
- **Network:** Requires stable internet connection

**Authentication:**
- Some models may require HuggingFace authentication
- Set `HF_TOKEN` environment variable if needed
- Token required for access to restricted models

Sources: [README.md:59]()

## Verification and First Run

After installation, verify that FramePack is working correctly by following the sanity check procedures.

### Launch Verification

```mermaid
graph LR
    RunBat["run.bat"] --> GradioLaunch["Gradio Interface Launch"]
    GradioLaunch --> WebServer["Web Server: localhost:7860"]
    WebServer --> UILoad["UI Loads Successfully"]
    
    UILoad --> UploadArea["Image Upload Area"]
    UILoad --> PromptArea["Text Prompt Field"]
    UILoad --> Controls["Generation Controls"]
    
    Controls --> TeaCache["TeaCache Toggle"]
    Controls --> VideoLength["Video Length Setting"]
    Controls --> DiffusionSteps["Diffusion Steps"]
```

**Verification Steps:**
1. Run `run.bat` and confirm the web interface launches
2. Check that the UI loads at `http://localhost:7860`
3. Verify image upload functionality works
4. Test prompt input field responds correctly
5. Confirm generation controls are accessible

**Expected Interface Elements:**
- Left panel: Image upload and prompt input
- Right panel: Generated videos and latent previews
- Controls: TeaCache, video length, diffusion parameters
- Progress bars: Section-by-section generation feedback

Sources: [README.md:82-95]()

## Troubleshooting Common Issues

### Installation Problems

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Extraction Fails | Archive corruption errors | Re-download package, verify file integrity |
| Update Fails | `update.bat` error messages | Check internet connection, run as administrator |
| Launch Fails | `run.bat` crashes immediately | Check system requirements, verify GPU drivers |
| Slow Performance | Much slower than expected speeds | See performance troubleshooting guidance |

### Performance Expectations

```mermaid
graph TD
    Hardware["Hardware Configuration"] --> DesktopRTX["Desktop RTX 4090"]
    Hardware --> LaptopRTX["Laptop RTX 3070ti/3060"]
    
    DesktopRTX --> FastSpeed["1.5-2.5 seconds/frame"]
    LaptopRTX --> SlowSpeed["4x-8x slower<br/>6-20 seconds/frame"]
    
    FastSpeed --> TeaCacheOn["With TeaCache: 1.5s/frame"]
    FastSpeed --> TeaCacheOff["Without TeaCache: 2.5s/frame"]
    
    SlowSpeed --> LaptopNote["Still functional<br/>Longer wait times"]
```

**Performance Troubleshooting:**
- Desktop RTX 4090: Expected 1.5-2.5 seconds per frame
- Laptop GPUs: Expected 4x-8x slower performance
- If significantly slower: Check GPU driver updates, thermal throttling
- For detailed troubleshooting: Refer to GitHub issue #151

**Memory Management:**
- 6GB VRAM minimum for 60-second video generation
- Dynamic model swapping handles memory constraints
- Constant context compression prevents memory growth with video length

Sources: [README.md:43-44]()

---

# Page: Linux Installation

# Linux Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the manual installation process for FramePack on Linux systems. It includes dependency management, core installation steps, optional optimization packages, and launch procedures.

For Windows installation using the one-click package, see [Windows Installation](#3.1). For post-installation configuration and model downloads, see [Configuration & First Run](#3.3).

## Prerequisites

FramePack requires specific hardware and software prerequisites for Linux installation:

### Hardware Requirements

| Component | Requirement |
|-----------|-------------|
| GPU | NVIDIA RTX 30XX, 40XX, or 50XX series |
| GPU Memory | Minimum 6GB VRAM |
| GPU Features | fp16 and bf16 support |
| System Memory | Recommended 16GB+ RAM |

### Software Requirements

| Component | Version |
|-----------|---------|
| Python | 3.10 (recommended independent installation) |
| CUDA | 12.6 (via PyTorch) |
| Operating System | Linux distribution with package manager |

**Note**: GTX 10XX/20XX series GPUs are not tested and may not be compatible.

Sources: [README.md:37-43]()

## Installation Workflow

### Installation Process Overview

```mermaid
flowchart TD
    Start["Start Linux Installation"] --> CheckPython["Check Python 3.10"]
    CheckPython --> InstallPyTorch["Install PyTorch with CUDA 12.6"]
    InstallPyTorch --> InstallRequirements["Install requirements.txt"]
    InstallRequirements --> OptionalDeps["Optional: Install optimization libraries"]
    OptionalDeps --> TestLaunch["Test launch with demo_gradio.py"]
    TestLaunch --> ModelDownload["Automatic model download from HuggingFace"]
    ModelDownload --> Complete["Installation Complete"]
    
    OptionalDeps --> Xformers["xformers"]
    OptionalDeps --> FlashAttn["flash-attn"]
    OptionalDeps --> SageAttn["sageattention==1.0.6"]
    
    Xformers --> TestLaunch
    FlashAttn --> TestLaunch
    SageAttn --> TestLaunch
```

Sources: [README.md:61-81]()

## Core Installation Steps

### Step 1: Python Environment Setup

Ensure you have an independent Python 3.10 installation:

```bash
python3.10 --version
```

Create a virtual environment (recommended):

```bash
python3.10 -m venv framepack_env
source framepack_env/bin/activate
```

### Step 2: PyTorch Installation

Install PyTorch with CUDA 12.6 support:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126
```

This command installs the CUDA-enabled PyTorch build required for GPU acceleration.

Sources: [README.md:65]()

### Step 3: Core Dependencies

Install all required dependencies from the requirements file:

```bash
pip install -r requirements.txt
```

### Core Dependencies Architecture

```mermaid
graph TB
    subgraph "Core Framework"
        Torch["torch (PyTorch)"]
        Accelerate["accelerate==1.6.0"]
        Diffusers["diffusers==0.33.1"]
        Transformers["transformers==4.46.2"]
    end
    
    subgraph "User Interface"
        Gradio["gradio==5.23.0"]
    end
    
    subgraph "Text Processing"
        SentencePiece["sentencepiece==0.2.0"]
    end
    
    subgraph "Media Processing"
        Pillow["pillow==11.1.0"]
        AV["av==12.1.0"]
        OpenCV["opencv-contrib-python"]
    end
    
    subgraph "Scientific Computing"
        Numpy["numpy==1.26.2"]
        Scipy["scipy==1.12.0"]
        TorchSDE["torchsde==0.2.6"]
        Einops["einops"]
    end
    
    subgraph "Utilities"
        Requests["requests==2.31.0"]
        SafeTensors["safetensors"]
    end
    
    Torch --> Accelerate
    Accelerate --> Diffusers
    Diffusers --> Transformers
    Gradio --> Torch
    Media --> Torch
```

Sources: [requirements.txt:1-16]()

## Optional Optimization Dependencies

FramePack supports multiple attention mechanisms for performance optimization. By default, it uses PyTorch attention, but you can install additional backends:

### Attention Backends

| Backend | Installation Command | Notes |
|---------|---------------------|-------|
| PyTorch | Built-in | Default, no additional installation |
| xformers | `pip install xformers` | Memory-efficient attention |
| flash-attn | `pip install flash-attn` | Fast attention implementation |
| sage-attention | `pip install sageattention==1.0.6` | May influence results |

### Sage Attention Example

For sage-attention on Linux:

```bash
pip install sageattention==1.0.6
```

**Important**: You are highly recommended to first try without sage-attention since it will influence results, though the influence is minimal.

Sources: [README.md:74-80]()

## Launch and Configuration

### Basic Launch

Start the Gradio web interface:

```bash
python demo_gradio.py
```

### Launch Options

The `demo_gradio.py` script supports several command-line options:

| Option | Purpose |
|--------|---------|
| `--share` | Create public Gradio link |
| `--port` | Specify custom port number |
| `--server` | Set server address |

Example with options:

```bash
python demo_gradio.py --port 7860 --share
```

### Launch Process Flow

```mermaid
sequenceDiagram
    participant User
    participant demo_gradio_py as "demo_gradio.py"
    participant HuggingFace as "HuggingFace Hub"
    participant GPU as "GPU Memory"
    participant WebUI as "Gradio Web Interface"
    
    User->>demo_gradio_py: "python demo_gradio.py"
    demo_gradio_py->>HuggingFace: "Download models (>30GB)"
    HuggingFace->>demo_gradio_py: "Model files"
    demo_gradio_py->>GPU: "Load models to GPU memory"
    demo_gradio_py->>WebUI: "Launch Gradio interface"
    WebUI->>User: "Web interface available"
    
    Note over HuggingFace: "Automatic model download"
    Note over GPU: "6GB+ VRAM required"
```

Sources: [README.md:68-72]()

## Model Downloads and Storage

### Automatic Model Management

FramePack automatically downloads models from HuggingFace on first run:

- **Download Size**: More than 30GB
- **Source**: HuggingFace Hub
- **Authentication**: Supports `HF_TOKEN` environment variable if needed
- **Storage**: Models cached in HuggingFace cache directory

### HuggingFace Token Setup

If you need authentication for model downloads:

```bash
export HF_TOKEN=your_huggingface_token_here
```

Sources: [README.md:59]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|---------|
| CUDA not detected | Verify NVIDIA drivers and CUDA 12.6 compatibility |
| Memory errors during model load | Ensure minimum 6GB VRAM available |
| Slow performance | Check GPU utilization and consider attention optimizations |
| Import errors | Verify all requirements.txt dependencies installed |

### Performance Verification

After installation, run the sanity checks described in the main README to verify proper operation:

1. Test basic 5-second video generation
2. Compare TeaCache vs full diffusion results
3. Verify expected generation speeds for your hardware

Expected performance benchmarks:
- RTX 4090: 1.5-2.5 seconds/frame
- Laptop GPUs (3060/3070ti): 4x-8x slower than desktop

Sources: [README.md:43-44](), [README.md:96-101]()

## Next Steps

After completing the Linux installation:

1. Proceed to [Configuration & First Run](#3.3) for initial setup
2. Review [Basic Usage](#4.1) for getting started with video generation
3. Explore [Performance Optimization](#4.4) for hardware-specific tuning

Sources: [README.md:61-81]()

---

# Page: Configuration & First Run

# Configuration & First Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/hf_login.py](diffusers_helper/hf_login.py)

</details>



This page guides you through the initial configuration of FramePack and the process for your first video generation session. For installation instructions, please refer to [Windows Installation](#3.1) or [Linux Installation](#3.2).

## Initial Setup

### Hugging Face Authentication

FramePack requires access to Hugging Face to download the HunyuanVideo models (approximately 30GB total, including 13B parameter transformer models). The authentication system is implemented in `diffusers_helper/hf_login.py` and handles login automatically.

**Authentication Flow:**

The `login()` function in `hf_login.py` implements retry logic for robust authentication:

1. **Environment Variable Detection**: The system checks for `HF_TOKEN` environment variable at startup
2. **Automatic Retry Logic**: If login fails, the system retries every 0.5 seconds until successful
3. **Model Download Trigger**: Models are downloaded on first generation request if not already cached

HuggingFace Authentication Implementation Flow:

```mermaid
flowchart TD
    startup["`demo_gradio.py` startup"] --> hf_login_check["`hf_login.py` checks `os.environ.get('HF_TOKEN')`"]
    hf_login_check --> token_exists{"hf_token is not None?"}
    token_exists -->|"Yes"| retry_loop["`login(token)` with retry loop"]
    token_exists -->|"No"| no_auto_login["No automatic login"]
    retry_loop --> hf_login_attempt["`huggingface_hub.login(token)`"]
    hf_login_attempt --> login_success{"Login successful?"}
    login_success -->|"Yes"| ready["Ready for model downloads"]
    login_success -->|"No"| sleep_retry["`time.sleep(0.5)` then retry"]
    sleep_retry --> hf_login_attempt
    no_auto_login --> manual_auth["Manual authentication when needed"]
    ready --> model_download["Download HunyuanVideoTransformer3D and VAE models"]
    manual_auth --> model_download
```

Sources: [diffusers_helper/hf_login.py:1-22]()

## First Run Process

### Starting the Application

FramePack provides two main interfaces: the standard FramePack interface and the newer FramePack-F1 interface. Choose the appropriate startup method for your platform:

#### Windows:
1. Run `update.bat` to ensure you have the latest version (critical for bug fixes)
2. Run `run.bat` to start the standard FramePack interface

#### Linux:
Start the standard interface:
```bash
python demo_gradio.py
```

Start the FramePack-F1 interface:
```bash
python demo_gradio_f1.py
```

**Command Line Options:**
- `--share`: Enable remote access via public URL
- `--port`: Specify custom port number
- `--server`: Set server address for network access

Application Startup and Model Loading Sequence:

```mermaid
sequenceDiagram
    participant User
    participant demo_gradio as "demo_gradio.py"
    participant hf_login as "hf_login.py"
    participant HF as "Hugging Face Hub"
    participant ModelLoader as "Model Loading System"
    participant GradioUI as "Gradio Interface"
    
    User->>demo_gradio: Execute startup script
    demo_gradio->>hf_login: Import and check HF_TOKEN
    hf_login->>HF: Authenticate if token exists
    demo_gradio->>ModelLoader: Initialize model loading system
    
    alt First run or missing models
        ModelLoader->>HF: Download HunyuanVideoTransformer3D (~13B params)
        ModelLoader->>HF: Download HunyuanVideo VAE
        ModelLoader->>HF: Download text encoders (LLaMA + CLIP)
        HF->>ModelLoader: Stream model files (~30GB total)
    end
    
    ModelLoader->>demo_gradio: Models ready
    demo_gradio->>GradioUI: Launch web interface
    GradioUI->>User: Open browser to localhost:7860
```

Sources: [README.md:49-73]()

### Interface Overview

The Gradio web interface provides a streamlined layout for progressive video generation. The interface automatically opens at `localhost:7860` and displays real-time generation progress through latent previews.

FramePack Gradio Interface Architecture:

```mermaid
graph TD
    subgraph "gradio_interface"
        subgraph "input_components"
            image_upload["`gr.Image()` upload component"]
            text_prompt["`gr.Textbox()` for prompt input"]
            negative_prompt["`gr.Textbox()` for negative prompt"]
            teacache_toggle["`gr.Checkbox()` TeaCache enable"]
            video_length["`gr.Slider()` video duration"]
            cfg_scale["`gr.Slider()` CFG scale"]
            steps_slider["`gr.Slider()` diffusion steps"]
            generate_btn["`gr.Button()` Start Generation"]
        end
        
        subgraph "output_components"
            video_output["`gr.Video()` final MP4 output"]
            latent_gallery["`gr.Gallery()` latent previews"]
            progress_bars["`gr.Progress()` section progress"]
            status_text["`gr.Textbox()` generation status"]
        end
        
        subgraph "generation_pipeline"
            framepack_engine["FramePack Engine"]
            hunyuan_models["HunyuanVideoTransformer3D"]
            memory_manager["DynamicSwapInstaller"]
        end
    end
    
    generate_btn --> framepack_engine
    image_upload --> framepack_engine
    text_prompt --> framepack_engine
    teacache_toggle --> framepack_engine
    video_length --> framepack_engine
    
    framepack_engine --> progress_bars
    framepack_engine --> latent_gallery
    framepack_engine --> video_output
    framepack_engine --> hunyuan_models
    framepack_engine --> memory_manager
```

**Key Interface Features:**
- **Progressive Rendering**: Latent previews update in real-time as each frame section is generated
- **Section-Based Progress**: Individual progress bars for each video section
- **Memory Status**: Dynamic memory usage indicators
- **TeaCache Toggle**: Real-time optimization control for speed vs quality tradeoff

Sources: [README.md:84-95]()

## Recommended Sanity Checks

Before creating your own videos, it's highly recommended to perform these sanity checks to verify your setup is working correctly.

### Basic Image-to-Video Test

This test verifies basic functionality with default settings:

1. Download the test image from the README
2. Enter this prompt: `The man dances energetically, leaping mid-air with fluid arm swings and quick footwork.`
3. Use default parameters with TeaCache turned off
4. Start generation and wait for the 5-second video to complete

**Important Note**: Since FramePack uses next-frame-section prediction, videos are generated incrementally. If you initially see a shorter video (e.g., 1 second), this is normal - wait for more sections to complete.

Sources: [README.md:88-134]()

### TeaCache Comparison Test

This test demonstrates how TeaCache optimization affects results:

1. Download the test image from the README
2. Use prompt: `The girl dances gracefully, with clear movements, full of charm.`
3. Run generation first with TeaCache off, then with TeaCache on
4. Compare the results to understand the quality-speed tradeoff

The test helps you understand why you might want to use TeaCache for quick tests but disable it for final high-quality outputs.

Sources: [README.md:135-196]()

### Long Video Generation Test

This test verifies that your system can handle longer video generation:

1. Download the test image from the README
2. Use prompt: `The girl dances gracefully, with clear movements, full of charm.`
3. Set video length to 60 seconds
4. Start generation and monitor progress

Successful completion indicates your system can handle longer videos with proper memory management.

Sources: [README.md:197-250]()

## Configuration Options

### TeaCache Configuration

TeaCache is FramePack's optimization system that skips redundant computation when frame changes are below a threshold. This provides significant performance improvements with minimal quality impact in most cases.

**TeaCache Performance Characteristics:**

| Setting | Speed (RTX 4090) | Speed (Laptop GPU) | Quality Impact | Use Case |
|---------|------------------|-------------------|----------------|----------|
| TeaCache Enabled | ~1.5 seconds/frame | ~6-12 seconds/frame | Minimal in 70% of cases | Rapid iteration and testing |
| TeaCache Disabled | ~2.5 seconds/frame | ~10-20 seconds/frame | Maximum quality | Final production outputs |

**Technical Implementation:**
- TeaCache analyzes frame-to-frame changes in latent space
- When changes fall below threshold, computation is skipped for that section
- Results in ~40% speedup with quality preservation in most scenarios
- Hardware-dependent: some GPUs show different sensitivity to TeaCache optimizations

**Configuration Recommendations:**
- **Development Phase**: Enable TeaCache for faster iteration cycles
- **Production Phase**: Disable TeaCache for highest quality final outputs
- **Quality Comparison**: Always test both settings for critical projects

TeaCache Impact Analysis Flow:

```mermaid
flowchart TD
    frame_section["Next frame section generation"] --> teacache_check{"TeaCache enabled?"}
    teacache_check -->|"No"| full_diffusion["Full diffusion computation"]
    teacache_check -->|"Yes"| change_analysis["Analyze latent space changes"]
    change_analysis --> threshold_check{"Change < threshold?"}
    threshold_check -->|"Yes"| skip_computation["Skip redundant computation"]
    threshold_check -->|"No"| full_diffusion
    skip_computation --> speed_gain["~40% speed improvement"]
    full_diffusion --> max_quality["Maximum quality output"]
    speed_gain --> frame_output["Frame section output"]
    max_quality --> frame_output
```

Sources: [README.md:142-205]()

### Video Length Configuration

One of FramePack's key innovations is maintaining constant memory usage regardless of video length:

| Setting | Description | Required VRAM |
|---------|-------------|---------------|
| 5-10 seconds | Short test videos | 6GB minimum |
| 30 seconds | Medium-length videos | 6GB minimum |
| 60 seconds | Full-length videos (1800 frames at 30fps) | 6GB minimum |

Unlike traditional video diffusion models, FramePack can generate videos of any length with the same memory footprint thanks to its context compression architecture.

Sources: [README.md:21-37](), [README.md:197-250]()

## Memory Management System

FramePack implements sophisticated memory management through the `DynamicSwapInstaller` system, enabling 13B parameter models to run efficiently on consumer hardware with as little as 6GB VRAM.

**Core Memory Management Components:**

| Component | Function | Memory Impact |
|-----------|----------|---------------|
| `DynamicSwapInstaller` | Automatic CPU↔GPU model swapping | Reduces peak VRAM usage by 60-80% |
| Context Compression | Maintains constant context length | Prevents memory growth with video length |
| Progressive Generation | Section-by-section processing | Constant memory footprint regardless of video duration |
| VAE Tiling | Splits large frames into tiles | Enables high-resolution processing on low VRAM |

**Memory Allocation Strategy:**

```mermaid
flowchart TD
    init_generation["Initialize video generation"] --> vram_check["`torch.cuda.get_device_properties()` check available VRAM"]
    
    vram_check --> vram_decision{"Available VRAM >= 60GB?"}
    
    vram_decision -->|"Yes"| high_vram_mode["High VRAM Mode"]
    vram_decision -->|"No"| low_vram_mode["Low VRAM Mode"]
    
    high_vram_mode --> load_all_models["Load all models simultaneously:<br/>- HunyuanVideoTransformer3D<br/>- HunyuanVideo VAE<br/>- Text encoders (LLaMA + CLIP)"]
    
    low_vram_mode --> dynamic_swap_init["`DynamicSwapInstaller` initialization"]
    dynamic_swap_init --> pipeline_stage_check["Check current pipeline stage"]
    
    pipeline_stage_check --> text_encoding_stage{"Text encoding stage?"}
    text_encoding_stage -->|"Yes"| load_text_encoders["Load text encoders to GPU<br/>Swap others to CPU"]
    text_encoding_stage -->|"No"| diffusion_stage{"Diffusion stage?"}
    
    diffusion_stage -->|"Yes"| load_transformer["Load HunyuanVideoTransformer3D to GPU<br/>Swap others to CPU"]
    diffusion_stage -->|"No"| vae_stage{"VAE decode stage?"}
    
    vae_stage -->|"Yes"| load_vae["Load HunyuanVideo VAE to GPU<br/>Swap others to CPU"]
    
    load_all_models --> parallel_processing["Parallel processing<br/>Maximum speed"]
    load_text_encoders --> sequential_processing["Sequential processing<br/>Memory optimized"]
    load_transformer --> sequential_processing
    load_vae --> sequential_processing
    
    parallel_processing --> video_output["Generated video output"]
    sequential_processing --> video_output
```

**Constant Context Compression:**
- Traditional video diffusion: Memory usage grows linearly with video length
- FramePack: Constant 6GB minimum regardless of 5-second or 60-second video
- Implementation: Context compression maintains fixed-size attention windows
- Result: 1800-frame videos (60 seconds at 30fps) use same memory as 150-frame videos (5 seconds)

Sources: [README.md:11-42]()

## Prompt Engineering for First Runs

For your first runs, it's recommended to use simple, motion-focused prompts. The ideal format follows this pattern:

> The [subject] [action verb] [adverb], with [descriptive details].

Examples of effective prompts:
- `The girl dances gracefully, with clear movements, full of charm.`
- `The man dances energetically, leaping mid-air with fluid arm swings and quick footwork.`

The README suggests using ChatGPT with a specific template to generate effective motion prompts for your images.

Sources: [README.md:436-469]()

## Troubleshooting First Run Issues

| Issue | Possible Cause | Solution | Code Reference |
|-------|---------------|----------|----------------|
| Models fail to download | HuggingFace authentication failure | Check `HF_TOKEN` environment variable; verify internet connection | `diffusers_helper/hf_login.py` retry loop |
| Generation extremely slow | TeaCache disabled + hardware limitations | Enable TeaCache in Gradio interface; check GPU utilization | TeaCache toggle in `demo_gradio.py` |
| Out of memory errors | Insufficient free VRAM | Close other GPU applications; `DynamicSwapInstaller` will adapt automatically | Memory management in core pipeline |
| Results differ from examples | Hardware floating-point precision differences | Expected behavior; different GPUs produce slightly different results | Hardware-specific computation variations |
| Video generation stops early | Resource exhaustion or system limits | Monitor system resources; enable TeaCache; check available disk space | Progressive generation pipeline |
| `demo_gradio.py` fails to start | Missing dependencies or CUDA issues | Verify PyTorch CUDA installation; check `requirements.txt` dependencies | Startup initialization in `demo_gradio.py` |
| Attention backend errors | Incompatible attention implementation | Use default PyTorch attention; avoid sage-attention on incompatible hardware | Attention system selection |

Sources: [README.md:88-134]()

After completing the first run configuration and sanity checks, you can proceed to more advanced usage described in [Basic Usage](#4.1) and [Parameters & Settings](#4.2).

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_gradio.py](demo_gradio.py)
- [demo_gradio_f1.py](demo_gradio_f1.py)

</details>



This document provides comprehensive instructions for using FramePack to generate videos from images through the web interface. It covers both the standard FramePack and FramePack-F1 variants, parameter configuration, and optimization strategies for different hardware configurations.

For technical details about the underlying architecture, see [Architecture](#2). For installation instructions, see [Installation & Setup](#3). For advanced optimization techniques, see [Advanced Topics](#6).

## Interface Overview

FramePack provides two web-based interfaces accessible through Gradio:

| Interface | Model | Purpose |
|-----------|-------|---------|
| `demo_gradio.py` | `lllyasviel/FramePackI2V_HY` | Standard FramePack with inverted sampling |
| `demo_gradio_f1.py` | `lllyasviel/FramePack_F1_I2V_HY_20250503` | FramePack-F1 variant with forward sampling |

Both interfaces share the same core functionality but use different sampling strategies and model checkpoints.

**Interface Architecture**

```mermaid
graph TB
    subgraph "Web Interface Layer"
        GradioUI["Gradio Interface<br/>demo_gradio.py / demo_gradio_f1.py"]
        InputControls["Input Controls<br/>Image Upload + Parameters"]
        ProgressDisplay["Progress Display<br/>Real-time feedback"]
    end
    
    subgraph "Processing Pipeline"
        WorkerFunction["worker() function<br/>Main processing loop"]
        AsyncStream["AsyncStream<br/>thread_utils.py"]
        ProcessFunction["process() function<br/>UI coordination"]
    end
    
    subgraph "Generation Components"
        TextEncoding["Text Encoding<br/>LlamaModel + CLIPTextModel"]
        ImageProcessing["Image Processing<br/>VAE + CLIP Vision"]
        SamplingLoop["Sampling Loop<br/>Progressive sections"]
    end
    
    GradioUI --> InputControls
    GradioUI --> ProgressDisplay
    InputControls --> ProcessFunction
    ProcessFunction --> AsyncStream
    AsyncStream --> WorkerFunction
    WorkerFunction --> TextEncoding
    WorkerFunction --> ImageProcessing
    WorkerFunction --> SamplingLoop
    SamplingLoop --> ProgressDisplay
```

Sources: [demo_gradio.py:358-409](), [demo_gradio_f1.py:340-390]()

## Basic Workflow

The video generation process follows a consistent pattern across both interfaces:

**Generation Pipeline Flow**

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant ProcessFunc as "process()"
    participant WorkerFunc as "worker()"
    participant Models as "AI Models"
    
    User->>GradioUI: Upload image + set parameters
    User->>GradioUI: Click "Start Generation"
    GradioUI->>ProcessFunc: Call process() with inputs
    ProcessFunc->>WorkerFunc: Launch async worker()
    
    WorkerFunc->>Models: Text encoding (LLaMA + CLIP)
    WorkerFunc->>Models: Image processing (VAE + CLIP Vision)
    
    loop Progressive Sections
        WorkerFunc->>Models: Generate latent section
        WorkerFunc->>GradioUI: Update progress with preview
        WorkerFunc->>Models: Decode to video frames
        WorkerFunc->>GradioUI: Output intermediate MP4
    end
    
    WorkerFunc->>GradioUI: Final video output
    GradioUI->>User: Display completed video
```

Sources: [demo_gradio.py:318-344](), [demo_gradio.py:102-316]()

### Step-by-Step Usage

1. **Image Input**: Upload an input image using the `gr.Image` component [demo_gradio.py:363]()
2. **Prompt Configuration**: Enter a text prompt describing the desired motion [demo_gradio.py:364]()
3. **Parameter Adjustment**: Configure generation parameters (see [Parameters & Settings](#4.2))
4. **Generation Start**: Click "Start Generation" to begin processing [demo_gradio.py:369]()
5. **Progress Monitoring**: Watch real-time progress updates and latent previews [demo_gradio.py:391-395]()
6. **Output Review**: Download the generated MP4 video from the interface [demo_gradio.py:392]()

## Core Parameters

The interface exposes several critical parameters that control the generation process:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `total_second_length` | Slider | 1-120 | 5 | Video duration in seconds |
| `steps` | Slider | 1-100 | 25 | Diffusion sampling steps |
| `gs` (Distilled CFG Scale) | Slider | 1.0-32.0 | 10.0 | Guidance strength |
| `seed` | Number | Any integer | 31337 | Random seed for reproducibility |
| `use_teacache` | Checkbox | True/False | True | Enable TeaCache optimization |
| `gpu_memory_preservation` | Slider | 6-128 | 6 | Reserved GPU memory (GB) |
| `mp4_crf` | Slider | 0-100 | 16 | Video compression quality |

**Parameter Processing Flow**

```mermaid
graph TB
    subgraph "Input Parameters"
        TotalLength["total_second_length<br/>Video duration"]
        WindowSize["latent_window_size<br/>Section size (hidden)"]
        Steps["steps<br/>Sampling iterations"]
        TeaCache["use_teacache<br/>Optimization toggle"]
    end
    
    subgraph "Computed Values"
        TotalSections["total_latent_sections<br/>(duration * 30) / (window * 4)"]
        NumFrames["num_frames<br/>window * 4 - 3"]
        LatentPaddings["latent_paddings<br/>Section sequence"]
    end
    
    subgraph "Processing Logic"
        SectionLoop["Section Processing Loop<br/>worker() main logic"]
        MemoryMgmt["Memory Management<br/>High/Low VRAM modes"]
        TeaCacheInit["TeaCache Initialization<br/>transformer.initialize_teacache()"]
    end
    
    TotalLength --> TotalSections
    WindowSize --> TotalSections
    WindowSize --> NumFrames
    TotalSections --> LatentPaddings
    
    TotalSections --> SectionLoop
    TeaCache --> TeaCacheInit
    Steps --> TeaCacheInit
    
    SectionLoop --> MemoryMgmt
```

Sources: [demo_gradio.py:104-105](), [demo_gradio.py:181](), [demo_gradio.py:187-194]()

### Hidden Parameters

Several parameters are hidden from the user interface but can be modified by advanced users:

- `latent_window_size`: Fixed at 9, controls section size [demo_gradio.py:379]()
- `cfg`: CFG scale, fixed at 1.0 [demo_gradio.py:382]()
- `rs`: CFG rescale, fixed at 0.0 [demo_gradio.py:384]()
- `n_prompt`: Negative prompt, unused [demo_gradio.py:375]()

## Memory Management Modes

FramePack automatically detects available GPU memory and operates in two distinct modes:

**Memory Mode Detection**

```mermaid
graph TD
    MemCheck["get_cuda_free_memory_gb(gpu)<br/>Check available VRAM"]
    
    HighVRAM{"free_mem_gb > 60"}
    
    subgraph "High-VRAM Mode (>60GB)"
        LoadAll["Load all models to GPU<br/>text_encoder.to(gpu)<br/>vae.to(gpu)<br/>transformer.to(gpu)"]
        NoSwapping["No dynamic swapping<br/>Best performance"]
    end
    
    subgraph "Low-VRAM Mode (≤60GB)"
        DynamicSwap["DynamicSwapInstaller.install_model()<br/>Enable CPU↔GPU swapping"]
        VAEOptim["vae.enable_slicing()<br/>vae.enable_tiling()"]
        SeqLoading["Sequential model loading<br/>load_model_as_complete()"]
    end
    
    MemCheck --> HighVRAM
    HighVRAM -->|Yes| LoadAll
    HighVRAM -->|No| DynamicSwap
    
    LoadAll --> NoSwapping
    DynamicSwap --> VAEOptim
    DynamicSwap --> SeqLoading
```

Sources: [demo_gradio.py:43-47](), [demo_gradio.py:66-94]()

### Low-VRAM Optimizations

For systems with limited GPU memory, FramePack implements several optimization strategies:

1. **Dynamic Model Swapping**: Using `DynamicSwapInstaller` for CPU↔GPU model transfers [demo_gradio.py:86-88]()
2. **VAE Memory Optimization**: Enabling slicing and tiling to reduce memory usage [demo_gradio.py:67-68]()
3. **Sequential Loading**: Loading models only when needed using `load_model_as_complete()` [demo_gradio.py:154]()
4. **Memory Preservation**: Configurable memory reservation via `gpu_memory_preservation` parameter [demo_gradio.py:216]()

## Progressive Generation Process

FramePack's core innovation is progressive video generation, processing videos in sections rather than all at once:

**Progressive Section Processing (Standard FramePack)**

```mermaid
graph TB
    subgraph "Section Planning"
        CalcSections["Calculate total_latent_sections<br/>(duration * 30) / (window * 4)"]
        GenPaddings["Generate latent_paddings<br/>Reverse sequence [3,2,2,...,1,0]"]
    end
    
    subgraph "Per-Section Processing"
        SetupIndices["Setup tensor indices<br/>clean_latent_indices, latent_indices"]
        LoadModels["Load models to GPU<br/>Memory management"]
        SampleSection["sample_hunyuan()<br/>Generate latent section"]
        DecodeSection["VAE decode<br/>Convert latents to pixels"]
        AppendVideo["soft_append_bcthw()<br/>Merge with existing frames"]
    end
    
    subgraph "Output Management"
        SaveMP4["save_bcthw_as_mp4()<br/>Write intermediate video"]
        UpdateProgress["Update UI progress<br/>Real-time feedback"]
    end
    
    CalcSections --> GenPaddings
    GenPaddings --> SetupIndices
    
    SetupIndices --> LoadModels
    LoadModels --> SampleSection
    SampleSection --> DecodeSection
    DecodeSection --> AppendVideo
    AppendVideo --> SaveMP4
    SaveMP4 --> UpdateProgress
```

Sources: [demo_gradio.py:187-194](), [demo_gradio.py:196-305]()

### Section Indexing System

The progressive generation uses a sophisticated indexing system to manage overlapping frames:

```python
# From demo_gradio.py:206-208
indices = torch.arange(0, sum([1, latent_padding_size, latent_window_size, 1, 2, 16])).unsqueeze(0)
clean_latent_indices_pre, blank_indices, latent_indices, clean_latent_indices_post, clean_latent_2x_indices, clean_latent_4x_indices = indices.split([1, latent_padding_size, latent_window_size, 1, 2, 16], dim=1)
```

This creates overlapping sections that ensure temporal coherence between generated segments.

## TeaCache Optimization

TeaCache is FramePack's performance optimization system that skips redundant computations:

**TeaCache Integration**

```mermaid
graph TB
    subgraph "TeaCache Control"
        CheckboxUI["use_teacache checkbox<br/>User toggle"]
        InitTeaCache["transformer.initialize_teacache()<br/>Setup optimization"]
    end
    
    subgraph "Optimization Logic"
        EnabledPath["enable_teacache=True<br/>num_steps=steps"]
        DisabledPath["enable_teacache=False<br/>Full computation"]
    end
    
    subgraph "Performance Impact"
        SpeedGain["~1.5s vs 2.5s per frame<br/>Significant speedup"]
        QualityTrade["Slight quality reduction<br/>Especially hands/fingers"]
    end
    
    CheckboxUI --> InitTeaCache
    InitTeaCache --> EnabledPath
    InitTeaCache --> DisabledPath
    
    EnabledPath --> SpeedGain
    EnabledPath --> QualityTrade
    DisabledPath --> QualityTrade
```

Sources: [demo_gradio.py:218-221](), [demo_gradio.py:373]()

### TeaCache Usage Guidelines

- **Enable TeaCache** for faster generation when quality requirements are moderate
- **Disable TeaCache** for highest quality output, especially for scenes with detailed hand movements
- TeaCache provides approximately 40% speed improvement with minimal quality impact for most scenes

## Real-Time Progress Feedback

FramePack provides comprehensive progress monitoring through the `AsyncStream` system:

**Progress Update Flow**

```mermaid
graph TB
    subgraph "Worker Thread"
        GenerationStep["Generation step<br/>Sampling iteration"]
        CallbackFunc["callback(d)<br/>Progress callback"]
        PreviewGen["vae_decode_fake()<br/>Generate preview"]
    end
    
    subgraph "Stream Communication"
        OutputQueue["stream.output_queue<br/>Thread-safe queue"]
        ProgressPush["push('progress', data)<br/>Send update"]
    end
    
    subgraph "UI Updates"
        ProgressBar["Progress bar HTML<br/>make_progress_bar_html()"]
        PreviewImage["Latent preview image<br/>Real-time visual"]
        StatusText["Status description<br/>Frame count, duration"]
    end
    
    GenerationStep --> CallbackFunc
    CallbackFunc --> PreviewGen
    PreviewGen --> ProgressPush
    ProgressPush --> OutputQueue
    
    OutputQueue --> ProgressBar
    OutputQueue --> PreviewImage
    OutputQueue --> StatusText
```

Sources: [demo_gradio.py:223-239](), [demo_gradio.py:337-339]()

### Progress Information

The interface displays several types of real-time information:

1. **Sampling Progress**: Current step out of total steps [demo_gradio.py:235-236]()
2. **Frame Count**: Total generated frames and video duration [demo_gradio.py:237]()
3. **Visual Preview**: Decoded latent preview showing current generation [demo_gradio.py:224-228]()
4. **Section Status**: Which section is currently being processed [demo_gradio.py:204]()

## Command Line Options

Both interfaces support command line arguments for deployment configuration:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--share` | Flag | False | Enable Gradio sharing |
| `--server` | String | '0.0.0.0' | Server bind address |
| `--port` | Integer | None | Server port |
| `--inbrowser` | Flag | False | Auto-open browser |

**Recommended Configurations**:
- **Windows Desktop**: `--server 127.0.0.1 --inbrowser`
- **Linux Server**: `--server 127.0.0.1` or default
- **Remote Access**: `--share` for temporary public access

Sources: [demo_gradio.py:31-40](), [demo_gradio.py:404-409]()

## Output Management

Generated videos are automatically saved to the `./outputs/` directory with timestamped filenames:

```python
# From demo_gradio.py:107, 296
job_id = generate_timestamp()
output_filename = os.path.join(outputs_folder, f'{job_id}_{total_generated_latent_frames}.mp4')
```

The system generates intermediate outputs during processing, allowing users to see partial results as generation progresses. Final videos are saved at 30 FPS with configurable compression via the `mp4_crf` parameter.

Sources: [demo_gradio.py:98-99](), [demo_gradio.py:296-298](), [demo_gradio.py:388]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_gradio.py](demo_gradio.py)
- [demo_gradio_f1.py](demo_gradio_f1.py)

</details>



This document covers the fundamental steps for generating videos using FramePack's Gradio web interface. It focuses on the essential workflow from uploading an input image to receiving a generated video, including understanding the progressive generation process and basic parameter configuration.

For installation instructions, see [Installation & Setup](#3). For detailed parameter explanations, see [Parameters & Settings](#4.2). For performance optimization strategies, see [Performance Optimization](#4.4).

## Starting the Interface

After installation, FramePack provides two main interfaces accessible through Python scripts:

| Interface | Script | Model | Purpose |
|-----------|--------|-------|---------|
| Standard FramePack | `demo_gradio.py` | `FramePackI2V_HY` | Main interface with full feature set |
| FramePack-F1 | `demo_gradio_f1.py` | `FramePack_F1_I2V_HY_20250503` | Alternative model variant |

To launch the standard interface:
```bash
python demo_gradio.py
```

The interface supports command-line arguments for network configuration:
- `--share`: Creates a public Gradio link
- `--server`: Sets server address (default: `0.0.0.0`)
- `--port`: Specifies port number
- `--inbrowser`: Automatically opens browser

**Interface Initialization Flow**

```mermaid
sequenceDiagram
    participant User
    participant Script["demo_gradio.py"]
    participant Models["Model Components"]
    participant GPU["GPU Memory"]
    participant Interface["Gradio Interface"]
    
    User->>Script: "python demo_gradio.py"
    Script->>Models: "Load text_encoder, vae, transformer"
    Script->>GPU: "Check VRAM (get_cuda_free_memory_gb)"
    
    alt "High VRAM Mode (>60GB)"
        Script->>GPU: "Load all models to GPU"
    else "Low VRAM Mode (≤60GB)"
        Script->>Models: "DynamicSwapInstaller.install_model"
        Script->>Models: "Keep models on CPU"
    end
    
    Script->>Interface: "Launch Gradio web interface"
    Interface->>User: "Web UI available at localhost"
```

Sources: [demo_gradio.py:43-94](), [demo_gradio.py:404-409]()

## Core Generation Workflow

The basic video generation process follows a consistent pattern regardless of the chosen interface or parameters.

**Step-by-Step Generation Process**

```mermaid
flowchart TD
    A["Upload Image"] --> B["Write Prompt"]
    B --> C["Configure Parameters"]
    C --> D["Click 'Start Generation'"]
    
    D --> E["Text Encoding Phase"]
    E --> F["Image Processing Phase"] 
    F --> G["VAE Encoding Phase"]
    G --> H["CLIP Vision Encoding"]
    
    H --> I["Progressive Sampling Loop"]
    I --> J["Generate Frame Section"]
    J --> K["Update Progress Display"]
    K --> L["Decode & Append Video"]
    
    L --> M{"More Sections?"}
    M -->|Yes| I
    M -->|No| N["Final MP4 Output"]
    
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [demo_gradio.py:102-315]()

## Understanding the Interface Layout

The Gradio interface consists of two main columns with distinct purposes:

**Left Column - Input Controls:**
- `input_image`: Image upload component for the starting frame
- `prompt`: Text description of desired motion/action
- `start_button`/`end_button`: Generation control buttons
- Parameter sliders and checkboxes for configuration

**Right Column - Output Display:**
- `result_video`: Main video output player
- `preview_image`: Real-time latent preview during generation
- `progress_desc`: Textual progress information
- `progress_bar`: Visual progress indicator

**Interface Component Flow**

```mermaid
graph LR
    subgraph "Input Column"
        A["input_image<br/>(gr.Image)"] 
        B["prompt<br/>(gr.Textbox)"]
        C["start_button<br/>(gr.Button)"]
        D["Parameter Controls<br/>(various gr components)"]
    end
    
    subgraph "Process Function"
        E["process()<br/>Main handler"]
        F["worker()<br/>Background task"]
        G["AsyncStream<br/>Communication"]
    end
    
    subgraph "Output Column"
        H["result_video<br/>(gr.Video)"]
        I["preview_image<br/>(gr.Image)"]
        J["progress_bar<br/>(gr.HTML)"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
```

Sources: [demo_gradio.py:359-401]()

## Progressive Generation and Real-Time Feedback

FramePack's key innovation is progressive video generation, where videos are built section by section rather than all at once. This provides continuous visual feedback and enables generation of videos of arbitrary length.

### Generation Phases

Each section goes through these phases:

1. **Text Encoding**: Converting prompt to model embeddings using `encode_prompt_conds()`
2. **Image Processing**: Resizing and cropping input image with `resize_and_center_crop()`
3. **VAE Encoding**: Converting pixels to latents using `vae_encode()`
4. **CLIP Vision**: Processing image through `hf_clip_vision_encode()`
5. **Sampling**: Generating new latent frames via `sample_hunyuan()`
6. **Decoding**: Converting latents back to pixels with `vae_decode()`

### Callback System

During sampling, the `callback()` function provides real-time updates:

```mermaid
sequenceDiagram
    participant Sampler["sample_hunyuan()"]
    participant Callback["callback()"]
    participant Preview["preview processing"]
    participant Stream["AsyncStream"]
    participant UI["Gradio Interface"]
    
    loop "Each Sampling Step"
        Sampler->>Callback: "Pass denoised latents"
        Callback->>Preview: "vae_decode_fake()"
        Preview->>Callback: "Processed preview image"
        Callback->>Stream: "Push progress update"
        Stream->>UI: "Update preview_image & progress_bar"
        UI->>User: "Display real-time progress"
    end
```

The callback reports:
- Current sampling step progress
- Total generated frames count
- Video length in seconds
- Visual preview of the next section being generated

Sources: [demo_gradio.py:223-239](), [demo_gradio.py:204-220]()

## Essential Parameters for Beginners

While FramePack has many configurable parameters, beginners should focus on these key settings:

| Parameter | Purpose | Recommended Values | Notes |
|-----------|---------|-------------------|-------|
| `use_teacache` | Speed optimization | `True` for testing, `False` for quality | Trades quality for ~40% speed improvement |
| `total_second_length` | Video duration | `5-10` seconds initially | Longer videos take proportionally more time |
| `seed` | Reproducibility | Any integer | Same seed + settings = same result |
| `steps` | Generation quality | `25` (default) | Higher = better quality but slower |
| `gs` (Distilled CFG Scale) | Prompt adherence | `10.0` (default) | Controls how closely video follows prompt |

### Memory Management Parameters

For users with limited GPU memory:

- `gpu_memory_preservation`: Increase from `6` if experiencing out-of-memory errors
- The system automatically detects VRAM and switches between high-VRAM (>60GB) and low-VRAM modes

**Memory Mode Selection**

```mermaid
flowchart TD
    A["System Startup"] --> B["get_cuda_free_memory_gb()"]
    B --> C{"VRAM > 60GB?"}
    
    C -->|Yes| D["High-VRAM Mode"]
    D --> E["Load all models to GPU"]
    E --> F["Faster generation"]
    
    C -->|No| G["Low-VRAM Mode"] 
    G --> H["DynamicSwapInstaller"]
    H --> I["CPU↔GPU model swapping"]
    I --> J["Slower but functional"]
    
    style D fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#fbb,stroke:#333,stroke-width:2px
```

Sources: [demo_gradio.py:43-94](), [demo_gradio.py:385-388]()

## Monitoring Generation Progress

FramePack provides comprehensive progress information during generation:

### Progress Indicators

1. **Phase Labels**: Text descriptions like "Text encoding...", "VAE encoding...", "Start sampling..."
2. **Progress Bar**: Visual percentage indicator for current sampling phase
3. **Frame Counter**: Running total of generated frames
4. **Time Estimation**: Current video length in seconds at 30 FPS
5. **Latent Preview**: Real-time visualization of the section being generated

### Expected Timing

Generation speed varies significantly by hardware:
- **RTX 4090 Desktop**: ~1.5-2.5 seconds per frame
- **Laptop GPUs (3060/3070Ti)**: ~4-8x slower than desktop
- **Memory-constrained systems**: Additional overhead from model swapping

The system generates videos in sections, so users see partial results immediately rather than waiting for the complete video.

Sources: [README.md:43-45](), [demo_gradio.py:234-238]()

---

# Page: Parameters & Settings

# Parameters & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_gradio.py](demo_gradio.py)
- [demo_gradio_f1.py](demo_gradio_f1.py)

</details>



This page provides technical documentation for all configurable parameters in FramePack's Gradio interfaces. The parameters control video generation behavior, memory management, and output quality. For basic usage, see [Basic Usage](#4.1), and for performance optimization strategies, see [Performance Optimization](#4.4).

## Parameter Categories and Code Mapping

FramePack exposes parameters through two main interfaces: the standard `demo_gradio.py` and the F1 variant `demo_gradio_f1.py`. Parameters are passed to the `worker()` function which orchestrates the generation pipeline.

### Parameter Flow Architecture
```mermaid
flowchart TD
    GradioUI["gr.Interface Components<br/>demo_gradio.py:362-388"] --> ProcessFunc["process()<br/>demo_gradio.py:318"]
    ProcessFunc --> WorkerFunc["worker()<br/>demo_gradio.py:103"]
    
    WorkerFunc --> TextEncoding["encode_prompt_conds()<br/>Text Processing"]
    WorkerFunc --> VAEEncoding["vae_encode()<br/>Image Processing"]
    WorkerFunc --> TeaCacheInit["transformer.initialize_teacache()<br/>Lines 218-221"]
    WorkerFunc --> SamplingLoop["sample_hunyuan()<br/>Generation Loop"]
    WorkerFunc --> VideoOutput["save_bcthw_as_mp4()<br/>MP4 Export"]
    
    TeaCacheInit --> SamplingLoop
    SamplingLoop --> VAEDecoding["vae_decode()<br/>Latent to Pixel"]
    VAEDecoding --> VideoOutput
```

### Core Parameter Groups
```mermaid
flowchart LR
    subgraph "Input Parameters"
        InputImage["input_image<br/>gr.Image"]
        Prompt["prompt<br/>gr.Textbox"]
        Seed["seed<br/>gr.Number"]
    end
    
    subgraph "Generation Control"
        TeaCache["use_teacache<br/>gr.Checkbox"]
        Steps["steps<br/>gr.Slider"]
        VideoLength["total_second_length<br/>gr.Slider"]
    end
    
    subgraph "Memory Management"
        GPUMemory["gpu_memory_preservation<br/>gr.Slider"]
        WindowSize["latent_window_size<br/>gr.Slider (hidden)"]
    end
    
    subgraph "Output Control"
        MP4CRF["mp4_crf<br/>gr.Slider"]
        DistilledCFG["gs<br/>gr.Slider"]
    end
```

Sources: [demo_gradio.py:362-388](), [demo_gradio_f1.py:344-370]()

## Core Parameters

### input_image (gr.Image)

Input image component that provides the starting frame for video generation. The image undergoes preprocessing through `resize_and_center_crop()` and bucket resolution matching via `find_nearest_bucket()`.

**Component Definition**: [demo_gradio.py:363]()
**Processing Chain**: 
- `find_nearest_bucket(H, W, resolution=640)` - [demo_gradio.py:141]()
- `resize_and_center_crop()` - [demo_gradio.py:142]()  
- `vae_encode()` - [demo_gradio.py:156]()

**Technical Flow**: Image → NumPy array → PyTorch tensor → VAE latent space

### prompt (gr.Textbox)

Text prompt processed by dual text encoders (`LlamaModel` and `CLIPTextModel`) to generate conditioning vectors for the diffusion process.

**Component Definition**: [demo_gradio.py:364]()
**Processing Function**: `encode_prompt_conds()` - [demo_gradio.py:126]()
**Quick Prompts**: Predefined examples in `quick_prompts` array - [demo_gradio.py:350-353]()

**Technical Implementation**:
- LLaMA tokenization and encoding
- CLIP text processing  
- Prompt mask generation via `crop_or_pad_yield_mask(length=512)` - [demo_gradio.py:133]()

### total_second_length (gr.Slider)

Controls video duration and determines the number of latent sections to generate.

**Range**: 1-120 seconds
**Default**: 5 seconds
**Component Definition**: [demo_gradio.py:378]()
**Calculation**: `total_latent_sections = (total_second_length * 30) / (latent_window_size * 4)` - [demo_gradio.py:104]()

### seed (gr.Number)

Random seed for reproducible generation using PyTorch's Generator.

**Default**: 31337
**Component Definition**: [demo_gradio.py:376]()
**Usage**: `torch.Generator("cpu").manual_seed(seed)` - [demo_gradio.py:180]()

### use_teacache (gr.Checkbox)

Boolean flag controlling TeaCache optimization in the transformer model.

**Default**: True
**Component Definition**: [demo_gradio.py:373]()
**Implementation**: `transformer.initialize_teacache(enable_teacache=use_teacache, num_steps=steps)` - [demo_gradio.py:219]()

**TeaCache Activation Flow**:
```mermaid
flowchart TD
    UseTeaCache{use_teacache} --> InitTrue["transformer.initialize_teacache(<br/>enable_teacache=True,<br/>num_steps=steps)"]
    UseTeaCache --> InitFalse["transformer.initialize_teacache(<br/>enable_teacache=False)"]
    
    InitTrue --> OptimizedSampling["Optimized Diffusion Steps<br/>Skip redundant computation"]
    InitFalse --> FullSampling["Full Diffusion Steps<br/>Complete computation"]
    
    OptimizedSampling --> Result1["Faster generation<br/>Potential quality trade-off"]
    FullSampling --> Result2["Full quality<br/>Slower generation"]
```

Sources: [demo_gradio.py:363-378](), [demo_gradio.py:126](), [demo_gradio.py:141-156](), [demo_gradio.py:180](), [demo_gradio.py:218-221]()

## Advanced Parameters

### steps (gr.Slider)

Number of denoising steps in the diffusion sampling process, passed to `sample_hunyuan()`.

**Range**: 1-100
**Default**: 25
**Component Definition**: [demo_gradio.py:380]()
**Usage**: `num_inference_steps=steps` parameter in `sample_hunyuan()` - [demo_gradio.py:251]()
**Info Text**: "Changing this value is not recommended"

### gs (Distilled CFG Scale, gr.Slider)

Distilled guidance scale parameter controlling prompt adherence in the sampling process.

**Range**: 1.0-32.0  
**Default**: 10.0
**Component Definition**: [demo_gradio.py:383]()
**Usage**: `distilled_guidance_scale=gs` in `sample_hunyuan()` - [demo_gradio.py:248]()
**Info Text**: "Changing this value is not recommended"

### gpu_memory_preservation (gr.Slider)

Memory management parameter controlling GPU memory allocation during model operations.

**Range**: 6-128 GB
**Default**: 6 GB
**Component Definition**: [demo_gradio.py:386]()
**Usage**: `move_model_to_device_with_memory_preservation(transformer, target_device=gpu, preserved_memory_gb=gpu_memory_preservation)` - [demo_gradio.py:216]()

**Memory Management Flow**:
```mermaid
flowchart TD
    HighVRAM{high_vram<br/>free_mem_gb > 60} --> LoadAll["All models to GPU<br/>Lines 90-94"]
    HighVRAM --> DynamicSwap["DynamicSwapInstaller<br/>Lines 87-88"]
    
    DynamicSwap --> MemPreservation["move_model_to_device_with_memory_preservation()<br/>preserved_memory_gb parameter"]
    MemPreservation --> ModelSwapping["CPU ↔ GPU model transfers<br/>Based on memory pressure"]
    LoadAll --> StaticAllocation["Models remain on GPU<br/>No dynamic swapping"]
```

### mp4_crf (gr.Slider)

Constant Rate Factor for MP4 video compression, controlling output file quality vs size.

**Range**: 0-100
**Default**: 16  
**Component Definition**: [demo_gradio.py:388]()
**Usage**: `save_bcthw_as_mp4(history_pixels, output_filename, fps=30, crf=mp4_crf)` - [demo_gradio.py:298]()
**Info Text**: "Lower means better quality. 0 is uncompressed. Change to 16 if you get black outputs."

Sources: [demo_gradio.py:380-388](), [demo_gradio.py:216](), [demo_gradio.py:248-251](), [demo_gradio.py:298]()

## Hidden Parameters

Parameters with `visible=False` that affect generation but are not exposed in the default UI:

### latent_window_size (gr.Slider, hidden)

Frame section size for progressive generation, critical to FramePack's context compression architecture.

**Range**: 1-33
**Default**: 9
**Component Definition**: [demo_gradio.py:379]() with `visible=False`
**Technical Usage**: 
- `num_frames = latent_window_size * 4 - 3` - [demo_gradio.py:181]()
- Section calculation in progressive generation loop - [demo_gradio.py:196-305]()

### cfg (CFG Scale, gr.Slider, hidden)

Real guidance scale parameter for classifier-free guidance.

**Range**: 1.0-32.0
**Default**: 1.0
**Component Definition**: [demo_gradio.py:382]() with `visible=False`
**Usage**: `real_guidance_scale=cfg` in `sample_hunyuan()` - [demo_gradio.py:247]()

### rs (CFG Re-Scale, gr.Slider, hidden)

Guidance rescale parameter for CFG adjustment.

**Range**: 0.0-1.0
**Default**: 0.0
**Component Definition**: [demo_gradio.py:384]() with `visible=False`
**Usage**: `guidance_rescale=rs` in `sample_hunyuan()` - [demo_gradio.py:249]()

### n_prompt (Negative Prompt, gr.Textbox, hidden)

Negative prompt text for guidance away from unwanted content.

**Default**: "" (empty string)
**Component Definition**: [demo_gradio.py:375]() with `visible=False`
**Note**: Comment indicates "Not used" in current implementation
**Processing**: Still processed through `encode_prompt_conds()` when `cfg != 1` - [demo_gradio.py:131]()

**Hidden Parameter Implementation**:
```mermaid
flowchart TD
    HiddenParams["Hidden Parameters<br/>visible=False"] --> LatentWindow["latent_window_size=9<br/>Controls section size"]
    HiddenParams --> CFGScale["cfg=1.0<br/>Real guidance scale"]
    HiddenParams --> CFGRescale["rs=0.0<br/>Guidance rescale"]
    HiddenParams --> NegPrompt["n_prompt=''<br/>Negative conditioning"]
    
    LatentWindow --> FrameCalc["num_frames calculation<br/>Progressive generation"]
    CFGScale --> SamplingParams["sample_hunyuan() parameters"]
    CFGRescale --> SamplingParams
    NegPrompt --> ConditionalEncoding["encode_prompt_conds()<br/>when cfg != 1"]
```

Sources: [demo_gradio.py:375-384](), [demo_gradio.py:131](), [demo_gradio.py:181](), [demo_gradio.py:247-249]()

## Parameter Processing Pipeline

Technical flow showing how parameters are processed through the FramePack generation system:

### Parameter Validation and Processing Flow
```mermaid
sequenceDiagram
    participant GradioUI as "Gradio Interface<br/>Components"
    participant ProcessFunc as "process()<br/>demo_gradio.py:318"
    participant WorkerFunc as "worker()<br/>demo_gradio.py:103"
    participant AsyncStream as "AsyncStream<br/>Progress handling"
    participant Models as "Model Components"
    
    GradioUI->>ProcessFunc: Parameter array (ips)<br/>Line 399: [input_image, prompt, n_prompt, ...]
    ProcessFunc->>AsyncStream: Initialize stream
    ProcessFunc->>WorkerFunc: async_run(worker, *parameters)
    
    WorkerFunc->>WorkerFunc: Calculate total_latent_sections<br/>Line 104-105
    
    loop Text Encoding Phase
        WorkerFunc->>Models: encode_prompt_conds(prompt)<br/>Lines 126, 131
        WorkerFunc->>Models: crop_or_pad_yield_mask(length=512)<br/>Lines 133-134
    end
    
    loop Image Processing Phase  
        WorkerFunc->>WorkerFunc: find_nearest_bucket(H, W)<br/>Line 141
        WorkerFunc->>Models: vae_encode(input_image_pt)<br/>Line 156
        WorkerFunc->>Models: hf_clip_vision_encode()<br/>Line 165
    end
    
    loop Progressive Generation
        WorkerFunc->>Models: transformer.initialize_teacache()<br/>Lines 218-221
        WorkerFunc->>Models: sample_hunyuan(**sampling_params)<br/>Lines 241-270
        WorkerFunc->>Models: vae_decode(latents)<br/>Lines 285, 290
        WorkerFunc->>WorkerFunc: save_bcthw_as_mp4(crf=mp4_crf)<br/>Line 298
        WorkerFunc->>AsyncStream: Progress updates
    end
```

### Parameter Usage Mapping
```mermaid
flowchart TD
    Parameters["Function Parameters<br/>worker() signature"] --> TextBranch["Text Processing Branch"]
    Parameters --> ImageBranch["Image Processing Branch"] 
    Parameters --> SamplingBranch["Sampling Branch"]
    Parameters --> OutputBranch["Output Branch"]
    
    TextBranch --> PromptEncode["encode_prompt_conds(prompt, n_prompt)"]
    TextBranch --> MaskGeneration["crop_or_pad_yield_mask(length=512)"]
    
    ImageBranch --> BucketFind["find_nearest_bucket(resolution=640)"]
    ImageBranch --> VAEEncode["vae_encode(input_image_pt)"]
    ImageBranch --> CLIPVision["hf_clip_vision_encode()"]
    
    SamplingBranch --> TeaCacheInit["transformer.initialize_teacache(use_teacache, steps)"]
    SamplingBranch --> SampleHunyuan["sample_hunyuan(steps, cfg, gs, rs)"]
    SamplingBranch --> MemoryMgmt["move_model_to_device_with_memory_preservation(gpu_memory_preservation)"]
    
    OutputBranch --> VideoSave["save_bcthw_as_mp4(fps=30, crf=mp4_crf)"]
    OutputBranch --> ProgressUpdate["AsyncStream progress callbacks"]
```

Sources: [demo_gradio.py:103-315](), [demo_gradio.py:318-343](), [demo_gradio.py:399]()

## Parameter Value Recommendations

The following table provides recommended parameter values for different scenarios:

| Scenario | TeaCache | Steps | GPU Memory Preservation | MP4 Compression | Notes |
|----------|----------|-------|-------------------------|-----------------|-------|
| Quick testing | ✓ | 25 | 6 | 16 | Fastest generation, good for experimenting with prompts |
| Final quality | ✗ | 25 | 6 | 16 | Best quality for hands/details, 30-50% slower |
| Memory issues | ✓ | 25 | 8-16 | 16 | Increase Memory Preservation if encountering OOM errors |
| Long videos | ✓/✗ | 25 | 6 | 16-32 | For 60+ second videos, higher compression may be needed |
| Black video output | ✓/✗ | 25 | 6 | 16 | If video appears black, ensure MP4 Compression is set to 16 |

Sources: [README.md:148-196](), [demo_gradio.py:379-388]()

## VRAM Detection and Memory Management

FramePack implements automatic VRAM detection and dynamic memory management through code-controlled parameter effects:

### VRAM Detection Logic
```mermaid
flowchart TD
    AppStart["Application Start"] --> VRAMCheck["get_cuda_free_memory_gb(gpu)<br/>Line 43"]
    VRAMCheck --> VRAMThreshold{"free_mem_gb > 60<br/>Line 44"}
    
    VRAMThreshold -->|True| HighVRAMMode["high_vram = True<br/>All models on GPU"]
    VRAMThreshold -->|False| LowVRAMMode["high_vram = False<br/>Dynamic swapping"]
    
    HighVRAMMode --> StaticLoading["Models loaded to GPU:<br/>Lines 90-94<br/>text_encoder.to(gpu)<br/>vae.to(gpu)<br/>transformer.to(gpu)"]
    
    LowVRAMMode --> DynamicSystem["DynamicSwapInstaller setup:<br/>Lines 87-88<br/>transformer, text_encoder"]
    LowVRAMMode --> VAEOptimization["VAE optimizations:<br/>Lines 67-68<br/>vae.enable_slicing()<br/>vae.enable_tiling()"]
```

### Memory Management Function Calls
```mermaid
flowchart TD
    WorkerStart["worker() function start"] --> MemoryBranch{"high_vram mode?"}
    
    MemoryBranch -->|False| LowVRAMPath["Low-VRAM Operations"]
    MemoryBranch -->|True| HighVRAMPath["High-VRAM Operations"]
    
    LowVRAMPath --> UnloadModels["unload_complete_models()<br/>Lines 114-116, 215, 294"]
    LowVRAMPath --> FakeDevice["fake_diffusers_current_device()<br/>Line 123"]
    LowVRAMPath --> LoadComplete["load_model_as_complete()<br/>Lines 124, 154, 163, 280"]
    LowVRAMPath --> MoveWithPreservation["move_model_to_device_with_memory_preservation()<br/>Line 216"]
    LowVRAMPath --> OffloadWithPreservation["offload_model_from_device_for_memory_preservation()<br/>Line 279"]
    
    HighVRAMPath --> StaticGPU["Models remain on GPU<br/>No dynamic loading"]
```

**Parameter Impact by VRAM Mode**:

| Parameter | High-VRAM Mode (>60GB) | Low-VRAM Mode (≤60GB) |
|-----------|------------------------|------------------------|
| `gpu_memory_preservation` | Minimal effect | Critical for OOM prevention |
| `use_teacache` | Speed optimization only | Speed + memory optimization |
| `steps` | Linear time scaling | Memory-constrained scaling |
| `total_second_length` | Constant memory usage | Requires careful management |

Sources: [demo_gradio.py:43-94](), [demo_gradio.py:114-116](), [demo_gradio.py:215-216](), [demo_gradio.py:279-280]()

## Interface Variants

FramePack provides two interface implementations with different parameter configurations:

### Standard vs F1 Interface Differences

| Parameter | demo_gradio.py | demo_gradio_f1.py | Notes |
|-----------|----------------|-------------------|-------|
| Model Load | `FramePackI2V_HY` | `FramePack_F1_I2V_HY_20250503` | Different model variants |
| Generation Logic | Inverted sampling | Forward sampling | Different sampling strategies |
| Title Display | "FramePack" | "FramePack-F1" | UI branding difference |

### F1-Specific Implementation Details

The F1 variant uses a different progressive generation approach:

**Standard FramePack Loop** ([demo_gradio.py:196-305]()):
```python
for latent_padding in latent_paddings:
    # Inverted sampling with padding calculation
    latent_padding_size = latent_padding * latent_window_size
```

**F1 FramePack Loop** ([demo_gradio_f1.py:188-287]()):
```python
for section_index in range(total_latent_sections):
    # Forward sampling with section indexing
```

### Parameter Optimization Guidelines

1. **Memory Pressure Indicators**: Monitor `get_cuda_free_memory_gb()` output at startup
2. **TeaCache Testing**: Compare quality with `transformer.initialize_teacache(enable_teacache=False)` 
3. **Memory Preservation Tuning**: Increment `gpu_memory_preservation` by 2GB when encountering OOM
4. **Step Count Analysis**: Default `steps=25` optimized for `UniPC` sampler in `sample_hunyuan()`
5. **Video Length Scaling**: Each additional second requires `(30 frames / (latent_window_size * 4))` additional sections

### Debugging Parameter Issues

**Common Parameter-Related Issues**:

| Issue | Parameter | Solution | Code Location |
|-------|-----------|----------|---------------|
| OOM Errors | `gpu_memory_preservation` | Increase to 8-16GB | [demo_gradio.py:386]() |
| Black Output | `mp4_crf` | Set to 16 | [demo_gradio.py:388]() |
| Slow Generation | `use_teacache` | Enable for speed | [demo_gradio.py:373]() |
| Poor Hand Quality | `use_teacache` | Disable for quality | [demo_gradio.py:373]() |

Sources: [demo_gradio.py:58](), [demo_gradio_f1.py:58](), [demo_gradio.py:196-305](), [demo_gradio_f1.py:188-287]()

## Technical Implementation Details

The parameters are defined in the Gradio UI components in [demo_gradio.py:362-388]() and passed to the generation pipeline through the `process()` function in [demo_gradio.py:318-343](), which then calls the `worker()` function in [demo_gradio.py:102-315]() where the actual video generation takes place.

The parameters influence various stages of the generation pipeline:
- Prompt and negative prompt affect text encoding
- TeaCache controls the transformer's caching behavior
- Steps and CFG values guide the sampling process
- Video length and window size determine the number of frame sections to generate
- Memory preservation affects model loading/unloading strategies
- MP4 compression is applied during final video encoding

Sources: [demo_gradio.py:102-315]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/hunyuan.py](diffusers_helper/hunyuan.py)

</details>



This document covers best practices for crafting effective text prompts for FramePack video generation. FramePack uses a next-frame prediction approach that requires motion-focused prompts to generate compelling video content from static images.

For information about basic parameter settings and generation controls, see [Parameters & Settings](#4.2). For technical details about the text encoding implementation, see [VAE & Encoding Systems](#5.3).

## Prompt Processing Architecture

The following diagram shows how text prompts are processed through FramePack's dual-encoder system:

```mermaid
flowchart TB
    UserPrompt["User Text Prompt"] --> PromptTemplate["DEFAULT_PROMPT_TEMPLATE"]
    PromptTemplate --> LlamaProcessing["LLaMA Text Encoder"]
    PromptTemplate --> ClipProcessing["CLIP Text Encoder"]
    
    LlamaProcessing --> LlamaTokens["tokenizer()"]
    LlamaTokens --> LlamaEncode["text_encoder()"]
    LlamaEncode --> LlamaVec["llama_vec (hidden_states)"]
    
    ClipProcessing --> ClipTokens["tokenizer_2()"]
    ClipTokens --> ClipEncode["text_encoder_2()"]
    ClipEncode --> ClipPooler["clip_l_pooler"]
    
    LlamaVec --> PromptConds["encode_prompt_conds()"]
    ClipPooler --> PromptConds
    PromptConds --> TransformerInput["HunyuanVideoTransformer3D"]
    
    style UserPrompt fill:#f9f9f9
    style PromptConds fill:#e1f5fe
    style TransformerInput fill:#ffebee
```

Sources: [diffusers_helper/hunyuan.py:8-58]()

## Motion-Focused Prompt Structure

FramePack is optimized for generating dynamic video content. The system performs best with prompts that emphasize motion and activity rather than static descriptions.

### Recommended Prompt Pattern

The most effective prompt structure follows this pattern:

```
[Subject] + [Action/Motion] + [Style/Quality descriptors]
```

### Examples of Effective Prompts

| Pattern | Example | Focus |
|---------|---------|-------|
| Subject + Dance | `The girl dances gracefully, with clear movements, full of charm.` | Dynamic human motion |
| Subject + Energetic Action | `The man dances energetically, leaping mid-air with fluid arm swings and quick footwork.` | High-energy movement |
| Subject + Specific Motion | `The woman dances elegantly among the blossoms, spinning slowly with flowing sleeves and graceful hand movements.` | Detailed motion description |
| Subject + Complex Action | `The girl skateboarding, repeating the endless spinning and dancing and jumping on a skateboard, with clear movements, full of charm.` | Multiple motion types |

Sources: [README.md:108-476]()

## Motion Preference Hierarchy

FramePack shows a clear preference for certain types of motion, ranked from most to least effective:

```mermaid
graph TD
    subgraph "Preferred Motions"
        A["Dancing"] --> B["Jumping/Leaping"]
        B --> C["Running/Moving"]
        C --> D["Spinning/Rotating"]
        D --> E["Gesture/Hand Movements"]
    end
    
    subgraph "Less Effective Motions"
        F["Walking"] --> G["Standing"]
        G --> H["Sitting"]
        H --> I["Static Poses"]
    end
    
    A -.-> F
    style A fill:#e8f5e8
    style I fill:#ffeee8
```

Sources: [README.md:454-456]()

## Automated Prompt Generation

FramePack's documentation provides a ChatGPT template for automated prompt generation:

### ChatGPT Assistant Template

```
You are an assistant that writes short, motion-focused prompts for animating images.

When the user sends an image, respond with a single, concise prompt describing visual motion (such as human activity, moving objects, or camera movements). Focus only on how the scene could come alive and become dynamic using brief phrases.

Larger and more dynamic motions (like dancing, jumping, running, etc.) are preferred over smaller or more subtle ones (like standing still, sitting, etc.).

Describe subject, then motion, then other things. For example: "The girl dances gracefully, with clear movements, full of charm."

If there is something that can dance (like a man, girl, robot, etc.), then prefer to describe it as dancing.

Stay in a loop: one image in, one motion prompt out. Do not explain, ask questions, or generate multiple options.
```

Sources: [README.md:450-461]()

## Technical Implementation Details

The prompt encoding process involves dual text encoders processing prompts through different pathways:

### Encoding Parameters

| Parameter | LLaMA Encoder | CLIP Encoder |
|-----------|---------------|--------------|
| Max Length | 256 + crop_start | 77 |
| Template | DEFAULT_PROMPT_TEMPLATE | Direct prompt |
| Output | hidden_states[-3] | pooler_output |
| Attention Mask | Required | Not used |

### Processing Functions

The core prompt processing occurs in `encode_prompt_conds()` which:

1. Applies the `DEFAULT_PROMPT_TEMPLATE` to format prompts for LLaMA
2. Tokenizes prompts for both encoders with different max lengths
3. Extracts hidden states from LLaMA's third-to-last layer
4. Crops the output based on attention mask length
5. Combines LLaMA vectors with CLIP pooler output

Sources: [diffusers_helper/hunyuan.py:8-58]()

## Best Practices Summary

### Do's
- Use motion-focused language
- Prioritize dynamic actions (dancing, jumping, running)
- Keep prompts concise but descriptive
- Include quality descriptors (`graceful`, `clear movements`, `full of charm`)
- Structure as Subject + Motion + Style

### Don'ts
- Avoid static descriptions
- Don't use overly complex or lengthy prompts
- Avoid subtle motions when dynamic alternatives exist
- Don't neglect the motion component

### Quality Indicators

Effective prompts typically include:
- Clear subject identification
- Specific motion verbs
- Movement quality descriptors
- Spatial or temporal context when relevant

Sources: [README.md:444-476]()

## Example Prompt Variations

The following table shows how different prompt styles affect video generation outcomes:

| Image Type | Basic Prompt | Enhanced Motion Prompt | Result Quality |
|------------|--------------|------------------------|----------------|
| Person standing | `The person stands still` | `The person dances gracefully, with clear movements` | Significantly better |
| Person in motion | `The person moves` | `The man dances energetically, leaping mid-air with fluid arm swings` | Much more dynamic |
| Object scene | `The object sits there` | `The object spins and moves with dynamic energy` | More engaging |

Sources: [README.md:262-440]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/memory.py](diffusers_helper/memory.py)

</details>



This document covers performance optimization strategies for FramePack video generation, including TeaCache acceleration, memory management techniques, and hardware-specific optimizations. These optimizations enable running 13B parameter models on consumer GPUs with as little as 6GB VRAM.

For basic usage instructions, see [Basic Usage](#4.1). For detailed parameter explanations, see [Parameters & Settings](#4.2). For advanced TeaCache technical details, see [TeaCache Optimization](#6.1).

## Performance Overview

FramePack implements several optimization layers to achieve practical video generation speeds on consumer hardware:

| Optimization Type | Performance Impact | Trade-offs |
|------------------|-------------------|------------|
| TeaCache | 2.5s → 1.5s per frame | Potential quality reduction |
| Memory Swapping | Enables 6GB VRAM usage | Slight speed reduction |
| Flash Attention | 10-20% speed improvement | Hardware dependent |
| Mixed Precision | Memory reduction | Minimal quality impact |

**Performance Benchmarks**

```mermaid
graph LR
    subgraph "Hardware Performance"
        RTX4090["RTX 4090 Desktop<br/>1.5s/frame (TeaCache)<br/>2.5s/frame (Full)"]
        RTX3070["RTX 3070 Laptop<br/>6-12s/frame"]
        RTX3060["RTX 3060 Laptop<br/>10-20s/frame"]
    end
    
    subgraph "Optimization Impact"
        TeaCache["TeaCache Enabled<br/>~40% speed boost"]
        FullDiff["Full Diffusion<br/>Maximum quality"]
        MemSwap["Memory Swapping<br/>Enables low VRAM"]
    end
    
    RTX4090 --> TeaCache
    RTX4090 --> FullDiff
    RTX3070 --> MemSwap
    RTX3060 --> MemSwap
```

Sources: [README.md:41-43]()

## TeaCache Optimization

TeaCache is FramePack's primary speed optimization, reducing generation time by approximately 40% by skipping redundant computations when frame changes are minimal.

### TeaCache Configuration

| Setting | Impact | Recommendation |
|---------|--------|----------------|
| Enabled | 1.5s vs 2.5s per frame | Use for iteration/testing |
| Disabled | Full diffusion quality | Use for final output |
| Threshold | Change detection sensitivity | Default recommended |

**TeaCache Performance Flow**

```mermaid
flowchart TD
    FrameGen["frame_generation_step()"]
    ChangeDetect["teacache_change_detection()"]
    Threshold{"change_magnitude > threshold"}
    SkipComp["skip_redundant_computation()"]
    FullComp["full_diffusion_step()"]
    Output["frame_output"]
    
    FrameGen --> ChangeDetect
    ChangeDetect --> Threshold
    Threshold -->|"Yes"| FullComp
    Threshold -->|"No"| SkipComp
    FullComp --> Output
    SkipComp --> Output
    
    style SkipComp fill:#e1f5fe
    style FullComp fill:#fff3e0
```

### Quality vs Speed Trade-offs

TeaCache can impact visual quality, particularly in scenes with rapid motion or detailed changes. The README demonstrates this with comparative examples showing quality differences between TeaCache enabled and disabled modes.

Sources: [README.md:142-206]()

## Memory Management System

FramePack's memory management enables running 13B models on GPUs with limited VRAM through dynamic model swapping and intelligent memory allocation.

### DynamicSwapInstaller Architecture

```mermaid
classDiagram
    class DynamicSwapInstaller {
        +install_model(model, **kwargs)
        +uninstall_model(model)
        +_install_module(module, **kwargs)
        +_uninstall_module(module)
    }
    
    class MemoryManager {
        +get_cuda_free_memory_gb(device)
        +move_model_to_device_with_memory_preservation()
        +offload_model_from_device_for_memory_preservation()
        +load_model_as_complete(model, target_device)
        +unload_complete_models()
    }
    
    class ModelSwapping {
        +cpu_device
        +gpu_device
        +gpu_complete_modules[]
    }
    
    DynamicSwapInstaller --> MemoryManager
    MemoryManager --> ModelSwapping
```

### Memory Allocation Strategies

| VRAM Available | Strategy | Model Loading |
|---------------|----------|---------------|
| >60GB | High VRAM Mode | All models on GPU |
| 6-60GB | Dynamic Swapping | CPU↔GPU as needed |
| <6GB | Not Supported | Insufficient memory |

**Dynamic Memory Flow**

```mermaid
sequenceDiagram
    participant Gen as "Generation Process"
    participant Mem as "get_cuda_free_memory_gb()"
    participant Swap as "DynamicSwapInstaller"
    participant Models as "Model Components"
    
    Gen->>Mem: Check available VRAM
    Mem->>Gen: Return memory_gb
    
    alt VRAM < threshold
        Gen->>Swap: offload_model_from_device_for_memory_preservation()
        Swap->>Models: Move models to CPU
        Models->>Gen: Memory freed
    end
    
    Gen->>Swap: move_model_to_device_with_memory_preservation()
    Swap->>Models: Load required models to GPU
    Models->>Gen: Models ready for inference
```

Sources: [diffusers_helper/memory.py:12-135]()

## Hardware Adaptation Modes

FramePack automatically adapts to available hardware resources, providing different optimization profiles based on detected capabilities.

### Hardware Detection and Optimization

| Hardware Class | Optimization Profile | Expected Performance |
|---------------|---------------------|---------------------|
| RTX 40XX Desktop | Full optimization | 1.5-2.5s per frame |
| RTX 30XX Desktop | Balanced mode | 3-5s per frame |
| RTX 30XX Laptop | Memory-optimized | 6-12s per frame |
| RTX 20XX/10XX | Unsupported | May not work |

### Attention Backend Selection

FramePack supports multiple attention implementations with different performance characteristics:

```mermaid
graph TD
    subgraph "Attention Backends"
        PyTorch["PyTorch Attention<br/>Default, universal"]
        Flash["Flash Attention<br/>~20% speedup"]
        Sage["Sage Attention<br/>Linux only, minimal quality impact"]
        Xformers["xformers<br/>Alternative backend"]
    end
    
    subgraph "Installation Requirements"
        Default["pip install torch"]
        FlashReq["pip install flash-attn"]
        SageReq["pip install sageattention==1.0.6"]
        XformersReq["pip install xformers"]
    end
    
    PyTorch --> Default
    Flash --> FlashReq
    Sage --> SageReq
    Xformers --> XformersReq
    
    style PyTorch fill:#e8f5e8
    style Flash fill:#fff3e0
    style Sage fill:#fce4ec
```

Sources: [README.md:74-80]()

## Performance Monitoring

### Memory Usage Tracking

The system provides real-time memory monitoring through several utility functions:

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_cuda_free_memory_gb()` | Check available VRAM | Memory threshold decisions |
| `torch.cuda.memory_stats()` | Detailed memory breakdown | Performance debugging |
| `torch.cuda.empty_cache()` | Force memory cleanup | After model operations |

### Generation Progress Feedback

FramePack provides visual feedback during generation:

- **Progress bars** for each frame section
- **Latent previews** showing intermediate results  
- **Real-time memory usage** indicators
- **Performance timing** for each generation step

```mermaid
flowchart LR
    subgraph "Performance Monitoring"
        Progress["Progress Tracking<br/>Section-by-section"]
        Memory["Memory Monitoring<br/>get_cuda_free_memory_gb()"]
        Timing["Performance Timing<br/>Per-frame metrics"]
        Preview["Latent Preview<br/>Visual feedback"]
    end
    
    subgraph "User Interface"
        GradioUI["Gradio Interface<br/>demo_gradio.py"]
        RealTime["Real-time Updates<br/>AsyncStream"]
    end
    
    Progress --> GradioUI
    Memory --> GradioUI
    Timing --> RealTime
    Preview --> RealTime
```

Sources: [README.md:84-95]()

## Optimization Recommendations

### For Maximum Speed
1. Enable TeaCache for iterative testing
2. Use Flash Attention if available
3. Ensure >12GB VRAM to avoid swapping
4. Use shorter video lengths for testing

### For Maximum Quality
1. Disable TeaCache for final generation
2. Use full diffusion process
3. Allow longer generation times
4. Monitor for memory pressure

### For Limited Hardware
1. Enable dynamic memory swapping
2. Use TeaCache to reduce memory pressure
3. Generate shorter segments and concatenate
4. Close other GPU applications

Sources: [README.md:202-206]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/utils.py](diffusers_helper/utils.py)

</details>



This page provides technical documentation of FramePack's core components and modules, including the main processing pipeline, utility infrastructure, and component interactions. The core components form the backbone of the progressive video generation system, handling everything from model management to tensor operations.

For detailed information about the web interface implementation, see [Gradio Interface](#5.1). For specifics on model loading and memory management, see [Model Loading & Management](#5.2). For encoding systems and VAE operations, see [VAE & Encoding Systems](#5.3).

## Component Architecture Overview

The FramePack system is built around several interconnected core components that work together to enable progressive video generation on consumer hardware.

```mermaid
graph TB
    subgraph "User Interface Layer"
        GradioUI[demo_gradio.py<br/>"Gradio Web Interface"]
        GradioF1[demo_gradio_f1.py<br/>"FramePack-F1 Interface"]
    end
    
    subgraph "Core Engine"
        FramePackEngine["FramePack Engine<br/>Progressive Generation Core"]
        MemoryManager["DynamicSwapInstaller<br/>Memory Management"]
        SamplingPipeline["sample_hunyuan<br/>K-Diffusion Pipeline"]
    end
    
    subgraph "AI Models"
        HunyuanTransformer["HunyuanVideoTransformer3D<br/>ModelPacked"]
        TextEncoders["Text Encoders<br/>LLaMA + CLIP"]
        ImageEncoder["SiglipVision<br/>Image Encoder"]
        VAESystem["HunyuanVideo VAE<br/>Encode/Decode"]
    end
    
    subgraph "Utility Infrastructure"
        UtilsModule["diffusers_helper/utils.py<br/>Core Utilities"]
        ImageProc["Image Processing Functions<br/>resize_and_center_crop"]
        TensorOps["Tensor Operations<br/>pytorch2numpy, numpy2pytorch"]
        VideoSave["Video I/O<br/>save_bcthw_as_mp4"]
        MemoryUtils["Memory Utilities<br/>print_free_mem"]
    end
    
    subgraph "Optimization Systems"
        TeaCache["TeaCache<br/>Redundant Computation Skip"]
        AttentionBackends["Attention Backends<br/>Flash/Sage/PyTorch"]
        Quantization["Mixed Precision<br/>FP16/BF16 Support"]
    end
    
    GradioUI --> FramePackEngine
    GradioF1 --> FramePackEngine
    FramePackEngine --> MemoryManager
    FramePackEngine --> SamplingPipeline
    SamplingPipeline --> HunyuanTransformer
    SamplingPipeline --> TextEncoders
    SamplingPipeline --> ImageEncoder
    SamplingPipeline --> VAESystem
    
    FramePackEngine --> UtilsModule
    UtilsModule --> ImageProc
    UtilsModule --> TensorOps
    UtilsModule --> VideoSave
    UtilsModule --> MemoryUtils
    
    HunyuanTransformer --> TeaCache
    HunyuanTransformer --> AttentionBackends
    FramePackEngine --> Quantization
```

Sources: System architecture inferred from high-level diagrams and [diffusers_helper/utils.py:1-614]()

## Core Processing Pipeline

The video generation process flows through several key stages, with utility functions supporting each step.

```mermaid
sequenceDiagram
    participant UI as "Gradio Interface"
    participant Engine as "FramePack Engine"
    participant Utils as "diffusers_helper/utils"
    participant Models as "AI Model Stack"
    participant Memory as "Memory Manager"
    participant Output as "Video Output"
    
    UI->>Engine: "Video generation request"
    Engine->>Utils: "resize_and_center_crop(image, target_width, target_height)"
    Utils-->>Engine: "Preprocessed image tensor"
    Engine->>Memory: "Optimize GPU allocation"
    Engine->>Models: "Load model components"
    
    loop "Progressive Frame Generation"
        Engine->>Models: "Generate next frame section"
        Models-->>Engine: "Latent representation"
        Engine->>Utils: "pytorch2numpy(latent_preview)"
        Utils-->>UI: "Converted preview for display"
        Engine->>Utils: "soft_append_bcthw(history, current, overlap)"
        Utils-->>Engine: "Blended frame sequence"
        
        alt "Memory pressure detected"
            Memory->>Utils: "print_free_mem()"
            Memory->>Models: "Dynamic model swap"
        end
    end
    
    Engine->>Utils: "save_bcthw_as_mp4(final_tensor, output_path, fps)"
    Utils-->>Output: "MP4 video file"
    Output-->>UI: "Completed video"
```

Sources: [diffusers_helper/utils.py:45-80](), [diffusers_helper/utils.py:252-264](), [diffusers_helper/utils.py:266-281](), [diffusers_helper/utils.py:407-423](), [diffusers_helper/utils.py:320-328]()

## Utility Infrastructure

The `diffusers_helper/utils.py` module provides essential utility functions that support the entire FramePack system:

### Image Processing Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `resize_and_center_crop()` | Resize and crop images to target dimensions | `image`, `target_width`, `target_height` |
| `resize_and_center_crop_pytorch()` | PyTorch tensor version of resize/crop | `image`, `target_width`, `target_height` |
| `min_resize()` | Resize maintaining aspect ratio | `x`, `m` (minimum dimension) |
| `just_crop()` | Center crop without resizing | `image`, `w`, `h` |

### Tensor Conversion and Operations

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `pytorch2numpy()` | Convert PyTorch tensors to NumPy | PyTorch tensor → NumPy array |
| `numpy2pytorch()` | Convert NumPy arrays to PyTorch | NumPy array → PyTorch tensor |
| `soft_append_bcthw()` | Blend overlapping video frames | History + Current → Blended sequence |
| `batch_mixture()` | Mix batches with probability masks | Tensor A + B → Mixed batch |

### Video and Image Output

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `save_bcthw_as_mp4()` | Save video tensor as MP4 | MP4 file with configurable FPS/CRF |
| `save_bcthw_as_png()` | Save video frames as PNG | PNG image grid |
| `save_bchw_as_png()` | Save image batch as PNG | PNG image strip |

Sources: [diffusers_helper/utils.py:45-89](), [diffusers_helper/utils.py:407-431](), [diffusers_helper/utils.py:252-264](), [diffusers_helper/utils.py:176-190](), [diffusers_helper/utils.py:266-299]()

## Memory Management Infrastructure

FramePack includes sophisticated memory management utilities to handle large models on consumer hardware:

```mermaid
graph TD
    subgraph "Memory Monitoring"
        PrintFreeMem["print_free_mem()<br/>Monitor GPU memory"]
        PrintGPUParams["print_gpu_parameters()<br/>Log model parameters"]
        PrintTensorSize["print_tensor_list_size()<br/>Calculate tensor memory usage"]
    end
    
    subgraph "Model Operations"
        GetActiveParams["get_active_parameters()<br/>Extract trainable parameters"]
        CastTrainingParams["cast_training_params()<br/>Set parameter dtypes"]
        FreezeModule["freeze_module()<br/>Disable gradients"]
        ZeroModule["zero_module()<br/>Zero out parameters"]
    end
    
    subgraph "State Dict Management"
        StateDictMerge["state_dict_offset_merge()<br/>Merge model checkpoints"]
        WeightedMerge["state_dict_weighted_merge()<br/>Weighted model blending"]
        LoRASeparate["separate_lora_AB()<br/>Split LoRA parameters"]
    end
    
    subgraph "Tensor Utilities"
        ExtendDim["extend_dim()<br/>Pad tensors to minimum length"]
        RepeatBatch["repeat_to_batch_size()<br/>Match batch dimensions"]
        CropPadMask["crop_or_pad_yield_mask()<br/>Sequence length handling"]
    end
    
    PrintFreeMem --> PrintGPUParams
    GetActiveParams --> CastTrainingParams
    CastTrainingParams --> FreezeModule
    StateDictMerge --> WeightedMerge
    ExtendDim --> RepeatBatch
```

Sources: [diffusers_helper/utils.py:320-342](), [diffusers_helper/utils.py:119-153](), [diffusers_helper/utils.py:156-173](), [diffusers_helper/utils.py:192-216](), [diffusers_helper/utils.py:527-568](), [diffusers_helper/utils.py:132-146](), [diffusers_helper/utils.py:477-508](), [diffusers_helper/utils.py:448-462]()

## Component Interactions

The core components interact through well-defined interfaces:

### Data Flow Patterns

1. **Image Preprocessing**: Input images flow through `resize_and_center_crop()` and related functions to standardize dimensions
2. **Tensor Conversion**: Data moves between NumPy and PyTorch formats using `pytorch2numpy()` and `numpy2pytorch()`
3. **Progressive Assembly**: Video frames are combined using `soft_append_bcthw()` with overlap blending
4. **Output Generation**: Final tensors are converted to MP4 format via `save_bcthw_as_mp4()`

### Memory Management Integration

The utility functions support the memory management system through:
- **Monitoring**: `print_free_mem()` tracks GPU memory availability
- **Parameter Management**: Functions like `get_active_parameters()` and `freeze_module()` control model memory usage
- **State Management**: `state_dict_offset_merge()` and related functions handle model checkpoint operations

### Performance Optimization Support

Utility functions enable performance optimizations:
- **Batch Processing**: `batch_mixture()` and `repeat_to_batch_size()` handle variable batch sizes
- **Tensor Operations**: Efficient tensor manipulation functions reduce memory overhead
- **File I/O**: Optimized save functions with compression settings for output efficiency

Sources: [diffusers_helper/utils.py:45-89](), [diffusers_helper/utils.py:407-431](), [diffusers_helper/utils.py:252-264](), [diffusers_helper/utils.py:266-281](), [diffusers_helper/utils.py:320-328](), [diffusers_helper/utils.py:119-153](), [diffusers_helper/utils.py:527-568](), [diffusers_helper/utils.py:176-190](), [diffusers_helper/utils.py:448-462]()

## System Integration Points

The core components integrate with the broader FramePack system through several key interfaces:

| Component | Integration Method | Key Functions |
|-----------|-------------------|---------------|
| Gradio Interface | Direct function calls | Image preprocessing, progress updates |
| Model Loading | Parameter management | State dict operations, memory monitoring |
| VAE System | Tensor conversion | PyTorch/NumPy conversion, dimension handling |
| TeaCache | Tensor operations | Batch mixing, parameter manipulation |
| Video Output | File I/O operations | MP4 generation, PNG export |

The utility infrastructure serves as the foundation layer that enables all higher-level components to function efficiently on consumer hardware while maintaining the quality and performance characteristics required for progressive video generation.

Sources: [diffusers_helper/utils.py:1-614]()

---

# Page: Gradio Interface

# Gradio Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_gradio.py](demo_gradio.py)
- [demo_gradio_f1.py](demo_gradio_f1.py)
- [diffusers_helper/gradio/progress_bar.py](diffusers_helper/gradio/progress_bar.py)

</details>



This document covers the web-based user interface implementation for FramePack, built using the Gradio framework. The interface provides a user-friendly way to interact with the video generation system, handling input collection, parameter configuration, and real-time progress feedback during the generation process.

For information about the core video generation pipeline that this interface controls, see [Video Generation Pipeline](#2.1). For details about the underlying model management and memory optimization, see [Model Loading & Management](#5.2).

## Interface Architecture

The FramePack system provides two main Gradio interfaces: the standard interface (`demo_gradio.py`) and the FramePack-F1 variant (`demo_gradio_f1.py`). Both interfaces share the same core structure but use different models and generation strategies.

```mermaid
graph TB
    subgraph "Gradio Interface Layer"
        WebApp["gr.Blocks() Web Application"]
        InputComponents["Input Components"]
        OutputComponents["Output Components"]
        ProgressSystem["Progress Tracking System"]
    end
    
    subgraph "Backend Integration"
        AsyncStream["AsyncStream Communication"]
        WorkerFunction["worker() Function"]
        ProcessFunction["process() Generator"]
    end
    
    subgraph "Core Components"
        ImageUpload["gr.Image() - Input Image"]
        PromptInput["gr.Textbox() - Text Prompt"]
        ParameterControls["Parameter Sliders & Controls"]
        VideoOutput["gr.Video() - Result Display"]
        ProgressBar["Custom Progress Bar"]
        PreviewImage["gr.Image() - Latent Preview"]
    end
    
    WebApp --> InputComponents
    WebApp --> OutputComponents
    WebApp --> ProgressSystem
    
    InputComponents --> ImageUpload
    InputComponents --> PromptInput
    InputComponents --> ParameterControls
    
    OutputComponents --> VideoOutput
    OutputComponents --> PreviewImage
    ProgressSystem --> ProgressBar
    
    WebApp --> AsyncStream
    AsyncStream --> WorkerFunction
    ProcessFunction --> AsyncStream
    
    style WebApp fill:#f9f,stroke:#333,stroke-width:2px
    style AsyncStream fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [demo_gradio.py:1-410](), [demo_gradio_f1.py:1-391]()

The interface architecture consists of three main layers:
- **Gradio Interface Layer**: The web application framework and UI components
- **Backend Integration**: Asynchronous communication system between UI and processing
- **Core Components**: Specific input/output elements for video generation

## Input Components

The interface collects user inputs through several Gradio components organized in a structured layout:

### Primary Input Components

| Component | Type | Purpose | Key Parameters |
|-----------|------|---------|----------------|
| `input_image` | `gr.Image()` | Upload source image | `sources='upload'`, `type="numpy"` |
| `prompt` | `gr.Textbox()` | Text description for video | `label="Prompt"` |
| `seed` | `gr.Number()` | Random seed control | `precision=0`, `value=31337` |
| `total_second_length` | `gr.Slider()` | Video duration | `minimum=1`, `maximum=120` |
| `steps` | `gr.Slider()` | Diffusion steps | `minimum=1`, `maximum=100`, `value=25` |

```mermaid
graph LR
    subgraph "Input Processing Flow"
        ImageUpload["input_image: gr.Image()"]
        PromptInput["prompt: gr.Textbox()"]
        QuickPrompts["example_quick_prompts: gr.Dataset()"]
        ParameterGroup["Parameter Controls Group"]
    end
    
    subgraph "Parameter Controls"
        TeaCache["use_teacache: gr.Checkbox()"]
        Seed["seed: gr.Number()"]
        VideoLength["total_second_length: gr.Slider()"]
        Steps["steps: gr.Slider()"]
        CFGScale["gs: gr.Slider()"]
        MemoryPreservation["gpu_memory_preservation: gr.Slider()"]
        MP4Compression["mp4_crf: gr.Slider()"]
    end
    
    QuickPrompts --> PromptInput
    ParameterGroup --> TeaCache
    ParameterGroup --> Seed
    ParameterGroup --> VideoLength
    ParameterGroup --> Steps
    ParameterGroup --> CFGScale
    ParameterGroup --> MemoryPreservation
    ParameterGroup --> MP4Compression
```

Sources: [demo_gradio.py:362-389](), [demo_gradio_f1.py:344-371]()

### Advanced Parameters

The interface includes several advanced parameters, some of which are hidden from the user interface:

- **Visible Parameters**: `use_teacache`, `seed`, `total_second_length`, `steps`, `gs` (Distilled CFG Scale), `gpu_memory_preservation`, `mp4_crf`
- **Hidden Parameters**: `n_prompt`, `latent_window_size`, `cfg`, `rs` (CFG Re-Scale)

The hidden parameters are set to fixed values that have been optimized for the FramePack system and should not be modified by users.

Sources: [demo_gradio.py:373-388](), [demo_gradio_f1.py:355-370]()

## Output Components and Real-time Feedback

The interface provides multiple output channels to give users comprehensive feedback during the generation process:

### Output Component Structure

```mermaid
graph TB
    subgraph "Output Display System"
        VideoOutput["result_video: gr.Video()"]
        PreviewImage["preview_image: gr.Image()"]
        ProgressDesc["progress_desc: gr.Markdown()"]
        ProgressBar["progress_bar: gr.HTML()"]
    end
    
    subgraph "Real-time Updates"
        StreamData["AsyncStream Data"]
        FileFlag["'file' flag - Video updates"]
        ProgressFlag["'progress' flag - Progress updates"]
        EndFlag["'end' flag - Completion"]
    end
    
    StreamData --> FileFlag
    StreamData --> ProgressFlag
    StreamData --> EndFlag
    
    FileFlag --> VideoOutput
    ProgressFlag --> PreviewImage
    ProgressFlag --> ProgressDesc
    ProgressFlag --> ProgressBar
    
    style VideoOutput fill:#f9f,stroke:#333,stroke-width:2px
    style PreviewImage fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [demo_gradio.py:390-396](), [demo_gradio_f1.py:372-377]()

The output system provides three types of real-time feedback:

1. **Video Updates**: Progressive video files showing completed sections
2. **Latent Previews**: Real-time preview images of current generation progress
3. **Progress Information**: Detailed progress bars and status descriptions

## Progress Tracking System

The interface implements a sophisticated progress tracking system using custom HTML and CSS components:

### Progress Bar Implementation

The progress bar system consists of three main components:

1. **HTML Template**: Custom progress bar with animated spinner
2. **CSS Styling**: Visual styling for progress elements
3. **Update Functions**: Dynamic content updates during generation

```mermaid
graph LR
    subgraph "Progress Bar Components"
        HTMLTemplate["progress_html template"]
        CSSStyles["Custom CSS styling"]
        UpdateFunctions["make_progress_bar_html()"]
    end
    
    subgraph "Progress Data Flow"
        WorkerCallback["worker() callback function"]
        StreamQueue["AsyncStream output_queue"]
        GradioUpdate["Gradio component updates"]
    end
    
    HTMLTemplate --> UpdateFunctions
    CSSStyles --> UpdateFunctions
    
    WorkerCallback --> StreamQueue
    StreamQueue --> GradioUpdate
    UpdateFunctions --> GradioUpdate
```

Sources: [diffusers_helper/gradio/progress_bar.py:1-87](), [demo_gradio.py:223-239]()

### Progress Information Display

The progress system provides detailed information about the generation process:

- **Current Step**: Shows current diffusion step out of total steps
- **Frame Count**: Displays total generated frames
- **Video Length**: Shows current video duration in seconds
- **Section Information**: Indicates which section is being processed

Sources: [demo_gradio.py:234-238](), [demo_gradio_f1.py:215-219]()

## Backend Integration

The interface integrates with the backend processing through an asynchronous communication system:

### AsyncStream Communication

```mermaid
sequenceDiagram
    participant UI as "Gradio Interface"
    participant Process as "process() Generator"
    participant Stream as "AsyncStream"
    participant Worker as "worker() Function"
    
    UI->>Process: User clicks "Start Generation"
    Process->>Stream: Initialize AsyncStream()
    Process->>Worker: async_run(worker, ...)
    
    loop Generation Process
        Worker->>Stream: Push progress updates
        Stream->>Process: Queue data
        Process->>UI: Yield updates to Gradio
        UI->>UI: Update components
    end
    
    Worker->>Stream: Push 'end' signal
    Stream->>Process: Final data
    Process->>UI: Final updates
```

Sources: [demo_gradio.py:318-344](), [diffusers_helper/thread_utils.py]()

### Worker Function Integration

The `worker()` function handles the actual video generation and communicates with the interface through the `AsyncStream` system:

- **Input Processing**: Receives all parameters from the interface
- **Progress Updates**: Sends real-time progress information
- **File Updates**: Provides progressive video file updates
- **Error Handling**: Manages exceptions and cleanup

The worker function is designed to be interruptible, allowing users to stop the generation process at any time.

Sources: [demo_gradio.py:102-315](), [demo_gradio_f1.py:102-297]()

## Interface Variants

The FramePack system provides two interface variants with different underlying models:

### Standard Interface (`demo_gradio.py`)

- **Model**: Uses `'lllyasviel/FramePackI2V_HY'` transformer
- **Generation Strategy**: Reverse-order frame generation with dynamic padding
- **Target Use Case**: General video generation with inverted sampling approach

### FramePack-F1 Interface (`demo_gradio_f1.py`)

- **Model**: Uses `'lllyasviel/FramePack_F1_I2V_HY_20250503'` transformer
- **Generation Strategy**: Forward-order frame generation
- **Target Use Case**: Optimized for specific generation patterns

| Feature | Standard Interface | FramePack-F1 Interface |
|---------|-------------------|------------------------|
| Model Path | `lllyasviel/FramePackI2V_HY` | `lllyasviel/FramePack_F1_I2V_HY_20250503` |
| Generation Order | Reverse (inverted) | Forward |
| Padding Strategy | Dynamic latent padding | Fixed history context |
| Interface Title | "FramePack" | "FramePack-F1" |

The choice between interfaces depends on the specific requirements of the video generation task and the desired generation characteristics.

Sources: [demo_gradio.py:58](), [demo_gradio_f1.py:58](), [demo_gradio.py:187-195](), [demo_gradio_f1.py:182-287]()

---

# Page: Model Loading & Management

# Model Loading & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/hf_login.py](diffusers_helper/hf_login.py)
- [diffusers_helper/memory.py](diffusers_helper/memory.py)
- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This document details the technical implementation of model loading, initialization, and memory management in FramePack. It covers the core model classes, dynamic swapping mechanisms, and optimization strategies that enable efficient video generation on consumer hardware.

## Overview

FramePack's model management system consists of several key components that handle the 13B+ parameter `HunyuanVideoTransformer3DModelPacked` model and supporting encoders. The system is designed to:

1. Load models from Hugging Face with automatic authentication
2. Implement dynamic CPU-GPU swapping via `DynamicSwapInstaller`  
3. Manage attention backends and optimizations
4. Enable TeaCache for redundant computation skipping

### Core Model Management Architecture

```mermaid
flowchart TD
    subgraph "Model Loading Components"
        HFLogin["`login()` function"] --> ModelLoad["Model Initialization"]
        ModelLoad --> MemoryMgmt["`DynamicSwapInstaller`"]
        
        subgraph AttentionBackends["Attention Backend Detection"]
            FlashAttn["`flash_attn_func`"]
            XFormers["`xformers_attn_func`"] 
            SageAttn["`sageattn`"]
            NativeAttn["torch.nn.functional.scaled_dot_product_attention"]
        end
        
        MemoryMgmt --> AttentionBackends
        AttentionBackends --> ModelReady["Models Ready for Inference"]
    end
    
    subgraph "Memory Management"
        DynamicSwap["`DynamicSwapInstaller`"]
        MemUtils["`get_cuda_free_memory_gb()`"]
        ModelMove["`move_model_to_device_with_memory_preservation()`"]
        ModelOffload["`offload_model_from_device_for_memory_preservation()`"]
        
        DynamicSwap --> MemUtils
        MemUtils --> ModelMove
        MemUtils --> ModelOffload
    end
```

Sources: [diffusers_helper/hf_login.py:1-22](), [diffusers_helper/memory.py:1-135](), [diffusers_helper/models/hunyuan_video_packed.py:21-59]()

## Core Model Architecture

The primary model is `HunyuanVideoTransformer3DModelPacked`, a large transformer designed for video generation. It consists of several specialized components and attention mechanisms.

### HunyuanVideoTransformer3DModelPacked Structure

```mermaid
flowchart TD
    subgraph MainModel["`HunyuanVideoTransformer3DModelPacked`"]
        XEmbedder["`x_embedder: HunyuanVideoPatchEmbed`"]
        ContextEmbedder["`context_embedder: HunyuanVideoTokenRefiner`"]
        TimeTextEmbed["`time_text_embed: CombinedTimestepGuidanceTextProjEmbeddings`"]
        
        subgraph TransformerBlocks["Transformer Blocks"]
            DualBlocks["`transformer_blocks: HunyuanVideoTransformerBlock[]`"]
            SingleBlocks["`single_transformer_blocks: HunyuanVideoSingleTransformerBlock[]`"]
        end
        
        subgraph OutputLayers["Output Processing"]
            NormOut["`norm_out: AdaLayerNormContinuous`"]
            ProjOut["`proj_out: nn.Linear`"]
        end
        
        subgraph OptionalComponents["Optional Components"]
            CleanXEmbedder["`clean_x_embedder: HunyuanVideoPatchEmbedForCleanLatents`"]
            ImageProj["`image_projection: ClipVisionProjection`"]
        end
        
        XEmbedder --> TransformerBlocks
        ContextEmbedder --> TransformerBlocks
        TimeTextEmbed --> TransformerBlocks
        TransformerBlocks --> OutputLayers
    end
```

### Attention Backend Selection

FramePack automatically detects and uses the best available attention implementation:

| Backend | Function | Priority | Performance |
|---------|----------|----------|-------------|
| SageAttention | `sageattn`, `sageattn_varlen` | 1 (Highest) | Fastest |
| Flash Attention | `flash_attn_func`, `flash_attn_varlen_func` | 2 | Very Fast |
| xFormers | `xformers_attn_func` | 3 | Fast |
| PyTorch Native | `torch.nn.functional.scaled_dot_product_attention` | 4 (Fallback) | Standard |

The selection logic is implemented in `attn_varlen_func()` which cascades through available backends.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:727-804](), [diffusers_helper/models/hunyuan_video_packed.py:108-141](), [diffusers_helper/models/hunyuan_video_packed.py:34-58]()

## Model Loading Process

### Hugging Face Authentication

FramePack implements automatic authentication using the `login()` function in `diffusers_helper/hf_login.py`. The system checks for an `HF_TOKEN` environment variable and handles authentication failures gracefully:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant LoginFunc as "`login()` function"
    participant HFHub as "Hugging Face Hub"
    
    Env->>LoginFunc: Check HF_TOKEN
    alt Token exists
        LoginFunc->>HFHub: Authenticate with token
        alt Success
            HFHub-->>LoginFunc: Authentication confirmed
            LoginFunc-->>Env: "HF login ok."
        else Failure
            HFHub-->>LoginFunc: Authentication error
            LoginFunc->>LoginFunc: Wait 0.5s, retry
            LoginFunc->>HFHub: Retry authentication
        end
    else No token
        LoginFunc-->>Env: Continue without authentication
    end
```

The `login()` function implements a retry mechanism with exponential backoff to handle temporary network issues.

### Model Initialization Sequence

Models are loaded through the standard Diffusers pipeline with several key configuration steps:

1. **Attention Backend Detection**: The system probes for available attention implementations
2. **Model Configuration**: Models are configured with optimal settings for video generation
3. **Memory Mode Detection**: System determines available VRAM for optimization strategies
4. **TeaCache Initialization**: Optional performance optimization setup

```python
# Key configuration parameters set during loading
model.enable_gradient_checkpointing()  # Memory optimization
model.initialize_teacache(enable_teacache=True, num_steps=25)  # Speed optimization
```

Sources: [diffusers_helper/hf_login.py:4-22](), [diffusers_helper/models/hunyuan_video_packed.py:814-831]()

## Memory Management System

FramePack implements a sophisticated memory management system centered around the `DynamicSwapInstaller` class, which enables efficient model swapping between CPU and GPU memory.

### DynamicSwapInstaller Architecture

```mermaid
flowchart TD
    subgraph DynamicSwapInstaller["DynamicSwapInstaller Class"]
        InstallModule["`_install_module(module, **kwargs)`"]
        UninstallModule["`_uninstall_module(module)`"]
        InstallModel["`install_model(model, **kwargs)`"]
        UninstallModel["`uninstall_model(model)`"]
        
        InstallModule --> HackedGetAttr["`hacked_get_attr()`"]
        HackedGetAttr --> ParameterSwap["Parameter/Buffer Device Transfer"]
    end
    
    subgraph MemoryUtils["Memory Utility Functions"]
        GetFreeMem["`get_cuda_free_memory_gb(device)`"]
        MoveWithPres["`move_model_to_device_with_memory_preservation()`"]
        OffloadWithPres["`offload_model_from_device_for_memory_preservation()`"]
        UnloadComplete["`unload_complete_models()`"]
        LoadComplete["`load_model_as_complete()`"]
    end
    
    InstallModel --> MemoryUtils
    MemoryUtils --> GetFreeMem
```

### Dynamic Swapping Mechanism

The `DynamicSwapInstaller` works by monkey-patching PyTorch modules to automatically move parameters and buffers to the target device when accessed:

| Component | Function | Description |
|-----------|----------|-------------|
| `_install_module()` | [diffusers_helper/memory.py:14-39]() | Patches module `__getattr__` to enable dynamic swapping |
| `hacked_get_attr()` | [diffusers_helper/memory.py:18-33]() | Custom attribute getter that moves tensors to target device on access |
| `install_model()` | [diffusers_helper/memory.py:48-51]() | Applies swapping to all modules in a model |

The key innovation is the `hacked_get_attr` method which intercepts parameter and buffer access:

```python
def hacked_get_attr(self, name: str):
    if '_parameters' in self.__dict__:
        _parameters = self.__dict__['_parameters']
        if name in _parameters:
            p = _parameters[name]
            if p is not None:
                if p.__class__ == torch.nn.Parameter:
                    return torch.nn.Parameter(p.to(**kwargs), requires_grad=p.requires_grad)
                else:
                    return p.to(**kwargs)
```

### Memory Preservation Strategies

FramePack implements memory preservation to ensure sufficient VRAM remains available during operations:

```mermaid
flowchart LR
    subgraph MemoryOps["Memory Operations"]
        MoveModel["`move_model_to_device_with_memory_preservation()`"]
        OffloadModel["`offload_model_from_device_for_memory_preservation()`"]
        CheckMem["`get_cuda_free_memory_gb()`"]
    end
    
    subgraph Strategy["Preservation Strategy"]
        MoveModel --> CheckMem
        CheckMem -->|"Memory < threshold"| StopMove["Stop moving modules"]
        CheckMem -->|"Memory sufficient"| ContinueMove["Continue moving modules"]
        
        OffloadModel --> CheckMem
        CheckMem -->|"Memory > threshold"| StopOffload["Stop offloading"]
        CheckMem -->|"Memory insufficient"| ContinueOffload["Continue offloading"]
    end
```

Sources: [diffusers_helper/memory.py:12-135](), [diffusers_helper/memory.py:84-98](), [diffusers_helper/memory.py:100-114]()

## Model Swapping During Inference

The memory management system coordinates model loading/unloading throughout the video generation pipeline using several key functions:

### Complete Model Management

```mermaid
sequenceDiagram
    participant MemMgmt as "Memory Manager"
    participant CPUMem as "CPU Memory"
    participant GPUMem as "GPU Memory"
    participant Models as "Model Collection"
    
    Note over MemMgmt: Start Generation Phase
    
    MemMgmt->>Models: `unload_complete_models(*models)`
    Models->>CPUMem: Move all models to CPU
    Models->>MemMgmt: Memory cleared
    
    Note over MemMgmt: Load Specific Model
    
    MemMgmt->>Models: `load_model_as_complete(model, gpu)`
    Models->>GPUMem: Move target model to GPU
    Models->>MemMgmt: Model ready on GPU
    
    Note over MemMgmt: Generation Complete
    
    MemMgmt->>Models: `unload_complete_models()`
    Models->>CPUMem: Clear GPU memory
```

### Memory Preservation During Swapping

The system tracks GPU memory throughout the swapping process:

| Function | Purpose | Memory Check |
|----------|---------|--------------|
| `move_model_to_device_with_memory_preservation()` | [diffusers_helper/memory.py:84-97]() | Stops moving if free memory < preserved_memory_gb |
| `offload_model_from_device_for_memory_preservation()` | [diffusers_helper/memory.py:100-113]() | Stops offloading if free memory > preserved_memory_gb |
| `get_cuda_free_memory_gb()` | [diffusers_helper/memory.py:71-81]() | Calculates available GPU memory including inactive reserved memory |

The memory calculation includes both free CUDA memory and inactive reserved memory:

```python
def get_cuda_free_memory_gb(device=None):
    memory_stats = torch.cuda.memory_stats(device)
    bytes_active = memory_stats['active_bytes.all.current']
    bytes_reserved = memory_stats['reserved_bytes.all.current']
    bytes_free_cuda, _ = torch.cuda.mem_get_info(device)
    bytes_inactive_reserved = bytes_reserved - bytes_active
    bytes_total_available = bytes_free_cuda + bytes_inactive_reserved
    return bytes_total_available / (1024 ** 3)
```

Sources: [diffusers_helper/memory.py:116-135](), [diffusers_helper/memory.py:126-134](), [diffusers_helper/memory.py:71-81]()

## Optimization Techniques

### TeaCache

TeaCache is an optimization technique that can be toggled by users. It improves generation speed by caching intermediate calculations but may affect the quality of certain details like hands and fingers:

```python
if use_teacache:
    transformer.initialize_teacache(enable_teacache=True, num_steps=steps)
else:
    transformer.initialize_teacache(enable_teacache=False)
```

Sources: [demo_gradio.py:218-221]()

### Complete Model Unloading

At strategic points, FramePack performs complete model unloading to maximize available memory:

```python
unload_complete_models(
    text_encoder, text_encoder_2, image_encoder, vae, transformer
)
```

This is especially important before starting a new section of video generation or when handling errors.

Sources: [demo_gradio.py:113-116](), [demo_gradio.py:294-295](), [demo_gradio.py:309-312]()

## Memory Usage Across Video Generation

A unique feature of FramePack is that memory usage remains constant regardless of video length, unlike traditional video diffusion models:

```mermaid
graph LR
    subgraph "Memory Usage Pattern During Generation"
        direction LR
        
        subgraph "Traditional Models"
            A["Start"] --> B["Section 1"]
            B --> C["Section 2"]
            C --> D["Section 3"]
            
            A -.-> |"Memory"| A1["Low"]
            B -.-> |"Memory"| B1["Medium"]
            C -.-> |"Memory"| C1["High"]
            D -.-> |"Memory"| D1["Very High"]
        end
        
        subgraph "FramePack"
            E["Start"] --> F["Section 1"]
            F --> G["Section 2"]
            G --> H["Section 3"]
            
            E -.-> |"Memory"| E1["Fixed"]
            F -.-> |"Memory"| F1["Fixed"]
            G -.-> |"Memory"| G1["Fixed"]
            H -.-> |"Memory"| H1["Fixed"]
        end
    end
```

This is achieved through the context compression technique and efficient model management, enabling the generation of long videos even on consumer hardware.

Sources: [demo_gradio.py:182-184](), [demo_gradio.py:205-212]()

## Related Pages

- For more information about memory management strategies, see [Memory Management](#2.2)
- For details on the VAE encoding/decoding systems, see [VAE & Encoding Systems](#5.3)
- For more on TeaCache optimization, see [TeaCache Optimization](#6.1)

---

# Page: VAE & Encoding Systems

# VAE & Encoding Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/bucket_tools.py](diffusers_helper/bucket_tools.py)
- [diffusers_helper/clip_vision.py](diffusers_helper/clip_vision.py)
- [diffusers_helper/hunyuan.py](diffusers_helper/hunyuan.py)

</details>



This document covers FramePack's encoding and decoding systems, which handle the conversion between different data representations throughout the video generation pipeline. These systems manage text-to-embedding conversion, image-to-latent encoding, and latent-to-video decoding operations that bridge the gap between user inputs and the core diffusion model.

For information about the overall video generation pipeline, see [Video Generation Pipeline](#2.1). For details about model loading and management, see [Model Loading & Management](#5.2).

## System Overview

The VAE & Encoding Systems consist of three primary components that work together to process inputs and outputs for the HunyuanVideo model:

```mermaid
graph TD
    TextInput["Text Prompts"]
    ImageInput["Input Images"]
    LatentSpace["Latent Representations"]
    VideoOutput["Video Frames"]
    
    TextInput --> TextEncoder["encode_prompt_conds"]
    ImageInput --> ImageProcessor["Image Preprocessing"]
    ImageProcessor --> VAEEncode["vae_encode"]
    
    TextEncoder --> PromptEmbeddings["LLaMA + CLIP Embeddings"]
    VAEEncode --> LatentSpace
    
    LatentSpace --> VAEDecode["vae_decode / vae_decode_fake"]
    VAEDecode --> VideoOutput
    
    TextEncoder --> LLaMAProcessor["LLaMA Text Encoder"]
    TextEncoder --> CLIPProcessor["CLIP Text Encoder"]
    
    ImageProcessor --> BucketResize["find_nearest_bucket"]
    ImageProcessor --> CLIPVision["hf_clip_vision_encode"]
```

**Sources:** [diffusers_helper/hunyuan.py:1-112](), [diffusers_helper/clip_vision.py:1-13](), [diffusers_helper/bucket_tools.py:1-31]()

## Text Encoding System

The text encoding system processes user prompts through two complementary text encoders to create rich semantic representations.

### Dual-Encoder Architecture

```mermaid
graph TB
    UserPrompt["User Text Prompt"]
    
    subgraph LLaMAPath["LLaMA Processing Path"]
        PromptTemplate["DEFAULT_PROMPT_TEMPLATE"]
        LLaMATokenizer["tokenizer (LLaMA)"]
        LLaMAEncoder["text_encoder (LLaMA)"]
        LLaMAOutput["llama_vec (hidden_states[-3])"]
    end
    
    subgraph CLIPPath["CLIP Processing Path"] 
        CLIPTokenizer["tokenizer_2 (CLIP)"]
        CLIPEncoder["text_encoder_2 (CLIP)"]
        CLIPOutput["clip_l_pooler (pooler_output)"]
    end
    
    UserPrompt --> PromptTemplate
    UserPrompt --> CLIPTokenizer
    
    PromptTemplate --> LLaMATokenizer
    LLaMATokenizer --> LLaMAEncoder
    LLaMAEncoder --> LLaMAOutput
    
    CLIPTokenizer --> CLIPEncoder
    CLIPEncoder --> CLIPOutput
    
    LLaMAOutput --> CombinedEmbedding["Combined Text Embeddings"]
    CLIPOutput --> CombinedEmbedding
```

**Sources:** [diffusers_helper/hunyuan.py:8-58]()

### LLaMA Text Processing

The `encode_prompt_conds` function handles LLaMA text encoding with specific template formatting and attention masking:

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `max_length` | Token sequence limit | Default 256 tokens [diffusers_helper/hunyuan.py:8]() |
| `crop_start` | Template prefix removal | From `DEFAULT_PROMPT_TEMPLATE` [diffusers_helper/hunyuan.py:16]() |
| `llama_attention_length` | Dynamic sequence length | Calculated from attention mask [diffusers_helper/hunyuan.py:31]() |
| `hidden_states[-3]` | Feature extraction layer | Third-to-last transformer layer [diffusers_helper/hunyuan.py:39]() |

**Sources:** [diffusers_helper/hunyuan.py:13-44]()

### CLIP Text Processing

CLIP processing uses a simpler tokenization approach with fixed parameters:

- **Token limit**: 77 tokens maximum [diffusers_helper/hunyuan.py:50]()
- **Output**: `pooler_output` from final layer [diffusers_helper/hunyuan.py:56]()
- **Device handling**: Automatic device placement matching text encoder [diffusers_helper/hunyuan.py:56]()

**Sources:** [diffusers_helper/hunyuan.py:46-57]()

## Image & Vision Encoding

The vision encoding system handles image preprocessing and feature extraction for both input conditioning and intermediate processing.

### Image Preprocessing Pipeline

```mermaid
graph LR
    RawImage["Raw Input Image<br/>(numpy.ndarray)"]
    
    subgraph ValidationStep["Input Validation"]
        ShapeCheck["ndim == 3, shape[2] == 3"]
        DTypeCheck["dtype == np.uint8"]
    end
    
    subgraph ResolutionProcessing["Resolution Processing"]
        BucketFinder["find_nearest_bucket"]
        BucketOptions["bucket_options[640]"]
        ResolutionResize["Resize to bucket"]
    end
    
    subgraph CLIPVisionPath["CLIP Vision Processing"]
        FeatureExtractor["feature_extractor.preprocess"]
        TensorConversion["return_tensors='pt'"]
        DevicePlacement["to(device, dtype)"]
        ImageEncoder["image_encoder(**preprocessed)"]
    end
    
    RawImage --> ShapeCheck
    ShapeCheck --> DTypeCheck
    DTypeCheck --> BucketFinder
    
    BucketFinder --> BucketOptions
    BucketOptions --> ResolutionResize
    ResolutionResize --> FeatureExtractor
    
    FeatureExtractor --> TensorConversion
    TensorConversion --> DevicePlacement
    DevicePlacement --> ImageEncoder
```

**Sources:** [diffusers_helper/clip_vision.py:4-12](), [diffusers_helper/bucket_tools.py:21-29]()

### Resolution Bucket System

The bucket system ensures optimal aspect ratio handling for the VAE encoder:

| Bucket Resolution | Supported Aspect Ratios |
|------------------|------------------------|
| 640px base | (416,960), (448,864), (480,832), (512,768) |
| | (544,704), (576,672), (608,640), (640,608) |
| | (672,576), (704,544), (768,512), (832,480) |
| | (864,448), (960,416) |

The `find_nearest_bucket` function uses area-preserving metric calculation [diffusers_helper/bucket_tools.py:25]().

**Sources:** [diffusers_helper/bucket_tools.py:1-18](), [diffusers_helper/bucket_tools.py:21-29]()

## VAE Operations

The VAE system handles bidirectional conversion between pixel space and latent space representations.

### VAE Encoding Process

```mermaid
graph TD
    PixelImage["Input Image<br/>(pixel space)"]
    
    subgraph VAEEncodeOp["vae_encode Function"]
        DeviceTransfer["to(device=vae.device, dtype=vae.dtype)"]
        LatentDistSample["vae.encode().latent_dist.sample()"]
        ScalingFactor["* vae.config.scaling_factor"]
    end
    
    LatentOutput["Encoded Latents"]
    
    PixelImage --> DeviceTransfer
    DeviceTransfer --> LatentDistSample
    LatentDistSample --> ScalingFactor
    ScalingFactor --> LatentOutput
```

**Sources:** [diffusers_helper/hunyuan.py:107-111]()

### VAE Decoding Options

FramePack provides two decoding strategies depending on performance requirements:

#### Real VAE Decoding (`vae_decode`)

The standard decoding path uses the actual VAE model:

| Mode | Implementation | Use Case |
|------|----------------|----------|
| `image_mode=False` | Direct `vae.decode()` call [diffusers_helper/hunyuan.py:98]() | Video sequences |
| `image_mode=True` | Per-frame unbind and decode [diffusers_helper/hunyuan.py:100-102]() | Single images |

#### Fast Approximation (`vae_decode_fake`)

For preview generation, a mathematical approximation uses RGB conversion factors:

```mermaid
graph LR
    Latents["Input Latents<br/>(16 channels)"]
    
    subgraph ConversionFactors["RGB Conversion"]
        RGBFactors["latent_rgb_factors<br/>(16×3 matrix)"]
        Bias["latent_rgb_factors_bias<br/>(3-element vector)"]
        Conv3D["torch.nn.functional.conv3d"]
    end
    
    ApproxImage["Approximated RGB<br/>(clamped 0.0-1.0)"]
    
    Latents --> RGBFactors
    RGBFactors --> Conv3D
    Bias --> Conv3D
    Conv3D --> ApproxImage
```

The RGB factors are derived from ComfyUI and provide fast preview generation [diffusers_helper/hunyuan.py:63-80]().

**Sources:** [diffusers_helper/hunyuan.py:62-91](), [diffusers_helper/hunyuan.py:94-104]()

## Integration Patterns

### Device and Memory Management

All encoding functions implement consistent device placement strategies:

- **Automatic device detection**: Input tensors moved to match encoder device
- **Dtype consistency**: Automatic dtype conversion to match model precision
- **Memory efficiency**: `@torch.no_grad()` decorators prevent gradient accumulation

**Sources:** [diffusers_helper/hunyuan.py:7](), [diffusers_helper/hunyuan.py:61](), [diffusers_helper/hunyuan.py:93](), [diffusers_helper/hunyuan.py:107]()

### Error Handling and Validation

The system includes comprehensive input validation:

- **Image format validation**: Shape and dtype assertions [diffusers_helper/clip_vision.py:5-7]()
- **Attention mask verification**: `torch.all(llama_attention_mask.bool())` [diffusers_helper/hunyuan.py:43]()
- **Bucket resolution constraints**: Metric-based nearest neighbor selection [diffusers_helper/bucket_tools.py:25-28]()

**Sources:** [diffusers_helper/clip_vision.py:5-7](), [diffusers_helper/hunyuan.py:43](), [diffusers_helper/bucket_tools.py:25-28]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/thread_utils.py](diffusers_helper/thread_utils.py)
- [diffusers_helper/utils.py](diffusers_helper/utils.py)

</details>



This page documents the comprehensive utility functions that support FramePack's core video generation functionality. These utilities provide essential operations for image/video processing, tensor manipulations, model management, file I/O, and system operations. For information about the core video generation pipeline, see [Video Generation Pipeline](#2.1). For model-specific operations, see [Model Loading & Management](#5.2).

## Overview

FramePack's utility functions are organized into several functional categories that support different aspects of the video generation system. The primary utilities are located in `diffusers_helper/utils.py` and `diffusers_helper/thread_utils.py`, providing over 50 specialized functions for various computational tasks.

### Utility Function Categories

```mermaid
graph TD
    subgraph "Image/Video Processing"
        ImgResize["min_resize()"]
        ImgCrop["resize_and_center_crop()"]
        ImgConvert["pytorch2numpy()"]
        VideoSave["save_bcthw_as_mp4()"]
    end
    
    subgraph "Tensor Operations"
        TensorBlend["soft_append_bcthw()"]
        TensorMix["batch_mixture()"]
        TensorPad["add_tensors_with_padding()"]
        TensorDim["expand_to_dims()"]
    end
    
    subgraph "Model Management"
        ModelParams["get_active_parameters()"]
        ModelFreeze["freeze_module()"]
        ModelLora["separate_lora_AB()"]
        ModelZero["zero_module()"]
    end
    
    subgraph "System Operations"
        FileIO["write_to_json()"]
        MemMonitor["print_free_mem()"]
        SafeOps["torch_safe_save()"]
        TimeStamp["generate_timestamp()"]
    end
    
    subgraph "Threading"
        AsyncRun["async_run()"]
        Listener["Listener"]
        FIFOQueue["FIFOQueue"]
        AsyncStream["AsyncStream"]
    end
    
    subgraph "Mathematical"
        Interpolate["interpolate_numbers()"]
        WeightedMSE["weighted_mse()"]
        PositionalEnc["lazy_positional_encoding()"]
        StateDict["state_dict_weighted_merge()"]
    end
    
    style ImgResize fill:#f9f9f9
    style TensorBlend fill:#f9f9f9
    style ModelParams fill:#f9f9f9
    style FileIO fill:#f9f9f9
    style AsyncRun fill:#f9f9f9
    style Interpolate fill:#f9f9f9
```

**Sources**: [diffusers_helper/utils.py:1-614](), [diffusers_helper/thread_utils.py:1-77]()

## Image and Video Processing Utilities

These functions handle image resizing, cropping, format conversion, and video output operations that are essential for FramePack's media processing pipeline.

### Core Image Processing Functions

| Function | Purpose | Input Format | Output Format |
|----------|---------|--------------|---------------|
| `min_resize` | Resize maintaining aspect ratio | NumPy array | NumPy array |
| `resize_and_center_crop` | PIL-based resize and center crop | NumPy array | NumPy array |
| `resize_and_center_crop_pytorch` | PyTorch tensor resize and crop | Tensor (B,C,H,W) | Tensor (B,C,H,W) |
| `d_resize` | Dynamic resize based on target shape | NumPy array | NumPy array |
| `just_crop` | Center crop without resize | NumPy array | NumPy array |

### Format Conversion Functions

The system provides bidirectional conversion between PyTorch tensors and NumPy arrays for compatibility with different processing stages:

```mermaid
graph LR
    subgraph "Format Conversion Pipeline"
        A["NumPy Arrays<br/>(0-255 uint8)"]
        B["pytorch2numpy()"]
        C["PyTorch Tensors<br/>(-1 to 1 float)"]
        D["numpy2pytorch()"]
    end
    
    A -->|"Image processing"| B
    B --> C
    C -->|"Model inference"| D
    D --> A
    
    subgraph "Video Output"
        E["save_bcthw_as_mp4()"]
        F["save_bcthw_as_png()"]
        G["MP4 Video Files"]
        H["PNG Image Files"]
    end
    
    C --> E
    C --> F
    E --> G
    F --> H
```

**Sources**: [diffusers_helper/utils.py:16-89](), [diffusers_helper/utils.py:407-423](), [diffusers_helper/utils.py:266-298]()

### Video Export Functions

The `save_bcthw_as_mp4` function handles the conversion from tensor format to MP4 video files, supporting batch processing and automatic grid arrangement:

- **Input**: Tensor with shape `(batch, channels, time, height, width)`
- **Processing**: Clamps values, converts to uint8, arranges in grid layout
- **Output**: MP4 video file with configurable FPS and CRF settings

**Sources**: [diffusers_helper/utils.py:266-281]()

## Tensor Operations and Transformations

FramePack includes specialized tensor operations designed for video generation workflows, particularly handling temporal sequences and batch processing.

### Temporal Tensor Operations

```mermaid
graph TD
    subgraph "Temporal Processing Functions"
        A["soft_append_bcthw()"]
        B["Blended concatenation<br/>with overlap handling"]
        C["Video sequence tensors<br/>(B,C,T,H,W)"]
    end
    
    subgraph "Batch Operations"
        D["batch_mixture()"]
        E["Random batch mixing<br/>with probability masks"]
        F["Mixed batch tensors"]
    end
    
    subgraph "Dimension Management"
        G["expand_to_dims()"]
        H["dim3(), dim4(), dim5()"]
        I["repeat_to_batch_size()"]
        J["Standardized tensor shapes"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    G --> H
    H --> I
    I --> J
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style G fill:#f9f9f9
```

**Sources**: [diffusers_helper/utils.py:252-264](), [diffusers_helper/utils.py:176-190](), [diffusers_helper/utils.py:444-475]()

### Advanced Tensor Utilities

The `soft_append_bcthw` function is particularly important for video generation, providing smooth transitions between video segments:

- **Overlap blending**: Creates weighted transitions between consecutive video segments
- **Memory efficiency**: Avoids full tensor copying during concatenation
- **Temporal continuity**: Maintains smooth visual flow in generated videos

Additional tensor utilities include:
- `add_tensors_with_padding`: Handles tensors of different shapes
- `crop_or_pad_yield_mask`: Provides cropping/padding with attention masks
- `extend_dim`: Extends tensor dimensions with padding or repetition

**Sources**: [diffusers_helper/utils.py:252-264](), [diffusers_helper/utils.py:301-318](), [diffusers_helper/utils.py:477-508]()

## Model and Parameter Management

These utilities support model manipulation, parameter analysis, and training-related operations essential for FramePack's model management system.

### Parameter Management Functions

```mermaid
graph TD
    subgraph "Parameter Analysis"
        A["get_active_parameters()"]
        B["Training parameters<br/>with requires_grad=True"]
        C["cast_training_params()"]
        D["Type-casted parameters"]
    end
    
    subgraph "LoRA Management"
        E["separate_lora_AB()"]
        F["LoRA A parameters"]
        G["LoRA B parameters"]
    end
    
    subgraph "Module Operations"
        H["freeze_module()"]
        I["zero_module()"]
        J["supress_lower_channels()"]
        K["Modified modules"]
    end
    
    subgraph "Memory Analysis"
        L["print_tensor_list_size()"]
        M["Memory usage statistics"]
        N["print_gpu_parameters()"]
        O["GPU parameter debugging"]
    end
    
    A --> B
    B --> C
    C --> D
    E --> F
    E --> G
    H --> K
    I --> K
    J --> K
    L --> M
    N --> O
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style L fill:#f9f9f9
```

**Sources**: [diffusers_helper/utils.py:119-130](), [diffusers_helper/utils.py:132-146](), [diffusers_helper/utils.py:210-216](), [diffusers_helper/utils.py:156-173]()

### Model State Management

The `freeze_module` function provides a sophisticated approach to freezing model parameters:
- Wraps the forward method with `torch.no_grad()`
- Sets `requires_grad=False` for all parameters
- Preserves original forward method for potential unfreezing

The `separate_lora_AB` function handles LoRA (Low-Rank Adaptation) parameter separation:
- Identifies LoRA B parameters using configurable patterns
- Separates normal parameters from LoRA parameters
- Supports custom B-pattern matching for different LoRA implementations

**Sources**: [diffusers_helper/utils.py:210-216](), [diffusers_helper/utils.py:132-146]()

## File I/O and System Operations

FramePack provides robust file operations and system utilities for configuration management, model persistence, and system monitoring.

### File Operations

| Function | Purpose | Safety Features |
|----------|---------|-----------------|
| `write_to_json` | JSON file writing | Atomic write with temporary files |
| `read_from_json` | JSON file reading | UTF-8 encoding support |
| `torch_safe_save` | PyTorch model saving | Atomic save with temporary files |
| `get_latest_safetensors` | Find latest model file | Modification time-based selection |

### System Monitoring

```mermaid
graph TD
    subgraph "Memory Monitoring"
        A["print_free_mem()"]
        B["torch.cuda.mem_get_info()"]
        C["Free/Total GPU memory"]
    end
    
    subgraph "File Management"
        D["get_latest_safetensors()"]
        E["glob.glob() search"]
        F["Latest .safetensors file"]
    end
    
    subgraph "Timestamp Generation"
        G["generate_timestamp()"]
        H["datetime formatting"]
        I["Unique timestamp string"]
    end
    
    subgraph "Device Management"
        J["move_optimizer_to_device()"]
        K["Optimizer state transfer"]
        L["GPU/CPU placement"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    G --> H
    H --> I
    J --> K
    K --> L
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style G fill:#f9f9f9
    style J fill:#f9f9f9
```

**Sources**: [diffusers_helper/utils.py:105-117](), [diffusers_helper/utils.py:320-328](), [diffusers_helper/utils.py:584-590](), [diffusers_helper/utils.py:609-614]()

## Threading and Asynchronous Operations

The threading utilities in `diffusers_helper/thread_utils.py` provide asynchronous task execution and queue management for FramePack's concurrent operations.

### Threading Architecture

```mermaid
graph TD
    subgraph "Task Management"
        A["async_run()"]
        B["Listener.add_task()"]
        C["Task Queue"]
        D["Background Thread"]
    end
    
    subgraph "Queue Operations" 
        E["FIFOQueue"]
        F["push()"]
        G["pop()"]
        H["next()"]
        I["Thread-safe operations"]
    end
    
    subgraph "Streaming"
        J["AsyncStream"]
        K["input_queue"]
        L["output_queue"]
        M["Bidirectional streaming"]
    end
    
    A --> B
    B --> C
    C --> D
    E --> F
    E --> G
    E --> H
    F --> I
    G --> I
    H --> I
    J --> K
    J --> L
    K --> M
    L --> M
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style J fill:#f9f9f9
```

**Sources**: [diffusers_helper/thread_utils.py:6-77]()

### Listener Class

The `Listener` class provides a singleton pattern for managing background task execution:
- **Task Queue**: Thread-safe task queue with lock protection
- **Background Thread**: Daemon thread for continuous task processing  
- **Error Handling**: Exception catching and logging for task failures

The `FIFOQueue` class implements a thread-safe first-in-first-out queue with blocking and non-blocking operations, while `AsyncStream` provides bidirectional streaming capabilities with separate input and output queues.

**Sources**: [diffusers_helper/thread_utils.py:6-37](), [diffusers_helper/thread_utils.py:43-77]()

## Mathematical and Interpolation Functions

FramePack includes specialized mathematical utilities for interpolation, positional encoding, and statistical operations used throughout the video generation pipeline.

### Interpolation and Mathematical Operations

```mermaid
graph TD
    subgraph "Interpolation Functions"
        A["interpolate_numbers()"]
        B["Linear interpolation<br/>with gamma correction"]
        C["uniform_random_by_intervals()"]
        D["Random interval sampling"]
    end
    
    subgraph "Statistical Operations"
        E["weighted_mse()"]
        F["Weighted mean squared error"]
        G["clamped_linear_interpolation()"]
        H["Clamped linear mapping"]
    end
    
    subgraph "Encoding Functions"
        I["lazy_positional_encoding()"]
        J["get_timestep_embedding()"]
        K["Positional embeddings"]
    end
    
    A --> B
    C --> D
    E --> F
    G --> H
    I --> J
    J --> K
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

**Sources**: [diffusers_helper/utils.py:236-250](), [diffusers_helper/utils.py:433-442](), [diffusers_helper/utils.py:510-525]()

### State Dictionary Management

The state dictionary utilities provide sophisticated model merging and manipulation capabilities:

- `state_dict_offset_merge`: Merges state dictionaries with offset correction
- `state_dict_weighted_merge`: Weighted combination of multiple state dictionaries
- Device-aware operations ensuring tensor compatibility

These functions are essential for model ensemble operations, checkpoint merging, and progressive model updates in FramePack's training and inference pipelines.

**Sources**: [diffusers_helper/utils.py:527-569]()

## Text and Visualization Utilities

Additional utilities support text processing, visualization, and debugging operations within the FramePack system.

### Text Processing Functions

The `generate_random_prompt_from_tags` function creates randomized prompts from tag lists, supporting prompt diversity in batch generation. The `visualize_txt_as_img` function converts text strings to image arrays for debugging and visualization purposes.

### Image Marking Functions

FramePack includes specialized image marking functions for debugging and visualization:
- `blue_mark`: Applies blue channel enhancement with blur effects
- `green_mark`: Creates green channel masks
- `frame_mark`: Adds frame borders for visual identification

These utilities support debugging, quality assessment, and visual analysis of generated content throughout the video generation pipeline.

**Sources**: [diffusers_helper/utils.py:229-234](), [diffusers_helper/utils.py:345-381](), [diffusers_helper/utils.py:383-405]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This page explores advanced features and optimizations in the FramePack video generation system. We cover specialized techniques that enhance performance, memory efficiency, and generation quality. For basic usage information, see [Usage Guide](#4), and for core component details, see [Core Components](#5).

## TeaCache Optimization

TeaCache is a sophisticated optimization system that skips redundant computation during diffusion sampling by tracking input changes and reusing previous transformer block outputs when changes are minimal.

### TeaCache Implementation Architecture

The TeaCache system monitors the relative L1 distance between consecutive transformer inputs and decides whether to skip computation based on accumulated change thresholds:

```mermaid
flowchart TD
    Start["initialize_teacache()"] --> Setup["Setup Parameters:
    • rel_l1_thresh: 0.15
    • num_steps: 25
    • teacache_rescale_func: Polynomial"]
    
    Setup --> ProcessStep["Process Diffusion Step"]
    ProcessStep --> GetInput["modulated_inp = norm1(hidden_states, temb)"]
    
    GetInput --> FirstOrLast{"cnt == 0 or cnt == num_steps-1?"}
    FirstOrLast -->|"Yes"| ForceCalc["should_calc = True"]
    FirstOrLast -->|"No"| CalcDiff["curr_rel_l1 = |curr - prev| / |prev|"]
    
    CalcDiff --> Rescale["Apply teacache_rescale_func(curr_rel_l1)"]
    Rescale --> Accumulate["accumulated_rel_l1_distance += rescaled"]
    Accumulate --> ThreshCheck{"accumulated >= rel_l1_thresh?"}
    
    ThreshCheck -->|"Yes"| ForceCalc
    ThreshCheck -->|"No"| SkipCalc["should_calc = False"]
    
    ForceCalc --> FullCompute["Run Full Transformer Blocks"]
    SkipCalc --> ReuseOutput["hidden_states += previous_residual"]
    
    FullCompute --> StoreResidual["previous_residual = output - input"]
    ReuseOutput --> NextStep["Continue to next step"]
    StoreResidual --> NextStep
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-995]()

### TeaCache Configuration Parameters

The TeaCache system uses several key parameters that control its behavior:

| Parameter | Variable | Default | Purpose |
|-----------|----------|---------|---------|
| Threshold | `rel_l1_thresh` | 0.15 | Accumulated change threshold for triggering computation |
| Steps | `num_steps` | 25 | Total diffusion steps for the current generation |
| Rescale Function | `teacache_rescale_func` | Polynomial | Maps raw L1 distance to accumulated distance |

The polynomial rescale function is defined as:
```
teacache_rescale_func = np.poly1d([7.33226126e+02, -4.01131952e+02, 
                                  6.75869174e+01, -3.14987800e+00, 
                                  9.61237896e-02])
```

This function calibrates the raw relative L1 distance to better predict when computation can be safely skipped.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-830]()

## Attention Mechanisms and Backends

FramePack supports multiple attention backends for optimal performance across different hardware configurations. The system automatically detects available backends and selects the most appropriate one.

### Attention Backend Detection

The system detects and configures available attention backends at startup:

```mermaid
flowchart TD
    Start["Import Time"] --> DetectNative["Detect Native PyTorch Backends"]
    DetectNative --> CheckFlash["torch.backends.cuda.flash_sdp_enabled()"]
    DetectNative --> CheckMath["torch.backends.cuda.math_sdp_enabled()"]
    DetectNative --> CheckMemEff["torch.backends.cuda.mem_efficient_sdp_enabled()"]
    DetectNative --> CheckCuDNN["torch.backends.cuda.cudnn_sdp_enabled()"]
    
    CheckFlash --> TryXformers["Try Import xformers"]
    CheckMath --> TryXformers
    CheckMemEff --> TryXformers
    CheckCuDNN --> TryXformers
    
    TryXformers --> TryFlashAttn["Try Import flash_attn"]
    TryFlashAttn --> TrySageAttn["Try Import sageattention"]
    
    TrySageAttn --> PrintEnabled["Print Enabled Backends"]
    PrintEnabled --> ConfigureProcessors["Configure Attention Processors"]
```

| Backend | Function | Priority | Use Case |
|---------|----------|----------|----------|
| SageAttention | `sageattn` / `sageattn_varlen` | Highest | Best overall performance |
| Flash Attention | `flash_attn_func` / `flash_attn_varlen_func` | High | Modern GPU optimization |
| xformers | `memory_efficient_attention` | Medium | Memory efficiency |
| PyTorch Native | `scaled_dot_product_attention` | Fallback | Universal compatibility |

Sources: [diffusers_helper/models/hunyuan_video_packed.py:21-58]()

### Attention Processor Architecture

FramePack implements specialized attention processors for different transformer block types:

```mermaid
flowchart LR
    subgraph "HunyuanAttnProcessorFlashAttnDouble"
        A1["hidden_states"] --> B1["to_q, to_k, to_v"]
        A2["encoder_hidden_states"] --> B2["add_q_proj, add_k_proj, add_v_proj"]
        B1 --> C1["norm_q, norm_k"]
        B2 --> C2["norm_added_q, norm_added_k"]
        C1 --> D1["apply_rotary_emb_transposed"]
        C2 --> D1
        D1 --> E1["torch.cat([query, encoder_query])"]
        E1 --> F1["attn_varlen_func"]
        F1 --> G1["to_out, to_add_out"]
    end
    
    subgraph "HunyuanAttnProcessorFlashAttnSingle"
        A3["torch.cat([hidden_states, encoder_hidden_states])"] --> B3["to_q, to_k, to_v"]
        B3 --> C3["norm_q, norm_k"]
        C3 --> D3["apply_rotary_emb_transposed (image part only)"]
        D3 --> E3["attn_varlen_func"]
        E3 --> F3["Split back to hidden_states, encoder_hidden_states"]
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:143-217]()

## Memory Management Strategies

FramePack implements sophisticated memory management through gradient checkpointing and dynamic model component handling.

### Gradient Checkpointing System

The transformer model implements gradient checkpointing to reduce memory usage during training and inference:

```mermaid
flowchart TD
    Start["Forward Pass"] --> CheckFlag{"use_gradient_checkpointing?"}
    
    CheckFlag -->|"True"| GradCheck["torch.utils.checkpoint.checkpoint()"]
    CheckFlag -->|"False"| Direct["Direct Function Call"]
    
    GradCheck --> Params["Parameters:
    • use_reentrant=False
    • Automatic differentiation
    • Memory trade-off for computation"]
    
    Direct --> NoOverhead["No Computational Overhead"]
    
    Params --> MemorySaved["Memory Usage Reduced"]
    NoOverhead --> MemorySaved
    MemorySaved --> Continue["Continue Forward Pass"]
```

The system applies gradient checkpointing to all major components:
- `x_embedder.proj` (patch embedding)
- `clean_x_embedder` operations
- `time_text_embed` 
- `context_embedder`
- `image_projection`
- All transformer blocks
- `norm_out` and `proj_out`

Sources: [diffusers_helper/models/hunyuan_video_packed.py:814-838](), [diffusers_helper/models/hunyuan_video_packed.py:846-1026]()

## Rotary Position Embeddings

FramePack implements 3D rotary position embeddings (`HunyuanVideoRotaryPosEmbed`) to encode spatiotemporal relationships in video data.

### RoPE Architecture

The rotary position embedding system handles temporal, height, and width dimensions separately:

```mermaid
flowchart TD
    Start["HunyuanVideoRotaryPosEmbed"] --> InitParams["Initialize Parameters:
    • rope_dim: (DT, DY, DX) = (16, 56, 56)
    • theta: 256.0"]
    
    InitParams --> CreateMesh["torch.meshgrid(frame_indices, height, width)"]
    CreateMesh --> GetFreq["get_frequency() for each dimension"]
    
    GetFreq --> FreqT["Temporal Frequencies: FCT, FST"]
    GetFreq --> FreqY["Height Frequencies: FCY, FSY"]
    GetFreq --> FreqX["Width Frequencies: FCX, FSX"]
    
    FreqT --> Concat["torch.cat([FCT, FCY, FCX, FST, FSY, FSX])"]
    FreqY --> Concat
    FreqX --> Concat
    
    Concat --> ApplyRotary["apply_rotary_emb_transposed()"]
    ApplyRotary --> Output["Rotary Embedded Features"]
```

The frequency calculation follows the standard RoPE formula:
```
freqs = 1.0 / (theta ** (torch.arange(0, dim, 2) / dim))
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:425-461]()

### Rotary Embedding Application

The rotary embeddings are applied differently for image and text tokens:

```mermaid
flowchart LR
    subgraph "Image Tokens"
        A1["query[:, :-txt_length]"] --> B1["apply_rotary_emb_transposed"]
        A2["key[:, :-txt_length]"] --> B2["apply_rotary_emb_transposed"]
        B1 --> C1["Spatiotemporally Encoded Query"]
        B2 --> C2["Spatiotemporally Encoded Key"]
    end
    
    subgraph "Text Tokens"
        A3["query[:, -txt_length:]"] --> B3["No Rotary Embedding"]
        A4["key[:, -txt_length:]"] --> B4["No Rotary Embedding"]
        B3 --> C3["Original Text Query"]
        B4 --> C4["Original Text Key"]
    end
    
    C1 --> D["torch.cat([image_tokens, text_tokens])"]
    C2 --> D
    C3 --> D
    C4 --> D
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:99-105](), [diffusers_helper/models/hunyuan_video_packed.py:208-209]()

## Multi-Scale Patch Embedding

FramePack supports multi-scale patch embedding through the `HunyuanVideoPatchEmbedForCleanLatents` system, enabling efficient processing of different temporal and spatial resolutions.

### Multi-Scale Embedding Architecture

The clean latent embedder provides three different patch sizes for hierarchical processing:

```mermaid
flowchart TD
    Start["HunyuanVideoPatchEmbedForCleanLatents"] --> Init["Initialize Conv3D Layers:
    • proj: (1,2,2) stride (1,2,2)
    • proj_2x: (2,4,4) stride (2,4,4)  
    • proj_4x: (4,8,8) stride (4,8,8)"]
    
    Init --> Process1x["Process 1x Resolution"]
    Init --> Process2x["Process 2x Downsampled"]
    Init --> Process4x["Process 4x Downsampled"]
    
    Process1x --> Embed1x["16 → inner_dim channels"]
    Process2x --> Pad2x["pad_for_3d_conv(clean_latents_2x, (2,4,4))"]
    Process4x --> Pad4x["pad_for_3d_conv(clean_latents_4x, (4,8,8))"]
    
    Pad2x --> Embed2x["16 → inner_dim channels"]
    Pad4x --> Embed4x["16 → inner_dim channels"]
    
    Embed1x --> Concat["torch.cat() multi-scale features"]
    Embed2x --> Concat
    Embed4x --> Concat
    
    Concat --> RoPE["Apply corresponding RoPE"]
    RoPE --> Output["Multi-scale embedded features"]
```

### Weight Initialization Strategy

The multi-scale embedders initialize from a base layer using einops operations:

```python
# 2x embedder weights
proj_2x.weight = einops.repeat(base_weight, 'b c t h w -> b c (t tk) (h hk) (w wk)', 
                               tk=2, hk=2, wk=2) / 8.0

# 4x embedder weights  
proj_4x.weight = einops.repeat(base_weight, 'b c t h w -> b c (t tk) (h hk) (w wk)', 
                               tk=4, hk=4, wk=4) / 64.0
```

The scaling factors (1/8 and 1/64) normalize for the increased receptive field size.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:700-725](), [diffusers_helper/models/hunyuan_video_packed.py:868-894]()

## Transformer Block Architecture

FramePack implements a dual-stream transformer architecture with separate processing paths for different phases of video generation.

### Dual-Stream vs Single-Stream Processing

The transformer uses two distinct block types for different processing phases:

```mermaid
flowchart TD
    Start["Input Processing"] --> DualStream["HunyuanVideoTransformerBlock (num_layers=20)"]
    DualStream --> SingleStream["HunyuanVideoSingleTransformerBlock (num_single_layers=40)"]
    
    subgraph "Dual-Stream Processing"
        DS1["hidden_states"] --> DS2["AdaLayerNormZero"]
        DS3["encoder_hidden_states"] --> DS4["AdaLayerNormZero"]
        DS2 --> DS5["HunyuanAttnProcessorFlashAttnDouble"]
        DS4 --> DS5
        DS5 --> DS6["Separate FF networks"]
        DS6 --> DS7["Separate residual connections"]
    end
    
    subgraph "Single-Stream Processing"
        SS1["torch.cat([hidden_states, encoder_hidden_states])"] --> SS2["AdaLayerNormZeroSingle"]
        SS2 --> SS3["HunyuanAttnProcessorFlashAttnSingle"]
        SS2 --> SS4["proj_mlp + act_mlp"]
        SS3 --> SS5["torch.cat([attn_output, mlp_output])"]
        SS4 --> SS5
        SS5 --> SS6["proj_out + gate modulation"]
    end
    
    SingleStream --> Output["Final Output"]
```

### Adaptive Layer Normalization

The transformer blocks use adaptive normalization that modulates the layer norm based on timestep embeddings:

```mermaid
flowchart LR
    subgraph "AdaLayerNormZero"
        A1["temb"] --> B1["SiLU()"]
        B1 --> C1["Linear(embedding_dim, 6 * embedding_dim)"]
        C1 --> D1["chunk(6): shift_msa, scale_msa, gate_msa, shift_mlp, scale_mlp, gate_mlp"]
        
        A2["x"] --> B2["LayerNorm(elementwise_affine=False)"]
        B2 --> C2["x * (1 + scale_msa) + shift_msa"]
        
        D1 --> E1["Return: normalized_x, gate_msa, shift_mlp, scale_mlp, gate_mlp"]
        C2 --> E1
    end
    
    subgraph "AdaLayerNormZeroSingle"
        A3["temb"] --> B3["SiLU()"]
        B3 --> C3["Linear(embedding_dim, 3 * embedding_dim)"]
        C3 --> D3["chunk(3): shift_msa, scale_msa, gate_msa"]
        
        A4["x"] --> B4["LayerNorm(elementwise_affine=False)"]
        B4 --> C4["x * (1 + scale_msa) + shift_msa"]
        
        D3 --> E3["Return: normalized_x, gate_msa"]
        C4 --> E3
    end
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:463-506](), [diffusers_helper/models/hunyuan_video_packed.py:534-606](), [diffusers_helper/models/hunyuan_video_packed.py:608-681]()

## Advanced Input Processing

FramePack's `process_input_hidden_states` method handles complex multi-resolution input processing with sophisticated indexing and RoPE application.

### Multi-Resolution Input Flow

The input processing system manages multiple scales of latent representations:

```mermaid
flowchart TD
    Start["process_input_hidden_states()"] --> MainEmbed["self.x_embedder.proj(latents)"]
    MainEmbed --> SetIndices["Set latent_indices if None"]
    SetIndices --> FlattenRope["Flatten & create RoPE freqs"]
    
    FlattenRope --> CheckClean{"clean_latents != None?"}
    CheckClean -->|"Yes"| CleanEmbed["self.clean_x_embedder.proj(clean_latents)"]
    CheckClean -->|"No"| Check2x{"clean_latents_2x != None?"}
    
    CleanEmbed --> ConcatClean["torch.cat([clean_latents, hidden_states])"]
    ConcatClean --> Check2x
    
    Check2x -->|"Yes"| Pad2x["pad_for_3d_conv(clean_latents_2x, (2,4,4))"]
    Check2x -->|"No"| Check4x{"clean_latents_4x != None?"}
    
    Pad2x --> Embed2x["self.clean_x_embedder.proj_2x(clean_latents_2x)"]
    Embed2x --> Downsample2x["center_down_sample_3d(rope_freqs, (2,2,2))"]
    Downsample2x --> Concat2x["torch.cat([clean_latents_2x, hidden_states])"]
    Concat2x --> Check4x
    
    Check4x -->|"Yes"| Pad4x["pad_for_3d_conv(clean_latents_4x, (4,8,8))"]
    Check4x -->|"No"| Return["Return hidden_states, rope_freqs"]
    
    Pad4x --> Embed4x["self.clean_x_embedder.proj_4x(clean_latents_4x)"]
    Embed4x --> Downsample4x["center_down_sample_3d(rope_freqs, (4,4,4))"]
    Downsample4x --> Concat4x["torch.cat([clean_latents_4x, hidden_states])"]
    Concat4x --> Return
```

### Variable-Length Attention Masking

For batch processing with variable sequence lengths, FramePack implements sophisticated attention masking:

```mermaid
flowchart TD
    Start["Attention Masking"] --> CheckBatch{"batch_size == 1?"}
    
    CheckBatch -->|"Yes"| SimpleMask["Simple cropping:
    • text_len = encoder_attention_mask.sum()
    • encoder_hidden_states = encoder_hidden_states[:, :text_len]
    • attention_mask = None"]
    
    CheckBatch -->|"No"| VarLen["Variable-length processing:
    • cu_seqlens_q = get_cu_seqlens()
    • cu_seqlens_kv = cu_seqlens_q
    • max_seqlen_q/kv = img_seq_len + txt_seq_len"]
    
    SimpleMask --> Process["Process with standard attention"]
    VarLen --> ProcessVarLen["Process with attn_varlen_func()"]
    
    ProcessVarLen --> Explanation["cu_seqlens format:
    [0, s1, max_len, s2, 2*max_len, ...]
    where si = text_len[i] + img_len"]
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:839-896](), [diffusers_helper/models/hunyuan_video_packed.py:933-948](), [diffusers_helper/models/hunyuan_video_packed.py:82-96]()

## Advanced Customization Options

FramePack offers several advanced customization options that aren't exposed in the standard UI but can be modified for specific use cases.

### Transformer Quality Settings

The transformer model can be configured for higher quality output:

```python
transformer.high_quality_fp32_output_for_inference = True
```

This setting ensures that the model outputs in FP32 precision for maximum quality, regardless of the internal computation precision.

Sources: [demo_gradio.py:70-71]()

### Alternative Attention Mechanisms

While PyTorch's native attention is used by default, FramePack supports several alternative attention mechanisms:

| Attention Mechanism | Pros | Cons |
|---------------------|------|------|
| PyTorch Attention | Default, no additional dependencies | Slower than alternatives |
| xformers | Faster, memory efficient | May need compilation |
| flash-attn | Very fast for newer GPUs | Requires specific hardware |
| sage-attention | Good balance of speed/memory | May affect results slightly |

As noted in the README, alternative attention mechanisms may influence results, though typically minimally.

Sources: [README.md:66-72]()

### Frame Section Control

The `latent_window_size` parameter controls how many frames are generated in each section:

```python
latent_window_size = gr.Slider(label="Latent Window Size", minimum=1, maximum=33, value=9, step=1, visible=False)
```

While hidden in the UI (visible=False), this parameter could be exposed for advanced users who want to control the generation section size.

Sources: [demo_gradio.py:379]()

## Conclusion

FramePack's advanced features like TeaCache, dynamic model swapping, and context compression make it possible to generate long videos efficiently even on consumer hardware. Understanding these advanced topics allows users to optimize the generation process for their specific needs, balancing speed, quality, and memory usage.

For guidance on everyday usage, see the [Usage Guide](#4), and for information about the core components that make up the system, see [Core Components](#5).

---

# Page: TeaCache Optimization

# TeaCache Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This document covers the TeaCache optimization system in FramePack, which provides computational speedup by selectively skipping redundant computation during video generation. TeaCache enables approximately 1.5-2x speedup at the cost of some quality degradation.

For information about the broader memory management system, see [Memory Management](#2.2). For details about the core video generation pipeline, see [Video Generation Pipeline](#2.1).

## Overview

TeaCache is an optimization technique that detects when consecutive diffusion steps produce similar intermediate representations and skips full transformer computation when changes are below a threshold. The system caches previous computation results and reuses them when the input hasn't changed significantly.

The optimization is based on the observation that during diffusion sampling, consecutive denoising steps often produce similar latent representations, especially in later stages of the generation process. Rather than recomputing the entire transformer forward pass, TeaCache can reuse cached residuals when the relative change is minimal.

**Performance Impact:**
- **Speed:** ~1.5-2.1x faster generation (1.5s vs 2.5s per frame on RTX 4090)
- **Quality:** Potential degradation, especially with aggressive thresholds
- **Memory:** Minimal additional memory overhead for caching

Sources: [README.md:43-43](), [README.md:202-204]()

## Architecture and Flow

### TeaCache Decision Flow

```mermaid
flowchart TD
    Start["forward() method called"]
    CheckEnabled{"enable_teacache?"}
    GetModulated["Get modulated_inp from norm1()"]
    CheckStep{"cnt == 0 or cnt == num_steps-1?"}
    CalcDistance["Calculate curr_rel_l1 distance"]
    AccumDistance["Accumulate rescaled distance"]
    CheckThreshold{"accumulated_rel_l1_distance >= rel_l1_thresh?"}
    SkipComputation["Reuse previous_residual"]
    FullComputation["Execute full transformer blocks"]
    CacheResults["Cache modulated_inp and residual"]
    UpdateCounter["Increment cnt"]
    End["Return results"]
    
    Start --> CheckEnabled
    CheckEnabled -->|false| FullComputation
    CheckEnabled -->|true| GetModulated
    GetModulated --> CheckStep
    CheckStep -->|true| FullComputation
    CheckStep -->|false| CalcDistance
    CalcDistance --> AccumDistance
    AccumDistance --> CheckThreshold
    CheckThreshold -->|false| SkipComputation
    CheckThreshold -->|true| FullComputation
    SkipComputation --> UpdateCounter
    FullComputation --> CacheResults
    CacheResults --> UpdateCounter
    UpdateCounter --> End
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:950-996]()

### Code Components

```mermaid
graph TB
    subgraph "HunyuanVideoTransformer3DModelPacked"
        InitTeaCache["initialize_teacache()"]
        ForwardMethod["forward()"]
        TeaCacheVars["TeaCache State Variables"]
    end
    
    subgraph "TeaCache State"
        EnableFlag["enable_teacache: bool"]
        Counter["cnt: int"]
        NumSteps["num_steps: int"]
        Threshold["rel_l1_thresh: float"]
        AccumDistance["accumulated_rel_l1_distance: float"]
        PrevModulated["previous_modulated_input: Tensor"]
        PrevResidual["previous_residual: Tensor"]
        RescaleFunc["teacache_rescale_func: np.poly1d"]
    end
    
    subgraph "Computation Blocks"
        TransformerBlocks["transformer_blocks"]
        SingleTransformerBlocks["single_transformer_blocks"]
        Norm1["norm1()"]
    end
    
    InitTeaCache --> TeaCacheVars
    TeaCacheVars --> EnableFlag
    TeaCacheVars --> Counter
    TeaCacheVars --> NumSteps
    TeaCacheVars --> Threshold
    TeaCacheVars --> AccumDistance
    TeaCacheVars --> PrevModulated
    TeaCacheVars --> PrevResidual
    TeaCacheVars --> RescaleFunc
    
    ForwardMethod --> Norm1
    ForwardMethod --> TransformerBlocks
    ForwardMethod --> SingleTransformerBlocks
    ForwardMethod --> TeaCacheVars
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-830](), [diffusers_helper/models/hunyuan_video_packed.py:794-796]()

## Implementation Details

### Initialization

The TeaCache system is initialized through the `initialize_teacache` method:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `enable_teacache` | `True` | Enable/disable TeaCache optimization |
| `num_steps` | `25` | Number of diffusion steps in sampling |
| `rel_l1_thresh` | `0.15` | Relative L1 threshold for skipping computation |

**Threshold Effects:**
- `0.1`: ~1.6x speedup with minimal quality loss
- `0.15`: ~2.1x speedup with noticeable quality degradation

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-830]()

### Distance Calculation and Rescaling

The core TeaCache logic uses relative L1 distance to measure changes between consecutive steps:

```
curr_rel_l1 = |modulated_inp - previous_modulated_input|.mean() / |previous_modulated_input|.mean()
```

The raw distance is then rescaled using a polynomial function:

```python
teacache_rescale_func = np.poly1d([7.33226126e+02, -4.01131952e+02, 6.75869174e+01, -3.14987800e+00, 9.61237896e-02])
rescaled_distance = teacache_rescale_func(curr_rel_l1)
```

This rescaling function was empirically derived to optimize the trade-off between speed and quality.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:957-958](), [diffusers_helper/models/hunyuan_video_packed.py:830-830]()

### Computation Skipping Logic

TeaCache implements selective computation skipping based on accumulated distance:

**Always Compute Cases:**
- First step (`cnt == 0`)
- Last step (`cnt == num_steps-1`)

**Conditional Computation:**
- Calculate relative L1 distance between current and previous modulated input
- Apply polynomial rescaling to the distance
- Accumulate rescaled distance
- Skip computation if accumulated distance < threshold
- Reset accumulation when computation is performed

**Skipping Mechanism:**
When computation is skipped, the cached residual is directly added to the current hidden states:
```
hidden_states = hidden_states + previous_residual
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:953-972]()

### State Management

TeaCache maintains several state variables throughout the generation process:

| Variable | Type | Purpose |
|----------|------|---------|
| `cnt` | `int` | Current step counter |
| `accumulated_rel_l1_distance` | `float` | Running sum of rescaled distances |
| `previous_modulated_input` | `Tensor` | Cached input from previous step |
| `previous_residual` | `Tensor` | Cached residual computation |

The counter resets to 0 after reaching `num_steps`, allowing TeaCache to work across multiple sampling sequences.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:824-829](), [diffusers_helper/models/hunyuan_video_packed.py:967-968]()

## Performance Characteristics

### Speed vs Quality Trade-offs

TeaCache provides configurable performance improvements with corresponding quality impacts:

| Configuration | Speedup | Quality Impact | Use Case |
|---------------|---------|----------------|----------|
| Disabled | 1.0x | Best quality | Final production renders |
| `thresh=0.1` | ~1.6x | Minimal loss | High-quality previews |
| `thresh=0.15` | ~2.1x | Noticeable loss | Rapid iteration/testing |

### Memory Overhead

TeaCache adds minimal memory overhead:
- Two cached tensors (`previous_modulated_input`, `previous_residual`)
- Small state variables (`accumulated_rel_l1_distance`, `cnt`)
- Total overhead: ~2x the size of one intermediate hidden state tensor

### Integration with Other Optimizations

TeaCache works alongside other FramePack optimizations:
- **Memory Management:** Compatible with dynamic model swapping
- **Attention Backends:** Works with Flash/Sage/PyTorch attention
- **Gradient Checkpointing:** Maintains compatibility with memory-efficient training

Sources: [README.md:43-43](), [README.md:179-204]()

## Configuration and Usage

### Enabling TeaCache

TeaCache is configured during model initialization:

```python
model.initialize_teacache(
    enable_teacache=True,
    num_steps=25,           # Match your sampler steps
    rel_l1_thresh=0.15      # Adjust for speed/quality balance
)
```

### Runtime Behavior

During inference, TeaCache automatically:
1. Monitors input changes between diffusion steps
2. Decides whether to skip or perform full computation
3. Caches results for potential reuse
4. Resets state between generation sessions

The optimization is transparent to the user - no changes to the sampling interface are required.

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-830]()

## Limitations and Considerations

### Quality Degradation

TeaCache introduces quality trade-offs that vary based on:
- **Content Type:** Complex scenes may degrade more than simple ones
- **Motion Complexity:** Fast motion may require lower thresholds
- **Generation Length:** Longer videos may accumulate more artifacts

### Hardware Sensitivity

TeaCache performance and quality can vary across different hardware configurations due to:
- Floating-point precision differences
- Memory bandwidth variations
- Different attention backend implementations

### Recommended Settings

| Use Case | Threshold | Expected Outcome |
|----------|-----------|------------------|
| Final renders | Disabled | Maximum quality |
| Preview generation | 0.1 | Balanced speed/quality |
| Rapid prototyping | 0.15 | Maximum speed |

Sources: [README.md:202-206]()

---

# Page: Numerical Methods & Diffusion Models

# Numerical Methods & Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusers_helper/dit_common.py](diffusers_helper/dit_common.py)
- [diffusers_helper/k_diffusion/uni_pc_fm.py](diffusers_helper/k_diffusion/uni_pc_fm.py)
- [diffusers_helper/k_diffusion/wrapper.py](diffusers_helper/k_diffusion/wrapper.py)

</details>



This document covers the mathematical foundations and numerical implementation details of the diffusion model sampling methods used in FramePack. It focuses on the flow matching approach, UniPC sampling algorithm, and numerical stability optimizations that enable efficient video generation with the HunyuanVideo transformer.

For information about the overall diffusion pipeline integration and model management, see [Core Components](#5). For TeaCache optimization techniques that work alongside these numerical methods, see [TeaCache Optimization](#6.1).

## Flow Matching Framework

FramePack uses a flow matching approach to diffusion rather than traditional denoising diffusion probabilistic models (DDPMs). This approach treats the generation process as learning a vector field that transports noise to data along optimal transport paths.

### Mathematical Foundation

The flow matching framework models the transformation from noise to data as a continuous normalizing flow. Instead of learning to denoise at discrete timesteps, the model learns a velocity field `v(x,t)` that describes how to move from the noise distribution to the target data distribution.

```mermaid
graph TD
    x0["x₀ (noise)"] --> velocity["v(x,t) velocity field"]
    velocity --> xt["x(t) intermediate state"]
    xt --> x1["x₁ (data)"]
    
    velocity --> transformer["HunyuanVideoTransformer3D"]
    transformer --> prediction["velocity prediction"]
    prediction --> solver["UniPC ODE Solver"]
    solver --> xt
    
    timestep["t ∈ [0,1]"] --> velocity
    conditioning["text/image embeddings"] --> transformer
```

**Flow Matching vs Denoising Diffusion**

```mermaid
graph TB
    subgraph traditional ["Traditional DDPM"]
        noise1["x_T (pure noise)"] --> denoise1["ε-prediction"]
        denoise1 --> step1["x_{T-1}"]
        step1 --> denoise2["ε-prediction"] 
        denoise2 --> data1["x_0 (data)"]
    end
    
    subgraph flowmatch ["Flow Matching"]
        noise2["x₀ (noise)"] --> velocity["v-prediction"]
        velocity --> ode["ODE Integration"]
        ode --> data2["x₁ (data)"]
    end
    
    traditional --> comparison["Discrete steps\nMultiple network calls"]
    flowmatch --> comparison2["Continuous path\nFewer evaluations"]
```

Sources: [diffusers_helper/k_diffusion/wrapper.py:19-51](), [diffusers_helper/k_diffusion/uni_pc_fm.py:16-24]()

## UniPC Sampling Algorithm

The UniPC (Unified Predictor-Corrector) algorithm is FramePack's core numerical solver for the flow matching ODE. It provides high-order accuracy with fewer function evaluations compared to standard Euler or Heun methods.

### Algorithm Implementation

The `FlowMatchUniPC` class implements a sophisticated multi-step predictor-corrector scheme:

```mermaid
graph TD
    start["Initial state x₀"] --> order_check{"Step < order?"}
    order_check -->|Yes| low_order["Use order = step_index"]
    order_check -->|No| full_order["Use full order (≤3)"]
    
    low_order --> predictor["Predictor Step"]
    full_order --> predictor
    
    predictor --> model_eval["Model Evaluation"]
    model_eval --> corrector["Corrector Step"]
    corrector --> update["Update State"]
    
    update --> history["Store in history"]
    history --> next_step{"More steps?"}
    next_step -->|Yes| order_check
    next_step -->|No| final["Final result"]
    
    subgraph solve_system["Linear System Solving"]
        coeffs["R matrix (Runge-Kutta)"]
        rhs["b vector (h_phi terms)"]
        coeffs --> linalg["torch.linalg.solve"]
        rhs --> linalg
        linalg --> weights["ρ weights"]
    end
    
    predictor --> solve_system
    corrector --> solve_system
```

**Key Components of UniPC Algorithm**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Predictor** | Estimate next state using previous evaluations | [uni_pc_fm.py:74-98]() |
| **Corrector** | Refine prediction using new model evaluation | [uni_pc_fm.py:99-109]() |
| **Order Control** | Adaptively increase order as more history available | [uni_pc_fm.py:112-131]() |
| **Linear Solver** | Compute optimal combination weights | [uni_pc_fm.py:81-89]() |

### Numerical Stability Features

```mermaid
graph TD
    timestep["Timestep t"] --> lambda_t["λ(t) = -log(t)"]
    lambda_t --> h_calc["h = λ(t) - λ(t_prev)"]
    
    h_calc --> variant_check{"Variant?"}
    variant_check -->|bh1| bh1_method["B_h = h"]
    variant_check -->|bh2| bh2_method["B_h = expm1(h)"]
    
    bh1_method --> phi_calc["h_phi calculation"]
    bh2_method --> phi_calc
    phi_calc --> stable_update["Numerically stable update"]
    
    subgraph numerical_tricks ["Numerical Stability"]
        expm1["torch.expm1() for small h"]
        log_space["Computation in log-space"]
        dtype_preserve["Dtype preservation"]
    end
    
    phi_calc --> numerical_tricks
```

Sources: [diffusers_helper/k_diffusion/uni_pc_fm.py:25-109](), [diffusers_helper/k_diffusion/uni_pc_fm.py:139-141]()

## Classifier-Free Guidance

FramePack implements classifier-free guidance (CFG) to improve generation quality by contrasting conditional and unconditional predictions. The implementation includes guidance rescaling for better control.

### CFG Implementation Architecture

```mermaid
graph TD
    input["Input latents x"] --> wrapper["fm_wrapper()"]
    wrapper --> dual_forward["Dual Forward Pass"]
    
    dual_forward --> positive["Positive prompt\ntransformer(x, t, positive_emb)"]
    dual_forward --> negative["Negative/empty prompt\ntransformer(x, t, negative_emb)"]
    
    positive --> pred_pos["pred_positive"]
    negative --> pred_neg["pred_negative"]
    
    pred_pos --> cfg_combine["CFG Combination"]
    pred_neg --> cfg_combine
    cfg_scale["cfg_scale parameter"] --> cfg_combine
    
    cfg_combine --> rescale["Guidance Rescaling"]
    cfg_rescale["cfg_rescale parameter"] --> rescale
    
    rescale --> final_pred["Final prediction"]
    final_pred --> x0_calc["x₀ = x - pred * σ"]
```

**Guidance Rescaling Algorithm**

The `rescale_noise_cfg` function prevents over-saturation from high guidance scales:

```mermaid
graph LR
    cfg_pred["CFG prediction"] --> std_cfg["std(cfg_pred)"]
    text_pred["Text prediction"] --> std_text["std(text_pred)"]
    
    std_cfg --> ratio["ratio = std_text/std_cfg"]
    std_text --> ratio
    ratio --> rescaled["rescaled = cfg_pred * ratio"]
    
    rescaled --> blend["rescale * rescaled +\n(1-rescale) * cfg_pred"]
    cfg_rescale["guidance_rescale"] --> blend
    cfg_pred --> blend
    
    blend --> output["Final output"]
```

Sources: [diffusers_helper/k_diffusion/wrapper.py:8-16](), [diffusers_helper/k_diffusion/wrapper.py:19-51]()

## Precision and Normalization Optimizations

FramePack includes several numerical optimizations for stable training and inference of large transformer models.

### Normalization Layer Optimizations

```mermaid
graph TD
    input["Input tensor"] --> norm_type{"Normalization Type"}
    
    norm_type -->|LayerNorm| layer_norm["LayerNorm.forward()"]
    norm_type -->|RMSNorm| rms_norm["RMSNorm.forward()"]
    norm_type -->|FP32LayerNorm| fp32_norm["FP32LayerNorm.forward()"]
    norm_type -->|AdaLayerNormContinuous| ada_norm["AdaLayerNormContinuous.forward()"]
    
    layer_norm --> precision_preserve["Preserve input dtype"]
    rms_norm --> fp32_compute["Compute in FP32"]
    fp32_norm --> fp32_compute
    ada_norm --> adaptive_scale["Adaptive scale/shift"]
    
    fp32_compute --> dtype_restore["Restore original dtype"]
    precision_preserve --> output["Optimized output"]
    dtype_restore --> output
    adaptive_scale --> output
```

**Precision Management Strategies**

| Method | Purpose | Key Features |
|--------|---------|--------------|
| **FP32LayerNorm** | Numerical stability for mixed precision | Computes in FP32, preserves input dtype |
| **RMSNorm** | Efficient normalization | Root mean square, no bias term |
| **Dtype Preservation** | Avoid unnecessary conversions | Maintains tensor dtype through operations |
| **Accelerate Override** | Disable automatic FP32 conversion | `convert_outputs_to_fp32 = lambda x: x` |

### Integration with FramePack Pipeline

```mermaid
graph TD
    framepack_engine["FramePack Engine"] --> sampling_request["Sampling Request"]
    sampling_request --> wrapper_setup["fm_wrapper setup"]
    
    wrapper_setup --> model_prep["Model Preparation"]
    model_prep --> transformer["HunyuanVideoTransformer3D"]
    transformer --> normalization["Optimized Normalization"]
    
    sampling_request --> unipc_init["FlowMatchUniPC.__init__()"]
    unipc_init --> extra_args["extra_args setup"]
    extra_args --> cfg_params["CFG parameters"]
    extra_args --> dtype_params["Precision parameters"]
    
    wrapper_setup --> sample_call["sample_unipc()"]
    unipc_init --> sample_call
    
    sample_call --> iterative_solve["Iterative ODE solving"]
    iterative_solve --> model_calls["Transformer evaluations"]
    model_calls --> normalization
    
    iterative_solve --> progress_callback["Progress callbacks"]
    progress_callback --> framepack_engine
```

Sources: [diffusers_helper/dit_common.py:1-54](), [diffusers_helper/k_diffusion/wrapper.py:19-51](), [diffusers_helper/k_diffusion/uni_pc_fm.py:139-141]()

## Performance Characteristics

The numerical methods in FramePack are optimized for the specific constraints of video generation:

### Computational Efficiency

- **UniPC Order Control**: Dynamically increases from order 1 to 3 as sampling progresses
- **Minimal Function Evaluations**: Typically 10-20 transformer calls vs 50+ for DDPM
- **Memory Efficient**: Maintains only last N model evaluations in history buffer
- **Precision Adaptive**: Uses FP32 for critical computations, preserves mixed precision elsewhere

### Integration with TeaCache

The numerical methods work synergistically with TeaCache optimization:
- TeaCache can skip transformer evaluations when changes are minimal
- UniPC's predictor-corrector structure allows selective acceleration
- History buffer reuse across similar frame sections

Sources: [diffusers_helper/k_diffusion/uni_pc_fm.py:112-136](), [diffusers_helper/dit_common.py:7-53]()

---

# Page: Legal & Licensing

# Legal & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms, legal considerations, and compliance requirements for the FramePack system. It covers the primary software license, third-party dependencies, model licensing, and distribution requirements.

For technical implementation details, see [Architecture](#2). For installation procedures, see [Installation & Setup](#3).

## Primary Software License

FramePack is distributed under the **Apache License 2.0**, a permissive open-source license that allows for both commercial and non-commercial use, modification, and distribution.

### Key Permissions

The Apache 2.0 license grants users the following permissions:

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Software may be used for commercial purposes |
| **Modification** | Software may be modified |
| **Distribution** | Software may be distributed |
| **Patent Use** | License provides express grant of patent rights from contributors |
| **Private Use** | Software may be used and modified in private |

### Key Obligations

Users must comply with the following requirements:

| Obligation | Description |
|------------|-------------|
| **License Inclusion** | Must include copy of license with distributions |
| **Copyright Notice** | Must retain copyright notices |
| **State Changes** | Must indicate significant changes made to software |
| **Attribution** | Must provide attribution to original authors |

### License Text Location

The complete Apache 2.0 license text is located in [LICENSE:1-202]().

**Sources:** [LICENSE:1-202]()

## Licensing Architecture

The following diagram illustrates the licensing structure of FramePack and its dependencies:

### FramePack Licensing Structure

```mermaid
graph TB
    subgraph "FramePack Core"
        FP["FramePack System<br/>Apache 2.0"]
        UI["Gradio Interface<br/>demo_gradio.py"]
        Engine["Core Engine<br/>framepack modules"]
        Utils["Utility Functions<br/>utils modules"]
    end
    
    subgraph "Third-Party Dependencies"
        Torch["PyTorch<br/>BSD License"]
        HF["HuggingFace<br/>Apache 2.0"]
        Gradio["Gradio<br/>Apache 2.0"]
        Numpy["NumPy<br/>BSD License"]
        PIL["Pillow<br/>HPND License"]
    end
    
    subgraph "AI Models"
        HunyuanModel["HunyuanVideo Models<br/>Custom License"]
        VAEModel["VAE Models<br/>Custom License"]
        TextModel["Text Encoders<br/>Custom License"]
    end
    
    subgraph "Distribution Packages"
        WinPkg["Windows Package<br/>framepack_cu126_torch26.7z"]
        LinuxPkg["Linux Installation<br/>pip + requirements.txt"]
    end
    
    FP --> UI
    FP --> Engine
    FP --> Utils
    
    FP --> Torch
    FP --> HF
    FP --> Gradio
    FP --> Numpy
    FP --> PIL
    
    FP --> HunyuanModel
    FP --> VAEModel
    FP --> TextModel
    
    FP --> WinPkg
    FP --> LinuxPkg
```

**Sources:** [LICENSE:1-202](), [.gitignore:1-179]()

## Third-Party Dependencies

FramePack relies on several third-party libraries, each with their own licensing terms:

### Core Dependencies

| Library | License | Usage in FramePack |
|---------|---------|-------------------|
| **PyTorch** | BSD-3-Clause | Core tensor operations and neural network framework |
| **HuggingFace Transformers** | Apache 2.0 | Model loading and inference pipeline |
| **Gradio** | Apache 2.0 | Web interface implementation |
| **NumPy** | BSD-3-Clause | Numerical computations |
| **Pillow (PIL)** | HPND License | Image processing operations |

### Optional Dependencies

| Library | License | Usage in FramePack |
|---------|---------|-------------------|
| **Flash Attention** | BSD-3-Clause | Optimized attention mechanisms |
| **xformers** | BSD-3-Clause | Memory-efficient attention operations |
| **k-diffusion** | MIT License | Diffusion sampling algorithms |

### License Compatibility

All third-party dependencies use licenses that are compatible with Apache 2.0, ensuring no licensing conflicts in distribution or usage.

**Sources:** [.gitignore:1-179]()

## Model Licensing Considerations

FramePack utilizes large AI models from HuggingFace Hub, which have their own licensing terms separate from the FramePack software license.

### Model License Hierarchy

```mermaid
graph TB
    subgraph "FramePack Software"
        FPCode["FramePack Code<br/>Apache 2.0"]
        ModelLoader["Model Loading Logic<br/>Apache 2.0"]
    end
    
    subgraph "HuggingFace Models"
        HunyuanVideo["HunyuanVideo Models<br/>Custom Commercial License"]
        VAEModels["VAE Models<br/>Varies by Model"]
        TextEncoders["Text Encoders<br/>Varies by Model"]
    end
    
    subgraph "Usage Scenarios"
        Research["Research Use<br/>Generally Permitted"]
        Commercial["Commercial Use<br/>Requires Model License Review"]
        Distribution["Model Distribution<br/>Subject to Model Terms"]
    end
    
    FPCode --> ModelLoader
    ModelLoader --> HunyuanVideo
    ModelLoader --> VAEModels
    ModelLoader --> TextEncoders
    
    HunyuanVideo --> Research
    HunyuanVideo --> Commercial
    HunyuanVideo --> Distribution
```

### Model License Requirements

| Model Category | License Type | Key Restrictions |
|----------------|--------------|------------------|
| **HunyuanVideo** | Custom License | May require separate commercial licensing |
| **VAE Models** | Varies | Check individual model cards on HuggingFace |
| **Text Encoders** | Varies | LLaMA models have specific usage restrictions |

### Compliance Responsibilities

Users must:
1. Review individual model licenses before use
2. Ensure compliance with model-specific terms
3. Obtain commercial licenses where required
4. Attribute models according to their license terms

**Sources:** [.gitignore:1-179]()

## Distribution and Redistribution

### Permitted Distribution Forms

FramePack may be distributed in the following forms under Apache 2.0:

| Distribution Type | Requirements |
|-------------------|--------------|
| **Source Code** | Include LICENSE file and copyright notices |
| **Binary Packages** | Include LICENSE file and attribution |
| **Modified Versions** | Mark changes and include original license |
| **Compiled Applications** | Include license in documentation or about dialog |

### FramePack Distribution Packages

The project provides official distribution packages:

```mermaid
graph LR
    subgraph "Distribution Channels"
        GitHub["GitHub Repository<br/>Source Code"]
        WinPkg["Windows Package<br/>framepack_cu126_torch26.7z"]
        PyPI["PyPI Package<br/>pip install (future)"]
    end
    
    subgraph "Package Contents"
        SourceCode["Source Code<br/>Apache 2.0"]
        Dependencies["Bundled Dependencies<br/>Various Licenses"]
        Documentation["Documentation<br/>Apache 2.0"]
        LicenseFile["LICENSE File<br/>Required"]
    end
    
    GitHub --> SourceCode
    WinPkg --> Dependencies
    PyPI --> Documentation
    
    SourceCode --> LicenseFile
    Dependencies --> LicenseFile
    Documentation --> LicenseFile
```

### Redistribution Requirements

When redistributing FramePack:

1. **Include License**: Always include the [LICENSE:1-202]() file
2. **Preserve Copyright**: Maintain all copyright notices
3. **Document Changes**: If modified, clearly indicate changes made
4. **Third-Party Licenses**: Include licenses for bundled dependencies
5. **Model Licensing**: Ensure model licenses are properly documented

**Sources:** [LICENSE:89-128](), [.gitignore:1-179]()

## Compliance Requirements

### For End Users

| Use Case | Compliance Requirements |
|----------|------------------------|
| **Personal Use** | No additional requirements beyond license acknowledgment |
| **Research Use** | Cite FramePack and review model licenses |
| **Commercial Use** | Review model licenses; may require separate commercial agreements |
| **Educational Use** | Include attribution in course materials |

### For Developers

| Activity | Compliance Requirements |
|----------|------------------------|
| **Code Contributions** | Contributions licensed under Apache 2.0 |
| **Fork/Modification** | Maintain license headers and attribution |
| **Integration** | Ensure license compatibility with target project |
| **Packaging** | Include all required license files |

### For Distributors

| Distribution Method | Compliance Requirements |
|--------------------|------------------------|
| **Binary Distribution** | Include LICENSE file and copyright notices |
| **Source Distribution** | Preserve all license headers and files |
| **Cloud Deployment** | Provide license information to end users |
| **Commercial Packaging** | Review model licensing for commercial use |

**Sources:** [LICENSE:89-128](), [LICENSE:143-174]()

## Legal Disclaimers and Limitations

### Warranty Disclaimer

As stated in the Apache 2.0 license, FramePack is provided "AS IS" without warranties of any kind. Key disclaimers include:

- **No Warranty**: No express or implied warranties
- **No Liability**: Limited liability for damages
- **User Responsibility**: Users assume risks of use
- **No Support Guarantee**: No obligation to provide support

### Patent Considerations

The Apache 2.0 license includes patent grant provisions:

- **Patent Grant**: Contributors grant patent rights for their contributions
- **Patent Termination**: Patent rights terminate if user initiates patent litigation
- **Defensive Termination**: Protects against patent trolling

### Export Control

Users should be aware of potential export control restrictions:

- AI models may be subject to export control regulations
- Commercial use may require compliance with local laws
- International distribution may have additional requirements

**Sources:** [LICENSE:143-174]()

## Compliance Checklist

### Before Using FramePack

- [ ] Review Apache 2.0 license terms
- [ ] Understand model licensing requirements
- [ ] Verify intended use is permitted
- [ ] Plan for attribution requirements

### Before Distributing

- [ ] Include LICENSE file
- [ ] Preserve copyright notices
- [ ] Document any modifications
- [ ] Review model distribution rights
- [ ] Test compliance with target environment

### For Commercial Use

- [ ] Review model commercial licensing
- [ ] Obtain necessary model licenses
- [ ] Implement proper attribution
- [ ] Consult legal counsel if needed

**Sources:** [LICENSE:1-202]()

---

*This page provides general information about licensing and legal considerations. For specific legal questions, consult qualified legal counsel.*