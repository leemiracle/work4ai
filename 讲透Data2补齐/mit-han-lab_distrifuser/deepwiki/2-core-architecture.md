<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/distrifuser · page 2 Core Architecture · fetched 2026-11-22 -->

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

