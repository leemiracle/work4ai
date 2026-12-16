<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/demo_3.gif
- assets/highlight.svg

</details>



PersonaLive is a real-time, streamable diffusion framework for generating infinite-length portrait animations from a single reference image and driving pose sequences. This page provides a high-level introduction to the system's capabilities, architecture, and components.

## What PersonaLive Does

PersonaLive animates a static portrait image using driving video or live webcam input, generating smooth, temporally consistent video output. The system can produce videos of unlimited length while maintaining visual quality and identity preservation.

**Key Capabilities:**
- **Real-time generation**: 4-step DDIM denoising generates frames fast enough for live streaming
- **Infinite-length output**: Temporal windowing strategy supports unlimited video duration without memory accumulation
- **Streamable processing**: Non-blocking generation suitable for live streaming applications
- **Dual inference modes**: Offline batch processing via `inference_offline.py` and online real-time streaming via `inference_online.py`
- **Memory efficient**: Operates on GPUs with approximately 12GB VRAM

**Technical Foundation:**
- Built on Stable Diffusion v1.5 architecture
- Extended with 6 custom-trained neural network modules for portrait animation
- Uses 4-frame temporal windows processed with 4-step DDIM scheduler
- Supports optional TensorRT optimization for ~2x inference speedup

Sources: [README.md:1-40](), [assets/highlight.svg:19]()
</thinking>

## System Requirements

| Requirement | Specification |
|-------------|---------------|
| **GPU** | NVIDIA GPU with ~12GB VRAM (tested on RTX 3090, 4090, H100) |
| **Python** | 3.10 |
| **CUDA** | Compatible version for PyTorch and optional TensorRT |
| **Operating System** | Linux (recommended), Windows (with modifications) |
| **Node.js** | 18+ (for web interface only) |

**Performance Characteristics:**
- Frame generation rate: 30+ FPS with TensorRT optimization
- Latency: Low enough for real-time streaming applications
- VRAM usage: ~12GB for online mode with TensorRT, flexible for offline mode
- Video length: Unlimited through temporal windowing

Sources: [README.md:42-53](), [README.md:109-113](), [README.md:126-148]()

## System Architecture Overview

### Complete System Architecture Diagram

PersonaLive consists of user interfaces, processing pipelines, model components, and optimization systems. The following diagram shows how these subsystems connect.

```mermaid
graph TB
    subgraph UserInterfaces["User Interfaces"]
        CLI["inference_offline.py<br/>Command Line"]
        WebUI["Browser<br/>Web Interface"]
    end
    
    subgraph FrontendSystem["Frontend System"]
        WebServer["FastAPI Server<br/>inference_online.py"]
        Frontend["Svelte Frontend<br/>webcam/frontend/"]
    end
    
    subgraph ProcessingPipelines["Core Processing Pipelines"]
        OfflinePipe["Pose2VideoPipeline<br/>src/pipelines/pipeline_pose2vid.py"]
        OnlinePipe["Pipeline class<br/>vid2vid.py / vid2vid_trt.py"]
        
        subgraph ModelWrappers["Model Wrappers"]
            Wrapper["PersonaLive class<br/>src/wrapper.py"]
            WrapperTRT["PersonaLiveTRT class<br/>src/wrapper_trt.py"]
        end
    end
    
    subgraph ModelComponents["Model Components"]
        VAE["AutoencoderKL<br/>sd-vae-ft-mse"]
        UNet["UNet2DConditionModel<br/>denoising_unet.pth<br/>reference_unet.pth"]
        MotionEnc["MotEncoder<br/>motion_encoder.pth"]
        PoseGuide["PoseGuider<br/>pose_guider.pth"]
        CLIP["CLIPVisionModelWithProjection<br/>image_encoder"]
    end
    
    subgraph OptimizationPipeline["Optimization Pipeline"]
        PyTorch["PyTorch Models<br/>.pth weights"]
        ONNX["ONNX Export<br/>torch2trt.py"]
        TRT["TensorRT Engine<br/>.engine files"]
    end
    
    subgraph WeightManagement["Weight Management"]
        Download["download_weights.py<br/>tools/"]
        Storage["pretrained_weights/<br/>Local Storage"]
        HFHub["Hugging Face Hub<br/>huaichang/PersonaLive"]
    end
    
    CLI --> OfflinePipe
    WebUI --> Frontend
    Frontend --> WebServer
    WebServer --> OnlinePipe
    
    OfflinePipe --> Wrapper
    OnlinePipe --> Wrapper
    OnlinePipe --> WrapperTRT
    
    Wrapper --> VAE
    Wrapper --> UNet
    Wrapper --> MotionEnc
    Wrapper --> PoseGuide
    Wrapper --> CLIP
    
    WrapperTRT --> VAE
    WrapperTRT --> TRT
    WrapperTRT --> MotionEnc
    WrapperTRT --> PoseGuide
    WrapperTRT --> CLIP
    
    PyTorch --> ONNX
    ONNX --> TRT
    
    Download --> HFHub
    HFHub --> Storage
    Storage --> PyTorch
    Storage --> TRT
```

