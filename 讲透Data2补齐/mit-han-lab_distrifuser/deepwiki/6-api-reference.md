<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/distrifuser · page 6 API Reference · fetched 2026-11-22 -->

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

