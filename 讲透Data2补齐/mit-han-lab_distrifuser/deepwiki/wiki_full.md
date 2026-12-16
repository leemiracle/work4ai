# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/__version__.py](distrifuser/__version__.py)

</details>



This document provides an introduction to DistriFusion, a training-free distributed inference system designed to accelerate high-resolution diffusion model inference across multiple GPUs without sacrificing image quality. For installation instructions, see [Installation and Setup](#1.1). For quick usage examples, see [Quick Start Guide](#1.2).

## What is DistriFusion?

DistriFusion is a distributed inference framework that enables efficient execution of diffusion models (like Stable Diffusion and SDXL) across multiple GPUs. Unlike naive distributed approaches that create boundary artifacts, DistriFusion implements specialized communication strategies to maintain image quality while achieving near-linear speedup with additional GPUs.

```mermaid
graph TD
    subgraph "System Purpose"
        A["High-resolution diffusion models"] --> B["Slow inference on single GPU"]
        B --> C["DistriFusion distributed inference"]
        C --> D["Near-linear speedup with multiple GPUs"]
        C --> E["Preserved image quality"]
    end
```

Sources: [README.md:1-20](), [README.md:21-23]()

## Core Components

DistriFusion extends Hugging Face's diffusion pipelines with distributed execution capabilities through several key components:

```mermaid
graph TD
    subgraph "DistriFusion Architecture"
        Config["DistriConfig
        Configuration parameters"]
        
        subgraph "Pipelines"
            SDXL["DistriSDXLPipeline
            SDXL implementation"]
            SD["DistriSDPipeline
            SD1.4/2.0 implementation"]
        end
        
        subgraph "Parallelism Strategies"
            PP["Patch Parallelism
            DistriUNetPP"]
            TP["Tensor Parallelism
            DistriUNetTP"]
            NP["Naive Patch
            NaivePatchUNet"]
        end
        
        subgraph "Communication"
            Comm["Communication Manager
            Synchronous/Asynchronous"]
            GNSync["GroupNorm
            Synchronization"]
        end
        
        Config --> SDXL
        Config --> SD
        SDXL --> PP
        SDXL --> TP
        SDXL --> NP
        SD --> PP
        SD --> TP
        SD --> NP
        PP --> Comm
        TP --> Comm
        NP --> Comm
        Comm --> GNSync
    end
```

Sources: [README.md:76-111]()

## Key Concepts

### 1. Pipeline Integration

DistriFusion integrates seamlessly with the Hugging Face diffusion ecosystem by wrapping standard pipelines like `StableDiffusionXLPipeline` with distributed equivalents (`DistriSDXLPipeline`). This maintains API compatibility while adding distributed execution capabilities.

### 2. Parallelism Strategies

DistriFusion offers three parallelism strategies:

1. **Patch Parallelism**: Divides the image spatially across GPUs with sophisticated boundary handling
2. **Tensor Parallelism**: Splits model layers across GPUs
3. **Naive Patch**: A baseline approach that divides the image without boundary handling (for comparison)

### 3. Two-Phase Communication Strategy

DistriFusion's key innovation is its communication approach:

```mermaid
sequenceDiagram
    participant GPU1
    participant GPU2
    
    Note over GPU1, GPU2: Phase 1: Synchronous Communication
    GPU1->>GPU2: Exchange boundary information at first step
    GPU2->>GPU1: Full synchronization for global context
    
    Note over GPU1, GPU2: Phase 2: Asynchronous Communication
    par Asynchronous Operation
        GPU1->>GPU2: Send boundary data
        GPU2->>GPU1: Send boundary data
    and
        GPU1->>GPU1: Continue computation
        GPU2->>GPU2: Continue computation
    end
    
    Note over GPU1, GPU2: Communication overhead hidden in computation
```

Sources: [README.md:21-23]()

## Code Structure and Execution Flow

The main execution path in DistriFusion begins with configuration and pipeline setup, followed by distributed inference:

```mermaid
graph TD
    subgraph "Initialization"
        Config["DistriConfig
        Configure resolution, parallelism, etc."]
        Pipeline["DistriSDXLPipeline.from_pretrained()
        Load model with distributed settings"]
    end
    
    subgraph "Execution"
        Call["pipeline(prompt, generator)
        Execute distributed inference"]
        UNet["DistriUNet models
        Process patches in parallel"]
        Comm["Communication between devices
        Exchange boundary information"]
        Output["Return generated image"]
    end
    
    Config --> Pipeline
    Pipeline --> Call
    Call --> UNet
    UNet --> Comm
    Comm --> UNet
    UNet --> Output
```

Sources: [README.md:76-111]()

## Performance Characteristics

DistriFusion achieves significant speedups while maintaining image quality:

- Near-linear speedup with increasing GPU count for high-resolution images
- Quality preservation through sophisticated boundary handling
- Particularly effective for very high-resolution images (3840×3840 and higher)

When generating 3840×3840 images with SDXL, DistriFusion achieves:
- 1.8× speedup with 2 GPUs
- 3.4× speedup with 4 GPUs
- 6.1× speedup with 8 GPUs

Sources: [README.md:25-30](), [README.md:34-37]()

## Implementation Details

DistriFusion implements several optimizations to maximize performance:

1. **CUDA Graph optimization** for reduced kernel launch overhead
2. **Asynchronous communication** to hide latency
3. **GroupNorm synchronization modes** to balance accuracy and performance
4. **Batch splitting options** for classifier-free guidance

Sources: [README.md:146-163]()

## Relation to Other Wiki Pages

For more detailed information about specific components:

- For detailed architecture information, see [Core Architecture](#2)
- For in-depth explanation of parallelism strategies, see [Parallelism Strategies](#3)
- For practical usage instructions, see [Usage Guide](#4)
- For performance optimization details, see [Performance Optimization](#5)

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page provides instructions for installing DistriFusion and setting up your environment to run distributed diffusion model inference. DistriFusion enables accelerated inference of high-resolution diffusion models across multiple GPUs without sacrificing image quality. For information on how to use DistriFusion after installation, see [Quick Start Guide](#1.2).

## System Requirements

DistriFusion requires specific hardware and software configurations to function properly:

```mermaid
flowchart TD
    subgraph "System Requirements"
        A["Hardware Requirements"] --> B["NVIDIA GPU"]
        A --> C["Multi-GPU Setup (optional)"]
        D["Software Requirements"] --> E["Python 3.10+"]
        D --> F["CUDA 12.0+"]
        D --> G["CuDNN compatible with CUDA"]
        D --> H["PyTorch 2.2"]
    end
```

Sources: [README.md:46-50](), [setup.py:26-27]()

### Hardware Requirements

- **GPU**: NVIDIA GPU(s) capable of running CUDA 12.0 or higher
- **Multi-GPU Setup**: For distributed inference, multiple GPUs are recommended to take full advantage of DistriFusion's capabilities
- **Memory**: Sufficient GPU memory to load diffusion models (SDXL requires approximately 12-16GB per GPU, depending on batch size and resolution)

## Installation Methods

DistriFusion offers three installation methods to suit different use cases:

```mermaid
flowchart LR
    subgraph "Installation Methods"
        A["PyPI Installation"] --> D["pip install distrifuser"]
        B["GitHub Installation"] --> E["pip install git+https://github.com/mit-han-lab/distrifuser.git"]
        C["Local Development"] --> F["git clone repository\npip install -e ."]
    end
```

Sources: [README.md:54-74]()

### From PyPI (Recommended)

The simplest method is to install DistriFusion directly from PyPI:

```
pip install distrifuser
```

### From GitHub

To install the latest version from GitHub:

```
pip install git+https://github.com/mit-han-lab/distrifuser.git
```

### Local Installation (for Development)

For development purposes or to make modifications to the source code:

```
git clone git@github.com:mit-han-lab/distrifuser.git
cd distrifuser
pip install -e .
```

## Dependencies

DistriFusion depends on several packages to function correctly:

```mermaid
graph TD
    subgraph "Dependency Structure"
        DF["DistriFusion"]
        
        subgraph "Core Dependencies"
            PT["PyTorch >= 2.2"]
            DF --> PT
            
            DIFF["diffusers == 0.24.0"]
            DF --> DIFF
            
            TF["transformers"]
            DF --> TF
            
            TQDM["tqdm"]
            DF --> TQDM
        end
        
        subgraph "Benchmark Dependencies (Optional)"
            TP["torchprofile"]
            DS["datasets"]
            TM["torchmetrics"]
            DOM["dominate"]
            CFID["clean-fid"]
            
            BENCH["Benchmarking"] --> TP
            BENCH --> DS
            BENCH --> TM
            BENCH --> DOM
            BENCH --> CFID
            
            DF -.-> BENCH
        end
    end
```

Sources: [README.md:114-119](), [setup.py:15-16]()

### Core Dependencies

The primary dependencies are automatically installed when installing DistriFusion:

- PyTorch >= 2.2
- diffusers == 0.24.0
- transformers
- tqdm

### Benchmark Dependencies (Optional)

If you plan to run benchmarks or evaluate model quality, additional dependencies are required:

```
pip install git+https://github.com/zhijian-liu/torchprofile datasets torchmetrics dominate clean-fid
```

## Environment Setup

### Creating a Virtual Environment (Recommended)

It's recommended to use a virtual environment to avoid conflicts with other packages:

1. Create a new virtual environment:
   ```
   python -m venv distrifusion-env
   ```

2. Activate the virtual environment:
   - On Windows:
     ```
     distrifusion-env\Scripts\activate
     ```
   - On macOS/Linux:
     ```
     source distrifusion-env/bin/activate
     ```

3. Install DistriFusion within the environment:
   ```
   pip install distrifuser
   ```

### Multi-GPU Setup

DistriFusion is designed to work with multiple GPUs. To use DistriFusion with distributed inference:

1. Ensure all GPUs are visible to the system:
   ```
   nvidia-smi
   ```

2. DistriFusion uses PyTorch's distributed package, which will be configured through the `torchrun` command when running examples.

## Verifying Installation

To verify that DistriFusion has been installed correctly, you can check the installed packages:

```
pip list | grep distrifuser
```

The next step after installation is to try running a simple example. This is covered in the [Quick Start Guide](#1.2).

## Troubleshooting Common Issues

### CUDA Version Incompatibility

If you encounter CUDA version incompatibility errors, ensure that your PyTorch installation matches your CUDA version. You may need to reinstall PyTorch with the correct CUDA version:

```
pip uninstall torch
pip install torch==2.2.0 --index-url https://download.pytorch.org/whl/cu121 # for CUDA 12.1
```

### ImportError for Diffusers

If you encounter import errors related to diffusers, ensure you have exactly version 0.24.0 installed:

```
pip install diffusers==0.24.0
```

Sources: [setup.py:15]()

### Multiple GPU Communication Issues

If you encounter issues with multi-GPU communication:

1. Ensure your distributed environment is correctly set up
2. Verify that all GPUs are on the same NUMA node for optimal performance
3. Check that your network configuration allows inter-GPU communication

The installation and setup process is now complete. You can proceed to the [Quick Start Guide](#1.2) to begin using DistriFusion for distributed diffusion model inference.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sd_example.py](scripts/sd_example.py)

</details>



This guide provides simple examples to help you get started with DistriFusion quickly. It covers installation, basic configuration, and running your first distributed diffusion models. For detailed information about the core architecture, see [Core Architecture](#2) or for specifics on parallelism strategies, see [Parallelism Strategies](#3).

## Installation

DistriFusion requires Python 3, CUDA 12.0 or higher, and PyTorch 2.2. You can install DistriFusion using one of the following methods:

### Using PyPI

```bash
pip install distrifuser
```

### Using GitHub

```bash
pip install git+https://github.com/mit-han-lab/distrifuser.git
```

### For Development

```bash
git clone git@github.com:mit-han-lab/distrifuser.git
cd distrifuser
pip install -e .
```

Sources: [README.md:56-74]()

## Basic DistriFusion Workflow

```mermaid
flowchart LR
    A["Create DistriConfig"] --> B["Initialize Pipeline"]
    B --> C["Prepare Pipeline"]
    C --> D["Generate Images"]
    
    subgraph "Key Components"
        A
        B
    end
```

DistriFusion follows a simple workflow pattern that builds on top of Hugging Face's diffusers library. The key difference is the addition of a distributed configuration and specialized pipelines.

Sources: [README.md:77-90]()

## Using SDXL with DistriFusion

Here's a minimal example for running Stable Diffusion XL with DistriFusion:

```python
import torch

from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# 1. Create distributed configuration
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# 2. Initialize the pipeline with the configuration
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# 3. Generate an image
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# 4. Save the image (only on the primary GPU)
if distri_config.rank == 0:
    image.save("astronaut.png")
```

Sources: [README.md:76-101]()

## Using Stable Diffusion 1.4/2.0 with DistriFusion

DistriFusion also supports Stable Diffusion 1.4 and 2.0 models through the `DistriSDPipeline`:

```python
import torch

from distrifuser.pipelines import DistriSDPipeline
from distrifuser.utils import DistriConfig

# 1. Create distributed configuration
distri_config = DistriConfig(height=512, width=512, warmup_steps=4)

# 2. Initialize the pipeline with the configuration
pipeline = DistriSDPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="CompVis/stable-diffusion-v1-4",
)

# 3. Generate an image
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# 4. Save the image (only on the primary GPU)
if distri_config.rank == 0:
    image.save("astronaut.png")
```

Sources: [README.md:111](), [scripts/sd_example.py:1-19]()

## Configuration and Pipeline Relationship

```mermaid
classDiagram
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +sync_mode: str
        +split_batch: bool
        +warmup_steps: int
        +use_cuda_graph: bool
        +split_scheme: str
    }
    
    class DistriSDXLPipeline {
        +from_pretrained(DistriConfig)
        +prepare()
        +__call__(prompt, generator)
    }
    
    class DistriSDPipeline {
        +from_pretrained(DistriConfig)
        +prepare()
        +__call__(prompt, generator)
    }
    
    DistriConfig -- DistriSDXLPipeline : configures
    DistriConfig -- DistriSDPipeline : configures
```

The `DistriConfig` class is central to DistriFusion's operation. It controls various aspects of distributed inference, including:

- Image dimensions (`height`, `width`)
- Parallelism strategy (`parallelism`)
- Synchronization mode (`sync_mode`)
- Warmup steps for optimization (`warmup_steps`)
- CUDA graph usage for acceleration (`use_cuda_graph`)

For more details on configuration options, see [Configuration System](#2.2).

Sources: [README.md:77-90]()

## Running with Multiple GPUs

DistriFusion is designed to distribute diffusion model inference across multiple GPUs. To run the examples with multiple GPUs, use `torchrun`:

```bash
torchrun --nproc_per_node=N_GPUS scripts/sdxl_example.py
```

Replace `N_GPUS` with the number of GPUs you want to use. This will launch the script on multiple GPUs and DistriFusion will automatically distribute the computation.

```mermaid
sequenceDiagram
    participant User
    participant Script as "Python Script"
    participant Torchrun
    participant DistriConfig
    participant Pipeline as "DistriSDXLPipeline"
    participant GPU1
    participant GPU2
    
    User->>Torchrun: torchrun --nproc_per_node=2 script.py
    Torchrun->>Script: Launch on multiple GPUs
    Script->>DistriConfig: Create with height, width, etc.
    Script->>Pipeline: Initialize with DistriConfig
    Pipeline->>GPU1: Assign part of computation
    Pipeline->>GPU2: Assign part of computation
    GPU1-->>GPU2: Coordinate through communication
    GPU1->>Pipeline: Return partial results
    GPU2->>Pipeline: Return partial results
    Pipeline->>Script: Return combined image
    Script->>User: Save image (on rank 0)
```

Sources: [README.md:106-107]()

## Key Configuration Options

When creating a `DistriConfig` object, you can specify several parameters to control the distribution behavior:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `height` | Height of the generated image | Required | 512, 1024, etc. |
| `width` | Width of the generated image | Required | 512, 1024, etc. |
| `parallelism` | Parallelism strategy | "patch" | "patch", "tensor", "naive_patch" |
| `sync_mode` | GroupNorm synchronization mode | "stale_gn" | "sync_gn", "stale_gn", "naive_gn" |
| `split_batch` | Whether to split batch for classifier-free guidance | True | True, False |
| `warmup_steps` | Number of additional warmup steps | 4 | 1, 2, 4, 8 |
| `use_cuda_graph` | Whether to use CUDA graph for acceleration | False | True, False |

Sources: [README.md:77-90](), [README.md:126-136](), [README.md:154-162]()

## Benchmarking and Performance

For benchmarking DistriFusion's performance, see the comprehensive guide in the [Benchmarking and Evaluation](#4.2) section. You can generate images with COCO captions and measure quality metrics (PSNR, LPIPS, FID) or benchmark latency.

DistriFusion shows impressive speedups when scaling to multiple GPUs, especially at higher resolutions:

- 1.8× speedup with 2 A100 GPUs
- 3.4× speedup with 4 A100 GPUs
- 6.1× speedup with 8 A100 GPUs (3840×3840 resolution)

Sources: [README.md:115-162]()

## Next Steps

After you've successfully run your first distributed diffusion model inference with DistriFusion, you can explore:

- Different parallelism strategies in [Parallelism Strategies](#3)
- Advanced configuration options in [Advanced Configuration](#4.3)
- Performance optimization in [Performance Optimization](#5)

Sources: [README.md:1-45]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



This document provides a technical overview of DistriFusion's core architecture, explaining its key components and how they interact to enable distributed inference for diffusion models. For detailed information about specific parallelism strategies, see [Parallelism Strategies](#3), and for configuration details, see [Configuration System](#2.2).

## System Overview

DistriFusion extends Hugging Face's diffusion pipelines to distribute computations across multiple GPUs without requiring model modifications. The system implements three different parallelism strategies and a two-phase communication approach to balance accuracy and performance.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface"
        Scripts["User Scripts"]
        Scripts --> Config["DistriConfig"]
    end
    
    subgraph "Pipeline Layer"
        Config --> SDXL["DistriSDXLPipeline"]
        Config --> SD["DistriSDPipeline"]
    end
    
    subgraph "Model Layer"
        SDXL --> PPUnet["DistriUNetPP"]
        SDXL --> TPUnet["DistriUNetTP"]
        SDXL --> NPUnet["NaivePatchUNet"]
        
        SD --> PPUnet
        SD --> TPUnet
        SD --> NPUnet
    end
    
    subgraph "Communication Layer"
        PPUnet --> Comm["PatchParallelismCommManager"]
        NPUnet --> Comm
    end
    
    subgraph "Hugging Face Integration"
        SDXL --> HF_SDXL["StableDiffusionXLPipeline"]
        SD --> HF_SD["StableDiffusionPipeline"]
        
        PPUnet --> HF_UNet["UNet2DConditionModel"]
        TPUnet --> HF_UNet
        NPUnet --> HF_UNet
    end
    
    subgraph "Optimization"
        PPUnet --> CudaGraph["CUDA Graph"]
        TPUnet --> CudaGraph
        NPUnet --> CudaGraph
    end
```

Sources: [`distrifuser/pipelines.py:10-42`](), [`distrifuser/pipelines.py:170-199`]()

## Pipeline Architecture

DistriFusion provides two main distributed pipeline classes that wrap Hugging Face's diffusion pipelines:

1. `DistriSDXLPipeline`: Wraps `StableDiffusionXLPipeline` for SDXL models
2. `DistriSDPipeline`: Wraps `StableDiffusionPipeline` for standard SD models

These pipelines maintain the same API as their Hugging Face counterparts but add distributed inference capabilities.

```mermaid
classDiagram
    class DistriConfig {
        +height int
        +width int
        +parallelism str
        +sync_mode str
        +split_batch bool
        +warmup_steps int
        +use_cuda_graph bool
        +split_scheme str
        +device torch.device
        +n_device_per_batch int
        +do_classifier_free_guidance bool
    }
    
    class DistriSDXLPipeline {
        +pipeline StableDiffusionXLPipeline
        +distri_config DistriConfig
        +static_inputs dict
        +from_pretrained(DistriConfig, **kwargs) DistriSDXLPipeline
        +prepare() void
        +__call__(**kwargs) images
    }
    
    class DistriSDPipeline {
        +pipeline StableDiffusionPipeline
        +distri_config DistriConfig
        +static_inputs dict
        +from_pretrained(DistriConfig, **kwargs) DistriSDPipeline
        +prepare() void
        +__call__(**kwargs) images
    }
    
    DistriConfig <-- DistriSDXLPipeline : configures
    DistriConfig <-- DistriSDPipeline : configures
```

Sources: [`distrifuser/pipelines.py:10-169`](), [`distrifuser/pipelines.py:170-299`]()

### Initialization Process

Both pipeline classes follow a similar initialization workflow:

1. Load the UNet model from the pretrained model
2. Wrap the UNet model with the appropriate distributed implementation based on the parallelism strategy
3. Initialize the complete pipeline with the wrapped UNet
4. Prepare static inputs and communication buffers for efficient inference

```mermaid
sequenceDiagram
    participant User
    participant DistriPipeline as "DistriSDXLPipeline"
    participant HFUNet as "UNet2DConditionModel"
    participant DistriUNet as "DistriUNetPP/TP"
    participant CommManager as "PatchParallelismCommManager"
    
    User->>DistriPipeline: from_pretrained(distri_config)
    DistriPipeline->>HFUNet: from_pretrained()
    DistriPipeline->>DistriUNet: initialize(unet, distri_config)
    DistriPipeline->>DistriPipeline: initialize pipeline
    DistriPipeline->>DistriPipeline: prepare()
    
    DistriPipeline->>DistriPipeline: prepare static inputs
    DistriPipeline->>CommManager: create buffer for communication
    DistriPipeline->>DistriUNet: pre-run for initialization
    
    alt use_cuda_graph == True
        DistriPipeline->>DistriUNet: setup CUDA Graph
    end
```

Sources: [`distrifuser/pipelines.py:19-42`](), [`distrifuser/pipelines.py:60-167`](), [`distrifuser/pipelines.py:179-199`](), [`distrifuser/pipelines.py:218-299`]()

## UNet Models and Parallelism Strategies

The core of DistriFusion is its distributed UNet implementations that enable different parallelism strategies:

| Parallelism Strategy | Implementation Class | Description |
|----------------------|----------------------|-------------|
| Patch Parallelism    | `DistriUNetPP`       | Splits image into patches and processes each on a different GPU with boundary communication |
| Tensor Parallelism   | `DistriUNetTP`       | Distributes the model's parameters across multiple GPUs |
| Naive Patch          | `NaivePatchUNet`     | Splits image into patches without proper boundary communication (baseline) |

```mermaid
graph TD
    UNet["UNet2DConditionModel"] --> Distri["Distributed UNet Models"]
    
    Distri --> DistriPP["DistriUNetPP"]
    Distri --> DistriTP["DistriUNetTP"]
    Distri --> NaivePatch["NaivePatchUNet"]
    
    DistriPP --> Interface["Common Interface"]
    DistriTP --> Interface
    NaivePatch --> Interface
    
    Interface --> Methods["set_counter(counter)
set_comm_manager(comm_manager)
setup_cuda_graph(outputs, graphs)
forward(sample, timestep, ...)"]
```

Sources: [`distrifuser/pipelines.py:4-6`](), [`distrifuser/pipelines.py:30-36`](), [`distrifuser/pipelines.py:188-194`]()

## Two-Phase Communication Strategy

DistriFusion's key innovation is its two-phase communication strategy, which provides both high quality and performance:

```mermaid
sequenceDiagram
    participant GPU1
    participant GPU2
    participant GPU3
    participant GPU4
    
    Note over GPU1,GPU4: Phase 1: Synchronous Communication (First Step)
    
    par First Diffusion Step
        GPU1->>GPU1: Process Patch 1
        GPU2->>GPU2: Process Patch 2
        GPU3->>GPU3: Process Patch 3
        GPU4->>GPU4: Process Patch 4
    end
    
    par Synchronous Boundary Exchange
        GPU1->>GPU2: Send Boundary Data
        GPU2->>GPU1: Send Boundary Data
        GPU2->>GPU3: Send Boundary Data
        GPU3->>GPU2: Send Boundary Data
        GPU3->>GPU4: Send Boundary Data
        GPU4->>GPU3: Send Boundary Data
    end
    
    Note over GPU1,GPU4: Phase 2: Asynchronous Communication (Subsequent Steps)
    
    par Computation and Communication Overlap
        GPU1->>GPU2: Async Send (Previous Step Activation)
        GPU2->>GPU1: Async Send (Previous Step Activation)
        GPU2->>GPU3: Async Send (Previous Step Activation)
        GPU3->>GPU2: Async Send (Previous Step Activation)
        GPU3->>GPU4: Async Send (Previous Step Activation)
        GPU4->>GPU3: Async Send (Previous Step Activation)
        
        GPU1->>GPU1: Process Next Iteration
        GPU2->>GPU2: Process Next Iteration
        GPU3->>GPU3: Process Next Iteration
        GPU4->>GPU4: Process Next Iteration
    end
```

Sources: [`README.md:21-23`]()

### Key Benefits:

1. **First Step (Synchronous)**: Establishes a global context that prevents boundary artifacts
2. **Subsequent Steps (Asynchronous)**: Overlaps communication with computation to hide latency
3. **Result**: Near-linear scaling with multiple GPUs while maintaining image quality

## Communication System

The communication system coordinates data exchange between GPUs during distributed inference:

```mermaid
classDiagram
    class PatchParallelismCommManager {
        +distri_config DistriConfig
        +numel int
        +send_buffer Tensor
        +recv_buffer Tensor
        +create_buffer() void
        +clear() void
        +send_async(send_data, dst_rank) void
        +recv_async(src_rank) Tensor
        +synchronize() void
    }
    
    class DistriUNetPP {
        +model UNet2DConditionModel
        +distri_config DistriConfig
        +comm_manager PatchParallelismCommManager
        +set_comm_manager(comm_manager) void
        +forward(sample, timestep, ...) Tensor
    }
    
    class NaivePatchUNet {
        +model UNet2DConditionModel
        +distri_config DistriConfig
        +comm_manager PatchParallelismCommManager
        +set_comm_manager(comm_manager) void
        +forward(sample, timestep, ...) Tensor
    }
    
    PatchParallelismCommManager <-- DistriUNetPP : uses
    PatchParallelismCommManager <-- NaivePatchUNet : uses
```

Sources: [`distrifuser/pipelines.py:7`](), [`distrifuser/pipelines.py:132-141`](), [`distrifuser/pipelines.py:264-273`]()

## Performance Optimizations

DistriFusion implements several performance optimizations:

### CUDA Graph Optimization

CUDA graphs capture and replay sequences of CUDA operations, reducing kernel launch overhead:

```mermaid
graph TD
    subgraph "CUDA Graph Setup"
        Init["Initialize Static Inputs"] --> Graph["Create CUDA Graph"]
        Graph --> Capture["Capture UNet Forward Pass"]
        Capture --> Store["Store Graph and Outputs"]
    end
    
    subgraph "Inference with CUDA Graph"
        InfStart["Start Inference"] --> CheckUse["Check use_cuda_graph"]
        CheckUse -->|"Yes"| Replay["Replay CUDA Graph"]
        CheckUse -->|"No"| Normal["Normal Forward Pass"]
        Replay --> Result["Return Result"]
        Normal --> Result
    end
```

Sources: [`distrifuser/pipelines.py:147-165`](), [`distrifuser/pipelines.py:279-297`]()

### Warmup Steps

DistriFusion uses configurable warmup steps to ensure the model reaches a stable state before capturing CUDA graphs and starting normal inference. The `warmup_steps` parameter controls this behavior.

## Integration with Hugging Face Diffusers

DistriFusion integrates seamlessly with Hugging Face's diffusers library, allowing users to use distributed inference with minimal code changes:

```python
# Standard Hugging Face usage
from diffusers import StableDiffusionXLPipeline
pipeline = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0")
image = pipeline(prompt="Astronaut in a jungle")

# DistriFusion equivalent
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig
distri_config = DistriConfig(height=1024, width=1024)
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0"
)
image = pipeline(prompt="Astronaut in a jungle")
```

Sources: [`README.md:76-101`]()

## Complete Data Flow

The following diagram illustrates the complete data flow during distributed inference:

```mermaid
graph TD
    User["User Code"] --> Config["DistriConfig"]
    Config --> Pipeline["DistriSDXLPipeline"]
    Pipeline --> PrepareLatents["Prepare Latents"]
    Pipeline --> EncodePrompt["Encode Prompt"]
    
    PrepareLatents --> UNetInput["UNet Input"]
    EncodePrompt --> UNetInput
    
    UNetInput --> UNet["DistriUNet (PP/TP/Naive)"]
    UNet --> SplitInput["Split Input by Patches/Tensors"]
    
    subgraph "Multi-GPU Processing"
        SplitInput --> GPU1["Process on GPU 1"]
        SplitInput --> GPU2["Process on GPU 2"]
        GPU1 <--> Comm["Communication Manager"] <--> GPU2
    end
    
    GPU1 --> MergeOutput["Merge Output"]
    GPU2 --> MergeOutput
    
    MergeOutput --> Noise["Noise Prediction"]
    Noise --> Sampler["Diffusion Sampler"]
    Sampler --> DecodeLatents["Decode Latents (VAE)"]
    DecodeLatents --> FinalImage["Final Image"]
    
    FinalImage --> UserOutput["Return to User"]
```

Sources: [`distrifuser/pipelines.py:47-58`](), [`distrifuser/pipelines.py:205-216`]()

## Summary

DistriFusion's core architecture consists of:

1. **Distributed Pipelines**: `DistriSDXLPipeline` and `DistriSDPipeline` that extend Hugging Face's pipelines
2. **UNet Model Wrappers**: Different implementations for various parallelism strategies
3. **Two-Phase Communication**: Synchronous in the first step, asynchronous afterward
4. **Performance Optimizations**: Including CUDA graphs and configurable warmup steps

This architecture enables distributed inference that scales efficiently across multiple GPUs while maintaining image quality.

Sources: [`README.md:21-23`](), [`distrifuser/pipelines.py`]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



The Pipeline System in DistriFusion serves as the primary interface between users and distributed diffusion models. This system enables high-resolution image generation by distributing computation across multiple GPUs while maintaining a familiar API compatible with Hugging Face's diffusers library.

For information about how distributed configuration works, see [Configuration System](#2.2). For details on the communication between GPUs, see [Communication System](#2.3).

## Overview

DistriFusion provides two main pipeline classes that wrap Hugging Face's diffusion pipelines:

1. `DistriSDXLPipeline` - Wraps Stable Diffusion XL models
2. `DistriSDPipeline` - Wraps Stable Diffusion 1.x/2.x models

These pipelines allow users to generate images using distributed computation across multiple GPUs without changing the familiar Hugging Face API.

```mermaid
graph TD
    subgraph "User Interface"
        User["User Code"] --> Scripts["Python Scripts"]
        Scripts --> Pipeline["DistriSDXLPipeline/DistriSDPipeline"]
    end
    
    subgraph "Configuration"
        Config["DistriConfig"] --> Pipeline
    end
    
    subgraph "Model Integration"
        Pipeline --> HFPipeline["HF Diffusers Pipeline"]
        HFPipeline --> DistriUNet["Distributed UNet Models"]
        DistriUNet --> OriginalUNet["UNet2DConditionModel"]
    end
    
    subgraph "Parallelism Options"
        ParallelismStrat["Parallelism Strategy"] --> DistriUNetPP["DistriUNetPP (Patch)"]
        ParallelismStrat --> DistriUNetTP["DistriUNetTP (Tensor)"]
        ParallelismStrat --> NaivePatchUNet["NaivePatchUNet"]
        DistriUNetPP --> DistriUNet
        DistriUNetTP --> DistriUNet
        NaivePatchUNet --> DistriUNet
    end
    
    subgraph "Optimization"
        DistriUNet --> CommSystem["Communication System"]
        DistriUNet --> CUDAGraph["CUDA Graph Acceleration"]
    end
```

Sources: [distrifuser/pipelines.py:10-169](). [README.md:77-107]()

## Pipeline Class Structure

The pipeline classes act as wrappers around Hugging Face pipelines, adding distributed computation capabilities while preserving the same interface.

```mermaid
classDiagram
    class DistriSDXLPipeline {
        +pipeline: StableDiffusionXLPipeline
        +distri_config: DistriConfig
        +static_inputs: dict
        +from_pretrained(distri_config, **kwargs)
        +prepare()
        +__call__(*args, **kwargs)
        +set_progress_bar_config(**kwargs)
    }
    
    class DistriSDPipeline {
        +pipeline: StableDiffusionPipeline
        +distri_config: DistriConfig
        +static_inputs: dict
        +from_pretrained(distri_config, **kwargs)
        +prepare()
        +__call__(*args, **kwargs)
        +set_progress_bar_config(**kwargs)
    }
    
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +device: torch.device
        +n_device_per_batch: int
        +warmup_steps: int
        +use_cuda_graph: bool
    }
    
    DistriConfig <-- DistriSDXLPipeline
    DistriConfig <-- DistriSDPipeline
```

Sources: [distrifuser/pipelines.py:10-13](), [distrifuser/pipelines.py:170-173]()

## Initialization Process

The pipeline initialization follows these steps:

1. Create a `DistriConfig` object with desired parameters
2. Load the UNet model from the pretrained model
3. Wrap the UNet with the appropriate distributed implementation based on the chosen parallelism strategy
4. Initialize the HF pipeline with the wrapped UNet
5. Prepare the pipeline for distributed inference

```mermaid
sequenceDiagram
    participant User
    participant Config as "DistriConfig"
    participant Pipeline as "DistriSDXLPipeline"
    participant UNet as "UNet2DConditionModel"
    participant DistribUNet as "DistriUNet (PP/TP/Naive)"
    participant HFPipeline as "StableDiffusionXLPipeline"
    
    User->>Config: Create(height, width, ...)
    User->>Pipeline: from_pretrained(distri_config, ...)
    Pipeline->>UNet: from_pretrained()
    
    alt parallelism="patch"
        Pipeline->>DistribUNet: DistriUNetPP(unet, config)
    else parallelism="tensor"
        Pipeline->>DistribUNet: DistriUNetTP(unet, config)
    else parallelism="naive_patch"
        Pipeline->>DistribUNet: NaivePatchUNet(unet, config)
    end
    
    Pipeline->>HFPipeline: from_pretrained(unet=distrib_unet)
    Pipeline->>Pipeline: prepare()
    Pipeline-->>User: pipeline instance
```

Sources: [distrifuser/pipelines.py:20-42](), [distrifuser/pipelines.py:180-200]()

## The `prepare` Method

The `prepare` method performs crucial initialization steps:

1. Creates static inputs for the UNet (latents, timesteps, prompt embeddings)
2. Sets up the communication manager if multiple devices are used
3. Performs a pre-run to warm up the model
4. Optionally sets up CUDA graphs for performance optimization

This preparation step ensures all devices have the necessary resources before inference begins.

```mermaid
graph TD
    subgraph "prepare() method"
        Start["Start prepare()"] --> StaticInputs["Create static inputs"]
        StaticInputs --> CheckMultiGPU{"Multiple GPUs?"}
        
        CheckMultiGPU -->|"Yes"| CommManager["Create PatchParallelismCommManager"]
        CommManager --> SetCommManager["Set comm_manager to UNet"]
        SetCommManager --> PreRunForBuffer["Pre-run for buffer creation"]
        PreRunForBuffer --> CreateBuffer["Create communication buffer"]
        
        CheckMultiGPU -->|"No"| PreRun["Perform pre-run"]
        CreateBuffer --> PreRun
        
        PreRun --> CheckCUDAGraph{"Use CUDA Graph?"}
        CheckCUDAGraph -->|"Yes"| ClearComm["Clear comm_manager if exists"]
        ClearComm --> SetupCounters["Setup counters based on parallelism"]
        SetupCounters --> CreateGraphs["Create CUDA graphs"]
        CreateGraphs --> SetupCUDAGraph["Setup UNet with CUDA graphs"]
        
        CheckCUDAGraph -->|"No"| End["End prepare()"]
        SetupCUDAGraph --> End
    end
```

Sources: [distrifuser/pipelines.py:61-168](), [distrifuser/pipelines.py:219-299]()

## Inference Process

When calling the pipeline, the following steps occur:

1. The pipeline validates input arguments
2. It resets the UNet counter to 0 to start a fresh generation
3. It calls the wrapped Hugging Face pipeline with the height and width from the config
4. The diffusion process runs across multiple GPUs using the distributed UNet
5. The generated image is returned to the user

Sources: [distrifuser/pipelines.py:47-58](), [distrifuser/pipelines.py:205-216]()

## Parallelism Strategy Integration

The Pipeline System integrates with three distinct parallelism strategies:

| Strategy | UNet Implementation | Description |
|----------|---------------------|-------------|
| Patch Parallelism | `DistriUNetPP` | Divides the image into patches across GPUs with sophisticated boundary communication |
| Tensor Parallelism | `DistriUNetTP` | Splits UNet model tensors across GPUs |
| Naive Patch | `NaivePatchUNet` | Basic patch-based division without advanced boundary handling |

The strategy is selected during pipeline initialization based on the `parallelism` parameter in `DistriConfig`.

Sources: [distrifuser/pipelines.py:30-37](), [distrifuser/pipelines.py:188-195]()

## Communication System Integration

For multiple-GPU setups, the Pipeline System initializes a `PatchParallelismCommManager` to handle communication between devices:

1. The communication manager is created during the `prepare` method
2. It's assigned to the UNet for use during inference
3. An initial run is performed to create communication buffers
4. These buffers are cleared and reset before CUDA graph capture

See [Communication System](#2.3) for more details on how inter-GPU communication works.

Sources: [distrifuser/pipelines.py:132-142](), [distrifuser/pipelines.py:264-274]()

## Performance Optimization with CUDA Graphs

When `use_cuda_graph` is enabled in `DistriConfig`, the pipeline uses CUDA graphs to reduce kernel launch overhead:

1. Different counters are set up based on the parallelism strategy
2. CUDA graphs are captured for each counter
3. Static outputs are saved for reuse
4. The UNet is configured to use these graphs during inference

This optimization significantly improves inference speed.

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:279-297]()

## Usage Example

```python
import torch
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Create a DistriConfig
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# Initialize the pipeline
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Disable progress bar on non-primary GPU
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)

# Generate an image
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# Save the image (only on rank 0)
if distri_config.rank == 0:
    image.save("astronaut.png")
```

Sources: [README.md:77-107]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distrifuser/pipelines.py](distrifuser/pipelines.py)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This document describes the configuration system in DistriFuser, which enables users to control distributed inference settings. The configuration system revolves around the `DistriConfig` class, which serves as a centralized configuration hub for parameter settings that affect model distribution, parallelism strategy, communication protocols, and performance optimizations.

For information about how the configuration system interacts with pipeline implementations, see [Pipeline System](#2.1). For details on the communication mechanisms configured by this system, see [Communication System](#2.3).

## Overview

The `DistriConfig` class plays a crucial role in DistriFuser by providing a structured way to:

1. Define image generation parameters (height, width)
2. Specify the parallelism strategy to distribute computation
3. Configure inter-GPU communication behavior
4. Enable performance optimizations such as CUDA graphs
5. Control batch processing for classifier-free guidance

## Configuration Structure

```mermaid
classDiagram
    class DistriConfig {
        +height: int
        +width: int
        +device: torch.device
        +do_classifier_free_guidance: bool
        +split_batch: bool
        +warmup_steps: int
        +mode/sync_mode: str
        +use_cuda_graph: bool
        +parallelism: str
        +split_scheme: str
        +n_device_per_batch: int
        +rank: int
        +world_size: int
        +getters/setters
    }
    
    DistriConfig -- ImageParams
    DistriConfig -- DistributionParams
    DistriConfig -- CommunicationParams
    DistriConfig -- OptimizationParams
    
    class ImageParams {
        height
        width
    }
    
    class DistributionParams {
        parallelism
        split_scheme
        device
    }
    
    class CommunicationParams {
        mode/sync_mode
        split_batch
        n_device_per_batch
        rank
        world_size
    }
    
    class OptimizationParams {
        warmup_steps
        use_cuda_graph
        do_classifier_free_guidance
    }
```

Sources: [scripts/sdxl_example.py:6-6](), [scripts/generate_coco.py:66-76](), [scripts/run_sdxl.py:84-94]()

## Configuration Parameters

### Core Parameters

| Parameter | Type | Description | Default | Options |
|-----------|------|-------------|---------|---------|
| `height` | int | Height of generated images (must be divisible by 8) | 512 | Any multiple of 8 |
| `width` | int | Width of generated images (must be divisible by 8) | 512 | Any multiple of 8 |
| `device` | torch.device | Device for computation | CUDA:0 | Any valid torch device |
| `parallelism` | str | Parallelism strategy | "patch" | "patch", "tensor", "naive_patch" |

### Communication and Synchronization Parameters

| Parameter | Type | Description | Default | Options |
|-----------|------|-------------|---------|---------|
| `sync_mode`/`mode` | str | GroupNorm synchronization mode | "corrected_async_gn" | "separate_gn", "stale_gn", "corrected_async_gn", "sync_gn", "full_sync", "no_sync" |
| `split_batch` | bool | Whether to split batch for classifier-free guidance | True | True, False |
| `n_device_per_batch` | int | Number of devices per batch | Auto-determined | Any positive integer |

### Performance Optimization Parameters

| Parameter | Type | Description | Default | Options |
|-----------|------|-------------|---------|---------|
| `warmup_steps` | int | Number of warmup steps for patch parallelism | 4 | Any non-negative integer |
| `use_cuda_graph` | bool | Whether to use CUDA graph optimization | True | True, False |
| `do_classifier_free_guidance` | bool | Whether to use classifier-free guidance | True | True, False |

### Naive Patch Configuration

| Parameter | Type | Description | Default | Options |
|-----------|------|-------------|---------|---------|
| `split_scheme` | str | Split scheme for naive patch parallelism | "alternate" | "row", "col", "alternate" |

Sources: [scripts/generate_coco.py:17-47](), [scripts/run_sdxl.py:24-60]()

## Role in System Architecture

The `DistriConfig` class serves as a central configuration hub that influences multiple components of the DistriFuser system:

```mermaid
graph TD
    subgraph "Configuration System"
        DC["DistriConfig"]
    end
    
    subgraph "Pipeline System"
        SDXL["DistriSDXLPipeline"]
        SDP["DistriSDPipeline"]
    end
    
    subgraph "UNet Model Selection"
        PP["DistriUNetPP\n(Patch Parallelism)"]
        TP["DistriUNetTP\n(Tensor Parallelism)"]
        NP["NaivePatchUNet\n(Naive Patch)"]
    end
    
    subgraph "Communication System"
        CM["PatchParallelismCommManager"]
        GN["GroupNorm Synchronization"]
    end
    
    subgraph "Optimization Systems"
        CG["CUDA Graph"]
        WU["Warmup Steps"]
    end
    
    DC --> |"configures"| SDXL
    DC --> |"configures"| SDP
    
    DC --> |"parallelism=patch"| PP
    DC --> |"parallelism=tensor"| TP
    DC --> |"parallelism=naive_patch"| NP
    
    DC --> |"n_device_per_batch>1"| CM
    DC --> |"sync_mode"| GN
    
    DC --> |"use_cuda_graph=true"| CG
    DC --> |"warmup_steps"| WU
```

Sources: [distrifuser/pipelines.py:10-37](), [distrifuser/pipelines.py:179-195]()

## Configuration Flow

The configuration system follows a specific flow from creation to application in the pipeline:

```mermaid
sequenceDiagram
    participant User
    participant DC as "DistriConfig"
    participant Pipeline as "DistriSDXLPipeline"
    participant UNet as "UNet Implementation"
    participant CM as "Communication Manager"
    
    User->>DC: Create with parameters
    User->>Pipeline: from_pretrained(distri_config)
    Pipeline->>DC: Access device
    Pipeline->>DC: Check parallelism
    
    alt parallelism == "patch"
        Pipeline->>UNet: Create DistriUNetPP
    else parallelism == "tensor"
        Pipeline->>UNet: Create DistriUNetTP
    else parallelism == "naive_patch"
        Pipeline->>UNet: Create NaivePatchUNet
    end
    
    Pipeline->>UNet: Pass distri_config
    
    Pipeline->>Pipeline: prepare()
    
    alt n_device_per_batch > 1
        Pipeline->>CM: Create PatchParallelismCommManager
        Pipeline->>CM: Pass distri_config
    end
    
    alt use_cuda_graph == true
        Pipeline->>Pipeline: Setup CUDA graphs
    end
    
    User->>Pipeline: __call__(...)
    Pipeline->>DC: Access height, width
    Pipeline->>Pipeline: Apply settings to generation
```

Sources: [distrifuser/pipelines.py:19-42](), [distrifuser/pipelines.py:60-167]()

## Example Usage

### Basic Configuration

```python
from distrifuser.utils import DistriConfig
from distrifuser.pipelines import DistriSDXLPipeline
import torch

# Basic configuration with default parallelism (patch)
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# Initialize the pipeline with the configuration
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Generate an image (configuration parameters are applied internally)
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]
```

Sources: [scripts/sdxl_example.py:1-20]()

### Advanced Configuration

```python
# Advanced configuration for benchmarking
distri_config = DistriConfig(
    # Image parameters
    height=1024, 
    width=1024,
    
    # Guidance parameters
    do_classifier_free_guidance=True,  # Enable classifier-free guidance
    split_batch=True,                  # Split batch across GPUs for guidance
    
    # Performance parameters
    warmup_steps=4,                    # Patch parallelism warmup steps
    use_cuda_graph=True,               # Enable CUDA graph optimization
    
    # Distribution parameters
    parallelism="patch",               # Use patch parallelism strategy
    mode="corrected_async_gn",         # GroupNorm synchronization mode
    split_scheme="alternate"           # For naive_patch parallelism
)
```

Sources: [scripts/run_sdxl.py:84-94](), [scripts/generate_coco.py:66-76]()

## Parallelism Strategy Selection

One of the key roles of `DistriConfig` is to determine which parallelism strategy to use for distributing computation across multiple GPUs:

```mermaid
graph LR
    DC["DistriConfig"]
    
    subgraph "Parallelism Selection"
        PP["parallelism = 'patch'"]
        TP["parallelism = 'tensor'"]
        NP["parallelism = 'naive_patch'"]
    end
    
    subgraph "UNet Implementation"
        DUPP["DistriUNetPP"]
        DUTP["DistriUNetTP"]
        NPU["NaivePatchUNet"]
    end
    
    DC --> PP
    DC --> TP
    DC --> NP
    
    PP --> DUPP
    TP --> DUTP
    NP --> NPU
    
    classDef config fill:#fff,stroke:#000;
    classDef param fill:#fff,stroke:#000;
    classDef model fill:#fff,stroke:#000;
    
    class DC config;
    class PP,TP,NP param;
    class DUPP,DUTP,NPU model;
```

Sources: [distrifuser/pipelines.py:30-37](), [distrifuser/pipelines.py:188-195]()

## Communication Configuration

The `sync_mode` parameter in `DistriConfig` controls how GroupNorm layers synchronize across devices, offering a trade-off between accuracy and performance:

| Mode | Description | Use Case |
|------|-------------|----------|
| `separate_gn` | No synchronization of GroupNorm statistics | Maximum performance, reduced accuracy |
| `stale_gn` | Uses previously computed statistics | Good balance of performance/accuracy |
| `corrected_async_gn` | Asynchronous correction of statistics | Default: good accuracy with high performance |
| `sync_gn` | Synchronizes GroupNorm statistics | Better accuracy, reduced performance |
| `full_sync` | Full synchronization at every step | Highest accuracy, lowest performance |
| `no_sync` | No synchronization at all | For debugging purposes |

When `n_device_per_batch > 1` (determined automatically based on world size and split_batch), a communication manager is created to handle data exchange between devices.

Sources: [scripts/generate_coco.py:26-33](), [distrifuser/pipelines.py:132-142]()

## Performance Optimization

The `DistriConfig` class includes several parameters that affect performance:

1. `warmup_steps`: Controls how many initial diffusion steps use synchronous communication in patch parallelism
2. `use_cuda_graph`: Enables CUDA graph optimization to reduce kernel launch overhead
3. `split_batch`: When using classifier-free guidance, determines if the positive and negative prompts are distributed across devices

```mermaid
graph TB
    subgraph "Performance Configuration"
        WU["warmup_steps"]
        CG["use_cuda_graph"]
        SB["split_batch"]
    end
    
    subgraph "Performance Effects"
        WU --> |"Higher = Better global context,\nSlower initial steps"| PerfBalance
        CG --> |"True = Reduced overhead,\nLimited dynamic behavior"| PerfBalance
        SB --> |"True = Better GPU utilization,\nMore communication"| PerfBalance
    end
    
    PerfBalance --> |"Affects"| Latency
    PerfBalance --> |"Affects"| ImageQuality
    
    classDef param fill:#fff,stroke:#000;
    classDef effect fill:#fff,stroke:#000;
    
    class WU,CG,SB param;
    class PerfBalance,Latency,ImageQuality effect;
```

Sources: [distrifuser/pipelines.py:147-167](), [scripts/run_sdxl.py:35-38]()

## Conclusion

The configuration system in DistriFuser, centered around the `DistriConfig` class, provides a flexible and comprehensive way to control distributed diffusion model inference. By adjusting configuration parameters, users can optimize for different scenarios:

- High-quality image generation with multiple GPUs
- Maximum performance for batch processing
- Different parallelism strategies for different hardware setups
- Fine-tuning of communication patterns for optimal accuracy/performance trade-offs

Understanding the configuration system is essential for effectively using DistriFuser to accelerate diffusion model inference while maintaining output quality.

---

# Page: Communication System

# Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



## Purpose and Scope

The Communication System in DistriFusion enables efficient data exchange between multiple GPUs during distributed inference of diffusion models. This system implements a novel two-phase communication strategy that balances image quality with computational performance, allowing DistriFusion to achieve near-linear speedups when scaling to multiple GPUs without introducing boundary artifacts.

This document focuses on the architecture and mechanisms of inter-GPU communication. For information about the specific parallelism strategies that utilize this communication system, see [Parallelism Strategies](#3).

## Architecture Overview

The Communication System consists of several key components that work together to facilitate efficient data exchange between GPUs:

```mermaid
graph TD
    Config["DistriConfig"] --> CommSystem["Communication System"]
    
    CommSystem --> CommManager["PatchParallelismCommManager"]
    CommSystem --> TwoPhase["Two-Phase Strategy"]
    CommSystem --> GNSync["GroupNorm Synchronization"]
    
    TwoPhase --> Sync["Synchronous Phase (First Step)"]
    TwoPhase --> Async["Asynchronous Phase (Subsequent Steps)"]
    
    CommManager --> Buffer["Communication Buffer"]
    GNSync --> SyncModes["Multiple Sync Modes"]
```

The Communication System is a core component of two of the three parallelism strategies in DistriFusion:
1. Patch Parallelism (`DistriUNetPP`)
2. Naive Patch (`NaivePatchUNet`)

The Tensor Parallelism strategy (`DistriUNetTP`) uses a different communication pattern that is more focused on model parameter distribution than spatial patch exchange.

Sources: [README.md:22-23]()

## Two-Phase Communication Strategy

DistriFusion's key innovation is its two-phase communication strategy, which balances global context with computational efficiency:

```mermaid
sequenceDiagram
    participant GPU1
    participant GPU2
    participant CommSystem as "Communication System"
    
    Note over GPU1, GPU2: Phase 1: Synchronous Communication (First Step)
    GPU1->>CommSystem: Send boundary data
    GPU2->>CommSystem: Send boundary data
    CommSystem->>GPU1: Receive from GPU2 (synchronous)
    CommSystem->>GPU2: Receive from GPU1 (synchronous)
    
    Note over GPU1, GPU2: Phase 2: Asynchronous Communication (Subsequent Steps)
    par Asynchronous Execution
        GPU1->>CommSystem: Send data
        GPU2->>CommSystem: Send data
        GPU1->>GPU1: Continue computation
        GPU2->>GPU2: Continue computation
    end
    CommSystem->>GPU1: Receive from GPU2 (background)
    CommSystem->>GPU2: Receive from GPU1 (background)
```

### Synchronous Phase

In the first step of inference, DistriFusion uses synchronous communication to establish a global context across all GPUs. This critical first step prevents boundary artifacts by ensuring each GPU has access to information from neighboring patches. During this phase:

1. Each GPU processes its assigned patch
2. Boundary information is sent to neighboring GPUs
3. Computation waits for all communication to complete
4. All GPUs have a consistent global view before proceeding

### Asynchronous Phase

After the global context is established, the system switches to asynchronous communication for all subsequent steps. The key benefit is:

- Communication operations run in the background
- Computation proceeds without waiting for communication to complete
- Communication latency is effectively hidden behind computation
- Overall throughput is significantly improved

Sources: [README.md:22-23]()

## PatchParallelismCommManager

The `PatchParallelismCommManager` class is the core component that manages communication between GPUs:

```mermaid
graph TD
    Pipeline["DistriSDXLPipeline/DistriSDPipeline"] --> IsMultiGPU["Check if n_device_per_batch > 1"]
    IsMultiGPU -->|"Yes"| CreateManager["Create PatchParallelismCommManager"]
    CreateManager --> SetOnUNet["Set CommManager on UNet"]
    SetOnUNet --> InitialRun["Initial Model Run (record=True)"]
    InitialRun --> CreateBuffer["Create Communication Buffer"]
    
    UNetForward["UNet Forward Pass"] --> UseCommManager["Use CommManager for data exchange"]
    UseCommManager --> ExchangeData["Exchange boundary data between GPUs"]
```

The manager is initialized during pipeline preparation when multiple devices are used. It handles:

1. Buffer creation for data exchange
2. Coordinating synchronous communication in the first step
3. Managing asynchronous communication in subsequent steps
4. Ensuring proper data exchange between boundary regions

The relevant code that initializes the communication manager is:

```python
# Used to create communication buffer
comm_manager = None
if distri_config.n_device_per_batch > 1:
    comm_manager = PatchParallelismCommManager(distri_config)
    pipeline.unet.set_comm_manager(comm_manager)

    # Only used for creating the communication buffer
    pipeline.unet.set_counter(0)
    pipeline.unet(**static_inputs, return_dict=False, record=True)
    if comm_manager.numel > 0:
        comm_manager.create_buffer()
```

Sources: [distrifuser/pipelines.py:132-142]()

## GroupNorm Synchronization

GroupNorm layers require special handling in distributed settings because they compute statistics (mean and variance) across spatial dimensions. When an image is split across GPUs, these statistics need to be synchronized for correct results.

DistriFusion provides multiple synchronization modes controlled by the `sync_mode` parameter in `DistriConfig`:

| Sync Mode | Description | Trade-offs |
|-----------|-------------|------------|
| Synchronous | Full synchronization of statistics across all GPUs | Highest quality, higher latency |
| Asynchronous | Reuse statistics with periodic updates | Good balance of quality and speed |
| None | No synchronization between GPUs | Fastest, potential quality degradation |

The choice of synchronization mode provides a tunable parameter to balance image quality with generation speed.

Sources: [README.md:135-136]()

## Integration with CUDA Graph Optimization

The Communication System is designed to work seamlessly with CUDA graph optimization, which further enhances performance:

```mermaid
graph TD
    PrepPipeline["Pipeline Preparation"] --> CreateComm["Create CommManager"]
    CreateComm --> RunModel["Run Model (record=True)"]
    RunModel --> CreateBuffer["Create Communication Buffer"]
    
    PrepareCUDA["Prepare for CUDA Graph"] --> ClearBuffer["Clear Communication Buffer"]
    ClearBuffer --> SelectCounters["Select Counters Based on Parallelism"]
    
    SelectCounters -->|"naive_patch"| NaiveCount["Counters: [0, 1]"]
    SelectCounters -->|"patch"| PatchCount["Counters: [0, warmup_steps+1, warmup_steps+2]"]
    SelectCounters -->|"tensor"| TensorCount["Counters: [0]"]
    
    NaiveCount --> CreateGraph["Create CUDA Graphs"]
    PatchCount --> CreateGraph
    TensorCount --> CreateGraph
```

Before CUDA graph creation, the communication buffer is cleared, and then specific execution patterns are captured based on the parallelism strategy:

```python
if distri_config.use_cuda_graph:
    if comm_manager is not None:
        comm_manager.clear()
    if distri_config.parallelism == "naive_patch":
        counters = [0, 1]
    elif distri_config.parallelism == "patch":
        counters = [0, distri_config.warmup_steps + 1, distri_config.warmup_steps + 2]
    elif distri_config.parallelism == "tensor":
        counters = [0]
    else:
        raise ValueError(f"Unknown parallelism: {distri_config.parallelism}")
    # Create CUDA graphs for each counter value
    # ...
```

Different counter values are used to capture different execution states:
- Counter 0: Initial synchronous communication
- Higher counters: Asynchronous communication states

This ensures that communication operations are properly included in the CUDA graphs, allowing for efficient execution.

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:279-297]()

## Summary

DistriFusion's Communication System provides:

1. Efficient data exchange between GPUs with minimal overhead
2. A two-phase strategy that preserves image quality while maximizing performance
3. Flexible GroupNorm synchronization to balance quality and speed
4. Seamless integration with CUDA graph optimization

This system is a key component that enables DistriFusion to achieve near-linear speedup with multiple GPUs while maintaining high-quality outputs, addressing the common boundary artifacts issue typically seen in distributed image generation.

---

# Page: Parallelism Strategies

# Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the parallelism strategies implemented in DistriFusion. These strategies enable distributed inference of diffusion models across multiple GPUs, significantly reducing latency for high-resolution image generation while maintaining quality. For information about how these strategies are integrated into pipelines, see [Pipeline System](#2.1).

## Overview of Parallelism Strategies

DistriFusion implements three distinct approaches to distribute diffusion model inference:

```mermaid
flowchart TD
    A["Parallelism Strategies"]
    A --> B["Patch Parallelism\n(DistriUNetPP)"]
    A --> C["Tensor Parallelism\n(DistriUNetTP)"]
    A --> D["Naive Patch Approach\n(NaivePatchUNet)"]
    
    B --> E["Synchronous first step +\nAsynchronous subsequent steps"]
    C --> F["Model weights split\nacross devices"]
    D --> G["Independent patch processing\n(no interaction)"]
    
    style A stroke-width:2px
```

Sources: [distrifuser/pipelines.py:30-37]()

## Strategy Selection

When initializing a DistriFusion pipeline, the appropriate UNet implementation is selected based on the `parallelism` parameter in the `DistriConfig`:

```mermaid
flowchart TB
    A["DistriConfig.parallelism"] -->|"patch"| B["DistriUNetPP"]
    A -->|"tensor"| C["DistriUNetTP"]
    A -->|"naive_patch"| D["NaivePatchUNet"]
    
    B --> E["UNet2DConditionModel"]
    C --> E
    D --> E
    
    style A stroke-width:2px
```

Sources: [distrifuser/pipelines.py:30-37](), [distrifuser/pipelines.py:188-195]()

## 1. Patch Parallelism (DistriUNetPP)

Patch Parallelism is DistriFusion's primary innovation - a two-phase communication strategy that balances quality and performance.

### How It Works

```mermaid
sequenceDiagram
    participant GPU1 as "GPU 1"
    participant GPU2 as "GPU 2"
    
    Note over GPU1, GPU2: First Step (Synchronous Communication)
    
    GPU1->>GPU1: Process Patch 1
    GPU2->>GPU2: Process Patch 2
    
    GPU1->>GPU2: Send boundary data
    GPU2->>GPU1: Send boundary data
    
    Note over GPU1, GPU2: Establish global context
    
    Note over GPU1, GPU2: Subsequent Steps (Asynchronous Communication)
    
    par Computation and Communication
        GPU1->>GPU2: Async send boundary
        GPU1->>GPU1: Continue processing
        GPU2->>GPU1: Async send boundary
        GPU2->>GPU2: Continue processing
    end
    
    Note over GPU1, GPU2: Communication overhead hidden
```

Sources: [README.md:21-23]()

Patch Parallelism splits the image spatially into patches and distributes them across devices. The key innovation is its two-phase communication strategy:

1. **First step**: Uses synchronous communication to establish global context across patches
2. **Subsequent steps**: Uses asynchronous communication to hide communication overhead

This approach effectively prevents the boundary artifacts that appear in the naive patch approach while maintaining high performance.

The implementation uses the `PatchParallelismCommManager` to coordinate boundary information exchange between devices.

Sources: [distrifuser/pipelines.py:132-141]()

## 2. Tensor Parallelism (DistriUNetTP)

Tensor Parallelism takes a fundamentally different approach by splitting the model itself rather than the input data.

### How It Works

```mermaid
flowchart LR
    subgraph "GPU 1"
        A1["Model\nPart 1"]
    end
    
    subgraph "GPU 2"
        A2["Model\nPart 2"]
    end
    
    B["Full Input"] --> A1
    B --> A2
    
    A1 --> C1["Partial\nOutput 1"]
    A2 --> C2["Partial\nOutput 2"]
    
    C1 --> D["All-reduce\nOperation"]
    C2 --> D
    
    D --> E["Final Output"]
```

Tensor Parallelism divides the UNet model weights and computation across GPUs rather than splitting the image. Each GPU processes the entire image but only computes a portion of the model's parameters. The partial results are then combined through collective operations like all-reduce.

This approach:
- Avoids boundary artifacts entirely
- May require more communication for large models
- Typically works best with models that have large parameter counts

Tensor Parallelism has a simpler CUDA graph structure compared to other strategies, using only a single counter value of 0.

Sources: [distrifuser/pipelines.py:155]()

## 3. Naive Patch Approach (NaivePatchUNet)

The naive patch approach is implemented in DistriFusion primarily as a baseline for comparison.

### How It Works

```mermaid
flowchart TD
    A["Original Image"] --> B["Split into Patches"]
    
    B --> C1["Patch 1\n(GPU 1)"]
    B --> C2["Patch 2\n(GPU 2)"]
    
    C1 --> D1["Process\nIndependently"]
    C2 --> D2["Process\nIndependently"]
    
    D1 --> E["Merge Patches"]
    D2 --> E
    
    E --> F["Final Image\n(with visible seams)"]
```

The naive approach:
1. Splits the input image into separate patches
2. Distributes patches to different GPUs
3. Processes each patch independently with no communication between GPUs
4. Merges the processed patches to form the final image

### Limitations

This approach results in visible seams at patch boundaries due to the lack of context sharing between patches. The diffusion model can't properly handle the transition between patches, as each patch is processed in isolation.

The approach primarily serves as a baseline to demonstrate the effectiveness of DistriFusion's more sophisticated strategies.

Sources: [README.md:21-22](), [distrifuser/pipelines.py:151]()

## Comparison of Strategies

| Strategy | Pros | Cons | Best For |
|----------|------|------|----------|
| **Patch Parallelism** | - Prevents boundary artifacts<br>- Efficient communication<br>- Near-linear scaling | - Requires two-phase communication<br>- More complex implementation | - High-resolution images<br>- Multiple GPUs |
| **Tensor Parallelism** | - No boundary artifacts<br>- Simpler implementation | - Higher communication overhead<br>- Less efficient for some models | - Large models<br>- Lower resolution images |
| **Naive Patch** | - Simplest implementation<br>- Minimal communication | - Visible seams at boundaries<br>- Poor image quality | - Baseline comparison only |

Sources: [README.md:13-14](), [README.md:21-23](), [README.md:26-30]()

## Implementation Details

### CUDA Graph Integration

Different parallelism strategies use different CUDA graph patterns:

```mermaid
flowchart LR
    A["DistriConfig.parallelism"] -->|"naive_patch"| B["counters = [0, 1]"]
    A -->|"patch"| C["counters = [0, warmup_steps+1, warmup_steps+2]"]
    A -->|"tensor"| D["counters = [0]"]
```

- **Patch Parallelism**: Uses multiple counter values to handle different communication phases
- **Tensor Parallelism**: Uses a single counter (simpler execution pattern)
- **Naive Patch**: Uses two counters for basic operation

Sources: [distrifuser/pipelines.py:150-156](), [distrifuser/pipelines.py:282-288]()

### Communication Systems

Both Patch Parallelism and Naive Patch approaches utilize `PatchParallelismCommManager` to handle inter-GPU communication:

```mermaid
flowchart TD
    A["PatchParallelismCommManager"] --> B["create_buffer()"]
    A --> C["clear()"]
    
    B --> D["Communication buffer\nfor boundary data"]
    
    E["DistriUNetPP/NaivePatchUNet"] -->|"set_comm_manager()"| A
```

The communication manager is initialized and configured during pipeline preparation, with buffer creation happening before the main execution.

Sources: [distrifuser/pipelines.py:132-141](), [distrifuser/pipelines.py:264-273]()

## Usage Guidelines

When choosing a parallelism strategy:

1. **Patch Parallelism** (default): Best for most use cases, especially high-resolution images
2. **Tensor Parallelism**: Consider for situations where model size is the bottleneck rather than image size
3. **Naive Patch**: Not recommended for production use; primarily for comparison

To specify a parallelism strategy, set the `parallelism` parameter in `DistriConfig`:

```python
from distrifuser.utils import DistriConfig

# For patch parallelism (default)
distri_config = DistriConfig(height=1024, width=1024, parallelism="patch")

# For tensor parallelism
distri_config = DistriConfig(height=1024, width=1024, parallelism="tensor")

# For naive patch approach (not recommended for production)
distri_config = DistriConfig(height=1024, width=1024, parallelism="naive_patch")
```

Sources: [README.md:86-87](), [README.md:152-162]()

## Performance Considerations

When scaling to multiple GPUs:
- At 3840×3840 resolution, DistriFusion's Patch Parallelism achieves 1.8×, 3.4× and 6.1× speedups with 2, 4, and 8 A100s, respectively
- Higher resolutions benefit more from parallelism strategies
- Patch parallelism maintains visual fidelity while significantly reducing latency

Sources: [README.md:26-30](), [README.md:34-37]()

For more detailed information on performance optimization techniques, see [Performance Optimization](#5).

---

# Page: Patch Parallelism

# Patch Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/models/distri_sdxl_unet_pp.py](distrifuser/models/distri_sdxl_unet_pp.py)

</details>



Patch Parallelism is the primary parallelism strategy in DistriFusion for distributing diffusion model inference across multiple GPUs. This approach divides an input image spatially into patches, processes each patch on a separate GPU, and maintains continuous communication between patches to ensure high-quality results without boundary artifacts.

For other parallelism strategies, see [Tensor Parallelism](#3.2) and [Naive Patch Approach](#3.3).

## Core Concept

Patch Parallelism addresses a key challenge in distributed image generation: how to divide work across GPUs without creating visible seams or artifacts where patches meet. The approach combines spatial partitioning with sophisticated communication mechanisms that allow each GPU to access necessary context from neighboring patches.

```mermaid
graph TD
    Input["Input Image"] --> Split["Split into Patches"]
    Split --> GPU1["GPU 1: Patch 1"]
    Split --> GPU2["GPU 2: Patch 2"]
    Split --> GPUn["GPU n: Patch n"]
    
    GPU1 --> DUPP1["DistriUNetPP Instance"]
    GPU2 --> DUPP2["DistriUNetPP Instance"]
    GPUn --> DUPPn["DistriUNetPP Instance"]
    
    DUPP1 <--> Comm["Communication Manager"]
    DUPP2 <--> Comm
    DUPPn <--> Comm
    
    DUPP1 --> Merge["Merge Patches"]
    DUPP2 --> Merge
    DUPPn --> Merge
    
    Merge --> Output["Output Image"]
```

Sources: [README.md:21-23]()

## Implementation Architecture

Patch Parallelism is implemented through the `DistriUNetPP` class, which wraps a standard UNet model and replaces specific modules with distributed-aware versions:

```mermaid
classDiagram
    class UNet2DConditionModel {
        +forward()
    }
    
    class DistriUNetPP {
        +model: UNet2DConditionModel
        +distri_config: DistriConfig
        +forward()
        +__init__(model, distri_config)
    }
    
    class Conv2d {
        +forward()
    }
    
    class DistriConv2dPP {
        +module: Conv2d
        +distri_config: DistriConfig
        +forward()
        +is_first_layer: bool
    }
    
    class Attention {
        +forward()
    }
    
    class DistriSelfAttentionPP {
        +module: Attention
        +distri_config: DistriConfig
        +forward()
    }
    
    class DistriCrossAttentionPP {
        +module: Attention
        +distri_config: DistriConfig
        +forward()
    }
    
    class GroupNorm {
        +forward()
    }
    
    class DistriGroupNorm {
        +module: GroupNorm
        +distri_config: DistriConfig
        +forward()
    }
    
    UNet2DConditionModel <-- DistriUNetPP : wraps
    Conv2d <-- DistriConv2dPP : wraps
    Attention <-- DistriSelfAttentionPP : wraps self-attention
    Attention <-- DistriCrossAttentionPP : wraps cross-attention
    GroupNorm <-- DistriGroupNorm : wraps
```

Sources: [distrifuser/models/distri_sdxl_unet_pp.py:15-42]()

During initialization, `DistriUNetPP` traverses the model structure and replaces standard PyTorch modules with their distributed-aware counterparts:

1. `nn.Conv2d` → `DistriConv2dPP`: Handles convolution operations across patch boundaries
2. `Attention` (self-attention) → `DistriSelfAttentionPP`: Handles self-attention across patches
3. `Attention` (cross-attention) → `DistriCrossAttentionPP`: Handles cross-attention across patches
4. `nn.GroupNorm` → `DistriGroupNorm`: Synchronizes normalization statistics across patches

## Two-Phase Communication Strategy

The key innovation in Patch Parallelism is its two-phase communication strategy:

```mermaid
sequenceDiagram
    participant GPU1 as "GPU 1 (Patch 1)"
    participant GPU2 as "GPU 2 (Patch 2)"
    
    Note over GPU1, GPU2: Phase 1: First Diffusion Step - Synchronous Communication
    
    GPU1->>GPU2: Send boundary data
    GPU2->>GPU1: Send boundary data
    GPU1->>GPU1: Process with complete context
    GPU2->>GPU2: Process with complete context
    
    Note over GPU1, GPU2: Phase 2: Subsequent Steps - Asynchronous Communication
    
    par Asynchronous Operations
        GPU1->>GPU2: Send boundary data
        GPU2->>GPU1: Send boundary data
    and
        GPU1->>GPU1: Continue processing
        GPU2->>GPU2: Continue processing
    end
```

Sources: [README.md:22-23]()

### Synchronous Phase (First Step)

In the first diffusion step, Patch Parallelism uses synchronous communication to ensure that each patch has complete context information from its neighbors. This establishes a global understanding across the entire image, which is crucial for maintaining coherence.

### Asynchronous Phase (Subsequent Steps)

In all subsequent steps, communication becomes asynchronous, allowing computation to continue while boundary information is exchanged. This effectively hides communication latency behind computation, improving performance without sacrificing quality.

## Spatial Patch Division

Patch Parallelism divides the input image spatially along the width dimension, assigning contiguous regions to different GPUs:

```mermaid
graph TD
    FullImage["Full Image (1024×1024)"] --> Division["Spatial Division"]
    
    Division --> P1["Patch 1 (512×1024)"]
    Division --> P2["Patch 2 (512×1024)"]
    
    P1 --> GPU1["GPU 1"]
    P2 --> GPU2["GPU 2"]
    
    P1 <--> Boundary["Boundary Region Communication"]
    P2 <--> Boundary
    
    GPU1 --> Result1["Patch 1 Result"]
    GPU2 --> Result2["Patch 2 Result"]
    
    Result1 --> Merged["Merged Result (1024×1024)"]
    Result2 --> Merged
```

The communication between patches focuses on boundary regions where information from neighboring patches is required for accurate processing. This ensures consistent results across the entire image.

Sources: [README.md:21-23]()

## Forward Pass Implementation

The `forward` method in `DistriUNetPP` handles the actual inference process, including:

1. Input management for classifier-free guidance
2. CUDA graph optimization (when enabled)
3. Processing through the wrapped UNet model
4. Gathering and merging results from all GPUs

The implementation includes special handling for batch splitting when using classifier-free guidance, allowing different GPUs to handle the conditional and unconditional branches in parallel.

Sources: [distrifuser/models/distri_sdxl_unet_pp.py:44-210]()

## Performance Characteristics

Patch Parallelism exhibits several notable performance characteristics:

| Resolution | 2 GPUs | 4 GPUs | 8 GPUs |
|------------|--------|--------|--------|
| 1024×1024  | ~1.8× speedup | ~3.0× speedup | ~5.0× speedup |
| 2048×2048  | ~1.9× speedup | ~3.4× speedup | ~5.8× speedup |
| 3840×3840  | ~1.9× speedup | ~3.6× speedup | ~6.1× speedup |

Key advantages over other parallelism approaches:

1. Better scaling with increased resolution compared to Tensor Parallelism
2. Maintains image quality at patch boundaries, unlike Naive Patch approach
3. Near-linear speedup when processing high-resolution images
4. Effective balancing of computation and communication overhead

Sources: [README.md:26-30]()

## Configuration Options

When using Patch Parallelism, several configuration options affect its behavior:

1. `sync_mode`: Controls how GroupNorm synchronization is handled (default is corrected asynchronous GroupNorm)
2. `warmup_steps`: Additional warmup steps to ensure stability (default is 4)
3. `split_scheme`: How the image is divided into patches (default is spatial division along width)
4. `split_batch`: Whether to split batch processing across GPUs for classifier-free guidance

These options can be specified through the `DistriConfig` object when initializing the pipeline.

Sources: [README.md:130-136]()

## Usage Example

Here's how to use Patch Parallelism (the default parallelism strategy) with SDXL:

```python
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Initialize with Patch Parallelism (default)
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Generate image
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]
```

Sources: [README.md:77-101]()

---

# Page: Tensor Parallelism

# Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/models/distri_sdxl_unet_tp.py](distrifuser/models/distri_sdxl_unet_tp.py)

</details>



Tensor Parallelism is one of the three parallelism strategies implemented in DistriFusion to accelerate diffusion model inference across multiple GPUs. Unlike Patch Parallelism ([3.1](#3.1)) which divides the spatial dimensions of tensors, Tensor Parallelism distributes the model along feature (channel) dimensions, enabling efficient parallel processing without introducing spatial boundaries.

This page documents the implementation and usage of Tensor Parallelism in DistriFusion, focusing on the `DistriUNetTP` class and its associated modules.

## Tensor Parallelism Overview

Tensor Parallelism splits the model parameters and computation across multiple GPUs along the channel dimensions. This approach is particularly suited for models with large hidden dimensions, such as the attention and feed-forward layers in diffusion models.

```mermaid
graph TD
    subgraph "Tensor Parallelism Concept"
        I["Input Tensor"] --> |"Split along channel dimension"| S["Split Tensors"]
        S --> |"Process on GPU 1"| G1["GPU 1 Computation"]
        S --> |"Process on GPU 2"| G2["GPU 2 Computation"]
        S --> |"Process on GPU N"| GN["GPU N Computation"]
        G1 --> A["All-Gather/Reduce"]
        G2 --> A
        GN --> A
        A --> O["Output Tensor"]
    end
```

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:17-40]()

## Implementation Architecture

The `DistriUNetTP` class implements tensor parallelism by wrapping specific modules in the UNet model with tensor-parallel counterparts. This allows for seamless distribution of computation across multiple GPUs without modifying the original model architecture.

```mermaid
classDiagram
    class UNet2DConditionModel {
        +forward()
    }
    
    class DistriUNetTP {
        -UNet2DConditionModel model
        -DistriConfig distri_config
        +forward()
    }
    
    class Attention {
        +forward()
    }
    
    class DistriAttentionTP {
        -Attention attention
        -DistriConfig distri_config
        +forward()
    }
    
    class FeedForward {
        +forward()
    }
    
    class DistriFeedForwardTP {
        -FeedForward feed_forward
        -DistriConfig distri_config
        +forward()
    }
    
    class ResnetBlock2D {
        +forward()
    }
    
    class DistriResnetBlock2DTP {
        -ResnetBlock2D resnet_block
        -DistriConfig distri_config
        +forward()
    }
    
    class Conv2D {
        +forward()
    }
    
    class DistriConv2dTP {
        -Conv2D conv
        -DistriConfig distri_config
        +forward()
    }
    
    DistriUNetTP o-- UNet2DConditionModel
    DistriAttentionTP o-- Attention
    DistriFeedForwardTP o-- FeedForward
    DistriResnetBlock2DTP o-- ResnetBlock2D
    DistriConv2dTP o-- Conv2D
    
    DistriUNetTP ..> DistriAttentionTP : wraps
    DistriUNetTP ..> DistriFeedForwardTP : wraps
    DistriUNetTP ..> DistriResnetBlock2DTP : wraps
    DistriUNetTP ..> DistriConv2dTP : wraps
```

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:17-40]()

## Module Wrapping

The `DistriUNetTP` class recursively traverses the UNet model to identify specific module types and replace them with their tensor-parallel counterparts:

1. `Attention` modules are wrapped with `DistriAttentionTP`
2. `FeedForward` modules are wrapped with `DistriFeedForwardTP`
3. `ResnetBlock2D` modules are wrapped with `DistriResnetBlock2DTP`
4. Specific `nn.Conv2d` modules (output convolution, downsamplers, and upsamplers) are wrapped with `DistriConv2dTP`

This module wrapping happens during initialization when the `world_size > 1` and `n_device_per_batch > 1`.

```mermaid
flowchart TD
    subgraph "Module Wrapping Process"
        Init["Initialize DistriUNetTP"] --> Check{"Check if world_size > 1 \nand n_device_per_batch > 1"}
        Check -->|"Yes"| Traverse["Traverse model modules"]
        Check -->|"No"| Skip["Skip wrapping"]
        
        Traverse --> IsAttention{"Is Attention?"}
        IsAttention -->|"Yes"| WrapAttention["Wrap with DistriAttentionTP"]
        IsAttention -->|"No"| IsFeedForward{"Is FeedForward?"}
        
        IsFeedForward -->|"Yes"| WrapFeedForward["Wrap with DistriFeedForwardTP"]
        IsFeedForward -->|"No"| IsResnet{"Is ResnetBlock2D?"}
        
        IsResnet -->|"Yes"| WrapResnet["Wrap with DistriResnetBlock2DTP"]
        IsResnet -->|"No"| IsConv{"Is Conv2d and specific layer?"}
        
        IsConv -->|"Yes"| WrapConv["Wrap with DistriConv2dTP"]
        IsConv -->|"No"| Continue["Continue traversal"]
        
        WrapAttention --> Continue
        WrapFeedForward --> Continue
        WrapResnet --> Continue
        WrapConv --> Continue
        
        Continue --> NextModule{"More modules?"}
        NextModule -->|"Yes"| Traverse
        NextModule -->|"No"| End["Complete initialization"]
        
        Skip --> End
    end
```

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:17-40]()

## Forward Pass Implementation

The forward pass in `DistriUNetTP` handles several aspects:

1. Input processing based on configuration (batch splitting for classifier-free guidance)
2. CUDA graph optimization for repeated operations
3. Distributed execution and gathering of results

For classifier-free guidance with batch splitting, the model processes only a portion of the batch on each device and then gathers the results using `dist.all_gather`.

```mermaid
flowchart TD
    subgraph "DistriUNetTP Forward Pass"
        Input["Model Input"] --> UseCUDAGraph{"Use CUDA Graph?"}
        
        UseCUDAGraph -->|"Yes"| PrepareStatic["Prepare static inputs"]
        PrepareStatic --> ReplayGraph["Replay CUDA graph"]
        ReplayGraph --> GetOutput["Get static output"]
        
        UseCUDAGraph -->|"No"| CheckWorldSize{"Check world_size"}
        
        CheckWorldSize -->|"world_size = 1"| SingleGPU["Process on single GPU"]
        CheckWorldSize -->|"world_size > 1"| CheckSplitBatch{"Check split_batch"}
        
        CheckSplitBatch -->|"split_batch = True"| ProcessBatchPart["Process batch partition"]
        ProcessBatchPart --> GatherResults["Gather results across devices"]
        
        CheckSplitBatch -->|"split_batch = False"| ProcessFullBatch["Process full batch"]
        
        SingleGPU --> FormatOutput["Format output"]
        GatherResults --> FormatOutput
        ProcessFullBatch --> FormatOutput
        GetOutput --> FormatOutput
        
        FormatOutput --> Return["Return result"]
    end
```

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:42-200]()

## Tensor-Parallel Modules

Each tensor-parallel module wraps its corresponding base module and implements specialized forward pass logic to handle distributed processing:

| Original Module | Tensor-Parallel Wrapper | Key Functionality |
|-----------------|-------------------------|-------------------|
| `Attention` | `DistriAttentionTP` | Splits attention heads across GPUs |
| `FeedForward` | `DistriFeedForwardTP` | Splits feed-forward layer features across GPUs |
| `ResnetBlock2D` | `DistriResnetBlock2DTP` | Handles tensor-parallel computation in residual blocks |
| `nn.Conv2d` | `DistriConv2dTP` | Splits convolution filters across GPUs |

The specific implementation details of each wrapper involve:
1. Splitting the computation along feature dimensions
2. Processing each portion on a separate GPU
3. Synchronizing results via all-gather or all-reduce operations

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:10-14]()

## Comparison with Other Parallelism Strategies

| Strategy | Distribution Dimension | Communication Pattern | Best Use Case |
|----------|------------------------|------------------------|---------------|
| Tensor Parallelism | Channel/Feature dimension | All-gather/All-reduce | Models with large hidden dimensions |
| Patch Parallelism ([3.1](#3.1)) | Spatial dimensions | Boundary exchange | High-resolution images |
| Naive Patch ([3.3](#3.3)) | Spatial dimensions | None | Quick implementation, smaller images |

Tensor Parallelism is particularly effective when:
- The model has large hidden dimensions (e.g., many attention heads)
- Communication bandwidth between GPUs is high
- The batch size is small

Sources: [README.md:21-23]()

## Usage and Configuration

To use Tensor Parallelism in DistriFusion, specify the `parallelism` parameter in the `DistriConfig`:

```python
from distrifuser.utils import DistriConfig
from distrifuser.pipelines import DistriSDXLPipeline

# Configure Tensor Parallelism
distri_config = DistriConfig(
    height=1024,
    width=1024,
    parallelism="tensor",  # Use tensor parallelism
    warmup_steps=4
)

# Create pipeline with tensor parallelism
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)
```

Run your script with `torchrun` to enable distributed execution:

```bash
torchrun --nproc_per_node=N_GPUS scripts/your_script.py
```

Sources: [README.md:80-101]()

## Performance Considerations

When using Tensor Parallelism, consider the following factors:

1. **Communication Overhead**: Tensor Parallelism requires frequent all-gather operations, which can introduce communication overhead.
2. **GPU Interconnect**: The performance of Tensor Parallelism is highly dependent on the bandwidth of the GPU interconnect (e.g., NVLink vs PCIe).
3. **Model Size**: Tensor Parallelism typically yields better results for models with larger feature dimensions.
4. **Batch Splitting**: When `split_batch=True`, different GPUs process different parts of the batch, which may improve parallelization efficiency.

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:125-163]()

## Conclusion

Tensor Parallelism in DistriFusion offers an effective way to distribute diffusion model inference across multiple GPUs without introducing spatial artifacts. By splitting the computation along feature dimensions, it enables efficient parallel processing while maintaining the quality of generated images.

This approach complements the Patch Parallelism strategy ([3.1](#3.1)), giving users flexibility to choose the most appropriate parallelism method based on their specific hardware configuration and inference requirements.

---

# Page: Naive Patch Approach

# Naive Patch Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/models/naive_patch_sdxl.py](distrifuser/models/naive_patch_sdxl.py)

</details>



## Purpose and Scope

This document explains the Naive Patch approach, one of the three parallelism strategies implemented in DistriFusion for distributed diffusion model inference. The Naive Patch approach divides an image into separate patches that are processed independently across multiple GPUs with no inter-patch communication. This approach serves as a baseline implementation that demonstrates why more sophisticated methods like [Patch Parallelism](#3.1) are necessary for high-quality distributed inference.

## Overview

The Naive Patch approach represents the simplest form of spatial parallelism for diffusion models. It divides the input latent tensor into non-overlapping patches along spatial dimensions and processes each patch independently on separate GPUs. After processing, the results are gathered and concatenated to form the complete output.

```mermaid
flowchart TD
    subgraph "Naive Patch Approach"
        A["Input Latent Tensor"] --> B["Split into Patches"]
        B --> C1["Process Patch 1\n(GPU 0)"]
        B --> C2["Process Patch 2\n(GPU 1)"]
        B --> C3["..."]
        B --> C4["Process Patch N\n(GPU N-1)"]
        C1 --> D["All-gather Results"]
        C2 --> D
        C3 --> D
        C4 --> D
        D --> E["Concatenate Patches"]
        E --> F["Output Latent Tensor"]
    end
```

Sources: [README.md:21-23]()

### Key Characteristics

- **No Boundary Communication**: Patches are processed completely independently with no information shared across patch boundaries
- **Simple Implementation**: Straightforward splitting and gathering operations
- **Low Communication Overhead**: Only requires a single all-gather operation after processing
- **Visible Artifacts**: Produces visible seams at patch boundaries

## Implementation Details

The Naive Patch approach is implemented in the `NaivePatchUNet` class, which inherits from the `BaseModel` class. It wraps the standard UNet2DConditionModel from diffusers and handles the distribution of patches across multiple GPUs.

```mermaid
classDiagram
    class BaseModel {
        +model: UNet2DConditionModel
        +distri_config: DistriConfig
        +counter: int
        +forward()
        +synchronize()
    }
    
    class NaivePatchUNet {
        +__init__(model, distri_config)
        +forward(sample, timestep, encoder_hidden_states, ...)
        +add_embedding: property
    }
    
    BaseModel <|-- NaivePatchUNet
    NaivePatchUNet --> UNet2DConditionModel: wraps
```

Sources: [distrifuser/models/naive_patch_sdxl.py:10-14]()

### Splitting Strategy

The Naive Patch approach supports three different splitting schemes:

1. **Row-wise splitting** (`split_scheme="row"`): Divides the image horizontally
2. **Column-wise splitting** (`split_scheme="col"`): Divides the image vertically
3. **Alternating splitting** (`split_scheme="alternate"`): Alternates between row and column splitting on consecutive steps

The splitting logic is implemented in the `forward` method of the `NaivePatchUNet` class:

```mermaid
flowchart TD
    A["forward()"] --> B{"What is split_scheme?"}
    B -->|"row"| C["Split along height (dim=2)"]
    B -->|"col"| D["Split along width (dim=3)"] 
    B -->|"alternate"| E{"counter % 2 == 0?"}
    E -->|"Yes"| C
    E -->|"No"| D
    C --> F["Process sliced_sample"]
    D --> F
    F --> G["all_gather results"]
    G --> H["Concatenate along split dimension"]
```

Sources: [distrifuser/models/naive_patch_sdxl.py:115-174]()

### Processing and Gathering

After splitting the input tensor, each GPU processes its patch independently using the original UNet model. The results are then collected using PyTorch's distributed `all_gather` operation and concatenated along the appropriate dimension:

1. Each GPU processes its assigned patch
2. The results are gathered synchronously using `dist.all_gather`
3. The gathered results are concatenated to form the complete output tensor

Sources: [distrifuser/models/naive_patch_sdxl.py:175-198]()

## Limitations

### Boundary Artifacts

The primary limitation of the Naive Patch approach is the appearance of visible seams or artifacts at patch boundaries. These artifacts occur because:

1. Each GPU processes its patch in isolation without access to neighboring patch information
2. Diffusion model UNets rely heavily on context from the entire image through their attention mechanisms
3. Convolutional layers near patch boundaries receive incomplete context from only one side

```mermaid
flowchart LR
    subgraph "GPU 0"
        A["Patch 1"]
    end
    
    subgraph "GPU 1"
        B["Patch 2"]
    end
    
    C["Resulting Image with Boundary Artifacts"]
    
    A --> C
    B --> C
    
    style C fill:none,stroke:black
```

Sources: [README.md:21-23](), [README.md:36-37]()

### Comparison with Patch Parallelism

The table below highlights the key differences between the Naive Patch approach and DistriFusion's Patch Parallelism approach:

| Feature | Naive Patch | Patch Parallelism |
|---------|------------|-------------------|
| Boundary Handling | No communication across boundaries | Synchronous communication in first step, asynchronous in subsequent steps |
| Information Sharing | None | Shares activations between patches |
| Visual Quality | Shows visible seams | Maintains consistent quality across the entire image |
| Communication Overhead | Low (single all-gather) | Higher (requires communication at each step) |
| Implementation Complexity | Simple | More complex |

Sources: [README.md:21-23]()

## Implementation Architecture

The `NaivePatchUNet` class implements the naive patch approach with the following key components:

1. **Initialization**: Wraps the original UNet model and stores the distributed configuration
2. **Forward Method**: Handles splitting, processing, and gathering of patches
3. **CUDA Graph Support**: Optional optimization for repeated inference with the same tensor shapes
4. **Batch Splitting**: Support for classifier-free guidance when needed

Sources: [distrifuser/models/naive_patch_sdxl.py:15-214]()

### Key Execution Flow

```mermaid
sequenceDiagram
    participant Pipeline as DistriSDXLPipeline
    participant NaivePatch as NaivePatchUNet
    participant CUDA as CUDA Runtime
    participant DDP as Distributed Data Parallel
    
    Pipeline->>NaivePatch: forward(sample, timestep, encoder_hidden_states)
    
    alt use_cuda_graph
        NaivePatch->>CUDA: Replay CUDA graph
    else normal execution
        alt world_size == 1
            NaivePatch->>NaivePatch: Process full sample
        else split_batch == True
            NaivePatch->>NaivePatch: Process batch_idx slice
            NaivePatch->>NaivePatch: Split along configured dimension
            NaivePatch->>NaivePatch: Process sliced_sample
            NaivePatch->>DDP: all_gather results
            NaivePatch->>NaivePatch: Concatenate results
        else regular distributed
            NaivePatch->>NaivePatch: Split along configured dimension
            NaivePatch->>NaivePatch: Process sliced_sample
            NaivePatch->>DDP: all_gather results
            NaivePatch->>NaivePatch: Concatenate results
        end
    end
    
    NaivePatch->>Pipeline: Return UNet2DConditionOutput
```

Sources: [distrifuser/models/naive_patch_sdxl.py:15-214]()

## Use Cases and Configuration

Despite its limitations, the Naive Patch approach serves several important purposes:

1. **Baseline for Comparison**: Demonstrates the necessity of inter-patch communication
2. **Performance Benchmark**: Provides a lower bound for communication overhead
3. **Simple Implementation**: Easier to understand and modify than more complex approaches

To use the Naive Patch approach, set the `parallelism` parameter to `naive_patch` in your `DistriConfig`:

```python
distri_config = DistriConfig(
    height=1024, 
    width=1024, 
    parallelism="naive_patch",  # Use naive patch approach
    split_scheme="row"          # Split along rows
)
```

Sources: [README.md:136-137]()

## Conclusion

The Naive Patch approach represents the simplest form of spatial parallelism for diffusion models. While it achieves reasonable speedup by distributing computation across multiple GPUs, it produces visible artifacts at patch boundaries due to the lack of communication between patches. This limitation highlights why more sophisticated approaches like Patch Parallelism are necessary for high-quality distributed inference.

Despite its limitations, the Naive Patch approach serves as an important baseline for understanding the challenges of distributed diffusion model inference and for measuring the improvements provided by more advanced methods.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This guide provides detailed instructions on how to use DistriFusion for distributed parallel inference of high-resolution diffusion models. It covers basic usage, configuration options, generating images, benchmarking, and advanced settings. For installation instructions, see [Installation and Setup](#1.1), and for a quick introduction, see [Quick Start Guide](#1.2).

## Basic Usage Pattern

DistriFusion follows a straightforward pattern for distributed inference:

```mermaid
graph TD
    A["Create DistriConfig"] --> B["Initialize Pipeline"]
    B --> C["Run Pipeline with Prompt"]
    C --> D["Save Generated Image"]
    
    subgraph "Configuration"
        A --> A1["Set Image Dimensions"]
        A --> A2["Choose Parallelism Strategy"]
        A --> A3["Configure Synchronization Mode"]
        A --> A4["Set Performance Options"]
    end
    
    subgraph "Execution"
        C --> C1["Distribute Computation"]
        C --> C2["Exchange Boundary Information"]
        C --> C3["Combine Results"]
    end
```

The minimal code required to use DistriFusion is:

```python
import torch
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Create configuration
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# Initialize pipeline
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Generate image
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# Save the image (only on rank 0)
if distri_config.rank == 0:
    image.save("astronaut.png")
```

Sources: [scripts/sdxl_example.py:1-20]()

## Running with Multiple GPUs

To run DistriFusion with multiple GPUs, use `torchrun`:

```bash
torchrun --nproc_per_node=N_GPUS scripts/sdxl_example.py
```

Where `N_GPUS` is the number of GPUs you want to use. DistriFusion will automatically distribute the computation across all available GPUs based on your configuration.

Sources: [README.md:105-107]()

## Configuration Options

The `DistriConfig` class controls how DistriFusion distributes computation across GPUs. Here's a diagram showing the relationship between configuration parameters and system components:

```mermaid
classDiagram
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +sync_mode: str
        +split_batch: bool
        +warmup_steps: int
        +use_cuda_graph: bool
        +split_scheme: str
        +mode: str
    }
    
    DistriConfig --> "DistriSDXLPipeline"
    DistriConfig --> "DistriSDPipeline"
    
    class ParallelismStrategy {
        <<enumeration>>
        patch
        tensor
        naive_patch
    }
    
    class SyncMode {
        <<enumeration>>
        separate_gn
        stale_gn
        corrected_async_gn
        sync_gn
        full_sync
        no_sync
    }
    
    class SplitScheme {
        <<enumeration>>
        row
        col
        alternate
    }
    
    DistriConfig --> ParallelismStrategy
    DistriConfig --> SyncMode
    DistriConfig --> SplitScheme
```

### Core Configuration Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `height` | Height of generated image | Required | Integer (pixels) |
| `width` | Width of generated image | Required | Integer (pixels) |
| `parallelism` | Parallelism strategy | "patch" | "patch", "tensor", "naive_patch" |
| `sync_mode` | GroupNorm synchronization mode | "corrected_async_gn" | "separate_gn", "stale_gn", "corrected_async_gn", "sync_gn", "full_sync", "no_sync" |
| `split_batch` | Split batch for classifier-free guidance | True | True, False |
| `warmup_steps` | Number of additional warmup steps | 4 | Integer |
| `use_cuda_graph` | Use CUDA graph optimization | True | True, False |
| `split_scheme` | Split scheme for naive patch | "alternate" | "row", "col", "alternate" |

For more details on parallelism strategies, see [Parallelism Strategies](#3), and for performance optimization, see [Performance Optimization](#5).

Sources: [scripts/generate_coco.py:13-53](), [scripts/run_sdxl.py:13-71]()

## Generating Images

### Basic Image Generation

The simplest way to generate images is to use the pipeline directly with a prompt:

```python
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]
```

Sources: [scripts/sdxl_example.py:14-18]()

### Advanced Image Generation Options

For more control over the generation process, you can specify additional parameters:

```python
image = pipeline(
    prompt=prompt,
    generator=torch.Generator(device="cuda").manual_seed(seed),
    num_inference_steps=50,  # Number of denoising steps
    guidance_scale=5.0,      # Classifier-free guidance scale
).images[0]
```

Sources: [scripts/generate_coco.py:122-127]()

### Choosing a Diffusion Scheduler

DistriFusion supports different diffusion schedulers:

```python
from diffusers import DDIMScheduler, DPMSolverMultistepScheduler, EulerDiscreteScheduler

# Load a specific scheduler
if args.scheduler == "euler":
    scheduler = EulerDiscreteScheduler.from_pretrained(pretrained_model_name_or_path, subfolder="scheduler")
elif args.scheduler == "dpm-solver":
    scheduler = DPMSolverMultistepScheduler.from_pretrained(pretrained_model_name_or_path, subfolder="scheduler")
elif args.scheduler == "ddim":
    scheduler = DDIMScheduler.from_pretrained(pretrained_model_name_or_path, subfolder="scheduler")

# Initialize pipeline with the chosen scheduler
pipeline = DistriSDXLPipeline.from_pretrained(
    pretrained_model_name_or_path=pretrained_model_name_or_path,
    distri_config=distri_config,
    variant="fp16",
    use_safetensors=True,
    scheduler=scheduler,
)
```

Sources: [scripts/generate_coco.py:79-93](), [scripts/run_sdxl.py:96-111]()

## Parallelism and Execution Flow

DistriFusion offers three parallelism strategies with different trade-offs:

```mermaid
graph TD
    subgraph "Parallelism Strategies"
        PP["Patch Parallelism (Default)"] --- PPD["Divides image into patches<br>with boundary communication"]
        TP["Tensor Parallelism"] --- TPD["Splits model layers across GPUs"]
        NP["Naive Patch"] --- NPD["Simple patch division<br>without communication"]
    end
    
    subgraph "Execution Flow"
        Init["Initialize Latents"] --> Step["Denoising Steps"]
        Step --> Decode["Decode to Image"]
        
        Step --> FirstStep["First Step"]
        Step --> SubsequentSteps["Subsequent Steps"]
        
        FirstStep --> SyncComm["Synchronous Communication"]
        SubsequentSteps --> AsyncComm["Asynchronous Communication"]
    end
```

### Distributed Execution Process

This diagram illustrates how DistriFusion processes an image across multiple GPUs:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Pipeline as "DistriSDXLPipeline"
    participant UNet as "UNet2DConditionModel"
    participant GPU1 as "GPU 1"
    participant GPU2 as "GPU 2"
    
    User->>Pipeline: pipeline(prompt, guidance_scale, steps)
    Pipeline->>Pipeline: Initialize latents
    
    loop For each denoising step
        Pipeline->>UNet: Forward pass
        
        alt First Step (with warmup)
            UNet->>GPU1: Process patch 1
            UNet->>GPU2: Process patch 2
            GPU1->>GPU2: Sync boundary (synchronous)
            GPU2->>GPU1: Sync boundary (synchronous)
        else Subsequent Steps
            par Async Communication
                GPU1->>GPU2: Send boundary data (async)
                GPU2->>GPU1: Send boundary data (async)
            and Computation
                GPU1->>GPU1: Process patch 1
                GPU2->>GPU2: Process patch 2
            end
        end
        
        UNet->>Pipeline: Return denoised latent
        Pipeline->>Pipeline: Update latent with scheduler
    end
    
    Pipeline->>Pipeline: Decode latent to image
    Pipeline->>User: Return generated image
```

The key innovation of DistriFusion is its two-phase communication strategy:
1. **First step**: Synchronous communication to establish global context
2. **Subsequent steps**: Asynchronous communication to hide latency behind computation

For more details on parallelism strategies, see [Parallelism Strategies](#3).

Sources: [README.md:21-23]()

## Benchmarking and Evaluation

DistriFusion provides tools for benchmarking latency and evaluating image quality.

### Latency Measurement

Use `run_sdxl.py` with the benchmark mode:

```bash
torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --output_type latent
```

Key benchmarking parameters:
- `--warmup_times`: Number of warmup runs (default: 5)
- `--test_times`: Number of test runs (default: 20)
- `--ignore_ratio`: Portion of fastest/slowest runs to ignore (default: 0.2)

Sources: [scripts/run_sdxl.py:124-153]()

### Image Quality Evaluation

For quality evaluation, first generate images on COCO captions:

```bash
torchrun --nproc_per_node=N_GPUS scripts/generate_coco.py
```

Then compute quality metrics with:

```bash
python scripts/compute_metrics.py --input_root0 BASELINE_IMAGES --input_root1 GENERATED_IMAGES
```

This will calculate PSNR, LPIPS, and FID scores between the two sets of images.

Sources: [README.md:122-144]()

## Advanced Configuration

### Optimizing for Speed vs. Quality

For highest quality:
- Use `--sync_mode sync_gn` for fully synchronized GroupNorm
- Use patch parallelism (`--parallelism patch`)
- Increase warmup steps (`--warmup_steps`)

For best performance:
- Use corrected asynchronous GroupNorm (`--sync_mode corrected_async_gn`)
- Enable CUDA graph (default, or specify `--use_cuda_graph`)
- Use `--output_type latent` for benchmarking

Sources: [scripts/generate_coco.py:22-48](), [scripts/run_sdxl.py:34-60]()

### Different Synchronization Modes

DistriFusion offers several synchronization modes for GroupNorm operations:

| Mode | Description | When to Use |
|------|-------------|------------|
| `corrected_async_gn` | Corrected asynchronous GroupNorm (default) | Best balance of quality and performance |
| `separate_gn` | Separate GroupNorm for each patch | High performance, potential quality loss |
| `stale_gn` | Uses stale statistics from previous step | Fast but may reduce quality |
| `sync_gn` | Synchronous GroupNorm | High quality, slower performance |
| `full_sync` | Full synchronization | Highest quality, slowest performance |
| `no_sync` | No synchronization | Fastest, lowest quality |

For more details on performance optimization, see [Performance Optimization](#5).

Sources: [scripts/generate_coco.py:26-33](), [scripts/run_sdxl.py:39-45]()

## Debugging and Logging

DistriFusion inherits the progress bar from Hugging Face diffusers. You can control its display:

```python
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
```

This ensures that only the main process (rank 0) displays the progress bar, preventing multiple progress bars from being shown when using multiple GPUs.

Sources: [scripts/sdxl_example.py:14]()

## Integration with Other Models

DistriFusion currently supports:
- Stable Diffusion XL (SDXL) via `DistriSDXLPipeline`
- Stable Diffusion 1.4/2.0 via `DistriSDPipeline`

For specific details on each pipeline, see [Pipeline System](#2.1).

Sources: [README.md:110-111]()

---

# Page: Generating Images

# Generating Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/sd_example.py](scripts/sd_example.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This page provides a detailed guide on how to generate images using DistriFuser's distributed diffusion model inference. We cover both simple examples to get started quickly and advanced configurations to optimize your image generation workflow.

For performance benchmarking and evaluation of generated images, see [Benchmarking and Evaluation](#4.2).

## Basic Image Generation

DistriFuser supports generating images with both Stable Diffusion (SD) and Stable Diffusion XL (SDXL) models across multiple GPUs. The basic workflow consists of three steps:

1. Configure distributed settings
2. Initialize the pipeline with a pretrained model
3. Generate images by providing prompts

```mermaid
flowchart LR
    step1["Configure DistriConfig"] --> step2["Initialize Pipeline"]
    step2 --> step3["Call Pipeline with Prompt"]
    step3 --> step4["Save Generated Image"]
```

Sources: [scripts/sdxl_example.py:1-21](), [scripts/sd_example.py:1-19]()

### Quick Example

Here's a minimal example to generate an image using SDXL:

```python
# 1. Create configuration
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# 2. Initialize pipeline
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# 3. Generate image
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# 4. Save image (on rank 0 process only)
if distri_config.rank == 0:
    image.save("astronaut.png")
```

Sources: [scripts/sdxl_example.py:1-21]()

### Configuration Parameters

The `DistriConfig` class enables you to control various aspects of distributed inference:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| height | Image height in pixels | Required | 512, 1024 |
| width | Image width in pixels | Required | 512, 1024 |
| warmup_steps | Number of steps for initial synchronous communication | 4 | 2, 4, 8 |
| mode | GroupNorm synchronization mode | "corrected_async_gn" | "stale_gn", "sync_gn", "full_sync" |
| parallelism | Parallelism strategy | "patch" | "tensor", "naive_patch" |
| split_batch | Whether to split batch for classifier-free guidance | True | False |
| use_cuda_graph | Whether to use CUDA graph for optimization | True | False |
| split_scheme | Scheme for splitting image patches | "alternate" | "row", "col" |

Sources: [scripts/generate_coco.py:66-76](), [scripts/sd_example.py:6](), [scripts/sdxl_example.py:6]()

## Model Selection and Pipeline Initialization

DistriFuser provides two pipeline classes for different model architectures:

```mermaid
classDiagram
    class "DistriConfig" {
        +height: int
        +width: int
        +warmup_steps: int
        +mode: str
        +parallelism: str
        +split_batch: bool
    }
    
    class "DistriSDPipeline" {
        +from_pretrained()
        +__call__(prompt, generator, etc.)
    }
    
    class "DistriSDXLPipeline" {
        +from_pretrained()
        +__call__(prompt, generator, etc.)
    }
    
    "DistriConfig" --> "DistriSDPipeline" : configures
    "DistriConfig" --> "DistriSDXLPipeline" : configures
```

### Stable Diffusion Pipeline

For Stable Diffusion 1.4/1.5 models:

```python
distri_config = DistriConfig(height=512, width=512)
pipeline = DistriSDPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="CompVis/stable-diffusion-v1-4",
)
```

Sources: [scripts/sd_example.py:3-10]()

### Stable Diffusion XL Pipeline

For the more advanced SDXL models:

```python
distri_config = DistriConfig(height=1024, width=1024)
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",  # Use half precision
    use_safetensors=True,  # Load using safetensors format
)
```

Sources: [scripts/sdxl_example.py:3-12]()

## Advanced Image Generation Options

When generating images, you can customize various parameters:

```mermaid
flowchart TD
    subgraph "Pipeline Configuration"
        cfg1["Pretrained Model"] 
        cfg2["Scheduler"]
        cfg3["Image Size"]
        cfg4["Parallelism Strategy"]
        cfg5["Sync Mode"]
    end
    
    subgraph "Generation Parameters"
        p1["Prompt"]
        p2["Seed (Generator)"]
        p3["Inference Steps"]
        p4["Guidance Scale"]
    end
    
    cfg1 --> pipeline["DistriSDXLPipeline"]
    cfg2 --> pipeline
    cfg3 --> pipeline
    cfg4 --> pipeline
    cfg5 --> pipeline
    
    pipeline --> generate["pipeline(...)"]
    p1 --> generate
    p2 --> generate
    p3 --> generate
    p4 --> generate
    
    generate --> image["Generated Image"]
```

### Setting Custom Schedulers

DistriFuser supports different diffusion schedulers:

```python
from diffusers import DDIMScheduler, DPMSolverMultistepScheduler, EulerDiscreteScheduler

# Choose your scheduler
scheduler = EulerDiscreteScheduler.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0", 
    subfolder="scheduler"
)

# Initialize pipeline with custom scheduler
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    scheduler=scheduler,
)
```

Sources: [scripts/generate_coco.py:79-86](), [scripts/generate_coco.py:87-93]()

### Generation Parameters

When calling the pipeline, you can control the generation process:

```python
image = pipeline(
    prompt="A photorealistic landscape of mountains at sunset",
    generator=torch.Generator(device="cuda").manual_seed(42),  # Set seed for reproducibility
    num_inference_steps=50,  # More steps = higher quality but slower
    guidance_scale=7.5,  # Higher = more prompt adherence
).images[0]
```

Sources: [scripts/generate_coco.py:122-127]()

### Progress Bar Configuration

To manage progress bars during generation:

```python
# Disable progress bar on all but rank 0 process
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)
```

Sources: [scripts/sdxl_example.py:14](), [scripts/sd_example.py:12](), [scripts/generate_coco.py:94]()

## Batch Generation

For generating multiple images based on a dataset or collection of prompts, DistriFuser provides efficient batch processing capabilities.

### Example: Generating Images from COCO Captions

```python
# Load dataset
dataset = load_dataset("HuggingFaceM4/COCO", name="2014_captions", split="validation")

# Loop through dataset
for i in range(start_idx, end_idx):
    prompt = dataset["sentences_raw"][i][i % len(dataset["sentences_raw"][i])]
    seed = i
    
    # Generate image with unique seed per prompt
    image = pipeline(
        prompt=prompt,
        generator=torch.Generator(device="cuda").manual_seed(seed),
        num_inference_steps=50,
        guidance_scale=5.0,
    ).images[0]
    
    # Save image (only on rank 0)
    if distri_config.rank == 0:
        output_path = os.path.join(output_dir, f"{i:04d}.png")
        image.save(output_path)
```

Sources: [scripts/generate_coco.py:107-130]()

## Parallelism Strategies

DistriFuser's key feature is distributing diffusion model inference across multiple GPUs. You can choose from three parallelism strategies:

```mermaid
graph TD
    subgraph "Parallelism Strategies"
        direction LR
        pp["Patch Parallelism"]
        tp["Tensor Parallelism"]
        np["Naive Patch Parallelism"]
    end
    
    pp --> distributed["Distributed Image Generation"]
    tp --> distributed
    np --> distributed
    
    subgraph "Split Schemes for Patch-based Approaches"
        direction LR
        row["Row Split"]
        col["Column Split"]
        alt["Alternate Split"]
    end
    
    pp --> split["Split Scheme Selection"]
    np --> split
    split --> row
    split --> col
    split --> alt
```

To select a parallelism strategy:

```python
distri_config = DistriConfig(
    height=1024,
    width=1024,
    parallelism="patch",  # Options: "patch", "tensor", "naive_patch"
    split_scheme="alternate",  # For patch-based approaches: "row", "col", "alternate"
)
```

Sources: [scripts/generate_coco.py:23-47](), [scripts/generate_coco.py:66-76]()

## GroupNorm Synchronization Modes

For balancing performance and accuracy, DistriFuser provides different synchronization modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| separate_gn | Separate GroupNorm calculation | Maximum speed, lower quality |
| stale_gn | Uses stale statistics from previous step | Good balance |
| corrected_async_gn | Asynchronous with correction | Best quality/performance balance |
| sync_gn | Synchronous GroupNorm | High quality, slower performance |
| full_sync | Full synchronization | Highest quality, slowest |
| no_sync | No synchronization | Fastest, lowest quality |

To select a synchronization mode:

```python
distri_config = DistriConfig(
    height=1024,
    width=1024,
    mode="corrected_async_gn",  # Choose sync mode
)
```

Sources: [scripts/generate_coco.py:27-33](), [scripts/sd_example.py:6]()

## Example Command Line Usage

For COCO generation script, you can use command line arguments to control all aspects of image generation:

```bash
python scripts/generate_coco.py \
  --output_root results/my_generated_images \
  --num_inference_steps 50 \
  --image_size 1024 1024 \
  --guidance_scale 7.5 \
  --scheduler ddim \
  --parallelism patch \
  --sync_mode corrected_async_gn \
  --warmup_steps 4
```

Sources: [scripts/generate_coco.py:13-53]()

## Recommended Settings

Based on the DistriFuser's design and example scripts, here are recommended settings for different use cases:

| Use Case | Model | Image Size | Parallelism | Sync Mode | Warmup Steps |
|----------|-------|------------|-------------|-----------|--------------|
| Maximum Quality | SDXL | 1024×1024 | patch | full_sync | 4-8 |
| Balanced | SDXL | 1024×1024 | patch | corrected_async_gn | 4 |
| Maximum Speed | SD 1.4 | 512×512 | patch | stale_gn | 2 |
| Large Batch Processing | SDXL | 1024×1024 | tensor | stale_gn | 4 |

Sources: [scripts/sdxl_example.py:6](), [scripts/sd_example.py:6](), [scripts/generate_coco.py:66-76]()

For more advanced configuration options, see [Advanced Configuration](#4.3) and for performance optimization techniques, see [Performance Optimization](#5).

---

# Page: Benchmarking and Evaluation

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This page documents the benchmarking and evaluation systems in DistriFusion, detailing how to measure both performance (latency) and output quality metrics. It explains the available scripts, configuration options, and methodologies for comprehensive evaluation of distributed diffusion model inference.

For information about generating images without benchmarking, see [Generating Images](#4.1). For advanced configuration options, see [Advanced Configuration](#4.3).

## 1. Benchmarking Overview

DistriFusion provides a comprehensive benchmarking system that allows users to evaluate:

1. **Performance metrics**: Primarily inference latency across different configurations
2. **Image quality metrics**: Including PSNR, LPIPS, and FID compared to reference images
3. **Scaling efficiency**: How performance improves with additional GPUs

The benchmarking system uses specialized scripts with extensive configuration options to test different parallelism strategies, synchronization modes, and model parameters.

Sources: [README.md:115-154](https://github.com/mit-han-lab/distrifuser/blob/main/README.md)

## 2. Benchmarking System Architecture

```mermaid
flowchart TD
    subgraph "Benchmarking Scripts"
        run_sdxl["run_sdxl.py"]
        generate_coco["generate_coco.py"]
        compute_metrics["compute_metrics.py"]
        dump_coco["dump_coco.py"]
    end

    subgraph "DistriFusion Core"
        config["DistriConfig"]
        pipeline["DistriSDXLPipeline"]
    end

    subgraph "Measurement Types"
        latency["Latency Measurement"]
        quality["Quality Measurement"]
    end

    subgraph "Quality Metrics"
        psnr["PSNR"]
        lpips["LPIPS"]
        fid["FID"]
    end

    run_sdxl -->|"mode=benchmark"| latency
    generate_coco --> quality
    quality --> compute_metrics
    compute_metrics --> psnr
    compute_metrics --> lpips
    compute_metrics --> fid
    dump_coco -->|"Reference Images"| compute_metrics
    
    run_sdxl --> config
    generate_coco --> config
    config --> pipeline
```

The benchmarking system in DistriFusion consists of several specialized scripts that measure different aspects of distributed inference performance and quality. The diagram above shows the relationships between components and the flow of the benchmarking process.

Sources: [README.md:115-144](https://github.com/mit-han-lab/distrifuser/blob/main/README.md), [scripts/run_sdxl.py:11-21](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/run_sdxl.py), [scripts/generate_coco.py:12-54](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/generate_coco.py)

## 3. Performance Benchmarking

### 3.1 Latency Measurement

To benchmark the inference latency of DistriFusion, use the `run_sdxl.py` script in benchmark mode. This script performs multiple test runs with warm-up iterations to provide accurate latency measurements.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Run as "run_sdxl.py"
    participant Pipeline as "DistriSDXLPipeline"
    participant CUDA as "CUDA Runtime"
    
    User->>Run: torchrun --nproc_per_node=N_GPUS
    Run->>Run: Parse args & create DistriConfig
    Run->>Pipeline: Initialize pipeline
    
    Note over Run,CUDA: Warmup Phase
    loop warmup_times iterations
        Run->>Pipeline: Call pipeline(prompt, generator, ...)
        Pipeline->>CUDA: Execute on multiple GPUs
        Run->>CUDA: torch.cuda.synchronize()
    end
    
    Note over Run,CUDA: Benchmarking Phase
    loop test_times iterations
        Run->>Run: Record start_time
        Run->>Pipeline: Call pipeline(prompt, generator, ...)
        Pipeline->>CUDA: Execute on multiple GPUs
        Run->>CUDA: torch.cuda.synchronize()
        Run->>Run: Record end_time
        Run->>Run: Calculate latency
    end
    
    Run->>Run: Sort latency measurements
    Run->>Run: Remove outliers (ignore_ratio)
    Run->>Run: Calculate average latency
    Run->>User: Report average latency
```

The benchmark mode in `run_sdxl.py` follows a rigorous methodology to ensure accurate latency measurement:

1. First performs warm-up iterations to stabilize GPU performance
2. Then executes test iterations, measuring wall-clock time for each run
3. Sorts the measurements and removes outliers (based on `ignore_ratio`)
4. Calculates and reports the average latency of the remaining measurements

Sources: [scripts/run_sdxl.py:124-154](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/run_sdxl.py)

### 3.2 Running Latency Benchmarks

To run a latency benchmark:

```bash
torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --output_type latent
```

Key parameters for latency benchmarking:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--num_inference_steps` | Number of diffusion steps | 50 |
| `--image_size` | Resolution of generated image | 1024×1024 |
| `--warmup_times` | Number of warm-up iterations | 5 |
| `--test_times` | Number of test iterations | 20 |
| `--ignore_ratio` | Ratio of outliers to ignore | 0.2 |
| `--output_type` | Whether to convert to PIL or stop at latents | "pil" |
| `--parallelism` | Parallelism strategy to benchmark | "patch" |
| `--sync_mode` | GroupNorm synchronization mode | "corrected_async_gn" |
| `--no_split_batch` | Disable batch splitting for CFG | False |

Sources: [README.md:147-163](https://github.com/mit-han-lab/distrifuser/blob/main/README.md), [scripts/run_sdxl.py:13-71](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/run_sdxl.py)

## 4. Image Quality Evaluation

### 4.1 Generating Images for Quality Evaluation

The first step in quality evaluation is generating images using DistriFusion for comparison with reference images. The `generate_coco.py` script generates images using COCO captions for standardized evaluation.

```mermaid
flowchart TB
    subgraph "Image Generation Process"
        dataset["COCO Dataset\n(HuggingFaceM4/COCO)"]
        script["generate_coco.py"]
        config["DistriConfig"]
        pipeline["DistriSDXLPipeline"]
        outputs["Generated Images\n(results/coco/...)"]
    end
    
    subgraph "Quality Computation Process"
        computeScript["compute_metrics.py"]
        refImages["Reference Images"]
        genImages["Generated Images"]
        metrics["Metrics\n(PSNR, LPIPS, FID)"]
    end
    
    dataset -->|"captions"| script
    script -->|"configure"| config
    config -->|"initialize"| pipeline
    script -->|"prompt, seed"| pipeline
    pipeline -->|"save"| outputs
    
    outputs -->|"input_root1"| computeScript
    refImages -->|"input_root0 --is_gt"| computeScript
    computeScript --> metrics
```

To generate images for quality evaluation:

```bash
torchrun --nproc_per_node=N_GPUS scripts/generate_coco.py --no_split_batch
```

The script will:
1. Load the COCO dataset with captions
2. Initialize DistriFusion with specified configuration
3. Generate images for each caption with a reproducible seed
4. Save images to the output directory (default: `results/coco/...`)

Sources: [scripts/generate_coco.py:106-135](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/generate_coco.py), [README.md:122-138](https://github.com/mit-han-lab/distrifuser/blob/main/README.md)

### 4.2 Computing Quality Metrics

After generating images, use the `compute_metrics.py` script to calculate image quality metrics by comparing generated images against reference images:

```bash
python scripts/compute_metrics.py --input_root0 IMAGE_ROOT0 --input_root1 IMAGE_ROOT1 [--is_gt]
```

The script computes three key metrics:

| Metric | Description |
|--------|-------------|
| PSNR | Peak Signal-to-Noise Ratio - measures image reconstruction quality |
| LPIPS | Learned Perceptual Image Patch Similarity - perceptual similarity measure |
| FID | Fréchet Inception Distance - measures statistical similarity between image sets |

Use the `--is_gt` flag when `IMAGE_ROOT0` contains ground truth (reference) images to ensure proper resizing.

To generate ground truth reference images, use the `dump_coco.py` script:

```bash
python scripts/dump_coco.py
```

Sources: [README.md:140-144](https://github.com/mit-han-lab/distrifuser/blob/main/README.md)

## 5. Benchmarking Key Configuration Options

The benchmarking scripts support various configuration options that affect both performance and quality. Here are the key parameters shared across benchmarking scripts:

### 5.1 Common Benchmarking Parameters

| Parameter | Description | Options |
|-----------|-------------|---------|
| `--parallelism` | Parallelism strategy | "patch", "tensor", "naive_patch" |
| `--sync_mode` | GroupNorm synchronization mode | "separate_gn", "stale_gn", "corrected_async_gn", "sync_gn", "full_sync", "no_sync" |
| `--warmup_steps` | Number of additional warmup steps | Integer (default: 4) |
| `--no_cuda_graph` | Disable CUDA graph optimization | Flag |
| `--no_split_batch` | Disable batch splitting for CFG | Flag |
| `--num_inference_steps` | Number of diffusion steps | Integer (default: 50) |
| `--image_size` | Image resolution | Integer or [height, width] |

### 5.2 Scheduler Options

The benchmarking scripts support different diffusion samplers, which can affect both performance and quality:

| Scheduler | Description | Configuration |
|-----------|-------------|---------------|
| `ddim` | Denoising Diffusion Implicit Model | Default option |
| `euler` | Euler discrete sampler | `--scheduler euler` |
| `dpm-solver` | DPM-Solver multistep | `--scheduler dpm-solver` |

Sources: [scripts/generate_coco.py:17-20](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/generate_coco.py), [scripts/run_sdxl.py:28-31](https://github.com/mit-han-lab/distrifuser/blob/main/scripts/run_sdxl.py)

## 6. Recommended Benchmarking Workflow

Here's a recommended workflow for comprehensive evaluation of DistriFusion:

1. **Latency Benchmarking:**
   - Test various parallelism strategies:
     ```
     torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --parallelism patch
     torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --parallelism tensor
     torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --parallelism naive_patch
     ```
   - Test scaling with different GPU counts:
     ```
     torchrun --nproc_per_node=2 scripts/run_sdxl.py --mode benchmark
     torchrun --nproc_per_node=4 scripts/run_sdxl.py --mode benchmark
     torchrun --nproc_per_node=8 scripts/run_sdxl.py --mode benchmark
     ```
   - Test different resolutions:
     ```
     torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --image_size 1024 1024
     torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --image_size 2048 2048
     torchrun --nproc_per_node=N_GPUS scripts/run_sdxl.py --mode benchmark --image_size 3840 3840
     ```

2. **Quality Evaluation:**
   - Generate reference images:
     ```
     python scripts/dump_coco.py
     ```
   - Generate test images with different configurations:
     ```
     torchrun --nproc_per_node=N_GPUS scripts/generate_coco.py --parallelism patch
     torchrun --nproc_per_node=N_GPUS scripts/generate_coco.py --parallelism tensor
     torchrun --nproc_per_node=N_GPUS scripts/generate_coco.py --parallelism naive_patch
     ```
   - Calculate metrics:
     ```
     python scripts/compute_metrics.py --input_root0 reference_images --is_gt --input_root1 results/coco/...
     ```

3. **Combine Results:**
   - Compare latency and quality metrics to find the optimal configuration for your use case

Sources: [README.md:115-144](https://github.com/mit-han-lab/distrifuser/blob/main/README.md)

## 7. Dependencies for Benchmarking

To use the full benchmarking capabilities, you'll need to install additional dependencies:

```bash
pip install git+https://github.com/zhijian-liu/torchprofile datasets torchmetrics dominate clean-fid
```

These dependencies enable:
- `torchprofile`: For MACs measurement
- `datasets`: For loading the COCO dataset
- `torchmetrics`: For PSNR and LPIPS calculations
- `clean-fid`: For FID computation
- `dominate`: For HTML visualization

Sources: [README.md:115-119](https://github.com/mit-han-lab/distrifuser/blob/main/README.md)

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distrifuser/pipelines.py](distrifuser/pipelines.py)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This page provides a detailed explanation of DistriFusion's advanced configuration options and their effects on performance and image quality. It covers the complete set of configuration parameters and offers guidance on selecting appropriate values for different scenarios.

For basic configuration and quick start examples, see [Quick Start Guide](#1.2).

## Configuration System Overview

DistriFusion uses a centralized configuration system through the `DistriConfig` class to control all aspects of distributed inference. This configuration is passed to pipeline objects and propagates settings throughout the entire execution pipeline.

```mermaid
flowchart TD
    C["DistriConfig"] --> P["DistriSDXLPipeline/
    DistriSDPipeline"]
    
    P --> D1["Different Parallelism"]
    P --> D2["CUDA Optimization"]
    P --> D3["Communication Strategy"]
    
    D1 --> PP["Patch Parallelism:
    DistriUNetPP"]
    D1 --> TP["Tensor Parallelism:
    DistriUNetTP"]
    D1 --> NP["Naive Patch:
    NaivePatchUNet"]
    
    D2 --> CG["CUDA Graph"]
    D2 --> W["Warmup Steps"]
    
    D3 --> SM["Sync Mode"]
    D3 --> SS["Split Scheme"]
```

Sources: [distrifuser/pipelines.py:10-42](), [distrifuser/pipelines.py:179-200]()

## Core Configuration Parameters

### Image Size and Diffusion Settings

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `height`, `width` | Image dimensions | Required | Must be multiples of 8 |
| `do_classifier_free_guidance` | Enable classifier-free guidance | Based on guidance_scale | Set automatically from guidance_scale>1 |
| `split_batch` | Split batch for classifier-free guidance | True | If False, processes both parts in parallel |

When `split_batch=False`, DistriFusion processes both the conditional and unconditional branches of classifier-free guidance in parallel across all available GPUs, which can improve performance but requires more memory.

Sources: [scripts/run_sdxl.py:77-94](), [scripts/generate_coco.py:59-76]()

### Parallelism Strategy Selection

DistriFusion offers three parallelism strategies that you can specify via the `parallelism` parameter:

```mermaid
graph TD
    subgraph "Parallelism Strategies"
        direction LR
        PP["patch\n(Default)"] --> DPP["DistriUNetPP"]
        TP["tensor"] --> DTP["DistriUNetTP"]
        NP["naive_patch"] --> NPU["NaivePatchUNet"]
    end
    
    subgraph "Properties"
        direction LR
        DPP --> PP1["Two-phase communication"]
        DPP --> PP2["High quality"]
        DPP --> PP3["Good scaling"]
        
        DTP --> TP1["Model-parallel approach"]
        DTP --> TP2["Less communication"]
        DTP --> TP3["Higher memory overhead"]
        
        NPU --> NP1["Simple patch splitting"]
        NPU --> NP2["Potential boundary artifacts"]
        NPU --> NP3["Fastest but lower quality"]
    end
```

Sources: [distrifuser/pipelines.py:30-37](), [distrifuser/pipelines.py:188-195]()

### Split Scheme for Patch-Based Approaches

For the patch parallelism (`patch`) and naive patch (`naive_patch`) strategies, the `split_scheme` parameter controls how the image is divided:

| Split Scheme | Description |
|--------------|-------------|
| `row` | Divides the image horizontally into rows |
| `col` | Divides the image vertically into columns |
| `alternate` (default) | Alternates between row and column splitting at different UNet layers |

The `alternate` scheme often produces the best results as it helps reduce boundary artifacts by varying the split direction through the diffusion process.

Sources: [scripts/generate_coco.py:41-47](), [scripts/run_sdxl.py:54-60]()

## Advanced Synchronization Modes

DistriFusion provides several synchronization modes for GroupNorm layers, which balance performance and quality:

| Sync Mode | Description | Performance | Quality |
|-----------|-------------|-------------|---------|
| `separate_gn` | Independent GroupNorm for each patch | Fastest | Lowest |
| `stale_gn` | Uses previous step's statistics | Fast | Medium |
| `corrected_async_gn` (default) | Asynchronously corrects statistics | Good | High |
| `sync_gn` | Synchronizes statistics for each GroupNorm | Slower | High |
| `full_sync` | Full synchronization at each layer | Slowest | Highest |
| `no_sync` | No synchronization between patches | Fastest | Poor |

```mermaid
graph LR
    subgraph "Sync Mode Spectrum"
        direction LR
        NS["no_sync"] --> SG["separate_gn"]
        SG --> STG["stale_gn"]
        STG --> CAG["corrected_async_gn"]
        CAG --> SYG["sync_gn"]
        SYG --> FS["full_sync"]
    end
    
    subgraph "Trade-offs"
        direction TB
        P["Performance"] --> NS
        Q["Quality"] --> FS
    end
```

The default `corrected_async_gn` mode offers an excellent balance between performance and quality, using a two-phase approach:
1. Initial steps use more thorough synchronization
2. Later steps use asynchronous correction to hide communication latency

Sources: [scripts/run_sdxl.py:39-45](), [scripts/generate_coco.py:27-33]()

## Performance Optimizations

### CUDA Graph Optimization

Setting `use_cuda_graph` to `True` (default) enables CUDA graph optimization, which reduces kernel launch overhead by capturing and replaying sequences of CUDA operations. This significantly improves performance, especially for repeated operations.

Different parallelism strategies use distinct CUDA graph configurations:
- Patch parallelism: Uses three graphs (first step, post-warmup, and steady state)
- Tensor parallelism: Uses a single graph
- Naive patch: Uses two graphs (first and subsequent steps)

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:280-297]()

### Warmup Steps Configuration

The `warmup_steps` parameter (default: 4) controls the number of initial diffusion steps that use synchronous communication before transitioning to asynchronous communication for better performance. This parameter is particularly important for the patch parallelism strategy:

- Higher values improve quality but reduce performance
- Lower values improve performance but may reduce quality near patch boundaries
- Setting to 0 uses asynchronous communication for all steps
- For high-resolution images (>1024px), consider increasing this value

Sources: [scripts/run_sdxl.py:38](), [scripts/generate_coco.py:26](), [distrifuser/pipelines.py:153-154]()

## Configuration Effects Matrix

The following table summarizes how different configuration parameters affect performance, quality, and memory usage:

| Parameter | Performance Impact | Quality Impact | Memory Impact |
|-----------|-------------------|----------------|---------------|
| **Parallelism** |  |  |  |
| patch (default) | Good | Excellent | Medium |
| tensor | Good | Excellent | High |
| naive_patch | Excellent | Fair | Medium |
| **Sync Mode** |  |  |  |
| separate_gn | +++ | --- | Minimal |
| stale_gn | ++ | - | Minimal |
| corrected_async_gn | + | + | Low |
| sync_gn | - | ++ | Low |
| full_sync | --- | +++ | Medium |
| **Other** |  |  |  |
| warmup_steps ↑ | Decreases | Increases | Minimal |
| use_cuda_graph | Increases | No effect | Low |
| split_batch=False | Increases | No effect | Increases |
| split_scheme=alternate | Slight decrease | Increases | No change |

Sources: [scripts/run_sdxl.py:35-60](), [scripts/generate_coco.py:23-47]()

## Recommended Configurations for Different Scenarios

### For Maximum Quality

```python
distri_config = DistriConfig(
    height=1024,
    width=1024,
    parallelism="patch",
    sync_mode="full_sync",
    warmup_steps=10,
    split_scheme="alternate"
)
```

### For Maximum Performance

```python
distri_config = DistriConfig(
    height=1024,
    width=1024,
    parallelism="naive_patch",
    sync_mode="separate_gn",
    warmup_steps=0,
    split_batch=False,
    use_cuda_graph=True
)
```

### Balanced Configuration (Default)

```python
distri_config = DistriConfig(
    height=1024,
    width=1024,
    parallelism="patch",
    sync_mode="corrected_async_gn",
    warmup_steps=4,
    split_scheme="alternate",
    use_cuda_graph=True
)
```

### For High-Resolution Images (2048×2048+)

```python
distri_config = DistriConfig(
    height=2048,
    width=2048,
    parallelism="patch",
    sync_mode="corrected_async_gn",
    warmup_steps=8,  # Increased warmup steps
    split_scheme="alternate"
)
```

Sources: [scripts/sdxl_example.py:6-12](), [scripts/run_sdxl.py:84-94](), [scripts/generate_coco.py:66-76]()

## Command-Line Configuration Examples

When using DistriFusion scripts, you can specify these parameters via command-line arguments. Here are some examples:

### Basic Quality-Focused Configuration

```bash
python scripts/run_sdxl.py --prompt "Your prompt here" \
    --parallelism patch \
    --sync_mode corrected_async_gn \
    --warmup_steps 6 \
    --split_scheme alternate \
    --output_path output.png
```

### Performance-Focused Configuration

```bash
python scripts/run_sdxl.py --prompt "Your prompt here" \
    --parallelism naive_patch \
    --sync_mode separate_gn \
    --warmup_steps 0 \
    --no_split_batch \
    --output_path output.png
```

Sources: [scripts/run_sdxl.py:13-70](), [scripts/generate_coco.py:13-53]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)

</details>



This page details the performance optimization techniques used in DistriFusion to achieve efficient distributed inference of diffusion models across multiple GPUs. These optimizations help maximize throughput and minimize latency while maintaining image quality.

For information about specific parallelism strategies, see [Parallelism Strategies](#3).

## Overview of Performance Optimizations

DistriFusion employs several key performance optimization techniques to achieve near-linear speedup with multiple GPUs:

1. CUDA Graph optimization for reducing kernel launch overhead
2. Multiple GroupNorm synchronization modes to balance accuracy and performance
3. Two-phase communication strategy (synchronous first step, asynchronous subsequent steps)
4. Warmup steps for stabilizing performance

```mermaid
flowchart TD
    A["DistriFusion Performance\nOptimizations"]
    A --> B["CUDA Graph\nOptimization"]
    A --> C["GroupNorm\nSynchronization Modes"]
    A --> D["Two-Phase\nCommunication"]
    A --> E["Warmup Steps"]
    
    B --> B1["Reduced kernel\nlaunch overhead"]
    C --> C1["Accuracy vs.\nPerformance trade-offs"]
    D --> D1["Hide communication\nlatency"]
    E --> E1["Stable initial\nsteps"]
```

Sources: [README.md:25-30](), [distrifuser/pipelines.py:147-165]()

## CUDA Graph Optimization

CUDA Graphs significantly reduce kernel launch overhead by pre-recording sequences of CUDA operations and replaying them with minimal CPU overhead. This is particularly beneficial for diffusion models that perform numerous iterations with similar kernel patterns.

### Implementation in DistriFusion

DistriFusion captures CUDA graphs during the preparation phase of the pipeline and replays them during inference. The implementation differs based on the parallelism strategy:

```mermaid
sequenceDiagram
    participant Pipeline as "DistriSDXLPipeline"
    participant UNet as "DistriUNet"
    participant CUDA as "CUDA Runtime"
    
    Note over Pipeline: prepare() method
    
    Pipeline->>UNet: Pre-run with static inputs
    Pipeline->>CUDA: Create CUDA Graph
    
    alt Naive Patch Parallelism
        Note over Pipeline: Capture graphs for counters [0, 1]
    else Patch Parallelism
        Note over Pipeline: Capture graphs for counters [0, warmup_steps+1, warmup_steps+2]
    else Tensor Parallelism
        Note over Pipeline: Capture graph for counter [0]
    end
    
    loop For each counter
        Pipeline->>CUDA: Begin graph capture
        Pipeline->>UNet: set_counter(counter)
        Pipeline->>UNet: Forward pass with static inputs
        Pipeline->>CUDA: End graph capture
    end
    
    Pipeline->>UNet: setup_cuda_graph(static_outputs, cuda_graphs)
    
    Note over Pipeline: During inference
    UNet->>CUDA: Replay appropriate CUDA graph
```

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:280-297]()

### Configuration Options

CUDA graph optimization can be controlled through the `DistriConfig` class:

```python
distri_config = DistriConfig(
    # ... other parameters
    use_cuda_graph=True,  # Enable CUDA graph optimization (default)
)
```

Or disabled via command line in the scripts:

```
--no_cuda_graph  # Disable CUDA graph optimization
```

Sources: [scripts/run_sdxl.py:53-54](), [distrifuser/pipelines.py:147]()

## GroupNorm Synchronization Modes

GroupNorm layers require statistics to be calculated across the entire feature maps. In distributed settings, synchronization of these statistics presents a trade-off between accuracy and performance.

### Available Synchronization Modes

DistriFusion offers several GroupNorm synchronization modes to balance accuracy and performance:

| Mode | Description | Use Case |
|------|-------------|----------|
| `corrected_async_gn` | Default mode, uses corrected asynchronous GroupNorm that maintains accuracy while hiding latency | General use |
| `separate_gn` | Treats each patch independently with no synchronization | Fastest but may have boundary artifacts |
| `stale_gn` | Uses statistics from previous step | Good compromise between speed and quality |
| `sync_gn` | Synchronizes GroupNorm statistics but allows computation to proceed | Better quality but some latency impact |
| `full_sync` | Full synchronization of all operations | Highest quality but highest latency |
| `no_sync` | No synchronization at all | Testing/debugging only |

```mermaid
graph TD
    subgraph "GroupNorm Synchronization Modes"
        A["GroupNorm\nSynchronization"]
        
        A --> B["corrected_async_gn"]
        A --> C["separate_gn"]
        A --> D["stale_gn"]
        A --> E["sync_gn"]
        A --> F["full_sync"]
        A --> G["no_sync"]
        
        B --> B1["Default:\nBalance of speed\nand accuracy"]
        C --> C1["Fastest:\nIndependent patches"]
        D --> D1["Fast:\nUses previous\nstatistics"]
        E --> E1["Medium:\nSynchronizes stats\nbut not computation"]
        F --> F1["Slowest:\nFull synchronization"]
        G --> G1["Testing only:\nNo synchronization"]
    end
```

Sources: [scripts/run_sdxl.py:39-45]()

### Configuring GroupNorm Synchronization

The synchronization mode can be set through the `DistriConfig` class or command line:

```python
distri_config = DistriConfig(
    # ... other parameters
    mode="corrected_async_gn",  # Set GroupNorm synchronization mode
)
```

Or via command line:

```
--sync_mode corrected_async_gn  # Default
--sync_mode separate_gn         # Fastest but lower quality
--sync_mode full_sync           # Highest quality but slower
```

Sources: [scripts/run_sdxl.py:39-45]()

## Two-Phase Communication Strategy

DistriFusion employs a two-phase communication strategy to optimize performance in distributed inference:

1. **Synchronous Communication (First Step)**: In the first step of inference, DistriFusion uses synchronous communication to establish global context across all devices.

2. **Asynchronous Communication (Subsequent Steps)**: In subsequent steps, communication is performed asynchronously to hide latency behind computation.

```mermaid
sequenceDiagram
    participant GPU1
    participant Comm as "Communication System"
    participant GPU2
    
    Note over GPU1, GPU2: First Step (Synchronous)
    GPU1->>Comm: Send boundary data
    GPU2->>Comm: Send boundary data
    Comm->>GPU1: Receive from GPU2
    Comm->>GPU2: Receive from GPU1
    GPU1->>GPU1: Continue computation
    GPU2->>GPU2: Continue computation
    
    Note over GPU1, GPU2: Subsequent Steps (Asynchronous)
    par Asynchronous Communication and Computation
        GPU1->>Comm: Send boundary data
        GPU1->>GPU1: Continue computation
        GPU2->>Comm: Send boundary data
        GPU2->>GPU2: Continue computation
    end
    Comm->>GPU1: Receive from GPU2 (async)
    Comm->>GPU2: Receive from GPU1 (async)
```

Sources: [README.md:21-23]()

### Benefits of the Two-Phase Approach

1. **Global Context**: The synchronous first step ensures all devices have a consistent global context, which is essential for maintaining image quality.

2. **Hidden Latency**: By overlapping communication with computation in subsequent steps, much of the communication latency is hidden, improving overall performance.

3. **Reduced Boundary Artifacts**: This approach significantly reduces boundary artifacts compared to the naive patch approach.

## Warmup Steps and Other Optimizations

### Warmup Steps

DistriFusion uses additional warmup steps to stabilize the initial denoising process. This is particularly important for distributed inference, as it helps establish more consistent features across patch boundaries.

```python
distri_config = DistriConfig(
    # ... other parameters
    warmup_steps=4,  # Default number of warmup steps
)
```

```mermaid
graph LR
    subgraph "UNet Execution with Warmup Steps"
        A["Input\nLatent"] --> B["Warmup\nSteps (4)"]
        B --> C["Regular\nDenoising Steps"]
        C --> D["Output\nLatent"]
    end
```

Sources: [scripts/run_sdxl.py:38](), [distrifuser/pipelines.py:153]()

### Benchmarking Optimizations

DistriFusion includes benchmarking utilities that incorporate additional optimizations:

1. **Warmup Runs**: Before measuring performance, several warmup runs are executed to ensure the GPU is in a stable state.

2. **Outlier Removal**: When calculating average latency, the fastest and slowest runs (controlled by `ignore_ratio`) are ignored to provide more consistent measurements.

```python
# Benchmark example
latency_list = sorted(latency_list)
ignored_count = int(args.ignore_ratio * len(latency_list) / 2)
if ignored_count > 0:
    latency_list = latency_list[ignored_count:-ignored_count]
```

Sources: [scripts/run_sdxl.py:126-153]()

## Performance Optimization Configuration Summary

Below is a summary of all performance optimization parameters available in DistriFusion:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_cuda_graph` | `True` | Whether to use CUDA graph optimization |
| `sync_mode` | `"corrected_async_gn"` | GroupNorm synchronization mode |
| `warmup_steps` | `4` | Number of additional warmup steps |
| `split_batch` | `True` | Whether to split batch for classifier-free guidance |
| `split_scheme` | `"alternate"` | Split scheme for patch parallelism |

You can configure these parameters either through the `DistriConfig` class or via command line arguments in the provided scripts.

Sources: [scripts/run_sdxl.py:34-60](), [distrifuser/pipelines.py:83-94]()

---

# Page: CUDA Graph Optimization

# CUDA Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distrifuser/models/base_model.py](distrifuser/models/base_model.py)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



## Purpose and Scope

This document explains how DistriFusion leverages CUDA Graph technology to optimize diffusion model inference performance. CUDA Graph optimization reduces kernel launch overhead during the iterative diffusion process, leading to significant latency improvements. This page covers the implementation details, usage, and performance implications of CUDA Graph optimization in DistriFusion.

For information about other performance optimizations, see [Performance Optimization](#5), and for details on GroupNorm Synchronization modes, see [GroupNorm Synchronization Modes](#5.2).

## What are CUDA Graphs?

CUDA Graphs are a feature in NVIDIA's CUDA programming model that enable the capture and replay of sequences of CUDA operations. By capturing a sequence of operations (such as kernel launches, memory copies, etc.) as a graph, the runtime overhead associated with kernel launches can be significantly reduced when replaying the graph.

```mermaid
flowchart LR
    subgraph "Without CUDA Graph"
        A1["CPU"] --"Launch Kernel 1"--> B1["GPU"]
        A1 --"Launch Kernel 2"--> B1
        A1 --"Launch Kernel 3"--> B1
    end
    subgraph "With CUDA Graph"
        A2["CPU"] --"Launch Graph Once"--> B2["GPU"]
        B2 --"Execute Kernel 1"--> B2
        B2 --"Execute Kernel 2"--> B2
        B2 --"Execute Kernel 3"--> B2
    end
```

Sources: [distrifuser/pipelines.py:147-166](), [distrifuser/pipelines.py:279-297]()

## Implementation in DistriFusion

DistriFusion implements CUDA Graph optimization in the pipeline preparation stage. The process involves:

1. Setting up static inputs for the UNet model
2. Performing a pre-run to initialize the computation graph
3. Capturing different CUDA graphs based on the parallelism strategy
4. Storing the graphs and their outputs for replay during inference

```mermaid
sequenceDiagram
    participant Pipeline as "DistriSDXLPipeline/DistriSDPipeline"
    participant UNet as "UNet Model"
    participant CUDA as "CUDA Runtime"
    
    Pipeline->>UNet: Create static inputs
    Pipeline->>UNet: Pre-run with static inputs
    
    alt use_cuda_graph is enabled
        Pipeline->>CUDA: Initialize CUDAGraph objects
        loop for each counter value
            Pipeline->>CUDA: Begin graph capture
            Pipeline->>UNet: Set counter(counter)
            UNet->>UNet: Forward pass with static inputs
            Pipeline->>CUDA: End graph capture
            Pipeline->>Pipeline: Store output and graph
        end
        Pipeline->>UNet: setup_cuda_graph(static_outputs, cuda_graphs)
    end
```

Sources: [distrifuser/pipelines.py:147-166](), [distrifuser/pipelines.py:279-297](), [distrifuser/models/base_model.py:39-42]()

## Parallelism-Specific Graph Capture

DistriFusion captures different CUDA graphs depending on the selected parallelism strategy:

| Parallelism Strategy | Counter Values Captured | Purpose |
|---------------------|-------------------------|---------|
| Naive Patch | 0, 1 | Initial step and subsequent steps |
| Patch | 0, warmup_steps+1, warmup_steps+2 | Initial step, first step after warmup, and subsequent steps |
| Tensor | 0 | Single graph for all steps |

```mermaid
flowchart TD
    A["DistriConfig.use_cuda_graph = True"]
    A --> B["Check parallelism strategy"]
    B --> C["Naive Patch"]
    B --> D["Patch Parallelism"]
    B --> E["Tensor Parallelism"]
    
    C --> F["Capture graphs for counters: 0, 1"]
    D --> G["Capture graphs for counters: 0, warmup_steps+1, warmup_steps+2"]
    E --> H["Capture graph for counter: 0"]
    
    F --> I["Setup CUDA graphs in UNet model"]
    G --> I
    H --> I
```

Sources: [distrifuser/pipelines.py:150-157](), [distrifuser/pipelines.py:282-289]()

## The Counter Mechanism

The counter value in DistriFusion's UNet models serves as a state indicator that determines the communication pattern and computation behavior during diffusion:

```mermaid
stateDiagram-v2
    [*] --> "Counter = 0"
    note right of "Counter = 0"
        Initial step with synchronous 
        communication for global context
    end
    
    "Counter = 0" --> "Counter ≤ warmup_steps"
    note right of "Counter ≤ warmup_steps"
        Warmup steps with 
        synchronous communication
    end
    
    "Counter ≤ warmup_steps" --> "Counter > warmup_steps"
    note right of "Counter > warmup_steps"
        Steps after warmup using
        asynchronous communication
    end
    
    "Counter > warmup_steps" --> [*]
```

The counter is propagated to all modules in the model, allowing component-specific behavior at different stages of the diffusion process.

Sources: [distrifuser/models/base_model.py:27-31]()

## CUDA Graph Capture Process

The CUDA graph capture process in DistriFusion involves the following steps:

1. Clear the communication manager if it exists
2. For each required counter value:
   - Create a new CUDA graph object
   - Begin graph capture
   - Set the appropriate counter in the UNet model
   - Perform a forward pass with the static inputs
   - Store the output
   - End graph capture
3. Setup the captured graphs and their outputs in the UNet model

```mermaid
flowchart LR
    A["Initialize graph capture"] --> B["Clear communication manager"]
    B --> C["For each counter value"]
    C --> D["Create CUDAGraph"]
    D --> E["Begin graph capture"]
    E --> F["Set counter value in UNet"]
    F --> G["UNet forward pass"]
    G --> H["Store output"]
    H --> I["End graph capture"]
    I --> J{More counters?}
    J -->|Yes| C
    J -->|No| K["Setup graphs in UNet"]
```

Sources: [distrifuser/pipelines.py:158-165](), [distrifuser/pipelines.py:290-297]()

## Configuration and Usage

CUDA Graph optimization is controlled through the `use_cuda_graph` parameter in the `DistriConfig` class. When enabled, DistriFusion will capture and use CUDA graphs for UNet inference.

To enable CUDA Graph optimization:

```python
from distrifuser.utils import DistriConfig

config = DistriConfig(
    # ... other parameters ...
    use_cuda_graph=True
)
```

Sources: [distrifuser/pipelines.py:147](), [distrifuser/pipelines.py:279]()

## Performance Benefits

Enabling CUDA Graph optimization provides several performance benefits:

1. **Reduced CPU overhead**: By capturing the entire sequence of GPU operations as a graph, the CPU overhead for launching individual kernels is minimized.

2. **Improved scheduling**: The CUDA runtime can optimize the execution of the entire graph rather than individual kernels.

3. **Stable latency**: Reduces variability in execution time, providing more consistent performance.

```mermaid
graph TD
    subgraph "Operation"
        A["CPU"] --> B["Driver"]
        B --> C["GPU"]
    end
    
    subgraph "Without CUDA Graph"
        D["Launch Overhead"] --> E["Kernel Execution"]
        F["Launch Overhead"] --> G["Kernel Execution"]
        H["Launch Overhead"] --> I["Kernel Execution"]
    end
    
    subgraph "With CUDA Graph"
        J["One-time Launch Overhead"] --> K["Kernel Execution"]
        K --> L["Kernel Execution"]
        L --> M["Kernel Execution"]
    end
```

## Implementation Details

In the DistriFusion codebase, CUDA Graph support is implemented in the `prepare` method of both pipeline classes:

- `DistriSDXLPipeline.prepare()`: Handles CUDA Graph setup for SDXL models
- `DistriSDPipeline.prepare()`: Handles CUDA Graph setup for SD models

The implementation follows these key steps:

1. Static inputs are created for the UNet model based on empty prompts
2. A pre-run is performed to initialize the computation
3. If CUDA Graph optimization is enabled:
   - Different graphs are captured based on the parallelism strategy
   - Each graph corresponds to a specific counter value
   - The graphs and their outputs are stored in the UNet model

The UNet model's `setup_cuda_graph` method stores the captured graphs and their outputs for later use during inference.

Sources: [distrifuser/pipelines.py:60-168](), [distrifuser/pipelines.py:218-299](), [distrifuser/models/base_model.py:39-42]()

## Limitations and Considerations

When using CUDA Graph optimization in DistriFusion, consider the following:

1. **Static input shapes**: CUDA Graphs work best with static input shapes, which aligns with DistriFusion's fixed height and width configuration.

2. **Memory usage**: Capturing CUDA Graphs requires additional GPU memory to store the graph and its outputs.

3. **Debugging complexity**: When using CUDA Graphs, debugging becomes more challenging as the individual operations are captured as a single unit.

4. **Parallelism strategy compatibility**: Different parallelism strategies require different graph capturing approaches, as reflected in the varying counter values used for each strategy.

## Conclusion

CUDA Graph optimization is a powerful feature in DistriFusion that significantly reduces the CPU overhead associated with kernel launches during diffusion model inference. By capturing the execution graph of UNet forward passes and replaying them efficiently, DistriFusion achieves improved performance without sacrificing output quality.

The implementation is tightly integrated with DistriFusion's parallelism strategies, ensuring that the appropriate communication patterns are preserved while still benefiting from the reduced launch overhead provided by CUDA Graphs.

---

# Page: GroupNorm Synchronization Modes

# GroupNorm Synchronization Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



## Purpose and Overview

This document explains the different GroupNorm synchronization modes available in DistriFusion, their implementation details, and the trade-offs between them. These modes determine how GroupNorm statistics are computed and shared across multiple GPUs during distributed inference, which directly impacts both inference quality and performance.

For information about other performance optimizations like CUDA Graphs, see [CUDA Graph Optimization](#5.1).

## Why GroupNorm Synchronization Matters

GroupNorm normalization is a critical component in diffusion models that normalizes features across spatial dimensions and a small group of channels. When running inference across multiple GPUs with patch-based parallelism, each GPU processes a portion of the image. Without proper synchronization of GroupNorm statistics, visible seams can appear at patch boundaries, degrading image quality.

```mermaid
flowchart TD
    subgraph "GroupNorm Operation"
        Input["Input Features"] --> Split["Split into Groups"]
        Split --> ComputeStats["Compute μ,σ per Group"]
        ComputeStats --> Normalize["Normalize using μ,σ"]
        Normalize --> Scale["Scale and Shift"]
        Scale --> Output["Output Features"]
    end
    
    subgraph "Distributed Execution Challenge"
        GPU1["GPU 1 (Left Patch)"] --> Stats1["Local μ1,σ1"]
        GPU2["GPU 2 (Right Patch)"] --> Stats2["Local μ2,σ2"]
        Stats1 --> |"??"| GlobalStats["Global Statistics"]
        Stats2 --> |"??"| GlobalStats
        GlobalStats --> |"How to share?"| SyncQuestion["Synchronization<br>Strategy"]
    end
```

Sources: [scripts/generate_coco.py:24-33]()

## Available Synchronization Modes

DistriFusion supports six different GroupNorm synchronization modes, each with different trade-offs between accuracy and performance:

| Mode | Description | Accuracy | Performance |
|------|-------------|----------|-------------|
| `corrected_async_gn` | Asynchronous communication with correction mechanism (default) | High | High |
| `separate_gn` | Independent computation per GPU | Low | Highest |
| `stale_gn` | Uses previous step's statistics from other GPUs | Medium | High |
| `sync_gn` | Synchronous statistics computation | High | Medium |
| `full_sync` | Synchronous computation for all operations | Highest | Low |
| `no_sync` | No synchronization at all | Lowest | Highest |

Sources: [scripts/generate_coco.py:27-32]()

## Synchronization Mode Implementation

```mermaid
sequenceDiagram
    participant GPU1 as "GPU 1"
    participant GPU2 as "GPU 2"
    
    Note over GPU1, GPU2: corrected_async_gn (Default)
    GPU1->>GPU1: Compute local μ1,σ1
    GPU2->>GPU2: Compute local μ2,σ2
    par Asynchronous Communication
        GPU1-->>GPU2: Send μ1,σ1
        GPU2-->>GPU1: Send μ2,σ2
    end
    GPU1->>GPU1: Correct using μ2,σ2 from previous step
    GPU2->>GPU2: Correct using μ1,σ1 from previous step
    
    Note over GPU1, GPU2: sync_gn
    GPU1->>GPU1: Compute local μ1,σ1
    GPU2->>GPU2: Compute local μ2,σ2
    GPU1->>GPU2: Send μ1,σ1 (sync)
    GPU2->>GPU1: Send μ2,σ2 (sync)
    GPU1->>GPU1: Compute global statistics
    GPU2->>GPU2: Compute global statistics
    
    Note over GPU1, GPU2: no_sync / separate_gn
    GPU1->>GPU1: Compute & use local μ1,σ1
    GPU2->>GPU2: Compute & use local μ2,σ2
```

Sources: [scripts/generate_coco.py:27-32]()

## How Different Modes Work

### 1. Corrected Asynchronous GroupNorm (`corrected_async_gn`)

This is the default mode in DistriFusion, designed to balance accuracy and performance. It works by:

1. Computing local GroupNorm statistics on each GPU
2. Asynchronously sending these statistics to other GPUs
3. Using a correction mechanism to account for differences between local and global statistics
4. Hiding communication latency behind computation

This mode is part of DistriFusion's two-phase communication strategy, where initial steps use synchronous communication to establish global context, and subsequent steps use asynchronous communication.

### 2. Separate GroupNorm (`separate_gn`)

In this mode, each GPU computes GroupNorm independently using only its local statistics:

1. Each GPU calculates mean and variance for its own patch
2. No communication occurs between GPUs
3. Normalization is performed using only local statistics

This mode offers the highest performance but can lead to visible seams between patches due to inconsistent normalization.

### 3. Stale GroupNorm (`stale_gn`)

This mode uses statistics from previous steps to approximate global normalization:

1. Each GPU computes local statistics
2. Each GPU receives statistics from other GPUs computed in the previous step
3. These "stale" statistics are used to approximate global normalization

This provides a balance between performance and quality but may introduce temporal inconsistencies.

### 4. Synchronous GroupNorm (`sync_gn`)

In this mode, all GPUs synchronize to compute exact global statistics:

1. Each GPU computes local statistics
2. All GPUs synchronize and share their statistics
3. Each GPU computes identical global statistics
4. Normalization is performed using these global statistics

This provides high accuracy but introduces synchronization overhead.

### 5. Full Synchronization (`full_sync`)

This is the most conservative mode where all operations synchronize across GPUs:

1. Complete synchronization for all operations, not just GroupNorm
2. Ensures perfect consistency across GPUs
3. Significantly impacts performance due to frequent synchronization

### 6. No Synchronization (`no_sync`)

This mode completely disables synchronization:

1. No communication between GPUs for any operation
2. Maximum performance but poorest quality
3. Most likely to produce visible artifacts at patch boundaries

Sources: [scripts/generate_coco.py:27-32]()

## Code Integration with DistriFusion

```mermaid
classDiagram
    class DistriConfig {
        +mode: str
        +other configuration options
    }
    
    class DistriSDXLPipeline {
        +from_pretrained(DistriConfig)
    }
    
    class PatchParallelismCommManager {
        +manage communication
        +create_buffer()
        +clear()
    }
    
    class DistriUNetPP {
        +set_comm_manager()
        +forward()
    }
    
    DistriConfig --> DistriSDXLPipeline: configures
    DistriSDXLPipeline --> PatchParallelismCommManager: creates if needed
    PatchParallelismCommManager --> DistriUNetPP: manages communication
```

Sources: [distrifuser/pipelines.py:132-135](), [scripts/generate_coco.py:66-75]()

## How to Configure GroupNorm Synchronization

You can configure the GroupNorm synchronization mode when creating your `DistriConfig` object:

```python
from distrifuser.utils import DistriConfig
from distrifuser.pipelines import DistriSDXLPipeline

# Configure with specific sync mode
distri_config = DistriConfig(
    height=1024, 
    width=1024,
    mode="corrected_async_gn",  # Choose sync mode here
    warmup_steps=4
)

pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)
```

For command-line applications, you can specify the mode using the `--sync_mode` argument:

```bash
torchrun --nproc_per_node=2 scripts/generate_coco.py --sync_mode sync_gn
```

Sources: [scripts/sdxl_example.py:6-12](), [scripts/generate_coco.py:27-32]()

## Choosing the Right Synchronization Mode

```mermaid
flowchart TD
    Start["Choose Sync Mode"] --> Q1{"Priority?"}
    Q1 -->|"Best Quality"| Q2{"Performance<br>Constraints?"}
    Q1 -->|"Balanced"| A3["corrected_async_gn<br>(Default)"]
    Q1 -->|"Maximum Speed"| Q3{"Quality<br>Requirements?"}
    
    Q2 -->|"None"| A1["full_sync"]
    Q2 -->|"Some"| A2["sync_gn"]
    
    Q3 -->|"Minimal"| A4["separate_gn or<br>no_sync"]
    Q3 -->|"Moderate"| A5["stale_gn"]
    
    A1 --> Finish["Apply in DistriConfig"]
    A2 --> Finish
    A3 --> Finish
    A4 --> Finish
    A5 --> Finish
```

### Guidelines:

1. For most use cases, the default `corrected_async_gn` offers the best balance of quality and performance
2. When image quality is paramount and performance is less important, use `sync_gn` or `full_sync`
3. When maximum performance is required and some quality degradation is acceptable, use `separate_gn`
4. `stale_gn` can be a good compromise when `corrected_async_gn` has issues
5. The `no_sync` mode should only be used when benchmarking or in extreme performance-critical scenarios

Sources: [scripts/generate_coco.py:27-32](), [README.md:21-23]()

## Performance and Quality Implications

The choice of GroupNorm synchronization mode affects both inference speed and image quality:

- Higher synchronization leads to better quality but slower inference
- Less synchronization offers faster inference but may introduce artifacts
- The default `corrected_async_gn` mode is carefully designed to hide communication overhead behind computation while maintaining quality

As shown in the README, DistriFusion's approach with appropriate synchronization enables significant speedups (up to 6.1× on 8 GPUs for 3840×3840 images) without sacrificing image quality.

Sources: [README.md:21-23](), [README.md:26-30](), [README.md:33-37]()

## Summary

GroupNorm synchronization is a critical component in distributed diffusion model inference. DistriFusion offers multiple synchronization modes to balance quality and performance, with `corrected_async_gn` mode providing an optimized default that delivers high-quality images with excellent performance. By understanding and selecting the appropriate synchronization mode for your specific use case, you can achieve the best balance of image quality and generation speed.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/models/base_model.py](distrifuser/models/base_model.py)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



This document provides a comprehensive reference for DistriFusion's API, detailing the key classes, methods, and configurations available to developers integrating distributed diffusion model inference into their applications. The API is designed to enable efficient generation of high-resolution images across multiple GPUs with minimal code changes compared to standard diffusion pipelines.

For implementation details of specific parallelism strategies, see [Parallelism Strategies](#3). For usage examples, see [Quick Start Guide](#1.2).

## Core API Components

```mermaid
classDiagram
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +sync_mode: str
        +split_batch: bool
        +warmup_steps: int
        +use_cuda_graph: bool
        +split_scheme: str
        +do_classifier_free_guidance: bool
        +device: torch.device
        +rank: int
        +world_size: int
        +n_device_per_batch: int
    }
    
    class DistriSDXLPipeline {
        +pipeline: StableDiffusionXLPipeline
        +distri_config: DistriConfig
        +static_inputs: dict
        +from_pretrained()
        +prepare()
        +__call__()
        +set_progress_bar_config()
    }
    
    class DistriSDPipeline {
        +pipeline: StableDiffusionPipeline
        +distri_config: DistriConfig
        +static_inputs: dict
        +from_pretrained()
        +prepare()
        +__call__()
        +set_progress_bar_config()
    }
    
    class BaseModel {
        +model: nn.Module
        +distri_config: DistriConfig
        +comm_manager: PatchParallelismCommManager
        +counter: int
        +set_counter()
        +set_comm_manager()
        +setup_cuda_graph()
        +synchronize()
    }
    
    class PatchParallelismCommManager {
        +distri_config: DistriConfig
        +buffer: Tensor
        +handles: List
        +numel: int
        +create_buffer()
        +clear()
        +communicate()
    }
    
    DistriConfig <-- DistriSDXLPipeline : configures
    DistriConfig <-- DistriSDPipeline : configures
    DistriConfig <-- BaseModel : configures
    DistriConfig <-- PatchParallelismCommManager : configures
    BaseModel <-- DistriSDXLPipeline : uses
    BaseModel <-- DistriSDPipeline : uses
    PatchParallelismCommManager <-- BaseModel : manages communication
```

Sources: [distrifuser/pipelines.py:10-299](), [distrifuser/models/base_model.py:8-53]()

## DistriConfig API

The `DistriConfig` class is the central configuration component that controls all aspects of distributed execution.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `height` | int | 1024 | Height of the generated image in pixels |
| `width` | int | 1024 | Width of the generated image in pixels |
| `parallelism` | str | "patch" | Parallelism strategy: "patch", "tensor", or "naive_patch" |
| `sync_mode` | str | "corrected_async" | GroupNorm synchronization mode: "sync", "async", "corrected_async", or "no_sync" |
| `split_batch` | bool | True | Whether to split the batch for classifier-free guidance |
| `warmup_steps` | int | 4 | Number of additional warmup steps for patch parallelism |
| `use_cuda_graph` | bool | True | Whether to use CUDA graphs for performance optimization |
| `split_scheme` | str | "ver" | Patch splitting scheme: "ver" (vertical) or "hor" (horizontal) |

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `device` | torch.device | Current device (GPU) |
| `rank` | int | Rank of the current process in the distributed system |
| `world_size` | int | Total number of processes in the distributed system |
| `n_device_per_batch` | int | Number of devices used per batch |
| `do_classifier_free_guidance` | bool | Whether classifier-free guidance is enabled |

Sources: [distrifuser/utils.py]()

## Pipeline API

The pipelines are the main entry points for generating images with distributed diffusion models.

### DistriSDXLPipeline

Wrapper for `StableDiffusionXLPipeline` that enables distributed execution.

#### Methods

**`from_pretrained(distri_config, **kwargs)`**
- Static factory method that creates a distributed SDXL pipeline
- Parameters:
  - `distri_config`: `DistriConfig` object
  - `pretrained_model_name_or_path`: Path or name of the pretrained model (default: "stabilityai/stable-diffusion-xl-base-1.0")
  - `torch_dtype`: Torch data type (default: torch.float16)
  - Additional keyword arguments passed to HuggingFace's `from_pretrained` method
- Returns: `DistriSDXLPipeline` instance

**`__call__(prompt, **kwargs)`**
- Generates images from text prompts
- Parameters:
  - `prompt`: Text prompt for image generation
  - `generator`: Random number generator
  - Additional keyword arguments passed to HuggingFace's pipeline
- Returns: Object containing generated images

**`prepare(**kwargs)`**
- Prepares the pipeline for inference, setting up static inputs and CUDA graphs
- Called automatically during initialization

**`set_progress_bar_config(**kwargs)`**
- Configures the progress bar

### DistriSDPipeline

Wrapper for `StableDiffusionPipeline` that enables distributed execution. Has the same interface as `DistriSDXLPipeline`, but for regular Stable Diffusion models.

Sources: [distrifuser/pipelines.py:10-169](), [distrifuser/pipelines.py:170-299]()

## UNet Model API

The UNet models implement different parallelism strategies for distributed inference.

```mermaid
classDiagram
    class BaseModel {
        +model: nn.Module
        +distri_config: DistriConfig
        +comm_manager: PatchParallelismCommManager
        +counter: int
        +forward()
        +set_counter()
        +set_comm_manager()
        +setup_cuda_graph()
        +synchronize()
    }
    
    class DistriUNetPP {
        +model: UNet2DConditionModel
        +distri_config: DistriConfig
        +forward()
    }
    
    class DistriUNetTP {
        +model: UNet2DConditionModel
        +distri_config: DistriConfig
        +forward()
    }
    
    class NaivePatchUNet {
        +model: UNet2DConditionModel
        +distri_config: DistriConfig
        +forward()
    }
    
    BaseModel <|-- DistriUNetPP : extends
    BaseModel <|-- DistriUNetTP : extends
    BaseModel <|-- NaivePatchUNet : extends
```

### BaseModel

Abstract base class for all distributed UNet implementations.

#### Methods

**`forward(*args, **kwargs)`**
- Abstract method implemented by subclasses

**`set_counter(counter=0)`**
- Sets the step counter for the model and all its modules
- Parameters:
  - `counter`: Current inference step counter

**`set_comm_manager(comm_manager)`**
- Sets the communication manager for the model and all its modules
- Parameters:
  - `comm_manager`: `PatchParallelismCommManager` instance

**`setup_cuda_graph(static_outputs, cuda_graphs)`**
- Sets up CUDA graphs for optimized execution
- Parameters:
  - `static_outputs`: List of static output tensors
  - `cuda_graphs`: List of CUDA graph objects

**`synchronize()`**
- Synchronizes communication across devices by waiting for pending operations

### DistriUNetPP

Implementation of patch parallelism strategy.

#### Constructor Parameters

- `model`: Original `UNet2DConditionModel` instance
- `distri_config`: `DistriConfig` instance

#### Methods

**`forward(sample, timestep, **kwargs)`**
- Executes the UNet forward pass with patch parallelism
- Parameters similar to HuggingFace's UNet forward method

### DistriUNetTP

Implementation of tensor parallelism strategy.

#### Constructor Parameters and Methods

Same as `DistriUNetPP` but implements tensor parallelism instead.

### NaivePatchUNet

Implementation of naive patch approach for comparison.

#### Constructor Parameters and Methods

Same as `DistriUNetPP` but implements naive patch splitting without sophisticated boundary handling.

Sources: [distrifuser/models/base_model.py:8-53](), [distrifuser/models/distri_sdxl_unet_pp.py](), [distrifuser/models/distri_sdxl_unet_tp.py](), [distrifuser/models/naive_patch_sdxl.py]()

## Communication API

### PatchParallelismCommManager

Manages communication between different GPU devices during distributed inference.

#### Constructor Parameters

- `distri_config`: `DistriConfig` instance

#### Methods

**`create_buffer()`**
- Creates communication buffers for exchanging data between devices

**`clear()`**
- Clears communication handles and resets the state

**`communicate(tensor, src_rank, dst_rank, async_op=True)`**
- Sends a tensor from source rank to destination rank
- Parameters:
  - `tensor`: Tensor to be communicated
  - `src_rank`: Source rank
  - `dst_rank`: Destination rank
  - `async_op`: Whether to perform asynchronous communication

Sources: [distrifuser/utils.py]()

## Pipeline Execution Flow

The following diagram illustrates the execution flow when generating images with DistriFusion:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as DistriSDXLPipeline
    participant UNetModel as DistriUNet (PP/TP)
    participant CommMgr as PatchParallelismCommManager
    
    User->>Pipeline: from_pretrained(distri_config)
    activate Pipeline
    Pipeline->>UNetModel: Create UNet model
    Pipeline->>Pipeline: prepare()
    Pipeline-->>User: pipeline
    deactivate Pipeline
    
    User->>Pipeline: pipeline(prompt, generator)
    activate Pipeline
    Pipeline->>UNetModel: set_counter(0)
    Pipeline->>Pipeline: process prompt
    
    loop For each denoising step
        Pipeline->>UNetModel: forward(sample, timestep, ...)
        activate UNetModel
        
        alt First Step (counter == 0)
            UNetModel->>CommMgr: Synchronous communication
            CommMgr-->>UNetModel: Return synchronized data
        else Later Steps (counter > warmup_steps)
            UNetModel->>CommMgr: Asynchronous communication
            CommMgr-->>UNetModel: Return asynchronously
        end
        
        UNetModel-->>Pipeline: Return sample
        deactivate UNetModel
        
        Pipeline->>Pipeline: Update latents
    end
    
    Pipeline-->>User: Return generated image
    deactivate Pipeline
```

Sources: [distrifuser/pipelines.py:47-58](), [distrifuser/pipelines.py:60-168]()

## Integration with HuggingFace Diffusers

DistriFusion is designed to integrate seamlessly with HuggingFace's Diffusers library:

```mermaid
graph TD
    subgraph "HuggingFace Diffusers"
        SDXLPipeline["StableDiffusionXLPipeline"]
        SDPipeline["StableDiffusionPipeline"]
        UNet["UNet2DConditionModel"]
    end
    
    subgraph "DistriFusion"
        DistriConfig["DistriConfig"]
        DistriSDXL["DistriSDXLPipeline"]
        DistriSD["DistriSDPipeline"]
        DistriUNetPP["DistriUNetPP"]
        DistriUNetTP["DistriUNetTP"]
        NaiveUNet["NaivePatchUNet"]
        CommManager["PatchParallelismCommManager"]
    end
    
    SDXLPipeline --> DistriSDXL["wraps"]
    SDPipeline --> DistriSD["wraps"]
    UNet --> DistriUNetPP["wraps"]
    UNet --> DistriUNetTP["wraps"]
    UNet --> NaiveUNet["wraps"]
    
    DistriConfig --> DistriSDXL["configures"]
    DistriConfig --> DistriSD["configures"]
    DistriConfig --> DistriUNetPP["configures"]
    DistriConfig --> DistriUNetTP["configures"]
    DistriConfig --> NaiveUNet["configures"]
    DistriConfig --> CommManager["configures"]
    
    DistriUNetPP <--> CommManager["communicates"]
    NaiveUNet <--> CommManager["communicates"]
```

Sources: [distrifuser/pipelines.py:20-42](), [distrifuser/pipelines.py:180-200]()

## Example Usage

Below is a basic example of how to use the DistriFusion API to run Stable Diffusion XL with distributed inference:

```python
import torch
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Configure distributed execution
distri_config = DistriConfig(
    height=1024,
    width=1024,
    parallelism="patch",    # Options: "patch", "tensor", "naive_patch"
    sync_mode="corrected_async",  # Options: "sync", "async", "corrected_async", "no_sync"
    warmup_steps=4,
    use_cuda_graph=True
)

# Create the pipeline
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Only show progress bar on rank 0
pipeline.set_progress_bar_config(disable=distri_config.rank != 0)

# Generate the image
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]

# Save the image (only on rank 0)
if distri_config.rank == 0:
    image.save("output.png")
```

Sources: [README.md:76-101]()

---

# Page: DistriConfig API

# DistriConfig API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distrifuser/pipelines.py](distrifuser/pipelines.py)
- [scripts/generate_coco.py](scripts/generate_coco.py)
- [scripts/sdxl_example.py](scripts/sdxl_example.py)

</details>



This document provides a comprehensive reference for the `DistriConfig` class, which serves as the central configuration system for DistriFusion. This class controls all aspects of distributed inference including parallelism strategy, device configuration, and performance optimizations.

For information about the pipeline system that uses this configuration, see [Pipeline System](#2.1).

## Overview

The `DistriConfig` class defines how diffusion model inference is distributed across multiple GPUs. It controls image dimensions, parallelism strategy, communication modes, and performance optimizations. This configuration is passed to pipeline constructors to initialize distributed UNet models.

```mermaid
graph TD
    subgraph "DistriConfig Usage Flow"
        DC["DistriConfig"]
        Pipeline["DistriSDXLPipeline/DistriSDPipeline"]
        UNetModels["DistriUNetPP/DistriUNetTP/NaivePatchUNet"]
        Comm["PatchParallelismCommManager"]
        
        DC --> Pipeline
        Pipeline --> UNetModels
        UNetModels --> Comm
        DC --> Comm
    end
```

Sources: [distrifuser/pipelines.py:7](), [distrifuser/pipelines.py:11](), [distrifuser/pipelines.py:20-42](), [distrifuser/pipelines.py:134]()

## Constructor Parameters

The `DistriConfig` constructor accepts numerous parameters that control different aspects of distributed inference. Below is a table of the parameters, organized by category:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| **Image Dimensions** |
| `height` | int | - | Height of generated images (must be divisible by 8) |
| `width` | int | - | Width of generated images (must be divisible by 8) |
| **Parallelism Settings** |
| `parallelism` | str | "patch" | Parallelism strategy: "patch", "tensor", or "naive_patch" |
| `split_scheme` | str | "alternate" | For naive_patch: "row", "col", or "alternate" splitting |
| `split_batch` | bool | True | Whether to split batch for classifier-free guidance |
| **Synchronization** |
| `sync_mode` | str | "corrected_async_gn" | GroupNorm sync mode (see below for options) |
| `warmup_steps` | int | 4 | Number of synchronized warmup steps before switching to async |
| **Performance** |
| `use_cuda_graph` | bool | True | Whether to use CUDA graphs for optimization |
| **Guidance** |
| `do_classifier_free_guidance` | bool | True | Whether to use classifier-free guidance |

Sources: [distrifuser/utils.py]() (inferred from usage), [scripts/generate_coco.py:66-76](), [scripts/sdxl_example.py:6]()

### Synchronization Modes

The `sync_mode` parameter accepts the following values:

- `"separate_gn"`: Uses separate GroupNorm parameters for each device
- `"stale_gn"`: Uses stale statistics for GroupNorm
- `"corrected_async_gn"`: Corrects for asynchronous GroupNorm communication (default)
- `"sync_gn"`: Synchronizes GroupNorm statistics across devices
- `"full_sync"`: Full synchronization at every step
- `"no_sync"`: No synchronization between devices

Sources: [scripts/generate_coco.py:27-33]()

## DistriConfig and Pipeline Initialization

The following diagram shows how `DistriConfig` parameters influence the creation of distributed pipelines:

```mermaid
classDiagram
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +sync_mode: str
        +split_batch: bool
        +warmup_steps: int
        +use_cuda_graph: bool
        +split_scheme: str
        +rank: int
        +world_size: int
        +device: torch.device
        +n_device_per_batch: int
    }
    
    class DistriSDXLPipeline {
        +from_pretrained(distri_config)
        +prepare()
        +__call__(prompt, generator)
    }
    
    class UNetModels {
        +DistriUNetPP
        +DistriUNetTP
        +NaivePatchUNet
    }
    
    DistriSDXLPipeline ..> DistriConfig : uses
    UNetModels ..> DistriConfig : configured by
```

Sources: [distrifuser/pipelines.py:10-17](), [distrifuser/pipelines.py:20-42]()

## Parallelism Strategy Selection

The `parallelism` parameter in `DistriConfig` determines which distributed UNet implementation is used:

```mermaid
flowchart TD
    config["DistriConfig"]
    
    config -- "parallelism='patch'" --> PP["DistriUNetPP"]
    config -- "parallelism='tensor'" --> TP["DistriUNetTP"]
    config -- "parallelism='naive_patch'" --> NP["NaivePatchUNet"]
    
    PP --> Base["UNet2DConditionModel"]
    TP --> Base
    NP --> Base
```

Sources: [distrifuser/pipelines.py:30-37](), [distrifuser/pipelines.py:188-195]()

## Device Distribution Properties

`DistriConfig` manages information about distributed processing:

- `rank`: The rank of the current device (starting from 0)
- `world_size`: Total number of devices in the distributed setup
- `device`: The torch device for this rank
- `n_device_per_batch`: Number of devices used per batch

Sources: [scripts/generate_coco.py:94](), [scripts/generate_coco.py:101-104](), [scripts/generate_coco.py:118-130](), [scripts/sdxl_example.py:14-20]()

## Performance Optimization Configuration

`DistriConfig` controls several performance optimizations:

### CUDA Graph Support

When `use_cuda_graph` is `True`, the system captures CUDA graphs for efficient execution:

```mermaid
flowchart TD
    config["DistriConfig.use_cuda_graph=True"]
    config --> setup["Setup Phase"]
    setup --> counter["Determine counters based on parallelism"]
    counter --> graphs["Capture CUDA graphs for each counter"]
    graphs --> exec["Use graphs during execution"]
```

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:279-297]()

### Warmup Steps

The `warmup_steps` parameter controls the number of synchronized steps before switching to asynchronous execution in patch parallelism mode:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant UNet as "DistriUNetPP"
    
    User->>Pipeline: __call__(prompt)
    Pipeline->>UNet: set_counter(0)
    
    loop Warmup Steps (0 to warmup_steps)
        UNet->>UNet: Synchronous execution
    end
    
    loop Remaining Steps
        UNet->>UNet: Asynchronous execution
    end
    
    Pipeline->>User: Return generated image
```

Sources: [distrifuser/pipelines.py:57](), [distrifuser/pipelines.py:153-154]()

## Usage Examples

### Basic Usage

```python
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Minimal configuration
distri_config = DistriConfig(height=1024, width=1024, warmup_steps=4)

# Create pipeline with configuration
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)
```

Sources: [scripts/sdxl_example.py:6-12]()

### Advanced Configuration

```python
# Advanced configuration with custom parallelism and synchronization
distri_config = DistriConfig(
    height=1024,
    width=1024,
    do_classifier_free_guidance=True,
    split_batch=True,
    warmup_steps=4,
    mode="corrected_async_gn",
    use_cuda_graph=True,
    parallelism="patch",
    split_scheme="alternate",
)
```

Sources: [scripts/generate_coco.py:66-76]()

## Integration with Pipeline System

When a pipeline is created with a `DistriConfig`, the configuration influences several aspects of pipeline initialization and execution:

1. **UNet Model Creation**: The appropriate distributed UNet model is created based on `parallelism`
2. **Communication Buffer Setup**: For multi-device setups, communication buffers are created
3. **CUDA Graph Configuration**: CUDA graphs are captured if `use_cuda_graph` is `True`
4. **Execution Parameters**: Image dimensions and guidance settings are configured

Sources: [distrifuser/pipelines.py:44-58](), [distrifuser/pipelines.py:60-168](), [distrifuser/pipelines.py:205-299]()

## Related Components

For more information about:

- How the pipelines use this configuration, see [Pipeline API](#6.2)
- UNet model implementations that consume this configuration, see [UNet Model API](#6.3)
- Communication system used with this configuration, see [Communication System](#2.3)
- More details about parallelism strategies, see [Parallelism Strategies](#3)

---

# Page: Pipeline API

# Pipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



## Overview

The Pipeline API provides the main entry point for using DistriFusion to accelerate diffusion model inference across multiple GPUs. This API wraps Hugging Face's diffusion pipelines and implements the necessary distributed processing logic while maintaining a similar interface for ease of use.

For information about configuration options used by these pipelines, see [DistriConfig API](#6.1). For details on the UNet models used within these pipelines, see [UNet Model API](#6.3).

Sources: [distrifuser/pipelines.py:10-299]()

## Pipeline Classes

DistriFusion provides two main pipeline classes:

1. `DistriSDXLPipeline` - For Stable Diffusion XL models
2. `DistriSDPipeline` - For Stable Diffusion v1.4/v2.0 models

These classes share similar interfaces and implementation patterns but are tailored to their respective model architectures.

```mermaid
classDiagram
    class DistriSDXLPipeline {
        +pipeline: StableDiffusionXLPipeline
        +distri_config: DistriConfig
        +static_inputs: dict
        +__init__(pipeline, module_config)
        +from_pretrained(distri_config, **kwargs)
        +prepare()
        +__call__(*args, **kwargs)
        +set_progress_bar_config(**kwargs)
    }
    
    class DistriSDPipeline {
        +pipeline: StableDiffusionPipeline
        +distri_config: DistriConfig
        +static_inputs: dict
        +__init__(pipeline, module_config)
        +from_pretrained(distri_config, **kwargs)
        +prepare()
        +__call__(*args, **kwargs)
        +set_progress_bar_config(**kwargs)
    }
    
    class StableDiffusionXLPipeline {
        +unet: UNet2DConditionModel
    }
    
    class StableDiffusionPipeline {
        +unet: UNet2DConditionModel
    }
    
    class DistriConfig {
        +height: int
        +width: int
        +parallelism: str
        +sync_mode: str
        +warmup_steps: int
        +use_cuda_graph: bool
    }
    
    DistriSDXLPipeline o-- StableDiffusionXLPipeline : wraps
    DistriSDPipeline o-- StableDiffusionPipeline : wraps
    DistriSDXLPipeline o-- DistriConfig : configured by
    DistriSDPipeline o-- DistriConfig : configured by
```

Sources: [distrifuser/pipelines.py:10-13](), [distrifuser/pipelines.py:170-173]()

## Pipeline Initialization

### Factory Methods

Both pipeline classes provide a static `from_pretrained()` method that serves as the primary way to create a pipeline instance:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Config as "DistriConfig"
    participant Factory as "from_pretrained()"
    participant UNet as "UNet2DConditionModel"
    participant DistriUNet as "DistriUNet (PP/TP/Naive)"
    participant Pipeline as "SDXLPipeline/SDPipeline"
    participant DistriPipeline as "DistriSDXLPipeline/DistriSDPipeline"
    
    User->>Config: Create DistriConfig
    User->>Factory: Call from_pretrained()
    Factory->>UNet: Load base UNet model
    
    alt parallelism="patch"
        Factory->>DistriUNet: Create DistriUNetPP
    else parallelism="tensor"
        Factory->>DistriUNet: Create DistriUNetTP
    else parallelism="naive_patch"
        Factory->>DistriUNet: Create NaivePatchUNet
    end
    
    Factory->>Pipeline: Load base pipeline with distributed UNet
    Factory->>DistriPipeline: Create and return pipeline
```

Key parameters for `from_pretrained()`:

| Parameter | Type | Description |
|-----------|------|-------------|
| `distri_config` | `DistriConfig` | Configuration for distributed processing |
| `pretrained_model_name_or_path` | `str` | Model ID or path (default depends on pipeline type) |
| `torch_dtype` | `torch.dtype` | Precision to use (default: `torch.float16`) |
| `**kwargs` | `dict` | Additional arguments passed to the base pipeline |

Sources: [distrifuser/pipelines.py:19-42](), [distrifuser/pipelines.py:179-200]()

## Pipeline Methods

### 1. `prepare()`

The `prepare()` method initializes the pipeline for inference by:

1. Setting up static inputs for the UNet model
2. Creating communication buffers for distributed processing 
3. Pre-running the UNet to initialize internal state
4. Setting up CUDA graphs for performance optimization (if enabled)

```mermaid
flowchart TD
    subgraph "prepare()"
        A["Initialize static_inputs"] --> B["Encode empty prompt"]
        B --> C["Prepare latents"]
        C --> D["Set up added conditions (SDXL only)"]
        D --> E["Create communication buffers (if distributed)"]
        E --> F["Pre-run UNet"]
        
        F --> G{"use_cuda_graph?"}
        G -->|"Yes"| H["Create CUDA graphs for different steps"]
        G -->|"No"| I["Skip CUDA graph creation"]
        
        H --> J["Setup UNet cuda graphs"]
    end
```

Sources: [distrifuser/pipelines.py:61-167](), [distrifuser/pipelines.py:219-299]()

### 2. `__call__(*args, **kwargs)`

The `__call__` method provides the main inference interface, accepting the same arguments as the Hugging Face pipelines:

1. Validates that height and width are not manually specified (they come from DistriConfig)
2. Sets guidance scale to 1 if classifier-free guidance is disabled
3. Resets the UNet's internal counter
4. Calls the base pipeline with the height and width from the config

Sources: [distrifuser/pipelines.py:47-58](), [distrifuser/pipelines.py:205-216]()

### 3. `set_progress_bar_config(**kwargs)`

A utility method that passes progress bar configuration to the underlying pipeline.

Sources: [distrifuser/pipelines.py:44-45](), [distrifuser/pipelines.py:202-203]()

## Implementation Details

### UNet Model Selection

The pipeline classes automatically wrap the base UNet model with one of three distributed UNet implementations based on the parallelism strategy specified in the DistriConfig:

```mermaid
flowchart TD
    subgraph "UNet Model Selection"
        A["Load UNet2DConditionModel"] --> B{"parallelism?"}
        
        B -->|"patch"| C["DistriUNetPP"]
        B -->|"tensor"| D["DistriUNetTP"] 
        B -->|"naive_patch"| E["NaivePatchUNet"]
    end
    
    C --> F["Patch Parallelism"]
    D --> G["Tensor Parallelism"]
    E --> H["Naive Patch Approach"]
```

Sources: [distrifuser/pipelines.py:26-37](), [distrifuser/pipelines.py:184-195]()

### Communication Management

For distributed processing with multiple GPUs per batch, the pipeline creates a `PatchParallelismCommManager` to handle communication between devices:

```mermaid
sequenceDiagram
    participant Pipeline as "Pipeline"
    participant UNet as "Distributed UNet"
    participant CommManager as "PatchParallelismCommManager"
    
    Pipeline->>CommManager: Create manager
    Pipeline->>UNet: set_comm_manager()
    Pipeline->>UNet: Run UNet once to trace communication pattern
    Pipeline->>CommManager: create_buffer()
```

Sources: [distrifuser/pipelines.py:132-142](), [distrifuser/pipelines.py:263-273]()

### CUDA Graph Optimization

When enabled, the pipeline creates CUDA graphs for different steps of the inference process to reduce kernel launch overhead:

1. For naive patch: Creates graphs for counter=0 and counter=1
2. For patch parallelism: Creates graphs for initial step, first regular step, and second regular step
3. For tensor parallelism: Creates graph for counter=0 only

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:279-297]()

## Usage Example

Here's an example of how to use the DistriSDXLPipeline:

```python
import torch
from distrifuser.pipelines import DistriSDXLPipeline
from distrifuser.utils import DistriConfig

# Create configuration for distributed processing
distri_config = DistriConfig(
    height=1024,          # Output image height
    width=1024,           # Output image width
    warmup_steps=4,       # Steps with synchronous communication
    parallelism="patch"   # Parallelism strategy
)

# Create pipeline from pretrained model
pipeline = DistriSDXLPipeline.from_pretrained(
    distri_config=distri_config,
    pretrained_model_name_or_path="stabilityai/stable-diffusion-xl-base-1.0",
    variant="fp16",
    use_safetensors=True,
)

# Generate image
image = pipeline(
    prompt="Astronaut in a jungle, cold color palette, muted colors, detailed, 8k",
    generator=torch.Generator(device="cuda").manual_seed(233),
).images[0]
```

Sources: [README.md:80-101]()

## Execution Flow

When generating images, the pipeline follows this execution flow:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Pipeline as "DistriSDXLPipeline/DistriSDPipeline"
    participant UNet as "Distributed UNet"
    participant HFPipeline as "HF Pipeline"
    participant CommManager as "Communication Manager"
    
    User->>Pipeline: pipeline(prompt, ...)
    Pipeline->>UNet: set_counter(0)
    Pipeline->>HFPipeline: pipeline(height, width, prompt, ...)
    
    loop For each diffusion step
        HFPipeline->>UNet: unet(sample, timestep, ...)
        
        alt counter <= warmup_steps
            UNet->>CommManager: Synchronous communication
        else counter > warmup_steps
            UNet->>CommManager: Asynchronous communication
        end
        
        UNet->>HFPipeline: Return processed latents
    end
    
    HFPipeline->>Pipeline: Return generated images
    Pipeline->>User: Return images
```

Sources: [distrifuser/pipelines.py:47-58](), [README.md:21-23]()

## Key Differences Between Pipeline Types

While `DistriSDXLPipeline` and `DistriSDPipeline` share similar interfaces, there are some key differences:

| Feature | DistriSDXLPipeline | DistriSDPipeline |
|---------|-------------------|-----------------|
| Base Pipeline | `StableDiffusionXLPipeline` | `StableDiffusionPipeline` |
| Default Model | "stabilityai/stable-diffusion-xl-base-1.0" | "CompVis/stable-diffusion-v1-4" |
| Additional Embeddings | Handles `add_text_embeds` and `time_ids` | Not required |
| Prompt Encoding | Uses both text encoders | Uses single text encoder |

Sources: [distrifuser/pipelines.py:22-24](), [distrifuser/pipelines.py:182-183](), [distrifuser/pipelines.py:99-123]()

## Limitations and Considerations

When using the Pipeline API, keep these considerations in mind:

1. Height and width must be specified in the `DistriConfig`, not as parameters to the pipeline call
2. Height and width must be divisible by 8 (a requirement of diffusion models)
3. The `warmup_steps` parameter in `DistriConfig` significantly impacts both performance and quality
4. When using multiple GPUs, you must launch the script with `torchrun --nproc_per_node=$N_GPUS`

Sources: [distrifuser/pipelines.py:49-50](), [distrifuser/pipelines.py:71](), [README.md:106]()

---

# Page: UNet Model API

# UNet Model API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distrifuser/models/distri_sdxl_unet_pp.py](distrifuser/models/distri_sdxl_unet_pp.py)
- [distrifuser/models/distri_sdxl_unet_tp.py](distrifuser/models/distri_sdxl_unet_tp.py)
- [distrifuser/models/naive_patch_sdxl.py](distrifuser/models/naive_patch_sdxl.py)

</details>



This page documents the API for the three UNet model implementations that enable different parallelization strategies in DistriFusion. These model wrappers build upon the UNet2DConditionModel from the Diffusers library to enable distributed inference across multiple GPUs. For information about the pipeline API that uses these models, see [Pipeline API](#6.2).

## UNet Models Overview

DistriFusion provides three different UNet implementations corresponding to different parallelism strategies:

```mermaid
classDiagram
    class BaseModel {
        +model: UNet2DConditionModel
        +distri_config: DistriConfig
        +forward()
        +synchronize()
        +add_embedding
    }
    
    class DistriUNetPP {
        +model: UNet2DConditionModel
        +forward()
        +add_embedding
    }
    
    class DistriUNetTP {
        +model: UNet2DConditionModel
        +forward()
        +add_embedding
    }
    
    class NaivePatchUNet {
        +model: UNet2DConditionModel
        +forward()
        +add_embedding
    }
    
    BaseModel <|-- DistriUNetPP : "Patch Parallelism"
    BaseModel <|-- DistriUNetTP : "Tensor Parallelism"
    BaseModel <|-- NaivePatchUNet : "Naive Patch"
```

Sources: [distrifuser/models/distri_sdxl_unet_pp.py](distrifuser/models/distri_sdxl_unet_pp.py), [distrifuser/models/distri_sdxl_unet_tp.py](distrifuser/models/distri_sdxl_unet_tp.py), [distrifuser/models/naive_patch_sdxl.py](distrifuser/models/naive_patch_sdxl.py)

## Common Base Structure

All three UNet implementations inherit from a common `BaseModel` class that provides shared functionality:

- Wrapping the original `UNet2DConditionModel` from diffusers
- Managing distributed configuration via `DistriConfig`
- Handling CUDA graph functionality for performance optimization
- Providing synchronization methods across distributed workers

## UNet Implementations

### DistriUNetPP (Patch Parallelism)

The `DistriUNetPP` class implements patch parallelism by wrapping specific modules in the UNet with distributed variants:

```mermaid
graph TD
    subgraph "DistriUNetPP Module Wrapping"
        UNet["UNet2DConditionModel"]
        UNet --> |"Wrap"| C["Conv2d Layers"]
        UNet --> |"Wrap"| A["Attention Layers"]
        UNet --> |"Wrap"| GN["GroupNorm Layers"]
        
        C --> DCP["DistriConv2dPP"]
        A --> DSA["DistriSelfAttentionPP"]
        A --> DCA["DistriCrossAttentionPP"]
        GN --> DGN["DistriGroupNorm"]
    end
```

Sources: [distrifuser/models/distri_sdxl_unet_pp.py:15-42](distrifuser/models/distri_sdxl_unet_pp.py:15-42)

The constructor wraps convolutional layers (except 1x1 convs), attention modules, and group normalization layers with their distributed counterparts to enable patch parallelism. This approach splits the image spatially and handles communication between neighboring patches.

### DistriUNetTP (Tensor Parallelism)

The `DistriUNetTP` class implements tensor parallelism by wrapping different components:

```mermaid
graph TD
    subgraph "DistriUNetTP Module Wrapping"
        UNet["UNet2DConditionModel"]
        UNet --> |"Wrap"| A["Attention Modules"]
        UNet --> |"Wrap"| FF["FeedForward Modules"]
        UNet --> |"Wrap"| RB["ResnetBlock2D Modules"]
        UNet --> |"Wrap"| C["Selected Conv2d Layers"]
        
        A --> DAT["DistriAttentionTP"]
        FF --> DFF["DistriFeedForwardTP"]
        RB --> DRB["DistriResnetBlock2DTP"]
        C --> DCT["DistriConv2dTP"]
    end
```

Sources: [distrifuser/models/distri_sdxl_unet_tp.py:17-40](distrifuser/models/distri_sdxl_unet_tp.py:17-40)

This approach focuses on distributing the computations across devices by partitioning the feature dimensions rather than spatial dimensions.

### NaivePatchUNet (Naive Patch)

The `NaivePatchUNet` class implements a simpler patch-based approach without wrapping internal model components:

```mermaid
graph TD
    subgraph "NaivePatchUNet Operation"
        I["Input Image"]
        I --> S["Split Image"]
        S --> P1["Process Patch 1 (GPU 1)"]
        S --> P2["Process Patch 2 (GPU 2)"]
        S --> P3["..."]
        P1 --> M["Merge Results"]
        P2 --> M
        P3 --> M
        M --> O["Output Image"]
    end
```

Sources: [distrifuser/models/naive_patch_sdxl.py:10-14](distrifuser/models/naive_patch_sdxl.py:10-14)

This implementation simply splits the input image, processes each part separately, and merges the results. It supports different splitting schemes:
- Row-based splitting (`split_scheme="row"`)
- Column-based splitting (`split_scheme="col"`)
- Alternating splitting (`split_scheme="alternate"`)

## Forward Method API

All three UNet implementations share a common `forward` method signature:

```python
def forward(
    self,
    sample: torch.FloatTensor,
    timestep: torch.Tensor or float or int,
    encoder_hidden_states: torch.Tensor,
    class_labels: torch.Tensor or None = None,
    timestep_cond: torch.Tensor or None = None,
    attention_mask: torch.Tensor or None = None,
    cross_attention_kwargs: dict[str, any] or None = None,
    added_cond_kwargs: dict[str, torch.Tensor] or None = None,
    down_block_additional_residuals: tuple[torch.Tensor] or None = None,
    mid_block_additional_residual: torch.Tensor or None = None,
    down_intrablock_additional_residuals: tuple[torch.Tensor] or None = None,
    encoder_attention_mask: torch.Tensor or None = None,
    return_dict: bool = True,
    record: bool = False,
)
```

This method accepts the same parameters as the standard UNet2DConditionModel forward method, with two additional parameters:
- `return_dict`: Controls whether to return a dictionary or a tuple
- `record`: Used for CUDA graph recording

The forward method in all implementations handles:

1. Distributed processing based on the parallelism strategy
2. Batch splitting for classifier-free guidance
3. CUDA graph optimization
4. Synchronization between distributed workers

The method returns a `UNet2DConditionOutput` object if `return_dict=True`, otherwise it returns a tuple with the sample tensor.

Sources: 
- [distrifuser/models/distri_sdxl_unet_pp.py:44-210](distrifuser/models/distri_sdxl_unet_pp.py:44-210)
- [distrifuser/models/distri_sdxl_unet_tp.py:42-200](distrifuser/models/distri_sdxl_unet_tp.py:42-200)
- [distrifuser/models/naive_patch_sdxl.py:15-215](distrifuser/models/naive_patch_sdxl.py:15-215)

## Forward Method Flow

The following diagram illustrates the general flow of the forward method in the UNet models:

```mermaid
flowchart TD
    subgraph "forward()"
        Start([Start]) --> CheckCUDA{"Use CUDA Graph?"}
        CheckCUDA -- Yes --> ReplayCG["Replay CUDA Graph"]
        CheckCUDA -- No --> CheckWorldSize{"world_size == 1?"}
        
        CheckWorldSize -- Yes --> SingleGPU["Process on Single GPU"]
        CheckWorldSize -- No --> CheckBatchSplit{"split_batch == True?"}
        
        CheckBatchSplit -- Yes --> SplitBatch["Split Batch by Device"]
        CheckBatchSplit -- No --> ProcessSplit["Process on Split"]
        
        SplitBatch --> RunModel["Run UNet Model"]
        ProcessSplit --> RunModel
        SingleGPU --> RunModel
        
        RunModel --> GatherResults["Gather Results from All Devices"]
        ReplayCG --> FinalOutput["Return UNet Output"]
        GatherResults --> CheckRecord{"record == True?"}
        
        CheckRecord -- Yes --> RecordStatic["Record Static Inputs"]
        CheckRecord -- No --> FinalOutput
        RecordStatic --> FinalOutput
        
        FinalOutput --> End([End])
    end
```

Sources: 
- [distrifuser/models/distri_sdxl_unet_pp.py:44-210](distrifuser/models/distri_sdxl_unet_pp.py:44-210)
- [distrifuser/models/distri_sdxl_unet_tp.py:42-200](distrifuser/models/distri_sdxl_unet_tp.py:42-200)
- [distrifuser/models/naive_patch_sdxl.py:15-215](distrifuser/models/naive_patch_sdxl.py:15-215)

## Key Differences Between Implementations

The following table summarizes the key differences between the three UNet implementations:

| Feature | DistriUNetPP | DistriUNetTP | NaivePatchUNet |
|---------|-------------|-------------|---------------|
| Parallelism Strategy | Patch Parallelism | Tensor Parallelism | Naive Patch |
| Module Wrapping | Conv2d, Attention, GroupNorm | Attention, FeedForward, ResnetBlock2D, some Conv2d | None |
| Split Approach | Process full image with distributed modules | Split by feature dimension | Split image spatially |
| Communication | Between patches during processing | Between tensor parts | Only at result gathering |
| Boundary Handling | Special handling for patch boundaries | N/A | No special handling |
| Split Schemes | Fixed | Fixed | Row, Column, Alternate |

Sources: 
- [distrifuser/models/distri_sdxl_unet_pp.py](distrifuser/models/distri_sdxl_unet_pp.py)
- [distrifuser/models/distri_sdxl_unet_tp.py](distrifuser/models/distri_sdxl_unet_tp.py)
- [distrifuser/models/naive_patch_sdxl.py](distrifuser/models/naive_patch_sdxl.py)

## Common Properties and Methods

All UNet implementations provide the following common property:

### `add_embedding` Property

This property passes through to the underlying `UNet2DConditionModel`'s `add_embedding` method, which is used by the pipeline for time embedding.

```python
@property
def add_embedding(self):
    return self.model.add_embedding
```

Sources:
- [distrifuser/models/distri_sdxl_unet_pp.py:212-214](distrifuser/models/distri_sdxl_unet_pp.py:212-214)
- [distrifuser/models/distri_sdxl_unet_tp.py:202-204](distrifuser/models/distri_sdxl_unet_tp.py:202-204)
- [distrifuser/models/naive_patch_sdxl.py:217-219](distrifuser/models/naive_patch_sdxl.py:217-219)

## Usage in Pipeline Context

The UNet models are typically used within the DistriFusion pipelines, which select the appropriate implementation based on the parallelism strategy specified in the DistriConfig:

```mermaid
graph TD
    subgraph "Pipeline UNet Selection"
        Pipeline["DistriSDXLPipeline/DistriSDPipeline"]
        Config["DistriConfig"]
        
        Config -->|"parallelism='patch'"| PP["Create DistriUNetPP"]
        Config -->|"parallelism='tensor'"| TP["Create DistriUNetTP"]
        Config -->|"parallelism='naive_patch'"| NP["Create NaivePatchUNet"]
        
        PP --> Pipeline
        TP --> Pipeline
        NP --> Pipeline
    end
```

Sources: [distrifuser/models/distri_sdxl_unet_pp.py](distrifuser/models/distri_sdxl_unet_pp.py), [distrifuser/models/distri_sdxl_unet_tp.py](distrifuser/models/distri_sdxl_unet_tp.py), [distrifuser/models/naive_patch_sdxl.py](distrifuser/models/naive_patch_sdxl.py)