**Architecture Layers:**

| Layer | Components | Purpose |
|-------|------------|---------|
| **User Interfaces** | `inference_offline.py`, Web browser | Entry points for batch processing and real-time streaming |
| **Processing Pipelines** | `Pose2VideoPipeline`, `Pipeline` class | Orchestrate inference workflow |
| **Model Wrappers** | `PersonaLive`, `PersonaLiveTRT` classes | Abstract model loading and inference |
| **Model Components** | VAE, UNet, motion encoder, pose guider, CLIP | Neural network modules for generation |
| **Optimization** | `torch2trt.py`, ONNX, TensorRT | Performance optimization path |
| **Weight Management** | `download_weights.py`, local storage | Model distribution and versioning |

Sources: [README.md:42-148](), [inference_offline.py:1-20](), [inference_online.py:1-50](), [src/wrapper.py:1-50](), [src/wrapper_trt.py:1-50]()

## Model Components and Data Flow

### Model Component Architecture Diagram

PersonaLive processes input through multiple neural network pathways that converge in the denoising UNet. This diagram shows the data flow and model interactions.

```mermaid
graph TB
    subgraph InputProcessing["Input Processing"]
        RefImg["Reference Portrait Image"]
        DrivingFrames["Driving Video Frames"]
    end
    
    subgraph FeatureExtraction["Feature Extraction Layer"]
        CLIP["CLIPVisionModelWithProjection<br/>transformers library<br/>768-dim features"]
        PoseEnc["motion_extractor.pth<br/>21 3D keypoints"]
        FaceCrop["MediaPipe Face Detection<br/>468 landmarks → crop"]
    end
    
    subgraph ConditioningLayer["Conditioning Layer"]
        MotionEnc["MotEncoder<br/>motion_encoder.pth<br/>facial motion features"]
        PoseGuider["PoseGuider<br/>pose_guider.pth<br/>pose conditioning"]
        RefAttn["ReferenceAttentionControl<br/>spatial features from reference"]
    end
    
    subgraph GenerationCore["Generation Core"]
        VAEEnc["AutoencoderKL.encode<br/>Image → Latent"]
        RefUNet["UNet2DConditionModel<br/>reference_unet.pth<br/>Attention Writer"]
        DenUNet["UNet2DConditionModel<br/>denoising_unet.pth<br/>+ temporal_module.pth<br/>Video Generation"]
        TempMod["Temporal Module<br/>Frame Consistency"]
        Scheduler["DDIMScheduler<br/>4-step denoising"]
        VAEDec["AutoencoderKL.decode<br/>Latent → Image"]
    end
    
    subgraph OptimizationLayer["Optimization Layer"]
        MotionBank["Motion Bank<br/>Keyframe Memory"]
        HistoryKF["History Keyframes<br/>max 3 keyframes<br/>distance threshold 17.0"]
    end
    
    RefImg --> CLIP
    RefImg --> VAEEnc
    RefImg --> FaceCrop
    
    DrivingFrames --> PoseEnc
    DrivingFrames --> FaceCrop
    
    CLIP --> DenUNet
    VAEEnc --> RefUNet
    RefUNet --> RefAttn
    RefAttn --> DenUNet
    
    PoseEnc --> PoseGuider
    FaceCrop --> MotionEnc
    
    PoseGuider --> DenUNet
    MotionEnc --> DenUNet
    MotionEnc --> MotionBank
    
    DenUNet --> TempMod
    TempMod --> Scheduler
    Scheduler --> DenUNet
    Scheduler --> VAEDec
    
    MotionBank --> HistoryKF
    HistoryKF --> RefUNet
    
    VAEDec --> OutputVideo["Generated Video Frames"]
```

