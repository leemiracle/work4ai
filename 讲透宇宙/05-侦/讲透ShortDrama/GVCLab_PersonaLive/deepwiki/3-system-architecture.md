<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 3 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- src/wrapper.py

</details>



This document provides a comprehensive overview of PersonaLive's technical architecture, design principles, and major system components. It explains how the various subsystems interact to enable real-time, streamable, infinite-length portrait animation within a ~12GB VRAM budget.

For detailed information about specific subsystems:
- Model component details: see [Model Components](#3.2)
- Temporal processing mechanisms: see [Temporal Processing](#3.3)
- Motion and pose guidance systems: see [Motion and Pose Guidance](#3.4)
- Inference mode implementations: see [Inference Modes](#4)
- Web interface architecture: see [Web Interface](#5)

## Design Principles

PersonaLive implements a layered architecture designed around three core principles:

1. **Dual-Mode Operation**: Support both offline batch processing and online real-time streaming through unified model components with mode-specific pipelines
2. **Progressive Optimization**: Enable users to start quickly with PyTorch models and optionally convert to TensorRT for ~2x speedup
3. **Memory Efficiency**: Maintain ~12GB VRAM budget through streaming generation strategies, temporal windowing, and efficient attention mechanisms

## System Layers

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        CLI["inference_offline.py<br/>Command-Line Interface"]
        WebUI["inference_online.py<br/>FastAPI + Svelte WebUI"]
    end
    
    subgraph "Layer 2: Pipeline Orchestration"
        OfflinePipe["Pose2VideoPipeline<br/>src/pipelines/pipeline_pose2video.py"]
        OnlinePipe["Pipeline (vid2vid)<br/>webcam/vid2vid.py / vid2vid_trt.py"]
    end
    
    subgraph "Layer 3: Model Wrapper"
        Wrapper["PersonaLive<br/>src/wrapper.py"]
        WrapperTRT["PersonaLiveTRT<br/>src/wrapper_trt.py"]
    end
    
    subgraph "Layer 4: Neural Network Components"
        VAE["AutoencoderKL<br/>diffusers.AutoencoderKL"]
        RefUNet["UNet2DConditionModel<br/>src/models/unet_2d_condition.py"]
        DenUNet["UNet3DConditionModel<br/>src/models/unet_3d.py"]
        MotEnc["MotEncoder<br/>src/models/motion_encoder/encoder.py"]
        PoseGuide["PoseGuider<br/>src/models/pose_guider.py"]
        MotExt["MotionExtractor<br/>src/liveportrait/motion_extractor.py"]
        CLIP["CLIPVisionModelWithProjection<br/>transformers"]
    end
    
    subgraph "Layer 5: Control Mechanisms"
        RefAttn["ReferenceAttentionControl<br/>src/models/mutual_self_attention.py"]
        Scheduler["DDIMScheduler<br/>src/scheduler/scheduler_ddim.py"]
    end
    
    CLI --> OfflinePipe
    WebUI --> OnlinePipe
    
    OfflinePipe --> Wrapper
    OnlinePipe --> Wrapper
    OnlinePipe --> WrapperTRT
    
    Wrapper --> VAE
    Wrapper --> RefUNet
    Wrapper --> DenUNet
    Wrapper --> MotEnc
    Wrapper --> PoseGuide
    Wrapper --> MotExt
    Wrapper --> CLIP
    Wrapper --> RefAttn
    Wrapper --> Scheduler
    
    WrapperTRT --> VAE
    WrapperTRT --> MotEnc
    WrapperTRT --> PoseGuide
    WrapperTRT --> MotExt
    WrapperTRT --> CLIP
    WrapperTRT --> RefAttn
    WrapperTRT --> Scheduler
```

**Layered Architecture Overview**

Sources: [README.md:33-158](), [src/wrapper.py:1-406]()

## Core Processing Flow

The following diagram shows the data flow through the system with actual class and method names:

```mermaid
graph TB
    RefImg["Reference Image<br/>(PIL.Image)"]
    DrivingFrame["Driving Frame<br/>(torch.Tensor)"]
    
    subgraph "PersonaLive.fuse_reference()"
        ClipProc["CLIPImageProcessor<br/>.preprocess()"]
        VaeProc["VaeImageProcessor<br/>.preprocess()"]
        ClipEnc["image_encoder<br/>CLIPVisionModelWithProjection"]
        VaeEnc["vae.encode()"]
        RefUNet["reference_unet<br/>UNet2DConditionModel"]
        WriterCtl["reference_control_writer<br/>ReferenceAttentionControl"]
    end
    
    subgraph "PersonaLive.process_input()"
        MotExtract["pose_encoder.interpolate_kps_online()<br/>or pose_encoder.get_kps()"]
        DrawKP["draw_keypoints()<br/>src/utils/util.py"]
        CropFace["crop_face_tensor()"]
        MotEncode["motion_encoder<br/>MotEncoder"]
        PoseGuide["pose_guider<br/>PoseGuider"]
        
        subgraph "Denoising Loop"
            DenUNet["denoising_unet<br/>UNet3DConditionModel"]
            ReaderCtl["reference_control_reader<br/>ReferenceAttentionControl"]
            Sched["scheduler.step()<br/>DDIMScheduler"]
        end
        
        VaeDec["vae.decode()"]
    end
    
    subgraph "State Management"
        MotionBank["motion_bank<br/>torch.Tensor"]
        LatentsPile["latents_pile<br/>deque"]
        PosePile["pose_pile<br/>deque"]
        MotionPile["motion_pile<br/>deque"]
        CalcDis["calculate_dis()<br/>Distance threshold check"]
    end
    
    RefImg --> ClipProc
    RefImg --> VaeProc
    ClipProc --> ClipEnc
    VaeProc --> VaeEnc
    ClipEnc --> RefUNet
    VaeEnc --> RefUNet
    RefUNet --> WriterCtl
    WriterCtl --> ReaderCtl
    
    DrivingFrame --> MotExtract
    DrivingFrame --> CropFace
    MotExtract --> DrawKP
    DrawKP --> PoseGuide
    CropFace --> MotEncode
    MotEncode --> MotionPile
    MotEncode --> MotionBank
    PoseGuide --> PosePile
    
    MotionPile --> DenUNet
    PosePile --> DenUNet
    ReaderCtl --> DenUNet
    LatentsPile --> DenUNet
    DenUNet --> Sched
    Sched --> LatentsPile
    Sched --> VaeDec
    
    MotionBank --> CalcDis
    MotionPile --> CalcDis
    CalcDis -->|"threshold > 17.0"| WriterCtl
    
    VaeDec --> Output["Output Frame<br/>(numpy.ndarray)"]
```

**Main Processing Pipeline with Code Entities**

Sources: [src/wrapper.py:29-406]()

## Dual Inference Modes

PersonaLive supports two distinct operational modes, each with its own pipeline implementation:

### Offline Mode

| Aspect | Implementation |
|--------|----------------|
| Entry Point | `inference_offline.py` |
| Pipeline Class | `Pose2VideoPipeline` or `Pose2VideoPipeline_Stream` |
| Configuration | `configs/personalive_offline.yaml` |
| Input | Pre-recorded video files |
| Output | Fixed or infinite-length video files |
| VRAM Strategy | Full or streaming (controlled by `stream_gen` parameter) |

The offline mode uses the `Pose2VideoPipeline` class located in [src/pipelines/pipeline_pose2video.py](), which orchestrates batch video generation. When `stream_gen=True`, it employs a streaming strategy that processes video in chunks to reduce peak memory usage.

### Online Mode

| Aspect | Implementation |
|--------|----------------|
| Entry Point | `inference_online.py` |
| Pipeline Class | `Pipeline` (in `webcam/vid2vid.py` or `webcam/vid2vid_trt.py`) |
| Configuration | `configs/personalive_online.yaml` |
| Input | Real-time webcam stream via WebSocket |
| Output | WebSocket stream to browser |
| Processing | Multiprocess architecture with input/output queues |

The online mode implements a sophisticated multiprocess architecture where frame generation runs in an isolated daemon process (`generate_process`) to prevent blocking the FastAPI server. Communication occurs through multiprocessing queues.

Sources: [README.md:96-158](), [inference_offline.py](), [inference_online.py]()

## Model Component Integration

The `PersonaLive` class in [src/wrapper.py:29-406]() serves as the central integration point for all model components. It manages:

### Component Initialization

The initialization sequence in `PersonaLive.__init__()` loads models in the following order:

1. **PoseGuider** [src/wrapper.py:55-58](): Converts 3D keypoints to pose conditioning features
2. **MotEncoder** [src/wrapper.py:60-63](): Encodes facial motion patches
3. **MotionExtractor** [src/wrapper.py:65-68](): Extracts 3D keypoints from images (21 keypoints)
4. **UNet3DConditionModel** [src/wrapper.py:70-75](): Main denoising U-Net for video generation
5. **UNet2DConditionModel** [src/wrapper.py:77-83](): Reference U-Net for spatial feature extraction
6. **AutoencoderKL** [src/wrapper.py:112-114](): VAE for latent space encoding/decoding
7. **CLIPVisionModelWithProjection** [src/wrapper.py:115-117](): Image semantic feature extraction

### State Management

The system maintains several stateful components through deques and tensors:

```python
# From src/wrapper.py:145-154
self.motion_bank = None          # Stores reference motion features
self.latents_pile = deque([])    # Rolling window of latent states
self.pose_pile = deque([])       # Rolling window of pose features
self.motion_pile = deque([])     # Rolling window of motion features
```

These structures implement a sliding window mechanism that enables infinite-length generation. See [Temporal Processing](#3.3) for details.

Sources: [src/wrapper.py:29-154]()

## Reference Fusion Mechanism

```mermaid
graph LR
    RefImage["Reference Image"]
    
    subgraph "Feature Extraction"
        CLIP["CLIP Encoder<br/>image_encoder"]
        VAE["VAE Encoder<br/>vae.encode()"]
    end
    
    subgraph "Attention Control Setup"
        RefUNet["Reference UNet<br/>reference_unet()"]
        Writer["Writer Control<br/>reference_control_writer"]
        Reader["Reader Control<br/>reference_control_reader"]
    end
    
    RefImage --> CLIP
    RefImage --> VAE
    
    CLIP --> ClipEmbed["encoder_hidden_states<br/>(1, 1, 768)"]
    VAE --> Latents["ref_image_latents<br/>(1, 4, H/8, W/8)"]
    
    ClipEmbed --> RefUNet
    Latents --> RefUNet
    RefUNet --> Writer
    Writer -->|"update()"| Reader
    
    Reader -->|"cached features"| DenUNet["Denoising UNet<br/>denoising_unet"]
```

**Reference Fusion Process**

The `fuse_reference()` method [src/wrapper.py:170-210]() implements a one-time setup process that extracts and caches features from the reference portrait. This process:

1. Encodes semantic features via CLIP into `encoder_hidden_states`
2. Encodes spatial features via VAE into latent space
3. Passes features through `reference_unet` to populate attention caches
4. Transfers cached key-value pairs from `reference_control_writer` to `reference_control_reader` via the `update()` method

The cached features are then used by the denoising U-Net during frame generation without re-processing the reference image.

Sources: [src/wrapper.py:170-210](), [src/models/mutual_self_attention.py]()

## Optimization Strategies

PersonaLive supports three acceleration modes with different performance characteristics:

| Mode | Implementation | Speed | Memory | Setup Time |
|------|----------------|-------|--------|------------|
| Standard | PyTorch native | Baseline | 12GB | ~5 min |
| xformers | Memory-efficient attention | ~1.2x | 10GB | ~5 min |
| TensorRT | Optimized inference | ~2x | 12GB | ~25 min |

### TensorRT Conversion

The TensorRT optimization path is implemented in [torch2trt.py]() and creates optimized engines for the UNet components:

1. Export PyTorch models to ONNX format [torch2trt.py]()
2. Optimize ONNX graphs (constant folding, operator fusion)
3. Build TensorRT engines targeting specific GPU architecture
4. Save engines to `pretrained_weights/tensorrt/unet_work.engine`

The `PersonaLiveTRT` class in [src/wrapper_trt.py]() replaces the PyTorch denoising U-Net with the TensorRT engine while keeping other components (VAE, motion encoder, pose guider) in PyTorch for flexibility.

### Memory-Efficient Attention

The xformers acceleration is enabled via [src/wrapper.py:156-158]():

```python
def enable_xformers_memory_efficient_attention(self):
    self.reference_unet.enable_xformers_memory_efficient_attention()
    self.denoising_unet.enable_xformers_memory_efficient_attention()
```

This reduces memory consumption during self-attention computation by using block-sparse attention patterns.

Sources: [torch2trt.py](), [src/wrapper_trt.py](), [src/wrapper.py:156-158](), [README.md:125-148]()

## Multiprocess Architecture

```mermaid
graph TB
    subgraph "Main Process"
        FastAPI["FastAPI Server<br/>inference_online.py"]
        ConnMgr["ConnectionManager<br/>Per-user queues"]
        PredLoop["prediction_loop()<br/>Background thread"]
    end
    
    subgraph "Worker Process (Daemon)"
        GenProc["generate_process()<br/>webcam/vid2vid.py"]
        PLModel["PersonaLive or<br/>PersonaLiveTRT"]
        
        InputQ["input_queue<br/>multiprocessing.Queue"]
        OutputQ["output_queue<br/>multiprocessing.Queue"]
        Events["Control Events<br/>reference_fuse_event<br/>reset_event<br/>exit_event"]
    end
    
    FastAPI --> ConnMgr
    ConnMgr --> PredLoop
    PredLoop -->|"put frames"| InputQ
    
    InputQ --> GenProc
    GenProc --> PLModel
    PLModel --> OutputQ
    
    OutputQ -->|"get frames"| PredLoop
    PredLoop --> ConnMgr
    ConnMgr --> FastAPI
    
    FastAPI -->|"control signals"| Events
    Events --> GenProc
```

**Online Inference Multiprocess Design**

The online inference system uses process isolation to ensure that heavy GPU computation doesn't block the FastAPI server's event loop. The architecture consists of:

- **Main Process**: Handles WebSocket connections, HTTP endpoints, and frame distribution
- **Worker Process**: Runs the PersonaLive model in a daemon process that terminates automatically when the main process exits
- **Communication**: Multiprocessing queues for frame data and events for control signals

Each user gets dedicated input/output queues managed by the `ConnectionManager` class. The `prediction_loop()` function runs in a background thread and continuously transfers frames between WebSocket connections and the worker process.

Sources: [inference_online.py](), [webcam/vid2vid.py](), [webcam/vid2vid_trt.py]()

## Configuration System

PersonaLive uses OmegaConf for hierarchical configuration management:

```mermaid
graph TB
    subgraph "Configuration Files"
        OfflineYAML["personalive_offline.yaml<br/>configs/"]
        OnlineYAML["personalive_online.yaml<br/>configs/"]
        InferYAML["inference_config.yaml<br/>configs/"]
    end
    
    subgraph "Configuration Loading"
        OmegaConf["OmegaConf.load()"]
        Merge["Config merging"]
    end
    
    subgraph "Usage"
        Pipeline["Pipeline Classes"]
        Wrapper["PersonaLive Wrapper"]
        Models["Model Components"]
    end
    
    OfflineYAML --> OmegaConf
    OnlineYAML --> OmegaConf
    InferYAML --> OmegaConf
    
    OmegaConf --> Merge
    Merge --> Pipeline
    Merge --> Wrapper
    Wrapper --> Models
```

**Configuration System Flow**

Key configuration parameters include:

- `temporal_window_size`: Number of frames processed per step (default: 1)
- `temporal_adaptive_step`: Number of sliding windows (default: 4) 
- `num_inference_steps`: Denoising steps (fixed at 4)
- `batch_size`: Batch size for inference
- `dtype`: Precision (fp16 or fp32)

These configurations are loaded in [src/wrapper.py:31-52]() and used throughout the initialization process.

Sources: [src/wrapper.py:31-52](), [configs/personalive_offline.yaml](), [configs/personalive_online.yaml](), [configs/inference_config.yaml]()

## Weight Management

The system organizes pre-trained weights in a structured directory:

```
pretrained_weights/
├── personalive/               # PersonaLive-specific components
│   ├── denoising_unet.pth    # 3D U-Net weights
│   ├── motion_encoder.pth     # Motion encoder weights
│   ├── motion_extractor.pth   # LivePortrait motion extractor
│   ├── pose_guider.pth        # Pose conditioning network
│   ├── reference_unet.pth     # 2D reference U-Net
│   └── temporal_module.pth    # Temporal attention layers
├── sd-image-variations-diffusers/  # Base Stable Diffusion
│   ├── image_encoder/         # CLIP vision model
│   └── unet/                  # Base U-Net architecture
├── sd-vae-ft-mse/            # Variational autoencoder
├── onnx/                      # ONNX intermediate models
└── tensorrt/                  # TensorRT optimized engines
```

The `download_weights.py` script [tools/download_weights.py]() automates downloading from three Hugging Face repositories:
- `lambdalabs/sd-image-variations-diffusers`
- `stabilityai/sd-vae-ft-mse`
- `huaichang/PersonaLive`

Each component is loaded with explicit path configuration in [src/wrapper.py:56-94]() using `torch.load()` for PyTorch weights and `.from_pretrained()` for Diffusers models.

Sources: [README.md:55-94](), [tools/download_weights.py](), [src/wrapper.py:56-117]()

---

