<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 6 Core Generation Models · fetched 2026-11-19 -->

# Core Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/__init__.py](wan/__init__.py)
- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This document provides detailed documentation of the core model implementations that form the foundation of Wan2.1's video generation capabilities. These models represent the primary generation engines that power all video creation tasks in the system.

For detailed usage guides of specific models, see sections [6.1](#6.1) through [6.4](#6.4). For information about user interfaces that utilize these models, see [User Interfaces](#5). For architectural overview of how these models fit into the broader system, see [Architecture](#2).

## Model Class Implementation Overview

The core generation models are implemented as Python classes in the `wan` package, each specializing in different video generation tasks. All models share common architectural components including the diffusion transformer backbone (`WanModel`), 3D causal VAE (`WanVAE`), and text encoding capabilities (`T5EncoderModel`).

## Core Model Classes and Architecture

The core generation models in Wan2.1 are implemented as distinct classes, each specializing in different types of video generation tasks. All models share common architectural components but differ in their input processing and conditioning mechanisms.

```mermaid
graph TD
    subgraph "Core Model Classes"
        WanT2V["WanT2V<br/>wan/text2video.py"]
        WanI2V["WanI2V<br/>wan/image2video.py"]
        WanFLF2V["WanFLF2V<br/>wan/first_last_frame2video.py"]
        WanVace["WanVace<br/>wan/vace.py"]
        WanVaceMP["WanVaceMP<br/>wan/vace.py"]
    end
    
    subgraph "Shared Components"
        T5EncoderModel["T5EncoderModel<br/>wan/modules/t5.py"]
        CLIPModel["CLIPModel<br/>wan/modules/clip.py"]
        WanVAE["WanVAE<br/>wan/modules/vae.py"]
        WanModel["WanModel<br/>wan/modules/model.py"]
    end
    
    subgraph "Input Processing"
        TextPrompt["Text Prompts"]
        ImageInput["Image Files"]
        FramePair["First & Last Frames"]
        VideoInput["Source Videos"]
    end
    
    TextPrompt --> WanT2V
    TextPrompt --> WanI2V
    TextPrompt --> WanFLF2V
    TextPrompt --> WanVace
    TextPrompt --> WanVaceMP
    
    ImageInput --> WanI2V
    FramePair --> WanFLF2V
    VideoInput --> WanVace
    VideoInput --> WanVaceMP
    
    WanT2V --> T5EncoderModel
    WanI2V --> T5EncoderModel
    WanFLF2V --> T5EncoderModel
    WanVace --> T5EncoderModel
    WanVaceMP --> T5EncoderModel
    
    WanI2V --> CLIPModel
    WanFLF2V --> CLIPModel
    
    WanT2V --> WanVAE
    WanI2V --> WanVAE
    WanFLF2V --> WanVAE
    WanVace --> WanVAE
    WanVaceMP --> WanVAE
    
    WanT2V --> WanModel
    WanI2V --> WanModel
    WanFLF2V --> WanModel
    WanVace --> WanModel
    WanVaceMP --> WanModel
```

**Sources:** [wan/__init__.py:1-6](), [wan/text2video.py:18-87]()

## Model Import Structure

The core generation models are exposed through the main `wan` package namespace, providing a clean API for importing and instantiating the different model types.

```mermaid
graph LR
    subgraph "wan Package Structure"
        WanInit["wan/__init__.py"]
        T2VModule["wan/text2video.py"]
        I2VModule["wan/image2video.py"]
        FLF2VModule["wan/first_last_frame2video.py"]
        VaceModule["wan/vace.py"]
    end
    
    subgraph "Exported Classes"
        WanT2VClass["WanT2V"]
        WanI2VClass["WanI2V"]
        WanFLF2VClass["WanFLF2V"]
        WanVaceClass["WanVace"]
        WanVaceMPClass["WanVaceMP"]
    end
    
    subgraph "Supporting Modules"
        ConfigsModule["wan.configs"]
        DistributedModule["wan.distributed"]
        ModulesPackage["wan.modules"]
    end
    
    WanInit --> WanT2VClass
    WanInit --> WanI2VClass
    WanInit --> WanFLF2VClass
    WanInit --> WanVaceClass
    WanInit --> WanVaceMPClass
    
    T2VModule --> WanT2VClass
    I2VModule --> WanI2VClass
    FLF2VModule --> WanFLF2VClass
    VaceModule --> WanVaceClass
    VaceModule --> WanVaceMPClass
    
    WanInit --> ConfigsModule
    WanInit --> DistributedModule
    WanInit --> ModulesPackage
```

**Sources:** [wan/__init__.py:1-6]()

## Model Initialization Architecture

All core models follow a consistent initialization pattern with support for distributed computing features including FSDP sharding and USP (Unified Sequence Parallelism).

```mermaid
graph TD
    subgraph "Model Initialization Process"
        ConfigLoad["config: EasyDict"]
        CheckpointDir["checkpoint_dir: str"]
        DeviceSetup["device_id: int"]
        DistributedFlags["t5_fsdp, dit_fsdp, use_usp: bool"]
    end
    
    subgraph "Component Initialization"
        T5Init["T5EncoderModel.__init__()"]
        VAEInit["WanVAE.__init__()"]
        ModelInit["WanModel.from_pretrained()"]
        ShardInit["shard_model() if FSDP enabled"]
    end
    
    subgraph "Distributed Features"
        FSDPShard["FSDP Parameter Sharding"]
        USPParallel["USP Sequence Parallelism"]
        MultiGPU["Multi-GPU Support"]
    end
    
    ConfigLoad --> T5Init
    CheckpointDir --> T5Init
    CheckpointDir --> VAEInit
    CheckpointDir --> ModelInit
    DeviceSetup --> T5Init
    DeviceSetup --> VAEInit
    DeviceSetup --> ModelInit
    
    DistributedFlags --> FSDPShard
    DistributedFlags --> USPParallel
    FSDPShard --> ShardInit
    USPParallel --> MultiGPU
    
    T5Init --> ShardInit
    ModelInit --> ShardInit
```

**Sources:** [wan/text2video.py:31-111](), [wan/distributed/fsdp.py:12-34]()

## Model Specialization Overview

Each core model class is designed for specific video generation scenarios, with tailored input processing and conditioning mechanisms:

| Model Class | Primary Use Case | Input Requirements | Output Format |
|-------------|------------------|-------------------|---------------|
| `WanT2V` | Text-to-Video Generation | Text prompts only | Video sequences from noise |
| `WanI2V` | Image-to-Video Generation | Text prompts + input images | Video sequences extending from images |
| `WanFLF2V` | Frame Interpolation | Text prompts + first/last frames | Video sequences between keyframes |
| `WanVace` | Video Editing (Single Process) | Text prompts + source videos | Modified video sequences |
| `WanVaceMP` | Video Editing (Multi-Process) | Text prompts + source videos | Modified video sequences (parallel processing) |

**Sources:** [wan/__init__.py:1-6]()

## Generation Pipeline Architecture

The core generation models implement a sophisticated diffusion-based video generation pipeline with distributed computing support and advanced sampling techniques.

```mermaid
graph TD
    subgraph "Generation Pipeline"
        InputPrompt["input_prompt: str"]
        Parameters["size, frame_num, shift, guide_scale"]
        TextEncoding["text_encoder.encode()"]
        NoiseInit["torch.randn() with seed"]
        DiffusionLoop["Diffusion Sampling Loop"]
        VAEDecode["vae.decode()"]
        OutputVideo["Generated Video Tensor"]
    end
    
    subgraph "Sampling Components"
        Schedulers["FlowUniPCMultistepScheduler<br/>FlowDPMSolverMultistepScheduler"]
        NoisePredictor["model.forward()"]
        CFGuidance["Classifier-Free Guidance"]
        StepUpdate["scheduler.step()"]
    end
    
    subgraph "Distributed Features"
        ModelOffload["CPU Offloading"]
        FSDPSync["FSDP Synchronization"]
        USPSplit["USP Sequence Splitting"]
    end
    
    InputPrompt --> TextEncoding
    Parameters --> NoiseInit
    TextEncoding --> DiffusionLoop
    NoiseInit --> DiffusionLoop
    
    DiffusionLoop --> Schedulers
    DiffusionLoop --> NoisePredictor
    NoisePredictor --> CFGuidance
    CFGuidance --> StepUpdate
    StepUpdate --> DiffusionLoop
    
    DiffusionLoop --> VAEDecode
    VAEDecode --> OutputVideo
    
    ModelOffload --> NoisePredictor
    FSDPSync --> NoisePredictor
    USPSplit --> NoisePredictor
```

**Sources:** [wan/text2video.py:114-271](), [wan/text2video.py:21-26]()

## Distributed Computing Integration

The core models support advanced distributed computing features for efficient multi-GPU inference and training.

```mermaid
graph TD
    subgraph "FSDP Sharding"
        FSDPConfig["shard_model()"]
        ParameterSharding["Parameter Sharding"]
        AutoWrapPolicy["lambda_auto_wrap_policy"]
        MixedPrecision["Mixed Precision Support"]
    end
    
    subgraph "USP Sequence Parallelism"
        USPInit["use_usp=True"]
        SequenceParallel["get_sequence_parallel_world_size()"]
        AttentionForward["usp_attn_forward()"]
        DiTForward["usp_dit_forward()"]
    end
    
    subgraph "Memory Management"
        CPUOffload["CPU Offloading"]
        ModelFree["free_model()"]
        CacheEmpty["torch.cuda.empty_cache()"]
        GarbageCollect["gc.collect()"]
    end
    
    FSDPConfig --> ParameterSharding
    FSDPConfig --> AutoWrapPolicy
    FSDPConfig --> MixedPrecision
    
    USPInit --> SequenceParallel
    SequenceParallel --> AttentionForward
    SequenceParallel --> DiTForward
    
    CPUOffload --> ModelFree
    ModelFree --> CacheEmpty
    CacheEmpty --> GarbageCollect
```

**Sources:** [wan/distributed/fsdp.py:12-43](), [wan/text2video.py:90-103](), [wan/text2video.py:257-267]()

## Shared Component Architecture

All core generation models rely on a common set of architectural components that handle different aspects of the video generation pipeline. These shared components ensure consistency across different model types while allowing for specialization.

The primary shared components include:
- **T5EncoderModel**: Handles text encoding for all models that accept text prompts
- **CLIPModel**: Provides visual feature extraction for image-conditioned models
- **Wan-VAE**: Manages the latent space encoding/decoding for all video generation
- **Video Diffusion DiT**: Serves as the transformer backbone for the diffusion process

This shared architecture enables efficient resource utilization and consistent behavior across different generation tasks while maintaining the flexibility for model-specific customizations and optimizations.

**Sources:** [wan/__init__.py:1-6]()

---