**Component Details:**

| Component | Implementation | Configuration | Purpose |
|-----------|----------------|---------------|---------|
| **Denoising UNet** | `UNet2DConditionModel` from diffusers | `configs/inference_stage3.yaml` | Main video generator with temporal module |
| **Reference UNet** | `UNet2DConditionModel` from diffusers | Same architecture as denoising | Extracts appearance features via attention |
| **Temporal Module** | Custom layers in `temporal_module.pth` | Loaded with `strict=False` | Adds 3D temporal consistency |
| **Motion Extractor** | Custom model `motion_extractor.pth` | None | Detects 21 face keypoints |
| **Motion Encoder** | `MotEncoder` in `motion_encoder.pth` | None | Encodes keypoints to latent features |
| **Pose Guider** | `PoseGuider` in `pose_guider.pth` | None | Conditions on pose images |
| **VAE** | `AutoencoderKL` from diffusers | `sd-vae-ft-mse` weights | Latent space codec (1/8 resolution) |
| **CLIP Encoder** | `CLIPVisionModelWithProjection` | `sd-image-variations` weights | Semantic image embeddings (768-dim) |
| **Motion Bank** | Runtime data structure | `distance_threshold=17.0` | Tracks motion changes for keyframe updates |
| **History Keyframes** | List of reference states | `max_len=3` | Maintains up to 3 keyframes for quality |

**Key Mechanisms:**

- **Reference Attention Control**: Reference UNet writes attention states that denoising UNet reads, preserving identity
- **Motion Bank**: Monitors distance between current motion and keyframes, triggers updates when threshold exceeded
- **History Keyframes**: Maintains up to 3 reference states to handle diverse motions
- **Temporal Module**: Extends 2D UNet to process 4-frame windows simultaneously
- **4-step DDIM**: Fast denoising enables real-time performance

Sources: [README.md:66-91](), [configs/inference_stage3.yaml:1-50](), [src/wrapper.py:1-100]()

## Data Flow and Processing Pipeline

The following diagram illustrates the complete data flow from input to output, showing the temporal processing strategy and attention control mechanisms.

```mermaid
graph LR
    subgraph "Input Stage"
        RefImg["Reference Image<br/>(single frame)"]
        DriveSeq["Driving Sequence<br/>(video/webcam)"]
    end
    
    subgraph "Preprocessing"
        FaceCrop["MediaPipe Face Crop<br/>468 landmarks"]
        PoseExtract["Keypoint Extraction<br/>→ 21 points"]
        CLIPEmbed["CLIP Encoding<br/>→ 768-dim"]
        VAEEncode["VAE Encode<br/>→ latent H/8 × W/8"]
    end
    
    subgraph "Reference Attention (One-time)"
        RefAttnWrite["Write Mode<br/>Store reference attention states"]
    end
    
    subgraph "Temporal Window Loop"
        Window["Process 4-frame window<br/>adaptive_step=4"]
        DDIMLoop["DDIM Denoising<br/>4 inference steps"]
        RefAttnRead["Read Mode<br/>Reuse reference attention"]
        HistoryCheck["History distance check<br/>threshold=17.0"]
        HistoryUpdate["Update history keyframe<br/>if motion diverged"]
    end
    
    subgraph "Output Stage"
        VAEDecode["VAE Decode<br/>latent → RGB"]
        FrameOutput["Video Frames"]
    end
    
    RefImg --> FaceCrop
    RefImg --> CLIPEmbed
    RefImg --> VAEEncode
    DriveSeq --> PoseExtract
    
    CLIPEmbed --> RefAttnWrite
    VAEEncode --> RefAttnWrite
    
    RefAttnWrite --> Window
    PoseExtract --> Window
    
    Window --> DDIMLoop
    DDIMLoop --> RefAttnRead
    RefAttnRead --> HistoryCheck
    HistoryCheck -->|distance > 17.0| HistoryUpdate
    HistoryUpdate --> Window
    HistoryCheck -->|distance <= 17.0| Window
    
    DDIMLoop --> VAEDecode
    VAEDecode --> FrameOutput
    FrameOutput -->|next window| Window
    
    style Window fill:#f9f9f9
    style DDIMLoop fill:#f9f9f9
    style RefAttnWrite fill:#f9f9f9
    style RefAttnRead fill:#f9f9f9
```

**Processing Characteristics:**

1. **Reference Processing (One-time)**
   - Reference image processed once at initialization
   - CLIP embeddings and attention states stored for reuse
   - VAE encodes reference to latent space

2. **Temporal Windowing Strategy**
   - Non-overlapping windows of 4 frames
   - Advances by `adaptive_step=4` frames per iteration
   - Enables infinite-length generation without memory accumulation

3. **Denoising Strategy**
   - DDIM scheduler with only 4 inference steps per window
   - Trades quality for speed to achieve real-time performance
   - Each step processes entire 4-frame window simultaneously

4. **Attention Control Mechanism**
   - Reference attention states written once, read repeatedly
   - History keyframe updated when motion distance exceeds 17.0
   - Maintains visual consistency throughout generation

Sources: [README.md:22-27]()

## Inference Modes

### Inference Mode Selection Diagram

PersonaLive provides two operational modes optimized for different use cases. Users select between offline batch processing and online real-time streaming.

```mermaid
graph TB
    subgraph InferenceEntryPoints["Inference Entry Points"]
        User["User"]
    end
    
    subgraph OfflineMode["Offline Mode (Batch Processing)"]
        OfflineScript["inference_offline.py"]
        ConfigOffline["configs/personalive_offline.yaml"]
        
        subgraph PipelineChoice["Pipeline Choice"]
            Standard["Pose2VideoPipeline<br/>Full memory mode"]
            Streaming["Pose2VideoPipeline_Stream<br/>Memory optimized<br/>stream_gen=True"]
        end
        
        OfflineScript --> ConfigOffline
        ConfigOffline --> Standard
        ConfigOffline --> Streaming
        
        Standard --> Output1["MP4 video file"]
        Streaming --> Output1
    end
    
    subgraph OnlineMode["Online Mode (Real-time Streaming)"]
        OnlineScript["inference_online.py"]
        ConfigOnline["configs/personalive_online.yaml"]
        
        subgraph AccelerationChoice["Acceleration Choice"]
            AccelNone["none<br/>--acceleration none<br/>RTX 50-series"]
            AccelXF["xformers<br/>--acceleration xformers<br/>Memory efficient"]
            AccelTRT["tensorrt<br/>--acceleration tensorrt<br/>~2x speed"]
        end
        
        OnlineScript --> ConfigOnline
        ConfigOnline --> AccelNone
        ConfigOnline --> AccelXF
        ConfigOnline --> AccelTRT
        
        AccelNone --> WebSocket["WebSocket Stream"]
        AccelXF --> WebSocket
        AccelTRT --> WebSocket
        WebSocket --> Browser["Web Browser<br/>http://localhost:7860"]
    end
    
    User --> OfflineScript
    User --> OnlineScript
```

**Mode Comparison:**

| Aspect | Offline Mode | Online Mode |
|--------|--------------|-------------|
| **Entry Point** | `inference_offline.py` | `inference_online.py` |
| **Config File** | `configs/personalive_offline.yaml` | `configs/personalive_online.yaml` |
| **Input Source** | Video file or image sequence | Webcam stream |
| **Output Format** | MP4 video file | WebSocket MJPEG stream |
| **Processing** | Sequential batch | Real-time streaming |
| **Architecture** | Single process | Multiprocessing (main + worker) |
| **Memory Strategy** | Standard or streaming | Fixed |
| **Acceleration** | xformers | none, xformers, or tensorrt |
| **Use Case** | Pre-rendering, full video | Live streaming, interactive |
| **VRAM Usage** | 12GB (streaming mode) | ~12GB |

**Offline Mode Options:**
- `--stream_gen True`: Enable streaming generation strategy for memory efficiency on 12GB VRAM
- `--stream_gen False`: Use full memory mode for potentially better quality
- `-L`: Maximum number of frames to generate (default 100)
- `--reference_image`: Path to specific reference image
- `--driving_video`: Path to specific driving video

**Online Mode Options:**
- `--acceleration none`: No acceleration (required for RTX 50-series Blackwell architecture)
- `--acceleration xformers`: Memory-efficient attention (default)
- `--acceleration tensorrt`: TensorRT optimization (~2x speedup, requires prior conversion)

Sources: [README.md:96-153](), [inference_offline.py:1-20](), [inference_online.py:1-50]()

## TensorRT Optimization

### TensorRT Conversion Pipeline

For online real-time inference, PersonaLive supports optional TensorRT optimization. The conversion process transforms PyTorch models into optimized TensorRT engines.

```mermaid
graph LR
    subgraph ConversionProcess["Conversion Process"]
        PyTorchModel["denoising_unet.pth<br/>PyTorch Model"]
        ONNXExport["ONNX Export<br/>torch2trt.py::export_onnx"]
        ONNXOpt["ONNX Optimization<br/>torch2trt.py::optimize_onnx"]
        TRTBuild["TensorRT Engine Build<br/>FP16 precision<br/>~20 minute build time"]
        TRTEngine["unet_work.engine<br/>pretrained_weights/tensorrt/"]
    end
    
    subgraph RuntimeSelection["Runtime Selection"]
        OnlineInference["inference_online.py<br/>--acceleration tensorrt"]
        LoadTRT["PersonaLiveTRT<br/>src/wrapper_trt.py"]
        LoadPyTorch["PersonaLive<br/>src/wrapper.py"]
    end
    
    PyTorchModel --> ONNXExport
    ONNXExport --> ONNXOpt
    ONNXOpt --> TRTBuild
    TRTBuild --> TRTEngine
    
    TRTEngine --> OnlineInference
    OnlineInference --> LoadTRT
    OnlineInference --> LoadPyTorch
```

**Optimization Process:**

| Step | Script/Function | Duration | Output |
|------|----------------|----------|--------|
| 1. ONNX Export | `torch2trt.py::export_onnx()` | ~2 minutes | `unet_opt.onnx` |
| 2. ONNX Optimization | `torch2trt.py::optimize_onnx()` | ~1 minute | `unet_opt.onnx` (optimized) |
| 3. TensorRT Build | `torch2trt.py::build_engine()` | ~20 minutes | `unet_work.engine` |

**Performance Characteristics:**
- **Speedup**: ~2x inference speed compared to PyTorch
- **Precision**: FP16 (half precision) for GPU efficiency
- **VRAM**: Similar to PyTorch (~12GB)
- **Quality**: Slight variations possible due to precision changes
- **Compatibility**: Device-specific (must rebuild for different GPUs)

**Usage:**
```bash
# Convert models to TensorRT
pip install -r requirements_trt.txt
python torch2trt.py

# Use TensorRT acceleration
python inference_online.py --acceleration tensorrt
```

**Important Notes:**
- Pre-built TensorRT engines from H100 may not work on other GPUs
- Recommended to run `torch2trt.py` locally for best compatibility
- Build process is device-specific and must be repeated for each GPU type
- RTX 50-series (Blackwell) currently incompatible with TensorRT path

Sources: [README.md:125-148](), [torch2trt.py:1-50](), [src/wrapper_trt.py:1-50]()

## Web Interface Architecture

### Web Application Architecture Diagram

The online mode includes a complete web-based interface built with FastAPI (backend) and Svelte (frontend). The system uses WebSocket for real-time bidirectional communication.

```mermaid
graph TB
    subgraph ClientSide["Client Side"]
        Browser["User Browser"]
        
        subgraph SvelteFrontend["Svelte Frontend (webcam/frontend/)"]
            PageSvelte["+page.svelte<br/>Main UI Controller"]
            VideoInput["VideoInput.svelte<br/>Webcam Capture"]
            ImageInput["ImageInput.svelte<br/>Reference Upload"]
            ImagePlayer["ImagePlayer.svelte<br/>Result Display"]
            FramePusher["FramePusher<br/>Frame Transmission"]
        end
    end
    
    subgraph ServerSide["Server Side"]
        subgraph FastAPIApp["FastAPI Application (inference_online.py)"]
            WSEndpoint["WebSocket /api/ws/{user_id}<br/>Real-time Stream"]
            HTTPQueue["GET /api/queue<br/>Status Monitoring"]
            HTTPSettings["GET /api/settings<br/>Configuration"]
            HTTPUpload["POST /api/upload_reference_image<br/>Reference Fusion"]
            HTTPReset["POST /api/reset<br/>State Clear"]
        end
        
        subgraph ProcessManagement["Process Management"]
            ConnMgr["ConnectionManager<br/>Per-user Queues"]
            PredLoop["prediction_loop<br/>Background Thread"]
        end
        
        subgraph PipelineWorker["Pipeline Worker"]
            Pipeline["Pipeline class<br/>vid2vid.py / vid2vid_trt.py"]
            GenProcess["generate_process<br/>Daemon Process"]
            PLModel["PersonaLive / PersonaLiveTRT<br/>Model Instance"]
        end
    end
    
    Browser --> PageSvelte
    PageSvelte --> VideoInput
    PageSvelte --> ImageInput
    PageSvelte --> ImagePlayer
    PageSvelte --> FramePusher
    
    Browser --> WSEndpoint
    Browser --> HTTPQueue
    Browser --> HTTPSettings
    Browser --> HTTPUpload
    Browser --> HTTPReset
    
    WSEndpoint --> ConnMgr
    HTTPUpload --> Pipeline
    HTTPReset --> Pipeline
    
    ConnMgr --> PredLoop
    PredLoop --> Pipeline
    Pipeline --> GenProcess
    GenProcess --> PLModel
    
    FramePusher --> WSEndpoint
    ImagePlayer --> WSEndpoint
    
    VideoInput --> FramePusher
    ImageInput --> HTTPUpload
```

**Component Mapping:**

| Layer | Component | File Path | Purpose |
|-------|-----------|-----------|---------|
| **Backend Server** | FastAPI app | `inference_online.py` | HTTP/WebSocket server on port 7860 |
| **WebSocket Endpoint** | `/api/ws/{user_id}` | `inference_online.py` | Bidirectional frame streaming |
| **HTTP Endpoints** | Multiple routes | `inference_online.py` | Configuration, upload, reset operations |
| **Connection Manager** | `ConnectionManager` class | `inference_online.py` | Per-user queue management |
| **Pipeline Wrapper** | `Pipeline` class | `vid2vid.py` or `vid2vid_trt.py` | Multiprocessing abstraction |
| **Worker Process** | `generate_process` | `vid2vid.py` / `vid2vid_trt.py` | Isolated model inference (daemon) |
| **Model Wrapper** | `PersonaLive` / `PersonaLiveTRT` | `src/wrapper.py` / `src/wrapper_trt.py` | Model loading and inference |
| **Frontend App** | SvelteKit | `webcam/frontend/` | Reactive UI components |
| **UI Components** | `.svelte` files | `webcam/frontend/src/` | VideoInput, ImageInput, ImagePlayer |

**Communication Flow:**
1. User uploads reference image via `POST /api/upload_reference_image`
2. Frontend captures webcam frames in `VideoInput.svelte`
3. `FramePusher` transmits frames via WebSocket to `/api/ws/{user_id}`
4. Server enqueues frames in per-user input queue
5. Worker process dequeues frames, runs inference, enqueues results
6. Server sends results back via WebSocket
7. `ImagePlayer.svelte` displays results in browser

**Setup Commands:**
```bash
# Install Node.js 18+
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
nvm install 18

# Build frontend
source web_start.sh

# Start server
python inference_online.py --acceleration tensorrt
```

Sources: [README.md:115-158](), [inference_online.py:1-100](), [vid2vid.py:1-50](), [webcam/frontend/src/routes/+page.svelte:1-50]()

## Technology Stack

PersonaLive integrates multiple technology domains for deep learning inference, computer vision processing, and web-based interaction.

### Core Technologies

| Domain | Technologies | Purpose |
|--------|--------------|---------|
| **Deep Learning Framework** | PyTorch 2.0+, CUDA 11.8+ | Core tensor operations and model execution |
| **Diffusion Models** | Diffusers, Transformers, Accelerate | Stable Diffusion pipeline infrastructure |
| **Attention Optimization** | XFormers | Memory-efficient attention for online mode |
| **Computer Vision** | OpenCV, Pillow, MediaPipe, Decord | Image/video I/O, face detection, preprocessing |
| **GPU Acceleration** | ONNX, ONNX Runtime, TensorRT, Polygraphy | Model optimization and conversion |
| **Web Backend** | FastAPI, Uvicorn, Pydantic, WebSocket | Async HTTP/WebSocket server |
| **Web Frontend** | SvelteKit, Node.js 18+, Tailwind CSS | Reactive UI components |
| **Configuration** | OmegaConf | YAML-based hierarchical configuration |
| **Model Distribution** | Hugging Face Hub, SafeTensors | Model hosting and secure serialization |

### Key Dependencies

**Requirements Files:**
- `requirements_base.txt`: Core dependencies for offline and online modes
- `requirements_trt.txt`: Additional dependencies for TensorRT optimization

**Critical Libraries:**
- **PyTorch**: Deep learning framework, requires CUDA-enabled installation
- **Diffusers**: Hugging Face library providing `AutoencoderKL`, `UNet2DConditionModel`, `DDIMScheduler`
- **MediaPipe**: Google's ML framework for face mesh detection (468 landmarks)
- **TensorRT**: NVIDIA's inference optimizer, provides ~2x speedup
- **FastAPI**: ASGI web framework with WebSocket support
- **OmegaConf**: Facebook Research's configuration system, used for all `.yaml` files

Sources: [README.md:42-53](), [requirements_base.txt:1-30](), [requirements_trt.txt:1-20]()

## Weight Management

### Model Weight Directory Structure

PersonaLive requires all model weights to be organized in the `pretrained_weights/` directory:

```
pretrained_weights/
├── onnx/
│   └── unet_opt/
│       ├── unet_opt.onnx
│       └── unet_opt.onnx.data
├── personalive/
│   ├── denoising_unet.pth          # Main video generator
│   ├── motion_encoder.pth          # Motion feature encoder
│   ├── motion_extractor.pth        # Keypoint detector
│   ├── pose_guider.pth             # Pose conditioning
│   ├── reference_unet.pth          # Appearance extraction
│   └── temporal_module.pth         # Temporal consistency
├── sd-vae-ft-mse/
│   ├── diffusion_pytorch_model.bin # VAE weights
│   └── config.json
├── sd-image-variations-diffusers/
│   ├── image_encoder/
│   │   ├── pytorch_model.bin       # CLIP image encoder
│   │   └── config.json
│   ├── unet/
│   │   ├── diffusion_pytorch_model.bin
│   │   └── config.json
│   └── model_index.json
└── tensorrt/
    └── unet_work.engine            # Optional TensorRT engine
```

### Weight Download Options

**Option 1: Automatic Download (Recommended)**
```bash
python tools/download_weights.py
```

This script downloads from three Hugging Face repositories:
- `lambdalabs/sd-image-variations-diffusers` (base Stable Diffusion)
- `stabilityai/sd-vae-ft-mse` (VAE)
- `huaichang/PersonaLive` (PersonaLive-specific modules)

**Option 2: Manual Download**

Download from any of these sources:
- Google Drive: [link in README]
- Baidu Netdisk: [link in README]
- ModelScope: `huaichang/PersonaLive`
- Hugging Face: `huaichang/PersonaLive`

**Model Sources:**

| Component | Source Repository | License |
|-----------|------------------|---------|
| **PersonaLive modules** | `huaichang/PersonaLive` | Academic use only |
| **Base UNet** | `lambdalabs/sd-image-variations-diffusers` | CreativeML Open RAIL-M |
| **VAE** | `stabilityai/sd-vae-ft-mse` | CreativeML Open RAIL-M |
| **CLIP Encoder** | `lambdalabs/sd-image-variations-diffusers` | OpenAI CLIP license |

**TensorRT Engine:**
- Not downloaded, must be generated locally via `python torch2trt.py`
- Device-specific, requires ~20 minutes to build
- Optional: only needed for TensorRT acceleration

Sources: [README.md:55-94](), [tools/download_weights.py:1-50]()

## System Requirements

**Minimum Requirements:**
- **GPU**: NVIDIA GPU with 12GB VRAM (for online mode with TensorRT)
- **Python**: 3.10
- **OS**: Linux (recommended), Windows (with modifications)
- **CUDA**: Compatible version for TensorRT (online mode only)

**Software Dependencies:**
- **Runtime**: PyTorch with CUDA support
- **Optional**: TensorRT for online mode acceleration
- **Frontend**: Node.js 18+ for web interface

**Performance Characteristics:**
- **Frame rate**: Real-time generation (30+ FPS possible with TensorRT)
- **Latency**: Low-latency streaming suitable for live applications
- **Memory**: ~12GB VRAM for online mode, flexible for offline mode
- **Scalability**: Infinite-length generation through temporal windowing

Sources: [README.md:1-116]()

---

